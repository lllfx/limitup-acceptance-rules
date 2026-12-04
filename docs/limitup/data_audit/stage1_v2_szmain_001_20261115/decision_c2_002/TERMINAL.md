# decision_c2_002 完整终端输出

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
full model: selection value of each rule (z); share of w at 0 or 1; mean w
2023  threshold +0.1217 (z +14.1)  proportional +0.0290 (z +12.6)  winsor (z +12.9)  | at bounds 0.00  mean w 0.48
2024  threshold +0.2559 (z  +3.7)  proportional +0.0642 (z  +3.6)  winsor (z  +3.5)  | at bounds 0.00  mean w 0.48
2025  threshold +0.1531 (z  +7.8)  proportional +0.0439 (z  +9.7)  winsor (z  +9.7)  | at bounds 0.00  mean w 0.45

edits: z of the daily gain from keeping a feature group, by layer
2023 forecast            seal_quality +6.3  streak -1.0  size +1.7  price_history -0.1  market -0.9  alpha158 -1.6
2023 threshold           seal_quality +6.2  streak +1.3  size +0.7  price_history -0.0  market +1.6  alpha158 -0.6
2023 proportional        seal_quality +8.4  streak +1.3  size +1.1  price_history +2.1  market -0.4  alpha158 -2.1
2023 proportional_winsor seal_quality +8.2  streak +1.0  size +0.8  price_history +2.0  market -0.6  alpha158 -1.9
2024 forecast            seal_quality +1.8  streak -1.0  size -0.6  price_history -1.9  market -1.8  alpha158 +3.1
2024 threshold           seal_quality +1.9  streak +0.8  size +0.8  price_history +1.5  market -0.2  alpha158 +3.1
2024 proportional        seal_quality +2.4  streak +1.9  size +0.9  price_history +1.8  market +1.2  alpha158 +2.4
2024 proportional_winsor seal_quality +2.3  streak +1.8  size +0.8  price_history +1.7  market +1.2  alpha158 +2.5
2025 forecast            seal_quality +3.3  streak +1.5  size -0.4  price_history +1.0  market -0.6  alpha158 +3.1
2025 threshold           seal_quality +2.9  streak -2.4  size -1.6  price_history -1.1  market -1.1  alpha158 +1.7
2025 proportional        seal_quality +7.2  streak -0.8  size +1.3  price_history +2.5  market +1.8  alpha158 +3.2
2025 proportional_winsor seal_quality +7.1  streak -0.6  size +1.4  price_history +2.8  market +1.9  alpha158 +3.1

```
