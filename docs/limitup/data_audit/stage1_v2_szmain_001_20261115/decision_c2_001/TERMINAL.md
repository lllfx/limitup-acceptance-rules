# decision_c2_001 完整终端输出

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
{"events": 120488, "settled_after_suspension": 199, "seeds": [0, 1, 2, 3, 4], "cost": 0.002, "quantile": 0.8, "contract": {"contract": "v2", "alias_rows_merged": {"daily": 1228, "stk_limit": 1238, "limit_list_d": 0}, "excluded": {"not_sh_sz": 879, "st_on_the_day": 42, "name_marked_st_or_delisting": 149}, "label_changes_by_year": {"2020": {"events": 21415, "raw_Z_closed_at_limit": 226, "raw_U_closed_below_limit": 0, "cont_changed": 46}, "2021": {"events": 20398, "raw_Z_closed_at_limit": 196, "raw_U_closed_below_limit": 0, "cont_changed": 43}, "2022": {"events": 21273, "raw_Z_closed_at_limit": 109, "raw_U_closed_below_limit": 0, "cont_changed": 27}, "2023": {"events": 12138, "raw_Z_closed_at_limit": 49, "raw_U_closed_below_limit": 0, "cont_changed": 11}, "2024": {"events": 24163, "raw_Z_closed_at_limit": 241, "raw_U_closed_below_limit": 0, "cont_changed": 72}, "2025": {"events": 21101, "raw_Z_closed_at_limit": 96, "raw_U_closed_below_limit": 0, "cont_changed": 30}}, "price_only_by_year": {"2020": {"closed_at_limit": 168, "closed_below_limit": 1851, "mean_close_vs_limit_when_below": -0.03645621202824109, "mean_return_limit_price_to_next_open_when_below": -0.04401371368234122}, "2021": {"closed_at_limit": 238, "closed_below_limit": 1530, "mean_close_vs_limit_when_below": -0.04216143173995786, "mean_return_limit_price_to_next_open_when_below": -0.05218574339495092}, "2022": {"closed_at_limit": 13, "closed_below_limit": 1528, "mean_close_vs_limit_when_below": -0.048498315454969944, "mean_return_limit_price_to_next_open_when_below": -0.05990196719561999}, "2023": {"closed_at_limit": 9, "closed_below_limit": 908, "mean_close_vs_limit_when_below": -0.04638248783050199, "mean_return_limit_price_to_next_open_when_below": -0.056662762165292944}, "2024": {"closed_at_limit": 193, "closed_below_limit": 3266, "mean_close_vs_limit_when_below": -0.04294936362427146, "mean_return_limit_price_to_next_open_when_below": -0.047075664688215196}, "2025": {"closed_at_limit": 16, "closed_below_limit": 983, "mean_close_vs_limit_when_below": -0.05183981112994943, "mean_return_limit_price_to_next_open_when_below": -0.06552417894095154}}}}

