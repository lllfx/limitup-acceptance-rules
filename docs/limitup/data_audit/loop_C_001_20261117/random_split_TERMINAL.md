# 随机队列 5–9 完整输出

```text
round 1: 8 returned, 6 valid, best search gain +0.00184 (z +2.8), head size 2, spend 0.000 USD
round 2: 8 returned, 6 valid, best search gain +0.00027 (z +1.2), head size 3, spend 0.000 USD
round 3: 8 returned, 7 valid, best search gain -0.00023 (z -1.1), head size 3, spend 0.000 USD
round 4: 8 returned, 7 valid, best search gain +0.00001 (z +0.1), head size 4, spend 0.000 USD
round 5: 8 returned, 7 valid, best search gain -0.00003 (z -0.2), head size 4, spend 0.000 USD
round 6: 8 returned, 6 valid, best search gain -0.00011 (z -0.5), head size 4, spend 0.000 USD
{
 "root": "R2",
 "proposer": "random",
 "run_id": 5,
 "rounds": 6,
 "returned": 48,
 "valid": 39,
 "rejected": {
  "feature is constant on the training events": 1,
  "feature is identical to an existing base column": 6,
  "feature is missing on more than 95% of the training events": 2
 },
 "head": [
  "rank(a_VSUMN10)",
  "a_VMA60-high",
  "prev_streak/a_RSQR60",
  "rank(up_limit)"
 ],
 "spend_usd": 0.0,
 "seconds": 1414.4866881370544,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "rank(a_VSUMN10)",
    "a_VMA60-high"
   ],
   "promo_gain_over_root": 0.001713642114067638
  },
  "ttest": {
   "features": [
    "rank(a_VSUMN10)",
    "a_VMA60-high"
   ],
   "promo_gain_over_root": 0.001713642114067638
  },
  "sign": {
   "features": [
    "rank(a_VSUMN10)",
    "a_VMA60-high",
    "prev_streak/a_RSQR60",
    "rank(up_limit)"
   ],
   "promo_gain_over_root": 0.0013454637166012663
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.00019 (z +1.0), head size 2, spend 0.000 USD
round 2: 8 returned, 5 valid, best search gain +0.00134 (z +1.8), head size 4, spend 0.000 USD
round 3: 8 returned, 5 valid, best search gain +0.00038 (z +1.5), head size 7, spend 0.000 USD
round 4: 8 returned, 7 valid, best search gain +0.00012 (z +0.4), head size 10, spend 0.000 USD
round 5: 8 returned, 5 valid, best search gain -0.00011 (z -0.6), head size 10, spend 0.000 USD
round 6: 8 returned, 7 valid, best search gain +0.00015 (z +0.4), head size 12, spend 0.000 USD
{
 "root": "R2",
 "proposer": "random",
 "run_id": 6,
 "rounds": 6,
 "returned": 48,
 "valid": 36,
 "rejected": {
  "feature is identical to an existing base column": 8,
  "feature is missing on more than 95% of the training events": 2,
  "feature is constant on the training events": 2
 },
 "head": [
  "zscore(a_VSUMN20)",
  "rank(a_BETA60)",
  "pre_close",
  "rank(board30)-rank(a_WVMA10)",
  "zscore(a_RSV5)",
  "a_MIN10*a_VWAP0",
  "a_SUMP20/a_SUMD5",
  "rank(a_VSUMP20)-rank(a_RSV5)",
  "(mkt_u-close)/a_VSUMP10",
  "a_KLOW2-mkt_u_prev",
  "zscore(a_SUMN60)",
  "zscore(a_VWAP0)"
 ],
 "spend_usd": 0.0,
 "seconds": 816.0196630954742,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "zscore(a_VSUMN20)",
    "rank(a_BETA60)",
    "pre_close",
    "rank(board30)-rank(a_WVMA10)",
    "zscore(a_RSV5)",
    "a_MIN10*a_VWAP0",
    "a_SUMP20/a_SUMD5",
    "rank(a_VSUMP20)-rank(a_RSV5)",
    "(mkt_u-close)/a_VSUMP10",
    "a_KLOW2-mkt_u_prev",
    "zscore(a_SUMN60)",
    "zscore(a_VWAP0)"
   ],
   "promo_gain_over_root": 0.0029579175048123916
  },
  "ttest": {
   "features": [
    "zscore(a_VSUMN20)",
    "rank(a_BETA60)",
    "pre_close",
    "rank(board30)-rank(a_WVMA10)",
    "zscore(a_RSV5)",
    "a_MIN10*a_VWAP0",
    "a_SUMP20/a_SUMD5",
    "rank(a_VSUMP20)-rank(a_RSV5)",
    "(mkt_u-close)/a_VSUMP10",
    "a_KLOW2-mkt_u_prev",
    "zscore(a_SUMN60)",
    "zscore(a_VWAP0)"
   ],
   "promo_gain_over_root": 0.0029579175048123916
  },
  "sign": {
   "features": [
    "zscore(a_VSUMN20)",
    "rank(a_BETA60)",
    "pre_close",
    "rank(board30)-rank(a_WVMA10)",
    "zscore(a_RSV5)",
    "a_MIN10*a_VWAP0",
    "a_SUMP20/a_SUMD5",
    "rank(a_VSUMP20)-rank(a_RSV5)",
    "(mkt_u-close)/a_VSUMP10",
    "a_KLOW2-mkt_u_prev",
    "zscore(a_SUMN60)",
    "zscore(a_VWAP0)"
   ],
   "promo_gain_over_root": 0.0029579175048123916
  }
 }
}
round 1: 8 returned, 6 valid, best search gain +0.00038 (z +2.2), head size 2, spend 0.000 USD
round 2: 8 returned, 7 valid, best search gain -0.00002 (z -0.1), head size 2, spend 0.000 USD
round 3: 8 returned, 5 valid, best search gain -0.00019 (z -0.8), head size 2, spend 0.000 USD
round 4: 8 returned, 7 valid, best search gain +0.00016 (z +1.0), head size 5, spend 0.000 USD
round 5: 8 returned, 8 valid, best search gain +0.00013 (z +0.3), head size 8, spend 0.000 USD
round 6: 8 returned, 7 valid, best search gain +0.00019 (z +0.9), head size 9, spend 0.000 USD
{
 "root": "R2",
 "proposer": "random",
 "run_id": 7,
 "rounds": 6,
 "returned": 48,
 "valid": 40,
 "rejected": {
  "feature is identical to an existing base column": 5,
  "feature is missing on more than 95% of the training events": 1,
  "feature is constant on the training events": 2
 },
 "head": [
  "rank(a_VSUMD20)",
  "where(a_MIN60>dmean(a_MIN60),a_VSUMD5,0)",
  "a_CNTN5/dmean(a_CNTN5)",
  "where(a_SUMP60>dmean(a_SUMP60),a_CNTN30,0)",
  "zscore(a_MA10)",
  "a_VMA60-a_MA20",
  "where(ret5>dmean(ret5),a_CNTD20,0)",
  "(ret5-a_IMXD30)/pre_close",
  "rank(a_WVMA60)"
 ],
 "spend_usd": 0.0,
 "seconds": 836.9394800662994,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "rank(a_VSUMD20)",
    "where(a_MIN60>dmean(a_MIN60),a_VSUMD5,0)",
    "a_CNTN5/dmean(a_CNTN5)",
    "where(a_SUMP60>dmean(a_SUMP60),a_CNTN30,0)",
    "zscore(a_MA10)",
    "a_VMA60-a_MA20",
    "where(ret5>dmean(ret5),a_CNTD20,0)",
    "(ret5-a_IMXD30)/pre_close"
   ],
   "promo_gain_over_root": 0.0006364017523182798
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "rank(a_VSUMD20)",
    "where(a_MIN60>dmean(a_MIN60),a_VSUMD5,0)",
    "a_CNTN5/dmean(a_CNTN5)",
    "where(a_SUMP60>dmean(a_SUMP60),a_CNTN30,0)",
    "zscore(a_MA10)",
    "a_VMA60-a_MA20",
    "where(ret5>dmean(ret5),a_CNTD20,0)",
    "(ret5-a_IMXD30)/pre_close"
   ],
   "promo_gain_over_root": 0.0006364017523182798
  }
 }
}
round 1: 8 returned, 8 valid, best search gain +0.00031 (z +1.7), head size 1, spend 0.000 USD
round 2: 8 returned, 7 valid, best search gain -0.00005 (z -0.3), head size 1, spend 0.000 USD
round 3: 8 returned, 6 valid, best search gain +0.00030 (z +0.7), head size 3, spend 0.000 USD
round 4: 8 returned, 4 valid, best search gain -0.00018 (z -0.9), head size 3, spend 0.000 USD
round 5: 8 returned, 5 valid, best search gain +0.00006 (z +0.3), head size 4, spend 0.000 USD
round 6: 8 returned, 8 valid, best search gain +0.00143 (z +2.1), head size 6, spend 0.000 USD
{
 "root": "R2",
 "proposer": "random",
 "run_id": 8,
 "rounds": 6,
 "returned": 48,
 "valid": 38,
 "rejected": {
  "feature is identical to an existing base column": 9,
  "feature is constant on the training events": 1
 },
 "head": [
  "rank(a_STD30)",
  "zscore(turnover_ratio)",
  "total_mv",
  "a_VWAP0/a_MA5",
  "(vol20-a_MA20)/low",
  "a_MIN20/dmean(a_MIN20)"
 ],
 "spend_usd": 0.0,
 "seconds": 733.729882478714,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "rank(a_STD30)",
    "zscore(turnover_ratio)",
    "total_mv",
    "a_VWAP0/a_MA5",
    "(vol20-a_MA20)/low",
    "a_MIN20/dmean(a_MIN20)"
   ],
   "promo_gain_over_root": 0.0016669305510320035
  },
  "ttest": {
   "features": [
    "rank(a_STD30)",
    "zscore(turnover_ratio)",
    "total_mv",
    "a_VWAP0/a_MA5",
    "(vol20-a_MA20)/low",
    "a_MIN20/dmean(a_MIN20)"
   ],
   "promo_gain_over_root": 0.0016669305510320035
  },
  "sign": {
   "features": [],
   "promo_gain_over_root": 0.0
  }
 }
}
round 1: 8 returned, 5 valid, best search gain +0.00184 (z +2.5), head size 2, spend 0.000 USD
round 2: 8 returned, 7 valid, best search gain +0.00033 (z +1.2), head size 4, spend 0.000 USD
round 3: 8 returned, 6 valid, best search gain +0.00013 (z +0.6), head size 5, spend 0.000 USD
round 4: 8 returned, 6 valid, best search gain -0.00009 (z -0.5), head size 5, spend 0.000 USD
round 5: 8 returned, 6 valid, best search gain +0.00006 (z +0.2), head size 8, spend 0.000 USD
round 6: 8 returned, 7 valid, best search gain +0.00014 (z +0.5), head size 9, spend 0.000 USD
{
 "root": "R2",
 "proposer": "random",
 "run_id": 9,
 "rounds": 6,
 "returned": 48,
 "valid": 37,
 "rejected": {
  "feature is identical to an existing base column": 8,
  "feature is missing on more than 95% of the training events": 2,
  "feature is constant on the training events": 1
 },
 "head": [
  "high-mkt_break_prev",
  "a_CNTP10-a_KLOW2",
  "a_VSUMP60/dmean(a_VSUMP60)",
  "rank(a_VSTD20)-rank(open_times)",
  "rank(a_IMXD20)",
  "rank(streak)",
  "a_VSUMN20/dmean(a_VSUMN20)",
  "a_RESI20/dmean(a_RESI20)",
  "amount/dmean(amount)"
 ],
 "spend_usd": 0.0,
 "seconds": 662.1906671524048,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "high-mkt_break_prev",
    "a_CNTP10-a_KLOW2",
    "a_VSUMP60/dmean(a_VSUMP60)",
    "rank(a_VSTD20)-rank(open_times)",
    "rank(a_IMXD20)",
    "rank(streak)",
    "a_VSUMN20/dmean(a_VSUMN20)",
    "a_RESI20/dmean(a_RESI20)",
    "amount/dmean(amount)"
   ],
   "promo_gain_over_root": 0.0017280590846224823
  },
  "ttest": {
   "features": [
    "high-mkt_break_prev",
    "a_CNTP10-a_KLOW2"
   ],
   "promo_gain_over_root": 0.0012104827180224361
  },
  "sign": {
   "features": [
    "high-mkt_break_prev",
    "a_CNTP10-a_KLOW2"
   ],
   "promo_gain_over_root": 0.0012104827180224361
  }
 }
}

```
