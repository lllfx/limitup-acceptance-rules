# decision_szmain_001 完整终端输出

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
{"events": 54222, "settled_after_suspension": 80, "seeds": [0, 1, 2, 3, 4], "cost": 0.002, "quantile": 0.8, "contract": {"contract": "v2", "alias_rows_merged": {"daily": 1228, "stk_limit": 1238, "limit_list_d": 0}, "excluded": {"not_sh_sz": 879, "st_on_the_day": 42, "name_marked_st_or_delisting": 149}, "label_changes_by_year": {"2020": {"events": 21415, "raw_Z_closed_at_limit": 226, "raw_U_closed_below_limit": 0, "cont_changed": 46}, "2021": {"events": 20398, "raw_Z_closed_at_limit": 196, "raw_U_closed_below_limit": 0, "cont_changed": 43}, "2022": {"events": 21273, "raw_Z_closed_at_limit": 109, "raw_U_closed_below_limit": 0, "cont_changed": 27}, "2023": {"events": 12138, "raw_Z_closed_at_limit": 49, "raw_U_closed_below_limit": 0, "cont_changed": 11}, "2024": {"events": 24163, "raw_Z_closed_at_limit": 241, "raw_U_closed_below_limit": 0, "cont_changed": 72}, "2025": {"events": 21101, "raw_Z_closed_at_limit": 96, "raw_U_closed_below_limit": 0, "cont_changed": 30}}, "price_only_by_year": {"2020": {"closed_at_limit": 168, "closed_below_limit": 1851, "mean_close_vs_limit_when_below": -0.03645621202824109, "mean_return_limit_price_to_next_open_when_below": -0.04401371368234122}, "2021": {"closed_at_limit": 238, "closed_below_limit": 1530, "mean_close_vs_limit_when_below": -0.04216143173995786, "mean_return_limit_price_to_next_open_when_below": -0.05218574339495092}, "2022": {"closed_at_limit": 13, "closed_below_limit": 1528, "mean_close_vs_limit_when_below": -0.048498315454969944, "mean_return_limit_price_to_next_open_when_below": -0.05990196719561999}, "2023": {"closed_at_limit": 9, "closed_below_limit": 908, "mean_close_vs_limit_when_below": -0.04638248783050199, "mean_return_limit_price_to_next_open_when_below": -0.056662762165292944}, "2024": {"closed_at_limit": 193, "closed_below_limit": 3266, "mean_close_vs_limit_when_below": -0.04294936362427146, "mean_return_limit_price_to_next_open_when_below": -0.047075664688215196}, "2025": {"closed_at_limit": 16, "closed_below_limit": 983, "mean_close_vs_limit_when_below": -0.05183981112994943, "mean_return_limit_price_to_next_open_when_below": -0.06552417894095154}}, "market": {"name": "szmain", "kept": 54222, "dropped_other_board": 66133, "dropped_not_10pct_limit": 133}}}

