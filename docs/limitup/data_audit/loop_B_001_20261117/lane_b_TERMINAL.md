# 阶段 B 语言模型队列 b 完整输出

```text
round 1: 8 returned, 7 valid, best search gain +0.01056 (z +5.4), head size 2, spend 0.032 USD
round 2: 8 returned, 7 valid, best search gain +0.00237 (z +4.5), head size 5, spend 0.069 USD
round 3: 8 returned, 8 valid, best search gain +0.00225 (z +4.8), head size 8, spend 0.122 USD
round 4: 8 returned, 7 valid, best search gain +0.00092 (z +1.8), head size 11, spend 0.164 USD
round 5: 8 returned, 8 valid, best search gain +0.00063 (z +1.8), head size 14, spend 0.208 USD
round 6: 8 returned, 8 valid, best search gain +0.00079 (z +1.0), head size 17, spend 0.256 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 4,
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
  "open_times",
  "limit_times / dmax(limit_times)",
  "rank(float_mv)",
  "turnover_ratio / dmean(turnover_ratio)",
  "float_mv / total_mv",
  "rank(limit_times)",
  "limit_times * mkt_break",
  "dmax(limit_times) - limit_times",
  "(low >= up_limit * 0.999)",
  "turnover_ratio * (open_times + 1)",
  "rank(amount)",
  "rank(fd_amount / float_mv)",
  "rank(first_secs)",
  "fd_amount / dmax(fd_amount)"
 ],
 "spend_usd": 0.256344,
 "seconds": 893.2823848724365,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "open_times",
    "limit_times / dmax(limit_times)",
    "rank(float_mv)",
    "turnover_ratio / dmean(turnover_ratio)",
    "float_mv / total_mv",
    "rank(limit_times)",
    "limit_times * mkt_break",
    "dmax(limit_times) - limit_times",
    "(low >= up_limit * 0.999)",
    "turnover_ratio * (open_times + 1)",
    "rank(amount)",
    "rank(fd_amount / float_mv)",
    "rank(first_secs)",
    "fd_amount / dmax(fd_amount)"
   ],
   "promo_gain_over_root": 0.012974329535143676
  },
  "naive": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "open_times",
    "limit_times / dmax(limit_times)",
    "rank(float_mv)",
    "turnover_ratio / dmean(turnover_ratio)",
    "float_mv / total_mv",
    "rank(limit_times)",
    "limit_times * mkt_break",
    "dmax(limit_times) - limit_times",
    "(low >= up_limit * 0.999)",
    "turnover_ratio * (open_times + 1)",
    "rank(amount)",
    "rank(fd_amount / float_mv)",
    "rank(first_secs)",
    "fd_amount / dmax(fd_amount)"
   ],
   "promo_gain_over_root": 0.012974329535143676
  },
  "ttest": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "open_times",
    "limit_times / dmax(limit_times)",
    "rank(float_mv)",
    "turnover_ratio / dmean(turnover_ratio)",
    "float_mv / total_mv",
    "rank(limit_times)",
    "limit_times * mkt_break",
    "dmax(limit_times) - limit_times",
    "(low >= up_limit * 0.999)",
    "turnover_ratio * (open_times + 1)",
    "rank(amount)",
    "rank(fd_amount / float_mv)",
    "rank(first_secs)",
    "fd_amount / dmax(fd_amount)"
   ],
   "promo_gain_over_root": 0.012974329535143676
  },
  "sign": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "open_times",
    "limit_times / dmax(limit_times)",
    "rank(float_mv)",
    "turnover_ratio / dmean(turnover_ratio)",
    "float_mv / total_mv",
    "rank(limit_times)",
    "limit_times * mkt_break",
    "dmax(limit_times) - limit_times",
    "(low >= up_limit * 0.999)",
    "turnover_ratio * (open_times + 1)",
    "rank(amount)",
    "rank(fd_amount / float_mv)",
    "rank(first_secs)",
    "fd_amount / dmax(fd_amount)"
   ],
   "promo_gain_over_root": 0.012974329535143676
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.01056 (z +5.4), head size 2, spend 0.033 USD
round 2: 8 returned, 8 valid, best search gain +0.00192 (z +4.1), head size 5, spend 0.069 USD
round 3: 8 returned, 8 valid, best search gain +0.00146 (z +3.9), head size 8, spend 0.110 USD
round 4: 8 returned, 8 valid, best search gain +0.00208 (z +5.1), head size 11, spend 0.170 USD
round 5: 8 returned, 8 valid, best search gain +0.00108 (z +1.4), head size 14, spend 0.218 USD
round 6: 8 returned, 8 valid, best search gain +0.00054 (z +1.9), head size 17, spend 0.269 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 5,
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
  "limit_times >= dmax(limit_times)",
  "first_secs",
  "last_secs",
  "open_times",
  "turnover_ratio / dmean(turnover_ratio)",
  "rank(float_mv)",
  "float_mv / total_mv",
  "rank(fd_amount / float_mv)",
  "rank(fd_amount / (amount * 1000))",
  "rank(first_secs)",
  "where(limit_times <= 1, a_MAX60, -1)",
  "where(limit_times <= 1, a_ROC20, -1)",
  "where(limit_times <= 1, a_VMA5 / (a_VMA20 + 1e-9), -1)"
 ],
 "spend_usd": 0.268548,
 "seconds": 1135.2937681674957,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "limit_times >= dmax(limit_times)",
    "first_secs",
    "last_secs",
    "open_times",
    "turnover_ratio / dmean(turnover_ratio)",
    "rank(float_mv)",
    "float_mv / total_mv",
    "rank(fd_amount / float_mv)",
    "rank(fd_amount / (amount * 1000))",
    "rank(first_secs)"
   ],
   "promo_gain_over_root": 0.01255717851955499
  },
  "naive": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "limit_times >= dmax(limit_times)",
    "first_secs",
    "last_secs",
    "open_times",
    "turnover_ratio / dmean(turnover_ratio)",
    "rank(float_mv)",
    "float_mv / total_mv",
    "rank(fd_amount / float_mv)",
    "rank(fd_amount / (amount * 1000))",
    "rank(first_secs)",
    "where(limit_times <= 1, a_MAX60, -1)",
    "where(limit_times <= 1, a_ROC20, -1)",
    "where(limit_times <= 1, a_VMA5 / (a_VMA20 + 1e-9), -1)"
   ],
   "promo_gain_over_root": 0.012803522334352582
  },
  "ttest": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "limit_times >= dmax(limit_times)",
    "first_secs",
    "last_secs",
    "open_times",
    "turnover_ratio / dmean(turnover_ratio)",
    "rank(float_mv)",
    "float_mv / total_mv",
    "rank(fd_amount / float_mv)",
    "rank(fd_amount / (amount * 1000))",
    "rank(first_secs)"
   ],
   "promo_gain_over_root": 0.01255717851955499
  },
  "sign": {
   "features": [
    "fd_amount / float_mv",
    "fd_amount / (amount * 1000)",
    "limit_times",
    "rank(limit_times)",
    "limit_times >= dmax(limit_times)",
    "first_secs",
    "last_secs",
    "open_times",
    "turnover_ratio / dmean(turnover_ratio)",
    "rank(float_mv)",
    "float_mv / total_mv",
    "rank(fd_amount / float_mv)",
    "rank(fd_amount / (amount * 1000))",
    "rank(first_secs)",
    "where(limit_times <= 1, a_MAX60, -1)",
    "where(limit_times <= 1, a_ROC20, -1)",
    "where(limit_times <= 1, a_VMA5 / (a_VMA20 + 1e-9), -1)"
   ],
   "promo_gain_over_root": 0.012803522334352582
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.01056 (z +5.4), head size 2, spend 0.032 USD
round 2: 8 returned, 7 valid, best search gain +0.00192 (z +4.1), head size 5, spend 0.066 USD
round 3: 8 returned, 8 valid, best search gain +0.00168 (z +3.1), head size 8, spend 0.120 USD
round 4: 8 returned, 8 valid, best search gain +0.00251 (z +3.7), head size 11, spend 0.179 USD
round 5: 8 returned, 8 valid, best search gain +0.00072 (z +2.4), head size 14, spend 0.225 USD
round 6: 8 returned, 8 valid, best search gain +0.00126 (z +4.2), head size 17, spend 0.272 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 6,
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
  "limit_times >= dmax(limit_times)",
  "turnover_ratio",
  "zscore(turnover_ratio)",
  "rank(float_mv)",
  "rank(close)",
  "log(close)",
  "float_mv / total_mv",
  "first_secs",
  "last_secs - first_secs",
  "open_times",
  "up_limit / pre_close - 1",
  "(open / pre_close - 1) / (up_limit / pre_close - 1)",
  "(high - low) / (up_limit - pre_close)"
 ],
 "spend_usd": 0.271812,
 "seconds": 1032.9839897155762,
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
    "turnover_ratio",
    "zscore(turnover_ratio)",
    "rank(float_mv)",
    "rank(close)",
    "log(close)",
    "float_mv / total_mv",
    "first_secs",
    "last_secs - first_secs",
    "open_times",
    "up_limit / pre_close - 1",
    "(open / pre_close - 1) / (up_limit / pre_close - 1)",
    "(high - low) / (up_limit - pre_close)"
   ],
   "promo_gain_over_root": 0.010297399083770638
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
    "turnover_ratio",
    "zscore(turnover_ratio)",
    "rank(float_mv)",
    "rank(close)",
    "log(close)",
    "float_mv / total_mv",
    "first_secs",
    "last_secs - first_secs",
    "open_times",
    "up_limit / pre_close - 1",
    "(open / pre_close - 1) / (up_limit / pre_close - 1)",
    "(high - low) / (up_limit - pre_close)"
   ],
   "promo_gain_over_root": 0.010297399083770638
  }
 }
}

```
