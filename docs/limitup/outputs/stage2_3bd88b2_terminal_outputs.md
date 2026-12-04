# Frozen stage 2 outputs

Commit: 3bd88b2. Both processes exited 0. Required raw/out arguments only; all defaults unchanged.

## 2a: corrected sensitivity pilot

```text
{"events": 121355, "days": 1455, "range": ["20200102", "20251231"], "by_year": {"2020": {"touched": 21389, "sealed": 15858}, "2021": {"touched": 20390, "sealed": 15251}, "2022": {"touched": 21318, "sealed": 15379}, "2023": {"touched": 12156, "sealed": 8740}, "2024": {"touched": 24716, "sealed": 17742}, "2025": {"touched": 21386, "sealed": 15428}}, "seeds": [0, 1, 2, 3, 4], "alpha158": true, "legacy": false}

task label year  events  mean   base    strong  headroom   z    | null MDE80 | AUC base/strong or top-fifth
seal bin  2023   12156  +0.719  0.5946  0.5832  +0.0114   +4.3 | 0.0019     | 0.502 / 0.593
seal ret  2023   12156  +0.001  1.0057  0.9551  +0.0506   +4.4 | 0.0048     | +0.0167
seal bin  2024   24716  +0.718  0.5950  0.5865  +0.0085   +2.0 | 0.0019     | 0.527 / 0.595
seal ret  2024   24716  +0.004  1.0111  0.9871  +0.0240   +1.2 | 0.0139     | +0.0113
seal bin  2025   21386  +0.721  0.5907  0.5790  +0.0118   +7.4 | 0.0008     | 0.529 / 0.602
seal ret  2025   21386  +0.000  1.0021  0.9518  +0.0502   +6.6 | 0.0023     | +0.0176
hold bin  2023    8740  +0.214  0.4922  0.4412  +0.0510  +12.0 | 0.0015     | 0.684 / 0.759
hold ret  2023    8740  +0.024  0.9145  0.6652  +0.2493  +12.1 | 0.0039     | +0.0390
hold bin  2024   17742  +0.253  0.5437  0.5167  +0.0270   +1.9 | 0.0028     | 0.631 / 0.689
hold ret  2024   17742  +0.030  0.9615  0.7536  +0.2079   +4.5 | 0.0076     | +0.0425
hold bin  2025   15428  +0.228  0.5157  0.4723  +0.0434  +18.6 | 0.0010     | 0.649 / 0.729
hold ret  2025   15428  +0.024  0.9460  0.7251  +0.2210  +10.8 | 0.0033     | +0.0365

edits (remove one feature group): gain of keeping it, z; one test year each
seal bin 2023  seal_time +0.0026 (z +6.1)  streak +0.0005 (z +2.7)  size +0.0031 (z +5.0)  price_history +0.0008 (z +0.9)  market -0.0004 (z -0.4)  alpha158 +0.0041 (z +4.2)
seal ret 2023  seal_time +0.0028 (z +1.5)  streak -0.0010 (z -1.4)  size +0.0009 (z +0.9)  price_history -0.0004 (z -0.3)  market -0.0003 (z -0.1)  alpha158 +0.0038 (z +1.3)
seal bin 2024  seal_time +0.0029 (z +2.7)  streak -0.0001 (z -0.3)  size -0.0002 (z -0.2)  price_history +0.0022 (z +2.4)  market +0.0008 (z +0.8)  alpha158 +0.0057 (z +2.3)
seal ret 2024  seal_time -0.0004 (z -0.2)  streak -0.0005 (z -0.4)  size +0.0018 (z +0.9)  price_history +0.0058 (z +3.6)  market -0.0064 (z -0.5)  alpha158 +0.0031 (z +0.7)
seal bin 2025  seal_time +0.0025 (z +5.7)  streak -0.0002 (z -2.6)  size +0.0010 (z +1.8)  price_history +0.0013 (z +4.1)  market +0.0005 (z +1.6)  alpha158 +0.0028 (z +3.9)
seal ret 2025  seal_time +0.0044 (z +3.9)  streak -0.0007 (z -1.9)  size +0.0011 (z +1.8)  price_history +0.0025 (z +3.1)  market +0.0017 (z +1.3)  alpha158 +0.0049 (z +2.7)
hold bin 2023  seal_quality +0.0057 (z +3.9)  streak +0.0008 (z +2.4)  size +0.0023 (z +5.0)  price_history +0.0001 (z +0.4)  market -0.0001 (z -0.4)  alpha158 +0.0017 (z +1.8)
hold ret 2023  seal_quality +0.0818 (z +7.7)  streak +0.0012 (z +2.2)  size +0.0089 (z +4.0)  price_history +0.0002 (z +0.4)  market +0.0018 (z +1.2)  alpha158 +0.0117 (z +5.7)
hold bin 2024  seal_quality +0.0060 (z +1.0)  streak -0.0006 (z -0.4)  size +0.0008 (z +1.2)  price_history +0.0002 (z +0.4)  market -0.0003 (z -0.2)  alpha158 +0.0054 (z +3.7)
hold ret 2024  seal_quality +0.0452 (z +1.2)  streak +0.0012 (z +0.7)  size +0.0030 (z +2.1)  price_history +0.0012 (z +1.2)  market +0.0342 (z +1.6)  alpha158 +0.0145 (z +2.0)
hold bin 2025  seal_quality +0.0100 (z +9.2)  streak +0.0012 (z +3.6)  size -0.0000 (z -0.1)  price_history -0.0002 (z -1.1)  market +0.0008 (z +1.8)  alpha158 +0.0048 (z +6.3)
hold ret 2025  seal_quality +0.0609 (z +11.5)  streak +0.0006 (z +1.6)  size +0.0020 (z +1.6)  price_history +0.0005 (z +1.0)  market +0.0183 (z +3.3)  alpha158 -0.0010 (z -0.6)
```

