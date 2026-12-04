# 阶段 B 完整终端输出

```text
loop: expression language, input whitelist and rules OK
round 1: 8 returned, 8 valid, best search gain +0.00542 (z +6.0), head size 3, spend 0.000 USD
round 2: 8 returned, 5 valid, best search gain +0.00240 (z +3.2), head size 6, spend 0.000 USD
round 3: 8 returned, 5 valid, best search gain +0.00002 (z +0.1), head size 7, spend 0.000 USD
round 4: 8 returned, 4 valid, best search gain +0.00153 (z +3.7), head size 9, spend 0.000 USD
round 5: 8 returned, 7 valid, best search gain +0.00036 (z +1.2), head size 12, spend 0.000 USD
round 6: 8 returned, 6 valid, best search gain -0.00002 (z -0.0), head size 12, spend 0.000 USD
{
 "root": "R1",
 "proposer": "random",
 "run_id": 0,
 "rounds": 6,
 "returned": 48,
 "valid": 35,
 "rejected": {
  "feature is identical to an existing base column": 12,
  "feature is missing on more than 95% of the training events": 1
 },
 "head": [
  "where(a_SUMD5>dmean(a_SUMD5),a_CORD60,0)",
  "a_IMAX20-first_secs",
  "turnover_ratio*vol",
  "rank(close)-rank(a_VSTD5)",
  "(a_KMID2-a_VMA30)/a_QTLU60",
  "limit_times",
  "zscore(a_STD60)",
  "a_IMIN10/a_WVMA60",
  "rank(low)",
  "rank(open)",
  "(a_RSQR10-a_RANK60)/a_CNTP60",
  "where(pct_chg>dmean(pct_chg),mkt_break,0)"
 ],
 "spend_usd": 0.0,
 "seconds": 683.927458524704,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "where(a_SUMD5>dmean(a_SUMD5),a_CORD60,0)",
    "a_IMAX20-first_secs",
    "turnover_ratio*vol",
    "rank(close)-rank(a_VSTD5)",
    "(a_KMID2-a_VMA30)/a_QTLU60",
    "limit_times",
    "zscore(a_STD60)",
    "a_IMIN10/a_WVMA60",
    "rank(low)"
   ],
   "promo_gain_over_root": 0.004302473628618549
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "where(a_SUMD5>dmean(a_SUMD5),a_CORD60,0)",
    "a_IMAX20-first_secs",
    "turnover_ratio*vol",
    "rank(close)-rank(a_VSTD5)",
    "(a_KMID2-a_VMA30)/a_QTLU60",
    "limit_times",
    "zscore(a_STD60)",
    "a_IMIN10/a_WVMA60",
    "rank(low)",
    "rank(open)",
    "(a_RSQR10-a_RANK60)/a_CNTP60",
    "where(pct_chg>dmean(pct_chg),mkt_break,0)"
   ],
   "promo_gain_over_root": 0.003993272214780003
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.00458 (z +3.7), head size 3, spend 0.000 USD
round 2: 8 returned, 8 valid, best search gain +0.00209 (z +1.7), head size 4, spend 0.000 USD
round 3: 8 returned, 5 valid, best search gain +0.00016 (z +0.2), head size 7, spend 0.000 USD
round 4: 8 returned, 6 valid, best search gain +0.00019 (z +1.4), head size 8, spend 0.000 USD
round 5: 8 returned, 6 valid, best search gain +0.00214 (z +3.6), head size 10, spend 0.000 USD
round 6: 8 returned, 7 valid, best search gain +0.00013 (z +0.4), head size 13, spend 0.000 USD
{
 "root": "R1",
 "proposer": "random",
 "run_id": 1,
 "rounds": 6,
 "returned": 48,
 "valid": 39,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1,
  "feature is identical to an existing base column": 7,
  "feature is constant on the training events": 1
 },
 "head": [
  "rank(a_MAX10)-rank(mkt_break_prev)",
  "zscore(total_mv)",
  "a_QTLD60/mkt_break",
  "zscore(last_secs)",
  "rank(a_CNTP60)",
  "zscore(high)",
  "(a_ROC10-a_IMIN30)/a_QTLD5",
  "(a_IMXD20-a_ROC10)/a_VMA5",
  "a_MIN20-limit_times",
  "(a_BETA60-total_mv)/a_CORD10",
  "rank(a_CORR5)-rank(a_IMAX30)",
  "a_MAX60-a_VSUMN5",
  "where(a_KMID2>dmean(a_KMID2),open,0)"
 ],
 "spend_usd": 0.0,
 "seconds": 582.068204164505,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "rank(a_MAX10)-rank(mkt_break_prev)",
    "zscore(total_mv)",
    "a_QTLD60/mkt_break",
    "zscore(last_secs)"
   ],
   "promo_gain_over_root": 0.005781921722929619
  },
  "naive": {
   "features": [
    "rank(a_MAX10)-rank(mkt_break_prev)",
    "zscore(total_mv)",
    "a_QTLD60/mkt_break",
    "zscore(last_secs)",
    "rank(a_CNTP60)",
    "zscore(high)",
    "(a_ROC10-a_IMIN30)/a_QTLD5",
    "(a_IMXD20-a_ROC10)/a_VMA5",
    "a_MIN20-limit_times",
    "(a_BETA60-total_mv)/a_CORD10",
    "rank(a_CORR5)-rank(a_IMAX30)",
    "a_MAX60-a_VSUMN5",
    "where(a_KMID2>dmean(a_KMID2),open,0)"
   ],
   "promo_gain_over_root": 0.007493427213562023
  },
  "ttest": {
   "features": [
    "rank(a_MAX10)-rank(mkt_break_prev)",
    "zscore(total_mv)",
    "a_QTLD60/mkt_break",
    "zscore(last_secs)",
    "rank(a_CNTP60)",
    "zscore(high)",
    "(a_ROC10-a_IMIN30)/a_QTLD5"
   ],
   "promo_gain_over_root": 0.006614072635252139
  },
  "sign": {
   "features": [
    "rank(a_MAX10)-rank(mkt_break_prev)",
    "zscore(total_mv)",
    "a_QTLD60/mkt_break",
    "zscore(last_secs)",
    "rank(a_CNTP60)",
    "zscore(high)",
    "(a_ROC10-a_IMIN30)/a_QTLD5",
    "(a_IMXD20-a_ROC10)/a_VMA5",
    "a_MIN20-limit_times",
    "(a_BETA60-total_mv)/a_CORD10",
    "rank(a_CORR5)-rank(a_IMAX30)",
    "a_MAX60-a_VSUMN5",
    "where(a_KMID2>dmean(a_KMID2),open,0)"
   ],
   "promo_gain_over_root": 0.007493427213562023
  }
 }
}
round 1: 8 returned, 6 valid, best search gain +0.00077 (z +0.7), head size 3, spend 0.000 USD
round 2: 8 returned, 7 valid, best search gain +0.00308 (z +5.0), head size 6, spend 0.000 USD
round 3: 8 returned, 8 valid, best search gain +0.00499 (z +5.2), head size 8, spend 0.000 USD
round 4: 8 returned, 5 valid, best search gain +0.00014 (z +0.7), head size 10, spend 0.000 USD
round 5: 8 returned, 7 valid, best search gain +0.00072 (z +1.5), head size 11, spend 0.000 USD
round 6: 8 returned, 7 valid, best search gain +0.00154 (z +2.7), head size 14, spend 0.000 USD
{
 "root": "R1",
 "proposer": "random",
 "run_id": 2,
 "rounds": 6,
 "returned": 48,
 "valid": 40,
 "rejected": {
  "feature is identical to an existing base column": 5,
  "feature is constant on the training events": 2,
  "feature is missing on more than 95% of the training events": 1
 },
 "head": [
  "zscore(a_MA60)",
  "vol",
  "n_sealed_before*a_OPEN0",
  "zscore(a_RESI30)",
  "a_SUMN5/a_IMXD20",
  "a_SUMD60*total_mv",
  "pre_close/dmean(pre_close)",
  "where(last_secs>dmean(last_secs),a_RSV5,0)",
  "where(a_BETA20>dmean(a_BETA20),a_CNTP20,0)",
  "a_KMID2/a_MAX30",
  "float_mv",
  "a_RSV30*a_MIN60",
  "where(a_KLOW>dmean(a_KLOW),a_KMID2,0)",
  "rank(turnover_ratio)"
 ],
 "spend_usd": 0.0,
 "seconds": 592.9004254341125,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "zscore(a_MA60)",
    "vol",
    "n_sealed_before*a_OPEN0",
    "zscore(a_RESI30)",
    "a_SUMN5/a_IMXD20",
    "a_SUMD60*total_mv",
    "pre_close/dmean(pre_close)",
    "where(last_secs>dmean(last_secs),a_RSV5,0)",
    "where(a_BETA20>dmean(a_BETA20),a_CNTP20,0)",
    "a_KMID2/a_MAX30",
    "float_mv",
    "a_RSV30*a_MIN60",
    "where(a_KLOW>dmean(a_KLOW),a_KMID2,0)",
    "rank(turnover_ratio)"
   ],
   "promo_gain_over_root": 0.002574657598917625
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "zscore(a_MA60)",
    "vol",
    "n_sealed_before*a_OPEN0",
    "zscore(a_RESI30)",
    "a_SUMN5/a_IMXD20",
    "a_SUMD60*total_mv",
    "pre_close/dmean(pre_close)",
    "where(last_secs>dmean(last_secs),a_RSV5,0)",
    "where(a_BETA20>dmean(a_BETA20),a_CNTP20,0)",
    "a_KMID2/a_MAX30",
    "float_mv",
    "a_RSV30*a_MIN60",
    "where(a_KLOW>dmean(a_KLOW),a_KMID2,0)",
    "rank(turnover_ratio)"
   ],
   "promo_gain_over_root": 0.002574657598917625
  }
 }
}
round 1: 8 returned, 8 valid, best search gain +0.00342 (z +2.9), head size 3, spend 0.000 USD
round 2: 8 returned, 5 valid, best search gain +0.00216 (z +2.9), head size 6, spend 0.000 USD
round 3: 8 returned, 5 valid, best search gain +0.00386 (z +4.8), head size 9, spend 0.000 USD
round 4: 8 returned, 5 valid, best search gain +0.00155 (z +2.7), head size 11, spend 0.000 USD
round 5: 8 returned, 5 valid, best search gain +0.00023 (z +1.4), head size 14, spend 0.000 USD
round 6: 8 returned, 6 valid, best search gain +0.00243 (z +4.6), head size 17, spend 0.000 USD
{
 "root": "R1",
 "proposer": "random",
 "run_id": 3,
 "rounds": 6,
 "returned": 48,
 "valid": 34,
 "rejected": {
  "feature is identical to an existing base column": 12,
  "feature is missing on more than 95% of the training events": 1,
  "duplicate of a feature already in the model or in this proposal": 1
 },
 "head": [
  "where(a_MA5>dmean(a_MA5),a_KSFT,0)",
  "last_secs/dmean(last_secs)",
  "a_QTLD30/a_STD5",
  "rank(a_SUMD5)",
  "a_KUP/dmean(a_KUP)",
  "open-a_BETA20",
  "a_MAX10/a_VSUMN5",
  "zscore(turnover_ratio)",
  "amount/open",
  "zscore(a_BETA20)",
  "rank(a_SUMN5)-rank(fd_amount)",
  "a_STD10/dmean(a_STD10)",
  "a_MAX20/dmean(a_MAX20)",
  "rank(a_IMIN20)-rank(a_CNTD5)",
  "rank(limit_times)",
  "(a_SUMP20-a_RANK60)/mkt_u",
  "where(open>dmean(open),close,0)"
 ],
 "spend_usd": 0.0,
 "seconds": 528.9143481254578,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "where(a_MA5>dmean(a_MA5),a_KSFT,0)",
    "last_secs/dmean(last_secs)",
    "a_QTLD30/a_STD5",
    "rank(a_SUMD5)",
    "a_KUP/dmean(a_KUP)",
    "open-a_BETA20",
    "a_MAX10/a_VSUMN5",
    "zscore(turnover_ratio)",
    "amount/open",
    "zscore(a_BETA20)",
    "rank(a_SUMN5)-rank(fd_amount)"
   ],
   "promo_gain_over_root": 0.008373445339687835
  },
  "naive": {
   "features": [
    "where(a_MA5>dmean(a_MA5),a_KSFT,0)",
    "last_secs/dmean(last_secs)",
    "a_QTLD30/a_STD5",
    "rank(a_SUMD5)",
    "a_KUP/dmean(a_KUP)",
    "open-a_BETA20",
    "a_MAX10/a_VSUMN5",
    "zscore(turnover_ratio)",
    "amount/open",
    "zscore(a_BETA20)",
    "rank(a_SUMN5)-rank(fd_amount)",
    "a_STD10/dmean(a_STD10)",
    "a_MAX20/dmean(a_MAX20)",
    "rank(a_IMIN20)-rank(a_CNTD5)"
   ],
   "promo_gain_over_root": 0.008522632152190944
  },
  "ttest": {
   "features": [
    "where(a_MA5>dmean(a_MA5),a_KSFT,0)",
    "last_secs/dmean(last_secs)",
    "a_QTLD30/a_STD5",
    "rank(a_SUMD5)",
    "a_KUP/dmean(a_KUP)",
    "open-a_BETA20"
   ],
   "promo_gain_over_root": 0.0068540983768991415
  },
  "sign": {
   "features": [
    "where(a_MA5>dmean(a_MA5),a_KSFT,0)",
    "last_secs/dmean(last_secs)",
    "a_QTLD30/a_STD5",
    "rank(a_SUMD5)",
    "a_KUP/dmean(a_KUP)",
    "open-a_BETA20",
    "a_MAX10/a_VSUMN5",
    "zscore(turnover_ratio)",
    "amount/open",
    "zscore(a_BETA20)",
    "rank(a_SUMN5)-rank(fd_amount)",
    "a_STD10/dmean(a_STD10)",
    "a_MAX20/dmean(a_MAX20)",
    "rank(a_IMIN20)-rank(a_CNTD5)",
    "rank(limit_times)",
    "(a_SUMP20-a_RANK60)/mkt_u",
    "where(open>dmean(open),close,0)"
   ],
   "promo_gain_over_root": 0.008118485181033629
  }
 }
}
round 1: 8 returned, 5 valid, best search gain +0.00039 (z +0.9), head size 2, spend 0.000 USD
round 2: 8 returned, 7 valid, best search gain +0.00202 (z +2.1), head size 5, spend 0.000 USD
round 3: 8 returned, 7 valid, best search gain +0.00027 (z +1.2), head size 7, spend 0.000 USD
round 4: 8 returned, 7 valid, best search gain +0.00430 (z +5.4), head size 10, spend 0.000 USD
round 5: 8 returned, 7 valid, best search gain +0.00158 (z +2.6), head size 13, spend 0.000 USD
round 6: 8 returned, 6 valid, best search gain +0.00114 (z +2.2), head size 14, spend 0.000 USD
{
 "root": "R1",
 "proposer": "random",
 "run_id": 4,
 "rounds": 6,
 "returned": 48,
 "valid": 39,
 "rejected": {
  "feature is identical to an existing base column": 8,
  "feature is missing on more than 95% of the training events": 1
 },
 "head": [
  "rank(a_VMA10)",
  "a_LOW0/dmean(a_LOW0)",
  "rank(a_RSQR20)-rank(a_IMAX10)",
  "open_times",
  "a_IMIN20-low",
  "a_RANK5/dmean(a_RANK5)",
  "where(a_VSTD60>dmean(a_VSTD60),a_VSUMN60,0)",
  "(a_CNTP5-a_STD30)/a_VSTD10",
  "float_mv/a_IMAX10",
  "a_CORR5/dmean(a_CORR5)",
  "a_BETA5-a_KUP2",
  "rank(n_sealed_before)",
  "rank(a_BETA5)",
  "limit_times-a_IMXD5"
 ],
 "spend_usd": 0.0,
 "seconds": 576.1815984249115,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "rank(a_VMA10)",
    "a_LOW0/dmean(a_LOW0)",
    "rank(a_RSQR20)-rank(a_IMAX10)",
    "open_times",
    "a_IMIN20-low",
    "a_RANK5/dmean(a_RANK5)",
    "where(a_VSTD60>dmean(a_VSTD60),a_VSUMN60,0)"
   ],
   "promo_gain_over_root": 0.002705325574948155
  },
  "naive": {
   "features": [
    "rank(a_VMA10)",
    "a_LOW0/dmean(a_LOW0)",
    "rank(a_RSQR20)-rank(a_IMAX10)",
    "open_times",
    "a_IMIN20-low",
    "a_RANK5/dmean(a_RANK5)",
    "where(a_VSTD60>dmean(a_VSTD60),a_VSUMN60,0)",
    "(a_CNTP5-a_STD30)/a_VSTD10",
    "float_mv/a_IMAX10",
    "a_CORR5/dmean(a_CORR5)",
    "a_BETA5-a_KUP2",
    "rank(n_sealed_before)",
    "rank(a_BETA5)",
    "limit_times-a_IMXD5"
   ],
   "promo_gain_over_root": 0.006218462519608972
  },
  "ttest": {
   "features": [
    "rank(a_VMA10)",
    "a_LOW0/dmean(a_LOW0)",
    "rank(a_RSQR20)-rank(a_IMAX10)",
    "open_times",
    "a_IMIN20-low"
   ],
   "promo_gain_over_root": 0.0025644135941404315
  },
  "sign": {
   "features": [
    "rank(a_VMA10)",
    "a_LOW0/dmean(a_LOW0)",
    "rank(a_RSQR20)-rank(a_IMAX10)",
    "open_times",
    "a_IMIN20-low",
    "a_RANK5/dmean(a_RANK5)",
    "where(a_VSTD60>dmean(a_VSTD60),a_VSUMN60,0)",
    "(a_CNTP5-a_STD30)/a_VSTD10",
    "float_mv/a_IMAX10",
    "a_CORR5/dmean(a_CORR5)",
    "a_BETA5-a_KUP2",
    "rank(n_sealed_before)",
    "rank(a_BETA5)"
   ],
   "promo_gain_over_root": 0.005118810614920385
  }
 }
}
round 1: 8 returned, 6 valid, best search gain +0.00581 (z +5.2), head size 3, spend 0.000 USD
round 2: 8 returned, 7 valid, best search gain +0.00078 (z +1.1), head size 6, spend 0.000 USD
round 3: 8 returned, 7 valid, best search gain +0.00021 (z +0.9), head size 7, spend 0.000 USD
round 4: 8 returned, 8 valid, best search gain +0.00086 (z +1.7), head size 8, spend 0.000 USD
round 5: 8 returned, 7 valid, best search gain +0.00287 (z +3.8), head size 11, spend 0.000 USD
round 6: 8 returned, 6 valid, best search gain +0.00019 (z +1.0), head size 12, spend 0.000 USD
{
 "root": "R1",
 "proposer": "random",
 "run_id": 5,
 "rounds": 6,
 "returned": 48,
 "valid": 41,
 "rejected": {
  "feature is constant on the training events": 1,
  "feature is identical to an existing base column": 5,
  "feature is missing on more than 95% of the training events": 1
 },
 "head": [
  "(a_ROC60-n_sealed_before)/a_SUMN10",
  "a_RSV10*a_BETA5",
  "a_SUMP10/float_mv",
  "rank(float_mv)",
  "rank(low)-rank(a_OPEN0)",
  "rank(a_RSQR5)-rank(a_KMID)",
  "a_QTLU20/a_MAX60",
  "rank(vol)",
  "high-a_MIN10",
  "high/a_VSUMN10",
  "a_RSV5/dmean(a_RSV5)",
  "a_VSUMP10*a_CNTN30"
 ],
 "spend_usd": 0.0,
 "seconds": 609.1485896110535,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "(a_ROC60-n_sealed_before)/a_SUMN10",
    "a_RSV10*a_BETA5",
    "a_SUMP10/float_mv",
    "rank(float_mv)",
    "rank(low)-rank(a_OPEN0)",
    "rank(a_RSQR5)-rank(a_KMID)",
    "a_QTLU20/a_MAX60",
    "rank(vol)",
    "high-a_MIN10",
    "high/a_VSUMN10",
    "a_RSV5/dmean(a_RSV5)",
    "a_VSUMP10*a_CNTN30"
   ],
   "promo_gain_over_root": 0.0038948807385079825
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "(a_ROC60-n_sealed_before)/a_SUMN10",
    "a_RSV10*a_BETA5",
    "a_SUMP10/float_mv",
    "rank(float_mv)",
    "rank(low)-rank(a_OPEN0)",
    "rank(a_RSQR5)-rank(a_KMID)",
    "a_QTLU20/a_MAX60",
    "rank(vol)",
    "high-a_MIN10",
    "high/a_VSUMN10",
    "a_RSV5/dmean(a_RSV5)"
   ],
   "promo_gain_over_root": 0.0035466367222537942
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.00022 (z +0.7), head size 3, spend 0.000 USD
round 2: 8 returned, 6 valid, best search gain +0.00307 (z +3.1), head size 5, spend 0.000 USD
round 3: 8 returned, 5 valid, best search gain +0.00020 (z +1.1), head size 7, spend 0.000 USD
round 4: 8 returned, 8 valid, best search gain +0.00144 (z +2.9), head size 10, spend 0.000 USD
round 5: 8 returned, 6 valid, best search gain +0.00034 (z +1.0), head size 12, spend 0.000 USD
round 6: 8 returned, 7 valid, best search gain +0.00372 (z +4.5), head size 13, spend 0.000 USD
{
 "root": "R1",
 "proposer": "random",
 "run_id": 6,
 "rounds": 6,
 "returned": 48,
 "valid": 39,
 "rejected": {
  "feature is identical to an existing base column": 8,
  "feature is missing on more than 95% of the training events": 1
 },
 "head": [
  "a_RSQR20-a_CNTD30",
  "a_IMXD30/limit_times",
  "(a_VSUMN20-a_VSUMD5)/a_IMIN60",
  "close",
  "rank(a_KLOW2)-rank(a_WVMA20)",
  "rank(a_WVMA60)",
  "(a_CNTP10-a_MA20)/a_LOW0",
  "a_VMA5-a_STD30",
  "turnover_ratio/dmean(turnover_ratio)",
  "rank(a_VSUMD60)-rank(a_SUMP10)",
  "rank(a_KMID2)-rank(a_VSTD60)",
  "a_VMA30/dmean(a_VMA30)",
  "a_VMA10*vol"
 ],
 "spend_usd": 0.0,
 "seconds": 572.2547686100006,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "a_RSQR20-a_CNTD30",
    "a_IMXD30/limit_times",
    "(a_VSUMN20-a_VSUMD5)/a_IMIN60",
    "close",
    "rank(a_KLOW2)-rank(a_WVMA20)"
   ],
   "promo_gain_over_root": 0.003055991051916004
  },
  "naive": {
   "features": [
    "a_RSQR20-a_CNTD30",
    "a_IMXD30/limit_times",
    "(a_VSUMN20-a_VSUMD5)/a_IMIN60",
    "close",
    "rank(a_KLOW2)-rank(a_WVMA20)",
    "rank(a_WVMA60)",
    "(a_CNTP10-a_MA20)/a_LOW0",
    "a_VMA5-a_STD30",
    "turnover_ratio/dmean(turnover_ratio)",
    "rank(a_VSUMD60)-rank(a_SUMP10)",
    "rank(a_KMID2)-rank(a_VSTD60)",
    "a_VMA30/dmean(a_VMA30)"
   ],
   "promo_gain_over_root": 0.003790972115508649
  },
  "ttest": {
   "features": [
    "a_RSQR20-a_CNTD30",
    "a_IMXD30/limit_times",
    "(a_VSUMN20-a_VSUMD5)/a_IMIN60",
    "close",
    "rank(a_KLOW2)-rank(a_WVMA20)",
    "rank(a_WVMA60)",
    "(a_CNTP10-a_MA20)/a_LOW0"
   ],
   "promo_gain_over_root": 0.0033440944430478832
  },
  "sign": {
   "features": [
    "a_RSQR20-a_CNTD30",
    "a_IMXD30/limit_times",
    "(a_VSUMN20-a_VSUMD5)/a_IMIN60",
    "close",
    "rank(a_KLOW2)-rank(a_WVMA20)",
    "rank(a_WVMA60)",
    "(a_CNTP10-a_MA20)/a_LOW0",
    "a_VMA5-a_STD30",
    "turnover_ratio/dmean(turnover_ratio)",
    "rank(a_VSUMD60)-rank(a_SUMP10)",
    "rank(a_KMID2)-rank(a_VSTD60)",
    "a_VMA30/dmean(a_VMA30)",
    "a_VMA10*vol"
   ],
   "promo_gain_over_root": 0.0032384383090061294
  }
 }
}
round 1: 8 returned, 6 valid, best search gain +0.00278 (z +3.6), head size 2, spend 0.000 USD
round 2: 8 returned, 7 valid, best search gain +0.00104 (z +2.1), head size 5, spend 0.000 USD
round 3: 8 returned, 6 valid, best search gain +0.00140 (z +3.3), head size 8, spend 0.000 USD
round 4: 8 returned, 6 valid, best search gain +0.00015 (z +0.6), head size 11, spend 0.000 USD
round 5: 8 returned, 7 valid, best search gain +0.00064 (z +1.9), head size 14, spend 0.000 USD
round 6: 8 returned, 8 valid, best search gain +0.00094 (z +2.3), head size 17, spend 0.000 USD
{
 "root": "R1",
 "proposer": "random",
 "run_id": 7,
 "rounds": 6,
 "returned": 48,
 "valid": 40,
 "rejected": {
  "feature is identical to an existing base column": 5,
  "feature is constant on the training events": 3
 },
 "head": [
  "rank(last_secs)-rank(a_QTLU30)",
  "a_VSUMN20/dmean(a_VSUMN20)",
  "a_QTLU20/dmean(a_QTLU20)",
  "zscore(a_VSUMN20)",
  "a_RESI10/limit_times",
  "where(a_CORR30>dmean(a_CORR30),a_VMA20,0)",
  "(a_VSTD5-a_VSUMN20)/float_mv",
  "a_RSV5*a_VSUMP60",
  "a_CNTN60/dmean(a_CNTN60)",
  "where(a_SUMN20>dmean(a_SUMN20),a_CNTD10,0)",
  "zscore(a_BETA10)",
  "where(a_QTLU10>dmean(a_QTLU10),total_mv,0)",
  "a_CNTN20/dmean(a_CNTN20)",
  "where(a_CNTN30>dmean(a_CNTN30),a_SUMP60,0)",
  "rank(a_QTLU5)-rank(up_limit)",
  "where(a_SUMP20>dmean(a_SUMP20),total_mv,0)",
  "a_MA20-a_RESI30"
 ],
 "spend_usd": 0.0,
 "seconds": 604.0949213504791,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "rank(last_secs)-rank(a_QTLU30)",
    "a_VSUMN20/dmean(a_VSUMN20)"
   ],
   "promo_gain_over_root": 0.004192737399510485
  },
  "naive": {
   "features": [
    "rank(last_secs)-rank(a_QTLU30)",
    "a_VSUMN20/dmean(a_VSUMN20)",
    "a_QTLU20/dmean(a_QTLU20)",
    "zscore(a_VSUMN20)",
    "a_RESI10/limit_times",
    "where(a_CORR30>dmean(a_CORR30),a_VMA20,0)",
    "(a_VSTD5-a_VSUMN20)/float_mv",
    "a_RSV5*a_VSUMP60",
    "a_CNTN60/dmean(a_CNTN60)",
    "where(a_SUMN20>dmean(a_SUMN20),a_CNTD10,0)",
    "zscore(a_BETA10)",
    "where(a_QTLU10>dmean(a_QTLU10),total_mv,0)",
    "a_CNTN20/dmean(a_CNTN20)",
    "where(a_CNTN30>dmean(a_CNTN30),a_SUMP60,0)",
    "rank(a_QTLU5)-rank(up_limit)",
    "where(a_SUMP20>dmean(a_SUMP20),total_mv,0)",
    "a_MA20-a_RESI30"
   ],
   "promo_gain_over_root": 0.006445307520174194
  },
  "ttest": {
   "features": [
    "rank(last_secs)-rank(a_QTLU30)",
    "a_VSUMN20/dmean(a_VSUMN20)"
   ],
   "promo_gain_over_root": 0.004192737399510485
  },
  "sign": {
   "features": [
    "rank(last_secs)-rank(a_QTLU30)",
    "a_VSUMN20/dmean(a_VSUMN20)",
    "a_QTLU20/dmean(a_QTLU20)",
    "zscore(a_VSUMN20)",
    "a_RESI10/limit_times",
    "where(a_CORR30>dmean(a_CORR30),a_VMA20,0)",
    "(a_VSTD5-a_VSUMN20)/float_mv",
    "a_RSV5*a_VSUMP60"
   ],
   "promo_gain_over_root": 0.005606151367562231
  }
 }
}
round 1: 8 returned, 8 valid, best search gain +0.00029 (z +1.2), head size 2, spend 0.000 USD
round 2: 8 returned, 7 valid, best search gain +0.00026 (z +0.8), head size 5, spend 0.000 USD
round 3: 8 returned, 6 valid, best search gain +0.00696 (z +3.9), head size 7, spend 0.000 USD
round 4: 8 returned, 4 valid, best search gain +0.00021 (z +1.1), head size 9, spend 0.000 USD
round 5: 8 returned, 5 valid, best search gain -0.00010 (z -0.5), head size 9, spend 0.000 USD
round 6: 8 returned, 8 valid, best search gain +0.00092 (z +1.3), head size 11, spend 0.000 USD
{
 "root": "R1",
 "proposer": "random",
 "run_id": 8,
 "rounds": 6,
 "returned": 48,
 "valid": 38,
 "rejected": {
  "feature is identical to an existing base column": 10
 },
 "head": [
  "rank(a_IMAX5)",
  "a_STD30-a_WVMA5",
  "zscore(a_IMIN10)",
  "where(a_IMIN5>dmean(a_IMIN5),a_WVMA20,0)",
  "a_KSFT2/dmean(a_KSFT2)",
  "zscore(turnover_ratio)",
  "total_mv",
  "(a_CNTP60-a_CNTD30)/a_IMXD30",
  "a_MA10*a_WVMA10",
  "(a_KMID-a_BETA10)/high",
  "a_QTLU60/dmean(a_QTLU60)"
 ],
 "spend_usd": 0.0,
 "seconds": 567.994687795639,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "rank(a_IMAX5)",
    "a_STD30-a_WVMA5",
    "zscore(a_IMIN10)",
    "where(a_IMIN5>dmean(a_IMIN5),a_WVMA20,0)",
    "a_KSFT2/dmean(a_KSFT2)",
    "zscore(turnover_ratio)",
    "total_mv",
    "(a_CNTP60-a_CNTD30)/a_IMXD30",
    "a_MA10*a_WVMA10",
    "(a_KMID-a_BETA10)/high",
    "a_QTLU60/dmean(a_QTLU60)"
   ],
   "promo_gain_over_root": 0.002065614969716951
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "rank(a_IMAX5)",
    "a_STD30-a_WVMA5",
    "zscore(a_IMIN10)",
    "where(a_IMIN5>dmean(a_IMIN5),a_WVMA20,0)",
    "a_KSFT2/dmean(a_KSFT2)",
    "zscore(turnover_ratio)",
    "total_mv",
    "(a_CNTP60-a_CNTD30)/a_IMXD30",
    "a_MA10*a_WVMA10",
    "(a_KMID-a_BETA10)/high",
    "a_QTLU60/dmean(a_QTLU60)"
   ],
   "promo_gain_over_root": 0.002065614969716951
  }
 }
}
round 1: 8 returned, 5 valid, best search gain +0.00411 (z +4.5), head size 3, spend 0.000 USD
round 2: 8 returned, 7 valid, best search gain +0.00105 (z +1.9), head size 5, spend 0.000 USD
round 3: 8 returned, 6 valid, best search gain +0.00016 (z +0.7), head size 6, spend 0.000 USD
round 4: 8 returned, 6 valid, best search gain +0.00034 (z +1.4), head size 8, spend 0.000 USD
round 5: 8 returned, 5 valid, best search gain +0.00106 (z +1.2), head size 11, spend 0.000 USD
round 6: 8 returned, 8 valid, best search gain +0.00165 (z +1.5), head size 14, spend 0.000 USD
{
 "root": "R1",
 "proposer": "random",
 "run_id": 9,
 "rounds": 6,
 "returned": 48,
 "valid": 37,
 "rejected": {
  "feature is identical to an existing base column": 7,
  "feature is missing on more than 95% of the training events": 2,
  "feature is constant on the training events": 2
 },
 "head": [
  "zscore(float_mv)",
  "a_WVMA20/a_RANK5",
  "(a_SUMD30-a_KLEN)/a_BETA5",
  "a_SUMP60/dmean(a_SUMP60)",
  "where(a_CNTP30>dmean(a_CNTP30),last_secs,0)",
  "rank(a_CORR20)",
  "rank(a_KMID)",
  "(a_VSUMD30-a_CORR30)/a_SUMN20",
  "a_CNTP10/dmean(a_CNTP10)",
  "mkt_z_prev/float_mv",
  "where(a_OPEN0>dmean(a_OPEN0),a_VSUMP10,0)",
  "up_limit",
  "a_RSQR20*a_SUMN60",
  "zscore(a_QTLD5)"
 ],
 "spend_usd": 0.0,
 "seconds": 647.0742332935333,
 "sigma0": 0.000282174117666461,
 "deployed": {
  "F": {
   "features": [
    "zscore(float_mv)",
    "a_WVMA20/a_RANK5",
    "(a_SUMD30-a_KLEN)/a_BETA5",
    "a_SUMP60/dmean(a_SUMP60)",
    "where(a_CNTP30>dmean(a_CNTP30),last_secs,0)",
    "rank(a_CORR20)",
    "rank(a_KMID)",
    "(a_VSUMD30-a_CORR30)/a_SUMN20"
   ],
   "promo_gain_over_root": 0.00314359688858078
  },
  "naive": {
   "features": [
    "zscore(float_mv)",
    "a_WVMA20/a_RANK5",
    "(a_SUMD30-a_KLEN)/a_BETA5",
    "a_SUMP60/dmean(a_SUMP60)",
    "where(a_CNTP30>dmean(a_CNTP30),last_secs,0)",
    "rank(a_CORR20)",
    "rank(a_KMID)",
    "(a_VSUMD30-a_CORR30)/a_SUMN20",
    "a_CNTP10/dmean(a_CNTP10)",
    "mkt_z_prev/float_mv",
    "where(a_OPEN0>dmean(a_OPEN0),a_VSUMP10,0)",
    "up_limit",
    "a_RSQR20*a_SUMN60",
    "zscore(a_QTLD5)"
   ],
   "promo_gain_over_root": 0.0038980915690025176
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "zscore(float_mv)",
    "a_WVMA20/a_RANK5",
    "(a_SUMD30-a_KLEN)/a_BETA5",
    "a_SUMP60/dmean(a_SUMP60)",
    "where(a_CNTP30>dmean(a_CNTP30),last_secs,0)",
    "rank(a_CORR20)",
    "rank(a_KMID)",
    "(a_VSUMD30-a_CORR30)/a_SUMN20",
    "a_CNTP10/dmean(a_CNTP10)",
    "mkt_z_prev/float_mv",
    "where(a_OPEN0>dmean(a_OPEN0),a_VSUMP10,0)",
    "up_limit",
    "a_RSQR20*a_SUMN60",
    "zscore(a_QTLD5)"
   ],
   "promo_gain_over_root": 0.0038980915690025176
  }
 }
}
Traceback (most recent call last):
  File "/tmp/recap_stage_B_808561d/experiments/limitup_loop/run_loop.py", line 129, in <module>
    main()
  File "/tmp/recap_stage_B_808561d/experiments/limitup_loop/run_loop.py", line 44, in main
    os.makedirs(args.out, exist_ok=False)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/os.py", line 225, in makedirs
    mkdir(name, mode)
FileExistsError: [Errno 17] File exists: '/workspace/public/paper3/limitup_pilot/loop_B_001/loop_R1_llm_0'

```
