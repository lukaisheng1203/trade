# A股量化交易框架 MVP 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现A股量化交易框架MVP（Phase 1-3），支持CSV数据加载、完整回测流程、技术指标和因子选股策略。

**Architecture:** 轻量模块化架构，core定义数据模型与接口，data层屏蔽多数据源差异，backtest引擎模拟A股交易规则，strategy层通过Protocol定义策略契约。模块间通过简洁接口组合，不依赖事件总线。

**Tech Stack:** Python 3.11+, Pydantic v2, DuckDB, pandas, pytest, matplotlib, plotly

---

## 文件结构

```
quant-trade/
├── pyproject.toml
├── src/
│   └── quant_trade/
│       ├── __init__.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── models.py          # Bar, Order, Position, Portfolio, TradeRecord, DailySnapshot
│       │   └── interfaces.py      # DataSource, Strategy 协议
│       ├── data/
│       │   ├── __init__.py
│       │   ├── csv_bundle.py      # 按日CSV文件读取
│       │   ├── store.py           # DuckDB本地存储
│       │   ├── symbols.py         # 股票基本信息（名称、行业、上市状态）
│       │   ├── filters.py         # ST/停牌/退市过滤器
│       │   └── loader.py          # 统一数据加载接口
│       ├── backtest/
│       │   ├── __init__.py
│       │   ├── account.py         # 账户管理（资金、持仓、成交记录）
│       │   ├── matcher.py         # A股订单撮合（T+1、手续费、涨跌停）
│       │   ├── engine.py          # 回测主循环
│       │   ├── metrics.py         # 绩效指标计算
│       │   └── report.py          # 回测报告生成
│       ├── strategy/
│       │   ├── __init__.py
│       │   ├── base.py            # 策略注册与发现
│       │   ├── context.py         # 策略上下文
│       │   ├── technical/
│       │   │   ├── __init__.py
│       │   │   └── ma_cross.py    # 均线交叉策略
│       │   └── factor/
│       │       ├── __init__.py
│       │       └── multi_factor.py # 多因子选股策略
│       └── config/
│           ├── __init__.py
│           └── settings.py        # 全局配置
├── tests/
│   ├── __init__.py
│   ├── conftest.py                # 共享fixtures
│   ├── core/
│   │   ├── __init__.py
│   │   └── test_models.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── test_csv_bundle.py
│   │   ├── test_store.py
│   │   ├── test_symbols.py
│   │   ├── test_filters.py
│   │   └── test_loader.py
│   ├── backtest/
│   │   ├── __init__.py
│   │   ├── test_account.py
│   │   ├── test_matcher.py
│   │   ├── test_engine.py
│   │   └── test_metrics.py
│   └── strategy/
│       ├── __init__.py
│       └── test_ma_cross.py
└── tests/fixtures/
    └── sample_daily/
        └── 2024/
            ├── 20240102.csv
            └── 20240103.csv
```

---

### Task 1: 项目脚手架

**Files:**
- Create: `pyproject.toml`
- Create: `src/quant_trade/__init__.py`
- Create: `src/quant_trade/core/__init__.py`
- Create: `src/quant_trade/data/__init__.py`
- Create: `src/quant_trade/backtest/__init__.py`
- Create: `src/quant_trade/strategy/__init__.py`
- Create: `src/quant_trade/config/__init__.py`
- Create: `tests/__init__.py`
- Create: `tests/conftest.py`

- [ ] **Step 1: 创建 pyproject.toml**

```toml
[project]
name = "quant-trade"
version = "0.1.0"
description = "A股量化交易框架"
requires-python = ">=3.11"
dependencies = [
    "pydantic>=2.0",
    "pydantic-settings>=2.0",
    "duckdb>=0.10",
    "pandas>=2.0",
    "matplotlib>=3.8",
    "plotly>=5.18",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-cov>=4.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/quant_trade"]

[tool.pytest.ini_options]
testpaths = ["tests"]
```

- [ ] **Step 2: 创建包结构**

```bash
mkdir -p src/quant_trade/core
mkdir -p src/quant_trade/data
mkdir -p src/quant_trade/backtest
mkdir -p src/quant_trade/strategy/technical
mkdir -p src/quant_trade/strategy/factor
mkdir -p src/quant_trade/config
mkdir -p tests/core
mkdir -p tests/data
mkdir -p tests/backtest
mkdir -p tests/strategy
mkdir -p tests/fixtures/sample_daily/2024
```

- [ ] **Step 3: 创建 __init__.py 文件**

每个 `__init__.py` 初始为空：
```python
# src/quant_trade/__init__.py
# src/quant_trade/core/__init__.py
# src/quant_trade/data/__init__.py
# src/quant_trade/backtest/__init__.py
# src/quant_trade/strategy/__init__.py
# src/quant_trade/strategy/technical/__init__.py
# src/quant_trade/strategy/factor/__init__.py
# src/quant_trade/config/__init__.py
# tests/__init__.py
# tests/core/__init__.py
# tests/data/__init__.py
# tests/backtest/__init__.py
# tests/strategy/__init__.py
```

- [ ] **Step 4: 创建 tests/conftest.py**

```python
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / "fixtures"
```

- [ ] **Step 5: 安装依赖并验证**

```bash
cd D:/_trea_project/quant-trade
pip install -e ".[dev]"
python -c "import quant_trade; print('OK')"
```
Expected: `OK`

- [ ] **Step 6: Commit**

```bash
git init
git add pyproject.toml src/ tests/conftest.py tests/__init__.py tests/core/__init__.py tests/data/__init__.py tests/backtest/__init__.py tests/strategy/__init__.py
git commit -m "chore: project scaffolding with pyproject.toml and package structure"
```

---

### Task 2: 核心数据模型

**Files:**
- Create: `src/quant_trade/core/models.py`
- Create: `tests/core/test_models.py`

- [ ] **Step 1: 写失败测试 — Bar 模型**

```python
# tests/core/test_models.py
from datetime import date
from quant_trade.core.models import Bar, OrderSide, Order, Position, Portfolio, TradeRecord, DailySnapshot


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
        open=1700.0, high=1710.0, low=1690.0, close=1705.0,
        pre_close=1698.0, pct_chg=0.41, vol=50000.0, amount=850000.0,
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
        "open": 5.24, "high": 5.38, "low": 5.22, "close": 5.32,
        "pre_close": 5.24, "change": 0.08, "pct_chg": 1.5267,
        "vol": 238880.88, "amount": 126830.513,
    }
    bar = Bar.from_csv_row(row)
    assert bar.trade_date == date(2024, 1, 2)
    assert bar.close == 5.32
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/core/test_models.py -v
```
Expected: FAIL — `ImportError: cannot import name 'Bar'`

- [ ] **Step 3: 实现 Bar 模型**

```python
# src/quant_trade/core/models.py
from __future__ import annotations

from datetime import date
from enum import Enum
from pydantic import BaseModel, ConfigDict


class Bar(BaseModel):
    model_config = ConfigDict(frozen=True)

    ts_code: str
    trade_date: date
    open: float
    high: float
    low: float
    close: float
    pre_close: float
    pct_chg: float
    vol: float
    amount: float

    @classmethod
    def from_csv_row(cls, row: dict[str, str | float]) -> Bar:
        trade_date_str = str(row["trade_date"])
        return cls(
            ts_code=str(row["ts_code"]),
            trade_date=date(int(trade_date_str[:4]), int(trade_date_str[4:6]), int(trade_date_str[6:8])),
            open=float(row["open"]),
            high=float(row["high"]),
            low=float(row["low"]),
            close=float(row["close"]),
            pre_close=float(row["pre_close"]),
            pct_chg=float(row["pct_chg"]),
            vol=float(row["vol"]),
            amount=float(row["amount"]),
        )
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/core/test_models.py -v
```
Expected: 3 passed

