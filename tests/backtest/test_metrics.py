from datetime import date
from quant_trade.backtest.metrics import PerformanceMetrics
from quant_trade.core.models import DailySnapshot


def _snapshots() -> list[DailySnapshot]:
    return [
        DailySnapshot(date=date(2024, 1, 2), cash=500000.0, position_value=500000.0, total_value=1000000.0),
        DailySnapshot(date=date(2024, 1, 3), cash=500000.0, position_value=510000.0, total_value=1010000.0),
        DailySnapshot(date=date(2024, 1, 4), cash=500000.0, position_value=490000.0, total_value=990000.0),
        DailySnapshot(date=date(2024, 1, 5), cash=500000.0, position_value=520000.0, total_value=1020000.0),
    ]


def test_total_return():
    metrics = PerformanceMetrics(_snapshots())
    assert abs(metrics.total_return - 0.02) < 0.0001  # 2%


def test_annualized_return():
    metrics = PerformanceMetrics(_snapshots())
    assert metrics.annualized_return is not None


def test_max_drawdown():
    metrics = PerformanceMetrics(_snapshots())
    # 峰值1010000 → 谷底990000
    assert abs(metrics.max_drawdown - 0.0198) < 0.001


def test_sharpe_ratio():
    metrics = PerformanceMetrics(_snapshots())
    assert isinstance(metrics.sharpe_ratio, float)


def test_win_rate():
    metrics = PerformanceMetrics(_snapshots())
    assert metrics.win_rate == 2 / 3  # 3次日收益，2正1负


def test_calmar_ratio():
    metrics = PerformanceMetrics(_snapshots())
    assert metrics.calmar_ratio is not None
