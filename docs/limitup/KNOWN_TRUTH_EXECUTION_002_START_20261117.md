# 已知真值校准：正式运行记录（进行中）

日期：2026-11-17。冻结拟合代码和登记稿：`c3c8526a8a2134c27190f858c9df9334eebdc15e`。

**实验已启动，尚未完成。此文件不是结果报告，不改变任何预登记统计参数或判读。**

## 正式输出与执行

- 当前有效执行目录：`/workspace/public/paper3/limitup_pilot/known_truth_002/`。
- 冻结表：`/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet`。
- 表 SHA256：`3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf`。
- 单次编辑：R1、R2 各 390 个；闭环：两个根、三个强度、每格十次，共 60 次，每次 6 轮 × 8 个提议。
- 两条单次编辑队列与六条闭环队列同时启动，每条 `n_jobs=16`，每次拟合限定单线程；机器有 128 个可用 CPU。
- 不调用语言模型，不使用 2026 封存期行情。当前结果不回填论文或用于选择参数。

`manifest.json` 保存源码提交、脚本哈希、输入哈希和完整命令。所有 stdout/stderr 写入 Markdown 文件；`status.json` 保存队列状态。

`PROGRESS.md`、`progress.json` 由只读观察脚本每 30 秒更新，包含单次编辑数、完整运行数和已记录提议数，不据此修改实验。拟合完成后，冻结的三个汇总/审计命令会依次执行，输出为：

- `calibration_summary.md`。
- `planted_summary.md`。
- `audit_original.md`。

另一个只读观察进程会在结束后提取两份汇总 JSON，生成 `REPORT.md`，并单独执行下面说明的审计兼容入口。观察器从不启动或重做拟合。

## 第一次尝试：临时存储位置错误，已保留

第一次目录 `known_truth_001` 在并发拟合时遇到：

```text
OSError: [Errno 28] No space left on device
...
_pickle.PicklingError: Could not pickle the task to send it to the workers.
```

上层 `PicklingError` 包装了 joblib 写临时 NumPy 映射文件时的 ENOSPC，不是提议无法序列化，也不是共享数据盘没有空间。

出错时检查：共享数据盘仍约有 953 GB 可用，`/tmp` 约 929 GB 可用，`/dev/shm` 共享内存临时区仅约 1.9 GB 可用。joblib 在条件允许时默认优先使用 `/dev/shm`；初次启动没有显式指定临时目录。这次失败后仅终止本任务的进程组，保留原目录、部分账本、缓存和错误日志。

第二次使用全新目录，显式设置：

```text
JOBLIB_TEMP_FOLDER=/workspace/public/paper3/limitup_pilot/known_truth_002/joblib_tmp
```

已通过实际工作进程的 `/proc/<pid>/environ` 和正在生成的临时目录验证新位置。冻结源码、种子、候选数、强度、轮数、验收规则均未改变。第一次失败不是一次结果不理想后的重跑。

失败证据、控制脚本和启动快照保存在 `data_audit/known_truth_002_start_20261117/`；完整失败目录留在共享盘。

## 原版审计器的兼容问题

运行前读代码发现：`audit_loop.py` 二层核对构造 `core.Bench(..., legacy_ids=LEGACY)` 时未传 `planted=True`，因此在按 `zn_` / `zs` 列名找缓存时会被原始白名单拒绝。拟合脚本正确启用了该开关，问题限于事后审计入口。

不修改冻结拟合代码，也不覆盖原版审计输出。新增 `audit_known_truth.py` 作为单独的只读兼容入口：

1. 要求完整的 60 次预登记运行网格，且全部是 planted 提议者。
2. 只将审计器创建 Bench 时的人造特征开关设为 `True`。
3. 复用原版账本重放与独立实现的逐日统计核对，保留列顺序键。
4. 禁止 `--refit`，不启动任何拟合。

正式结束时另外保存 `audit_compatible.md`；原版与兼容版退出码分别报告，不能把原版异常静默替换为通过。该入口目前已做语法及帮助入口检查，完整真实核对要等所有拟合结束。

## 解释时须保留的方法边界

冻结方案照常执行。人造信号的**植入强度**已知，但固定学习算法的真实总体损失增益并不是由强度直接给定。加入独立噪声列仍可能改变特征抽样和模型正则化，因此名义零信息对照的接受率不自动等于对所有真实零增益编辑的误接受率。对固定根模型换种子的差值也带有固定参考种子组的实现误差。

登记稿中的“植入检出率是真实特征检出率的上限”应作为事先写下的预期报告，不能当成已证明的数学上界。最终报告区分植入强度、实测平均增益和总体真值；不因这些解释限制改变本次运行规模或读数。
