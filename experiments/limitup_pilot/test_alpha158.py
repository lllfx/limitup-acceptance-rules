"""Checks alpha158.py operators against slow pandas / numpy references on a random series.

Usage: python test_alpha158.py
"""
import numpy as np
import pandas as pd

from alpha158 import NAMES, adjusted_bars, alpha158

rng = np.random.default_rng(1)
T = 200
c = 10 * np.exp(np.cumsum(rng.normal(0, 0.02, T)))
o = c * (1 + rng.normal(0, 0.005, T))
h = np.maximum(o, c) * (1 + rng.uniform(0, 0.01, T))
l = np.minimum(o, c) * (1 - rng.uniform(0, 0.01, T))
v = rng.lognormal(10, 0.5, T)
vw = (o + c) / 2
F = pd.DataFrame(alpha158(o, h, l, c, vw, v), columns=NAMES)
assert F.shape == (T, 158) and len(set(NAMES)) == 158
C, H, L, V = (pd.Series(x) for x in (c, h, l, v))


def close(name, ref, tol=2e-4):
    a, b = F[name].to_numpy(float), np.asarray(ref, float)
    ok = np.isfinite(b)
    assert np.isnan(a[~ok]).all(), name + ": NaN pattern differs"
    err = np.max(np.abs(a[ok] - b[ok]) / (1 + np.abs(b[ok])))
    assert err < tol, "%s: max relative error %.2e" % (name, err)


for d in (5, 20, 60):
    r = C.rolling(d)
    close("ROC%d" % d, C.shift(d) / C)
    close("MA%d" % d, r.mean() / C)
    close("STD%d" % d, r.std() / C)
    x = np.arange(1, d + 1)
    fit = [np.polyfit(x, c[i - d + 1:i + 1], 1) if i >= d - 1 else (np.nan, np.nan) for i in range(T)]
    slope = np.array([f[0] for f in fit])
    icpt = np.array([f[1] for f in fit])
    close("BETA%d" % d, slope / c)
    close("RESI%d" % d, (c - (icpt + slope * d)) / c)
    close("RSQR%d" % d, [np.corrcoef(x, c[i - d + 1:i + 1])[0, 1] ** 2 if i >= d - 1 else np.nan for i in range(T)])
    close("MAX%d" % d, H.rolling(d).max() / C)
    close("MIN%d" % d, L.rolling(d).min() / C)
    close("QTLU%d" % d, r.quantile(0.8) / C)
    close("QTLD%d" % d, r.quantile(0.2) / C)
    close("RANK%d" % d, r.apply(lambda w: (w < w[-1]).sum() / len(w) + ((w == w[-1]).sum() + 1) / 2 / len(w), raw=True))
    close("RSV%d" % d, (C - L.rolling(d).min()) / (H.rolling(d).max() - L.rolling(d).min() + 1e-12))
    close("IMAX%d" % d, H.rolling(d).apply(lambda w: w.argmax() + 1, raw=True) / d)
    close("IMIN%d" % d, L.rolling(d).apply(lambda w: w.argmin() + 1, raw=True) / d)
    close("CORR%d" % d, C.rolling(d).corr(np.log(V + 1)))
    close("CORD%d" % d, (C / C.shift(1)).rolling(d).corr(np.log(V / V.shift(1) + 1)))
    close("CNTP%d" % d, (C > C.shift(1)).astype(float).where(C.shift(1).notna()).rolling(d).mean())
    dc = C - C.shift(1)
    close("SUMP%d" % d, dc.clip(lower=0).rolling(d).sum() / (dc.abs().rolling(d).sum() + 1e-12))
    close("VMA%d" % d, V.rolling(d).mean() / (V + 1e-12))
    close("VSTD%d" % d, V.rolling(d).std() / (V + 1e-12))
    w = (C / C.shift(1) - 1).abs() * V
    close("WVMA%d" % d, w.rolling(d).std() / (w.rolling(d).mean() + 1e-12))
    dv = V - V.shift(1)
    close("VSUMD%d" % d, (dv.clip(lower=0).rolling(d).sum() - (-dv).clip(lower=0).rolling(d).sum())
          / (dv.abs().rolling(d).sum() + 1e-12))
close("KMID", (c - o) / o)
close("KSFT2", (2 * c - h - l) / (h - l + 1e-12))
close("VWAP0", vw / c)

# causality: a row must not change when later bars are removed
cut = 150
G = alpha158(o[:cut], h[:cut], l[:cut], c[:cut], vw[:cut], v[:cut])
a, b = F.to_numpy()[:cut], G
assert np.array_equal(np.isnan(a), np.isnan(b)) and np.nanmax(np.abs(a - b)) == 0, "feature rows depend on later bars"

# adjustment: a 2-for-1 split on day 100 must leave every feature unchanged
k = np.where(np.arange(T) >= 100, 0.5, 1.0)
pre = np.r_[c[0], c[:-1]]
raw = dict(open_=o * k, high=h * k, low=l * k, close=c * k, pre_close=pre * np.where(np.arange(T) == 100, 0.5, k),
           vol=v / k / 100, amount=vw * k * (v / k) / 1000)
S = alpha158(*adjusted_bars(**raw))
R = alpha158(*adjusted_bars(open_=o, high=h, low=l, close=c, pre_close=pre, vol=v / 100, amount=vw * v / 1000))
m = np.isfinite(R)
assert np.array_equal(m, np.isfinite(S)) and np.max(np.abs(S[m] - R[m]) / (1 + np.abs(R[m]))) < 2e-4, "split not neutral"
print("alpha158: operators, causality and split adjustment OK")
