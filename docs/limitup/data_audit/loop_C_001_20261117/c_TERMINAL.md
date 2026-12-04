# 阶段 C c 完整终端输出

```text
round 1: 8 returned, 6 valid, best search gain +0.00064 (z +1.0), head size 2, spend 0.031 USD
round 2: 8 returned, 8 valid, best search gain +0.00100 (z +2.2), head size 5, spend 0.065 USD
round 3: 8 returned, 8 valid, best search gain +0.00052 (z +2.3), head size 7, spend 0.100 USD
round 4: 8 returned, 8 valid, best search gain +0.00045 (z +1.3), head size 9, spend 0.140 USD
round 5: 8 returned, 8 valid, best search gain +0.00027 (z +1.3), head size 11, spend 0.183 USD
round 6: 8 returned, 7 valid, best search gain -0.00011 (z -0.4), head size 11, spend 0.228 USD
{
 "root": "R2",
 "proposer": "llm",
 "run_id": 7,
 "rounds": 6,
 "returned": 48,
 "valid": 45,
 "rejected": {
  "feature is missing on more than 95% of the training events": 2,
  "feature is constant on the training events": 1
 },
 "head": [
  "rank(fd_to_cap)",
  "rank(fd_amount)",
  "rank(fd_to_amount)",
  "rank(turnover_ratio)",
  "fd_to_amount / (open_times + 1)",
  "streak / dmax(streak)",
  "streak >= dmax(streak)",
  "log(fd_amount + 1) - log_amt20",
  "rank(log(fd_amount + 1) - log_amt20)",
  "open / up_limit - 1",
  "(high - low) / pre_close"
 ],
 "spend_usd": 0.228284,
 "seconds": 1994.4454429149628,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "rank(fd_to_cap)",
    "rank(fd_amount)",
    "rank(fd_to_amount)",
    "rank(turnover_ratio)",
    "fd_to_amount / (open_times + 1)",
    "streak / dmax(streak)",
    "streak >= dmax(streak)"
   ],
   "promo_gain_over_root": 0.005657521251185113
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "rank(fd_to_cap)",
    "rank(fd_amount)",
    "rank(fd_to_amount)",
    "rank(turnover_ratio)",
    "fd_to_amount / (open_times + 1)",
    "streak / dmax(streak)",
    "streak >= dmax(streak)",
    "log(fd_amount + 1) - log_amt20",
    "rank(log(fd_amount + 1) - log_amt20)"
   ],
   "promo_gain_over_root": 0.005477956789956059
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.00084 (z +2.5), head size 2, spend 0.032 USD
round 2: 8 returned, 8 valid, best search gain +0.00058 (z +0.9), head size 4, spend 0.065 USD
round 3: 8 returned, 8 valid, best search gain +0.00084 (z +2.6), head size 6, spend 0.101 USD
round 4: 8 returned, 8 valid, best search gain -0.00003 (z -0.2), head size 6, spend 0.140 USD
round 5: 8 returned, 6 valid, best search gain -0.00006 (z -0.2), head size 6, spend 0.204 USD
round 6: 8 returned, 8 valid, best search gain +0.00016 (z +0.6), head size 7, spend 0.245 USD
{
 "root": "R2",
 "proposer": "llm",
 "run_id": 8,
 "rounds": 6,
 "returned": 48,
 "valid": 45,
 "rejected": {
  "feature is constant on the training events": 2,
  "feature is missing on more than 95% of the training events": 1
 },
 "head": [
  "rank(streak)",
  "streak - dmax(streak)",
  "rank(fd_to_cap)",
  "rank(fd_to_amount)",
  "float_mv / total_mv",
  "zscore(log_float_cap)",
  "rank(fd_amount)"
 ],
 "spend_usd": 0.24465599999999998,
 "seconds": 1053.0814929008484,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "rank(streak)",
    "streak - dmax(streak)",
    "rank(fd_to_cap)",
    "rank(fd_to_amount)",
    "float_mv / total_mv",
    "zscore(log_float_cap)"
   ],
   "promo_gain_over_root": 0.005395424082363138
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "rank(streak)",
    "streak - dmax(streak)",
    "rank(fd_to_cap)",
    "rank(fd_to_amount)"
   ],
   "promo_gain_over_root": 0.005245144365152786
  }
 }
}
round 1: 8 returned, 6 valid, best search gain +0.00084 (z +2.5), head size 2, spend 0.031 USD
round 2: 8 returned, 8 valid, best search gain +0.00050 (z +1.7), head size 5, spend 0.083 USD
round 3: 8 returned, 8 valid, best search gain +0.00033 (z +0.6), head size 7, spend 0.122 USD
round 4: 8 returned, 8 valid, best search gain +0.00060 (z +2.4), head size 9, spend 0.163 USD
round 5: 8 returned, 7 valid, best search gain +0.00050 (z +1.2), head size 11, spend 0.209 USD
round 6: 8 returned, 8 valid, best search gain +0.00003 (z +0.1), head size 13, spend 0.257 USD
{
 "root": "R2",
 "proposer": "llm",
 "run_id": 9,
 "rounds": 6,
 "returned": 48,
 "valid": 45,
 "rejected": {
  "feature is constant on the training events": 2,
  "feature is missing on more than 95% of the training events": 1
 },
 "head": [
  "streak - dmax(streak)",
  "rank(streak)",
  "log(amount * 1000 + 1) - log_amt20",
  "turnover_ratio * streak",
  "rank(turnover_ratio)",
  "rank(fd_to_cap)",
  "rank(fd_amount)",
  "(last_secs - 34200) * (open_times > 0)",
  "rank(last_secs)",
  "rank(fd_to_amount)",
  "slog(fd_to_amount) * (1 + board20 + board30)",
  "zscore(turnover_ratio)",
  "rank(log(amount * 1000 + 1) - log_amt20)"
 ],
 "spend_usd": 0.257064,
 "seconds": 971.7944097518921,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "streak - dmax(streak)",
    "rank(streak)",
    "log(amount * 1000 + 1) - log_amt20",
    "turnover_ratio * streak",
    "rank(turnover_ratio)",
    "rank(fd_to_cap)",
    "rank(fd_amount)",
    "(last_secs - 34200) * (open_times > 0)",
    "rank(last_secs)",
    "rank(fd_to_amount)",
    "slog(fd_to_amount) * (1 + board20 + board30)",
    "zscore(turnover_ratio)",
    "rank(log(amount * 1000 + 1) - log_amt20)"
   ],
   "promo_gain_over_root": 0.0058659269780653
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "streak - dmax(streak)",
    "rank(streak)",
    "log(amount * 1000 + 1) - log_amt20",
    "turnover_ratio * streak",
    "rank(turnover_ratio)",
    "rank(fd_to_cap)",
    "rank(fd_amount)",
    "(last_secs - 34200) * (open_times > 0)",
    "rank(last_secs)",
    "rank(fd_to_amount)",
    "slog(fd_to_amount) * (1 + board20 + board30)",
    "zscore(turnover_ratio)",
    "rank(log(amount * 1000 + 1) - log_amt20)"
   ],
   "promo_gain_over_root": 0.0058659269780653
  }
 }
}

```
