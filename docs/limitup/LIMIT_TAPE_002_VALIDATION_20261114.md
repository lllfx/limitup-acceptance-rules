# tick_tape_002：2023 年全量校验与重跑差异

2026-11-14；输入 `/workspace/public/paper3/limitup_pilot/tick_tape_002`。

**校验完成，但未通过：6,059 个股票日中有 48 个 failed_checks，要求是 0。** C++ manifest 的 `failed=0` 和 Python 退出码 0 只表示程序完成，不代表一致性检查通过。暂不进行 200 股票日订单注入对照，也不推进其余年份导出。

完整名单：[48 个结构失败股票日](data_audit/limit_tape_002_validation_20261114/failed_stock_days.csv)；[172 个 C++ qc=bad 股票日及原始诊断列](data_audit/limit_tape_002_validation_20261114/qc_bad_stock_days.csv)。

## 运行范围和版本

- 仅检查 2023 年：242 个日期，20230103—20231229；没有读取 2026 年行情。
- 输入 6,059 对 day/tape 文件，与 ready 清单的 2023 年键集合完全一致；manifest 另列的 8 条跳过记录是此前隔离的上市首日。
- day 必需字段齐全，股票/日期身份及 `upper/pre_close` 均与 ready 清单 ×10000 一致。
- 文件合计 1,414,918,311 字节，约 1.415 GB（不含根目录汇总文件）。C++ manifest 耗时 273.7 秒；Python 全量校验耗时 245.225 秒。
- 使用现有工作区的 **r2 未提交修改**：含 X 行及相应引用/时段检查和成交模拟。基准提交为 `e53b3f87c5a5c61d9017f096b49c470ffb8f5eba`，不能把本次结果当作该提交原版 r1 的结果。
- 运行前已执行现有已知答案测试，输出 `limit_tape: fill rules and checks OK`。三个源文件在运行前后哈希一致；本次没有修代码、调整阈值、删输入或新增排除规则。

| 运行源文件 | SHA256 |
|---|---|
| LIMIT_TAPE_FORMAT_20261114.md | `5e73ff9f85229f0d11b60e72986eae0c8acb253326b2cd786d3da867039319ad` |
| limit_tape.py | `9754e3ea89fc5ab4d78ceb8f4e9e14276c6d62999fa939e6c5f294bee9044b90` |
| test_limit_tape.py | `97b2b253807eda8ee2e7a640f630fc9de4c4ba2ac1bf0703e254fa5a577cee58` |

本次提交只归档报告和证据，不包含上述三个文件的工作区修改。证据目录保存了[源文件差分](data_audit/limit_tape_002_validation_20261114/source_r2.patch.gz)与三个 `.source` 快照，可复核实际运行版本。

运行命令（使用默认延迟，无判定参数覆盖）：

```bash
/root/mambaforge/envs/mamba_qlib_26/bin/python \
  /workspace/public/paper3/Recap/experiments/limitup_tick/limit_tape.py \
  --root /workspace/public/paper3/limitup_pilot/tick_tape_002 \
  --out /workspace/public/paper3/limitup_pilot/tick_tape_validation_002
```

标准输出已重定向到日志并在本报告转录，没有把结果表打印到控制台。另一个预先存在的 `tick_tape_002_validation` 目录没有覆盖。

## 仍需解决的差异

以下计数均为股票日数，同一股票日可同时触发多类检查，不能相加得到失败总数。

| 检查项 | 股票日数 |
|---|---:|
| 队列总量不等于逐单最新余量之和 | 40 |
| seq 非严格递增 | 31 |
| 数量字段出现负数 | 27 |
| F/C/X 引用不存在的 A | 11 |
| F/C/X 的 seq 不晚于对应 A（含 A 缺失） | 11 |
| 连续竞价时段出现 X | 5 |
| 收盘未涨停但带子末尾仍有涨停价买队列 | 4 |

**31 个序号问题均为重复 seq；这 48 个失败股票日中，没有发现 seq 倒退或 time 倒退。** C++ 的 `row_seq_regress` 字段名不应直接译为本次发生了序号倒退。“缺 A”会同时触发引用先后检查，后者的 11 条不能理解为另外 11 个独立乱序事件。

具体例子（CSV 行号含表头；数量和价格均沿用原始编码）：

