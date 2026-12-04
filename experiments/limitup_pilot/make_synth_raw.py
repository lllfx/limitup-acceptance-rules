"""Synthetic raw tables for a smoke test of limitup_pilot.py (not market data).

Planted: early first seals and a persistent market mood make boards hold (the seal task should recover the
seal_time group with a large z and the market group weakly).  Next-day opens are pure noise, so every hold-task
comparison is a null and should stay within a few standard errors of zero.

For label contract v2 the tables also contain: a security listed under two codes with identical daily and
limit-price rows (300114.SZ / 302132.SZ, the supplier list using the old code), one Beijing code, one stock that
is ST all along, supplier-Z boards that close back at the limit price (2% of broken boards), and price touches
with no supplier record (5% of broken boards are dropped from the supplier list).

Usage: python make_synth_raw.py OUT_DIR
"""
import gzip
import os
import sys

import numpy as np
import pandas as pd

out, rng = sys.argv[1], np.random.default_rng(0)
days = pd.bdate_range("2020-01-02", "2025-12-31").strftime("%Y%m%d")
N = 400
codes = np.array(["%06d.%s" % (600000 + i, "SH") if i % 3 else "%06d.SZ" % (300000 + i) for i in range(N)])
codes[114 // 3 * 3] = "300114.SZ" if codes[114 // 3 * 3].endswith("SZ") else codes[114 // 3 * 3]
codes[1] = "830001.BJ"
ST_CODE = codes[2]
for name in ("daily", "stk_limit", "limit_list_d", "stock_st"):
    os.makedirs(os.path.join(out, name), exist_ok=True)
close = np.full(N, 10.0)
st_rows = {}
mood = 0.0
for d in days:
    mood = 0.9 * mood + rng.normal() * 0.3
    pre = close.copy()
    lim = 0.2 * (np.char.startswith(codes, "3")) + 0.1 * (~np.char.startswith(codes, "3"))
    up = np.round(pre * (1 + lim), 2)
    touch = rng.random(N) < 0.04 + 0.02 * np.tanh(mood)
    first = rng.integers(0, 14400, N)                              # seconds after 09:30
    p_seal = 1 / (1 + np.exp(-(1.2 - first / 6000 + 0.8 * mood)))  # early seals and good markets hold
    sealed = touch & (rng.random(N) < p_seal)
    back = touch & ~sealed & (rng.random(N) < 0.02)       # supplier says broken, but the close is the limit price
    r = rng.normal(0, 0.02, N)
    r = np.where(sealed, lim, np.where(touch, lim - rng.uniform(0.01, 0.08, N), np.clip(r, -lim, lim * 0.9)))
    close = np.where(sealed | back, up, np.minimum(np.round(pre * (1 + r), 2), up - 0.01))
    opn = np.round(pre * (1 + rng.normal(0, 0.005, N)), 2)
    amt = rng.lognormal(11, 1, N)
    opn = np.minimum(opn, up)
    daily = pd.DataFrame({"ts_code": codes, "trade_date": d, "open": opn,
                          "high": np.where(touch, up, np.minimum(np.maximum(opn, close) * 1.002, up - 0.01)),
                          "low": np.minimum(opn, close) * 0.998, "close": close, "pre_close": pre,
                          "vol": amt * 10 / close, "amount": amt})
    limits = pd.DataFrame({"ts_code": codes, "trade_date": d, "up_limit": up})
    twin = lambda df: pd.concat([df, df[df["ts_code"] == "300114.SZ"].assign(ts_code="302132.SZ")])
    with gzip.open(os.path.join(out, "daily", d + ".csv.gz"), "wt") as f:
        twin(daily).to_csv(f, index=False)
    with gzip.open(os.path.join(out, "stk_limit", d + ".csv.gz"), "wt") as f:
        twin(limits).to_csv(f, index=False)
    st_rows.setdefault(d[:6], []).append(d)
    idx = np.flatnonzero(touch & ~(touch & ~sealed & ~back & (rng.random(N) < 0.05)))
    fd = rng.lognormal(17, 1, len(idx)) * np.where(sealed[idx], 1.0, 0.0)
    ll = pd.DataFrame({"trade_date": d, "ts_code": codes[idx], "close": close[idx],
                       "amount": daily["amount"].to_numpy()[idx] * 1000, "float_mv": close[idx] * 2e8,
                       "turnover_ratio": rng.uniform(1, 30, len(idx)), "fd_amount": fd,
                       "first_time": ["%02d%02d%02d" % (9 + (1800 + s) // 3600, (1800 + s) % 3600 // 60, s % 60) for s in first[idx]],
                       "last_time": "145500", "open_times": rng.poisson(1.0, len(idx)),
                       "limit": np.where(sealed[idx], "U", "Z"), "name": "S" + pd.Series(codes[idx]).str[:6]})
    with gzip.open(os.path.join(out, "limit_list_d", d + ".csv.gz"), "wt") as f:
        ll.to_csv(f, index=False)
for month, ds in st_rows.items():
    with gzip.open(os.path.join(out, "stock_st", month + ".csv.gz"), "wt") as f:
        pd.DataFrame({"ts_code": ST_CODE, "trade_date": ds}).to_csv(f, index=False)
print("wrote", len(days), "days to", out)