full model: mean daily selection value (z), mean daily P&L (z), orders per seed, fill rate, net payoff per fill
seal payoff  2023 optimistic   sel +0.1387 (z  +6.0)  P&L +0.1300 (z  +5.0)  orders   1401  fill 1.00  per fill +0.0225  | sel null MDE80 0.0174
seal payoff  2023 neutral      sel +0.0208 (z  +1.6)  P&L -0.0172 (z  -1.1)  orders   1401  fill 0.66  per fill -0.0045  | sel null MDE80 0.0146
seal payoff  2023 pessimistic  sel -0.0009 (z  -0.1)  P&L -0.0809 (z  -4.7)  orders   1401  fill 0.44  per fill -0.0319  | sel null MDE80 0.0115
seal p_seal  2023 optimistic   sel +0.0743 (z  +4.3)  P&L +0.0681 (z  +3.6)  orders   1003  fill 1.00  per fill +0.0164  | sel null MDE80 0.0140
seal p_seal  2023 neutral      sel +0.0070 (z  +0.9)  P&L -0.0202 (z  -2.1)  orders   1003  fill 0.71  per fill -0.0069  | sel null MDE80 0.0115
seal p_seal  2023 pessimistic  sel +0.0070 (z  +0.7)  P&L -0.0502 (z  -4.3)  orders   1003  fill 0.41  per fill -0.0297  | sel null MDE80 0.0104
seal payoff  2024 optimistic   sel +0.3014 (z  +1.7)  P&L +0.3852 (z  +2.5)  orders   9659  fill 1.00  per fill +0.0097  | sel null MDE80 0.1045
seal payoff  2024 neutral      sel +0.0933 (z  +0.5)  P&L -0.0567 (z  -0.5)  orders   9659  fill 0.83  per fill -0.0017  | sel null MDE80 0.1019
seal payoff  2024 pessimistic  sel +0.0272 (z  +0.2)  P&L -0.4509 (z  -4.0)  orders   9659  fill 0.58  per fill -0.0195  | sel null MDE80 0.0903
seal p_seal  2024 optimistic   sel +0.3075 (z  +4.0)  P&L +0.3760 (z  +3.3)  orders   7888  fill 1.00  per fill +0.0115  | sel null MDE80 0.0452
seal p_seal  2024 neutral      sel +0.1178 (z  +1.9)  P&L -0.0047 (z  -0.1)  orders   7888  fill 0.81  per fill -0.0002  | sel null MDE80 0.0421
seal p_seal  2024 pessimistic  sel +0.0667 (z  +1.0)  P&L -0.3238 (z  -8.5)  orders   7888  fill 0.50  per fill -0.0201  | sel null MDE80 0.0385
seal payoff  2025 optimistic   sel +0.2624 (z  +9.1)  P&L +0.2469 (z  +7.9)  orders   2337  fill 1.00  per fill +0.0257  | sel null MDE80 0.0116
seal payoff  2025 neutral      sel +0.0435 (z  +3.2)  P&L -0.0189 (z  -1.5)  orders   2337  fill 0.63  per fill -0.0031  | sel null MDE80 0.0097
seal payoff  2025 pessimistic  sel +0.0013 (z  +0.1)  P&L -0.1299 (z -13.0)  orders   2337  fill 0.41  per fill -0.0326  | sel null MDE80 0.0086
seal p_seal  2025 optimistic   sel +0.1567 (z  +6.4)  P&L +0.1438 (z  +5.6)  orders   1951  fill 1.00  per fill +0.0179  | sel null MDE80 0.0185
seal p_seal  2025 neutral      sel +0.0225 (z  +1.7)  P&L -0.0295 (z  -2.4)  orders   1951  fill 0.69  per fill -0.0053  | sel null MDE80 0.0136
seal p_seal  2025 pessimistic  sel +0.0127 (z  +1.4)  P&L -0.0967 (z  -9.5)  orders   1951  fill 0.38  per fill -0.0321  | sel null MDE80 0.0112
hold intraday 2023              sel +0.1217 (z +14.1)  gain over open +0.0781 (z  +5.3)  kept 0.39  intraday all -0.0031 kept +0.0056 | sel null MDE80 0.0154
hold intraday 2024              sel +0.2559 (z  +3.7)  gain over open +0.0913 (z  +0.7)  kept 0.44  intraday all -0.0052 kept +0.0029 | sel null MDE80 0.0388
hold intraday 2025              sel +0.1552 (z  +7.7)  gain over open +0.0966 (z  +3.5)  kept 0.31  intraday all -0.0030 kept +0.0050 | sel null MDE80 0.0196

