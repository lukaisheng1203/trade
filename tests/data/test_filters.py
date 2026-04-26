from datetime import date
from quant_trade.core.models import Bar
from quant_trade.data.symbols import StockInfo, StockUniverse
from quant_trade.data.filters import TradableFilter


def _bars() -> list[Bar]:
    return [
        Bar(ts_code="600519.SH", trade_date=date(2024, 1, 2), open=1700.0, high=1710.0, low=1690.0, close=1705.0, pre_close=1698.0, pct_chg=0.41, vol=50000.0, amount=850000.0),
        Bar(ts_code="000001.SZ", trade_date=date(2024, 1, 2), open=10.5, high=10.6, low=10.4, close=10.55, pre_close=10.5, pct_chg=0.48, vol=100000.0, amount=1055000.0),
        Bar(ts_code="601598.SH", trade_date=date(2024, 1, 2), open=5.24, high=5.38, low=5.22, close=5.32, pre_close=5.24, pct_chg=1.53, vol=238880.88, amount=126830.513),
        Bar(ts_code="300001.SZ", trade_date=date(2024, 1, 2), open=20.0, high=24.0, low=20.0, close=24.0, pre_close=20.0, pct_chg=20.0, vol=50000.0, amount=1000000.0),
        Bar(ts_code="688001.SH", trade_date=date(2024, 1, 2), open=50.0, high=60.0, low=50.0, close=60.0, pre_close=50.0, pct_chg=20.0, vol=30000.0, amount=1500000.0),
    ]


def test_filter_suspended():
    """停牌股（vol=0）应被过滤"""
    bars = _bars()
    bars.append(Bar(ts_code="000002.SZ", trade_date=date(2024, 1, 2), open=0, high=0, low=0, close=10.0, pre_close=10.0, pct_chg=0.0, vol=0.0, amount=0.0))
    filter = TradableFilter()
    result = filter.apply(bars)
    codes = {b.ts_code for b in result}
    assert "000002.SZ" not in codes


def test_filter_limit_up():
    """涨停股不应被买入（普通股>=9.9%, 科创板/创业板>=19.9%）"""
    bars = _bars()
    filter = TradableFilter()
    result = filter.apply(bars, exclude_limit_up=True)
    codes = {b.ts_code for b in result}
    assert "300001.SZ" not in codes  # 创业板10%涨停
    assert "688001.SH" not in codes  # 科创板20%涨停
    assert "600519.SH" in codes


def test_filter_with_universe():
    """结合StockUniverse过滤ST和退市"""
    universe = StockUniverse(stocks=[
        StockInfo(ts_code="600519.SH", name="贵州茅台", industry="白酒", list_status="L"),
        StockInfo(ts_code="000001.SZ", name="ST平安", industry="银行", list_status="L"),
        StockInfo(ts_code="601598.SH", name="中国外运", industry="物流", list_status="L"),
    ])
    bars = _bars()[:3]
    filter = TradableFilter(universe=universe)
    result = filter.apply(bars)
    codes = {b.ts_code for b in result}
    assert "000001.SZ" not in codes  # ST
