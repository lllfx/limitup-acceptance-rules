# 阶段 B 语言模型队列 a 完整输出

```text
round 1: 8 returned, 7 valid, best search gain +0.01077 (z +5.0), head size 3, spend 0.033 USD
round 2: 8 returned, 8 valid, best search gain +0.00261 (z +4.2), head size 6, spend 0.067 USD
round 3: 8 returned, 8 valid, best search gain +0.00216 (z +3.1), head size 9, spend 0.106 USD
round 4: 8 returned, 7 valid, best search gain +0.00127 (z +2.7), head size 12, spend 0.169 USD
round 5: 8 returned, 8 valid, best search gain +0.00044 (z +1.0), head size 15, spend 0.215 USD
round 6: 8 returned, 8 valid, best search gain +0.00084 (z +2.9), head size 17, spend 0.260 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 0,
 "rounds": 6,
 "returned": 48,
 "valid": 46,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1,
  "feature is constant on the training events": 1
 },
 "head": [
  "rank(turnover_ratio)",
  "rank(float_mv)",
  "rank(fd_amount / float_mv)",
  "limit_times",
  "open_times",
  "rank(limit_times)",
  "fd_amount / (amount * 1000 + 1)",
  "zscore(slog(fd_amount))",
  "rank(first_secs)",
  "up_limit / pre_close - 1",
  "(up_limit / pre_close - 1) * rank(fd_amount / float_mv)",
  "(up_limit / pre_close - 1) * limit_times",
  "rank(close)",
  "float_mv / total_mv",
  "rank(n_sealed_before)",
  "last_secs",
  "last_secs - first_secs"
 ],
 "spend_usd": 0.26007199999999997,
 "seconds": 915.8500800132751,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "rank(turnover_ratio)",
    "rank(float_mv)",
    "rank(fd_amount / float_mv)"
   ],
   "promo_gain_over_root": 0.011148100966768725
  },
  "naive": {
   "features": [
    "rank(turnover_ratio)",
    "rank(float_mv)",
    "rank(fd_amount / float_mv)",
    "limit_times",
    "open_times",
    "rank(limit_times)",
    "fd_amount / (amount * 1000 + 1)",
    "zscore(slog(fd_amount))",
    "rank(first_secs)",
    "up_limit / pre_close - 1",
    "(up_limit / pre_close - 1) * rank(fd_amount / float_mv)",
    "(up_limit / pre_close - 1) * limit_times",
    "rank(close)",
    "float_mv / total_mv",
    "rank(n_sealed_before)"
   ],
   "promo_gain_over_root": 0.01454703244206654
  },
  "ttest": {
   "features": [
    "rank(turnover_ratio)",
    "rank(float_mv)",
    "rank(fd_amount / float_mv)"
   ],
   "promo_gain_over_root": 0.011148100966768725
  },
  "sign": {
   "features": [
    "rank(turnover_ratio)",
    "rank(float_mv)",
    "rank(fd_amount / float_mv)",
    "limit_times",
    "open_times",
    "rank(limit_times)",
    "fd_amount / (amount * 1000 + 1)",
    "zscore(slog(fd_amount))",
    "rank(first_secs)",
    "up_limit / pre_close - 1",
    "(up_limit / pre_close - 1) * rank(fd_amount / float_mv)",
    "(up_limit / pre_close - 1) * limit_times"
   ],
   "promo_gain_over_root": 0.013540549236220235
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.01056 (z +5.4), head size 2, spend 0.032 USD
round 2: 8 returned, 7 valid, best search gain +0.00180 (z +3.6), head size 4, spend 0.065 USD
round 3: 8 returned, 8 valid, best search gain +0.00286 (z +4.0), head size 7, spend 0.122 USD
round 4: 8 returned, 8 valid, best search gain +0.00144 (z +3.2), head size 10, spend 0.162 USD
round 5: 8 returned, 8 valid, best search gain +0.00122 (z +3.0), head size 13, spend 0.205 USD
round 6: 8 returned, 7 valid, best search gain +0.00046 (z +1.7), head size 16, spend 0.266 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 1,
 "rounds": 6,
 "returned": 48,
 "valid": 45,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1,
  "feature is constant on the training events": 2
 },
 "head": [
  "fd_amount / float_mv",
  "fd_amount / (amount * 1000)",
  "limit_times",
  "rank(limit_times)",
  "log(close)",
  "rank(close)",
  "rank(float_mv)",
  "turnover_ratio * a_VMA5",
  "rank(amount)",
  "float_mv / total_mv",
  "open_times < 1",
  "fd_amount / float_mv * (open_times < 1)",
  "rank(last_secs)",
  "turnover_ratio * a_VMA20",
  "turnover_ratio * a_VMA60",
  "a_VMA5 / (a_VMA60 + 0.0001)"
 ],
 "spend_usd": 0.26626,
 "seconds": 994.6915416717529,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "log(close)",
    "rank(close)",
    "rank(float_mv)",
    "turnover_ratio * a_VMA5",
    "rank(amount)",
    "float_mv / total_mv",
    "open_times < 1",
    "fd_amount / float_mv * (open_times < 1)",
    "rank(last_secs)"
   ],
   "promo_gain_over_root": 0.011658335001265004
  },
  "naive": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "log(close)",
    "rank(close)",
    "rank(float_mv)",
    "turnover_ratio * a_VMA5",
    "rank(amount)",
    "float_mv / total_mv",
    "open_times < 1",
    "fd_amount / float_mv * (open_times < 1)",
    "rank(last_secs)",
    "turnover_ratio * a_VMA20",
    "turnover_ratio * a_VMA60",
    "a_VMA5 / (a_VMA60 + 0.0001)"
   ],
   "promo_gain_over_root": 0.011696042144653656
  },
  "ttest": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "log(close)",
    "rank(close)",
    "rank(float_mv)",
    "turnover_ratio * a_VMA5",
    "rank(amount)",
    "float_mv / total_mv",
    "open_times < 1",
    "fd_amount / float_mv * (open_times < 1)",
    "rank(last_secs)"
   ],
   "promo_gain_over_root": 0.011658335001265004
  },
  "sign": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "log(close)",
    "rank(close)",
    "rank(float_mv)",
    "turnover_ratio * a_VMA5",
    "rank(amount)",
    "float_mv / total_mv",
    "open_times < 1",
    "fd_amount / float_mv * (open_times < 1)",
    "rank(last_secs)"
   ],
   "promo_gain_over_root": 0.011658335001265004
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.01056 (z +5.4), head size 2, spend 0.030 USD
round 2: 8 returned, 8 valid, best search gain +0.00180 (z +3.6), head size 4, spend 0.064 USD
round 3: 8 returned, 8 valid, best search gain +0.00170 (z +4.7), head size 7, spend 0.102 USD
round 4: 8 returned, 8 valid, best search gain +0.00131 (z +3.2), head size 10, spend 0.144 USD
round 5: 8 returned, 8 valid, best search gain +0.00101 (z +1.6), head size 13, spend 0.202 USD
round 6: 8 returned, 8 valid, best search gain +0.00041 (z +1.0), head size 16, spend 0.251 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 2,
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
  "54000 - last_secs",
  "last_secs - first_secs",
  "open_times / ((last_secs - first_secs) / 3600 + 0.1)",
  "log(float_mv)",
  "turnover_ratio",
  "rank(turnover_ratio)",
  "(fd_amount / float_mv) / dmax(fd_amount / float_mv)",
  "rank(fd_amount / (amount * 1000))",
  "rank(fd_amount)",
  "dmax(limit_times) - limit_times",
  "limit_times - dmean(limit_times)",
  "mkt_u / (mkt_u_prev + 1)"
 ],
 "spend_usd": 0.25098800000000004,
 "seconds": 989.6804614067078,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "54000 - last_secs",
    "last_secs - first_secs",
    "open_times / ((last_secs - first_secs) / 3600 + 0.1)",
    "log(float_mv)",
    "turnover_ratio",
    "rank(turnover_ratio)",
    "(fd_amount / float_mv) / dmax(fd_amount / float_mv)",
    "rank(fd_amount / (amount * 1000))",
    "rank(fd_amount)"
   ],
   "promo_gain_over_root": 0.011684827582856602
  },
  "naive": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "54000 - last_secs",
    "last_secs - first_secs",
    "open_times / ((last_secs - first_secs) / 3600 + 0.1)",
    "log(float_mv)",
    "turnover_ratio",
    "rank(turnover_ratio)",
    "(fd_amount / float_mv) / dmax(fd_amount / float_mv)",
    "rank(fd_amount / (amount * 1000))",
    "rank(fd_amount)"
   ],
   "promo_gain_over_root": 0.011684827582856602
  },
  "ttest": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "54000 - last_secs",
    "last_secs - first_secs",
    "open_times / ((last_secs - first_secs) / 3600 + 0.1)",
    "log(float_mv)",
    "turnover_ratio",
    "rank(turnover_ratio)",
    "(fd_amount / float_mv) / dmax(fd_amount / float_mv)",
    "rank(fd_amount / (amount * 1000))",
    "rank(fd_amount)"
   ],
   "promo_gain_over_root": 0.011684827582856602
  },
  "sign": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "54000 - last_secs",
    "last_secs - first_secs",
    "open_times / ((last_secs - first_secs) / 3600 + 0.1)",
    "log(float_mv)",
    "turnover_ratio",
    "rank(turnover_ratio)",
    "(fd_amount / float_mv) / dmax(fd_amount / float_mv)",
    "rank(fd_amount / (amount * 1000))",
    "rank(fd_amount)",
    "dmax(limit_times) - limit_times",
    "limit_times - dmean(limit_times)",
    "mkt_u / (mkt_u_prev + 1)"
   ],
   "promo_gain_over_root": 0.011157004123717566
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.01056 (z +5.4), head size 2, spend 0.033 USD
round 2: 8 returned, 7 valid, best search gain +0.00192 (z +4.1), head size 5, spend 0.067 USD
round 3: 8 returned, 7 valid, best search gain +0.00232 (z +4.2), head size 8, spend 0.118 USD
round 4: 8 returned, 8 valid, best search gain +0.00114 (z +3.8), head size 11, spend 0.177 USD
round 5: 8 returned, 8 valid, best search gain +0.00064 (z +1.6), head size 14, spend 0.222 USD
round 6: 8 returned, 8 valid, best search gain +0.00092 (z +2.7), head size 17, spend 0.271 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 3,
 "rounds": 6,
 "returned": 48,
 "valid": 45,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1,
  "feature is identical to an existing base column": 1,
  "feature is constant on the training events": 1
 },
 "head": [
  "fd_amount / float_mv",
  "fd_amount / (amount * 1000)",
  "limit_times",
  "rank(limit_times)",
  "limit_times >= dmax(limit_times)",
  "rank(float_mv)",
  "float_mv / total_mv",
  "rank(amount)",
  "turnover_ratio / limit_times",
  "open_times * limit_times",
  "rank(turnover_ratio) - rank(limit_times)",
  "n_sealed_before",
  "rank(last_secs)",
  "first_secs - dmin(first_secs)",
  "(up_limit - pre_close) / pre_close",
  "close / (amount * 10 / vol)",
  "(close - low) / pre_close"
 ],
 "spend_usd": 0.27106399999999997,
 "seconds": 885.6158490180969,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "limit_times >= dmax(limit_times)",
    "rank(float_mv)",
    "float_mv / total_mv",
    "rank(amount)",
    "turnover_ratio / limit_times",
    "open_times * limit_times",
    "rank(turnover_ratio) - rank(limit_times)",
    "n_sealed_before",
    "rank(last_secs)",
    "first_secs - dmin(first_secs)",
    "(up_limit - pre_close) / pre_close",
    "close / (amount * 10 / vol)",
    "(close - low) / pre_close"
   ],
   "promo_gain_over_root": 0.010210292111483108
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "limit_times >= dmax(limit_times)",
    "rank(float_mv)",
    "float_mv / total_mv",
    "rank(amount)",
    "turnover_ratio / limit_times",
    "open_times * limit_times",
    "rank(turnover_ratio) - rank(limit_times)",
    "n_sealed_before",
    "rank(last_secs)",
    "first_secs - dmin(first_secs)",
    "(up_limit - pre_close) / pre_close",
    "close / (amount * 10 / vol)",
    "(close - low) / pre_close"
   ],
   "promo_gain_over_root": 0.010210292111483108
  }
 }
}

```
