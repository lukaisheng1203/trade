from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    csv_data_root: Path = Path("D:/_trea_project/Tusharedata/data/optimized_daily")
    duckdb_path: Path = Path("data/cache.duckdb")
    initial_cash: float = 1_000_000.0

    model_config = {"env_prefix": "QT_", "env_file": ".env"}
