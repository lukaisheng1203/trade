from __future__ import annotations

import pandas as pd
from pathlib import Path

from quant_trade.backtest.metrics import PerformanceMetrics
from quant_trade.core.models import DailySnapshot, TradeRecord


class BacktestReport:
    """生成回测报告"""

    def __init__(
        self,
        snapshots: list[DailySnapshot],
        trades: list[TradeRecord],
    ) -> None:
        self.snapshots = snapshots
        self.trades = trades
        self.metrics = PerformanceMetrics(snapshots)

    def summary(self) -> str:
        m = self.metrics.summary()
        lines = [
            "===== 回测报告 =====",
            f"总收益率:   {m['total_return']:.2%}",
            f"年化收益率: {m['annualized_return']:.2%}" if m["annualized_return"] is not None else "年化收益率: N/A",
            f"最大回撤:   {m['max_drawdown']:.2%}",
            f"夏普比率:   {m['sharpe_ratio']:.2f}",
            f"胜率:       {m['win_rate']:.2%}",
            f"Calmar比率: {m['calmar_ratio']:.2f}" if m["calmar_ratio"] is not None else "Calmar比率: N/A",
            f"交易次数:   {len(self.trades)}",
            f"回测天数:   {len(self.snapshots)}",
        ]
        return "\n".join(lines)

    def save_trades_csv(self, path: Path) -> None:
        if not self.trades:
            return
        df = pd.DataFrame([t.model_dump() for t in self.trades])
        df.to_csv(path, index=False)

    def save_snapshots_csv(self, path: Path) -> None:
        if not self.snapshots:
            return
        df = pd.DataFrame([s.model_dump() for s in self.snapshots])
        df.to_csv(path, index=False)
