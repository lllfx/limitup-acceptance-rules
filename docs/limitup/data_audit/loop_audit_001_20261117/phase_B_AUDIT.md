# Phase B: independent loop audit

Second/third level verification; repeated promotion access, no new selection.

```text
run                     ret valid   USD  deployed head moved (F naive ttest sign)
loop_R1_llm_0            48    46  0.26  yes yes yes yes
loop_R1_llm_1            48    45  0.27  yes yes yes yes
loop_R1_llm_2            48    47  0.25  yes yes yes yes
loop_R1_llm_3            48    45  0.27  no yes no yes
loop_R1_llm_4            48    45  0.26  yes yes yes yes
loop_R1_llm_5            48    47  0.27  yes yes yes yes
loop_R1_llm_6            48    46  0.27  no yes no yes
loop_R1_llm_7            48    46  0.26  yes yes yes yes
loop_R1_llm_8            48    47  0.22  yes yes yes yes
loop_R1_llm_9            48    46  0.27  yes yes yes yes
loop_R1_random_0         48    35  0.00  no yes no yes
loop_R1_random_1         48    39  0.00  yes yes yes yes
loop_R1_random_2         48    40  0.00  no yes no yes
loop_R1_random_3         48    34  0.00  yes yes yes yes
loop_R1_random_4         48    39  0.00  yes yes yes yes
loop_R1_random_5         48    41  0.00  no yes no yes
loop_R1_random_6         48    39  0.00  yes yes yes yes
loop_R1_random_7         48    40  0.00  yes yes yes yes
loop_R1_random_8         48    38  0.00  no yes no yes
loop_R1_random_9         48    37  0.00  yes yes no yes
R1 llm   : 10 runs, rule F deployed head moved in 8, rule F accepted 17 of 460 valid proposals, spend 2.5935 USD
R1 random: 10 runs, rule F deployed head moved in 6, rule F accepted 9 of 382 valid proposals, spend 0.0000 USD
note: hold forecast sample: 2023: train 43575, test 8764, 2024: train 52322, test 17503, 2025: train 69841, test 15272
note: R1: sigma0 recomputed 0.000282174
note: level 2: 842 evaluated proposals recomputed from cached losses, 0 without cache files
note: level 3: 12 models refitted from scratch; largest per-event loss difference 0.241

20 ledgers replayed, 3 failed checks
FAIL loop_R1_llm_3: refit of rank(turnover_ratio) year 2023 differs from the cache by 0.241
FAIL loop_R1_llm_3: refit of rank(turnover_ratio) year 2024 differs from the cache by 0.213
FAIL loop_R1_llm_3: refit of rank(turnover_ratio) year 2025 differs from the cache by 0.151

```

Exit code: 1
