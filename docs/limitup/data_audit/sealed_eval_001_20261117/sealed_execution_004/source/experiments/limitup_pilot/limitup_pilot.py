"""Limit-up event pilot: is there enough signal, relative to noise, for a self-improvement loop to be verifiable?

No agent, no LLM, no training beyond small tabular models. Reads the raw tables already downloaded by
experiments/exp0_timersi_ashare/scripts/download_tushare.py:
  <raw>/limit_list_d/<YYYYMMDD>.csv.gz   limit-up / failed-limit boards (limit = U sealed at close, Z broken, D down)
  <raw>/daily/<YYYYMMDD>.csv.gz          open, high, low, close, pre_close, vol, amount
  <raw>/stk_limit/<YYYYMMDD>.csv.gz      up_limit

Two event tasks, each with a binary and a continuous label:
  seal   event: a stock touches the up-limit on day t (U or Z).  Decision time: its first seal time.
         y_bin  the board is still sealed at the close (U)
         y_ret  payoff of buying at the limit price and selling at the next open
         Features: only what is known at the first seal time (see SEAL_GROUPS).
  hold   event: a stock closes limit-up on day t (U).  Decision time: the close of day t.
         y_bin  it closes limit-up again on day t+1
         y_ret  next-day open over the close of day t
         Features: end-of-day board statistics are allowed (see HOLD_GROUPS).
Both tasks also get the 158 Alpha158 factors as one feature group, computed from the daily bars by alpha158.py
(no Qlib): the seal task reads the stock's previous trading day (a_prev_*), the hold task day t itself (a_*).
Returns use tushare pre_close (the ex-rights reference price), so no adjustment factor is needed.

For each task and each test year Y (train on all earlier events, from --first-train):
  base    logistic / ridge on the two or three most obvious features
  strong  gradient boosting on all features, five seeds
  nulls   strong with another seed (pure retraining noise)
  edits   strong with one feature group removed (edits of realistic size, with a known direction)
Every comparison is a paired, event-weighted daily series over the trading days of the test year; mean,
prewhitened HAC standard error (AR(1), Bartlett 10) and z.  MDE80 = 2.49 x SE is the smallest gain a one-sided
5% test would confirm with 80% probability, under a normal approximation.

Two corrections after pilot_001 (2026-11-13), on by default; --legacy reproduces the frozen pilot_001 behaviour:
  * n_sealed_before counts every board touched earlier that day; pilot_001 counted only events that survived the
    next-day-suspension filter, which used information from day t+1;
  * training events whose label is realised in the test year (the last trading day before it) are dropped.

Label contract (--contract, default v2; v1 reproduces every run made before 2026-11-14 exactly):
  v1  labels and the hold sample follow the supplier's limit_list_d type (U sealed, Z broken).
  v2  after the price-alignment audit (docs/limitup/PRICE_ALIGNMENT_AUDIT_20261114.md):
      * sample: supplier-recorded board events, Shanghai and Shenzhen only, not ST on the day (stock_st), name
        without ST or delisting markers; the supplier's raw type is kept;
      * labels from prices: sealed = close equals the limit price; continued = next trading day's high and close
        both equal that day's limit price, whether or not the supplier lists it;
      * hold sample = events of the sample that closed at the limit price;
      * a security whose code changed (ALIASES) is one security: codes are unified and duplicate rows merged;
      * features, including streaks and market counts from the supplier's list, are unchanged.
      Stock-days that touched the limit by price but have no supplier record stay outside the sample and are
      counted in the output (price_only_by_year).

Discipline: events after --end (default 2025-12-31) are never read.  2026 is reserved for a later one-shot
evaluation outside the coding agents' knowledge.
Usage:
  python limitup_pilot.py --raw /data/paper3/data/raw --out /data/paper3/limitup_pilot/pilot_001
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import os

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from alpha158 import NAMES as A158, adjusted_bars, alpha158

SEEDS = [0, 1, 2, 3, 4]
ALIASES = {"300114.SZ": "302132.SZ"}   # old code -> current code; same listed entity, code changed on 2025-02-17
MARKETS = {"all": None, "szmain": ("000", "001", "002", "003")}   # szmain: Shenzhen main board (10% limit)


def restrict_market(ev, market):
    """Keep the sample of one market segment. Features were built on the whole market before this call."""
    if MARKETS[market] is None:
        return ev
    code = ev["ts_code"]
    board = code.str.endswith(".SZ") & code.str[:3].isin(MARKETS[market])
    # the segment is defined by the 10% limit: up_limit must equal pre_close * 1.1 rounded half up to the cent.
    # This removes listing days under the old 44% rule; low-priced stocks pass because the test is on the price.
    ten = (ev["up_limit"] - np.floor(ev["pre_close"] * 110 + 0.5 + 1e-6) / 100).abs() < 0.005
    keep = board & ten
    CONTRACT_REPORT["market"] = {"name": market, "kept": int(keep.sum()), "dropped_other_board": int((~board).sum()),
                                 "dropped_not_10pct_limit": int((board & ~ten).sum())}
    return ev[keep].reset_index(drop=True)


CONTRACT_REPORT = {}                    # filled by build_events, written into each script's output
HARD_END = "20251231"   # 2026 is reserved; the script refuses to read past this date

# Feature groups.  seal: known at the first seal time.  hold: known at the close.
SEAL_GROUPS = {
    "seal_time": ["first_secs", "n_sealed_before"],
    "streak": ["prev_streak", "prev_touched"],
    "size": ["log_float_cap_prev", "log_amt20", "board20", "board30"],
    "price_history": ["ret5", "ret20", "vol20", "gap_open"],
    "market": ["mkt_u_prev", "mkt_z_prev", "mkt_break_prev"],
    "alpha158": ["a_prev_" + n for n in A158],     # previous trading day of the stock: day t's bar reveals the outcome
}
HOLD_GROUPS = {
    "seal_quality": ["first_secs", "last_secs", "open_times", "fd_to_cap", "fd_to_amount"],
    "streak": ["streak", "prev_touched"],
    "size": ["log_float_cap", "log_amt20", "turnover_ratio", "board20", "board30"],
    "price_history": ["ret5", "ret20", "vol20", "gap_open"],
    "market": ["mkt_u", "mkt_z", "mkt_break"],
    "alpha158": ["a_" + n for n in A158],          # day t, known at the close
}
BASE = {"seal": ["first_secs", "prev_streak", "mkt_break_prev"], "hold": ["fd_to_cap", "open_times", "streak"]}


# ---- input -------------------------------------------------------------------------------------

def read_dir(raw, name, start, end, usecols=None):
    frames = []
    for path in sorted(glob.glob(os.path.join(raw, name, "*.csv.gz"))):
        day = os.path.basename(path)[:8]
        if not (start <= day <= end):
            continue
        with gzip.open(path, "rt") as f:
            if not f.readline().strip():
                continue
        df = pd.read_csv(path, dtype={"trade_date": str, "ts_code": str, "first_time": str, "last_time": str})
        if usecols:
            df = df[[c for c in usecols if c in df.columns]]
        frames.append(df)
    if not frames:
        raise SystemExit("no files for %s in %s..%s under %s" % (name, start, end, raw))
    return pd.concat(frames, ignore_index=True)


def secs(s):
    """'093000', '9:30:00' or 93000 -> seconds after 09:30 (NaN if missing)."""
    t = s.astype(str).str.replace(":", "", regex=False).str.replace(r"\.0$", "", regex=True).str.zfill(6)
    ok = t.str.fullmatch(r"\d{6}")
    h = pd.to_numeric(t.str[:2], errors="coerce")
    m = pd.to_numeric(t.str[2:4], errors="coerce")
    x = pd.to_numeric(t.str[4:6], errors="coerce")
    return (h * 3600 + m * 60 + x - 9.5 * 3600).where(ok)


def board(code, extra20=()):
    c = code.str[:3]
    b30 = code.str.endswith(".BJ")
    b20 = (c.isin(["300", "301", "688", "689", *extra20])) & ~b30
    return b20.astype(float), b30.astype(float)


ALIAS_CONFLICT = "error"      # "current": where an old code and its current code disagree on a date, keep the current code's row
ALIAS_CONFLICTS = {}          # file kind -> number of (code, date) pairs resolved that way


def unify_codes(df, name):
    """Map changed codes to the current code; rows that become duplicates must agree in every other field."""
    df = df.copy()
    was_old = df["ts_code"].isin(list(ALIASES)).to_numpy()
    df["ts_code"] = df["ts_code"].replace(ALIASES)
    dup = df.duplicated(["ts_code", "trade_date"], keep=False)
    if dup.any():
        def conflicts(d):
            n = d[d.duplicated(["ts_code", "trade_date"], keep=False)].drop_duplicates().groupby(["ts_code", "trade_date"]).size()
            return set(n[n > 1].index)
        bad = conflicts(df)
        if bad and ALIAS_CONFLICT == "current":
            key = pd.MultiIndex.from_frame(df[["ts_code", "trade_date"]])
            drop = key.isin(list(bad)) & was_old
            df, was_old = df[~drop], was_old[~drop]
            ALIAS_CONFLICTS[name] = int(drop.sum())
            bad = conflicts(df)                      # anything left is not an old-code/current-code disagreement
        if bad:
            raise SystemExit("%s: rows of a changed code disagree with the rows of its old code" % name)
        df = df.drop_duplicates(["ts_code", "trade_date"])
    return df.reset_index(drop=True), int(dup.sum() // 2)


def read_st(raw, start, end):
    """(ts_code, trade_date) pairs of stock_st (monthly files YYYYMM.csv.gz)."""
    keys = set()
    for path in sorted(glob.glob(os.path.join(raw, "stock_st", "*.csv.gz"))):
        month = os.path.basename(path)[:6]
        if not (start[:6] <= month <= end[:6]):
            continue
        df = pd.read_csv(path, dtype=str, usecols=lambda c: c in ("ts_code", "trade_date"))
        df = df[(df["trade_date"] >= start) & (df["trade_date"] <= end)]
        keys.update(zip(df["ts_code"].replace(ALIASES), df["trade_date"]))
    if not keys:
        raise SystemExit("contract v2 needs <raw>/stock_st/YYYYMM.csv.gz with ts_code and trade_date")
    return keys


def build_events(raw, start, end, with_alpha=True, legacy=False, keep_suspended=False, contract="v1"):
    if contract not in ("v1", "v2") or (legacy and contract != "v1"):
        raise SystemExit("contract must be v1 or v2, and --legacy implies v1")
    v2 = contract == "v2"
    CONTRACT_REPORT.clear()
    CONTRACT_REPORT["contract"] = contract
    daily = read_dir(raw, "daily", start, end,
                     ["ts_code", "trade_date", "open", "high", "low", "close", "pre_close", "vol", "amount"])
    lim = read_dir(raw, "stk_limit", start, end, ["ts_code", "trade_date", "up_limit"])
    ll = read_dir(raw, "limit_list_d", start, end)
    need = {"ts_code", "trade_date", "limit", "first_time", "fd_amount", "open_times", "float_mv"}
    if not need.issubset(ll.columns):
        raise SystemExit("limit_list_d lacks columns: %s" % sorted(need - set(ll.columns)))
    if v2:
        merged = {}
        (daily, merged["daily"]), (lim, merged["stk_limit"]), (ll, merged["limit_list_d"]) = (
            unify_codes(daily, "daily"), unify_codes(lim, "stk_limit"), unify_codes(ll, "limit_list_d"))
        CONTRACT_REPORT["alias_rows_merged"] = merged
        st = read_st(raw, start, end)
        up = lim.set_index(["ts_code", "trade_date"])["up_limit"]
        daily["_up"] = up.reindex(pd.MultiIndex.from_frame(daily[["ts_code", "trade_date"]])).to_numpy()
        daily["px_touch"] = (daily["high"] - daily["_up"]).abs() < 0.005
        daily["px_u"] = daily["px_touch"] & ((daily["close"] - daily["_up"]).abs() < 0.005)
    days = sorted(daily["trade_date"].unique())
    pos = {d: i for i, d in enumerate(days)}

    # per-stock history, shifted so that every value dated t uses days <= t-1 only
    daily = daily.sort_values(["ts_code", "trade_date"]).reset_index(drop=True)
    daily["r"] = daily["close"] / daily["pre_close"] - 1
    g = daily.groupby("ts_code", sort=False)
    daily["lr"] = np.log1p(daily["r"])
    g = daily.groupby("ts_code", sort=False)
    daily["ret5"] = np.expm1(g["lr"].transform(lambda x: x.rolling(5).sum().shift(1)))
    daily["ret20"] = np.expm1(g["lr"].transform(lambda x: x.rolling(20).sum().shift(1)))
    daily["vol20"] = g["r"].transform(lambda x: x.rolling(20).std().shift(1))
    daily["log_amt20"] = g["amount"].transform(lambda x: np.log(x.rolling(20).mean().shift(1) + 1))
    daily["gap_open"] = daily["open"] / daily["pre_close"] - 1          # known at 09:25 of day t
    # next trading day of the same stock, required to be the next market day (else suspended: dropped)
    daily["next_date"] = g["trade_date"].shift(-1)
    daily["next_open_ret"] = g["open"].shift(-1) / g["pre_close"].shift(-1) - 1
    daily["next_intraday"] = g["close"].shift(-1) / g["open"].shift(-1) - 1       # used by decision_pilot.py only
    daily["dpos"] = daily["trade_date"].map(pos)
    daily["spos"] = g.cumcount()        # position of the row in the stock's own series
    daily["next_ok"] = daily["next_date"].map(pos) == daily["dpos"] + 1
    if v2:
        daily["next_px_u"] = daily.groupby("ts_code", sort=False)["px_u"].shift(-1)

    ll = ll[ll["limit"].isin(["U", "Z"])].drop(columns=["open", "close", "pre_close", "amount"], errors="ignore").copy()
    if ll.duplicated(["ts_code", "trade_date"]).any():
        raise SystemExit("limit_list_d has duplicate (ts_code, trade_date) rows")
    ll["first_secs"] = secs(ll["first_time"])
    ll["last_secs"] = secs(ll["last_time"]) if "last_time" in ll.columns else np.nan
    if not legacy:   # over every touched board of the day, before any filter that looks at day t+1
        ll["n_sealed_before"] = ll.groupby("trade_date")["first_secs"].rank(method="min") - 1
    status = ll.set_index(["ts_code", "trade_date"])["limit"]
    ev = ll.merge(daily, on=["ts_code", "trade_date"], how="inner").merge(lim, on=["ts_code", "trade_date"], how="left")
    # keep_suspended (decision_pilot.py): a stock suspended on t+1 is settled on its next trading day instead of
    # being dropped; pre_close of that day is the ex-rights reference of the last close, so the return is exact
    alive = ev["next_date"].notna() if keep_suspended else ev["next_ok"]
    ev = ev[alive & ev["up_limit"].notna() & ev["first_secs"].notna()].copy()
    if v2:   # sample scope; every exclusion is counted
        shsz = ev["ts_code"].str.endswith((".SH", ".SZ"))
        is_st = pd.Series([k in st for k in zip(ev["ts_code"], ev["trade_date"])], index=ev.index)
        name = ev["name"].astype(str) if "name" in ev.columns else pd.Series("", index=ev.index)
        marked = name.str.contains("ST|退", regex=True)
        CONTRACT_REPORT["excluded"] = {"not_sh_sz": int((~shsz).sum()), "st_on_the_day": int((shsz & is_st).sum()),
                                       "name_marked_st_or_delisting": int((shsz & ~is_st & marked).sum())}
        ev = ev[shsz & ~is_st & ~marked].copy()

    # streaks from the board history up to t-1
    prev_day = {d: days[i - 1] for i, d in enumerate(days) if i > 0}
    u_set = set(status[status == "U"].index)
    touched = set(status.index)

    def prev_streak(code, day):
        n, d = 0, prev_day.get(day)
        while d is not None and (code, d) in u_set:
            n, d = n + 1, prev_day.get(d)
        return n
    ev["prev_streak"] = [prev_streak(c, d) for c, d in zip(ev["ts_code"], ev["trade_date"])]
    ev["prev_touched"] = [float((c, prev_day.get(d)) in touched) for c, d in zip(ev["ts_code"], ev["trade_date"])]
    ev["streak"] = ev["prev_streak"] + 1
    ev["board20"], ev["board30"] = board(ev["ts_code"], ("302",) if v2 else ())

    # size: the reported float_mv uses the close of day t, which reveals the outcome; rescale to pre_close
    ev["log_float_cap"] = np.log(ev["float_mv"].clip(lower=1))
    ev["log_float_cap_prev"] = np.log((ev["float_mv"] * ev["pre_close"] / ev["close"]).clip(lower=1))
    ev["fd_to_cap"] = ev["fd_amount"] / ev["float_mv"].clip(lower=1)
    ev["fd_to_amount"] = ev["fd_amount"] / (ev["amount"] * 1000).clip(lower=1)   # daily.amount is in thousands
    if "turnover_ratio" not in ev.columns:
        ev["turnover_ratio"] = np.nan
    if legacy:
        ev["n_sealed_before"] = ev.groupby("trade_date")["first_secs"].rank(method="min") - 1

    # market state: today's counts (hold) and yesterday's (seal)
    cnt = ll.groupby(["trade_date", "limit"]).size().unstack(fill_value=0).reindex(days, fill_value=0)
    for c in ("U", "Z"):
        if c not in cnt.columns:
            cnt[c] = 0
    cnt["brk"] = cnt["Z"] / (cnt["U"] + cnt["Z"]).clip(lower=1)
    today = cnt.rename(columns={"U": "mkt_u", "Z": "mkt_z", "brk": "mkt_break"})[["mkt_u", "mkt_z", "mkt_break"]]
    prev = today.shift(1).rename(columns=lambda c: c + "_prev")
    ev = ev.join(today, on="trade_date").join(prev, on="trade_date")

    # labels
    ev["sealed"] = (ev["limit"] == "U").astype(int)
    ev["hold_sample"] = ev["limit"] == "U"
    ev["seal_ret"] = (1 + ev["next_open_ret"]) * ev["close"] / ev["up_limit"] - 1
    ev["hold_ret"] = ev["next_open_ret"]
    ev["cont"] = [int((c, d) in u_set) for c, d in zip(ev["ts_code"], ev["next_date"])]
    if v2:   # labels from prices; the supplier's type stays in ev["limit"]
        raw_sealed, raw_cont = ev["sealed"].to_numpy(), ev["cont"].to_numpy()
        ev["sealed"] = ((ev["close"] - ev["up_limit"]).abs() < 0.005).astype(int)
        ev["cont"] = ev["next_px_u"].fillna(False).astype(int)
        ev["hold_sample"] = ev["sealed"] == 1
        yr = ev["trade_date"].str[:4]
        CONTRACT_REPORT["label_changes_by_year"] = {
            y: {"events": int((yr == y).sum()),
                "raw_Z_closed_at_limit": int(((yr == y) & (raw_sealed == 0) & (ev["sealed"] == 1)).sum()),
                "raw_U_closed_below_limit": int(((yr == y) & (raw_sealed == 1) & (ev["sealed"] == 0)).sum()),
                "cont_changed": int(((yr == y) & (raw_cont != ev["cont"])).sum())} for y in sorted(yr.unique())}
        # stock-days that touched the limit by price without a supplier record: outside the sample, described only
        keys = set(zip(ll["ts_code"], ll["trade_date"]))
        po = daily[daily["px_touch"] & daily["ts_code"].str.endswith((".SH", ".SZ")) & daily["next_date"].notna()]
        po = po[[k not in keys and k not in st for k in zip(po["ts_code"], po["trade_date"])]]
        fall = po["close"] / po["_up"] - 1
        buy = (1 + po["next_open_ret"]) * po["close"] / po["_up"] - 1
        CONTRACT_REPORT["price_only_by_year"] = {
            y: {"closed_at_limit": int(g["px_u"].sum()), "closed_below_limit": int((~g["px_u"]).sum()),
                "mean_close_vs_limit_when_below": float(fall[g.index][~g["px_u"]].mean()),
                "mean_return_limit_price_to_next_open_when_below": float(buy[g.index][~g["px_u"]].mean())}
            for y, g in po.groupby(po["trade_date"].str[:4])}
    ev["year"] = ev["trade_date"].str[:4].astype(int)
    ev = ev.reset_index(drop=True)

    # Alpha158 at the event rows: day t (hold) and the stock's previous trading day (seal)
    a_t = np.full((len(ev), len(A158)), np.nan, dtype=np.float32)
    a_prev = a_t.copy()
    if with_alpha:
        rows = ev.groupby("ts_code").indices
        bars = ["open", "high", "low", "close", "pre_close", "vol", "amount"]
        for code, grp in daily[daily["ts_code"].isin(rows)].groupby("ts_code", sort=False):
            F = alpha158(*adjusted_bars(*(grp[c].to_numpy() for c in bars)))
            idx = rows[code]
            sp = ev["spos"].to_numpy()[idx]
            a_t[idx] = F[sp]
            has_prev = sp > 0
            a_prev[idx[has_prev]] = F[sp[has_prev] - 1]
    ev = pd.concat([ev, pd.DataFrame(a_t, columns=["a_" + n for n in A158]),
                    pd.DataFrame(a_prev, columns=["a_prev_" + n for n in A158])], axis=1)
    return ev, days


# ---- statistics --------------------------------------------------------------------------------

def hac(x):
    x = np.asarray(x, float)
    n = len(x)
    c = x - x.mean()
    den = float(c[:-1] @ c[:-1])
    phi = float(np.clip(c[:-1] @ c[1:] / den, -0.97, 0.97)) if den > 1e-24 else 0.0
    u = c[1:] - phi * c[:-1]
    u = u - u.mean()
    v = float(u @ u)
    for k in range(1, 11):
        v += 2 * (1 - k / 11) * float(u[:-k] @ u[k:])
    m = len(u)
    return float(x.mean()), float(np.sqrt(max(v, 0) / (m * (m - 1))) / (1 - phi))


def daily_series(day_idx, values, n_days):
    """Event-weighted daily series whose mean is the mean over events (days without events contribute 0)."""
    s = np.bincount(day_idx, weights=values, minlength=n_days)
    return s * n_days / len(values)


def compare(day_idx, loss_a, loss_b, n_days):
    """Gain of b over a (positive = b better), HAC SE, z."""
    mean, se = hac(daily_series(day_idx, loss_a - loss_b, n_days))
    return {"gain": mean, "se": se, "z": mean / se if se > 0 else float("nan"), "mde80": 2.49 * se}


def logloss(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


# ---- models ------------------------------------------------------------------------------------

def fit_predict(kind, cols, tr, te, target, seed=0, strong=True):
    Xtr, Xte = tr[cols].to_numpy(float), te[cols].to_numpy(float)
    y = tr[target].to_numpy(float)
    if strong:
        kw = dict(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=50, l2_regularization=1.0,
                  max_features=0.8, random_state=seed)
        if kind == "bin":
            return HistGradientBoostingClassifier(**kw).fit(Xtr, y).predict_proba(Xte)[:, 1]
        return HistGradientBoostingRegressor(**kw).fit(Xtr, y).predict(Xte)
    med = np.nanmedian(Xtr, axis=0)
    Xtr, Xte = np.where(np.isfinite(Xtr), Xtr, med), np.where(np.isfinite(Xte), Xte, med)
    if kind == "bin":
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, y).predict_proba(Xte)[:, 1]
    return make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(Xtr, y).predict(Xte)


def run_task(ev, days, task, test_years, first_train, seeds, with_alpha, legacy=False):
    groups = dict(SEAL_GROUPS if task == "seal" else HOLD_GROUPS)
    if not with_alpha:
        groups.pop("alpha158")
    cols = [c for g in groups.values() for c in g]
    data = ev if task == "seal" else ev[ev["hold_sample"]]
    targets = {"bin": "sealed" if task == "seal" else "cont", "ret": "seal_ret" if task == "seal" else "hold_ret"}
    out = []
    for year in test_years:
        tr = data[(data["trade_date"] >= first_train) & (data["year"] < year)]
        if not legacy:   # labels use day t+1: drop training events whose label falls in the test year
            tr = tr[tr["next_date"].str[:4].astype(int) < year]
        te = data[data["year"] == year]
        if len(tr) < 2000 or len(te) < 500:
            continue
        ydays = [d for d in days if d[:4] == str(year)]
        dpos = {d: i for i, d in enumerate(ydays)}
        didx = te["trade_date"].map(dpos).to_numpy()
        n_days = len(ydays)
        for kind, target in targets.items():
            y = te[target].to_numpy(float)
            if kind == "bin":
                loss = lambda p: logloss(y, p)
            else:   # squared error in units of the test-year payoff variance
                loss = lambda p: (y - p) ** 2 / y.var()
            base = fit_predict(kind, BASE[task], tr, te, target, strong=False)
            strong = [fit_predict(kind, cols, tr, te, target, seed=s) for s in seeds]
            l_strong = np.mean([loss(p) for p in strong], axis=0)
            rec = {"task": task, "label": kind, "year": year, "train_events": len(tr), "test_events": len(te),
                   "test_days": n_days, "label_mean": float(y.mean()), "label_sd": float(y.std()),
                   "base_loss": float(loss(base).mean()), "strong_loss": float(l_strong.mean()),
                   "headroom": compare(didx, loss(base), l_strong, n_days)}
            if kind == "bin":
                rec["base_auc"] = float(roc_auc_score(y, base))
                rec["strong_auc"] = float(roc_auc_score(y, np.mean(strong, axis=0)))
            else:   # payoff of the top fifth of events by predicted payoff, minus the mean payoff
                p = np.mean(strong, axis=0)
                rec["top_fifth_excess_payoff"] = float(y[p >= np.quantile(p, 0.8)].mean() - y.mean())
            # retraining noise: seed s against seed s+1
            null = [compare(didx, loss(strong[i]), loss(strong[i + 1]), n_days) for i in range(len(seeds) - 1)]
            rec["null_seed"] = {"abs_gain_mean": float(np.mean([abs(n["gain"]) for n in null])),
                                "se_mean": float(np.mean([n["se"] for n in null])),
                                "mde80_mean": float(np.mean([n["mde80"] for n in null]))}
            # edits of realistic size: remove one feature group (positive gain = the group helps)
            rec["edits"] = {}
            for g, gc in groups.items():
                keep = [c for c in cols if c not in gc]
                l_drop = np.mean([loss(fit_predict(kind, keep, tr, te, target, seed=s)) for s in seeds], axis=0)
                rec["edits"][g] = compare(didx, l_drop, l_strong, n_days)
            out.append(rec)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", default="20200101", help="first day read (history warm-up included)")
    ap.add_argument("--end", default=HARD_END)
    ap.add_argument("--first-train", default="20200301")
    ap.add_argument("--test-years", default="2023,2024,2025")
    ap.add_argument("--seeds", default=",".join(map(str, SEEDS)), help="smoke tests only; the pilot uses five")
    ap.add_argument("--no-alpha158", action="store_true", help="smoke tests only")
    ap.add_argument("--legacy", action="store_true", help="reproduce pilot_001 (before the two corrections)")
    ap.add_argument("--market", choices=tuple(MARKETS), default="all", help="sample restriction; features use the whole market")
    ap.add_argument("--contract", choices=("v1", "v2"), default=None, help="label contract; default v2 (v1 with --legacy)")
    args = ap.parse_args()
    if args.end > HARD_END:
        raise SystemExit("refusing to read past %s: 2026 is reserved for the one-shot evaluation" % HARD_END)
    os.makedirs(args.out, exist_ok=False)
    with_alpha = not args.no_alpha158
    seeds = [int(x) for x in args.seeds.split(",")]
    if len(seeds) < 2:
        raise SystemExit("at least two seeds are needed for the retraining-noise comparison")
    contract = args.contract or ("v1" if args.legacy else "v2")
    ev, days = build_events(args.raw, args.start, args.end, with_alpha, args.legacy, contract=contract)
    ev = restrict_market(ev, args.market)
    years = [int(y) for y in args.test_years.split(",")]
    summary = {"events": int(len(ev)), "days": len(days), "range": [days[0], days[-1]],
               "by_year": {int(k): {"touched": int(len(v)), "sealed": int(v["sealed"].sum())}
                           for k, v in ev.groupby("year")}}
    rows = (run_task(ev, days, "seal", years, args.first_train, seeds, with_alpha, args.legacy)
            + run_task(ev, days, "hold", years, args.first_train, seeds, with_alpha, args.legacy))
    summary["seeds"], summary["alpha158"], summary["legacy"] = seeds, with_alpha, args.legacy
    summary["contract"] = dict(CONTRACT_REPORT)
    with open(os.path.join(args.out, "pilot.json"), "w") as f:
        json.dump({"note": "limit-up pilot; development data only; no decisions beyond the preset go/no-go",
                   "summary": summary, "results": rows}, f, indent=1)

    print(json.dumps(summary))
    print("\ntask label year  events  mean   base    strong  headroom   z    | null MDE80 | AUC base/strong or top-fifth")
    for r in rows:
        extra = ("%.3f / %.3f" % (r["base_auc"], r["strong_auc"]) if r["label"] == "bin"
                 else "%+.4f" % r["top_fifth_excess_payoff"])
        h = r["headroom"]
        print("%-4s %-3s  %d  %6d  %+.3f  %.4f  %.4f  %+.4f  %+5.1f | %.4f     | %s" % (
            r["task"], r["label"], r["year"], r["test_events"], r["label_mean"], r["base_loss"], r["strong_loss"],
            h["gain"], h["z"], r["null_seed"]["mde80_mean"], extra))
    print("\nedits (remove one feature group): gain of keeping it, z; one test year each")
    for r in rows:
        print("%-4s %-3s %d  " % (r["task"], r["label"], r["year"]) +
              "  ".join("%s %+.4f (z %+.1f)" % (g, e["gain"], e["z"]) for g, e in r["edits"].items()))


if __name__ == "__main__":
    main()
