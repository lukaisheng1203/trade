from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class StockInfo(BaseModel):
    model_config = ConfigDict(frozen=True)

    ts_code: str
    name: str
    industry: str
    list_status: str  # L=上市 D=退市 P=暂停上市

    @property
    def is_st(self) -> bool:
        return "ST" in self.name.upper()

    @property
    def is_listed(self) -> bool:
        return self.list_status == "L"


class StockUniverse:
    """股票池管理"""

    def __init__(self, stocks: list[StockInfo]) -> None:
        self._stocks = {s.ts_code: s for s in stocks}

    def get(self, ts_code: str) -> StockInfo | None:
        return self._stocks.get(ts_code)

    def tradable_codes(self) -> set[str]:
        """返回可交易股票代码：排除ST和退市"""
        return {
            code for code, info in self._stocks.items()
            if info.is_listed and not info.is_st
        }

    def all_codes(self) -> set[str]:
        return set(self._stocks.keys())

    def filter_by_industry(self, industry: str) -> list[StockInfo]:
        return [s for s in self._stocks.values() if s.industry == industry]
