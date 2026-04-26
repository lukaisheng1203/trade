from quant_trade.data.symbols import StockInfo, StockUniverse


def test_stock_info_creation():
    info = StockInfo(
        ts_code="600519.SH",
        name="贵州茅台",
        industry="白酒",
        list_status="L",
    )
    assert info.is_st is False


def test_stock_info_st_detection():
    info = StockInfo(ts_code="000001.SZ", name="ST平安", industry="银行", list_status="L")
    assert info.is_st is True


def test_stock_info_delisted():
    info = StockInfo(ts_code="600002.SH", name="退市股票", industry="其他", list_status="D")
    assert info.is_listed is False


def test_stock_universe_filter_st():
    universe = StockUniverse(stocks=[
        StockInfo(ts_code="600519.SH", name="贵州茅台", industry="白酒", list_status="L"),
        StockInfo(ts_code="000001.SZ", name="ST平安", industry="银行", list_status="L"),
        StockInfo(ts_code="600002.SH", name="退市股", industry="其他", list_status="D"),
    ])
    tradable = universe.tradable_codes()
    assert "600519.SH" in tradable
    assert "000001.SZ" not in tradable  # ST
    assert "600002.SH" not in tradable  # 退市
