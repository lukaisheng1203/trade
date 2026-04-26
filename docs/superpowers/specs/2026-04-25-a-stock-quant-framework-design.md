# A股量化交易框架设计文档

> 日期：2026-04-25
> 状态：已批准

## 1. 概述

构建一个Python语言的A股量化交易框架，支持技术指标、因子选股、ML/DL三种策略类型，从回测到模拟盘到实盘分阶段实现。

### 核心决策

| 决策项 | 选择 | 原因 |
|--------|------|------|
| 语言 | Python | 生态丰富，A股数据源支持最好 |
| 架构 | 轻量模块化 | 简单直观，上手快，可逐步扩展 |
| 数据源 | Tushare + 自建CSV + DuckDB缓存 | 复用现有数据，API补充增量 |
| 部署 | 本地单机起步 | 快速验证，后续可迁移 |
| 交易风格 | 混合/可扩展 | 框架需支持多种策略风格 |

## 2. 整体架构

```
quant-trade/
├── core/                  # 核心接口与数据结构
│   ├── models.py          # Bar, Tick, Order, Position, Portfolio 等数据模型
│   ├── interfaces.py      # DataSource, Strategy, Broker 等抽象接口
│   └── events.py          # 事件定义（策略信号、风控拦截等）
│
├── data/                  # 数据层
│   ├── sources/
│   │   ├── tushare_api.py  # Tushare API 实时/增量数据拉取
│   │   └── csv_bundle.py   # 读取现有按日CSV文件
│   ├── store.py            # DuckDB本地存储，统一缓存层
│   ├── loader.py           # 统一数据加载接口
│   ├── symbols.py          # 股票代码工具（过滤ST/停牌/退市等）
│   └── filters.py          # ST/停牌/退市股票过滤器
│
├── strategy/              # 策略层
│   ├── base.py            # 策略基类与注册
│   ├── context.py         # 策略上下文（数据访问、下单接口）
│   ├── technical/         # 技术指标策略
│   ├── factor/            # 因子选股策略
│   └── ml/                # ML/DL策略
│
├── backtest/              # 回测引擎
│   ├── engine.py          # 回测主循环
│   ├── matcher.py         # 订单撮合
│   ├── account.py         # 账户管理
│   ├── metrics.py         # 绩效指标
│   ├── report.py          # 报告生成
│   └── visualization.py   # 可视化图表
│
├── risk/                  # 风控模块
│   ├── manager.py         # 风控管理器
│   ├── rules.py           # 内建风控规则
│   └── config.py          # 风控参数配置
│
├── execution/             # 执行层（Phase 2+）
│   ├── paper_broker.py    # 模拟盘
│   └── live_broker.py     # 实盘
│
├── research/              # 研究工具
│   ├── factor_hub.py      # 因子计算与IC分析
│   └── notebook/          # Jupyter分析模板
│
├── config/                # 配置
│   ├── settings.py        # 全局配置
│   └── logging.py         # 日志配置
│
└── tests/                 # 测试
```

### 模块间数据流

```
DataEngine → Strategy → RiskManager → Matcher → Account
                ↑
          StrategyContext
```

## 3. 数据层

### 现有数据

- 路径：`D:/_trea_project/Tusharedata/data/optimized_daily/`
- 格式：按年份目录，每日一个CSV（如 `2024/20240102.csv`）
- 时间范围：2010-2026
- 每日约5300只股票，Tushare标准字段

### CSV字段

| 字段 | 含义 |
|------|------|
| ts_code | 股票代码（如 601598.SH） |
| trade_date | 交易日期 |
| open/high/low/close | OHLC |
| pre_close | 前收盘价 |
| change/pct_chg | 涨跌额/涨跌幅 |
| vol | 成交量（手） |
| amount | 成交额（千元） |

### 数据加载优先级

1. `loader.py` 先查 DuckDB 缓存
2. 未命中 → 查本地CSV（`csv_bundle.py` 解析已有数据）
3. 仍未命中 → 调 Tushare API 补充（`tushare_api.py`），写入 DuckDB

