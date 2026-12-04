# step2_sealed_eval: 原始终端输出

退出码 `0`。

## stdout

```text
sealed events 12929 on 188 days (20260202..20261113), base rate 0.179, 85 models
R1/llm/F/moved_runs        runs  8  promo +0.01255  sealed full +0.01007 (z +5.6, lower +0.00710)  post-cutoff +0.01661 (z +9.9, lower +0.01386)  positive in 8 runs
R1/random/F/moved_runs     runs  6  promo +0.00454  sealed full +0.00490 (z +5.4, lower +0.00340)  post-cutoff +0.00709 (z +6.4, lower +0.00526)  positive in 6 runs
R1/llm/naive/all_runs      runs 10  promo +0.01246  sealed full +0.01133 (z +6.1, lower +0.00825)  post-cutoff +0.01796 (z +9.6, lower +0.01488)  positive in 10 runs
R2/llm/naive/all_runs      runs 10  promo +0.00542  sealed full +0.00075 (z +1.6, lower -0.00001)  post-cutoff +0.00150 (z +2.6, lower +0.00056)  positive in 9 runs
R2/random/naive/all_runs   runs 10  promo +0.00175  sealed full +0.00205 (z +4.8, lower +0.00134)  post-cutoff +0.00225 (z +3.8, lower +0.00127)  positive in 10 runs
R1/F/llm_minus_random              full +0.00511 (z +5.0, lower +0.00344)  post-cutoff +0.00903 (z +10.2, lower +0.00757)
R1/naive/llm_minus_random          full +0.00401 (z +3.9, lower +0.00231)  post-cutoff +0.00795 (z +8.2, lower +0.00636)
R1/ttest/llm_minus_random          full +0.00546 (z +5.1, lower +0.00369)  post-cutoff +0.00963 (z +10.1, lower +0.00806)
R1/sign/llm_minus_random           full +0.00414 (z +4.0, lower +0.00245)  post-cutoff +0.00809 (z +8.4, lower +0.00652)
R2/F/llm_minus_random              full +0.00000 (z +0.0, lower +0.00000)  post-cutoff +0.00000 (z +0.0, lower +0.00000)
R2/naive/llm_minus_random          full -0.00130 (z -3.2, lower -0.00196)  post-cutoff -0.00075 (z -1.3, lower -0.00170)
R2/ttest/llm_minus_random          full -0.00126 (z -3.9, lower -0.00179)  post-cutoff -0.00149 (z -3.3, lower -0.00222)
R2/sign/llm_minus_random           full -0.00092 (z -2.5, lower -0.00153)  post-cutoff -0.00044 (z -0.8, lower -0.00136)
R2_root_over_R1_root               full +0.01200 (z +6.4, lower +0.00892)  post-cutoff +0.01832 (z +9.3, lower +0.01509)
R1_llm_F_moved_over_R2_root        full -0.00193 (z -2.8, lower -0.00306)  post-cutoff -0.00171 (z -1.4, lower -0.00373)

```

## stderr

```text

```
