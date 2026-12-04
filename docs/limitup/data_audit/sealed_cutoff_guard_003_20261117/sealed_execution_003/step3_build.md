# step3_build: 原始终端输出

退出码 `1`。

## stdout

```text
{
 "end": "20261116",
 "new_raw_files": {
  "daily": 209,
  "stk_limit": 209,
  "limit_list_d": 209,
  "stock_st": 11
 },
 "rows": 140415,
 "development_rows": 120488,
 "development_rows_new_on_last_days": 77,
 "rows_2026": 19850,
 "days_2026": 208,
 "last_day": "20261116",
 "development_identical_to_frozen": false,
 "alias_conflict_rule": "current",
 "alias_conflicts_resolved": {
  "stk_limit": 32
 },
 "problems": [
  "77 development rows before the frozen table's last day are not in the frozen table",
  "column differs on development rows: industry",
  "column differs on development rows: last_time"
 ],
 "sha256": "4befd1e22508abf703279d396f05160ff7402f23f5cecf040e728433dc78f25e"
}

```

## stderr

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: divide by zero encountered in log1p
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:46: RuntimeWarning: divide by zero encountered in divide
  f["KMID"], f["KLEN"], f["KMID2"] = (c - o) / o, (h - l) / o, (c - o) / hl
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:46: RuntimeWarning: invalid value encountered in divide
  f["KMID"], f["KLEN"], f["KMID2"] = (c - o) / o, (h - l) / o, (c - o) / hl
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:47: RuntimeWarning: divide by zero encountered in divide
  f["KUP"], f["KUP2"] = (h - np.maximum(o, c)) / o, (h - np.maximum(o, c)) / hl
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:48: RuntimeWarning: invalid value encountered in divide
  f["KLOW"], f["KLOW2"] = (np.minimum(o, c) - l) / o, (np.minimum(o, c) - l) / hl
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:49: RuntimeWarning: divide by zero encountered in divide
  f["KSFT"], f["KSFT2"] = (2 * c - h - l) / o, (2 * c - h - l) / hl
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:35: RuntimeWarning: invalid value encountered in subtract
  b = b - b.mean(axis=1, keepdims=True)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:123: RuntimeWarning: invalid value encountered in divide
  k = adj_close / close
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:128: RuntimeWarning: invalid value encountered in divide
  vwap * k, vol / k)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:47: RuntimeWarning: invalid value encountered in divide
  f["KUP"], f["KUP2"] = (h - np.maximum(o, c)) / o, (h - np.maximum(o, c)) / hl
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:49: RuntimeWarning: invalid value encountered in divide
  f["KSFT"], f["KSFT2"] = (2 * c - h - l) / o, (2 * c - h - l) / hl
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:50: RuntimeWarning: invalid value encountered in divide
  f["OPEN0"], f["HIGH0"], f["LOW0"], f["VWAP0"] = o / c, h / c, l / c, vwap / c
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:55: RuntimeWarning: invalid value encountered in divide
  ret = c / pc
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:71: RuntimeWarning: divide by zero encountered in divide
  f["ROC%d" % d] = np.r_[np.full(d, np.nan), c[:-d]] / c if T > d else np.full(T, np.nan)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:71: RuntimeWarning: invalid value encountered in divide
  f["ROC%d" % d] = np.r_[np.full(d, np.nan), c[:-d]] / c if T > d else np.full(T, np.nan)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:72: RuntimeWarning: divide by zero encountered in divide
  f["MA%d" % d] = P(cw.mean(axis=1) / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:72: RuntimeWarning: invalid value encountered in divide
  f["MA%d" % d] = P(cw.mean(axis=1) / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:73: RuntimeWarning: divide by zero encountered in divide
  f["STD%d" % d] = P(cw.std(axis=1, ddof=1) / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:73: RuntimeWarning: invalid value encountered in divide
  f["STD%d" % d] = P(cw.std(axis=1, ddof=1) / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:81: RuntimeWarning: divide by zero encountered in divide
  f["BETA%d" % d] = P(slope / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:81: RuntimeWarning: invalid value encountered in divide
  f["BETA%d" % d] = P(slope / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:84: RuntimeWarning: divide by zero encountered in divide
  f["RESI%d" % d] = P((cw[:, -1] - fit[:, -1]) / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:84: RuntimeWarning: invalid value encountered in divide
  f["RESI%d" % d] = P((cw[:, -1] - fit[:, -1]) / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:86: RuntimeWarning: invalid value encountered in divide
  f["MAX%d" % d], f["MIN%d" % d] = P(hi / cur), P(lo / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:87: RuntimeWarning: divide by zero encountered in divide
  f["QTLU%d" % d] = P(np.quantile(cw, 0.8, axis=1) / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:87: RuntimeWarning: invalid value encountered in divide
  f["QTLU%d" % d] = P(np.quantile(cw, 0.8, axis=1) / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:88: RuntimeWarning: divide by zero encountered in divide
  f["QTLD%d" % d] = P(np.quantile(cw, 0.2, axis=1) / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:88: RuntimeWarning: invalid value encountered in divide
  f["QTLD%d" % d] = P(np.quantile(cw, 0.2, axis=1) / cur)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:128: RuntimeWarning: divide by zero encountered in divide
  vwap * k, vol / k)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:54: RuntimeWarning: invalid value encountered in subtract
  dc, dv = c - pc, v - pv
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:101: RuntimeWarning: invalid value encountered in divide
  f["VMA%d" % d] = P(vw.mean(axis=1) / (v[d - 1:] + EPS))
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/numpy/core/_methods.py:233: RuntimeWarning: invalid value encountered in subtract
  x = asanyarray(arr - arrmean)
/tmp/recap_sealed_2830147/experiments/limitup_pilot/alpha158.py:48: RuntimeWarning: divide by zero encountered in divide
  f["KLOW"], f["KLOW2"] = (np.minimum(o, c) - l) / o, (np.minimum(o, c) - l) / hl
development rows are not identical to the frozen table: do not run the sealed evaluation

```
