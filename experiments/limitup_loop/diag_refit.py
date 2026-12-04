"""Diagnostic for a failed level-3 audit: where does a refit stop agreeing with the cache?
(docs/limitup/GENERALIZATION_PLAN_20261117.md, section 13.) Reads development data and the setting's cache; writes
nothing but its JSON output and a scratch directory that it removes. It reads no 2026 data and changes no result.

  python diag_refit.py --runs <setting dir> --table <events.parquet> --cache <setting cache> --task hold --fit logit \
         [--refit 6] [--seed 20261117] > diag.json

It draws the same sample of models as `audit_loop.py --refit N --seed S` and, for each model and year, compares:
  cache        the losses the loop stored
  direct       core._fit on the loop's own feature matrix, in this process          -> direct_vs_cache
  direct again the same call repeated                                              -> repeat
  dispatcher   Bench.losses into an empty scratch cache (the loop's code path)     -> dispatcher_vs_cache
  audit path   core._fit on the matrix rebuilt with the pandas evaluator           -> auditpath_vs_direct
and reports how the two feature matrices differ (columns not bit-identical, largest absolute difference).
For the logistic model it also reports the solver's iteration count at the registered limit of 500, whether it
stopped at the limit, and the change in mean loss when the limit is raised to 20000.
Each comparison gives the largest per-event difference and the difference in mean loss.
"""
import argparse
import glob
import json
import os
import shutil
import tempfile
import warnings

import numpy as np

import audit_loop as A
import core


def loss(p, y):
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def cmp(a, b):
    return {"max_per_event": float(np.abs(a - b).max()), "mean_loss_difference": float(a.mean() - b.mean())}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--table", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--task", default="hold")
    ap.add_argument("--fit", default="logit")
    ap.add_argument("--refit", type=int, default=6)
    ap.add_argument("--seed", type=int, default=20261117)
    a = ap.parse_args()
    A.LEGACY, A.TASK, A.FIT = False, a.task, a.fit
    runs = [r for r in (A.replay(p) for p in sorted(glob.glob(os.path.join(a.runs, "**", "ledger.jsonl"), recursive=True))) if r]
    data = A.Data(a.table)
    benches, pool = {}, []
    planted = any(r["proposer"] == "planted" for r in runs)     # synthetic self-test only
    for r in runs:                                   # the audit's pool, in the audit's order
        if r["root"] not in benches:
            benches[r["root"]] = core.Bench(a.table, a.cache, 8, r["root"], A.SMOKE, task=a.task, model=a.fit, planted=planted)
        b = benches[r["root"]]
        years = A.SEARCH + (A.PROMO if r["promo"] else ())
        for p in r["props"]:
            if p["reject"] is not None:
                continue
            ex = p["parent"] + [f["expr"] for f in p["features"]]
            if all(os.path.exists(os.path.join(a.cache, "%s_%d.npy" % (b.model_id(e, b.seeds), Y)))
                   for e in (p["parent"], ex) for Y in years):
                pool.append((r["run"], r["root"], ex))
    rng = np.random.default_rng(a.seed)
    picks = [pool[i] for i in rng.choice(len(pool), min(a.refit, len(pool)), replace=False)]
    out = []
    for run, root, exprs in picks:
        b = benches[root]
        X = b.matrix(exprs)
        Xa = None if planted else np.column_stack([data.ev[c].to_numpy(float) for c in b.base] +
                                                  [A.pandas_eval(e, data.ev) for e in exprs])
        ya = data.ev[data.label].to_numpy(float)
        scratch = tempfile.mkdtemp(prefix="diag_refit_")
        try:
            disp = core.Bench(a.table, scratch, 8, root, A.SMOKE, task=a.task, model=a.fit, planted=planted).losses(exprs, A.SEARCH + A.PROMO)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
        rec = {"run": run, "root": root, "n_expressions": len(exprs), "last_expression": exprs[-1], "years": {}}
        for Y in A.SEARCH + A.PROMO:
            path = os.path.join(a.cache, "%s_%d.npy" % (b.model_id(exprs, b.seeds), Y))
            if not os.path.exists(path):
                continue
            cached = np.load(path)
            tr, te = b.split[Y]
            ta, ea = data.train[Y].index.to_numpy(), data.test[Y].index.to_numpy()
            fit = lambda M, i, j, yy: np.mean([loss(core._fit(M[i], yy[i], M[j], s, a.fit, root), yy[j]) for s in b.seeds], axis=0)
            d1, d2 = fit(X, tr, te, b.y), fit(X, tr, te, b.y)
            y = {"direct_vs_cache": cmp(d1, cached), "repeat": cmp(d2, d1), "dispatcher_vs_cache": cmp(disp[Y], cached)}
            if Xa is not None:
                au = fit(Xa, ta, ea, ya)
                same = [bool(np.array_equal(X[np.r_[tr, te], k], Xa[np.r_[ta, ea], k], equal_nan=True)) for k in range(X.shape[1])]
                with np.errstate(invalid="ignore"):
                    gap = np.abs(X[np.r_[tr, te]] - Xa[np.r_[ta, ea]])
                y.update(auditpath_vs_direct=cmp(au, d1), auditpath_vs_cache=cmp(au, cached),
                         columns_not_bit_identical=int(len(same) - sum(same)),
                         largest_matrix_difference=float(np.nanmax(gap)) if np.isfinite(gap).any() else 0.0)
            if a.fit == "logit":
                from fit_dispatch import standardize
                from sklearn.linear_model import LogisticRegression
                P, Q = standardize(X[tr], X[te])
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    m = LogisticRegression(C=1.0, max_iter=500).fit(P, b.y[tr])
                    long = LogisticRegression(C=1.0, max_iter=20000).fit(P, b.y[tr])
                lp = loss(np.clip(long.predict_proba(Q)[:, 1], 1e-6, 1 - 1e-6), b.y[te])
                y.update(iterations_at_limit_500=int(m.n_iter_[0]), stopped_at_limit=bool(m.n_iter_[0] >= 500),
                         iterations_at_limit_20000=int(long.n_iter_[0]), converged_fit_vs_direct=cmp(lp, d1))
            rec["years"][Y] = y
        out.append(rec)
    print(json.dumps({"task": a.task, "fit": a.fit, "seed": a.seed, "models": out}, indent=1))
