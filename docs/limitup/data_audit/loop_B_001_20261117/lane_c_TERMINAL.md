# 阶段 B 语言模型队列 c 完整输出

```text
round 1: 8 returned, 7 valid, best search gain +0.01056 (z +5.4), head size 2, spend 0.031 USD
round 2: 8 returned, 7 valid, best search gain +0.00180 (z +3.6), head size 4, spend 0.064 USD
round 3: 8 returned, 8 valid, best search gain +0.00209 (z +3.9), head size 7, spend 0.111 USD
round 4: 8 returned, 8 valid, best search gain +0.00141 (z +1.9), head size 9, spend 0.148 USD
round 5: 8 returned, 8 valid, best search gain +0.00091 (z +2.4), head size 11, spend 0.190 USD
round 6: 8 returned, 8 valid, best search gain +0.00087 (z +1.2), head size 14, spend 0.261 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 7,
 "rounds": 6,
 "returned": 48,
 "valid": 46,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1,
  "feature is constant on the training events": 1
 },
 "head": [
  "fd_amount / float_mv",
  "fd_amount / (amount * 1000)",
  "limit_times",
  "rank(limit_times)",
  "zscore(log(float_mv))",
  "rank(turnover_ratio)",
  "float_mv / total_mv",
  "rank(first_secs)",
  "rank(fd_amount / float_mv)",
  "up_limit / pre_close",
  "open / pre_close - 1",
  "log(close)",
  "first_secs - dmean(first_secs)",
  "zscore(log(float_mv)) * limit_times"
 ],
 "spend_usd": 0.260776,
 "seconds": 900.2865903377533,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "zscore(log(float_mv))",
    "rank(turnover_ratio)",
    "float_mv / total_mv",
    "rank(first_secs)",
    "rank(fd_amount / float_mv)",
    "up_limit / pre_close",
    "open / pre_close - 1",
    "log(close)",
    "first_secs - dmean(first_secs)",
    "zscore(log(float_mv)) * limit_times"
   ],
   "promo_gain_over_root": 0.014468847380511242
  },
  "naive": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "zscore(log(float_mv))",
    "rank(turnover_ratio)",
    "float_mv / total_mv",
    "rank(first_secs)",
    "rank(fd_amount / float_mv)",
    "up_limit / pre_close",
    "open / pre_close - 1",
    "log(close)",
    "first_secs - dmean(first_secs)",
    "zscore(log(float_mv)) * limit_times"
   ],
   "promo_gain_over_root": 0.014468847380511242
  },
  "ttest": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "zscore(log(float_mv))",
    "rank(turnover_ratio)",
    "float_mv / total_mv",
    "rank(first_secs)",
    "rank(fd_amount / float_mv)",
    "up_limit / pre_close",
    "open / pre_close - 1",
    "log(close)",
    "first_secs - dmean(first_secs)",
    "zscore(log(float_mv)) * limit_times"
   ],
   "promo_gain_over_root": 0.014468847380511242
  },
  "sign": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "zscore(log(float_mv))",
    "rank(turnover_ratio)",
    "float_mv / total_mv",
    "rank(first_secs)",
    "rank(fd_amount / float_mv)",
    "up_limit / pre_close",
    "open / pre_close - 1",
    "log(close)",
    "first_secs - dmean(first_secs)",
    "zscore(log(float_mv)) * limit_times"
   ],
   "promo_gain_over_root": 0.014468847380511242
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.01056 (z +5.4), head size 2, spend 0.030 USD
round 2: 8 returned, 8 valid, best search gain +0.00180 (z +3.6), head size 4, spend 0.061 USD
round 3: 8 returned, 8 valid, best search gain +0.00162 (z +4.0), head size 7, spend 0.097 USD
round 4: 8 returned, 8 valid, best search gain +0.00125 (z +2.5), head size 10, spend 0.136 USD
round 5: 8 returned, 8 valid, best search gain +0.00066 (z +1.8), head size 12, spend 0.178 USD
round 6: 8 returned, 8 valid, best search gain +0.00097 (z +1.5), head size 14, spend 0.222 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 8,
 "rounds": 6,
 "returned": 48,
 "valid": 47,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1
 },
 "head": [
  "fd_amount / float_mv",
  "fd_amount / (amount * 1000)",
  "limit_times",
  "rank(limit_times)",
  "first_secs",
  "last_secs",
  "open_times",
  "turnover_ratio",
  "log(float_mv)",
  "zscore(turnover_ratio)",
  "zscore(log(float_mv))",
  "float_mv / total_mv",
  "rank(fd_amount / float_mv)",
  "fd_amount / dmax(fd_amount)"
 ],
 "spend_usd": 0.22228,
 "seconds": 1061.1375272274017,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "first_secs",
    "last_secs",
    "open_times",
    "turnover_ratio",
    "log(float_mv)",
    "zscore(turnover_ratio)",
    "zscore(log(float_mv))",
    "float_mv / total_mv",
    "rank(fd_amount / float_mv)",
    "fd_amount / dmax(fd_amount)"
   ],
   "promo_gain_over_root": 0.011758786463632603
  },
  "naive": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "first_secs",
    "last_secs",
    "open_times",
    "turnover_ratio",
    "log(float_mv)",
    "zscore(turnover_ratio)",
    "zscore(log(float_mv))",
    "float_mv / total_mv",
    "rank(fd_amount / float_mv)",
    "fd_amount / dmax(fd_amount)"
   ],
   "promo_gain_over_root": 0.011758786463632603
  },
  "ttest": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "first_secs",
    "last_secs",
    "open_times",
    "turnover_ratio",
    "log(float_mv)",
    "zscore(turnover_ratio)",
    "zscore(log(float_mv))",
    "float_mv / total_mv",
    "rank(fd_amount / float_mv)",
    "fd_amount / dmax(fd_amount)"
   ],
   "promo_gain_over_root": 0.011758786463632603
  },
  "sign": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "first_secs",
    "last_secs",
    "open_times",
    "turnover_ratio",
    "log(float_mv)",
    "zscore(turnover_ratio)",
    "zscore(log(float_mv))",
    "float_mv / total_mv",
    "rank(fd_amount / float_mv)",
    "fd_amount / dmax(fd_amount)"
   ],
   "promo_gain_over_root": 0.011758786463632603
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.01056 (z +5.4), head size 2, spend 0.032 USD
round 2: 8 returned, 8 valid, best search gain +0.00180 (z +3.6), head size 4, spend 0.066 USD
round 3: 8 returned, 7 valid, best search gain +0.00190 (z +3.6), head size 7, spend 0.119 USD
round 4: 8 returned, 8 valid, best search gain +0.00150 (z +4.5), head size 10, spend 0.172 USD
round 5: 8 returned, 8 valid, best search gain +0.00128 (z +3.5), head size 13, spend 0.216 USD
round 6: 8 returned, 8 valid, best search gain +0.00133 (z +1.7), head size 16, spend 0.265 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 9,
 "rounds": 6,
 "returned": 48,
 "valid": 46,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1,
  "feature is constant on the training events": 1
 },
 "head": [
  "fd_amount / float_mv",
  "fd_amount / (amount * 1000)",
  "limit_times",
  "rank(limit_times)",
  "turnover_ratio / dmean(turnover_ratio)",
  "log(amount) - dmean(log(amount))",
  "amount * 1000 / float_mv",
  "open / pre_close - 1",
  "(high - low) / pre_close",
  "(last_secs - 34200) * (open_times + 1)",
  "up_limit / pre_close - 1",
  "limit_times * (up_limit / pre_close - 1)",
  "a_ROC5 / (limit_times + 1)",
  "rank(fd_amount / float_mv)",
  "rank(first_secs)",
  "rank(fd_amount / (amount * 1000))"
 ],
 "spend_usd": 0.26538399999999995,
 "seconds": 961.621119260788,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "turnover_ratio / dmean(turnover_ratio)",
    "log(amount) - dmean(log(amount))",
    "amount * 1000 / float_mv",
    "open / pre_close - 1",
    "(high - low) / pre_close",
    "(last_secs - 34200) * (open_times + 1)",
    "up_limit / pre_close - 1",
    "limit_times * (up_limit / pre_close - 1)",
    "a_ROC5 / (limit_times + 1)",
    "rank(fd_amount / float_mv)",
    "rank(first_secs)",
    "rank(fd_amount / (amount * 1000))"
   ],
   "promo_gain_over_root": 0.014148761890423597
  },
  "naive": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "turnover_ratio / dmean(turnover_ratio)",
    "log(amount) - dmean(log(amount))",
    "amount * 1000 / float_mv",
    "open / pre_close - 1",
    "(high - low) / pre_close",
    "(last_secs - 34200) * (open_times + 1)",
    "up_limit / pre_close - 1",
    "limit_times * (up_limit / pre_close - 1)",
    "a_ROC5 / (limit_times + 1)",
    "rank(fd_amount / float_mv)",
    "rank(first_secs)",
    "rank(fd_amount / (amount * 1000))"
   ],
   "promo_gain_over_root": 0.014148761890423597
  },
  "ttest": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "turnover_ratio / dmean(turnover_ratio)",
    "log(amount) - dmean(log(amount))",
    "amount * 1000 / float_mv",
    "open / pre_close - 1",
    "(high - low) / pre_close",
    "(last_secs - 34200) * (open_times + 1)",
    "up_limit / pre_close - 1",
    "limit_times * (up_limit / pre_close - 1)",
    "a_ROC5 / (limit_times + 1)",
    "rank(fd_amount / float_mv)",
    "rank(first_secs)",
    "rank(fd_amount / (amount * 1000))"
   ],
   "promo_gain_over_root": 0.014148761890423597
  },
  "sign": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "turnover_ratio / dmean(turnover_ratio)",
    "log(amount) - dmean(log(amount))",
    "amount * 1000 / float_mv",
    "open / pre_close - 1",
    "(high - low) / pre_close",
    "(last_secs - 34200) * (open_times + 1)",
    "up_limit / pre_close - 1",
    "limit_times * (up_limit / pre_close - 1)",
    "a_ROC5 / (limit_times + 1)",
    "rank(fd_amount / float_mv)",
    "rank(first_secs)",
    "rank(fd_amount / (amount * 1000))"
   ],
   "promo_gain_over_root": 0.014148761890423597
  }
 }
}

```
