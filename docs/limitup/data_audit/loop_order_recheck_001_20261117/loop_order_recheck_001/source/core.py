"""Evaluation core of the loop: frozen event table, walk-forward fits, paired gains, acceptance rules.

Task: hold, forecast layer. Sample: hold_sample & next_ok; label: cont; loss: log loss. Same model and
hyper-parameters as the pilot. Every fit runs on one thread; per-event losses are cached on disk.
"""
import hashlib
import json
import os

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import binomtest
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits

import dsl

HARD_END = "20251231"
FIRST_TRAIN = "20200301"
SEARCH_YEARS, PROMO_YEARS = (2023,), (2024, 2025)
SEEDS = (0, 1, 2, 3, 4)
DELTA = 0.0005
RULES = ("F", "naive", "ttest", "sign")
HGB = dict(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=50, l2_regularization=1.0,
           max_features=0.8)

# columns an expression may read: all known at the close of day t for an event of day t
RAW = ["pct_chg", "limit_amount", "float_mv", "total_mv", "turnover_ratio", "fd_amount", "first_secs", "last_secs",
       "open_times", "limit_times", "n_sealed_before", "open", "high", "low", "close", "pre_close", "vol", "amount",
       "up_limit", "mkt_u", "mkt_z", "mkt_break", "mkt_u_prev", "mkt_z_prev", "mkt_break_prev"]
ENGINEERED = ["ret5", "ret20", "vol20", "log_amt20", "gap_open", "prev_streak", "prev_touched", "streak", "board20",
              "board30", "log_float_cap", "fd_to_cap", "fd_to_amount"]
HOLD_BASE = ["fd_to_cap", "fd_to_amount", "open_times", "first_secs", "last_secs", "streak", "prev_touched",
             "log_float_cap", "log_amt20", "turnover_ratio", "board20", "board30", "ret5", "ret20", "vol20", "gap_open",
             "mkt_u", "mkt_z", "mkt_break"]          # the pilot's hold groups other than alpha158


def hac(x):
    """Mean and prewhitened HAC standard error (AR(1), Bartlett 10); identical to the pilot."""
    x = np.asarray(x, float)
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


def _fit(Xtr, y, Xte, seed):
    with threadpool_limits(limits=1):
        p = HistGradientBoostingClassifier(random_state=seed, **HGB).fit(Xtr, y).predict_proba(Xte)[:, 1]
    return np.clip(p, 1e-6, 1 - 1e-6)


