# 阶段 C b 完整终端输出

```text
round 1: 8 returned, 7 valid, best search gain +0.00084 (z +2.5), head size 2, spend 0.032 USD
round 2: 8 returned, 7 valid, best search gain +0.00038 (z +1.8), head size 4, spend 0.065 USD
round 3: 8 returned, 8 valid, best search gain +0.00025 (z +0.8), head size 6, spend 0.103 USD
round 4: 8 returned, 8 valid, best search gain +0.00036 (z +1.4), head size 8, spend 0.143 USD
round 5: 8 returned, 8 valid, best search gain +0.00011 (z +0.3), head size 10, spend 0.187 USD
round 6: 8 returned, 7 valid, best search gain +0.00107 (z +1.4), head size 12, spend 0.241 USD
{
 "root": "R2",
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
  "streak - dmax(streak)",
  "rank(streak)",
  "rank(log_float_cap)",
  "log_float_cap * streak",
  "rank(turnover_ratio)",
  "turnover_ratio * streak",
  "rank(last_secs) * rank(streak)",
  "open_times * streak",
  "rank(last_secs) * rank(turnover_ratio)",
  "rank(first_secs) - rank(fd_to_cap)",
  "log(close)",
  "rank(close)"
 ],
 "spend_usd": 0.240712,
 "seconds": 1991.7208349704742,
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
    "rank(log_float_cap)",
    "log_float_cap * streak",
    "rank(turnover_ratio)",
    "turnover_ratio * streak",
    "rank(last_secs) * rank(streak)",
    "open_times * streak",
    "rank(last_secs) * rank(turnover_ratio)",
    "rank(first_secs) - rank(fd_to_cap)",
    "log(close)",
    "rank(close)"
   ],
   "promo_gain_over_root": 0.0068175946459492435
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "streak - dmax(streak)",
    "rank(streak)",
    "rank(log_float_cap)",
    "log_float_cap * streak",
    "rank(turnover_ratio)",
    "turnover_ratio * streak",
    "rank(last_secs) * rank(streak)",
    "open_times * streak",
    "rank(last_secs) * rank(turnover_ratio)",
    "rank(first_secs) - rank(fd_to_cap)",
    "log(close)",
    "rank(close)"
   ],
   "promo_gain_over_root": 0.0068175946459492435
  }
 }
}
round 1: 8 returned, 6 valid, best search gain +0.00084 (z +2.5), head size 2, spend 0.030 USD
round 2: 8 returned, 7 valid, best search gain +0.00051 (z +1.7), head size 4, spend 0.077 USD
round 3: 8 returned, 8 valid, best search gain +0.00055 (z +0.8), head size 6, spend 0.114 USD
round 4: 8 returned, 8 valid, best search gain +0.00034 (z +1.0), head size 8, spend 0.177 USD
round 5: 8 returned, 8 valid, best search gain +0.00038 (z +2.0), head size 10, spend 0.219 USD
round 6: 8 returned, 8 valid, best search gain +0.00018 (z +0.8), head size 11, spend 0.265 USD
{
 "root": "R2",
 "proposer": "llm",
 "run_id": 5,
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
  "rank(log_float_cap)",
  "float_mv / total_mv",
  "rank(fd_to_cap)",
  "rank(fd_amount)",
  "fd_amount / dmax(fd_amount)",
  "rank(fd_to_amount)",
  "rank(first_secs) * (streak <= 1)",
  "first_secs - dmin(first_secs)",
  "rank(fd_to_cap) * (streak - dmax(streak))"
 ],
 "spend_usd": 0.264816,
 "seconds": 1031.9334201812744,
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
    "rank(log_float_cap)",
    "float_mv / total_mv",
    "rank(fd_to_cap)",
    "rank(fd_amount)",
    "fd_amount / dmax(fd_amount)",
    "rank(fd_to_amount)",
    "rank(first_secs) * (streak <= 1)",
    "first_secs - dmin(first_secs)"
   ],
   "promo_gain_over_root": 0.005798721494690265
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "streak - dmax(streak)",
    "rank(streak)",
    "rank(log_float_cap)",
    "float_mv / total_mv",
    "rank(fd_to_cap)",
    "rank(fd_amount)",
    "fd_amount / dmax(fd_amount)",
    "rank(fd_to_amount)",
    "rank(first_secs) * (streak <= 1)",
    "first_secs - dmin(first_secs)"
   ],
   "promo_gain_over_root": 0.005798721494690265
  }
 }
}
round 1: 8 returned, 6 valid, best search gain +0.00084 (z +2.5), head size 2, spend 0.033 USD
round 2: 8 returned, 8 valid, best search gain +0.00009 (z +0.3), head size 4, spend 0.067 USD
round 3: 8 returned, 8 valid, best search gain +0.00081 (z +1.4), head size 6, spend 0.103 USD
round 4: 8 returned, 8 valid, best search gain +0.00036 (z +1.0), head size 8, spend 0.145 USD
round 5: 8 returned, 7 valid, best search gain +0.00032 (z +0.9), head size 10, spend 0.189 USD
round 6: 8 returned, 8 valid, best search gain -0.00031 (z -1.2), head size 10, spend 0.235 USD
{
 "root": "R2",
 "proposer": "llm",
 "run_id": 6,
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
  "rank(turnover_ratio)",
  "rank(fd_to_cap)",
  "rank(fd_amount)",
  "rank(fd_to_amount)",
  "log(fd_amount + 1) - log(amount * 1000 + 1)",
  "slog(mkt_u - mkt_u_prev)",
  "mkt_break - mkt_break_prev"
 ],
 "spend_usd": 0.23542799999999997,
 "seconds": 924.4508330821991,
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
    "rank(turnover_ratio)",
    "rank(fd_to_cap)",
    "rank(fd_amount)",
    "rank(fd_to_amount)",
    "log(fd_amount + 1) - log(amount * 1000 + 1)",
    "slog(mkt_u - mkt_u_prev)",
    "mkt_break - mkt_break_prev"
   ],
   "promo_gain_over_root": 0.005388874114520302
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
    "rank(turnover_ratio)",
    "rank(fd_to_cap)",
    "rank(fd_amount)",
    "rank(fd_to_amount)",
    "log(fd_amount + 1) - log(amount * 1000 + 1)"
   ],
   "promo_gain_over_root": 0.005355812136238202
  }
 }
}

```
