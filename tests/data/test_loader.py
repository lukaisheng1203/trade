from datetime import date
from pathlib import Path
from quant_trade.data.loader import DataLoader
from quant_trade.data.csv_bundle import CsvBundle
from quant_trade.data.store import DataStore


FIXTURES_DIR = Path(__file__).parent.parent / "fixtures" / "sample_daily"


def test_loader_from_csv(tmp_path):
    loader = DataLoader(
        csv_bundle=CsvBundle(root_dir=FIXTURES_DIR),
        store=DataStore(db_path=tmp_path / "test.duckdb"),
    )
    bars = loader.load_bars(ts_codes=["600519.SH"], start=date(2024, 1, 2), end=date(2024, 1, 3))
    assert len(bars) == 2
    assert bars[0].ts_code == "600519.SH"


def test_loader_caches_to_store(tmp_path):
    """第二次加载应从DuckDB读取（不再访问CSV）"""
    store = DataStore(db_path=tmp_path / "test.duckdb")
    loader = DataLoader(
        csv_bundle=CsvBundle(root_dir=FIXTURES_DIR),
        store=store,
    )
    bars1 = loader.load_bars(ts_codes=["600519.SH"], start=date(2024, 1, 2), end=date(2024, 1, 3))

    # 第二次用空CSV目录，应仍能从DuckDB读取
    loader2 = DataLoader(
        csv_bundle=CsvBundle(root_dir=tmp_path / "nonexistent"),
        store=store,
    )
    bars2 = loader2.load_bars(ts_codes=["600519.SH"], start=date(2024, 1, 2), end=date(2024, 1, 3))
    assert len(bars2) == 2
