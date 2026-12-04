# tick_tape_004：200 股票日订单注入对照（C++ 侧运行记录）

2026-11-14，C++ 机器本机执行。机器可读版本见 `run_manifest.json`。

## 结果

| 项 | 值 |
|---|---|
| 请求 | 200（`injection_requests_200.csv`，sha256 `94c398bb…b9c9f7`，未重抽、未替换） |
| status=ok / error | 200 / 0 |
| 满 100 股成交 / 部分成交 / 未成交 | 144 / 0 / 56 |
| 运行时长 | 90.8 s（24 并发；单条约 8 s，含 parquet → 事件缓存生成） |
| 对账脚本 `compare_injection.py` | 退出码 0，问题记录 0 |
| 额外核对（非对账脚本） | 首笔成交时间与 Python `fills.csv`（50 ms）144/144 一致；144 笔成交全部为被动成交、每单 1 笔 |

## 版本

- 引擎：`build/backtest_v2`，sha256 `a79ef862a0e49aa07b5d71d2aeb32cc77c484b4dee085a5bbbb920cedcbdb540`
- 编译：`c++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0`，glibc 2.39（本机编译、本机运行）
- 源码：仓库 HEAD `d9566cb`，加未提交改动（`run_manifest.json` 列出文件与 diff 的 sha256）。本次新增：
  - `clock_model.{h,cpp}`：桶内场景 `raw_after_timestamp`——插入位置固定为到所时间戳所在 10ms 桶的末尾
    （该桶全部历史事件之后），模型到所时刻取桶末 `bucket_start + 10ms − 1ns`，不做桶内潜在时刻抽样。
  - `order_injection.{h,cpp}`：计划项可选 `assert_seal_seq`；订单记录新增到所游标（前/后一条事件的 seq/time）与卖一量。
  - `injection_replay.{h,cpp}`：交易所侧应用每条历史事件时更新游标；首封事件应用后记录买一/卖一（`seal_checks.csv`）。
  - `backtest_v2_main.cpp`：`own_orders.csv` 末尾追加 5 列；输出 `seal_checks.csv`。
- 驱动：`tools/limit_tape_injection_check.py`；基础配置为复核方的 smoke 配置（sha256 `ea05d54a…`），
  仅改 cache_root、三段到所前延迟和桶内场景。

## 时间模型（raw_after_timestamp）

- 定时器触发于请求的 `arrival_time`（= 首封时间 + 50 ms，午休已按 r3 顺延），行情下行/策略计算/报单上行延迟均为 0、无抖动。
  没有用“看到首封”的桶内潜在时刻。
- Wind 逐笔时间戳为 10 ms 粒度，一个 10 ms 桶即一个原始时间戳；插在桶末 ＝ 先处理完时间戳 ≤ arrival_time 的
  全部委托、成交、撤单。每行断言：`prev_market_time ≤ arrival_time`，且下一条未处理事件（若有）`next_market_time > arrival_time`。
- 首封断言：请求给定的 `first_seal_seq` 事件应用到交易所盘口后，买一 == 涨停价且量 > 0、卖一量 == 0，且该事件时间 == 请求的 `first_seal_time`。200 条全部通过。
- `front_qty` = 到所瞬间交易所侧涨停价档位聚合量（不含自有 100 股）；并核对与执行层的到所前方量相等。
- 自有订单当日不撤；收盘后未成交部分按引擎规则日终过期（`own_orders.csv` 中 `fact_status=cancelled`、`fact_cancelled=100`，
  无撤单请求）。`filled_qty` 取 `own_fills.csv` 累计，与引擎 `fact_filled` 核对相等。
- 首笔成交时间 = 触发成交的市场事件原始时间戳（成交模型时刻所在 10 ms 桶的起点）。

## 数据口径

- 原始源：`/data/paper3/new_stock_c/data/wind_data/parquet_data`（与 tick_tape_004 相同），由 backtest_v2 自带的准备步骤生成事件缓存。
- 200 条全部为 tick_tape_004 的 qc=ok 股票日；其 `src_dup_*`（精确重复记录）与 `ghost_*/crossed_unrepaired`（交叉簿处理）计数全为 0，
  因此本样本上重复去重与前瞻修簿均不起作用；backtest_v2 本身不做前瞻修簿。
- 无隔离股票日被回放。

## 产物

- `injection_results_200.csv`：要求的 21 列，每条请求一行。
- `injection_results_diag.csv`：同上加首封时买一量、引擎终态、日终过期量、单条耗时。
- `own_fills_all.csv`：逐笔成交（日期、代码、订单 ID、成交 ID、市场事件 seq、原始时间、模型 ns、价、量、主动/被动）。
- `runs/<date>_<code>/`：每条的 config、plan、命令、完整日志、`own_orders.csv`、`own_fills.csv`、`seal_checks.csv`、
  `ledger.csv`、全日时间线 `sim_timeline.csv.gz`。事件缓存已删除（可由同一命令从 parquet 重建）。
- `anomalies/`：无（0 条 error）。
- `board_opened_check.md` 与 `board_opened_case/`：砸板分支核查，结论为**不满足**。
