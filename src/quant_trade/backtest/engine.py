from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from quant_trade.backtest.account import Account
from quant_trade.backtest.matcher import Matcher, MatcherConfig
from quant_trade.core.models import Bar, DailySnapshot
from quant_trade.data.loader import DataLoader
from quant_trade.strategy.context import StrategyContext


@dataclass
class BacktestConfig:
    start: date
    end: date
    initial_cash: float = 1_000_000.0
    matcher_config: MatcherConfig = field(default_factory=MatcherConfig)


@dataclass
class BacktestResult:
    snapshots: list[DailySnapshot] = field(default_factory=list)
    trades: list = field(default_factory=list)


class BacktestEngine:
    """回测主循环"""

    def __init__(
        self,
        config: BacktestConfig,
        data_loader: DataLoader,
        strategy,
    ) -> None:
        self.config = config
        self.data_loader = data_loader
        self.strategy = strategy
        self.account = Account(initial_cash=config.initial_cash)
        self.matcher = Matcher(config=config.matcher_config)
        self.ctx = StrategyContext(current_date=config.start)

    def run(self) -> BacktestResult:
        # 获取交易日列表
        all_dates = self.data_loader.csv_bundle.list_trade_dates(year=self.config.start.year)
        trade_dates = [d for d in all_dates if self.config.start <= d <= self.config.end]

        self.strategy.init(self.ctx)

        result = BacktestResult()

        for i, trade_date in enumerate(trade_dates):
            # 加载当日全市场数据
            bars = self.data_loader.load_date(trade_date)
            if not bars:
                continue

            bars_dict = {b.ts_code: b for b in bars}
            current_prices = {b.ts_code: b.close for b in bars}

            # 更新上下文状态
            self.ctx.set_state(
                date=trade_date,
                cash=self.account.cash,
                positions=dict(self.account.positions),
                current_prices=current_prices,
            )
            self.ctx.clear_orders()

            # 调用策略 on_bar
            for bar in bars:
                self.strategy.on_bar(self.ctx, bar)

            # 撮合订单
            for order in self.ctx.pending_orders():
                bar = bars_dict.get(order.ts_code)
                if bar:
                    self.matcher.match(order, bar, self.account)

            # 调用策略 on_day_close
            self.ctx.set_state(
                date=trade_date,
                cash=self.account.cash,
                positions=dict(self.account.positions),
                current_prices=current_prices,
            )
            self.ctx.clear_orders()
            self.strategy.on_day_close(self.ctx, trade_date)

            # 撮合 on_day_close 产生的订单
            for order in self.ctx.pending_orders():
                bar = bars_dict.get(order.ts_code)
                if bar:
                    self.matcher.match(order, bar, self.account)

            # 记录快照
            self.ctx.set_state(
                date=trade_date,
                cash=self.account.cash,
                positions=dict(self.account.positions),
                current_prices=current_prices,
            )
            snapshot = self.account.snapshot(trade_date, current_prices)
            result.snapshots.append(snapshot)

            # T+1结算
            self.account.settle_day()

        result.trades = list(self.account.trades)
        return result
