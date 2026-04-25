from __future__ import annotations

from datetime import date
from enum import Enum

from pydantic import BaseModel, ConfigDict


class Bar(BaseModel):
    model_config = ConfigDict(frozen=True)

    ts_code: str
    trade_date: date
    open: float
    high: float
    low: float
    close: float
    pre_close: float
    pct_chg: float
    vol: float
    amount: float

    @classmethod
    def from_csv_row(cls, row: dict[str, str | float]) -> Bar:
        trade_date_str = str(row["trade_date"])
        return cls(
            ts_code=str(row["ts_code"]),
            trade_date=date(
                int(trade_date_str[:4]),
                int(trade_date_str[4:6]),
                int(trade_date_str[6:8]),
            ),
            open=float(row["open"]),
            high=float(row["high"]),
            low=float(row["low"]),
            close=float(row["close"]),
            pre_close=float(row["pre_close"]),
            pct_chg=float(row["pct_chg"]),
            vol=float(row["vol"]),
            amount=float(row["amount"]),
        )


class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"


class Order(BaseModel):
    model_config = ConfigDict(frozen=True)

    ts_code: str
    side: OrderSide
    amount: int
    price: float | None = None
    order_date: date


class Position(BaseModel):
    model_config = ConfigDict(frozen=True)

    ts_code: str
    amount: int
    available: int
    avg_cost: float


class Portfolio(BaseModel):
    model_config = ConfigDict(frozen=True)

    cash: float
    positions: dict[str, Position]
    current_prices: dict[str, float]

    @property
    def position_value(self) -> float:
        return sum(
            self.current_prices.get(ts_code, pos.avg_cost) * pos.amount
            for ts_code, pos in self.positions.items()
        )

    @property
    def total_value(self) -> float:
        return self.cash + self.position_value


class TradeRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    ts_code: str
    side: OrderSide
    amount: int
    price: float
    commission: float
    tax: float
    trade_date: date

    @property
    def total_cost(self) -> float:
        principal = self.price * self.amount
        if self.side == OrderSide.BUY:
            return principal + self.commission
        return principal - self.commission - self.tax


class DailySnapshot(BaseModel):
    model_config = ConfigDict(frozen=True)

    date: date
    cash: float
    position_value: float
    total_value: float
