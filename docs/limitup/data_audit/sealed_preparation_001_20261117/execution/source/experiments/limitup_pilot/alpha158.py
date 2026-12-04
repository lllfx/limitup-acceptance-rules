"""Alpha158 from daily bars, without Qlib (formulas of qlib.contrib.data.handler.Alpha158DL).

Input per stock, in trading-day order: open, high, low, close, vwap, volume, already adjusted for corporate
actions.  Output: (T, 158) float32, row t using bars up to and including t.

Differences from Qlib, stated because values near the start of a series will not match:
  * rolling windows are strict (the first d-1 rows of a d-day window are NaN; Qlib uses min_periods=1);
  * a stock's series contains only the days it traded (suspended days are absent, not NaN).
Not checked value by value against Qlib; test_alpha158.py checks the operators against pandas references.
"""
from __future__ import annotations

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv

WINDOWS = (5, 10, 20, 30, 60)
OPS = ("ROC", "MA", "STD", "BETA", "RSQR", "RESI", "MAX", "MIN", "QTLU", "QTLD", "RANK", "RSV", "IMAX", "IMIN",
       "IMXD", "CORR", "CORD", "CNTP", "CNTN", "CNTD", "SUMP", "SUMN", "SUMD", "VMA", "VSTD", "WVMA", "VSUMP",
       "VSUMN", "VSUMD")
NAMES = (["KMID", "KLEN", "KMID2", "KUP", "KUP2", "KLOW", "KLOW2", "KSFT", "KSFT2", "OPEN0", "HIGH0", "LOW0", "VWAP0"]
         + ["%s%d" % (op, d) for op in OPS for d in WINDOWS])
EPS = 1e-12


def _pad(x, d, T):
    """Values for windows ending at rows d-1..T-1 -> length-T array with NaN before."""
    out = np.full(T, np.nan)
    if T >= d:
        out[d - 1:] = x
    return out


def _corr(a, b):
    a = a - a.mean(axis=1, keepdims=True)
    b = b - b.mean(axis=1, keepdims=True)
    den = np.sqrt((a * a).sum(axis=1) * (b * b).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, (a * b).sum(axis=1) / den, np.nan)


