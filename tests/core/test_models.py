from datetime import date

from quant_trade.core.models import (
    Bar,
    DailySnapshot,
    Order,
    OrderSide,
    Portfolio,
    Position,
    TradeRecord,
)


def test_bar_creation():
    bar = Bar(
        ts_code="600519.SH",
        trade_date=date(2024, 1, 2),
        open=1700.0,
        high=1710.0,
        low=1690.0,
        close=1705.0,
        pre_close=1698.0,
        pct_chg=0.41,
        vol=50000.0,
        amount=850000.0,
    )
    assert bar.ts_code == "600519.SH"
    assert bar.close == 1705.0


def test_bar_immutable():
    bar = Bar(
        ts_code="600519.SH",
        trade_date=date(2024, 1, 2),
        open=1700.0,
        high=1710.0,
        low=1690.0,
        close=1705.0,
        pre_close=1698.0,
        pct_chg=0.41,
        vol=50000.0,
        amount=850000.0,
    )
    try:
        bar.close = 0
        assert False, "Should be frozen"
    except Exception:
        pass


def test_bar_from_csv_row():
    """模拟从CSV读取的一行数据创建Bar"""
    row = {
        "ts_code": "601598.SH",
        "trade_date": "20240102",
        "open": 5.24,
        "high": 5.38,
        "low": 5.22,
        "close": 5.32,
        "pre_close": 5.24,
        "change": 0.08,
        "pct_chg": 1.5267,
        "vol": 238880.88,
        "amount": 126830.513,
    }
    bar = Bar.from_csv_row(row)
    assert bar.trade_date == date(2024, 1, 2)
    assert bar.close == 5.32


def test_order_side_enum():
    assert OrderSide.BUY == "buy"
    assert OrderSide.SELL == "sell"


def test_order_creation():
    order = Order(
        ts_code="600519.SH",
        side=OrderSide.BUY,
        amount=100,
        order_date=date(2024, 1, 2),
    )
    assert order.price is None  # 市价单
    assert order.amount == 100


def test_position_t_plus_1():
    pos = Position(
        ts_code="600519.SH",
        amount=200,
        available=100,
        avg_cost=1700.0,
    )
    assert pos.available == 100  # 当日买入的100股不可卖
    assert pos.amount == 200


def test_portfolio_total_value():
    portfolio = Portfolio(
        cash=100000.0,
        positions={
            "600519.SH": Position(
                ts_code="600519.SH", amount=100, available=100, avg_cost=1700.0
            ),
        },
        current_prices={"600519.SH": 1705.0},
    )
    assert portfolio.position_value == 170500.0
    assert portfolio.total_value == 270500.0


def test_trade_record():
    tr = TradeRecord(
        ts_code="600519.SH",
        side=OrderSide.BUY,
        amount=100,
        price=1700.0,
        commission=5.0,
        tax=0.0,
        trade_date=date(2024, 1, 2),
    )
    assert tr.total_cost == 170005.0


def test_daily_snapshot():
    snap = DailySnapshot(
        date=date(2024, 1, 2),
        cash=100000.0,
        position_value=170500.0,
        total_value=270500.0,
    )
    assert snap.total_value == 270500.0