edits (sel): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +1.8  streak -0.5  size -0.3  price_history -1.0  market -0.5  alpha158 -2.7
seal payoff        2023 neutral        seal_time +1.2  streak -0.4  size +0.2  price_history -0.9  market -0.0  alpha158 -2.0
seal payoff        2023 pessimistic    seal_time +1.7  streak -0.4  size +0.7  price_history -0.5  market +0.7  alpha158 -1.4
seal p_seal        2023 optimistic     seal_time -0.1  streak -1.5  size -2.2  price_history -1.2  market -3.7  alpha158 -2.1
seal p_seal        2023 neutral        seal_time -1.3  streak -1.3  size -1.5  price_history -0.5  market -1.7  alpha158 -1.3
seal p_seal        2023 pessimistic    seal_time -0.2  streak -1.0  size -0.7  price_history -0.5  market -0.6  alpha158 -0.8
seal payoff        2024 optimistic     seal_time -0.1  streak -0.2  size -0.0  price_history +1.3  market +0.3  alpha158 +0.5
seal payoff        2024 neutral        seal_time -1.5  streak +0.0  size +0.0  price_history +1.3  market +1.0  alpha158 +0.6
seal payoff        2024 pessimistic    seal_time -4.0  streak +0.0  size +0.4  price_history +1.5  market +0.7  alpha158 +0.7
seal p_seal        2024 optimistic     seal_time +1.6  streak +0.9  size -1.0  price_history +1.7  market +2.1  alpha158 +0.7
seal p_seal        2024 neutral        seal_time +1.1  streak +0.8  size -0.8  price_history +1.6  market +2.0  alpha158 +1.6
seal p_seal        2024 pessimistic    seal_time +1.9  streak +0.7  size -0.8  price_history +1.4  market +1.3  alpha158 +1.3
seal payoff        2025 optimistic     seal_time +1.5  streak -0.2  size -1.1  price_history +1.7  market -2.7  alpha158 +1.2
seal payoff        2025 neutral        seal_time -0.4  streak +0.7  size -0.1  price_history +2.4  market -4.9  alpha158 +2.0
seal payoff        2025 pessimistic    seal_time +0.3  streak +0.9  size +0.7  price_history +2.4  market -3.7  alpha158 +2.1
seal p_seal        2025 optimistic     seal_time +3.2  streak +0.4  size -4.6  price_history +0.5  market +0.7  alpha158 -0.9
seal p_seal        2025 neutral        seal_time +0.5  streak -0.3  size -4.6  price_history -0.4  market +0.5  alpha158 -0.2
seal p_seal        2025 pessimistic    seal_time +1.8  streak +0.3  size -3.4  price_history -0.9  market +0.4  alpha158 +1.2
hold next_intraday 2023 gain_over_open seal_quality +6.2  streak +1.3  size +0.7  price_history -0.0  market +1.6  alpha158 -0.6
hold next_intraday 2024 gain_over_open seal_quality +1.9  streak +0.8  size +0.8  price_history +1.5  market -0.2  alpha158 +3.1
hold next_intraday 2025 gain_over_open seal_quality +2.9  streak -1.9  size -0.9  price_history -0.3  market -0.9  alpha158 +1.9

edits (sel_winsor): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +1.9  streak -0.4  size -0.2  price_history -1.0  market -0.5  alpha158 -2.9
seal payoff        2023 neutral        seal_time +1.4  streak -0.1  size +0.4  price_history -0.8  market +0.0  alpha158 -2.1
seal payoff        2023 pessimistic    seal_time +1.9  streak +0.1  size +1.1  price_history -0.3  market +0.8  alpha158 -1.6
seal p_seal        2023 optimistic     seal_time -0.2  streak -1.7  size -2.1  price_history -1.0  market -3.4  alpha158 -2.2
seal p_seal        2023 neutral        seal_time -1.4  streak -1.5  size -1.6  price_history -0.5  market -1.5  alpha158 -1.5
seal p_seal        2023 pessimistic    seal_time -0.2  streak -1.2  size -0.8  price_history -0.6  market -0.6  alpha158 -1.0
seal payoff        2024 optimistic     seal_time +0.2  streak -0.3  size -0.3  price_history +1.5  market +0.3  alpha158 +0.2
seal payoff        2024 neutral        seal_time -1.0  streak -0.0  size -0.2  price_history +1.4  market +1.0  alpha158 +0.4
seal payoff        2024 pessimistic    seal_time -2.9  streak -0.0  size +0.3  price_history +1.6  market +0.7  alpha158 +0.4
seal p_seal        2024 optimistic     seal_time +1.7  streak +1.0  size -1.0  price_history +1.9  market +2.3  alpha158 +0.9
seal p_seal        2024 neutral        seal_time +1.2  streak +0.8  size -0.9  price_history +1.7  market +2.2  alpha158 +1.7
seal p_seal        2024 pessimistic    seal_time +2.2  streak +0.6  size -0.8  price_history +1.4  market +1.4  alpha158 +1.3
seal payoff        2025 optimistic     seal_time +1.8  streak -0.3  size -1.5  price_history +1.6  market -2.7  alpha158 +0.9
seal payoff        2025 neutral        seal_time -0.1  streak +0.7  size -0.4  price_history +2.3  market -4.7  alpha158 +1.7
seal payoff        2025 pessimistic    seal_time +0.7  streak +0.9  size +0.5  price_history +2.4  market -3.5  alpha158 +1.8
seal p_seal        2025 optimistic     seal_time +3.0  streak +0.2  size -4.3  price_history +0.8  market +1.3  alpha158 -1.2
seal p_seal        2025 neutral        seal_time +0.3  streak -0.5  size -4.3  price_history -0.3  market +1.0  alpha158 -0.5
seal p_seal        2025 pessimistic    seal_time +1.7  streak +0.1  size -3.2  price_history -0.8  market +0.5  alpha158 +0.9
hold next_intraday 2023 gain_over_open seal_quality +6.1  streak +1.2  size +0.6  price_history -0.0  market +1.6  alpha158 -0.5
hold next_intraday 2024 gain_over_open seal_quality +1.8  streak +0.8  size +0.9  price_history +1.4  market -0.1  alpha158 +3.3
hold next_intraday 2025 gain_over_open seal_quality +3.1  streak -1.8  size -0.8  price_history -0.1  market -0.8  alpha158 +1.9

