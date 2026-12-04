# 阶段 A：R1 语言模型成本试验

阶段 A 成功完成，退出码 0。没有启动阶段 B/C，没有晋级窗模型评估、验收判定或封存期读取。

## 直接读数

- 模型：claude-opus-5-5，Anthropic 官方 Messages API，经用户指定代理连接；先以不生成内容的官方模型查询验证权限。密钥未记录。
- 3 轮 × 每轮请求 8 个提议，实际共返回 24 个，有效 20 个。
- 无效（不含重复）1 个，占 4.17%；重复 3 个，占 12.50%。拒绝原因按冻结代码分类，未人工重判，未补提议或追加调用。
- 3 次生成调用，累计输入 8,724、输出 3,779 token，按当日官方标准价累计 **$0.110476**；共享预算文件保持此累计值，上限 $200。
- 总运行 216.422 秒。有效且需要新拟合的提议，五种子拟合组平均耗时 8.100 秒，中位数 8.195 秒，范围 6.490–8.877 秒。
- 含根模型，共 21 个新拟合组；按冻结的每组 5 个种子计算，共 105 次模型拟合。组内并行，拟合线程限制为 1；n_jobs=32。

## 用量和费用（逐次调用）

| 轮 | 输入 token | 输出 token | 标准价美元 | 原响应提议数 | 解析后提议数 | stop_reason |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 2,283 | 1,064 | 0.030412 | 8 | 8 | end_turn |
| 2 | 2,908 | 1,081 | 0.033252 | 8 | 8 | end_turn |
| 3 | 3,533 | 1,634 | 0.046812 | 8 | 8 | end_turn |

单价取自 [Anthropic 官方定价页](https://claude.com/pricing)，北京时间 2026-11-16 获取（UTC 2026-11-15 16:20:52）：Opus 5.5 输入 $4/百万 token，输出 $20/百万 token。未请求批处理、提示缓存或 fast mode；返回的缓存读写 token 均为 0。此费用是返回用量乘官方价的估计，不是独立核验的账单。原网页快照、哈希和摘录随证据归档。

## 提议拟合耗时

“拟合组秒数”是 Joblib 执行该提议的五种子训练和预测的墙钟时间，包含调度开销，不是五个种子的 CPU 时间之和。“评估秒数”另含表达式/矩阵准备和缓存 I/O。拒绝的提议未拟合，记 0；根模型不计入上面的逐提议平均数。原始计时见 runtime_timings.jsonl。

| 轮 | 索引（从 0） | 提议名 | 拟合组秒数 | 评估秒数 | 状态/拒绝原因 |
| --- | ---: | --- | ---: | ---: | --- |
| 1 | 0 | seal_strength | 8.877 | 9.125 | 有效 |
| 1 | 1 | seal_timing | 8.260 | 8.486 | 有效 |
| 1 | 2 | consecutive_boards | 7.803 | 8.006 | 有效 |
| 1 | 3 | market_sentiment | 8.834 | 9.109 | 有效 |
| 1 | 4 | size_turnover | 7.995 | 8.185 | 有效 |
| 1 | 5 | one_word_board | 7.640 | 7.892 | 有效 |
| 1 | 6 | limit_size_class | 6.490 | 6.743 | 有效 |
| 1 | 7 | relative_seal_cross | 0.000 | 0.000 | feature is missing on more than 95% of the training events |
| 2 | 0 | size_turnover | 0.000 | 0.000 | duplicate of an earlier proposal in this run |
| 2 | 1 | seal_timing | 0.000 | 0.000 | duplicate of an earlier proposal in this run |
| 2 | 2 | streak | 0.000 | 0.000 | duplicate of an earlier proposal in this run |
| 2 | 3 | seal_xs_rank | 7.112 | 7.337 | 有效 |
| 2 | 4 | turnover_vs_history | 7.402 | 7.665 | 有效 |
| 2 | 5 | limit_band | 7.788 | 8.049 | 有效 |
| 2 | 6 | market_heat_interaction | 8.446 | 8.687 | 有效 |
| 2 | 7 | late_seal_weakness | 8.511 | 8.757 | 有效 |
| 3 | 0 | size_turnover_raw | 8.511 | 8.767 | 有效 |
| 3 | 1 | streak_board_type | 8.603 | 8.824 | 有效 |
| 3 | 2 | size_rank_turnover_z | 8.473 | 8.691 | 有效 |
| 3 | 3 | streak_and_session_order | 8.131 | 8.421 | 有效 |
| 3 | 4 | board_stability | 8.465 | 8.696 | 有效 |
| 3 | 5 | seal_strength_xs | 7.971 | 8.188 | 有效 |
| 3 | 6 | momentum_rank | 8.624 | 8.868 | 有效 |
| 3 | 7 | normalized_gap | 8.072 | 8.303 | 有效 |

## 复现与检查

- 源提交 `3a0f00e78bec7b8b38d256e0aa93d254cadd406f`，冻结源代码未修改。独立工作树执行；外部包装只加入计时、API 响应留存、代理设置和“仅许评估 2023”的断言。
- R1 / llm / run-id 0 / rounds 3 / per-round 8 / --no-promotion / n-jobs 32，单价参数 4 和 20，预算 200；完整参数、依赖版本和源文件哈希见 execution.json。
- 冻结表 SHA256：`3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf`，运行后不变。
- 所有 losses 调用都只请求 2023；缓存文件均为 2023，每个数组 8,764 条逐事件平均对数损失。输出没有 promo/accept/deployed，sigma0 为 null。
- 代码的 Bench 构造函数会物理加载整张 2020–2025 表、数值列及标签，并建立所有年份的划分元数据；表达式求值也会覆盖整张表。--no-promotion 保证的是不拟合/评分/统计晋级窗，**不是文件读取层面的隔离**。本次没有改变冻结实现。如果阶段 B 需要更强的隔离，必须在冻结前单独设计，不能把本次描述成“晋级期标签从未载入内存”。
- 原始 API 用量、预算累计和 summary.json 费用逐项一致；所有审计检查通过。没有读取 2026 年行情。

阶段 A 只测成本、有效率与耗时，不对第 3 关给结论。阶段 B 的规模尚未冻结，本次没有按便宜单价扩大规模，也未开始新运行。

## 路径

- 本容器：`/workspace/public/paper3/limitup_pilot/loop_A_001`；实验容器：`/data/paper3/limitup_pilot/loop_A_001`（若挂载 /paper3，去掉 /data）。
- 共享预算：`/data/paper3/limitup_pilot/loop_budget.json`，勿清零。
- 共享缓存：`/data/paper3/limitup_pilot/loop_cache/`。
- 完整终端输出：TERMINAL.md；原始汇总：summary.json；逐提议和响应：ledger.jsonl、api_response_*.json；计时与详细审计：runtime_timings.jsonl、audit_summary.json。

## 原始 summary.json

```json
{
  "root": "R1",
  "proposer": "llm",
  "run_id": 0,
  "rounds": 3,
  "returned": 24,
  "valid": 20,
  "rejected": {
    "feature is missing on more than 95% of the training events": 1,
    "duplicate of an earlier proposal in this run": 3
  },
  "head": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "last_secs",
    "open_times / ((last_secs - first_secs) / 3600 + 0.1)",
    "rank(first_secs)",
    "limit_times",
    "up_limit / pre_close - 1",
    "limit_times * (up_limit / pre_close - 1)"
  ],
  "spend_usd": 0.11047599999999999,
  "seconds": 214.28651237487793,
  "sigma0": null
}
```