- [ ] **Step 5: 写失败测试 — Order, Position, Portfolio**

```python
# 追加到 tests/core/test_models.py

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
            "600519.SH": Position(ts_code="600519.SH", amount=100, available=100, avg_cost=1700.0),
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
```

- [ ] **Step 6: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/core/test_models.py::test_order_side_enum -v
```
Expected: FAIL — `ImportError: cannot import name 'OrderSide'`

- [ ] **Step 7: 实现 Order, Position, Portfolio, TradeRecord, DailySnapshot**

追加到 `src/quant_trade/core/models.py`：

```python
class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"


class Order(BaseModel):
    model_config = ConfigDict(frozen=True)

    ts_code: str
    side: OrderSide
    amount: int
    price: float | None = None
    order_date: date


class Position(BaseModel):
    model_config = ConfigDict(frozen=True)

    ts_code: str
    amount: int
    available: int
    avg_cost: float


class Portfolio(BaseModel):
    model_config = ConfigDict(frozen=True)

    cash: float
    positions: dict[str, Position]
    current_prices: dict[str, float]

    @property
    def position_value(self) -> float:
        return sum(
            self.current_prices.get(ts_code, pos.avg_cost) * pos.amount
            for ts_code, pos in self.positions.items()
        )

    @property
    def total_value(self) -> float:
        return self.cash + self.position_value


class TradeRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    ts_code: str
    side: OrderSide
    amount: int
    price: float
    commission: float
    tax: float
    trade_date: date

    @property
    def total_cost(self) -> float:
        principal = self.price * self.amount
        if self.side == OrderSide.BUY:
            return principal + self.commission
        return principal - self.commission - self.tax


class DailySnapshot(BaseModel):
    model_config = ConfigDict(frozen=True)

    date: date
    cash: float
    position_value: float
    total_value: float
```

- [ ] **Step 8: 运行全部模型测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/core/test_models.py -v
```
Expected: 8 passed

- [ ] **Step 9: Commit**

```bash
git add src/quant_trade/core/models.py tests/core/test_models.py
git commit -m "feat: core data models — Bar, Order, Position, Portfolio, TradeRecord, DailySnapshot"
```

---

### Task 3: 核心接口定义

**Files:**
- Create: `src/quant_trade/core/interfaces.py`
- Create: `tests/core/test_interfaces.py`

- [ ] **Step 1: 写失败测试 — DataSource 协议**

```python
# tests/core/test_interfaces.py
from datetime import date
from quant_trade.core.interfaces import DataSource


def test_data_source_protocol():
    """验证实现DataSource协议的类可以被类型检查接受"""

    class FakeDataSource:
        def load_bars(self, ts_codes: list[str], start: date, end: date) -> list:
            return []

    ds = FakeDataSource()
    assert callable(ds.load_bars)


def test_strategy_protocol():
    from quant_trade.core.interfaces import Strategy

    class FakeStrategy:
        def init(self, ctx) -> None:
            pass

        def on_bar(self, ctx, bar) -> None:
            pass

        def on_day_close(self, ctx, date) -> None:
            pass

    s = FakeStrategy()
    assert callable(s.on_bar)
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/core/test_interfaces.py -v
```
Expected: FAIL — `ImportError: cannot import name 'DataSource'`

- [ ] **Step 3: 实现接口**

```python
# src/quant_trade/core/interfaces.py
from __future__ import annotations

from datetime import date
from typing import Protocol, runtime_checkable

from quant_trade.core.models import Bar


@runtime_checkable
class DataSource(Protocol):
    def load_bars(
        self,
        ts_codes: list[str],
        start: date,
        end: date,
    ) -> list[Bar]:
        """加载指定股票在日期范围内的日线数据"""
        ...


@runtime_checkable
class Strategy(Protocol):
    def init(self, ctx) -> None:
        """策略初始化"""
        ...

    def on_bar(self, ctx, bar: Bar) -> None:
        """每根K线触发"""
        ...

    def on_day_close(self, ctx, date: date) -> None:
        """每日收盘后触发"""
        ...
```

- [ ] **Step 4: 运行测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/core/test_interfaces.py -v
```
Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add src/quant_trade/core/interfaces.py tests/core/test_interfaces.py
git commit -m "feat: core interfaces — DataSource and Strategy protocols"
```

---

### Task 4: 测试数据 fixtures

**Files:**
- Create: `tests/fixtures/sample_daily/2024/20240102.csv`
- Create: `tests/fixtures/sample_daily/2024/20240103.csv`

- [ ] **Step 1: 创建样本CSV数据**

```
# tests/fixtures/sample_daily/2024/20240102.csv
ts_code,trade_date,open,high,low,close,pre_close,change,pct_chg,vol,amount
600519.SH,20240102,1700.0,1710.0,1690.0,1705.0,1698.0,7.0,0.41,50000.0,850000.0
000001.SZ,20240102,10.5,10.6,10.4,10.55,10.5,0.05,0.48,100000.0,1055000.0
601598.SH,20240102,5.24,5.38,5.22,5.32,5.24,0.08,1.53,238880.88,126830.513
```

```
# tests/fixtures/sample_daily/2024/20240103.csv
ts_code,trade_date,open,high,low,close,pre_close,change,pct_chg,vol,amount
600519.SH,20240103,1710.0,1720.0,1700.0,1715.0,1705.0,10.0,0.59,48000.0,820000.0
000001.SZ,20240103,10.6,10.7,10.5,10.65,10.55,0.1,0.95,95000.0,1005000.0
601598.SH,20240103,5.32,5.4,5.3,5.38,5.32,0.06,1.13,200000.0,107000.0
```

- [ ] **Step 2: 验证 fixture 文件可读**

```bash
head -3 D:/_trea_project/quant-trade/tests/fixtures/sample_daily/2024/20240102.csv
```
Expected: 显示CSV头部和两行数据

- [ ] **Step 3: Commit**

```bash
git add tests/fixtures/
git commit -m "test: add sample CSV fixtures for testing"
```

---

### Task 5: CSV数据源适配器

**Files:**
- Create: `src/quant_trade/data/csv_bundle.py`
- Create: `tests/data/test_csv_bundle.py`

- [ ] **Step 1: 写失败测试 — 加载单日CSV**

```python
# tests/data/test_csv_bundle.py
from datetime import date
from pathlib import Path

from quant_trade.data.csv_bundle import CsvBundle
from quant_trade.core.models import Bar


FIXTURES_DIR = Path(__file__).parent.parent / "fixtures" / "sample_daily"


def test_load_single_day():
    bundle = CsvBundle(root_dir=FIXTURES_DIR)
    bars = bundle.load_date(date(2024, 1, 2))
    assert len(bars) == 3
    assert bars[0].ts_code == "600519.SH"
    assert bars[0].trade_date == date(2024, 1, 2)


def test_load_date_range():
    bundle = CsvBundle(root_dir=FIXTURES_DIR)
    bars = bundle.load_range(start=date(2024, 1, 2), end=date(2024, 1, 3))
    assert len(bars) == 6  # 3 stocks * 2 days


def test_load_specific_codes():
    bundle = CsvBundle(root_dir=FIXTURES_DIR)
    bars = bundle.load_range(
        start=date(2024, 1, 2),
        end=date(2024, 1, 3),
        ts_codes=["600519.SH"],
    )
    assert len(bars) == 2
    assert all(b.ts_code == "600519.SH" for b in bars)


def test_list_trade_dates():
    bundle = CsvBundle(root_dir=FIXTURES_DIR)
    dates = bundle.list_trade_dates(year=2024)
    assert date(2024, 1, 2) in dates
    assert date(2024, 1, 3) in dates
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/data/test_csv_bundle.py -v
```
Expected: FAIL — `ImportError: cannot import name 'CsvBundle'`

