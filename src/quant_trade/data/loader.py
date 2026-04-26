from __future__ import annotations

from datetime import date

from quant_trade.core.models import Bar
from quant_trade.data.csv_bundle import CsvBundle
from quant_trade.data.store import DataStore


class DataLoader:
    """统一数据加载接口：DuckDB缓存 → CSV源 → (Tushare API)"""

    def __init__(
        self,
        csv_bundle: CsvBundle,
        store: DataStore,
    ) -> None:
        self.csv_bundle = csv_bundle
        self.store = store

    def load_bars(
        self,
        ts_codes: list[str] | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> list[Bar]:
        # 1. 先查DuckDB缓存
        bars = self.store.query_bars(ts_codes=ts_codes, start=start, end=end)
        if bars:
            return bars

        # 2. 未命中 → 从CSV加载
        if start and end:
            bars = self.csv_bundle.load_range(start=start, end=end, ts_codes=ts_codes)
            if bars:
                self.store.save_bars(bars)
                return self.store.query_bars(ts_codes=ts_codes, start=start, end=end)

        return []

    def load_date(self, trade_date: date, ts_codes: list[str] | None = None) -> list[Bar]:
        bars = self.store.query_bars(ts_codes=ts_codes, start=trade_date, end=trade_date)
        if bars:
            return bars
        bars = self.csv_bundle.load_date(trade_date, ts_codes=ts_codes)
        if bars:
            self.store.save_bars(bars)
            return self.store.query_bars(ts_codes=ts_codes, start=trade_date, end=trade_date)
        return []
