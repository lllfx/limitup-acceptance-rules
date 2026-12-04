# pilot_c2_001 完整终端输出

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
{"events": 120289, "days": 1455, "range": ["20200102", "20251231"], "by_year": {"2020": {"touched": 21377, "sealed": 16075}, "2021": {"touched": 20359, "sealed": 15423}, "2022": {"touched": 21239, "sealed": 15440}, "2023": {"touched": 12124, "sealed": 8764}, "2024": {"touched": 24136, "sealed": 17503}, "2025": {"touched": 21054, "sealed": 15272}}, "seeds": [0, 1, 2, 3, 4], "alpha158": true, "legacy": false, "contract": {"contract": "v2", "alias_rows_merged": {"daily": 1228, "stk_limit": 1238, "limit_list_d": 0}, "excluded": {"not_sh_sz": 876, "st_on_the_day": 41, "name_marked_st_or_delisting": 149}, "label_changes_by_year": {"2020": {"events": 21377, "raw_Z_closed_at_limit": 226, "raw_U_closed_below_limit": 0, "cont_changed": 45}, "2021": {"events": 20359, "raw_Z_closed_at_limit": 196, "raw_U_closed_below_limit": 0, "cont_changed": 43}, "2022": {"events": 21239, "raw_Z_closed_at_limit": 109, "raw_U_closed_below_limit": 0, "cont_changed": 27}, "2023": {"events": 12124, "raw_Z_closed_at_limit": 49, "raw_U_closed_below_limit": 0, "cont_changed": 11}, "2024": {"events": 24136, "raw_Z_closed_at_limit": 241, "raw_U_closed_below_limit": 0, "cont_changed": 72}, "2025": {"events": 21054, "raw_Z_closed_at_limit": 96, "raw_U_closed_below_limit": 0, "cont_changed": 28}}, "price_only_by_year": {"2020": {"closed_at_limit": 168, "closed_below_limit": 1851, "mean_close_vs_limit_when_below": -0.03645621202824109, "mean_return_limit_price_to_next_open_when_below": -0.04401371368234122}, "2021": {"closed_at_limit": 238, "closed_below_limit": 1530, "mean_close_vs_limit_when_below": -0.04216143173995786, "mean_return_limit_price_to_next_open_when_below": -0.05218574339495092}, "2022": {"closed_at_limit": 13, "closed_below_limit": 1528, "mean_close_vs_limit_when_below": -0.048498315454969944, "mean_return_limit_price_to_next_open_when_below": -0.05990196719561999}, "2023": {"closed_at_limit": 9, "closed_below_limit": 908, "mean_close_vs_limit_when_below": -0.04638248783050199, "mean_return_limit_price_to_next_open_when_below": -0.056662762165292944}, "2024": {"closed_at_limit": 193, "closed_below_limit": 3266, "mean_close_vs_limit_when_below": -0.04294936362427146, "mean_return_limit_price_to_next_open_when_below": -0.047075664688215196}, "2025": {"closed_at_limit": 16, "closed_below_limit": 983, "mean_close_vs_limit_when_below": -0.05183981112994943, "mean_return_limit_price_to_next_open_when_below": -0.06552417894095154}}}}

task label year  events  mean   base    strong  headroom   z    | null MDE80 | AUC base/strong or top-fifth
seal bin  2023   12124  +0.723  0.5908  0.5800  +0.0108   +3.9 | 0.0016     | 0.517 / 0.591
seal ret  2023   12124  +0.000  1.0060  0.9566  +0.0494   +4.4 | 0.0046     | +0.0152
seal bin  2024   24136  +0.725  0.5875  0.5777  +0.0098   +2.5 | 0.0023     | 0.534 / 0.599
seal ret  2024   24136  +0.004  1.0116  0.9851  +0.0265   +1.2 | 0.0121     | +0.0108
seal bin  2025   21054  +0.725  0.5869  0.5742  +0.0127   +7.5 | 0.0008     | 0.529 / 0.604
seal ret  2025   21054  +0.000  1.0021  0.9495  +0.0526   +7.3 | 0.0023     | +0.0174
hold bin  2023    8764  +0.213  0.4919  0.4400  +0.0519  +12.8 | 0.0018     | 0.683 / 0.759
hold ret  2023    8764  +0.023  0.9125  0.6654  +0.2471  +11.8 | 0.0040     | +0.0384
hold bin  2024   17503  +0.255  0.5468  0.5193  +0.0275   +1.8 | 0.0027     | 0.630 / 0.690
hold ret  2024   17503  +0.030  0.9614  0.7507  +0.2107   +5.1 | 0.0103     | +0.0402
hold bin  2025   15272  +0.230  0.5174  0.4734  +0.0440  +19.0 | 0.0012     | 0.650 / 0.730
hold ret  2025   15272  +0.023  0.9441  0.7222  +0.2219  +12.7 | 0.0032     | +0.0359