- [ ] **Step 3: 实现 CsvBundle**

```python
# src/quant_trade/data/csv_bundle.py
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
```

- [ ] **Step 4: 运行测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/data/test_csv_bundle.py -v
```
Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add src/quant_trade/data/csv_bundle.py tests/data/test_csv_bundle.py
git commit -m "feat: CSV data source adapter for Tushare-format daily files"
```

---

### Task 6: DuckDB 本地存储

**Files:**
- Create: `src/quant_trade/data/store.py`
- Create: `tests/data/test_store.py`

- [ ] **Step 1: 写失败测试**

```python
# tests/data/test_store.py
from datetime import date
from quant_trade.core.models import Bar
from quant_trade.data.store import DataStore


def _sample_bars() -> list[Bar]:
    return [
        Bar(ts_code="600519.SH", trade_date=date(2024, 1, 2), open=1700.0, high=1710.0, low=1690.0, close=1705.0, pre_close=1698.0, pct_chg=0.41, vol=50000.0, amount=850000.0),
        Bar(ts_code="000001.SZ", trade_date=date(2024, 1, 2), open=10.5, high=10.6, low=10.4, close=10.55, pre_close=10.5, pct_chg=0.48, vol=100000.0, amount=1055000.0),
    ]


def test_store_save_and_query(tmp_path):
    store = DataStore(db_path=tmp_path / "test.duckdb")
    store.save_bars(_sample_bars())

    bars = store.query_bars(ts_codes=["600519.SH"], start=date(2024, 1, 2), end=date(2024, 1, 2))
    assert len(bars) == 1
    assert bars[0].ts_code == "600519.SH"


def test_store_query_range(tmp_path):
    store = DataStore(db_path=tmp_path / "test.duckdb")
    store.save_bars(_sample_bars())

    bars = store.query_bars(start=date(2024, 1, 1), end=date(2024, 1, 31))
    assert len(bars) == 2


def test_store_idempotent_save(tmp_path):
    """重复写入同一天数据不会产生重复"""
    store = DataStore(db_path=tmp_path / "test.duckdb")
    store.save_bars(_sample_bars())
    store.save_bars(_sample_bars())

    bars = store.query_bars(start=date(2024, 1, 1), end=date(2024, 1, 31))
    assert len(bars) == 2


def test_store_list_dates(tmp_path):
    store = DataStore(db_path=tmp_path / "test.duckdb")
    store.save_bars(_sample_bars())

    dates = store.list_trade_dates(start=date(2024, 1, 1), end=date(2024, 1, 31))
    assert date(2024, 1, 2) in dates
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/data/test_store.py -v
```
Expected: FAIL

- [ ] **Step 3: 实现 DataStore**

```python
# src/quant_trade/data/store.py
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
            conditions.append(f"trade_date >= '{start.iso_format()}'")
        if end:
            conditions.append(f"trade_date <= '{end.iso_format()}'")
        where = " WHERE " + " AND ".join(conditions) if conditions else ""
        df = self._con.execute(f"SELECT * FROM {_TABLE_NAME}{where} ORDER BY trade_date, ts_code").fetchdf()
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
            WHERE trade_date >= '{start.iso_format()}' AND trade_date <= '{end.iso_format()}'
            ORDER BY trade_date
        """).fetchdf()
        return [row["trade_date"].date() if hasattr(row["trade_date"], "date") else row["trade_date"] for _, row in df.iterrows()]

    def close(self) -> None:
        self._con.close()

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass
```

- [ ] **Step 4: 运行测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/data/test_store.py -v
```
Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add src/quant_trade/data/store.py tests/data/test_store.py
git commit -m "feat: DuckDB local store for caching daily bar data"
```

---

### Task 7: 股票基本信息与过滤器

**Files:**
- Create: `src/quant_trade/data/symbols.py`
- Create: `src/quant_trade/data/filters.py`
- Create: `tests/data/test_symbols.py`
- Create: `tests/data/test_filters.py`

- [ ] **Step 1: 写失败测试 — symbols.py**

```python
# tests/data/test_symbols.py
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
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/data/test_symbols.py -v
```
Expected: FAIL

- [ ] **Step 3: 实现 symbols.py**

```python
# src/quant_trade/data/symbols.py
from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class StockInfo(BaseModel):
    model_config = ConfigDict(frozen=True)

    ts_code: str
    name: str
    industry: str
    list_status: str  # L=上市 D=退市 P=暂停上市

    @property
    def is_st(self) -> bool:
        return "ST" in self.name.upper()

    @property
    def is_listed(self) -> bool:
        return self.list_status == "L"


class StockUniverse:
    """股票池管理"""

    def __init__(self, stocks: list[StockInfo]) -> None:
        self._stocks = {s.ts_code: s for s in stocks}

    def get(self, ts_code: str) -> StockInfo | None:
        return self._stocks.get(ts_code)

    def tradable_codes(self) -> set[str]:
        """返回可交易股票代码：排除ST和退市"""
        return {
            code for code, info in self._stocks.items()
            if info.is_listed and not info.is_st
        }

    def all_codes(self) -> set[str]:
        return set(self._stocks.keys())

    def filter_by_industry(self, industry: str) -> list[StockInfo]:
        return [s for s in self._stocks.values() if s.industry == industry]
```

- [ ] **Step 4: 运行 symbols 测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/data/test_symbols.py -v
```
Expected: 4 passed

- [ ] **Step 5: 写失败测试 — filters.py**

```python
# tests/data/test_filters.py
from datetime import date
from quant_trade.core.models import Bar
from quant_trade.data.symbols import StockInfo, StockUniverse
from quant_trade.data.filters import TradableFilter