full model: mean daily selection value (z), mean daily P&L (z), orders per seed, fill rate, net payoff per fill
seal payoff  2023 optimistic   sel +0.0648 (z  +5.3)  P&L +0.0601 (z  +4.4)  orders    619  fill 1.00  per fill +0.0235  | sel null MDE80 0.0086
seal payoff  2023 neutral      sel +0.0134 (z  +2.3)  P&L -0.0039 (z  -0.6)  orders    619  fill 0.65  per fill -0.0024  | sel null MDE80 0.0076
seal payoff  2023 pessimistic  sel +0.0027 (z  +0.5)  P&L -0.0327 (z  -5.4)  orders    619  fill 0.40  per fill -0.0316  | sel null MDE80 0.0074
seal p_seal  2023 optimistic   sel +0.0378 (z  +4.4)  P&L +0.0346 (z  +3.6)  orders    422  fill 1.00  per fill +0.0199  | sel null MDE80 0.0090
seal p_seal  2023 neutral      sel +0.0102 (z  +3.3)  P&L -0.0016 (z  -0.5)  orders    422  fill 0.68  per fill -0.0014  | sel null MDE80 0.0066
seal p_seal  2023 pessimistic  sel +0.0082 (z  +2.6)  P&L -0.0159 (z  -4.9)  orders    422  fill 0.37  per fill -0.0249  | sel null MDE80 0.0060
seal payoff  2024 optimistic   sel +0.1433 (z  +3.5)  P&L +0.1557 (z  +2.8)  orders   3780  fill 1.00  per fill +0.0100  | sel null MDE80 0.0461
seal payoff  2024 neutral      sel +0.0506 (z  +1.5)  P&L -0.0278 (z  -0.8)  orders   3780  fill 0.81  per fill -0.0022  | sel null MDE80 0.0459
seal payoff  2024 pessimistic  sel +0.0264 (z  +0.9)  P&L -0.1784 (z  -5.4)  orders   3780  fill 0.55  per fill -0.0206  | sel null MDE80 0.0430
seal p_seal  2024 optimistic   sel +0.1205 (z  +3.2)  P&L +0.1329 (z  +2.9)  orders   3789  fill 1.00  per fill +0.0085  | sel null MDE80 0.0245
seal p_seal  2024 neutral      sel +0.0418 (z  +1.3)  P&L -0.0367 (z  -1.3)  orders   3789  fill 0.81  per fill -0.0029  | sel null MDE80 0.0219
seal p_seal  2024 pessimistic  sel +0.0313 (z  +0.9)  P&L -0.1739 (z  -7.1)  orders   3789  fill 0.50  per fill -0.0224  | sel null MDE80 0.0207
seal payoff  2025 optimistic   sel +0.1208 (z  +8.0)  P&L +0.1136 (z  +7.1)  orders   1288  fill 1.00  per fill +0.0214  | sel null MDE80 0.0105
seal payoff  2025 neutral      sel +0.0250 (z  +3.0)  P&L -0.0083 (z  -1.1)  orders   1288  fill 0.66  per fill -0.0024  | sel null MDE80 0.0093
seal payoff  2025 pessimistic  sel +0.0053 (z  +0.8)  P&L -0.0644 (z  -8.4)  orders   1288  fill 0.42  per fill -0.0292  | sel null MDE80 0.0082
seal p_seal  2025 optimistic   sel +0.0679 (z  +5.6)  P&L +0.0627 (z  +5.0)  orders    939  fill 1.00  per fill +0.0162  | sel null MDE80 0.0129
seal p_seal  2025 neutral      sel +0.0147 (z  +2.4)  P&L -0.0095 (z  -1.7)  orders    939  fill 0.70  per fill -0.0035  | sel null MDE80 0.0089
seal p_seal  2025 pessimistic  sel +0.0121 (z  +2.3)  P&L -0.0387 (z  -6.3)  orders    939  fill 0.39  per fill -0.0258  | sel null MDE80 0.0080
hold intraday 2023              sel +0.0520 (z  +8.9)  gain over open +0.0186 (z  +2.9)  kept 0.40  intraday all -0.0049 kept +0.0027 | sel null MDE80 0.0099
hold intraday 2024              sel +0.1325 (z  +3.9)  gain over open +0.0595 (z  +1.0)  kept 0.45  intraday all -0.0053 kept +0.0043 | sel null MDE80 0.0183
hold intraday 2025              sel +0.0620 (z  +6.9)  gain over open +0.0210 (z  +1.6)  kept 0.31  intraday all -0.0046 kept +0.0024 | sel null MDE80 0.0126

