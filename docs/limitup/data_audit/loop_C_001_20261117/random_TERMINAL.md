# 阶段 C random 完整终端输出

```text
loop: expression language, input whitelist and rules OK
round 1: 8 returned, 8 valid, best search gain +0.00039 (z +1.8), head size 1, spend 0.000 USD
round 2: 8 returned, 5 valid, best search gain -0.00009 (z -0.2), head size 1, spend 0.000 USD
round 3: 8 returned, 5 valid, best search gain -0.00003 (z -0.2), head size 1, spend 0.000 USD
round 4: 8 returned, 4 valid, best search gain +0.00108 (z +1.8), head size 3, spend 0.000 USD
round 5: 8 returned, 6 valid, best search gain +0.00012 (z +0.6), head size 6, spend 0.000 USD
round 6: 8 returned, 6 valid, best search gain +0.00019 (z +0.5), head size 8, spend 0.000 USD
{
 "root": "R2",
 "proposer": "random",
 "run_id": 0,
 "rounds": 6,
 "returned": 48,
 "valid": 34,
 "rejected": {
  "feature is identical to an existing base column": 12,
  "feature is missing on more than 95% of the training events": 2
 },
 "head": [
  "rank(a_CNTP30)",
  "a_IMAX10/a_WVMA30",
  "rank(close)",
  "a_VSUMD20*a_QTLU30",
  "where(a_SUMN5>dmean(a_SUMN5),a_VSUMN5,0)",
  "zscore(a_SUMN10)",
  "mkt_break_prev*a_CNTD30",
  "rank(fd_to_amount)-rank(a_VSUMN30)"
 ],
 "spend_usd": 0.0,
 "seconds": 1490.4864003658295,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "rank(a_CNTP30)",
    "a_IMAX10/a_WVMA30",
    "rank(close)",
    "a_VSUMD20*a_QTLU30",
    "where(a_SUMN5>dmean(a_SUMN5),a_VSUMN5,0)",
    "zscore(a_SUMN10)",
    "mkt_break_prev*a_CNTD30",
    "rank(fd_to_amount)-rank(a_VSUMN30)"
   ],
   "promo_gain_over_root": 0.0017351218049128552
  },
  "ttest": {
   "features": [
    "rank(a_CNTP30)",
    "a_IMAX10/a_WVMA30",
    "rank(close)"
   ],
   "promo_gain_over_root": 0.0010641366491466343
  },
  "sign": {
   "features": [
    "rank(a_CNTP30)",
    "a_IMAX10/a_WVMA30",
    "rank(close)",
    "a_VSUMD20*a_QTLU30",
    "where(a_SUMN5>dmean(a_SUMN5),a_VSUMN5,0)",
    "zscore(a_SUMN10)"
   ],
   "promo_gain_over_root": 0.0008453629493315431
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.00164 (z +2.4), head size 2, spend 0.000 USD
round 2: 8 returned, 8 valid, best search gain -0.00006 (z -0.3), head size 2, spend 0.000 USD
round 3: 8 returned, 5 valid, best search gain +0.00003 (z +0.1), head size 4, spend 0.000 USD
round 4: 8 returned, 7 valid, best search gain +0.00006 (z +0.3), head size 6, spend 0.000 USD
round 5: 8 returned, 6 valid, best search gain +0.00002 (z +0.1), head size 7, spend 0.000 USD
round 6: 8 returned, 7 valid, best search gain +0.00014 (z +0.7), head size 10, spend 0.000 USD
{
 "root": "R2",
 "proposer": "random",
 "run_id": 1,
 "rounds": 6,
 "returned": 48,
 "valid": 40,
 "rejected": {
  "feature is missing on more than 95% of the training events": 1,
  "feature is identical to an existing base column": 7
 },
 "head": [
  "pre_close/dmean(pre_close)",
  "a_SUMD20/dmean(a_SUMD20)",
  "a_MIN10-a_BETA60",
  "a_KLEN-mkt_break",
  "where(a_VSUMN20>dmean(a_VSUMN20),a_ROC60,0)",
  "rank(a_MAX60)",
  "(a_ROC20-up_limit)/a_QTLD20",
  "zscore(a_VSUMP20)",
  "zscore(a_CORR5)",
  "rank(a_QTLU60)"
 ],
 "spend_usd": 0.0,
 "seconds": 1161.0954110622406,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "pre_close/dmean(pre_close)",
    "a_SUMD20/dmean(a_SUMD20)",
    "a_MIN10-a_BETA60",
    "a_KLEN-mkt_break"
   ],
   "promo_gain_over_root": 0.0018863874658399042
  },
  "ttest": {
   "features": [
    "pre_close/dmean(pre_close)",
    "a_SUMD20/dmean(a_SUMD20)"
   ],
   "promo_gain_over_root": 0.0017333324399529915
  },
  "sign": {
   "features": [
    "pre_close/dmean(pre_close)",
    "a_SUMD20/dmean(a_SUMD20)",
    "a_MIN10-a_BETA60",
    "a_KLEN-mkt_break"
   ],
   "promo_gain_over_root": 0.0018863874658399042
  }
 }
}
round 1: 8 returned, 6 valid, best search gain +0.00031 (z +1.7), head size 2, spend 0.000 USD
round 2: 8 returned, 7 valid, best search gain +0.00056 (z +1.8), head size 3, spend 0.000 USD
round 3: 8 returned, 8 valid, best search gain +0.00041 (z +1.7), head size 5, spend 0.000 USD
round 4: 8 returned, 4 valid, best search gain +0.00005 (z +0.2), head size 6, spend 0.000 USD
round 5: 8 returned, 7 valid, best search gain +0.00001 (z +0.1), head size 8, spend 0.000 USD
round 6: 8 returned, 8 valid, best search gain +0.00056 (z +1.3), head size 11, spend 0.000 USD
{
 "root": "R2",
 "proposer": "random",
 "run_id": 2,
 "rounds": 6,
 "returned": 48,
 "valid": 40,
 "rejected": {
  "feature is identical to an existing base column": 5,
  "feature is constant on the training events": 1,
  "feature is missing on more than 95% of the training events": 2
 },
 "head": [
  "zscore(a_RESI20)",
  "zscore(a_VMA10)",
  "(a_CNTN30-limit_times)/a_RESI5",
  "vol/dmean(vol)",
  "where(last_secs>dmean(last_secs),a_QTLD60,0)",
  "a_CORR5/dmean(a_CORR5)",
  "where(a_RANK10>dmean(a_RANK10),a_WVMA60,0)",
  "a_WVMA60-a_KSFT2",
  "rank(open)",
  "a_MA60-log_float_cap",
  "(a_STD30-a_MA20)/a_IMXD20"
 ],
 "spend_usd": 0.0,
 "seconds": 827.0607755184174,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "zscore(a_RESI20)",
    "zscore(a_VMA10)",
    "(a_CNTN30-limit_times)/a_RESI5",
    "vol/dmean(vol)",
    "where(last_secs>dmean(last_secs),a_QTLD60,0)",
    "a_CORR5/dmean(a_CORR5)",
    "where(a_RANK10>dmean(a_RANK10),a_WVMA60,0)",
    "a_WVMA60-a_KSFT2",
    "rank(open)",
    "a_MA60-log_float_cap",
    "(a_STD30-a_MA20)/a_IMXD20"
   ],
   "promo_gain_over_root": 0.0009826694636516818
  },
  "ttest": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "sign": {
   "features": [
    "zscore(a_RESI20)",
    "zscore(a_VMA10)",
    "(a_CNTN30-limit_times)/a_RESI5",
    "vol/dmean(vol)",
    "where(last_secs>dmean(last_secs),a_QTLD60,0)",
    "a_CORR5/dmean(a_CORR5)",
    "where(a_RANK10>dmean(a_RANK10),a_WVMA60,0)",
    "a_WVMA60-a_KSFT2",
    "rank(open)",
    "a_MA60-log_float_cap",
    "(a_STD30-a_MA20)/a_IMXD20"
   ],
   "promo_gain_over_root": 0.0009826694636516818
  }
 }
}
round 1: 8 returned, 7 valid, best search gain +0.00038 (z +1.8), head size 1, spend 0.000 USD
round 2: 8 returned, 5 valid, best search gain +0.00117 (z +1.4), head size 4, spend 0.000 USD
round 3: 8 returned, 4 valid, best search gain +0.00065 (z +1.4), head size 7, spend 0.000 USD
round 4: 8 returned, 6 valid, best search gain -0.00001 (z -0.0), head size 7, spend 0.000 USD
round 5: 8 returned, 5 valid, best search gain +0.00005 (z +0.2), head size 9, spend 0.000 USD
round 6: 8 returned, 6 valid, best search gain +0.00034 (z +0.8), head size 12, spend 0.000 USD
{
 "root": "R2",
 "proposer": "random",
 "run_id": 3,
 "rounds": 6,
 "returned": 48,
 "valid": 33,
 "rejected": {
  "feature is constant on the training events": 2,
  "feature is identical to an existing base column": 12,
  "feature is missing on more than 95% of the training events": 1
 },
 "head": [
  "a_MA60*a_VSTD30",
  "rank(a_SUMN30)",
  "prev_streak/dmean(prev_streak)",
  "high-a_MA30",
  "rank(amount)-rank(mkt_break)",
  "rank(a_VSTD20)",
  "a_VSUMD30*a_KMID",
  "mkt_u_prev-a_CNTP30",
  "(a_VSTD5-a_ROC10)/a_RESI10",
  "rank(limit_times)",
  "(a_CNTD60-a_QTLD30)/mkt_z",
  "where(high>dmean(high),pre_close,0)"
 ],
 "spend_usd": 0.0,
 "seconds": 687.7111656665802,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "a_MA60*a_VSTD30",
    "rank(a_SUMN30)",
    "prev_streak/dmean(prev_streak)",
    "high-a_MA30",
    "rank(amount)-rank(mkt_break)",
    "rank(a_VSTD20)",
    "a_VSUMD30*a_KMID",
    "mkt_u_prev-a_CNTP30",
    "(a_VSTD5-a_ROC10)/a_RESI10"
   ],
   "promo_gain_over_root": 0.002417715493546009
  },
  "ttest": {
   "features": [
    "a_MA60*a_VSTD30",
    "rank(a_SUMN30)",
    "prev_streak/dmean(prev_streak)",
    "high-a_MA30",
    "rank(amount)-rank(mkt_break)",
    "rank(a_VSTD20)",
    "a_VSUMD30*a_KMID",
    "mkt_u_prev-a_CNTP30",
    "(a_VSTD5-a_ROC10)/a_RESI10"
   ],
   "promo_gain_over_root": 0.002417715493546009
  },
  "sign": {
   "features": [
    "a_MA60*a_VSTD30",
    "rank(a_SUMN30)",
    "prev_streak/dmean(prev_streak)",
    "high-a_MA30",
    "rank(amount)-rank(mkt_break)",
    "rank(a_VSTD20)",
    "a_VSUMD30*a_KMID",
    "mkt_u_prev-a_CNTP30",
    "(a_VSTD5-a_ROC10)/a_RESI10",
    "rank(limit_times)",
    "(a_CNTD60-a_QTLD30)/mkt_z",
    "where(high>dmean(high),pre_close,0)"
   ],
   "promo_gain_over_root": 0.001956163367836645
  }
 }
}
round 1: 8 returned, 5 valid, best search gain +0.00027 (z +1.4), head size 2, spend 0.000 USD
round 2: 8 returned, 6 valid, best search gain +0.00136 (z +1.9), head size 3, spend 0.000 USD
round 3: 8 returned, 7 valid, best search gain +0.00018 (z +1.0), head size 4, spend 0.000 USD
round 4: 8 returned, 7 valid, best search gain -0.00016 (z -0.7), head size 4, spend 0.000 USD
round 5: 8 returned, 7 valid, best search gain -0.00015 (z -1.0), head size 4, spend 0.000 USD
round 6: 8 returned, 7 valid, best search gain +0.00012 (z +0.7), head size 7, spend 0.000 USD
{
 "root": "R2",
 "proposer": "random",
 "run_id": 4,
 "rounds": 6,
 "returned": 48,
 "valid": 39,
 "rejected": {
  "feature is identical to an existing base column": 9
 },
 "head": [
  "zscore(a_STD60)",
  "rank(vol20)",
  "pre_close/dmean(pre_close)",
  "rank(a_CNTD30)",
  "rank(a_IMAX5)-rank(a_MIN20)",
  "a_CNTD20*a_CNTD10",
  "where(a_IMIN30>dmean(a_IMIN30),a_VSUMD30,0)"
 ],
 "spend_usd": 0.0,
 "seconds": 721.8176844120026,
 "sigma0": 0.000776220679044542,
 "deployed": {
  "F": {
   "features": [],
   "promo_gain_over_root": 0.0
  },
  "naive": {
   "features": [
    "zscore(a_STD60)",
    "rank(vol20)",
    "pre_close/dmean(pre_close)",
    "rank(a_CNTD30)",
    "rank(a_IMAX5)-rank(a_MIN20)",
    "a_CNTD20*a_CNTD10",
    "where(a_IMIN30>dmean(a_IMIN30),a_VSUMD30,0)"
   ],
   "promo_gain_over_root": 0.0017480448252820112
  },
  "ttest": {
   "features": [
    "zscore(a_STD60)",
    "rank(vol20)",
    "pre_close/dmean(pre_close)"
   ],
   "promo_gain_over_root": 0.0013266745950173094
  },
  "sign": {
   "features": [
    "zscore(a_STD60)",
    "rank(vol20)",
    "pre_close/dmean(pre_close)"
   ],
   "promo_gain_over_root": 0.0013266745950173094
  }
 }
}
Traceback (most recent call last):
  File "/tmp/recap_stage_C_6eabeca/experiments/limitup_loop/run_loop.py", line 129, in <module>
    main()
  File "/tmp/recap_stage_C_6eabeca/experiments/limitup_loop/run_loop.py", line 44, in main
    os.makedirs(args.out, exist_ok=False)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/os.py", line 225, in makedirs
    mkdir(name, mode)
FileExistsError: [Errno 17] File exists: '/workspace/public/paper3/limitup_pilot/loop_C_001/loop_R2_random_5'

```