edits (pnl): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +1.8  streak -0.6  size -0.3  price_history -1.0  market -0.3  alpha158 -2.7
seal payoff        2023 neutral        seal_time +1.4  streak -0.7  size +0.1  price_history -0.9  market +0.9  alpha158 -1.6
seal payoff        2023 pessimistic    seal_time +2.1  streak -1.3  size +0.7  price_history -0.7  market +3.1  alpha158 -0.7
seal p_seal        2023 optimistic     seal_time -0.2  streak -1.5  size -1.9  price_history -1.2  market -3.3  alpha158 -2.0
seal p_seal        2023 neutral        seal_time -1.7  streak -1.1  size -0.2  price_history -0.3  market +0.6  alpha158 -1.2
seal p_seal        2023 pessimistic    seal_time -1.1  streak -0.4  size +2.6  price_history +0.1  market +3.5  alpha158 -0.6
seal payoff        2024 optimistic     seal_time -0.5  streak -0.3  size +0.1  price_history +1.4  market +0.8  alpha158 +0.4
seal payoff        2024 neutral        seal_time -0.7  streak +0.3  size -0.1  price_history +1.4  market +0.2  alpha158 +0.6
seal payoff        2024 pessimistic    seal_time +0.6  streak +1.3  size -0.4  price_history +1.7  market -2.4  alpha158 +1.1
seal p_seal        2024 optimistic     seal_time +1.6  streak +0.9  size -1.0  price_history +1.8  market +1.6  alpha158 +0.5
seal p_seal        2024 neutral        seal_time +1.2  streak +0.9  size -2.0  price_history +1.8  market +0.3  alpha158 +1.9
seal p_seal        2024 pessimistic    seal_time +2.7  streak +0.9  size -3.7  price_history +1.9  market -2.7  alpha158 +2.4
seal payoff        2025 optimistic     seal_time +1.6  streak -0.1  size -0.8  price_history +1.7  market -1.4  alpha158 +1.1
seal payoff        2025 neutral        seal_time -0.2  streak +0.9  size +1.2  price_history +2.3  market -0.5  alpha158 +1.3
seal payoff        2025 pessimistic    seal_time +0.5  streak +1.3  size +3.4  price_history +2.2  market +5.2  alpha158 +0.3
seal p_seal        2025 optimistic     seal_time +3.0  streak +0.3  size -3.8  price_history +0.3  market +0.7  alpha158 -0.9
seal p_seal        2025 neutral        seal_time -0.9  streak -0.9  size -1.4  price_history -1.6  market +0.5  alpha158 -0.2
seal p_seal        2025 pessimistic    seal_time -2.0  streak -1.1  size +4.2  price_history -4.3  market +0.3  alpha158 +1.2
hold next_intraday 2023 gain_over_open seal_quality +6.2  streak +1.3  size +1.1  price_history +0.0  market +0.5  alpha158 -0.7
hold next_intraday 2024 gain_over_open seal_quality +2.7  streak +0.8  size +1.0  price_history +1.4  market -0.1  alpha158 +2.8
hold next_intraday 2025 gain_over_open seal_quality +2.4  streak -1.9  size -0.3  price_history -0.1  market -0.8  alpha158 +1.4

```
