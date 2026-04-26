from __future__ import annotations

from pydantic import BaseModel

from quant_trade.backtest.account import Account
from quant_trade.core.models import Bar, Order, OrderSide


class MatcherConfig(BaseModel):
    slippage: float = 0.0
    block_limit_up: bool = True
    block_limit_down: bool = True

    @property
    def limit_up_threshold(self) -> float:
        return 9.9

    @property
    def limit_down_threshold(self) -> float:
        return -9.9


class Matcher:
    """A股订单撮合器"""

    def __init__(self, config: MatcherConfig | None = None) -> None:
        self.config = config or MatcherConfig()

    def match(self, order: Order, bar: Bar, account: Account) -> bool:
        # 涨跌停检查
        if self.config.block_limit_up and order.side == OrderSide.BUY:
            if bar.pct_chg >= self.config.limit_up_threshold:
                return False
        if self.config.block_limit_down and order.side == OrderSide.SELL:
            if bar.pct_chg <= self.config.limit_down_threshold:
                return False

        # 计算成交价（收盘价 + 滑点）
        if order.side == OrderSide.BUY:
            price = bar.close * (1 + self.config.slippage)
            return account.buy(order.ts_code, order.amount, price, order.order_date)
        else:
            price = bar.close * (1 - self.config.slippage)
            return account.sell(order.ts_code, order.amount, price, order.order_date)
