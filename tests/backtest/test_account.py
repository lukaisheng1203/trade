from datetime import date
from quant_trade.backtest.account import Account
from quant_trade.core.models import OrderSide, Order


def test_account_initial():
    acc = Account(initial_cash=1_000_000.0)
    assert acc.cash == 1_000_000.0
    assert len(acc.positions) == 0


def test_account_buy():
    acc = Account(initial_cash=1_000_000.0)
    acc.buy(ts_code="600519.SH", amount=100, price=1700.0, trade_date=date(2024, 1, 2))
    assert acc.cash < 1_000_000.0
    assert acc.positions["600519.SH"].amount == 100
    assert acc.positions["600519.SH"].available == 0  # T+1


def test_account_sell():
    acc = Account(initial_cash=1_000_000.0)
    acc.buy(ts_code="600519.SH", amount=100, price=1700.0, trade_date=date(2024, 1, 2))
    acc.settle_day()  # 新的一天，T+1释放
    acc.sell(ts_code="600519.SH", amount=100, price=1710.0, trade_date=date(2024, 1, 3))
    assert "600519.SH" not in acc.positions
    assert acc.cash > 1_000_000.0  # 盈利


def test_account_cannot_sell_t_plus_1():
    acc = Account(initial_cash=1_000_000.0)
    acc.buy(ts_code="600519.SH", amount=100, price=1700.0, trade_date=date(2024, 1, 2))
    result = acc.sell(ts_code="600519.SH", amount=100, price=1710.0, trade_date=date(2024, 1, 2))
    assert result is False  # T+1不可卖


def test_account_round_lot():
    acc = Account(initial_cash=1_000_000.0)
    acc.buy(ts_code="600519.SH", amount=50, price=1700.0, trade_date=date(2024, 1, 2))
    assert "600519.SH" not in acc.positions  # 非100整数倍拒绝


def test_account_commission():
    """手续费：买入万2.5，最低5元"""
    acc = Account(initial_cash=1_000_000.0)
    acc.buy(ts_code="601598.SH", amount=100, price=5.0, trade_date=date(2024, 1, 2))
    commission = 5.0 * 100 * 0.00025
    expected_cash = 1_000_000.0 - 5.0 * 100 - max(commission, 5.0)
    assert abs(acc.cash - expected_cash) < 0.01


def test_account_snapshot():
    acc = Account(initial_cash=1_000_000.0)
    acc.buy(ts_code="600519.SH", amount=100, price=1700.0, trade_date=date(2024, 1, 2))
    snap = acc.snapshot(date=date(2024, 1, 2), current_prices={"600519.SH": 1705.0})
    assert snap.position_value == 170500.0
    assert snap.date == date(2024, 1, 2)
