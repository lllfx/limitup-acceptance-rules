# Phase C: independent loop audit

Second/third level verification; repeated promotion access, no new selection.

```text
run                     ret valid   USD  deployed head moved (F naive ttest sign)
loop_R2_llm_0            48    45  0.28  no yes yes yes
loop_R2_llm_1            48    46  0.24  no yes yes yes
loop_R2_llm_2            48    46  0.25  no yes no yes
loop_R2_llm_3            48    47  0.22  no yes no yes
loop_R2_llm_4            48    45  0.24  no yes no yes
loop_R2_llm_5            48    45  0.26  no yes no yes
loop_R2_llm_6            48    45  0.24  no yes no yes
loop_R2_llm_7            48    45  0.23  no yes no yes
loop_R2_llm_8            48    45  0.24  no yes no yes
loop_R2_llm_9            48    45  0.26  no yes no yes
loop_R2_random_0         48    34  0.00  no yes yes yes
loop_R2_random_1         48    40  0.00  no yes yes yes
loop_R2_random_2         48    40  0.00  no yes no yes
loop_R2_random_3         48    33  0.00  no yes yes yes
loop_R2_random_4         48    39  0.00  no yes yes yes
loop_R2_random_5         48    39  0.00  no yes yes yes
loop_R2_random_6         48    36  0.00  no yes yes yes
loop_R2_random_7         48    40  0.00  no yes no yes
loop_R2_random_8         48    38  0.00  no yes yes no
loop_R2_random_9         48    37  0.00  no yes yes yes
R2 llm   : 10 runs, rule F deployed head moved in 0, rule F accepted 0 of 454 valid proposals, spend 2.4584 USD
R2 random: 10 runs, rule F deployed head moved in 0, rule F accepted 0 of 376 valid proposals, spend 0.0000 USD
note: hold forecast sample: 2023: train 43575, test 8764, 2024: train 52322, test 17503, 2025: train 69841, test 15272
note: R2: sigma0 recomputed 0.000776221
note: level 2: 830 evaluated proposals recomputed from cached losses, 0 without cache files
note: level 3: 12 models refitted from scratch; largest per-event loss difference 0

20 ledgers replayed, 0 failed checks

```

Exit code: 0
