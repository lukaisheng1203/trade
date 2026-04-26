from __future__ import annotations

from datetime import date

from quant_trade.core.models import Bar
from quant_trade.strategy.context import StrategyContext


def sma(values: list[float], period: int) -> float | None:
    if len(values) < period:
        return None
    return sum(values[-period:]) / period


class MACrossStrategy:
    """双均线交叉策略：短均线上穿长均线买入，下穿卖出"""

    def __init__(self, short_period: int = 5, long_period: int = 20) -> None:
        self.short_period = short_period
        self.long_period = long_period
        self._closes: dict[str, list[float]] = {}
        self._prev_short: dict[str, float | None] = {}
        self._prev_long: dict[str, float | None] = {}

    def init(self, ctx: StrategyContext) -> None:
        pass

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        code = bar.ts_code
        if code not in self._closes:
            self._closes[code] = []
        self._closes[code].append(bar.close)

        closes = self._closes[code]
        short_ma = sma(closes, self.short_period)
        long_ma = sma(closes, self.long_period)

        if short_ma is None or long_ma is None:
            self._prev_short[code] = short_ma
            self._prev_long[code] = long_ma
            return

        prev_short = self._prev_short.get(code)
        prev_long = self._prev_long.get(code)

        if prev_short is not None and prev_long is not None:
            # 金叉：短均线上穿长均线
            if prev_short <= prev_long and short_ma > long_ma:
                if code not in ctx.positions:
                    max_shares = int(ctx.cash / (bar.close * 100)) * 100
                    if max_shares >= 100:
                        ctx.buy(code, max_shares)

            # 死叉：短均线下穿长均线
            elif prev_short >= prev_long and short_ma < long_ma:
                if code in ctx.positions:
                    pos = ctx.positions[code]
                    ctx.sell(code, pos.available)

        self._prev_short[code] = short_ma
        self._prev_long[code] = long_ma

    def on_day_close(self, ctx: StrategyContext, date: date) -> None:
        pass
