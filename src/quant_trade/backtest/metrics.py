from __future__ import annotations

import math

from quant_trade.core.models import DailySnapshot


class PerformanceMetrics:
    """计算回测绩效指标"""

    TRADING_DAYS_PER_YEAR = 252

    def __init__(self, snapshots: list[DailySnapshot]) -> None:
        self.snapshots = snapshots
        self._daily_returns = self._calc_daily_returns()

    def _calc_daily_returns(self) -> list[float]:
        returns: list[float] = []
        for i in range(1, len(self.snapshots)):
            prev = self.snapshots[i - 1].total_value
            curr = self.snapshots[i].total_value
            if prev > 0:
                returns.append((curr - prev) / prev)
        return returns

    @property
    def total_return(self) -> float:
        if not self.snapshots:
            return 0.0
        return (self.snapshots[-1].total_value - self.snapshots[0].total_value) / self.snapshots[0].total_value

    @property
    def annualized_return(self) -> float | None:
        if len(self.snapshots) < 2:
            return None
        n_days = len(self.snapshots) - 1
        if n_days <= 0:
            return 0.0
        return (1 + self.total_return) ** (self.TRADING_DAYS_PER_YEAR / n_days) - 1

    @property
    def max_drawdown(self) -> float:
        if not self.snapshots:
            return 0.0
        peak = self.snapshots[0].total_value
        max_dd = 0.0
        for snap in self.snapshots:
            if snap.total_value > peak:
                peak = snap.total_value
            dd = (peak - snap.total_value) / peak
            if dd > max_dd:
                max_dd = dd
        return max_dd

    @property
    def sharpe_ratio(self) -> float:
        if not self._daily_returns:
            return 0.0
        mean_r = sum(self._daily_returns) / len(self._daily_returns)
        variance = sum((r - mean_r) ** 2 for r in self._daily_returns) / len(self._daily_returns)
        std_r = math.sqrt(variance)
        if std_r == 0:
            return 0.0
        return (mean_r / std_r) * math.sqrt(self.TRADING_DAYS_PER_YEAR)

    @property
    def win_rate(self) -> float:
        if not self._daily_returns:
            return 0.0
        wins = sum(1 for r in self._daily_returns if r > 0)
        return wins / len(self._daily_returns)

    @property
    def calmar_ratio(self) -> float | None:
        ann = self.annualized_return
        mdd = self.max_drawdown
        if ann is None or mdd == 0:
            return None
        return ann / mdd

    def summary(self) -> dict[str, float | None]:
        return {
            "total_return": self.total_return,
            "annualized_return": self.annualized_return,
            "max_drawdown": self.max_drawdown,
            "sharpe_ratio": self.sharpe_ratio,
            "win_rate": self.win_rate,
            "calmar_ratio": self.calmar_ratio,
        }
