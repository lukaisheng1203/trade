from datetime import date

from quant_trade.core.interfaces import DataSource, Strategy


def test_data_source_protocol():
    class FakeDataSource:
        def load_bars(self, ts_codes: list[str], start: date, end: date) -> list:
            return []

    ds = FakeDataSource()
    assert callable(ds.load_bars)


def test_strategy_protocol():
    class FakeStrategy:
        def init(self, ctx) -> None:
            pass

        def on_bar(self, ctx, bar) -> None:
            pass

        def on_day_close(self, ctx, date) -> None:
            pass

    s = FakeStrategy()
    assert callable(s.on_bar)
