# 阶段 A 完整终端输出

```text
round 1: 8 returned, 7 valid, best search gain +0.01056 (z +5.4), head size 2, spend 0.030 USD
round 2: 8 returned, 5 valid, best search gain +0.00147 (z +3.3), head size 5, spend 0.064 USD
round 3: 8 returned, 8 valid, best search gain +0.00243 (z +4.9), head size 8, spend 0.110 USD
{
 "root": "R1",
 "proposer": "llm",
 "run_id": 0,
 "rounds": 3,
 "returned": 24,
 "valid": 20,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1,
  "duplicate of an earlier proposal in this run": 3
 },
 "head": [
  "fd_amount / float_mv",
  "fd_amount / (amount * 1000)",
  "last_secs",
  "open_times / ((last_secs - first_secs) / 3600 + 0.1)",
  "rank(first_secs)",
  "limit_times",
  "up_limit / pre_close - 1",
  "limit_times * (up_limit / pre_close - 1)"
 ],
 "spend_usd": 0.11047599999999999,
 "seconds": 214.28651237487793,
 "sigma0": null
}

```
