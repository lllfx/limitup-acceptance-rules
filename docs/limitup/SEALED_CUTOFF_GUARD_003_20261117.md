# 截止日修订后执行记录与开发期核对诊断

冻结源提交：`28301473acd41adeac256025e09cf753ce9d13cf`。代码别名处理沿用登记修订 1；用户随后明确将结束日期改为 `20261116`。窗口修订在本次诊断和任何正式评价之前记录，原始文件未覆盖。

**当前状态：诊断通过；构表返回失败；正式评价和知识探测尚未启动。** 当前存在的 `events_sealed_002/events_sealed.parquet` 未获核对器放行，不能用于正式评价。

## 截止日与数据读取

- 原始下载目录保留：`/workspace/public/paper3/data/raw_sealed_2026_001/`。
- 新输入视图：`/workspace/public/paper3/data/raw_sealed_2026_to_20261116_001/`，仅为符号链接。daily、stk_limit、limit_list_d 各 209 个日文件，stock_st 11 个月文件；月内 ST 日期由原构表脚本按 `--end` 过滤。
- 排除 11 月 17 日的三个日文件，原 48 字节的空 `limit_list_d/20261117.csv.gz` 不改、不补、不删除。该空文件此前使原始诊断中止，记录保留在 `sealed_execution_002`。
- 11 月 16 日用来提供次日标签，14、15 日为周末，因此可评价事件截至 **2026-11-13**。全窗改为 2026-02 至 2026-11-13，严格子窗仍从 7 月 1 日开始；模型、特征、种子、主要终点和判定阈值不变。

[用户截止日修订记录](data_audit/sealed_cutoff_guard_003_20261117/sealed_execution_003/CUTOFF_AMENDMENT.json)

## 诊断输出

诊断退出码 0。共 32 对冲突、64 行，全部为 `stk_limit` 中 `300114.SZ` / `302132.SZ` 之间的冲突；没有其他代码，没有同一原代码同日重复。daily、limit_list_d、stock_st 扫描均完成，满足登记修订 1 的继续条件。

[完整诊断打印](data_audit/sealed_cutoff_guard_003_20261117/sealed_execution_003/step1_diagnose.md) · [逐行冲突与继续条件核验](data_audit/sealed_cutoff_guard_003_20261117/sealed_execution_003/diagnostic_decision.json)

## 构表输出

命令使用 `--end 20261116 --alias-conflict current`，输出到新目录 `events_sealed_002`；32 条旧代码冲突行按登记规则丢弃。退出码 1，原始错误为：

```text
77 development rows before the frozen table's last day are not in the frozen table
column differs on development rows: industry
column differs on development rows: last_time
```

构表计数：共 140415 行，匹配原冻结表 120488 行，新增开发期历史行 77 行，2026 年事件 19850 行、208 个事件日；原始日线截至 20261116。`development_identical_to_frozen` 为 **false**。

[完整构表打印及警告](data_audit/sealed_cutoff_guard_003_20261117/sealed_execution_003/step3_build.md) · [精确命令、退出码与完整性](data_audit/sealed_cutoff_guard_003_20261117/sealed_execution_003/preparation.json)

## 开发期只读排查

仅从新表中读取 `trade_date <= 20251231` 的开发期行，没有计算任何封存期结果，没有拟合。

77 条新行按事件日期分布：

| 事件日 | 行数 |
|---|---:|
| 20251229 | 2 |
| 20251230 | 1 |
| 20251231 | 74 |

**77 条的次日日期全部晚于 2025-12-31，按登记训练条件全部排除。** 其中 74 条在原冻结表末日之后；另外 3 条在 12 月 29/30 日，所以原脚本按最早事件日检查时把全部 77 条一起报告为错误。补入未来日线后，历史末行获得了次日日期；原表当时因没有后继行情而未保留这些行。

原表此前已记录 Parquet 的缺失对象表示变化：`industry`、`last_time` 的 NaN 读回为 None，见 `events_frozen_001/REPORT.md` 的“Parquet 读回核对”。本次新表和旧表均读回后，两列逐行相同，非缺失值也相同。原构表核对器把内存表和旧 Parquet 表分别转为字符串比较，因 `nan` / `None` 的表示不同而报错。

另外复核了实际登记训练集：

- 原冻结表与新表均为 **85,159 条训练行**，日期、股票代码和行顺序完全一致。
- 所有 **372 个数值列**（含特征与标签）逐值一致，缺失值位置一致，没有使用误差容忍阈值。
- 77 条额外历史行中，符合训练条件的行数为 **0**。

[开发期排查明细（含额外行键与标签日期）](data_audit/sealed_cutoff_guard_003_20261117/sealed_execution_003/development_guard_diagnosis.json)

## 最小修正草案（尚未应用）

补丁只修核对器两处：

1. 新增历史行只有在次日日期存在且严格晚于 2025-12-31 时才允许；有开发期标签或缺失标签日期则继续报错。
2. 文本列仅统一双方都缺失的表示；非缺失文本仍逐值比较，数值列仍保持原来的精确比较。

[可审阅补丁](data_audit/sealed_cutoff_guard_003_20261117/sealed_execution_003/proposed_guard_fix/guard_fix.patch) · [修正后文件草案](data_audit/sealed_cutoff_guard_003_20261117/sealed_execution_003/proposed_guard_fix/freeze_events_sealed.py) · [10 项已知答案检查](data_audit/sealed_cutoff_guard_003_20261117/sealed_execution_003/proposed_guard_fix/known_answer_checks.json)

检查覆盖数值微小变化被拒绝、文本实际变化被拒绝、缺失值与字符串 `nan` 区分、带开发期或缺失标签日期的新增行被拒绝。补丁尚未应用到冻结源码，尚未按新补丁重新构表。

依据用户“要看到 `development_identical_to_frozen: true` 和空的 `problems`，才能继续”的要求，当前不启动一次性正式评价。若登记核对器修订后继续，应使用新的构表目录，保留当前失败表及日志。

## 完整性与费用

- 本次 10251 个输入文件前后 SHA256 一致，包括既有开发期表、旧缓存账本和本次输入原文件；冻结源码没有修改。
- 原始下载、第一次失败目录与本次失败输出全部保留。
- 正式输出目录 `sealed_eval_001` 不存在；没有正式评价、没有知识探测、没有语言模型费用。
- 2026 年逐笔数据未读。
- 本次诊断与构表耗时 274.8 秒。此前完成的晋级窗分解不重复运行，结果仍在 `sealed_execution_001/step5_promo.md`。

归档入口：[完整证据、覆盖边界与未应用补丁](data_audit/sealed_cutoff_guard_003_20261117/README.md)。当前提交仅归档，不应用补丁、不修改冻结核对器、不启动正式评价。
