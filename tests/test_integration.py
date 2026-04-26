"""端到端集成测试：从数据加载到回测报告的完整流程"""
from datetime import date
from pathlib import Path
import tempfile

from quant_trade.data.csv_bundle import CsvBundle
from quant_trade.data.store import DataStore
from quant_trade.data.loader import DataLoader
from quant_trade.backtest.engine import BacktestEngine, BacktestConfig
from quant_trade.backtest.report import BacktestReport
from quant_trade.strategy.technical.ma_cross import MACrossStrategy


FIXTURES_DIR = Path(__file__).parent / "fixtures" / "sample_daily"


def test_full_pipeline_ma_cross():
    """完整流程：CSV数据 → 回测引擎 → 绩效指标 → 报告"""
    with tempfile.TemporaryDirectory() as tmp:
        loader = DataLoader(
            csv_bundle=CsvBundle(root_dir=FIXTURES_DIR),
            store=DataStore(db_path=Path(tmp) / "test.duckdb"),
        )
        engine = BacktestEngine(
            config=BacktestConfig(
                start=date(2024, 1, 2),
                end=date(2024, 1, 3),
                initial_cash=1_000_000.0,
            ),
            data_loader=loader,
            strategy=MACrossStrategy(short_period=2, long_period=3),
        )
        result = engine.run()

        report = BacktestReport(result.snapshots, result.trades)
        summary = report.summary()
        assert "回测报告" in summary
        assert len(result.snapshots) > 0


def test_data_loader_caches():
    """数据加载器正确缓存到DuckDB"""
    with tempfile.TemporaryDirectory() as tmp:
        store = DataStore(db_path=Path(tmp) / "test.duckdb")
        loader = DataLoader(
            csv_bundle=CsvBundle(root_dir=FIXTURES_DIR),
            store=store,
        )
        bars1 = loader.load_bars(start=date(2024, 1, 2), end=date(2024, 1, 3))
        assert len(bars1) > 0

        # 验证DuckDB有数据
        cached = store.query_bars(start=date(2024, 1, 2), end=date(2024, 1, 3))
        assert len(cached) == len(bars1)
