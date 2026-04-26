from __future__ import annotations

from quant_trade.core.models import Bar
from quant_trade.data.symbols import StockUniverse


def _is_kcb(ts_code: str) -> bool:
    """科创板：688xxx.SH"""
    return ts_code.startswith("688") and ts_code.endswith(".SH")


def _is_cyb(ts_code: str) -> bool:
    """创业板：300xxx.SZ 或 301xxx.SZ"""
    return (ts_code.startswith("300") or ts_code.startswith("301")) and ts_code.endswith(".SZ")


def _limit_up_threshold(ts_code: str) -> float:
    if _is_kcb(ts_code) or _is_cyb(ts_code):
        return 19.9
    return 9.9


class TradableFilter:
    """过滤不可交易的股票"""

    def __init__(self, universe: StockUniverse | None = None) -> None:
        self.universe = universe

    def apply(
        self,
        bars: list[Bar],
        exclude_limit_up: bool = False,
        exclude_limit_down: bool = False,
    ) -> list[Bar]:
        result: list[Bar] = []
        universe_tradable = self.universe.tradable_codes() if self.universe else None
        for bar in bars:
            if bar.vol == 0 and bar.amount == 0:
                continue
            if universe_tradable is not None and bar.ts_code not in universe_tradable:
                continue
            if exclude_limit_up and bar.pct_chg >= _limit_up_threshold(bar.ts_code):
                continue
            if exclude_limit_down and bar.pct_chg <= -_limit_up_threshold(bar.ts_code):
                continue
            result.append(bar)
        return result
