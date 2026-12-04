# 第 14 节条件放行与描述性转移执行记录

固定代码和执行授权：`3b53317`。

本目录原样交付登记输出，不对结果方向作解读。不重跑任何循环，不更改模型、求解器、容差、接受阈值或提议路径。独立求值器的第三层审计未通过记录保留，不因本次放行改成通过。

## 执行顺序

1. hold_lgbm_cpu 运行 diag_refit.py --refit 6；hold_logit 与 hold_lgbm_cpu 的 R1、R2 各运行 perturb_noise.py（固定 8 个扰动种子）。逻辑回归诊断复用第 13 节原始 JSON，不重跑。
2. 以上诊断 JSON 先归档并成功推送，之后才按第 14 节第 4 步三个条件逐设置检查。只有直接损失与缓存逐事件相同、矩阵差不超过 1e-12、两起点 ledger_disagrees 均为空，才进入该设置的 2026 年描述性转移。结果好坏不参与条件。
3. hold_mlp 按原脚本、参数、表和原空缓存独立重跑转移一次，只改输出位置以保留旧失败记录；再失败立即停止，不追加重试。其 core.py、gpu_models.py、fit_dispatch.py、sealed_eval.py 与上次相同，文件哈希见 environment.json。

全部子进程移除语言模型密钥，不调用语言模型；GPU 仅允许物理卡 0–4。诊断和扰动仅使用开发期数据，写入新的输出目录；原循环结果不动。

诊断先行提交：`ff1477f3ba256d3c363b712533afa13c8428e43c`。

## 条件检查

| 设置 | 直接拟合与缓存相同 | 矩阵差 ≤ 1e-12 | ledger_disagrees 空 | 放行 |
|---|---|---|---|---|
| hold_logit | True | True | True | True |
| hold_lgbm_cpu | True | True | True | True |

## 分支状态

| 分支 | 状态 |
|---|---|
| diag_refit_hold_lgbm_cpu | completed_uninterpreted |
| perturb_noise_hold_lgbm_cpu_R1 | completed_uninterpreted |
| perturb_noise_hold_lgbm_cpu_R2 | completed_uninterpreted |
| perturb_noise_hold_logit_R1 | completed_uninterpreted |
| perturb_noise_hold_logit_R2 | completed_uninterpreted |
| transfer_hold_lgbm_cpu | completed_descriptive_only |
| transfer_hold_logit | completed_descriptive_only |
| transfer_hold_mlp_retry_1 | failed_stop_no_more_retries |

JSON、日志无论方向如何都保留。若原始 traceback 含行尾空白，原件以同名 .gz 精确保留，文本副本仅去除行尾空白；映射与原始 SHA256 在 archive_format.json。manifest.sha256.json 给出本归档的文件哈希。