## 2b: decision-layer pilot

```text
{"events": 121558, "settled_after_suspension": 203, "seeds": [0, 1, 2, 3, 4], "cost": 0.002, "quantile": 0.8}

full model: mean daily selection value (z), mean daily P&L (z), orders per seed, fill rate, net payoff per fill
seal payoff  2023 optimistic   sel +0.1444 (z  +6.0)  P&L +0.1364 (z  +5.1)  orders   1398  fill 1.00  per fill +0.0236  | sel null MDE80 0.0095
seal payoff  2023 neutral      sel +0.0241 (z  +1.8)  P&L -0.0134 (z  -0.9)  orders   1398  fill 0.66  per fill -0.0035  | sel null MDE80 0.0080
seal payoff  2023 pessimistic  sel +0.0018 (z  +0.1)  P&L -0.0777 (z  -4.5)  orders   1398  fill 0.43  per fill -0.0312  | sel null MDE80 0.0091
seal p_seal  2023 optimistic   sel +0.0915 (z  +5.0)  P&L +0.0853 (z  +4.2)  orders   1092  fill 1.00  per fill +0.0189  | sel null MDE80 0.0169
seal p_seal  2023 neutral      sel +0.0141 (z  +1.6)  P&L -0.0152 (z  -1.6)  orders   1092  fill 0.70  per fill -0.0048  | sel null MDE80 0.0130
seal p_seal  2023 pessimistic  sel +0.0108 (z  +1.1)  P&L -0.0513 (z  -4.5)  orders   1092  fill 0.42  per fill -0.0272  | sel null MDE80 0.0117
seal payoff  2024 optimistic   sel +0.3005 (z  +1.5)  P&L +0.3943 (z  +2.3)  orders   9660  fill 1.00  per fill +0.0099  | sel null MDE80 0.1383
seal payoff  2024 neutral      sel +0.0812 (z  +0.4)  P&L -0.0607 (z  -0.5)  orders   9660  fill 0.83  per fill -0.0018  | sel null MDE80 0.1381
seal payoff  2024 pessimistic  sel +0.0128 (z  +0.1)  P&L -0.4662 (z  -3.9)  orders   9660  fill 0.58  per fill -0.0202  | sel null MDE80 0.1162
seal p_seal  2024 optimistic   sel +0.2977 (z  +3.3)  P&L +0.3776 (z  +3.0)  orders   8221  fill 1.00  per fill +0.0111  | sel null MDE80 0.0497
seal p_seal  2024 neutral      sel +0.0929 (z  +1.2)  P&L -0.0279 (z  -0.4)  orders   8221  fill 0.82  per fill -0.0010  | sel null MDE80 0.0462
seal p_seal  2024 pessimistic  sel +0.0331 (z  +0.4)  P&L -0.3746 (z  -8.5)  orders   8221  fill 0.51  per fill -0.0217  | sel null MDE80 0.0405
seal payoff  2025 optimistic   sel +0.2718 (z  +8.8)  P&L +0.2543 (z  +7.5)  orders   2481  fill 1.00  per fill +0.0249  | sel null MDE80 0.0117
seal payoff  2025 neutral      sel +0.0492 (z  +3.6)  P&L -0.0179 (z  -1.4)  orders   2481  fill 0.65  per fill -0.0027  | sel null MDE80 0.0108
seal payoff  2025 pessimistic  sel +0.0023 (z  +0.2)  P&L -0.1385 (z -14.0)  orders   2481  fill 0.42  per fill -0.0319  | sel null MDE80 0.0110
seal p_seal  2025 optimistic   sel +0.1700 (z  +6.5)  P&L +0.1550 (z  +5.5)  orders   2127  fill 1.00  per fill +0.0177  | sel null MDE80 0.0188
seal p_seal  2025 neutral      sel +0.0268 (z  +2.1)  P&L -0.0308 (z  -2.4)  orders   2127  fill 0.71  per fill -0.0050  | sel null MDE80 0.0153
seal p_seal  2025 pessimistic  sel +0.0084 (z  +0.8)  P&L -0.1122 (z  -9.8)  orders   2127  fill 0.41  per fill -0.0314  | sel null MDE80 0.0137
hold intraday 2023              sel +0.1223 (z +15.3)  gain over open +0.0770 (z  +5.4)  kept 0.39  intraday all -0.0032 kept +0.0054 | sel null MDE80 0.0178
hold intraday 2024              sel +0.2409 (z  +3.6)  gain over open +0.0820 (z  +0.7)  kept 0.43  intraday all -0.0050 kept +0.0026 | sel null MDE80 0.0358
hold intraday 2025              sel +0.1571 (z  +7.7)  gain over open +0.1004 (z  +3.5)  kept 0.31  intraday all -0.0029 kept +0.0051 | sel null MDE80 0.0228

edits (sel): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +2.1  streak +1.6  size +1.2  price_history +0.0  market -0.0  alpha158 -1.1
seal payoff        2023 neutral        seal_time +1.3  streak +2.0  size +1.0  price_history +0.3  market +0.6  alpha158 -0.4
seal payoff        2023 pessimistic    seal_time +1.9  streak +1.9  size +0.7  price_history +0.4  market +1.2  alpha158 -0.2
seal p_seal        2023 optimistic     seal_time +1.0  streak -1.0  size -1.4  price_history +0.0  market -1.7  alpha158 -0.6
seal p_seal        2023 neutral        seal_time -0.8  streak -0.7  size -0.4  price_history +0.5  market -0.5  alpha158 +0.1
seal p_seal        2023 pessimistic    seal_time +0.2  streak -0.1  size +0.3  price_history +0.9  market -0.2  alpha158 +0.7
seal payoff        2024 optimistic     seal_time -0.9  streak +0.0  size -1.8  price_history +1.7  market +0.0  alpha158 -0.3
seal payoff        2024 neutral        seal_time -1.7  streak +0.1  size -2.1  price_history +1.7  market +0.5  alpha158 -0.4
seal payoff        2024 pessimistic    seal_time -2.1  streak -0.1  size -1.8  price_history +1.8  market +0.4  alpha158 -0.5
seal p_seal        2024 optimistic     seal_time +1.7  streak -0.4  size +0.2  price_history +1.6  market +2.0  alpha158 +1.4
seal p_seal        2024 neutral        seal_time +0.3  streak -0.2  size +1.0  price_history +1.4  market +2.3  alpha158 +2.2
seal p_seal        2024 pessimistic    seal_time +0.0  streak +0.2  size +0.9  price_history +1.3  market +1.6  alpha158 +1.8
seal payoff        2025 optimistic     seal_time +2.2  streak -0.3  size -0.7  price_history +1.4  market -1.3  alpha158 +1.9
seal payoff        2025 neutral        seal_time +0.3  streak -0.7  size -0.8  price_history +1.2  market -3.3  alpha158 +2.4
seal payoff        2025 pessimistic    seal_time +0.8  streak -0.4  size -0.5  price_history +0.7  market -2.3  alpha158 +1.3
seal p_seal        2025 optimistic     seal_time +4.9  streak -4.2  size -4.7  price_history -0.0  market +2.3  alpha158 -2.2
seal p_seal        2025 neutral        seal_time +1.0  streak -2.6  size -2.9  price_history -0.1  market +0.3  alpha158 -0.2
seal p_seal        2025 pessimistic    seal_time +1.0  streak -1.3  size -2.2  price_history -0.6  market -0.3  alpha158 +0.8
hold next_intraday 2023 gain_over_open seal_quality +5.1  streak +1.1  size +0.0  price_history +0.5  market +2.0  alpha158 -0.8
hold next_intraday 2024 gain_over_open seal_quality +1.4  streak +0.1  size -1.2  price_history +1.6  market -0.5  alpha158 +1.7
hold next_intraday 2025 gain_over_open seal_quality +2.8  streak +0.5  size -0.5  price_history +0.9  market -0.5  alpha158 +1.4

edits (sel_winsor): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +2.1  streak +1.3  size +1.2  price_history -0.2  market -0.1  alpha158 -1.7
seal payoff        2023 neutral        seal_time +1.4  streak +1.7  size +1.0  price_history +0.1  market +0.6  alpha158 -0.9
seal payoff        2023 pessimistic    seal_time +2.0  streak +1.8  size +0.7  price_history +0.3  market +1.2  alpha158 -0.6
seal p_seal        2023 optimistic     seal_time +1.0  streak -0.6  size -1.1  price_history +0.4  market -1.6  alpha158 -0.6
seal p_seal        2023 neutral        seal_time -0.9  streak -0.6  size -0.3  price_history +0.7  market -0.5  alpha158 +0.1
seal p_seal        2023 pessimistic    seal_time +0.3  streak -0.1  size +0.3  price_history +0.8  market -0.2  alpha158 +0.7
seal payoff        2024 optimistic     seal_time -0.7  streak +0.1  size -1.8  price_history +2.0  market +0.0  alpha158 -0.3
seal payoff        2024 neutral        seal_time -1.8  streak +0.1  size -2.0  price_history +1.9  market +0.5  alpha158 -0.4
seal payoff        2024 pessimistic    seal_time -2.4  streak -0.1  size -1.8  price_history +1.9  market +0.3  alpha158 -0.6
seal p_seal        2024 optimistic     seal_time +1.8  streak -0.5  size -0.3  price_history +1.8  market +1.7  alpha158 +1.1
seal p_seal        2024 neutral        seal_time +0.2  streak -0.3  size +0.3  price_history +1.6  market +1.8  alpha158 +2.0
seal p_seal        2024 pessimistic    seal_time -0.1  streak +0.0  size +0.6  price_history +1.5  market +1.0  alpha158 +1.8
seal payoff        2025 optimistic     seal_time +2.7  streak -0.5  size -0.9  price_history +1.5  market -1.0  alpha158 +1.5
seal payoff        2025 neutral        seal_time +0.7  streak -0.8  size -0.9  price_history +1.4  market -3.0  alpha158 +2.0
seal payoff        2025 pessimistic    seal_time +1.4  streak -0.3  size -0.5  price_history +1.0  market -2.0  alpha158 +1.1
seal p_seal        2025 optimistic     seal_time +4.6  streak -4.1  size -4.9  price_history -0.0  market +2.9  alpha158 -2.7
seal p_seal        2025 neutral        seal_time +1.0  streak -2.4  size -3.1  price_history -0.3  market +0.7  alpha158 -0.7
seal p_seal        2025 pessimistic    seal_time +1.0  streak -1.4  size -2.4  price_history -0.8  market -0.3  alpha158 +0.4
hold next_intraday 2023 gain_over_open seal_quality +5.2  streak +1.3  size +0.0  price_history +0.8  market +2.1  alpha158 -0.5
hold next_intraday 2024 gain_over_open seal_quality +1.2  streak -0.0  size -1.5  price_history +1.6  market -0.6  alpha158 +1.7
hold next_intraday 2025 gain_over_open seal_quality +3.0  streak +1.1  size -0.0  price_history +1.0  market -0.5  alpha158 +1.7

edits (pnl): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +2.1  streak +1.4  size +1.2  price_history +0.0  market +0.0  alpha158 -1.1
seal payoff        2023 neutral        seal_time +1.7  streak +1.3  size +0.9  price_history +0.2  market +1.0  alpha158 -0.4
seal payoff        2023 pessimistic    seal_time +2.8  streak +0.4  size +0.4  price_history +0.2  market +2.3  alpha158 -0.3
seal p_seal        2023 optimistic     seal_time +0.8  streak -1.1  size -1.3  price_history +0.0  market -1.3  alpha158 -0.6
seal p_seal        2023 neutral        seal_time -1.5  streak -1.0  size +0.0  price_history +0.6  market +1.2  alpha158 +0.1
seal p_seal        2023 pessimistic    seal_time -1.5  streak -0.7  size +1.4  price_history +1.2  market +3.3  alpha158 +0.7
seal payoff        2024 optimistic     seal_time -0.9  streak +0.0  size -1.8  price_history +1.7  market +0.4  alpha158 -0.4
seal payoff        2024 neutral        seal_time -1.1  streak +0.0  size -2.1  price_history +1.7  market -0.1  alpha158 -0.2
seal payoff        2024 pessimistic    seal_time -0.8  streak -0.1  size -1.9  price_history +1.7  market -2.2  alpha158 +0.3
seal p_seal        2024 optimistic     seal_time +1.8  streak -0.3  size +0.8  price_history +1.5  market +1.6  alpha158 +1.4
seal p_seal        2024 neutral        seal_time +0.8  streak -0.5  size -0.2  price_history +1.4  market +0.3  alpha158 +2.1
seal p_seal        2024 pessimistic    seal_time +2.4  streak -0.8  size -1.9  price_history +1.2  market -3.3  alpha158 +1.5
seal payoff        2025 optimistic     seal_time +2.3  streak -0.2  size -0.4  price_history +1.3  market -0.6  alpha158 +1.6
seal payoff        2025 neutral        seal_time +0.5  streak -0.0  size +0.3  price_history +0.8  market -0.3  alpha158 +1.1
seal payoff        2025 pessimistic    seal_time +1.3  streak +1.0  size +2.0  price_history -0.2  market +4.3  alpha158 -1.5
seal p_seal        2025 optimistic     seal_time +4.5  streak -3.8  size -3.7  price_history -0.1  market +2.3  alpha158 -2.2
seal p_seal        2025 neutral        seal_time -0.6  streak -0.7  size +0.2  price_history -0.6  market +0.3  alpha158 +0.4
seal p_seal        2025 pessimistic    seal_time -2.9  streak +2.8  size +4.6  price_history -1.8  market -0.4  alpha158 +2.3
hold next_intraday 2023 gain_over_open seal_quality +5.0  streak +1.0  size +0.2  price_history +0.3  market +0.7  alpha158 -1.0
hold next_intraday 2024 gain_over_open seal_quality +1.8  streak +0.2  size -1.3  price_history +1.2  market -0.3  alpha158 +1.6
hold next_intraday 2025 gain_over_open seal_quality +2.4  streak +0.5  size -0.2  price_history +0.7  market -0.5  alpha158 +1.0
```
