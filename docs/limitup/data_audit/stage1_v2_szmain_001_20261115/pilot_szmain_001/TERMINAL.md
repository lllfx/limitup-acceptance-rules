# pilot_szmain_001 完整终端输出

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
{"events": 54142, "days": 1455, "range": ["20200102", "20251231"], "by_year": {"2020": {"touched": 7871, "sealed": 5907}, "2021": {"touched": 9167, "sealed": 6983}, "2022": {"touched": 11652, "sealed": 8637}, "2023": {"touched": 5595, "sealed": 4094}, "2024": {"touched": 10488, "sealed": 7515}, "2025": {"touched": 9369, "sealed": 6886}}, "seeds": [0, 1, 2, 3, 4], "alpha158": true, "legacy": false, "contract": {"contract": "v2", "alias_rows_merged": {"daily": 1228, "stk_limit": 1238, "limit_list_d": 0}, "excluded": {"not_sh_sz": 876, "st_on_the_day": 41, "name_marked_st_or_delisting": 149}, "label_changes_by_year": {"2020": {"events": 21377, "raw_Z_closed_at_limit": 226, "raw_U_closed_below_limit": 0, "cont_changed": 45}, "2021": {"events": 20359, "raw_Z_closed_at_limit": 196, "raw_U_closed_below_limit": 0, "cont_changed": 43}, "2022": {"events": 21239, "raw_Z_closed_at_limit": 109, "raw_U_closed_below_limit": 0, "cont_changed": 27}, "2023": {"events": 12124, "raw_Z_closed_at_limit": 49, "raw_U_closed_below_limit": 0, "cont_changed": 11}, "2024": {"events": 24136, "raw_Z_closed_at_limit": 241, "raw_U_closed_below_limit": 0, "cont_changed": 72}, "2025": {"events": 21054, "raw_Z_closed_at_limit": 96, "raw_U_closed_below_limit": 0, "cont_changed": 28}}, "price_only_by_year": {"2020": {"closed_at_limit": 168, "closed_below_limit": 1851, "mean_close_vs_limit_when_below": -0.03645621202824109, "mean_return_limit_price_to_next_open_when_below": -0.04401371368234122}, "2021": {"closed_at_limit": 238, "closed_below_limit": 1530, "mean_close_vs_limit_when_below": -0.04216143173995786, "mean_return_limit_price_to_next_open_when_below": -0.05218574339495092}, "2022": {"closed_at_limit": 13, "closed_below_limit": 1528, "mean_close_vs_limit_when_below": -0.048498315454969944, "mean_return_limit_price_to_next_open_when_below": -0.05990196719561999}, "2023": {"closed_at_limit": 9, "closed_below_limit": 908, "mean_close_vs_limit_when_below": -0.04638248783050199, "mean_return_limit_price_to_next_open_when_below": -0.056662762165292944}, "2024": {"closed_at_limit": 193, "closed_below_limit": 3266, "mean_close_vs_limit_when_below": -0.04294936362427146, "mean_return_limit_price_to_next_open_when_below": -0.047075664688215196}, "2025": {"closed_at_limit": 16, "closed_below_limit": 983, "mean_close_vs_limit_when_below": -0.05183981112994943, "mean_return_limit_price_to_next_open_when_below": -0.06552417894095154}}, "market": {"name": "szmain", "kept": 54142, "dropped_other_board": 66014, "dropped_not_10pct_limit": 133}}}