### 统一输出格式

```python
class Bar(BaseModel):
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
```

### CSV加载策略

- 首次加载时批量导入DuckDB，后续直接查DuckDB
- 支持按日期范围、股票代码、股票池筛选
- 延迟加载：只加载策略需要的字段

### 股票过滤规则（symbols.py + filters.py）

数据加载和策略选股时，必须过滤以下股票：

| 过滤类型 | 判断方式 | 时机 |
|---------|---------|------|
| ST/*ST | 股票名称包含"ST"（需Tushare stock_basic接口获取名称） | 数据加载时 & 回测每日 |
| 停牌 | 当日成交量为0（vol == 0），或当日无数据记录 | 回测每日动态判断 |
| 退市 | Tushare stock_basic 中 list_status != 'L' | 数据加载时 |
| 涨跌停 | pct_chg >= 9.9%（普通股）或 19.9%（科创板/创业板20cm） | 买入时过滤（撮合器处理） |

**过滤流程：**
1. **数据初始化阶段**：从Tushare `stock_basic` 接口拉取股票基本信息（名称、上市状态、行业等），缓存到DuckDB
2. **每日回测时**：`filters.py` 动态生成当日可交易股票池 = 全市场 - ST股 - 停牌股 - 退市股
3. **策略选股时**：只能从可交易股票池中选股，下单时撮合器额外过滤涨跌停

**停牌判断的具体逻辑：**
- CSV数据中，停牌股当日无记录（最常见情况）
- 如有记录但 vol=0 且 amount=0，也视为停牌
- 复牌首日可正常交易

## 4. 策略层

### 策略基类

```python
class Strategy(Protocol):
    def init(self, ctx: StrategyContext) -> None:
        """策略初始化，注册指标、声明股票池等"""

    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None:
        """每根K线触发"""

    def on_day_close(self, ctx: StrategyContext, date: date) -> None:
        """每日收盘后触发（用于因子选股调仓）"""
```

### 策略上下文

- `ctx.data(ts_code, fields, count)` — 查询历史数据
- `ctx.buy(ts_code, amount)` — 买入
- `ctx.sell(ts_code, amount)` — 卖出
- `ctx.position` — 当前持仓
- `ctx.portfolio` — 组合状态（总资产/现金/持仓市值）

### 策略类型适配

| 策略类型 | 触发方式 | 调仓频率 | 特殊需求 |
|---------|---------|---------|---------|
| 技术指标 | `on_bar` 逐K线 | 高频（日内/隔日） | 需要实时指标计算 |
| 因子选股 | `on_day_close` 每日 | 低频（周/月） | 需要全市场截面数据 |
| ML/DL | `on_day_close` 每日 | 低频（周/月） | 特征工程+模型推理 |

### 因子选股特化

- 因子计算与策略分离：`factor_model.py` 只负责算因子值，策略决定如何用
- 支持因子IC/IR分析，用于因子有效性验证
- 多因子合成支持等权/IC加权/最优化加权

## 5. 回测引擎

### 回测主循环

```
for date in date_range:
    1. 加载当日全市场Bar数据
    2. 调用风控 pre_check()
    3. 调用策略 on_bar() → 产生信号/订单
    4. 订单进入撮合器 matcher.match()
    5. 更新账户 account.update()
    6. 调用策略 on_day_close()
    7. 记录每日净值
```

### A股撮合规则

| 规则 | 实现 |
|------|------|
| T+1 | 当日买入不可卖出，持仓标记买入日期 |
| 涨跌停 | 涨停价无法买入、跌停价无法卖出（可配置） |
| 手续费 | 买入万2.5，卖出万2.5 + 印花税千1 |
| 最低佣金 | 单笔最低5元 |
| 滑点 | 可配置，默认0（收盘价成交） |
| 整手交易 | 买入必须100股整数倍 |

### 账户模型

```python
class Account:
    cash: float                      # 可用现金
    positions: dict[str, Position]   # 持仓 {ts_code: Position}
    # Position 包含：ts_code, amount, avg_cost, buy_date
    # T+1判断：position.buy_date == today → 不可卖出
```

### 绩效指标

| 指标 | 说明 |
|------|------|
| 年化收益率 | 总收益按年化折算 |
| 夏普比率 | 风险调整后收益 |
| 最大回撤 | 峰值到谷底最大跌幅 |
| 胜率 | 盈利交易占比 |
| 盈亏比 | 平均盈利 / 平均亏损 |
| Calmar比率 | 年化收益 / 最大回撤 |
| 基准对比 | 沪深300/中证500超额收益 |

### 报告输出

- 净值曲线 vs 基准
- 月度收益热力图
- 持仓分布图
- 回撤曲线
- 逐笔交易记录CSV

## 6. 风控模块

### 风控位置

```
策略生成订单 → 风控 manager.check() → 通过则撮合 / 拦截则拒绝
```

### 内建风控规则

| 规则 | 说明 | 默认值 |
|------|------|--------|
| 单股仓位上限 | 单只股票不超过总资产比例 | 20% |
| 行业集中度 | 单行业持仓不超过总资产比例 | 40% |
| 最大持仓数 | 同时持有最多N只股票 | 20 |
| 个股止损 | 单股亏损达X%自动卖出 | -8% |
| 组合止损 | 总资产回撤达X%停止交易 | -15% |
| 日度亏损限制 | 单日亏损超过X%停止开新仓 | -3% |
| 买入涨跌停过滤 | 涨停不买、跌停不卖 | 开启 |

### 设计原则

- 每条规则是独立函数，实现 `Rule` 协议：`check(order, account) -> bool`
- 规则可组合、可增删、可调整优先级
- 回测时风控规则默认全部生效，可单独开关
- 实盘时复用同一套规则

## 7. 分阶段实施计划

| 阶段 | 内容 | 产出 |
|------|------|------|
| **Phase 1：数据基建** | 核心模型定义、CSV数据加载、DuckDB缓存、Tushare API适配 | 能高效查询任意股票任意日期的日线数据 |
| **Phase 2：回测引擎** | 回测主循环、A股撮合规则、账户管理、绩效指标、报告生成 | 能跑通完整回测流程并输出报告 |
| **Phase 3：策略框架** | 策略基类、策略上下文、1-2个示例策略（均线交叉+多因子） | 策略开发有标准范式可循 |
| **Phase 4：因子与ML** | 因子计算框架、IC分析、特征工程、模型训练推理流程 | 因子研发和ML策略可运行 |
| **Phase 5：风控完善** | 全部风控规则实现、回测集成 | 回测带风控，结果更贴近实际 |
| **Phase 6：模拟盘** | Paper Broker、定时调度、信号通知 | 不花钱验证实盘逻辑 |
| **Phase 7：实盘** | 券商接口对接、实盘风控、监控告警 | 真金白银运行 |

**Phase 1-3 是 MVP**，完成后即可写策略跑回测。Phase 4-5 是研究增强，Phase 6-7 是实盘演进。

## 8. 技术选型

| 组件 | 选型 | 原因 |
|------|------|------|
| 语言 | Python 3.11+ | 生态成熟 |
| 数据模型 | Pydantic v2 | 不可变、校验、序列化 |
| 接口定义 | Protocol（结构化子类型） | 灵活，不强依赖继承 |
| 本地存储 | DuckDB | 列式查询快，嵌入式零配置，pandas友好 |
| 数据处理 | pandas + polars | pandas兼容生态，polars加速批量计算 |
| 技术指标 | ta-lib 或 pandas-ta | 成熟指标库 |
| ML框架 | scikit-learn + PyTorch | sklearn传统模型，PyTorch深度学习 |
| 可视化 | matplotlib + plotly | matplotlib静态图表，plotly交互式 |
| 配置 | pydantic-settings | 类型安全的配置管理 |
| 测试 | pytest | 标准选择 |
