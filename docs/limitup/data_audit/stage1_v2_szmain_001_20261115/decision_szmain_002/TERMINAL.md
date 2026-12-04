# decision_szmain_002 完整终端输出

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
full model: selection value of each rule (z); share of w at 0 or 1; mean w
2023  threshold +0.0520 (z  +8.9)  proportional +0.0120 (z  +8.4)  winsor (z  +8.5)  | at bounds 0.00  mean w 0.47
2024  threshold +0.1325 (z  +3.9)  proportional +0.0305 (z  +3.7)  winsor (z  +3.7)  | at bounds 0.00  mean w 0.48
2025  threshold +0.0620 (z  +6.9)  proportional +0.0167 (z  +8.9)  winsor (z  +9.0)  | at bounds 0.00  mean w 0.45

edits: z of the daily gain from keeping a feature group, by layer
2023 forecast            seal_quality +3.8  streak +0.9  size -1.6  price_history +0.2  market -1.9  alpha158 -0.4
2023 threshold           seal_quality +2.7  streak -1.4  size -2.7  price_history +0.1  market -1.7  alpha158 -1.0
2023 proportional        seal_quality +4.4  streak +1.8  size -2.8  price_history -0.9  market -0.4  alpha158 -1.8
2023 proportional_winsor seal_quality +4.4  streak +1.8  size -3.2  price_history -0.9  market -0.4  alpha158 -1.7
2024 forecast            seal_quality +1.5  streak -1.0  size -0.4  price_history +0.6  market -0.1  alpha158 +2.6
2024 threshold           seal_quality +1.4  streak -0.2  size +0.2  price_history +1.0  market -0.7  alpha158 +2.9
2024 proportional        seal_quality +1.7  streak -2.0  size -0.9  price_history -1.5  market +1.3  alpha158 +1.4
2024 proportional_winsor seal_quality +1.6  streak -1.9  size -1.0  price_history -1.6  market +1.3  alpha158 +1.3
2025 forecast            seal_quality +0.6  streak -0.5  size -0.5  price_history -1.1  market -1.1  alpha158 +2.7
2025 threshold           seal_quality +1.4  streak +0.3  size -1.1  price_history +0.3  market -1.2  alpha158 +2.6
2025 proportional        seal_quality +4.5  streak +2.5  size -2.4  price_history +1.6  market +1.3  alpha158 +2.1
2025 proportional_winsor seal_quality +4.3  streak +2.3  size -2.8  price_history +1.5  market +1.2  alpha158 +2.1

```
