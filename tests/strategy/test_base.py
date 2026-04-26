from datetime import date
from quant_trade.strategy.context import StrategyContext
from quant_trade.core.models import Order, OrderSide


def test_context_buy_generates_order():
    ctx = StrategyContext(current_date=date(2024, 1, 2))
    ctx.buy("600519.SH", 100)
    orders = ctx.pending_orders()
    assert len(orders) == 1
    assert orders[0].ts_code == "600519.SH"
    assert orders[0].side == OrderSide.BUY
    assert orders[0].amount == 100


def test_context_sell_generates_order():
    ctx = StrategyContext(current_date=date(2024, 1, 2))
    ctx.sell("600519.SH", 100)
    orders = ctx.pending_orders()
    assert len(orders) == 1
    assert orders[0].side == OrderSide.SELL


def test_context_clear_orders():
    ctx = StrategyContext(current_date=date(2024, 1, 2))
    ctx.buy("600519.SH", 100)
    ctx.clear_orders()
    assert len(ctx.pending_orders()) == 0
