# 给 C++ 容器：2024、2025 年队列带导出

2026-11-15。Python 侧只准备清单和启动器，没有执行 C++。C++ 修改已经提交并推送为 `c640b14b6e6f6d61b668c37362f98d53b55abfb4`（`limit-tape-r3`），受 Git 管理的文件干净；无需再创建重复提交。未跟踪的 `data/` 保留，不纳入提交。

范围沿用 2023 年：深市主板、非 ST、10% 涨停价，所有 `record_U`、`record_Z`、`price_only` 类别保留。只导出 2024、2025；2026 年逐笔和日线内容均不读取。源输入是原来 59,142 行的 `tick_request_ready.csv`，没有按模型结果重选样本。

| 年 | 股票日 | 交易日 | record_U | record_Z | price_only |
|---|---:|---:|---:|---:|---:|
| 2024 | 12102 | 242 | 7419 | 3089 | 1594 |
| 2025 | 9889 | 243 | 6898 | 2531 | 460 |

在之前成功导出 2023 年、已安装 pyarrow 的 **C++ 容器**执行下列命令。`PAPER3_ROOT` 填该容器的共享盘挂载根；如果是 `/paper3`，只替换第一行。下面的 `/data/paper3` 对应 Python 容器的 `/workspace/public/paper3`。

```bash
PAPER3_ROOT=/data/paper3
nohup python "$PAPER3_ROOT/limitup_pilot/tick_export_2024_2025_001/run_exports.py"   --paper3-root "$PAPER3_ROOT"   > "$PAPER3_ROOT/limitup_pilot/tick_export_2024_2025_001/launcher.log" 2>&1 &
```

启动器先核对 C++ 提交、工作树、清单与 SHA256、新目录，再构建 `limit_tape_dump`，依次导出两个年份。导出器保持原来的默认并行度，不使用 `--overwrite`，不重导 2023，不运行订单注入或模型。构建并行度 `-j8` 仅用于编译。

输出：

- `<PAPER3_ROOT>/limitup_pilot/tick_tape_2024_001/`
- `<PAPER3_ROOT>/limitup_pilot/tick_tape_2025_001/`
- `<PAPER3_ROOT>/limitup_pilot/cpp_export_2024_2025_001/execution.json`：状态、提交、二进制 / CMake 配置 / 脚本哈希、命令与耗时。
- 同一执行目录的 `build.log`、`export_2024.log`、`export_2025.log`；启动错误另在 `launcher.log`。

预期 manifest 的 jobs/day_rows 分别为 12,102 / 9,889，failed 为 0；不符合就停下并保存日志，不自行更改生产规则或补造行。源数据质量坏记录照常输出和计数，不能为了导出成功率剔掉。

导出完成后回传 `execution.json`。Python 侧再按既有 `qc=bad` 和全天前瞻修簿规则生成各年的隔离名单，按日期报告分布、在模型打分前冻结，随后验证 r4 保留子集失败数。此步骤不在本启动器执行；也不自动启动 2024/2025 决策模型或深市主板闭环。

生产端格式仍是已验证的首封与队列定义；r4 是消费端成交判定规则。不能再用砸板 F 行的卖一推断成交。

共享盘文件：`tick_export_2024_2025_001/manifest.json`、`request_2024.csv`、`request_2025.csv`、`run_exports.py`。仓库归档见下面链接。启动器只做过 Python 语法和 `--help` 检查，尚未在真实 C++ 容器执行。

- [manifest.json](data_audit/tick_export_2024_2025_20261115/manifest.json)
- [request_2024.csv](data_audit/tick_export_2024_2025_20261115/request_2024.csv)
- [request_2025.csv](data_audit/tick_export_2024_2025_20261115/request_2025.csv)
- [run_exports.py](data_audit/tick_export_2024_2025_20261115/run_exports.py)
- [SHA256SUMS](data_audit/tick_export_2024_2025_20261115/SHA256SUMS)
