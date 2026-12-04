# 阶段 C a 完整终端输出

```text
round 1: 8 returned, 8 valid, best search gain +0.00084 (z +2.5), head size 2, spend 0.031 USD
round 2: 8 returned, 7 valid, best search gain +0.00059 (z +1.3), head size 5, spend 0.068 USD
round 3: 8 returned, 7 valid, best search gain +0.00066 (z +1.5), head size 7, spend 0.120 USD
round 4: 8 returned, 7 valid, best search gain +0.00095 (z +3.8), head size 9, spend 0.159 USD
round 5: 8 returned, 8 valid, best search gain +0.00015 (z +0.5), head size 11, spend 0.201 USD
round 6: 8 returned, 8 valid, best search gain -0.00008 (z -0.3), head size 11, spend 0.278 USD
{
 "root": "R2",
 "proposer": "llm",
 "run_id": 0,
 "rounds": 6,
 "returned": 48,
 "valid": 45,
 "rejected": {
  "feature is constant on the training events": 1,
  "feature is missing on more than 95% of the training events": 1,
  "feature is identical to an existing base column": 1
 },
 "head": [
  "streak - dmax(streak)",
  "rank(streak)",
  "log(fd_amount + 1)",
  "log(fd_amount + 1) - log_amt20",
  "rank(log(fd_amount + 1))",
  "log(total_mv / float_mv)",
  "rank(close)",
  "(streak >= dmax(streak)) * streak",
  "streak - dmean(streak)",
  "log(amount * 1000 + 1) - log_amt20",
  "rank(turnover_ratio)"
 ],
 "spend_usd": 0.277916,
 "seconds": 2047.9849045276642,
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
    "log(fd_amount + 1)",
    "log(fd_amount + 1) - log_amt20",
    "rank(log(fd_amount + 1))",
    "log(total_mv / float_mv)",
    "rank(close)",
    "(streak >= dmax(streak)) * streak",
    "streak - dmean(streak)"
   ],
   "promo_gain_over_root": 0.0032401600359576576
  },
  "ttest": {
   "features": [
    "streak - dmax(streak)",
    "rank(streak)",
    "log(fd_amount + 1)",
    "log(fd_amount + 1) - log_amt20",
    "rank(log(fd_amount + 1))",
    "log(total_mv / float_mv)",
    "rank(close)"
   ],
   "promo_gain_over_root": 0.003231677177311847
  },
  "sign": {
   "features": [
    "streak - dmax(streak)",
    "rank(streak)",
    "log(fd_amount + 1)",
    "log(fd_amount + 1) - log_amt20",
    "rank(log(fd_amount + 1))",
    "log(total_mv / float_mv)",
    "rank(close)",
    "(streak >= dmax(streak)) * streak",
    "streak - dmean(streak)"
   ],
   "promo_gain_over_root": 0.0032401600359576576
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.00071 (z +2.2), head size 2, spend 0.031 USD
round 2: 8 returned, 7 valid, best search gain +0.00035 (z +1.2), head size 4, spend 0.065 USD
round 3: 8 returned, 8 valid, best search gain +0.00084 (z +1.7), head size 6, spend 0.117 USD
round 4: 8 returned, 8 valid, best search gain +0.00092 (z +2.7), head size 8, spend 0.155 USD
round 5: 8 returned, 8 valid, best search gain +0.00037 (z +1.8), head size 10, spend 0.198 USD
round 6: 8 returned, 8 valid, best search gain +0.00018 (z +0.3), head size 12, spend 0.240 USD
{
 "root": "R2",
 "proposer": "llm",
 "run_id": 1,
 "rounds": 6,
 "returned": 48,
 "valid": 46,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1,
  "feature is constant on the training events": 1
 },
 "head": [
  "streak / dmax(streak)",
  "rank(streak)",
  "log((mkt_u + 1) / (mkt_u_prev + 1))",
  "mkt_break - mkt_break_prev",
  "rank(close)",
  "(close - open) / pre_close",
  "turnover_ratio / dmean(turnover_ratio)",
  "rank(amount)",
  "last_secs - first_secs",
  "(last_secs - first_secs) * (open_times > 0)",
  "rank(fd_to_amount)",
  "rank(fd_to_cap)"
 ],
 "spend_usd": 0.239724,
 "seconds": 1092.9543793201447,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "streak / dmax(streak)",
    "rank(streak)",
    "log((mkt_u + 1) / (mkt_u_prev + 1))",
    "mkt_break - mkt_break_prev",
    "rank(close)",
    "(close - open) / pre_close",
    "turnover_ratio / dmean(turnover_ratio)",
    "rank(amount)",
    "last_secs - first_secs",
    "(last_secs - first_secs) * (open_times > 0)",
    "rank(fd_to_amount)",
    "rank(fd_to_cap)"
   ],
   "promo_gain_over_root": 0.005503284989497057
  },
  "ttest": {
   "features": [
    "streak / dmax(streak)",
    "rank(streak)",
    "log((mkt_u + 1) / (mkt_u_prev + 1))",
    "mkt_break - mkt_break_prev",
    "rank(close)",
    "(close - open) / pre_close",
    "turnover_ratio / dmean(turnover_ratio)",
    "rank(amount)",
    "last_secs - first_secs",
    "(last_secs - first_secs) * (open_times > 0)"
   ],
   "promo_gain_over_root": 0.002457071719564672
  },
  "sign": {
   "features": [
    "streak / dmax(streak)",
    "rank(streak)",
    "log((mkt_u + 1) / (mkt_u_prev + 1))",
    "mkt_break - mkt_break_prev",
    "rank(close)",
    "(close - open) / pre_close",
    "turnover_ratio / dmean(turnover_ratio)",
    "rank(amount)",
    "last_secs - first_secs",
    "(last_secs - first_secs) * (open_times > 0)",
    "rank(fd_to_amount)",
    "rank(fd_to_cap)"
   ],
   "promo_gain_over_root": 0.005503284989497057
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.00084 (z +2.5), head size 2, spend 0.033 USD
round 2: 8 returned, 8 valid, best search gain +0.00072 (z +1.0), head size 4, spend 0.066 USD
round 3: 8 returned, 7 valid, best search gain +0.00034 (z +1.2), head size 6, spend 0.104 USD
round 4: 8 returned, 8 valid, best search gain +0.00059 (z +2.0), head size 8, spend 0.157 USD
round 5: 8 returned, 8 valid, best search gain +0.00063 (z +3.5), head size 10, spend 0.201 USD
round 6: 8 returned, 8 valid, best search gain +0.00010 (z +0.4), head size 13, spend 0.250 USD
{
 "root": "R2",
 "proposer": "llm",
 "run_id": 2,
 "rounds": 6,
 "returned": 48,
 "valid": 46,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1,
  "feature is constant on the training events": 1
 },
 "head": [
  "streak - dmax(streak)",
  "rank(streak)",
  "rank(fd_to_amount)",
  "zscore(slog(fd_to_cap * 1000))",
  "zscore(log(fd_amount + 1))",
  "log(fd_amount + 1) - dmax(log(fd_amount + 1))",
  "log(fd_amount + 1) - log_amt20",
  "rank(log(fd_amount + 1) - log_amt20)",
  "54000 - last_secs",
  "last_secs - first_secs",
  "dmean(streak >= 2)",
  "mkt_break_prev",
  "log(mkt_u_prev + 1)"
 ],
 "spend_usd": 0.24951999999999996,
 "seconds": 833.6362743377686,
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
    "rank(fd_to_amount)",
    "zscore(slog(fd_to_cap * 1000))",
    "zscore(log(fd_amount + 1))",
    "log(fd_amount + 1) - dmax(log(fd_amount + 1))",
    "log(fd_amount + 1) - log_amt20",
    "rank(log(fd_amount + 1) - log_amt20)",
    "54000 - last_secs",
    "last_secs - first_secs",
    "dmean(streak >= 2)",
    "mkt_break_prev",
    "log(mkt_u_prev + 1)"
   ],
   "promo_gain_over_root": 0.005182563139909945
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "streak - dmax(streak)",
    "rank(streak)",
    "rank(fd_to_amount)",
    "zscore(slog(fd_to_cap * 1000))",
    "zscore(log(fd_amount + 1))",
    "log(fd_amount + 1) - dmax(log(fd_amount + 1))",
    "log(fd_amount + 1) - log_amt20",
    "rank(log(fd_amount + 1) - log_amt20)"
   ],
   "promo_gain_over_root": 0.005087987563541968
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.00084 (z +2.5), head size 2, spend 0.031 USD
round 2: 8 returned, 8 valid, best search gain +0.00086 (z +1.4), head size 4, spend 0.065 USD
round 3: 8 returned, 8 valid, best search gain +0.00021 (z +0.9), head size 6, spend 0.101 USD
round 4: 8 returned, 8 valid, best search gain +0.00041 (z +1.1), head size 8, spend 0.140 USD
round 5: 8 returned, 8 valid, best search gain +0.00053 (z +2.3), head size 10, spend 0.179 USD
round 6: 8 returned, 8 valid, best search gain -0.00007 (z -0.4), head size 10, spend 0.220 USD
{
 "root": "R2",
 "proposer": "llm",
 "run_id": 3,
 "rounds": 6,
 "returned": 48,
 "valid": 47,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1
 },
 "head": [
  "streak - dmax(streak)",
  "rank(streak)",
  "rank(fd_to_cap)",
  "rank(fd_amount)",
  "float_mv / total_mv",
  "rank(log_float_cap)",
  "log(fd_amount + 1) - dmean(log(fd_amount + 1))",
  "rank(fd_to_amount)",
  "where(streak <= 1, a_MAX60, -1)",
  "where(streak <= 1, ret20, -1)"
 ],
 "spend_usd": 0.220312,
 "seconds": 813.4553039073944,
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
    "rank(fd_to_cap)",
    "rank(fd_amount)",
    "float_mv / total_mv",
    "rank(log_float_cap)",
    "log(fd_amount + 1) - dmean(log(fd_amount + 1))",
    "rank(fd_to_amount)"
   ],
   "promo_gain_over_root": 0.005399544209122729
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "streak - dmax(streak)",
    "rank(streak)",
    "rank(fd_to_cap)",
    "rank(fd_amount)"
   ],
   "promo_gain_over_root": 0.004389416731794812
  }
 }
}

```
