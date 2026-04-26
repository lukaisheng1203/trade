from __future__ import annotations

from datetime import date
from typing import Protocol, runtime_checkable

from quant_trade.core.models import Bar


@runtime_checkable
class DataSource(Protocol):
    def load_bars(
        self,
        ts_codes: list[str],
        start: date,
        end: date,
    ) -> list[Bar]:
        ...


@runtime_checkable
class Strategy(Protocol):
    def init(self, ctx) -> None:
        ...

    def on_bar(self, ctx, bar: Bar) -> None:
        ...

    def on_day_close(self, ctx, date: date) -> None:
        ...
