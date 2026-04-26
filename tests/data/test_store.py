from datetime import date

from quant_trade.core.models import Bar
from quant_trade.data.store import DataStore


def _sample_bars() -> list[Bar]:
    return [
        Bar(ts_code="600519.SH", trade_date=date(2024, 1, 2), open=1700.0, high=1710.0, low=1690.0, close=1705.0, pre_close=1698.0, pct_chg=0.41, vol=50000.0, amount=850000.0),
        Bar(ts_code="000001.SZ", trade_date=date(2024, 1, 2), open=10.5, high=10.6, low=10.4, close=10.55, pre_close=10.5, pct_chg=0.48, vol=100000.0, amount=1055000.0),
    ]


def test_store_save_and_query(tmp_path):
    store = DataStore(db_path=tmp_path / "test.duckdb")
    store.save_bars(_sample_bars())

    bars = store.query_bars(ts_codes=["600519.SH"], start=date(2024, 1, 2), end=date(2024, 1, 2))
    assert len(bars) == 1
    assert bars[0].ts_code == "600519.SH"


def test_store_query_range(tmp_path):
    store = DataStore(db_path=tmp_path / "test.duckdb")
    store.save_bars(_sample_bars())

    bars = store.query_bars(start=date(2024, 1, 1), end=date(2024, 1, 31))
    assert len(bars) == 2


def test_store_idempotent_save(tmp_path):
    """重复写入同一天数据不会产生重复"""
    store = DataStore(db_path=tmp_path / "test.duckdb")
    store.save_bars(_sample_bars())
    store.save_bars(_sample_bars())

    bars = store.query_bars(start=date(2024, 1, 1), end=date(2024, 1, 31))
    assert len(bars) == 2


def test_store_list_dates(tmp_path):
    store = DataStore(db_path=tmp_path / "test.duckdb")
    store.save_bars(_sample_bars())

    dates = store.list_trade_dates(start=date(2024, 1, 1), end=date(2024, 1, 31))
    assert date(2024, 1, 2) in dates
