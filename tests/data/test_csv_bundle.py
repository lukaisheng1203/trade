from datetime import date
from pathlib import Path

from quant_trade.data.csv_bundle import CsvBundle
from quant_trade.core.models import Bar


FIXTURES_DIR = Path(__file__).parent.parent / "fixtures" / "sample_daily"


def test_load_single_day():
    bundle = CsvBundle(root_dir=FIXTURES_DIR)
    bars = bundle.load_date(date(2024, 1, 2))
    assert len(bars) == 3
    assert bars[0].ts_code == "600519.SH"
    assert bars[0].trade_date == date(2024, 1, 2)


def test_load_date_range():
    bundle = CsvBundle(root_dir=FIXTURES_DIR)
    bars = bundle.load_range(start=date(2024, 1, 2), end=date(2024, 1, 3))
    assert len(bars) == 6  # 3 stocks * 2 days


def test_load_specific_codes():
    bundle = CsvBundle(root_dir=FIXTURES_DIR)
    bars = bundle.load_range(
        start=date(2024, 1, 2),
        end=date(2024, 1, 3),
        ts_codes=["600519.SH"],
    )
    assert len(bars) == 2
    assert all(b.ts_code == "600519.SH" for b in bars)


def test_list_trade_dates():
    bundle = CsvBundle(root_dir=FIXTURES_DIR)
    dates = bundle.list_trade_dates(year=2024)
    assert date(2024, 1, 2) in dates
    assert date(2024, 1, 3) in dates
