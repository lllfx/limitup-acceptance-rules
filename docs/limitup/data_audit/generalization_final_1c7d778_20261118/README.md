# 泛化实验完成记录

代码及放行登记：`1c7d778`。状态：`stopped_at_check`。

本归档保留逐运行账本、预算、根模型门槛、首次放行记录、审计输出、描述性 2026 年转移检验，以及 RULES_EXT_PLAN 第 7 节结果。不作论文判读，不更改主张、模型或阈值。

只有全部 160 次运行完成后才执行本流程；最终审计全部通过后才读取 2026 年表；转移检验只描述、不参与提议或选择。任何命令失败或核对不一致都停止后续步骤，不自动修改代码或重跑。

原运行 0 根据进程状态原样继续，放行前未读取其账本；它沿用既有进程版本，其余新运行固定在 `1c7d778`。所有新调用使用环境变量传入的官方接口密钥和原代理。每个设置与起点独占一个 5 美元预算文件；接口、模型名或解析异常会停止对应队列，无自动重试。CUDA G3 全部作废。

精确结果见 `checks/` 的各项日志及 JSON；当前流程状态见 `checks/status.json`。`api_bodies.jsonl.gz` 保存请求和应答正文及原文件哈希，不含 HTTP 请求头。`budgets/` 的账本包含放行前 0.03018 美元的首轮费用。

| 设置 | 起点 | 提议者 | 完成数 | 主规则前移 |
|---|---|---|---:|---:|
| hold_logit | R1 | random | 10/10 | 7/10 |
| hold_logit | R1 | llm | 10/10 | 8/10 |
| hold_logit | R2 | random | 10/10 | 4/10 |
| hold_logit | R2 | llm | 10/10 | 10/10 |
| seal_hgb | R1 | random | 10/10 | 5/10 |
| seal_hgb | R1 | llm | 10/10 | 10/10 |
| seal_hgb | R2 | random | 10/10 | 0/10 |
| seal_hgb | R2 | llm | 10/10 | 0/10 |
| hold_mlp | R1 | random | 10/10 | 0/10 |
| hold_mlp | R1 | llm | 10/10 | 0/10 |
| hold_mlp | R2 | random | 10/10 | 0/10 |
| hold_mlp | R2 | llm | 10/10 | 4/10 |
| hold_lgbm_cpu | R1 | random | 10/10 | 5/10 |
| hold_lgbm_cpu | R1 | llm | 10/10 | 9/10 |
| hold_lgbm_cpu | R2 | random | 10/10 | 1/10 |
| hold_lgbm_cpu | R2 | llm | 10/10 | 0/10 |