edits (sel): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +0.5  streak +0.9  size +0.4  price_history +0.9  market -0.4  alpha158 +0.4
seal payoff        2023 neutral        seal_time +0.2  streak +1.2  size +1.4  price_history +0.5  market +0.6  alpha158 +0.8
seal payoff        2023 pessimistic    seal_time +0.9  streak +1.1  size +1.9  price_history +0.3  market +1.3  alpha158 +0.7
seal p_seal        2023 optimistic     seal_time +0.3  streak -3.6  size +0.0  price_history -0.1  market -4.2  alpha158 +1.0
seal p_seal        2023 neutral        seal_time -0.2  streak -1.4  size +0.8  price_history +0.1  market -1.9  alpha158 +0.7
seal p_seal        2023 pessimistic    seal_time +0.4  streak -1.1  size +1.5  price_history -0.2  market -0.9  alpha158 +1.1
seal payoff        2024 optimistic     seal_time +0.4  streak -1.9  size +0.3  price_history +0.1  market +2.3  alpha158 +1.0
seal payoff        2024 neutral        seal_time -0.5  streak -2.7  size -0.0  price_history -0.1  market +2.9  alpha158 +1.0
seal payoff        2024 pessimistic    seal_time -1.1  streak -2.1  size +0.5  price_history -0.5  market +2.7  alpha158 +1.1
seal p_seal        2024 optimistic     seal_time +2.9  streak +1.2  size -0.9  price_history +2.3  market +0.3  alpha158 +2.0
seal p_seal        2024 neutral        seal_time +1.8  streak +0.0  size -0.9  price_history +2.0  market -0.2  alpha158 +2.4
seal p_seal        2024 pessimistic    seal_time +1.0  streak +0.4  size -0.6  price_history +1.7  market -0.5  alpha158 +2.0
seal payoff        2025 optimistic     seal_time +0.3  streak +2.1  size +0.5  price_history +2.0  market -0.7  alpha158 +1.7
seal payoff        2025 neutral        seal_time -0.5  streak +2.5  size +0.7  price_history +2.7  market -1.5  alpha158 +3.0
seal payoff        2025 pessimistic    seal_time -0.2  streak +1.9  size +0.0  price_history +1.8  market -1.1  alpha158 +2.3
seal p_seal        2025 optimistic     seal_time +2.6  streak +0.8  size -4.5  price_history +3.2  market +2.4  alpha158 -0.3
seal p_seal        2025 neutral        seal_time +0.3  streak +1.1  size -2.6  price_history +2.5  market +1.5  alpha158 +0.1
seal p_seal        2025 pessimistic    seal_time +0.7  streak +1.9  size -1.4  price_history +2.6  market +1.4  alpha158 +1.5
hold next_intraday 2023 gain_over_open seal_quality +2.7  streak -1.4  size -2.7  price_history +0.1  market -1.7  alpha158 -1.0
hold next_intraday 2024 gain_over_open seal_quality +1.4  streak -0.2  size +0.2  price_history +1.0  market -0.7  alpha158 +2.9
hold next_intraday 2025 gain_over_open seal_quality +1.4  streak +0.3  size -1.1  price_history +0.3  market -1.2  alpha158 +2.6

edits (sel_winsor): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +0.5  streak +0.9  size +0.2  price_history +0.8  market -0.4  alpha158 +0.2
seal payoff        2023 neutral        seal_time +0.2  streak +1.1  size +1.2  price_history +0.3  market +0.6  alpha158 +0.7
seal payoff        2023 pessimistic    seal_time +1.0  streak +1.0  size +1.8  price_history +0.2  market +1.3  alpha158 +0.6
seal p_seal        2023 optimistic     seal_time +0.3  streak -3.7  size -0.0  price_history -0.1  market -4.2  alpha158 +0.9
seal p_seal        2023 neutral        seal_time -0.2  streak -1.5  size +0.8  price_history +0.0  market -2.0  alpha158 +0.5
seal p_seal        2023 pessimistic    seal_time +0.4  streak -1.2  size +1.5  price_history -0.2  market -1.0  alpha158 +0.9
seal payoff        2024 optimistic     seal_time +0.5  streak -1.8  size +0.3  price_history +0.1  market +2.2  alpha158 +0.9
seal payoff        2024 neutral        seal_time -0.5  streak -2.7  size -0.1  price_history -0.1  market +2.8  alpha158 +0.9
seal payoff        2024 pessimistic    seal_time -1.0  streak -2.0  size +0.4  price_history -0.5  market +2.6  alpha158 +1.0
seal p_seal        2024 optimistic     seal_time +2.9  streak +1.3  size -0.7  price_history +2.4  market +0.4  alpha158 +2.0
seal p_seal        2024 neutral        seal_time +1.8  streak +0.2  size -0.7  price_history +2.1  market -0.2  alpha158 +2.4
seal p_seal        2024 pessimistic    seal_time +1.1  streak +0.5  size -0.4  price_history +1.8  market -0.4  alpha158 +2.0
seal payoff        2025 optimistic     seal_time +0.4  streak +2.0  size +0.5  price_history +2.0  market -0.6  alpha158 +1.6
seal payoff        2025 neutral        seal_time -0.4  streak +2.5  size +0.7  price_history +2.8  market -1.4  alpha158 +2.9
seal payoff        2025 pessimistic    seal_time -0.0  streak +1.8  size +0.0  price_history +1.8  market -0.9  alpha158 +2.1
seal p_seal        2025 optimistic     seal_time +2.6  streak +0.8  size -4.5  price_history +3.2  market +2.5  alpha158 -0.5
seal p_seal        2025 neutral        seal_time +0.3  streak +1.1  size -2.6  price_history +2.6  market +1.6  alpha158 -0.2
seal p_seal        2025 pessimistic    seal_time +0.8  streak +1.9  size -1.3  price_history +2.7  market +1.6  alpha158 +1.2
hold next_intraday 2023 gain_over_open seal_quality +2.6  streak -1.4  size -2.6  price_history -0.0  market -1.6  alpha158 -1.0
hold next_intraday 2024 gain_over_open seal_quality +1.3  streak -0.2  size +0.1  price_history +0.8  market -0.8  alpha158 +2.9
hold next_intraday 2025 gain_over_open seal_quality +1.3  streak +0.3  size -1.1  price_history +0.5  market -1.2  alpha158 +2.6