task label year  events  mean   base    strong  headroom   z    | null MDE80 | AUC base/strong or top-fifth
seal bin  2023    5595  +0.732  0.5823  0.5698  +0.0125   +4.5 | 0.0021     | 0.504 / 0.600
seal ret  2023    5595  +0.000  0.9998  0.9540  +0.0457   +4.6 | 0.0065     | +0.0158
seal bin  2024   10488  +0.717  0.5970  0.5891  +0.0079   +1.8 | 0.0029     | 0.537 / 0.596
seal ret  2024   10488  +0.003  1.0112  0.9794  +0.0319   +2.8 | 0.0170     | +0.0121
seal bin  2025    9369  +0.735  0.5776  0.5675  +0.0102   +4.2 | 0.0016     | 0.522 / 0.596
seal ret  2025    9369  +0.001  0.9997  0.9561  +0.0436   +6.0 | 0.0038     | +0.0158
hold bin  2023    4094  +0.216  0.5018  0.4624  +0.0394   +7.0 | 0.0025     | 0.675 / 0.733
hold ret  2023    4094  +0.021  0.9223  0.7004  +0.2219   +9.0 | 0.0065     | +0.0348
hold bin  2024    7515  +0.263  0.5551  0.5287  +0.0264   +2.3 | 0.0039     | 0.629 / 0.684
hold ret  2024    7515  +0.028  0.9375  0.7153  +0.2222   +4.6 | 0.0103     | +0.0389
hold bin  2025    6886  +0.245  0.5345  0.4941  +0.0404  +11.1 | 0.0016     | 0.659 / 0.718
hold ret  2025    6886  +0.022  0.9393  0.7559  +0.1834  +10.0 | 0.0041     | +0.0319

edits (remove one feature group): gain of keeping it, z; one test year each
seal bin 2023  seal_time +0.0013 (z +2.1)  streak +0.0003 (z +1.3)  size +0.0014 (z +2.6)  price_history +0.0004 (z +0.4)  market -0.0004 (z -0.4)  alpha158 +0.0048 (z +3.1)
seal ret 2023  seal_time +0.0012 (z +0.8)  streak +0.0003 (z +0.4)  size +0.0017 (z +1.4)  price_history +0.0001 (z +0.1)  market +0.0021 (z +1.3)  alpha158 +0.0075 (z +2.4)
seal bin 2024  seal_time +0.0024 (z +3.3)  streak -0.0000 (z -0.2)  size +0.0011 (z +1.3)  price_history +0.0014 (z +2.3)  market +0.0002 (z +0.5)  alpha158 +0.0074 (z +2.0)
seal ret 2024  seal_time -0.0028 (z -0.5)  streak -0.0018 (z -0.9)  size +0.0001 (z +0.1)  price_history +0.0033 (z +1.2)  market +0.0081 (z +1.6)  alpha158 +0.0207 (z +1.0)
seal bin 2025  seal_time +0.0016 (z +2.3)  streak -0.0003 (z -1.6)  size +0.0005 (z +0.9)  price_history +0.0010 (z +2.5)  market -0.0003 (z -0.7)  alpha158 +0.0024 (z +2.0)
seal ret 2025  seal_time +0.0027 (z +1.7)  streak +0.0002 (z +0.4)  size +0.0017 (z +2.2)  price_history +0.0008 (z +0.7)  market -0.0015 (z -0.8)  alpha158 +0.0036 (z +1.5)
hold bin 2023  seal_quality +0.0017 (z +1.0)  streak -0.0001 (z -0.2)  size +0.0030 (z +3.0)  price_history -0.0005 (z -1.6)  market +0.0003 (z +0.6)  alpha158 -0.0001 (z -0.1)
hold ret 2023  seal_quality +0.0620 (z +5.9)  streak +0.0013 (z +1.9)  size +0.0102 (z +4.8)  price_history -0.0002 (z -0.2)  market +0.0066 (z +3.1)  alpha158 -0.0004 (z -0.1)
hold bin 2024  seal_quality +0.0057 (z +1.4)  streak +0.0011 (z +1.3)  size +0.0005 (z +0.4)  price_history +0.0007 (z +1.9)  market +0.0004 (z +0.5)  alpha158 +0.0023 (z +1.5)
hold ret 2024  seal_quality +0.0373 (z +0.8)  streak -0.0007 (z -0.4)  size +0.0084 (z +3.3)  price_history +0.0010 (z +0.9)  market +0.0482 (z +1.8)  alpha158 +0.0039 (z +1.5)
hold bin 2025  seal_quality +0.0087 (z +6.1)  streak +0.0011 (z +3.9)  size +0.0012 (z +2.1)  price_history +0.0001 (z +0.5)  market -0.0001 (z -0.2)  alpha158 +0.0033 (z +3.0)
hold ret 2025  seal_quality +0.0547 (z +6.9)  streak +0.0012 (z +2.2)  size +0.0057 (z +2.6)  price_history +0.0004 (z +0.7)  market +0.0072 (z +1.8)  alpha158 -0.0005 (z -0.2)

```