class Bench:
    def __init__(self, table, cache, n_jobs=1, root="R2", smoke=False, legacy_ids=False):
        ev = pd.read_parquet(table)
        if ev["trade_date"].max() > HARD_END:
            raise SystemExit("the table holds days after %s" % HARD_END)
        ev = ev.sort_values(["trade_date", "ts_code"]).reset_index(drop=True)
        self.alpha = [c for c in ev.columns if c.startswith("a_") and not c.startswith("a_prev_")]   # day-t factors
        if not self.alpha and not smoke:
            raise SystemExit("the table has no Alpha158 columns")
        self.root = root
        self.legacy_ids = legacy_ids      # stages A-C keyed the cache on the sorted feature set (see LOOP_CACHE_ORDER note)
        if root == "R1":      # Alpha158 only; the event information is offered as raw columns to rebuild from
            self.base = list(self.alpha) or ["ret5", "ret20", "vol20", "gap_open"]
            self.inputs = RAW + self.alpha
        elif root == "R2":    # the pilot's full hold model
            self.base = HOLD_BASE + self.alpha
            self.inputs = RAW + ENGINEERED + self.alpha
        else:
            raise SystemExit("root must be R1 or R2")
        missing = [c for c in self.inputs + self.base if c not in ev.columns]
        if missing and not smoke:
            raise SystemExit("the table lacks columns: %s" % missing)
        self.inputs = [c for c in self.inputs if c in ev.columns]      # smoke tables may lack supplier columns
        self.base = [c for c in self.base if c in ev.columns]
        self.cols = {c: ev[c].to_numpy(float) for c in set(self.inputs) | set(self.base)}
        self.day_all = pd.factorize(ev["trade_date"], sort=True)[0]
        hold = (ev["hold_sample"].to_numpy(bool)) & (ev["next_ok"].to_numpy(bool))
        self.rows = np.flatnonzero(hold)
        h = ev.iloc[self.rows]
        self.y = h["cont"].to_numpy(float)
        date, year = h["trade_date"].to_numpy(str), h["year"].to_numpy(int)
        nyear = h["next_date"].str[:4].astype(int).to_numpy()
        self.split = {Y: (np.flatnonzero((date >= FIRST_TRAIN) & (year < Y) & (nyear < Y)), np.flatnonzero(year == Y))
                      for Y in SEARCH_YEARS + PROMO_YEARS}
        self.window = {}
        for name, years in (("search", SEARCH_YEARS), ("promo", PROMO_YEARS)):
            days = sorted(set(ev["trade_date"][ev["year"].isin(years)]))       # every day with any event
            idx = np.concatenate([self.split[Y][1] for Y in years])
            self.window[name] = (years, pd.Series(date[idx]).map({d: i for i, d in enumerate(days)}).to_numpy(), len(days),
                                 np.array([d[:4] + "Q" + str((int(d[4:6]) - 1) // 3 + 1) for d in days]))
        self.cache, self.n_jobs, self._expr = cache, n_jobs, {}
        os.makedirs(cache, exist_ok=True)
        self.table_id = hashlib.sha256(("%s|%d|%s" % (os.path.abspath(table), len(ev), ev["trade_date"].max())).encode()).hexdigest()[:12]

    # ---- features ----
    def expr_column(self, expr):
        tree = dsl.parse(expr, set(self.inputs))
        key = dsl.canonical(tree)
        if key not in self._expr:
            self._expr[key] = dsl.evaluate(tree, self.cols, self.day_all)[self.rows]
        return key, self._expr[key]

    def matrix(self, exprs):
        base = np.column_stack([self.cols[c][self.rows] for c in self.base])
        if not exprs:
            return base
        return np.column_stack([base] + [self.expr_column(e)[1] for e in exprs])

    def check(self, exprs, existing_keys):
        """Reason a proposal is unusable, or None."""
        keys = []
        for e in exprs:
            try:
                key, col = self.expr_column(e)
            except dsl.ExprError as err:
                return "invalid expression: %s" % err
            tr = col[self.split[SEARCH_YEARS[0]][0]]
            ok = np.isfinite(tr)
            if ok.mean() < 0.05:
                return "feature is missing on more than 95% of the training events"
            if np.nanstd(tr) == 0:
                return "feature is constant on the training events"
            if key in existing_keys or key in keys:
                return "duplicate of a feature already in the model or in this proposal"
            keys.append(key)
        for c in self.base:      # a bare copy of a base column adds nothing
            for e, k in zip(exprs, keys):
                if e.strip() == c:
                    return "feature is identical to an existing base column"
        return None

    # ---- fits ----
    def model_id(self, exprs, seeds):
        keys = [self.expr_column(e)[0] for e in exprs]      # column order matters: the model subsamples features by index
        if self.legacy_ids:
            keys = sorted(keys)
        blob = json.dumps([self.table_id, self.root, self.base, keys, list(seeds), HGB], sort_keys=True)
        return hashlib.sha256(blob.encode()).hexdigest()[:20]

    def losses(self, exprs, years, seeds=SEEDS):
        """{year: per-event log loss averaged over seeds}; cached per model and year."""
        mid, out, todo = self.model_id(exprs, seeds), {}, []
        for Y in years:
            path = os.path.join(self.cache, "%s_%d.npy" % (mid, Y))
            if os.path.exists(path):
                out[Y] = np.load(path)
            else:
                todo.append((Y, path))
        if todo:
            X = self.matrix(exprs)
            jobs = [(Y, s) for Y, _ in todo for s in seeds]
            preds = Parallel(n_jobs=self.n_jobs)(
                delayed(_fit)(X[self.split[Y][0]], self.y[self.split[Y][0]], X[self.split[Y][1]], s) for Y, s in jobs)
            for Y, path in todo:
                y = self.y[self.split[Y][1]]
                ll = np.mean([-(y * np.log(p) + (1 - y) * np.log(1 - p)) for (yy, _), p in zip(jobs, preds) if yy == Y], axis=0)
                tmp = "%s.%d.tmp.npy" % (path, os.getpid())      # atomic: concurrent runs share the cache
                np.save(tmp, ll)
                os.replace(tmp, path)
                out[Y] = ll
        return out

    # ---- comparison ----
    def gain(self, parent, child, window):
        """Gain of child over parent on a window (positive = child better): daily event-weighted series."""
        years, didx, n_days, quarter = self.window[window]
        d = np.concatenate([parent[Y] for Y in years]) - np.concatenate([child[Y] for Y in years])
        series = np.bincount(didx, weights=d, minlength=n_days) * n_days / len(d)
        mean, se = hac(series)
        plus, minus = int((d > 0).sum()), int((d < 0).sum())
        return {"mean": mean, "se": se, "z": mean / se if se > 0 else 0.0, "lower95": mean - 1.645 * se,
                "t_iid": float(series.mean() / (series.std(ddof=1) / np.sqrt(n_days))) if series.std() > 0 else 0.0,
                "events_better": plus, "events_worse": minus,
                "sign_p": float(binomtest(plus, plus + minus, 0.5, alternative="greater").pvalue) if plus + minus else 1.0,
                "by_quarter": {str(q): float(series[quarter == q].mean()) for q in sorted(set(quarter))}}

    def sigma0(self, exprs=(), sets=8):
        """Retraining noise on the promotion window: RMS gain between the model and itself on other seed sets."""
        base = self.losses(list(exprs), PROMO_YEARS)
        g = [self.gain(base, self.losses(list(exprs), PROMO_YEARS, tuple(range(5 * k, 5 * k + 5))), "promo")["mean"]
             for k in range(1, sets + 1)]
        return float(np.sqrt(np.mean(np.square(g)))), g


def verdicts(g, sigma0):
    return {"F": bool(g["lower95"] > DELTA + 2 * sigma0), "naive": bool(g["mean"] > 0),
            "ttest": bool(g["t_iid"] > 1.645), "sign": bool(g["sign_p"] < 0.05)}