edits (pnl): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +0.5  streak +0.6  size +0.4  price_history +0.9  market -0.4  alpha158 +0.3
seal payoff        2023 neutral        seal_time +0.3  streak +0.1  size +1.1  price_history +0.5  market +0.7  alpha158 +0.6
seal payoff        2023 pessimistic    seal_time +1.1  streak -1.0  size +1.4  price_history +0.4  market +1.4  alpha158 +0.3
seal p_seal        2023 optimistic     seal_time +0.2  streak -3.1  size +0.1  price_history -0.1  market -3.5  alpha158 +1.2
seal p_seal        2023 neutral        seal_time -0.7  streak +0.6  size +1.3  price_history +0.1  market +0.8  alpha158 +1.3
seal p_seal        2023 pessimistic    seal_time -0.7  streak +3.2  size +2.9  price_history -0.1  market +4.8  alpha158 +2.4
seal payoff        2024 optimistic     seal_time +0.3  streak -1.5  size +0.2  price_history +0.0  market +1.7  alpha158 +0.9
seal payoff        2024 neutral        seal_time -0.1  streak -1.0  size +0.8  price_history +0.3  market +1.4  alpha158 +1.6
seal payoff        2024 pessimistic    seal_time +0.0  streak +0.7  size +2.9  price_history +1.3  market -0.4  alpha158 +2.3
seal p_seal        2024 optimistic     seal_time +3.3  streak +1.1  size -1.0  price_history +2.4  market +0.5  alpha158 +2.0
seal p_seal        2024 neutral        seal_time +2.7  streak +0.8  size -1.8  price_history +2.8  market -1.1  alpha158 +2.1
seal p_seal        2024 pessimistic    seal_time +2.8  streak +2.7  size -2.5  price_history +4.0  market -2.5  alpha158 +1.4
seal payoff        2025 optimistic     seal_time +0.3  streak +1.8  size +0.3  price_history +1.9  market -0.7  alpha158 +1.5
seal payoff        2025 neutral        seal_time -0.5  streak +1.0  size -0.2  price_history +2.0  market -1.4  alpha158 +1.5
seal payoff        2025 pessimistic    seal_time -0.2  streak -1.6  size -2.0  price_history -0.3  market -0.7  alpha158 -1.1
seal p_seal        2025 optimistic     seal_time +2.3  streak +0.6  size -4.0  price_history +3.0  market +2.3  alpha158 -0.4
seal p_seal        2025 neutral        seal_time -1.3  streak -0.1  size -0.5  price_history +1.3  market +0.9  alpha158 -0.2
seal p_seal        2025 pessimistic    seal_time -3.4  streak -1.1  size +3.7  price_history -0.8  market -0.2  alpha158 +0.7
hold next_intraday 2023 gain_over_open seal_quality +2.8  streak -1.3  size -1.9  price_history +0.1  market -2.4  alpha158 -1.6
hold next_intraday 2024 gain_over_open seal_quality +1.4  streak +0.3  size +0.1  price_history +1.2  market -1.2  alpha158 +3.2
hold next_intraday 2025 gain_over_open seal_quality +0.6  streak +0.3  size -0.3  price_history +0.8  market -1.6  alpha158 +1.8

```
