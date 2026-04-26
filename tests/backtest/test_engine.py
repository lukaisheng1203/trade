import tempfile
from datetime import date
from pathlib import Path
from quant_trade.backtest.engine import BacktestEngine, BacktestConfig
from quant_trade.backtest.metrics import PerformanceMetrics
from quant_trade.data.csv_bundle import CsvBundle
from quant_trade.data.store import DataStore
from quant_trade.data.loader import DataLoader
from quant_trade.core.interfaces import Strategy
from quant_trade.core.models import DailySnapshot
from quant_trade.strategy.context import StrategyContext


class BuyAndHoldStrategy:
    """最简单策略：第一天全仓买入600519.SH，之后持有"""

    def init(self, ctx: StrategyContext) -> None:
        pass

    def on_bar(self, ctx: StrategyContext, bar) -> None:
        pass

    def on_day_close(self, ctx: StrategyContext, date: date) -> None:
        if not ctx.positions:
            price = ctx.portfolio.current_prices.get("600519.SH", 0)
            if price > 0:
                max_shares = int(ctx.cash / (price * 100)) * 100
                if max_shares > 0:
                    ctx.buy("600519.SH", max_shares)


FIXTURES_DIR = Path(__file__).parent.parent / "fixtures" / "sample_daily"


def test_engine_runs():
    from quant_trade.data.csv_bundle import CsvBundle
    from quant_trade.data.store import DataStore
    from quant_trade.data.loader import DataLoader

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
            strategy=BuyAndHoldStrategy(),
        )
        result = engine.run()
        assert len(result.snapshots) == 2
        assert result.snapshots[0].date == date(2024, 1, 2)


def test_backtest_result():
    from quant_trade.backtest.metrics import PerformanceMetrics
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
            strategy=BuyAndHoldStrategy(),
        )
        result = engine.run()
        metrics = PerformanceMetrics(result.snapshots)
        assert metrics.total_return is not None
