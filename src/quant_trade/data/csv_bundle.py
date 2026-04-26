from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from quant_trade.core.models import Bar


class CsvBundle:
    """读取按年份/日期组织的CSV文件（Tushare格式）"""

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = Path(root_dir)

    def _csv_path(self, trade_date: date) -> Path:
        filename = trade_date.strftime("%Y%m%d") + ".csv"
        return self.root_dir / str(trade_date.year) / filename

    def load_date(self, trade_date: date, ts_codes: list[str] | None = None) -> list[Bar]:
        path = self._csv_path(trade_date)
        if not path.exists():
            return []
        df = pd.read_csv(path, dtype=str)
        if ts_codes:
            df = df[df["ts_code"].isin(ts_codes)]
        return [Bar.from_csv_row(row.to_dict()) for _, row in df.iterrows()]

    def load_range(
        self,
        start: date,
        end: date,
        ts_codes: list[str] | None = None,
    ) -> list[Bar]:
        all_bars: list[Bar] = []
        for trade_date in self.list_trade_dates(year=start.year):
            if trade_date < start or trade_date > end:
                continue
            all_bars.extend(self.load_date(trade_date, ts_codes=ts_codes))
        if end.year != start.year:
            for year in range(start.year + 1, end.year + 1):
                for trade_date in self.list_trade_dates(year=year):
                    if trade_date > end:
                        break
                    all_bars.extend(self.load_date(trade_date, ts_codes=ts_codes))
        return all_bars

    def list_trade_dates(self, year: int) -> list[date]:
        year_dir = self.root_dir / str(year)
        if not year_dir.exists():
            return []
        dates: list[date] = []
        for csv_file in sorted(year_dir.glob("*.csv")):
            date_str = csv_file.stem
            try:
                d = date(int(date_str[:4]), int(date_str[4:6]), int(date_str[6:8]))
                dates.append(d)
            except ValueError:
                continue
        return dates