def alpha158(o, h, l, c, vwap, v):
    o, h, l, c, vwap, v = (np.asarray(x, dtype=np.float64) for x in (o, h, l, c, vwap, v))
    T = len(c)
    f = {}
    hl = h - l + EPS
    f["KMID"], f["KLEN"], f["KMID2"] = (c - o) / o, (h - l) / o, (c - o) / hl
    f["KUP"], f["KUP2"] = (h - np.maximum(o, c)) / o, (h - np.maximum(o, c)) / hl
    f["KLOW"], f["KLOW2"] = (np.minimum(o, c) - l) / o, (np.minimum(o, c) - l) / hl
    f["KSFT"], f["KSFT2"] = (2 * c - h - l) / o, (2 * c - h - l) / hl
    f["OPEN0"], f["HIGH0"], f["LOW0"], f["VWAP0"] = o / c, h / c, l / c, vwap / c

    pc = np.r_[np.nan, c[:-1]]            # Ref(close, 1)
    pv = np.r_[np.nan, v[:-1]]
    dc, dv = c - pc, v - pv
    ret = c / pc
    with np.errstate(invalid="ignore", divide="ignore"):
        lv, lvr = np.log(v + 1), np.log(v / pv + 1)
    wv = np.abs(ret - 1) * v
    up, dn = (c > pc).astype(float), (c < pc).astype(float)
    up[0] = dn[0] = np.nan

    for d in WINDOWS:
        if T < d:
            for op in OPS:
                f["%s%d" % (op, d)] = np.full(T, np.nan)
            continue
        W = lambda x: swv(x, d)           # (T-d+1, d), row k = bars k..k+d-1, last column = current bar
        P = lambda x: _pad(x, d, T)
        cw, hw, lw, vw = W(c), W(h), W(l), W(v)
        cur = c[d - 1:]
        f["ROC%d" % d] = np.r_[np.full(d, np.nan), c[:-d]] / c if T > d else np.full(T, np.nan)
        f["MA%d" % d] = P(cw.mean(axis=1) / cur)
        f["STD%d" % d] = P(cw.std(axis=1, ddof=1) / cur)
        x = np.arange(1, d + 1, dtype=float)
        xc = x - x.mean()
        slope = (cw * xc).sum(axis=1) / (xc * xc).sum()
        icpt = cw.mean(axis=1) - slope * x.mean()
        fit = icpt[:, None] + slope[:, None] * x
        ss_res = ((cw - fit) ** 2).sum(axis=1)
        ss_tot = ((cw - cw.mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
        f["BETA%d" % d] = P(slope / cur)
        with np.errstate(invalid="ignore", divide="ignore"):
            f["RSQR%d" % d] = P(np.where(ss_tot > 0, 1 - ss_res / ss_tot, np.nan))
        f["RESI%d" % d] = P((cw[:, -1] - fit[:, -1]) / cur)
        hi, lo = hw.max(axis=1), lw.min(axis=1)
        f["MAX%d" % d], f["MIN%d" % d] = P(hi / cur), P(lo / cur)
        f["QTLU%d" % d] = P(np.quantile(cw, 0.8, axis=1) / cur)
        f["QTLD%d" % d] = P(np.quantile(cw, 0.2, axis=1) / cur)
        less, eq = (cw < cur[:, None]).sum(axis=1), (cw == cur[:, None]).sum(axis=1)
        f["RANK%d" % d] = P((less + (eq + 1) / 2) / d)          # percentile of the current close in the window
        f["RSV%d" % d] = P((cur - lo) / (hi - lo + EPS))
        imax, imin = hw.argmax(axis=1) + 1, lw.argmin(axis=1) + 1
        f["IMAX%d" % d], f["IMIN%d" % d], f["IMXD%d" % d] = P(imax / d), P(imin / d), P((imax - imin) / d)
        f["CORR%d" % d] = P(_corr(cw, W(lv)))
        f["CORD%d" % d] = P(_corr(W(ret), W(lvr)))
        cp, cn = W(up).mean(axis=1), W(dn).mean(axis=1)
        f["CNTP%d" % d], f["CNTN%d" % d], f["CNTD%d" % d] = P(cp), P(cn), P(cp - cn)
        ad = W(np.abs(dc)).sum(axis=1) + EPS
        sp, sn = W(np.maximum(dc, 0)).sum(axis=1) / ad, W(np.maximum(-dc, 0)).sum(axis=1) / ad
        f["SUMP%d" % d], f["SUMN%d" % d], f["SUMD%d" % d] = P(sp), P(sn), P(sp - sn)
        f["VMA%d" % d] = P(vw.mean(axis=1) / (v[d - 1:] + EPS))
        f["VSTD%d" % d] = P(vw.std(axis=1, ddof=1) / (v[d - 1:] + EPS))
        ww = W(wv)
        f["WVMA%d" % d] = P(ww.std(axis=1, ddof=1) / (ww.mean(axis=1) + EPS))
        av = W(np.abs(dv)).sum(axis=1) + EPS
        vp, vn = W(np.maximum(dv, 0)).sum(axis=1) / av, W(np.maximum(-dv, 0)).sum(axis=1) / av
        f["VSUMP%d" % d], f["VSUMN%d" % d], f["VSUMD%d" % d] = P(vp), P(vn), P(vp - vn)

    out = np.column_stack([f[n] for n in NAMES])
    out[~np.isfinite(out)] = np.nan
    return out.astype(np.float32)


def adjusted_bars(open_, high, low, close, pre_close, vol, amount):
    """Adjusted bars from raw tushare daily bars of one stock (trading-day order).

    close / pre_close is the exchange's ex-rights return, so its cumulative product is an adjusted close; the
    other prices are scaled by the same factor and volume by its inverse.  amount is in thousand yuan and vol in
    lots of 100 shares, so vwap = amount * 10 / vol.
    """
    close, pre_close = np.asarray(close, float), np.asarray(pre_close, float)
    adj_close = np.cumprod(close / pre_close)
    k = adj_close / close
    vol = np.asarray(vol, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        vwap = np.where(vol > 0, np.asarray(amount, float) * 10 / vol, close)
    return (np.asarray(open_, float) * k, np.asarray(high, float) * k, np.asarray(low, float) * k, adj_close,
            vwap * k, vol / k)
