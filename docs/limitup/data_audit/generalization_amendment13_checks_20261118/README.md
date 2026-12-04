# 第 13 节诊断与独立审计执行记录

执行授权和固定源代码：`38e29a5`，GENERALIZATION_PLAN 第 13 节。

**逻辑回归全部结果仍为待重核，未运行其 2026 年转移检验。** `diag_refit_hold_logit.json` 是登记诊断脚本的原始输出，本报告不对其作归因或判读。

封板 HGB、CPU LightGBM、GPU MLP 分别独立审计；只有该设置自己的审计退出码为 0 才读取 2026 年冻结表进行描述性转移检验。失败的设置停止，不放宽 1e-9 容差，不改模型、求解器、提示词、样本、种子、规则或阈值，不重跑旧结果。

RULES_EXT_PLAN 第 7 节四条只读缓存命令独立运行；核对不通过的结果不作解读。已知真值实验使用已完成的 known_truth_002，阶段 B、C 使用原缓存和 --legacy-ids。

## 各分支状态

| 分支 | 状态 |
|---|---|
| hold_lgbm_cpu | audit_failed_transfer_blocked |
| hold_logit_diagnostic | completed_uninterpreted |
| hold_mlp | audit_passed_transfer_failed |
| rules_loops_B | completed_frozen_checks_passed |
| rules_loops_C | completed_frozen_checks_passed |
| rules_loops_planted | completed_frozen_checks_passed |
| rules_single | completed_frozen_checks_passed |
| seal_hgb | audit_and_descriptive_transfer_completed |

## 文件与验证范围

- `status.json` 记录精确命令、进程、开始与结束时间、退出码以及每个分支的状态；各项 stdout 与 stderr 原样保留；GPU 错误的原始 stderr 以 `transfer_hold_mlp.stderr.log.gz` 精确保留，同名文本副本仅去除行尾空白以便浏览，详见 `archive_format.json`。
- 诊断使用和旧审计相同的 --refit 6 和默认种子，只读开发期表及原缓存，调度器比较写入脚本自己的临时目录并删除；不读 2026 年数据。
- 非逻辑回归设置的审计包含账本重放、缓存逐事件统计重算、6 个抽样模型独立求值及重拟合。各设置根模型门槛回执保留在 root_gates/。
- 转移检验的 JSON 及日志仅对审计通过的设置存在，不能把缺失的设置视为零增益。
- 本次执行不调用语言模型，子进程环境移除了 API 密钥。GPU 仅允许物理卡 0–4，未使用 5、6、7。
- 大缓存保留在实验磁盘，不提交；本目录的文件哈希在 manifest.sha256.json。原 160 次训练账本仍在先前 generalization_final_1c7d778_20261118 归档中。

所有结果交由登记作者判读；本报告不据诊断或转移结果修改结论。
