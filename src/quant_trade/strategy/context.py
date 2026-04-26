from __future__ import annotations

from datetime import date

from quant_trade.core.models import Bar, Order, OrderSide, Position, Portfolio


class StrategyContext:
    """策略上下文：策略与回测引擎的交互接口"""

    def __init__(self, current_date: date) -> None:
        self._current_date = current_date
        self._orders: list[Order] = []
        self._data: list[Bar] = []
        self._positions: dict[str, Position] = {}
        self._cash: float = 0.0
        self._current_prices: dict[str, float] = {}

    def buy(self, ts_code: str, amount: int) -> None:
        self._orders.append(Order(
            ts_code=ts_code, side=OrderSide.BUY, amount=amount,
            order_date=self._current_date,
        ))

    def sell(self, ts_code: str, amount: int) -> None:
        self._orders.append(Order(
            ts_code=ts_code, side=OrderSide.SELL, amount=amount,
            order_date=self._current_date,
        ))

    def pending_orders(self) -> list[Order]:
        return list(self._orders)

    def clear_orders(self) -> None:
        self._orders.clear()

    @property
    def current_date(self) -> date:
        return self._current_date

    @property
    def positions(self) -> dict[str, Position]:
        return dict(self._positions)

    @property
    def cash(self) -> float:
        return self._cash

    @property
    def portfolio(self) -> Portfolio:
        return Portfolio(
            cash=self._cash, positions=self._positions,
            current_prices=self._current_prices,
        )

    def set_state(
        self,
        date: date,
        cash: float,
        positions: dict[str, Position],
        current_prices: dict[str, float],
    ) -> None:
        """由回测引擎调用，更新当前状态"""
        self._current_date = date
        self._cash = cash
        self._positions = positions
        self._current_prices = current_prices