| 日期 / 股票 | 异常位置 | 证据 |
|---|---|---|
| 20230530 / 000977 | CSV 第 50 行 | 11:19:52.140 出现 X，seq=18398315；X 按 r2 只允许表达集合竞价中低于涨停价的成交消耗，不能出现在连续竞价中。 |
| 20230913 / 000592 | CSV 第 3115 行 | F 引用 order_seq=1，没有 A；order_rest=-1；逐单余量和为 34,975,799，报告队列为 34,975,800。 |
| 20231117 / 000572 | CSV 第 15974、15975 行 | 两条 F 的 seq 同为 24364212，order_seq 同为 16599803，qty 同为 4500；order_rest 从 5600 变成 1100，队列也相差 4500。须核查重复来源及是否重复应用成交。 |
| 20230530 / 002395 | 最后一行，CSV 第 8964 行 | 最后队列仍有 4300；摘要 close_px=121000，upper=123000，收盘价低于涨停价。 |

全部示例的当前行、上一行及源 QC 原因见 [failure_examples.json](data_audit/limit_tape_002_validation_20261114/failure_examples.json)。这些是定位线索，尚未通过原始逐笔确定根因。

建议 C++ 侧按以下顺序核查：

1. 从重复 seq 的两条 F 追查源文件和合并过程；判断是源记录重复还是事件重复应用。不要只删带子重复行或重排 seq，行内队列和余量也必须保持一致。
2. 追查 order_seq=1 等未知引用和负余量；不能把 -1 改成 0 或伪造 A 来通过检查。若确属源数据损坏，保留可追溯 QC 证据，再单独确定处理规则。
3. 追查连续竞价 X 的触发路径和收盘残余队列；不能把连续竞价 X 简单改名为 C。队列每次变化必须有符合协议的逐单事件，真实成交与重建修正须区分。
4. 用新目录重跑并复核所有 172 个 qc=bad 的原因；结构失败清零之后，仍需解决或明确处置剩余源 QC 问题，再进入抽样订单注入对照。

失败按日期分布：

| 日期 | 失败股票日数 |
|---|---:|
| 20230530 | 4 |
| 20230913 | 2 |
| 20230914 | 2 |
| 20230925 | 2 |
| 20231009 | 4 |
| 20231117 | 21 |
| 20231221 | 13 |
| 合计 | 48 |

## 源 QC 和成交输出的限制

C++ 汇总自报 `qc=ok` 5,887 个、`qc=bad` 172 个。48 个结构失败全部在 `qc=bad` 中；另有 124 个 `qc=bad` 通过结构检查。结构检查通过只能说明已实现的内部约束没有报错，不能据此覆盖源 QC 标记。

Python 当前不按 `qc` 过滤。它跳过结构失败和无首封/开盘即涨停样本后，输出 5,437 个股票日 × 4 延迟 = 21,748 行成交模拟；其中 **118 个股票日、472 行来自 qc=bad 输入**。所以以下成交率只是诊断结果，不能用作正式验收、可交易性结论或默认剔除后的结果。本次没有重算排除 QC 样本的成交率。

终端摘要原样归档：

```json
{
 "stock_days": 6059,
 "failed_checks": 48,
 "fill_rate_by_latency": {
  "10": 0.8841272760713629,
  "50": 0.8350193121206547,
  "200": 0.8258230641898106,
  "1000": 0.7894059223836675
 },
 "fill_kind": {
  "marketable": 13509,
  "behind_filled": 4620,
  "": 3607,
  "emptied_without_ask": 12
 }
}
```

## 输出和证据位置

- 原始校验产物：`/workspace/public/paper3/limitup_pilot/tick_tape_validation_002/`，含 `checks.json`、`fills.csv`、日志和运行版本记录。
- [完整 checks.json](data_audit/limit_tape_002_validation_20261114/checks.json)：本次只有 48 个问题股票日，未触发脚本 200 条截断。
- [运行记录](data_audit/limit_tape_002_validation_20261114/execution.json)、[输入覆盖审计](data_audit/limit_tape_002_validation_20261114/input_inventory.json)、[成交输出 QC 对照](data_audit/limit_tape_002_validation_20261114/fills_qc_audit.json)。
- 证据目录包含逐个 day 文件的哈希（gzip）、48 个失败 tape 文件哈希、源快照与诊断脚本；未将 1.415 GB 输入带子提交到仓库。外置 `fills.csv` 的路径和哈希见 [external_outputs.json](data_audit/limit_tape_002_validation_20261114/external_outputs.json)。
- [SHA256SUMS.json](data_audit/limit_tape_002_validation_20261114/SHA256SUMS.json) 覆盖该目录其余证据文件。归档 CSV 仅将换行统一为 LF；原输出不变，patch 以 gzip 原样保存。

与第一版的差异报告是[另一份记录](LIMIT_TAPE_DELIVERY_DIFFS_20261114.md)。本次 day 字段和 first_seal_seq 的既有检查未报错；这不等同于已用原始逐笔独立验证所有首封前特征、盘口重建及成交规则。
