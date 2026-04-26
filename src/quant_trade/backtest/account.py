from __future__ import annotations

from datetime import date

from quant_trade.core.models import DailySnapshot, OrderSide, Position, Portfolio, TradeRecord


class Account:
    """回测账户管理：资金、持仓、成交记录"""

    COMMISSION_RATE = 0.00025  # 万2.5
    TAX_RATE = 0.001           # 千1 印花税（仅卖出）
    MIN_COMMISSION = 5.0       # 最低佣金

    def __init__(self, initial_cash: float) -> None:
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.positions: dict[str, Position] = {}
        self.trades: list[TradeRecord] = []

    def _calc_commission(self, amount: int, price: float) -> float:
        return max(amount * price * self.COMMISSION_RATE, self.MIN_COMMISSION)

    def _calc_tax(self, amount: int, price: float) -> float:
        return amount * price * self.TAX_RATE

    def buy(self, ts_code: str, amount: int, price: float, trade_date: date) -> bool:
        if amount % 100 != 0 or amount <= 0:
            return False
        commission = self._calc_commission(amount, price)
        total_cost = amount * price + commission
        if total_cost > self.cash:
            return False

        self.cash -= total_cost
        if ts_code in self.positions:
            old = self.positions[ts_code]
            new_amount = old.amount + amount
            new_cost = (old.avg_cost * old.amount + price * amount) / new_amount
            self.positions[ts_code] = Position(
                ts_code=ts_code, amount=new_amount,
                available=old.available, avg_cost=new_cost,
            )
        else:
            self.positions[ts_code] = Position(
                ts_code=ts_code, amount=amount, available=0, avg_cost=price,
            )

        self.trades.append(TradeRecord(
            ts_code=ts_code, side=OrderSide.BUY, amount=amount,
            price=price, commission=commission, tax=0.0, trade_date=trade_date,
        ))
        return True

    def sell(self, ts_code: str, amount: int, price: float, trade_date: date) -> bool:
        if ts_code not in self.positions:
            return False
        pos = self.positions[ts_code]
        if amount > pos.available or amount <= 0:
            return False

        commission = self._calc_commission(amount, price)
        tax = self._calc_tax(amount, price)
        self.cash += amount * price - commission - tax

        if amount == pos.amount:
            del self.positions[ts_code]
        else:
            self.positions[ts_code] = Position(
                ts_code=ts_code, amount=pos.amount - amount,
                available=pos.available - amount, avg_cost=pos.avg_cost,
            )

        self.trades.append(TradeRecord(
            ts_code=ts_code, side=OrderSide.SELL, amount=amount,
            price=price, commission=commission, tax=tax, trade_date=trade_date,
        ))
        return True

    def settle_day(self) -> None:
        """新一天开始，T+1释放：所有持仓变为可卖"""
        self.positions = {
            code: Position(ts_code=code, amount=pos.amount, available=pos.amount, avg_cost=pos.avg_cost)
            for code, pos in self.positions.items()
        }

    def snapshot(self, date: date, current_prices: dict[str, float]) -> DailySnapshot:
        portfolio = Portfolio(
            cash=self.cash, positions=self.positions, current_prices=current_prices,
        )
        return DailySnapshot(
            date=date, cash=self.cash,
            position_value=portfolio.position_value,
            total_value=portfolio.total_value,
        )
