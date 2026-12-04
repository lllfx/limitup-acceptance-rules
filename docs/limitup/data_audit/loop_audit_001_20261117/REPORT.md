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

## 列顺序与缓存键的只读排查

B 的 3 项失败均来自配置 `turnover_ratio`, `log(float_mv)`, `rank(turnover_ratio)` 在三个年份的重拟合；其余抽样配置未报差异。C 的 12 个抽样配置均与缓存完全一致。

冻结 `core.py` 的 `matrix()` 保留表达式列顺序，`model_id()` 却将表达式键排序后生成缓存标识。因此同一特征集合的不同列顺序会使用同一缓存，而固定随机种子的特征抽样仍依赖列索引（HGB `max_features=0.8`）。

真实 B 账本中，`loop_R1_llm_1` 和 `loop_R1_llm_2` 的第 1 轮提议 4 顺序为 `log(float_mv)`, `turnover_ratio`, `rank(turnover_ratio)`；`loop_R1_llm_3` 同一轮提议 4 交换了前两列。三条记录的缓存统计量完全相同；按第三条记录原列顺序重拟合却产生上述差异。这提供了具体的缓存别名缺陷证据，但本次没有补做拟合来确定缓存最初由哪种列顺序写入，也没有修复或重算正式实验。

- B：既有提议记录中发现 2 组相同特征集合的不同列顺序，共涉及 6 条记录。
- C：既有提议记录中发现 8 组相同特征集合的不同列顺序，共涉及 30 条记录。

完整记录见 [cache_order_review.json](cache_order_review.json)。这是对已保存账本的只读排查，不是新增评分。审计脚本原始输出、退出码和失败计数保持不变；B 不能报告为全部核对通过，也不能直接推断修正后 8/10 的结论是否改变。

[执行环境](execution_environment.json) · [重拟合覆盖核验](verification_details.json)
