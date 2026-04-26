from __future__ import annotations

from datetime import date
from pathlib import Path

import duckdb
import pandas as pd

from quant_trade.core.models import Bar

_TABLE_NAME = "daily_bars"


class DataStore:
    """DuckDB本地存储，用于缓存日线数据"""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._con = duckdb.connect(str(self.db_path))
        self._ensure_table()

    def _ensure_table(self) -> None:
        self._con.execute(f"""
            CREATE TABLE IF NOT EXISTS {_TABLE_NAME} (
                ts_code VARCHAR,
                trade_date DATE,
                open DOUBLE,
                high DOUBLE,
                low DOUBLE,
                close DOUBLE,
                pre_close DOUBLE,
                pct_chg DOUBLE,
                vol DOUBLE,
                amount DOUBLE,
                PRIMARY KEY (ts_code, trade_date)
            )
        """)

    def save_bars(self, bars: list[Bar]) -> None:
        if not bars:
            return
        df = pd.DataFrame([b.model_dump() for b in bars])
        self._con.execute(f"""
            INSERT OR REPLACE INTO {_TABLE_NAME}
            SELECT * FROM df
        """)

    def query_bars(
        self,
        ts_codes: list[str] | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> list[Bar]:
        conditions: list[str] = []
        if ts_codes:
            codes_str = ", ".join(f"'{c}'" for c in ts_codes)
            conditions.append(f"ts_code IN ({codes_str})")
        if start:
            conditions.append(f"trade_date >= '{start.isoformat()}'")
        if end:
            conditions.append(f"trade_date <= '{end.isoformat()}'")
        where = " WHERE " + " AND ".join(conditions) if conditions else ""
        df = self._con.execute(
            f"SELECT * FROM {_TABLE_NAME}{where} ORDER BY trade_date, ts_code"
        ).fetchdf()
        return [
            Bar(
                ts_code=row["ts_code"],
                trade_date=row["trade_date"].date() if hasattr(row["trade_date"], "date") else row["trade_date"],
                open=row["open"], high=row["high"], low=row["low"], close=row["close"],
                pre_close=row["pre_close"], pct_chg=row["pct_chg"],
                vol=row["vol"], amount=row["amount"],
            )
            for _, row in df.iterrows()
        ]

    def list_trade_dates(self, start: date, end: date) -> list[date]:
        df = self._con.execute(f"""
            SELECT DISTINCT trade_date FROM {_TABLE_NAME}
            WHERE trade_date >= '{start.isoformat()}' AND trade_date <= '{end.isoformat()}'
            ORDER BY trade_date
        """).fetchdf()
        return [
            row["trade_date"].date() if hasattr(row["trade_date"], "date") else row["trade_date"]
            for _, row in df.iterrows()
        ]

    def close(self) -> None:
        self._con.close()

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass
