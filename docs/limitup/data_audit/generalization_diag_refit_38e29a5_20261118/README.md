# 逻辑回归重拟合诊断原始输出

按 `38e29a5` 的 GENERALIZATION_PLAN 第 13 节原样执行 `diag_refit.py --refit 6`，默认种子 20261117，退出码 0。

`diag_refit_hold_logit.json` 为脚本原始 JSON，包含 6 个模型、每模型 2023–2025 三个年份。已检查 JSON 能解析、数量和字段完整；本归档不对数值作解读、不作归因，不更改任何模型或判定规则。

逻辑回归全部结果仍为**待重核**，没有运行它的 2026 年转移检验。诊断只读开发期冻结表和原逻辑回归缓存；调度器路径使用脚本自己的临时空缓存，结束后删除，不改原缓存或任何旧结果。没有调用语言模型。

- `execution.json`：精确命令、开始及结束时间、退出码。
- `diag_refit_hold_logit.stderr.log`：原始标准错误输出。
- `environment.json`：实际包版本、线程库状态和固定源文件 SHA256，不含环境变量或密钥。
- `manifest.sha256.json`：本目录文件哈希。

封板 HGB、CPU LightGBM、GPU MLP 的独立审计及转移检验与规则补充结果，另由 `checks_amendment13_001` 流程归档。本目录只交付登记的逻辑回归诊断，供登记作者审核。
