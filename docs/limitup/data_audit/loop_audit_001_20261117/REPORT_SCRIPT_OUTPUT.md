# 阶段 B/C 独立核对报告

本次再次读取 2023 搜索窗和 2024–2025 晋级窗，仅重算并核对已存结果，不做新提议、模型选择或验收规则调整。未调用语言模型，未读取 2026 年行情。

审计脚本提交：`1c6f31801e7740e4213223fd5032ebc53c2767b3`；每阶段按脚本默认固定种子抽样重拟合 12 个模型配置。

总体：**存在失败，见下方记录**；原输入文件哈希 全部不变。

## 阶段 B

退出码 `1`；重放账本 `20`；失败项 `3`。

- hold forecast sample: 2023: train 43575, test 8764, 2024: train 52322, test 17503, 2025: train 69841, test 15272
- R1: sigma0 recomputed 0.000282174
- level 2: 842 evaluated proposals recomputed from cached losses, 0 without cache files
- level 3: 12 models refitted from scratch; largest per-event loss difference 0.241

[完整输出](phase_B_AUDIT.md)

```text
loop_R1_llm_3: refit of rank(turnover_ratio) year 2023 differs from the cache by 0.241
loop_R1_llm_3: refit of rank(turnover_ratio) year 2024 differs from the cache by 0.213
loop_R1_llm_3: refit of rank(turnover_ratio) year 2025 differs from the cache by 0.151
```

## 阶段 C

退出码 `0`；重放账本 `20`；失败项 `0`。

- hold forecast sample: 2023: train 43575, test 8764, 2024: train 52322, test 17503, 2025: train 69841, test 15272
- R2: sigma0 recomputed 0.000776221
- level 2: 830 evaluated proposals recomputed from cached losses, 0 without cache files
- level 3: 12 models refitted from scratch; largest per-event loss difference 0

[完整输出](phase_C_AUDIT.md)

输入快照覆盖 4855 个文件（冻结表、账本、汇总、费用账本、缓存和相关源码），前后 SHA256 对比结果 `True`。
