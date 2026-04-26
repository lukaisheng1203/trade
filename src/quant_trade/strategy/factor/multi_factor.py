from __future__ import annotations

from datetime import date

from quant_trade.core.models import Bar
from quant_trade.strategy.context import StrategyContext


class SimpleFactor:
    """简单因子：动量因子（N日涨幅）"""

    def __init__(self, lookback: int = 20) -> None:
        self.lookback = lookback

    def calculate(self, closes: list[float]) -> float | None:
        if len(closes) < self.lookback + 1:
            return None
        return (closes[-1] - closes[-self.lookback - 1]) / closes[-self.lookback - 1]


class MultiFactorStrategy:
    """多因子选股策略：按因子得分排名选股，定期调仓"""

    def __init__(
        self,
        top_n: int = 10,
        rebalance_days: int = 20,
    ) -> None:
        self.top_n = top_n
        self.rebalance_days = rebalance_days
        self._closes: dict[str, list[float]] = {}
        self._day_count = 0
        self._factor = SimpleFactor(lookback=20)

    def init(self, ctx: StrategyContext) -> None:
        pass

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        code = bar.ts_code
        if code not in self._closes:
            self._closes[code] = []
        self._closes[code].append(bar.close)

    def on_day_close(self, ctx: StrategyContext, date: date) -> None:
        self._day_count += 1
        if self._day_count % self.rebalance_days != 0:
            return

        # 计算全市场因子得分
        scores: list[tuple[str, float]] = []
        for code, closes in self._closes.items():
            score = self._factor.calculate(closes)
            if score is not None:
                scores.append((code, score))

        # 按得分排序，选出top N
        scores.sort(key=lambda x: x[1], reverse=True)
        target_codes = {code for code, _ in scores[: self.top_n]}

        # 卖出不在目标池的持仓
        for code in list(ctx.positions.keys()):
            if code not in target_codes:
                pos = ctx.positions[code]
                if pos.available > 0:
                    ctx.sell(code, pos.available)

        # 买入目标池中未持有的
        current_holdings = set(ctx.positions.keys())
        to_buy = target_codes - current_holdings
        if to_buy:
            per_stock_cash = ctx.cash / len(to_buy) if to_buy else 0
            for code in to_buy:
                price = ctx.portfolio.current_prices.get(code, 0)
                if price > 0:
                    amount = int(per_stock_cash / (price * 100)) * 100
                    if amount >= 100:
                        ctx.buy(code, amount)
