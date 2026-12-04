# Hold 按比例持有规则小试：decision_002

提交：`b87554374697f87775e0d8ccf6b9af0e23fe59cd`。按冻结默认配置运行一次，退出码 0；脚本与依赖哈希未变化。输入截止日期为 2025-12-31，测试年为 2023、2024、2025，5 个种子，含 Alpha158。

此规则在看过阈值规则结果后设计、运行前登记；与原阈值结果并列报告，不替换它。结果仍使用冻结的 limit_list_d 事件与标签口径，未应用[2023 年 977 笔表间差异](../PRICE_ALIGNMENT_AUDIT_20261114.md)的价格口径对齐；该问题涉及标签、样本及派生特征，闭环前置数据门禁尚未通过。

## 运行命令

```bash
python experiments/limitup_pilot/decision_pilot_v2.py \
  --raw /data/paper3/data/raw --out /data/paper3/limitup_pilot/decision_002
```

使用已有 `/root/mambaforge/envs/mamba_qlib_26/bin/python`，没有覆盖任何默认实验参数。日志有与此前运行相同的两条 expm1 无效值警告，没有异常退出。

## 阈值规则一致性检查

通过：全部数值逐值一致。

共检查 78 项：逐年的测试事件数、交易日数、阈值持有比例，以及选择价值的均值、标准误、z、重训噪声和全部六组消融。最大绝对差为 `0`。核对只读取两次运行的结果文件，没有额外训练模型。

## 终端输出

```text
full model: selection value of each rule (z); share of w at 0 or 1; mean w
2023  threshold +0.1223 (z +15.3)  proportional +0.0285 (z +12.3)  winsor (z +12.2)  | at bounds 0.00  mean w 0.48
2024  threshold +0.2409 (z  +3.6)  proportional +0.0679 (z  +3.9)  winsor (z  +3.5)  | at bounds 0.00  mean w 0.48
2025  threshold +0.1571 (z  +7.7)  proportional +0.0458 (z  +9.4)  winsor (z  +9.0)  | at bounds 0.00  mean w 0.46

edits: z of the daily gain from keeping a feature group, by layer
2023 forecast            seal_quality +6.2  streak +1.3  size +1.1  price_history +0.5  market -0.2  alpha158 -1.2
2023 threshold           seal_quality +5.1  streak +1.1  size +0.0  price_history +0.5  market +2.0  alpha158 -0.8
2023 proportional        seal_quality +7.2  streak +0.3  size +0.3  price_history +0.5  market +0.1  alpha158 -2.8
2023 proportional_winsor seal_quality +7.1  streak +0.2  size +0.0  price_history +1.0  market +0.1  alpha158 -2.5
2024 forecast            seal_quality +2.5  streak -0.3  size -2.1  price_history +0.2  market +0.2  alpha158 +1.7
2024 threshold           seal_quality +1.4  streak +0.1  size -1.2  price_history +1.6  market -0.5  alpha158 +1.7
2024 proportional        seal_quality +2.6  streak +2.5  size +2.4  price_history +1.7  market +1.1  alpha158 +2.3
2024 proportional_winsor seal_quality +2.4  streak +2.3  size +0.6  price_history +1.7  market +1.0  alpha158 +2.1
2025 forecast            seal_quality +3.1  streak -0.6  size +1.2  price_history +2.0  market -0.5  alpha158 +1.8
2025 threshold           seal_quality +2.8  streak +0.5  size -0.5  price_history +0.9  market -0.5  alpha158 +1.4
2025 proportional        seal_quality +6.1  streak +0.7  size +1.5  price_history +1.5  market +3.2  alpha158 +1.8
2025 proportional_winsor seal_quality +6.7  streak +1.5  size +2.7  price_history +1.4  market +2.8  alpha158 +2.3
```

以上终端数值经过四舍五入，临界判定使用 JSON 中的完整精度。判定口径为 proportional，proportional_winsor 只作敏感性分析。按比例规则近似线性地使用预测值，其可确认性不能解读为“决策层问题已经解决”。

## 完整精度与追溯文件

- [完整精度结果](/workspace/public/paper3/limitup_pilot/decision_002/decision_v2.json)
- [阈值逐值核对](/workspace/public/paper3/limitup_pilot/decision_002/threshold_reproduction.json)
- [原始终端日志](/workspace/public/paper3/limitup_pilot/decision_002/terminal.log)
- [运行与哈希记录](/workspace/public/paper3/limitup_pilot/decision_002/execution.json)
