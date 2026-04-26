from datetime import date
from quant_trade.backtest.account import Account
from quant_trade.backtest.matcher import Matcher, MatcherConfig
from quant_trade.core.models import Bar, Order, OrderSide


def _bar(close: float = 1705.0, pct_chg: float = 0.41) -> Bar:
    return Bar(
        ts_code="600519.SH", trade_date=date(2024, 1, 2),
        open=1700.0, high=1710.0, low=1690.0, close=close,
        pre_close=1698.0, pct_chg=pct_chg, vol=50000.0, amount=850000.0,
    )


def test_matcher_market_order_buy():
    acc = Account(initial_cash=1_000_000.0)
    matcher = Matcher()
    order = Order(ts_code="600519.SH", side=OrderSide.BUY, amount=100, order_date=date(2024, 1, 2))
    result = matcher.match(order, _bar(), acc)
    assert result is True
    assert "600519.SH" in acc.positions


def test_matcher_market_order_sell():
    acc = Account(initial_cash=1_000_000.0)
    acc.buy(ts_code="600519.SH", amount=100, price=1700.0, trade_date=date(2024, 1, 1))
    acc.settle_day()
    matcher = Matcher()
    order = Order(ts_code="600519.SH", side=OrderSide.SELL, amount=100, order_date=date(2024, 1, 2))
    result = matcher.match(order, _bar(), acc)
    assert result is True


def test_matcher_limit_up_blocked():
    """涨停股不可买入"""
    acc = Account(initial_cash=1_000_000.0)
    config = MatcherConfig(block_limit_up=True)
    matcher = Matcher(config=config)
    order = Order(ts_code="600519.SH", side=OrderSide.BUY, amount=100, order_date=date(2024, 1, 2))
    result = matcher.match(order, _bar(close=10.99, pct_chg=10.0), acc)
    assert result is False


def test_matcher_limit_down_blocked():
    """跌停股不可卖出"""
    acc = Account(initial_cash=1_000_000.0)
    acc.buy(ts_code="600519.SH", amount=100, price=1700.0, trade_date=date(2024, 1, 1))
    acc.settle_day()
    config = MatcherConfig(block_limit_down=True)
    matcher = Matcher(config=config)
    order = Order(ts_code="600519.SH", side=OrderSide.SELL, amount=100, order_date=date(2024, 1, 2))
    result = matcher.match(order, _bar(close=1530.0, pct_chg=-10.0), acc)
    assert result is False


def test_matcher_slippage():
    """滑点：买入价 = close * (1 + slippage)"""
    acc = Account(initial_cash=1_000_000.0)
    config = MatcherConfig(slippage=0.001)
    matcher = Matcher(config=config)
    order = Order(ts_code="600519.SH", side=OrderSide.BUY, amount=100, order_date=date(2024, 1, 2))
    result = matcher.match(order, _bar(close=1705.0), acc)
    assert result is True
    expected_price = 1705.0 * 1.001
    assert abs(acc.positions["600519.SH"].avg_cost - expected_price) < 0.01