def _bars() -> list[Bar]:
    return [
        Bar(ts_code="600519.SH", trade_date=date(2024, 1, 2), open=1700.0, high=1710.0, low=1690.0, close=1705.0, pre_close=1698.0, pct_chg=0.41, vol=50000.0, amount=850000.0),
        Bar(ts_code="000001.SZ", trade_date=date(2024, 1, 2), open=10.5, high=10.6, low=10.4, close=10.55, pre_close=10.5, pct_chg=0.48, vol=100000.0, amount=1055000.0),
        Bar(ts_code="601598.SH", trade_date=date(2024, 1, 2), open=5.24, high=5.38, low=5.22, close=5.32, pre_close=5.24, pct_chg=1.53, vol=238880.88, amount=126830.513),
        Bar(ts_code="300001.SZ", trade_date=date(2024, 1, 2), open=20.0, high=22.0, low=20.0, close=22.0, pre_close=20.0, pct_chg=10.0, vol=50000.0, amount=1000000.0),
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
```

- [ ] **Step 6: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/data/test_filters.py -v
```
Expected: FAIL

- [ ] **Step 7: 实现 filters.py**

```python
# src/quant_trade/data/filters.py
from __future__ import annotations

from quant_trade.core.models import Bar
from quant_trade.data.symbols import StockUniverse


def _is_kcb(ts_code: str) -> bool:
    """科创板：688xxx.SH"""
    return ts_code.startswith("688") and ts_code.endswith(".SH")


def _is_cyb(ts_code: str) -> bool:
    """创业板：300xxx.SZ 或 301xxx.SZ"""
    return (ts_code.startswith("300") or ts_code.startswith("301")) and ts_code.endswith(".SZ")


def _limit_up_threshold(ts_code: str) -> float:
    if _is_kcb(ts_code) or _is_cyb(ts_code):
        return 19.9
    return 9.9


class TradableFilter:
    """过滤不可交易的股票"""

    def __init__(self, universe: StockUniverse | None = None) -> None:
        self.universe = universe

    def apply(
        self,
        bars: list[Bar],
        exclude_limit_up: bool = False,
        exclude_limit_down: bool = False,
    ) -> list[Bar]:
        result: list[Bar] = []
        universe_tradable = self.universe.tradable_codes() if self.universe else None
        for bar in bars:
            if bar.vol == 0 and bar.amount == 0:
                continue
            if universe_tradable is not None and bar.ts_code not in universe_tradable:
                continue
            if exclude_limit_up and bar.pct_chg >= _limit_up_threshold(bar.ts_code):
                continue
            if exclude_limit_down and bar.pct_chg <= -_limit_up_threshold(bar.ts_code):
                continue
            result.append(bar)
        return result
```

- [ ] **Step 8: 运行 filters 测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/data/test_filters.py -v
```
Expected: 3 passed

- [ ] **Step 9: Commit**

```bash
git add src/quant_trade/data/symbols.py src/quant_trade/data/filters.py tests/data/test_symbols.py tests/data/test_filters.py
git commit -m "feat: stock info, universe, and tradable filters (ST/suspended/delisted/limit)"
```

---

### Task 8: 统一数据加载器

**Files:**
- Create: `src/quant_trade/data/loader.py`
- Create: `tests/data/test_loader.py`

- [ ] **Step 1: 写失败测试**

```python
# tests/data/test_loader.py
from datetime import date
from pathlib import Path
from quant_trade.data.loader import DataLoader
from quant_trade.data.csv_bundle import CsvBundle
from quant_trade.data.store import DataStore


FIXTURES_DIR = Path(__file__).parent.parent / "fixtures" / "sample_daily"


def test_loader_from_csv(tmp_path):
    loader = DataLoader(
        csv_bundle=CsvBundle(root_dir=FIXTURES_DIR),
        store=DataStore(db_path=tmp_path / "test.duckdb"),
    )
    bars = loader.load_bars(ts_codes=["600519.SH"], start=date(2024, 1, 2), end=date(2024, 1, 3))
    assert len(bars) == 2
    assert bars[0].ts_code == "600519.SH"


def test_loader_caches_to_store(tmp_path):
    """第二次加载应从DuckDB读取（不再访问CSV）"""
    store = DataStore(db_path=tmp_path / "test.duckdb")
    loader = DataLoader(
        csv_bundle=CsvBundle(root_dir=FIXTURES_DIR),
        store=store,
    )
    bars1 = loader.load_bars(ts_codes=["600519.SH"], start=date(2024, 1, 2), end=date(2024, 1, 3))

    # 第二次用空CSV目录，应仍能从DuckDB读取
    loader2 = DataLoader(
        csv_bundle=CsvBundle(root_dir=tmp_path / "nonexistent"),
        store=store,
    )
    bars2 = loader2.load_bars(ts_codes=["600519.SH"], start=date(2024, 1, 2), end=date(2024, 1, 3))
    assert len(bars2) == 2
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/data/test_loader.py -v
```
Expected: FAIL

- [ ] **Step 3: 实现 DataLoader**

```python
# src/quant_trade/data/loader.py
from __future__ import annotations

from datetime import date

from quant_trade.core.models import Bar
from quant_trade.data.csv_bundle import CsvBundle
from quant_trade.data.store import DataStore


class DataLoader:
    """统一数据加载接口：DuckDB缓存 → CSV源 → (Tushare API)"""

    def __init__(
        self,
        csv_bundle: CsvBundle,
        store: DataStore,
    ) -> None:
        self.csv_bundle = csv_bundle
        self.store = store

    def load_bars(
        self,
        ts_codes: list[str] | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> list[Bar]:
        # 1. 先查DuckDB缓存
        bars = self.store.query_bars(ts_codes=ts_codes, start=start, end=end)
        if bars:
            return bars

        # 2. 未命中 → 从CSV加载
        if start and end:
            bars = self.csv_bundle.load_range(start=start, end=end, ts_codes=ts_codes)
            if bars:
                self.store.save_bars(bars)
                return self.store.query_bars(ts_codes=ts_codes, start=start, end=end)

        return []

    def load_date(self, trade_date: date, ts_codes: list[str] | None = None) -> list[Bar]:
        bars = self.store.query_bars(ts_codes=ts_codes, start=trade_date, end=trade_date)
        if bars:
            return bars
        bars = self.csv_bundle.load_date(trade_date, ts_codes=ts_codes)
        if bars:
            self.store.save_bars(bars)
            return self.store.query_bars(ts_codes=ts_codes, start=trade_date, end=trade_date)
        return []
```

- [ ] **Step 4: 运行测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/data/test_loader.py -v
```
Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add src/quant_trade/data/loader.py tests/data/test_loader.py
git commit -m "feat: unified data loader with DuckDB caching and CSV fallback"
```

---

### Task 9: 账户管理

**Files:**
- Create: `src/quant_trade/backtest/account.py`
- Create: `tests/backtest/test_account.py`

- [ ] **Step 1: 写失败测试**

```python
# tests/backtest/test_account.py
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
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/backtest/test_account.py -v
```
Expected: FAIL

- [ ] **Step 3: 实现 Account**

```python
# src/quant_trade/backtest/account.py
from __future__ import annotations

from datetime import date

from quant_trade.core.models import DailySnapshot, OrderSide, Position, Portfolio, TradeRecord


class Account:
    """回测账户管理：资金、持仓、成交记录"""

    COMMISSION_RATE = 0.00025  # 万2.5
    TAX_RATE = 0.001           # 千1 印花税（仅卖出）
    MIN_COMMISSION = 5.0       # 最低佣金

    def __init__(self, initial_cash: float) -> None:
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.positions: dict[str, Position] = {}
        self.trades: list[TradeRecord] = []

    def _calc_commission(self, amount: int, price: float) -> float:
        return max(amount * price * self.COMMISSION_RATE, self.MIN_COMMISSION)

    def _calc_tax(self, amount: int, price: float) -> float:
        return amount * price * self.TAX_RATE

    def buy(self, ts_code: str, amount: int, price: float, trade_date: date) -> bool:
        if amount % 100 != 0 or amount <= 0:
            return False
        commission = self._calc_commission(amount, price)
        total_cost = amount * price + commission
        if total_cost > self.cash:
            return False

        self.cash -= total_cost
        if ts_code in self.positions:
            old = self.positions[ts_code]
            new_amount = old.amount + amount
            new_cost = (old.avg_cost * old.amount + price * amount) / new_amount
            self.positions[ts_code] = Position(
                ts_code=ts_code, amount=new_amount,
                available=old.available, avg_cost=new_cost,
            )
        else:
            self.positions[ts_code] = Position(
                ts_code=ts_code, amount=amount, available=0, avg_cost=price,
            )

        self.trades.append(TradeRecord(
            ts_code=ts_code, side=OrderSide.BUY, amount=amount,
            price=price, commission=commission, tax=0.0, trade_date=trade_date,
        ))
        return True

    def sell(self, ts_code: str, amount: int, price: float, trade_date: date) -> bool:
        if ts_code not in self.positions:
            return False
        pos = self.positions[ts_code]
        if amount > pos.available or amount <= 0:
            return False

        commission = self._calc_commission(amount, price)
        tax = self._calc_tax(amount, price)
        self.cash += amount * price - commission - tax

        if amount == pos.amount:
            del self.positions[ts_code]
        else:
            self.positions[ts_code] = Position(
                ts_code=ts_code, amount=pos.amount - amount,
                available=pos.available - amount, avg_cost=pos.avg_cost,
            )

        self.trades.append(TradeRecord(
            ts_code=ts_code, side=OrderSide.SELL, amount=amount,
            price=price, commission=commission, tax=tax, trade_date=trade_date,
        ))
        return True

    def settle_day(self) -> None:
        """新一天开始，T+1释放：所有持仓变为可卖"""
        self.positions = {
            code: Position(ts_code=code, amount=pos.amount, available=pos.amount, avg_cost=pos.avg_cost)
            for code, pos in self.positions.items()
        }

    def snapshot(self, date: date, current_prices: dict[str, float]) -> DailySnapshot:
        portfolio = Portfolio(
            cash=self.cash, positions=self.positions, current_prices=current_prices,
        )
        return DailySnapshot(
            date=date, cash=self.cash,
            position_value=portfolio.position_value,
            total_value=portfolio.total_value,
        )
```

- [ ] **Step 4: 运行测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/backtest/test_account.py -v
```
Expected: 7 passed

- [ ] **Step 5: Commit**

```bash
git add src/quant_trade/backtest/account.py tests/backtest/test_account.py
git commit -m "feat: account management with T+1, commission, and tax rules"
```

---

### Task 10: 订单撮合器

**Files:**
- Create: `src/quant_trade/backtest/matcher.py`
- Create: `tests/backtest/test_matcher.py`

- [ ] **Step 1: 写失败测试**

```python
# tests/backtest/test_matcher.py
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
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/backtest/test_matcher.py -v
```
Expected: FAIL

- [ ] **Step 3: 实现 Matcher**

```python
# src/quant_trade/backtest/matcher.py
from __future__ import annotations

from pydantic import BaseModel

from quant_trade.backtest.account import Account
from quant_trade.core.models import Bar, Order, OrderSide


class MatcherConfig(BaseModel):
    slippage: float = 0.0
    block_limit_up: bool = True
    block_limit_down: bool = True

    @property
    def limit_up_threshold(self) -> float:
        return 9.9  # 简化，撮合器不区分板块

    @property
    def limit_down_threshold(self) -> float:
        return -9.9


class Matcher:
    """A股订单撮合器"""

    def __init__(self, config: MatcherConfig | None = None) -> None:
        self.config = config or MatcherConfig()

    def match(self, order: Order, bar: Bar, account: Account) -> bool:
        # 涨跌停检查
        if self.config.block_limit_up and order.side == OrderSide.BUY:
            if bar.pct_chg >= self.config.limit_up_threshold:
                return False
        if self.config.block_limit_down and order.side == OrderSide.SELL:
            if bar.pct_chg <= self.config.limit_down_threshold:
                return False

        # 计算成交价（收盘价 + 滑点）
        if order.side == OrderSide.BUY:
            price = bar.close * (1 + self.config.slippage)
            return account.buy(order.ts_code, order.amount, price, order.order_date)
        else:
            price = bar.close * (1 - self.config.slippage)
            return account.sell(order.ts_code, order.amount, price, order.order_date)
```

- [ ] **Step 4: 运行测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/backtest/test_matcher.py -v
```
Expected: 5 passed

- [ ] **Step 5: Commit**

```bash
git add src/quant_trade/backtest/matcher.py tests/backtest/test_matcher.py
git commit -m "feat: order matcher with A-stock rules (T+1, slippage, limit up/down)"
```

---

### Task 11: 绩效指标

**Files:**
- Create: `src/quant_trade/backtest/metrics.py`
- Create: `tests/backtest/test_metrics.py`

- [ ] **Step 1: 写失败测试**

```python
# tests/backtest/test_metrics.py
from datetime import date
from quant_trade.backtest.metrics import PerformanceMetrics
from quant_trade.core.models import DailySnapshot


def _snapshots() -> list[DailySnapshot]:
    return [
        DailySnapshot(date=date(2024, 1, 2), cash=500000.0, position_value=500000.0, total_value=1000000.0),
        DailySnapshot(date=date(2024, 1, 3), cash=500000.0, position_value=510000.0, total_value=1010000.0),
        DailySnapshot(date=date(2024, 1, 4), cash=500000.0, position_value=490000.0, total_value=990000.0),
        DailySnapshot(date=date(2024, 1, 5), cash=500000.0, position_value=520000.0, total_value=1020000.0),
    ]


def test_total_return():
    metrics = PerformanceMetrics(_snapshots())
    assert abs(metrics.total_return - 0.02) < 0.0001  # 2%


def test_annualized_return():
    metrics = PerformanceMetrics(_snapshots())
    assert metrics.annualized_return is not None


def test_max_drawdown():
    metrics = PerformanceMetrics(_snapshots())
    # 峰值1010000 → 谷底990000
    assert abs(metrics.max_drawdown - 0.0198) < 0.001


def test_sharpe_ratio():
    metrics = PerformanceMetrics(_snapshots())
    assert isinstance(metrics.sharpe_ratio, float)


def test_win_rate():
    metrics = PerformanceMetrics(_snapshots())
    assert metrics.win_rate == 2 / 3  # 3次日收益，2正1负


def test_calmar_ratio():
    metrics = PerformanceMetrics(_snapshots())
    assert metrics.calmar_ratio is not None
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/backtest/test_metrics.py -v
```
Expected: FAIL

- [ ] **Step 3: 实现 PerformanceMetrics**

```python
# src/quant_trade/backtest/metrics.py
from __future__ import annotations

import math

from quant_trade.core.models import DailySnapshot


class PerformanceMetrics:
    """计算回测绩效指标"""

    TRADING_DAYS_PER_YEAR = 252

    def __init__(self, snapshots: list[DailySnapshot]) -> None:
        self.snapshots = snapshots
        self._daily_returns = self._calc_daily_returns()

    def _calc_daily_returns(self) -> list[float]:
        returns: list[float] = []
        for i in range(1, len(self.snapshots)):
            prev = self.snapshots[i - 1].total_value
            curr = self.snapshots[i].total_value
            if prev > 0:
                returns.append((curr - prev) / prev)
        return returns

    @property
    def total_return(self) -> float:
        if not self.snapshots:
            return 0.0
        return (self.snapshots[-1].total_value - self.snapshots[0].total_value) / self.snapshots[0].total_value

    @property
    def annualized_return(self) -> float | None:
        if len(self.snapshots) < 2:
            return None
        n_days = len(self.snapshots) - 1
        if n_days <= 0:
            return 0.0
        return (1 + self.total_return) ** (self.TRADING_DAYS_PER_YEAR / n_days) - 1

    @property
    def max_drawdown(self) -> float:
        if not self.snapshots:
            return 0.0
        peak = self.snapshots[0].total_value
        max_dd = 0.0
        for snap in self.snapshots:
            if snap.total_value > peak:
                peak = snap.total_value
            dd = (peak - snap.total_value) / peak
            if dd > max_dd:
                max_dd = dd
        return max_dd

    @property
    def sharpe_ratio(self) -> float:
        if not self._daily_returns:
            return 0.0
        mean_r = sum(self._daily_returns) / len(self._daily_returns)
        variance = sum((r - mean_r) ** 2 for r in self._daily_returns) / len(self._daily_returns)
        std_r = math.sqrt(variance)
        if std_r == 0:
            return 0.0
        return (mean_r / std_r) * math.sqrt(self.TRADING_DAYS_PER_YEAR)

    @property
    def win_rate(self) -> float:
        if not self._daily_returns:
            return 0.0
        wins = sum(1 for r in self._daily_returns if r > 0)
        return wins / len(self._daily_returns)

    @property
    def calmar_ratio(self) -> float | None:
        ann = self.annualized_return
        mdd = self.max_drawdown
        if ann is None or mdd == 0:
            return None
        return ann / mdd

    def summary(self) -> dict[str, float | None]:
        return {
            "total_return": self.total_return,
            "annualized_return": self.annualized_return,
            "max_drawdown": self.max_drawdown,
            "sharpe_ratio": self.sharpe_ratio,
            "win_rate": self.win_rate,
            "calmar_ratio": self.calmar_ratio,
        }
```

- [ ] **Step 4: 运行测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/backtest/test_metrics.py -v
```
Expected: 6 passed

- [ ] **Step 5: Commit**

```bash
git add src/quant_trade/backtest/metrics.py tests/backtest/test_metrics.py
git commit -m "feat: performance metrics — return, drawdown, sharpe, calmar, win rate"
```

---

### Task 12: 策略基类与上下文

**Files:**
- Create: `src/quant_trade/strategy/context.py`
- Create: `src/quant_trade/config/settings.py`
- Create: `tests/strategy/test_base.py`

- [ ] **Step 1: 写失败测试 — StrategyContext**

```python
# tests/strategy/test_base.py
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
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/strategy/test_base.py -v
```
Expected: FAIL

- [ ] **Step 3: 实现 StrategyContext**

```python
# src/quant_trade/strategy/context.py
from __future__ import annotations

from datetime import date

from quant_trade.core.models import Bar, Order, OrderSide, Position, Portfolio


class StrategyContext:
    """策略上下文：策略与回测引擎的交互接口"""

    def __init__(self, current_date: date) -> None:
        self._current_date = current_date
        self._orders: list[Order] = []
        self._data: list[Bar] = []
        self._positions: dict[str, Position] = {}
        self._cash: float = 0.0
        self._current_prices: dict[str, float] = {}

    def buy(self, ts_code: str, amount: int) -> None:
        self._orders.append(Order(
            ts_code=ts_code, side=OrderSide.BUY, amount=amount,
            order_date=self._current_date,
        ))

    def sell(self, ts_code: str, amount: int) -> None:
        self._orders.append(Order(
            ts_code=ts_code, side=OrderSide.SELL, amount=amount,
            order_date=self._current_date,
        ))

    def pending_orders(self) -> list[Order]:
        return list(self._orders)

    def clear_orders(self) -> None:
        self._orders.clear()

    @property
    def current_date(self) -> date:
        return self._current_date

    @property
    def positions(self) -> dict[str, Position]:
        return dict(self._positions)

    @property
    def cash(self) -> float:
        return self._cash

    @property
    def portfolio(self) -> Portfolio:
        return Portfolio(
            cash=self._cash, positions=self._positions,
            current_prices=self._current_prices,
        )

    def set_state(
        self,
        date: date,
        cash: float,
        positions: dict[str, Position],
        current_prices: dict[str, float],
    ) -> None:
        """由回测引擎调用，更新当前状态"""
        self._current_date = date
        self._cash = cash
        self._positions = positions
        self._current_prices = current_prices
```

- [ ] **Step 4: 创建 settings.py**

```python
# src/quant_trade/config/settings.py
from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    csv_data_root: Path = Path("D:/_trea_project/Tusharedata/data/optimized_daily")
    duckdb_path: Path = Path("data/cache.duckdb")
    initial_cash: float = 1_000_000.0

    model_config = {"env_prefix": "QT_", "env_file": ".env"}
```

- [ ] **Step 5: 运行测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/strategy/test_base.py -v
```
Expected: 3 passed

- [ ] **Step 6: Commit**

```bash
git add src/quant_trade/strategy/context.py src/quant_trade/config/settings.py tests/strategy/test_base.py
git commit -m "feat: strategy context and global settings"
```

---

### Task 13: 回测引擎

**Files:**
- Create: `src/quant_trade/backtest/engine.py`
- Create: `tests/backtest/test_engine.py`

- [ ] **Step 1: 写失败测试**

```python
# tests/backtest/test_engine.py
from datetime import date
from pathlib import Path
from quant_trade.backtest.engine import BacktestEngine, BacktestConfig
from quant_trade.core.interfaces import Strategy
from quant_trade.core.models import DailySnapshot
from quant_trade.strategy.context import StrategyContext


class BuyAndHoldStrategy:
    """最简单策略：第一天全仓买入600519.SH，之后持有"""

    def init(self, ctx: StrategyContext) -> None:
        pass

    def on_bar(self, ctx: StrategyContext, bar) -> None:
        pass

    def on_day_close(self, ctx: StrategyContext, date: date) -> None:
        if not ctx.positions:
            price = ctx.portfolio.current_prices.get("600519.SH", 0)
            if price > 0:
                max_shares = int(ctx.cash / (price * 100)) * 100
                if max_shares > 0:
                    ctx.buy("600519.SH", max_shares)


FIXTURES_DIR = Path(__file__).parent.parent / "fixtures" / "sample_daily"


def test_engine_runs():
    from quant_trade.data.csv_bundle import CsvBundle
    from quant_trade.data.store import DataStore
    from quant_trade.data.loader import DataLoader
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        loader = DataLoader(
            csv_bundle=CsvBundle(root_dir=FIXTURES_DIR),
            store=DataStore(db_path=Path(tmp) / "test.duckdb"),
        )
        engine = BacktestEngine(
            config=BacktestConfig(
                start=date(2024, 1, 2),
                end=date(2024, 1, 3),
                initial_cash=1_000_000.0,
            ),
            data_loader=loader,
            strategy=BuyAndHoldStrategy(),
        )
        result = engine.run()
        assert len(result.snapshots) == 2
        assert result.snapshots[0].date == date(2024, 1, 2)


def test_backtest_result():
    from quant_trade.backtest.metrics import PerformanceMetrics
    with tempfile.TemporaryDirectory() as tmp:
        loader = DataLoader(
            csv_bundle=CsvBundle(root_dir=FIXTURES_DIR),
            store=DataStore(db_path=Path(tmp) / "test.duckdb"),
        )
        engine = BacktestEngine(
            config=BacktestConfig(
                start=date(2024, 1, 2),
                end=date(2024, 1, 3),
                initial_cash=1_000_000.0,
            ),
            data_loader=loader,
            strategy=BuyAndHoldStrategy(),
        )
        result = engine.run()
        metrics = PerformanceMetrics(result.snapshots)
        assert metrics.total_return is not None
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/backtest/test_engine.py -v
```
Expected: FAIL

- [ ] **Step 3: 实现 BacktestEngine**

```python
# src/quant_trade/backtest/engine.py
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from quant_trade.backtest.account import Account
from quant_trade.backtest.matcher import Matcher, MatcherConfig
from quant_trade.core.models import Bar, DailySnapshot
from quant_trade.data.loader import DataLoader
from quant_trade.strategy.context import StrategyContext


@dataclass
class BacktestConfig:
    start: date
    end: date
    initial_cash: float = 1_000_000.0
    matcher_config: MatcherConfig = field(default_factory=MatcherConfig)


@dataclass
class BacktestResult:
    snapshots: list[DailySnapshot] = field(default_factory=list)
    trades: list = field(default_factory=list)


class BacktestEngine:
    """回测主循环"""

    def __init__(
        self,
        config: BacktestConfig,
        data_loader: DataLoader,
        strategy,
    ) -> None:
        self.config = config
        self.data_loader = data_loader
        self.strategy = strategy
        self.account = Account(initial_cash=config.initial_cash)
        self.matcher = Matcher(config=config.matcher_config)
        self.ctx = StrategyContext(current_date=config.start)

    def run(self) -> BacktestResult:
        # 获取交易日列表
        all_dates = self.data_loader.csv_bundle.list_trade_dates(year=self.config.start.year)
        trade_dates = [d for d in all_dates if self.config.start <= d <= self.config.end]

        self.strategy.init(self.ctx)

        result = BacktestResult()

        for i, trade_date in enumerate(trade_dates):
            # 加载当日全市场数据
            bars = self.data_loader.load_date(trade_date)
            if not bars:
                continue

            bars_dict = {b.ts_code: b for b in bars}
            current_prices = {b.ts_code: b.close for b in bars}

            # 更新上下文状态
            self.ctx.set_state(
                date=trade_date,
                cash=self.account.cash,
                positions=dict(self.account.positions),
                current_prices=current_prices,
            )
            self.ctx.clear_orders()

            # 调用策略 on_bar
            for bar in bars:
                self.strategy.on_bar(self.ctx, bar)

            # 撮合订单
            for order in self.ctx.pending_orders():
                bar = bars_dict.get(order.ts_code)
                if bar:
                    self.matcher.match(order, bar, self.account)

            # 调用策略 on_day_close
            self.ctx.set_state(
                date=trade_date,
                cash=self.account.cash,
                positions=dict(self.account.positions),
                current_prices=current_prices,
            )
            self.ctx.clear_orders()
            self.strategy.on_day_close(self.ctx, trade_date)

            # 撮合 on_day_close 产生的订单
            for order in self.ctx.pending_orders():
                bar = bars_dict.get(order.ts_code)
                if bar:
                    self.matcher.match(order, bar, self.account)

            # 记录快照
            self.ctx.set_state(
                date=trade_date,
                cash=self.account.cash,
                positions=dict(self.account.positions),
                current_prices=current_prices,
            )
            snapshot = self.account.snapshot(trade_date, current_prices)
            result.snapshots.append(snapshot)

            # T+1结算
            self.account.settle_day()

        result.trades = list(self.account.trades)
        return result
```

- [ ] **Step 4: 运行测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/backtest/test_engine.py -v
```
Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add src/quant_trade/backtest/engine.py tests/backtest/test_engine.py
git commit -m "feat: backtest engine main loop with strategy execution and order matching"
```

---

### Task 14: 回测报告生成

**Files:**
- Create: `src/quant_trade/backtest/report.py`

- [ ] **Step 1: 实现报告生成**

```python
# src/quant_trade/backtest/report.py
from __future__ import annotations

import pandas as pd
from pathlib import Path

from quant_trade.backtest.metrics import PerformanceMetrics
from quant_trade.core.models import DailySnapshot, TradeRecord


class BacktestReport:
    """生成回测报告"""

    def __init__(
        self,
        snapshots: list[DailySnapshot],
        trades: list[TradeRecord],
    ) -> None:
        self.snapshots = snapshots
        self.trades = trades
        self.metrics = PerformanceMetrics(snapshots)

    def summary(self) -> str:
        m = self.metrics.summary()
        lines = [
            "===== 回测报告 =====",
            f"总收益率:   {m['total_return']:.2%}",
            f"年化收益率: {m['annualized_return']:.2%}" if m["annualized_return"] is not None else "年化收益率: N/A",
            f"最大回撤:   {m['max_drawdown']:.2%}",
            f"夏普比率:   {m['sharpe_ratio']:.2f}",
            f"胜率:       {m['win_rate']:.2%}",
            f"Calmar比率: {m['calmar_ratio']:.2f}" if m["calmar_ratio"] is not None else "Calmar比率: N/A",
            f"交易次数:   {len(self.trades)}",
            f"回测天数:   {len(self.snapshots)}",
        ]
        return "\n".join(lines)

    def save_trades_csv(self, path: Path) -> None:
        if not self.trades:
            return
        df = pd.DataFrame([t.model_dump() for t in self.trades])
        df.to_csv(path, index=False)

    def save_snapshots_csv(self, path: Path) -> None:
        if not self.snapshots:
            return
        df = pd.DataFrame([s.model_dump() for s in self.snapshots])
        df.to_csv(path, index=False)
```

- [ ] **Step 2: 验证报告可生成**

```bash
cd D:/_trea_project/quant-trade && python -c "
from datetime import date
from quant_trade.core.models import DailySnapshot
from quant_trade.backtest.report import BacktestReport

snaps = [DailySnapshot(date=date(2024,1,2), cash=500000.0, position_value=500000.0, total_value=1000000.0)]
report = BacktestReport(snaps, [])
print(report.summary())
"
```
Expected: 打印回测报告

- [ ] **Step 3: Commit**

```bash
git add src/quant_trade/backtest/report.py
git commit -m "feat: backtest report generation with summary and CSV export"
```

---

### Task 15: 均线交叉策略

**Files:**
- Create: `src/quant_trade/strategy/technical/ma_cross.py`

- [ ] **Step 1: 实现均线交叉策略**

```python
# src/quant_trade/strategy/technical/ma_cross.py
from __future__ import annotations

from datetime import date

from quant_trade.core.models import Bar
from quant_trade.strategy.context import StrategyContext


def sma(values: list[float], period: int) -> float | None:
    if len(values) < period:
        return None
    return sum(values[-period:]) / period


class MACrossStrategy:
    """双均线交叉策略：短均线上穿长均线买入，下穿卖出"""

    def __init__(self, short_period: int = 5, long_period: int = 20) -> None:
        self.short_period = short_period
        self.long_period = long_period
        self._closes: dict[str, list[float]] = {}
        self._prev_short: dict[str, float | None] = {}
        self._prev_long: dict[str, float | None] = {}

    def init(self, ctx: StrategyContext) -> None:
        pass

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        code = bar.ts_code
        if code not in self._closes:
            self._closes[code] = []
        self._closes[code].append(bar.close)

        closes = self._closes[code]
        short_ma = sma(closes, self.short_period)
        long_ma = sma(closes, self.long_period)

        if short_ma is None or long_ma is None:
            self._prev_short[code] = short_ma
            self._prev_long[code] = long_ma
            return

        prev_short = self._prev_short.get(code)
        prev_long = self._prev_long.get(code)

        if prev_short is not None and prev_long is not None:
            # 金叉：短均线上穿长均线
            if prev_short <= prev_long and short_ma > long_ma:
                if code not in ctx.positions:
                    max_shares = int(ctx.cash / (bar.close * 100)) * 100
                    if max_shares >= 100:
                        ctx.buy(code, max_shares)

            # 死叉：短均线下穿长均线
            elif prev_short >= prev_long and short_ma < long_ma:
                if code in ctx.positions:
                    pos = ctx.positions[code]
                    ctx.sell(code, pos.available)

        self._prev_short[code] = short_ma
        self._prev_long[code] = long_ma

    def on_day_close(self, ctx: StrategyContext, date: date) -> None:
        pass
```

- [ ] **Step 2: 验证策略可实例化**

```bash
cd D:/_trea_project/quant-trade && python -c "
from quant_trade.strategy.technical.ma_cross import MACrossStrategy
s = MACrossStrategy(short_period=5, long_period=20)
print('MACrossStrategy OK')
"
```
Expected: `MACrossStrategy OK`

- [ ] **Step 3: Commit**

```bash
git add src/quant_trade/strategy/technical/ma_cross.py
git commit -m "feat: MA cross strategy with golden/death cross signals"
```

---

### Task 16: 多因子选股策略（基础版）

**Files:**
- Create: `src/quant_trade/strategy/factor/multi_factor.py`

- [ ] **Step 1: 实现基础多因子选股**

```python
# src/quant_trade/strategy/factor/multi_factor.py
from __future__ import annotations

from datetime import date

from quant_trade.core.models import Bar
from quant_trade.strategy.context import StrategyContext


class SimpleFactor:
    """简单因子：动量因子（N日涨幅）"""

    def __init__(self, lookback: int = 20) -> None:
        self.lookback = lookback

    def calculate(self, closes: list[float]) -> float | None:
        if len(closes) < self.lookback + 1:
            return None
        return (closes[-1] - closes[-self.lookback - 1]) / closes[-self.lookback - 1]


class MultiFactorStrategy:
    """多因子选股策略：按因子得分排名选股，定期调仓"""

    def __init__(
        self,
        top_n: int = 10,
        rebalance_days: int = 20,
    ) -> None:
        self.top_n = top_n
        self.rebalance_days = rebalance_days
        self._closes: dict[str, list[float]] = {}
        self._day_count = 0
        self._factor = SimpleFactor(lookback=20)

    def init(self, ctx: StrategyContext) -> None:
        pass

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        code = bar.ts_code
        if code not in self._closes:
            self._closes[code] = []
        self._closes[code].append(bar.close)

    def on_day_close(self, ctx: StrategyContext, date: date) -> None:
        self._day_count += 1
        if self._day_count % self.rebalance_days != 0:
            return

        # 计算全市场因子得分
        scores: list[tuple[str, float]] = []
        for code, closes in self._closes.items():
            score = self._factor.calculate(closes)
            if score is not None:
                scores.append((code, score))

        # 按得分排序，选出top N
        scores.sort(key=lambda x: x[1], reverse=True)
        target_codes = {code for code, _ in scores[: self.top_n]}

        # 卖出不在目标池的持仓
        for code in list(ctx.positions.keys()):
            if code not in target_codes:
                pos = ctx.positions[code]
                if pos.available > 0:
                    ctx.sell(code, pos.available)

        # 买入目标池中未持有的
        current_holdings = set(ctx.positions.keys())
        to_buy = target_codes - current_holdings
        if to_buy:
            per_stock_cash = ctx.cash / len(to_buy) if to_buy else 0
            for code in to_buy:
                price = ctx.portfolio.current_prices.get(code, 0)
                if price > 0:
                    amount = int(per_stock_cash / (price * 100)) * 100
                    if amount >= 100:
                        ctx.buy(code, amount)
```

- [ ] **Step 2: 验证**

```bash
cd D:/_trea_project/quant-trade && python -c "
from quant_trade.strategy.factor.multi_factor import MultiFactorStrategy
s = MultiFactorStrategy(top_n=10, rebalance_days=20)
print('MultiFactorStrategy OK')
"
```
Expected: `MultiFactorStrategy OK`

- [ ] **Step 3: Commit**

```bash
git add src/quant_trade/strategy/factor/multi_factor.py
git commit -m "feat: multi-factor stock selection strategy with momentum factor"
```

---

### Task 17: 端到端集成测试

**Files:**
- Create: `tests/test_integration.py`

- [ ] **Step 1: 写端到端测试**

```python
# tests/test_integration.py
"""端到端集成测试：从数据加载到回测报告的完整流程"""
from datetime import date
from pathlib import Path
import tempfile

from quant_trade.data.csv_bundle import CsvBundle
from quant_trade.data.store import DataStore
from quant_trade.data.loader import DataLoader
from quant_trade.backtest.engine import BacktestEngine, BacktestConfig
from quant_trade.backtest.report import BacktestReport
from quant_trade.strategy.technical.ma_cross import MACrossStrategy


FIXTURES_DIR = Path(__file__).parent / "fixtures" / "sample_daily"


def test_full_pipeline_ma_cross():
    """完整流程：CSV数据 → 回测引擎 → 绩效指标 → 报告"""
    with tempfile.TemporaryDirectory() as tmp:
        loader = DataLoader(
            csv_bundle=CsvBundle(root_dir=FIXTURES_DIR),
            store=DataStore(db_path=Path(tmp) / "test.duckdb"),
        )
        engine = BacktestEngine(
            config=BacktestConfig(
                start=date(2024, 1, 2),
                end=date(2024, 1, 3),
                initial_cash=1_000_000.0,
            ),
            data_loader=loader,
            strategy=MACrossStrategy(short_period=2, long_period=3),
        )
        result = engine.run()

        report = BacktestReport(result.snapshots, result.trades)
        summary = report.summary()
        assert "回测报告" in summary
        assert len(result.snapshots) > 0


def test_data_loader_caches():
    """数据加载器正确缓存到DuckDB"""
    with tempfile.TemporaryDirectory() as tmp:
        store = DataStore(db_path=Path(tmp) / "test.duckdb")
        loader = DataLoader(
            csv_bundle=CsvBundle(root_dir=FIXTURES_DIR),
            store=store,
        )
        bars1 = loader.load_bars(start=date(2024, 1, 2), end=date(2024, 1, 3))
        assert len(bars1) > 0

        # 验证DuckDB有数据
        cached = store.query_bars(start=date(2024, 1, 2), end=date(2024, 1, 3))
        assert len(cached) == len(bars1)
```

- [ ] **Step 2: 运行集成测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest tests/test_integration.py -v
```
Expected: 2 passed

- [ ] **Step 3: 运行全量测试**

```bash
cd D:/_trea_project/quant-trade && python -m pytest --tb=short -v
```
Expected: All passed

- [ ] **Step 4: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: end-to-end integration test for full backtest pipeline"
```

---

## 自查清单

### 规范覆盖率

| 规范要求 | 任务 |
|---------|------|
| Bar 数据模型 + from_csv_row | Task 2 |
| Order/Position/Portfolio/TradeRecord/DailySnapshot | Task 2 |
| DataSource/Strategy 协议 | Task 3 |
| CSV 按日数据读取 | Task 5 |
| DuckDB 缓存层 | Task 6 |
| ST/停牌/退市过滤 | Task 7 |
| 统一数据加载（缓存→CSV→API） | Task 8 |
| 账户管理（T+1、手续费、印花税） | Task 9 |
| A股撮合规则 | Task 10 |
| 绩效指标（夏普/回撤/胜率/Calmar） | Task 11 |
| 策略基类 + 上下文 | Task 12 |
| 回测主循环 | Task 13 |
| 报告生成 | Task 14 |
| 均线交叉策略 | Task 15 |
| 多因子选股策略 | Task 16 |
| 端到端测试 | Task 17 |

### 占位符扫描

无 TBD/TODO/待实现内容。

### 类型一致性

- `Bar` 在 Task 2 定义，Task 5/7/8/10/13/15/16 使用 — 一致
- `Position.available` 表示 T+1 可卖数量，Task 9/12/15/16 使用 — 一致
- `StrategyContext.buy()/sell()/pending_orders()` 在 Task 12 定义，Task 13/15/16 使用 — 一致
- `Matcher.match(order, bar, account)` 在 Task 10 定义，Task 13 使用 — 一致
- `PerformanceMetrics` 在 Task 11 定义，Task 14/17 使用 — 一致
