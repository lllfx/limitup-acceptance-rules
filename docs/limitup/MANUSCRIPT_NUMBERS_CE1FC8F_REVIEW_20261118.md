# ce1fc8f：MLP 新增数字与全稿数值表重核

核对版本：`ce1fc8f`，包含 `a9e4cc2` 的引用措辞修改。只读取已提交的账本、汇总、评价 JSON、图源 CSV 和论文源文件；没有拟合模型、调用 API、读取逐事件行情表、重新评估封存期或作任何模型选择。正文和实验输出未修改。

**结果：新增五个数字及附带的 z 值全部正确；重跑数字审计，共 5,998 项检查，0 项失败，退出码 0。** 检查数包含跨文件记账和结构检查，不代表独立实验或独立统计检验的数量。

## 新增数字对照

原始证据：[第 15 节 MLP 转移 JSON](data_audit/generalization_amendment15_mlp_transfer_20261118/transfer_hold_mlp.json)。以下五行均为四舍五入后与正文一致，脚本从实际正文解析数值再作比较。

| 论文数值 | 原始精确值 | 对象及合并口径 | 附带 z：原值 → 稿中 | 结论 |
|---|---:|---|---|---|
| 0.0115 | 0.011485431216356328 | R1 / LLM / naive，10 次全部运行，2026 全窗相对根模型 | 7.419882996930072 → 7.4 | 相符 |
| 0.0093 | 0.009282459395764681 | R1 / naive，LLM 10 次减 random 10 次，2026 全窗 | 7.719420535131833 → 7.7 | 相符 |
| 0.0016 | 0.0015974112889840903 | R2 / LLM / F，仅前移的 4 次运行，2026 全窗相对根模型 | 1.4106671667352326 → 1.4 | 相符 |
| 0.0086 | 0.008609674354278963 | 同一批 R2 / LLM / F 的 4 次前移运行，晋级窗相对根模型 | — | 相符 |
| 0.0033 | 0.003277272201156771 | R1 / LLM / naive，10 次全部运行，晋级窗相对根模型 | — | 相符 |

前三个增益分别来自 `pooled["R1/llm/naive/all_runs"].sealed.full.mean`、`contrasts["R1/naive/llm_minus_random"].full.mean`、`pooled["R2/llm/F/moved_runs"].sealed.full.mean`。最后两个来自相应 pooled 项的 `promo_gain_mean`。

**0.0016 和 0.0086 的分母是 4，不是 10。** 原 JSON 中 R2 主规则合并全部 10 次的均值分别为 0.0006389645155936364、0.0034438697417115854，约为前移 4 次口径的 4/10。脚本明确检查了这个缩放关系。正文以“Those four deployments”引出，现有表述正确。

表 8 的网络行 `none` 表示 R1 主规则没有部署；其脚注单独报告 naive 的 0.0115 (7.4)、相对随机的 0.0093 (7.7)，不能把脚注误当成主规则的收益。脚注、正文推广概括、引言、摘要中的重复数值也已核对。署名版 `paper/arxiv_limitup/main.tex` 的摘要及神经网络段落与投稿源文件一致（忽略空白）。

## 本次脚本更新

- 将第 15 节 MLP 转移 JSON 加入 pooled 均值、运行数、z、下界和 LLM–random 差值的既有核对流程；不使用 z 的平均值代替 pooled 统计量。
- 为五个新增数字建立显式的“正文位置—根模型—规则—窗口—全部/前移运行—JSON 字段”对照，另存 CSV。
- 从实际正文读取费用数值，确认现在的 21.60 美元对应账本精确总额 21.601956。
- 将已修正的 HAC/t 检验描述和小试跨年判据纳入当前版本的检查，保留原始数据，不再把旧稿错误文字作为固定预期。
- 确认表 4 的随机提议者四行已补齐，接受数、前移数、增益全部匹配原账本。
- 从 Git 自动记录当前论文源文件最后修改提交，写入新的审计目录；如果输出目录已存在则拒绝覆盖，旧 `7a2353e` 审计完整保留。

## 归档与复现

- [完整逐项检查及输入 SHA256](data_audit/manuscript_numbers_ce1fc8f_20261118/checks.json)
- [新增五个数字 CSV 对照表](data_audit/manuscript_numbers_ce1fc8f_20261118/new_mlp_claims.csv)
- [终端原文](data_audit/manuscript_numbers_ce1fc8f_20261118/terminal.log)、[执行命令及退出码](data_audit/manuscript_numbers_ce1fc8f_20261118/execution.json)
- 脚本：[audit_manuscript_numbers.py](../../paper/tools/audit_manuscript_numbers.py)

重现时使用新目录，避免覆盖本次记录：

```bash
python paper/tools/audit_manuscript_numbers.py --out /tmp/manuscript_numbers_ce1fc8f_reproduction
```

审计以归档结果为依据，核对抄录、运行分母、均值合并、规则计数与统计量算术关系；没有从原始逐事件预测重新估计 HAC 标准误，也不独立证实外部文献或模型知识截止声明。当前投稿 PDF 共 11 页，结论在第 8 页，参考文献从第 9 页开始；这只是本地文件事实，不构成对 KDD 2027 官方格式政策的确认。