edits (remove one feature group): gain of keeping it, z; one test year each
seal bin 2023  seal_time +0.0029 (z +4.1)  streak +0.0001 (z +0.3)  size +0.0024 (z +4.7)  price_history +0.0006 (z +0.8)  market -0.0010 (z -1.0)  alpha158 +0.0033 (z +2.8)
seal ret 2023  seal_time +0.0023 (z +1.3)  streak +0.0000 (z +0.1)  size +0.0009 (z +0.8)  price_history -0.0014 (z -0.9)  market -0.0002 (z -0.1)  alpha158 +0.0051 (z +1.8)
seal bin 2024  seal_time +0.0055 (z +1.9)  streak +0.0004 (z +0.7)  size -0.0011 (z -0.9)  price_history +0.0033 (z +2.0)  market +0.0009 (z +1.0)  alpha158 +0.0060 (z +2.4)
seal ret 2024  seal_time -0.0044 (z -0.8)  streak -0.0027 (z -1.3)  size +0.0027 (z +1.3)  price_history +0.0040 (z +1.6)  market -0.0103 (z -0.6)  alpha158 +0.0063 (z +1.1)
seal bin 2025  seal_time +0.0035 (z +6.1)  streak +0.0001 (z +0.7)  size +0.0012 (z +2.5)  price_history +0.0014 (z +4.5)  market +0.0001 (z +0.4)  alpha158 +0.0026 (z +3.3)
seal ret 2025  seal_time +0.0035 (z +3.7)  streak +0.0001 (z +0.3)  size +0.0008 (z +1.3)  price_history +0.0029 (z +2.9)  market +0.0018 (z +1.3)  alpha158 +0.0065 (z +3.5)
hold bin 2023  seal_quality +0.0063 (z +3.8)  streak +0.0011 (z +3.6)  size +0.0026 (z +5.9)  price_history +0.0003 (z +1.0)  market +0.0003 (z +1.0)  alpha158 +0.0015 (z +1.6)
hold ret 2023  seal_quality +0.0818 (z +7.4)  streak -0.0002 (z -0.5)  size +0.0078 (z +4.0)  price_history -0.0011 (z -2.2)  market +0.0016 (z +0.9)  alpha158 +0.0120 (z +5.7)
hold bin 2024  seal_quality +0.0038 (z +0.5)  streak -0.0008 (z -0.6)  size -0.0004 (z -0.6)  price_history -0.0005 (z -0.9)  market -0.0003 (z -0.2)  alpha158 +0.0057 (z +3.4)
hold ret 2024  seal_quality +0.0334 (z +0.8)  streak -0.0006 (z -0.6)  size +0.0055 (z +3.2)  price_history -0.0007 (z -0.8)  market +0.0336 (z +1.6)  alpha158 +0.0087 (z +1.5)
hold bin 2025  seal_quality +0.0103 (z +9.5)  streak +0.0014 (z +4.4)  size -0.0003 (z -0.7)  price_history -0.0001 (z -0.6)  market +0.0005 (z +1.0)  alpha158 +0.0045 (z +5.1)
hold ret 2025  seal_quality +0.0587 (z +10.8)  streak +0.0010 (z +2.1)  size +0.0018 (z +1.3)  price_history +0.0007 (z +2.2)  market +0.0131 (z +2.5)  alpha158 -0.0006 (z -0.4)

```
