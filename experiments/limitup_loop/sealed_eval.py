"""One-shot sealed evaluation of the loop's deployed heads (plan: docs/limitup/SEALED_EVAL_PLAN_20261117.md).

Run once, after the plan is frozen and freeze_events_sealed.py has passed. Fits every distinct model (roots, each
rule's deployed head and the final exploration head of every run of stages B and C) on development data
(events up to 2025 whose label date is in 2025 or earlier) and scores it on 2026-02-01 onward.

  python sealed_eval.py --table <events_sealed.parquet> --runs <loop_B_001> <loop_C_001> --cache <new dir> \
      --out <new dir>/sealed_eval.json
"""
import argparse
import glob
import hashlib
import json
import os

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

import core
import dsl

SEAL_START, POST_CUTOFF = "20260201", "20260701"      # proposer (claude-opus-5-5) training data cutoff: June 2026
RULES = core.RULES


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-jobs", type=int, default=64)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--task", choices=("hold", "seal"), default="hold")
    ap.add_argument("--fit", choices=core.MODELS, default="hgb")
    args = ap.parse_args()
    default = (args.task, args.fit) == ("hold", "hgb")      # the registered sealed evaluation; anything else is a transfer check
    if os.path.exists(args.out):
        raise SystemExit("%s exists: the sealed evaluation runs once" % args.out)
    if not args.smoke:
        import root_gate
        paths = [p for directory in args.runs for p in glob.glob(os.path.join(directory, "**", "ledger.jsonl"), recursive=True)]
        for directory in args.runs:
            root_gate.assert_not_voided(directory)
        root_gate.verify_ledger_paths(paths)
    os.makedirs(args.cache, exist_ok=True)
    ev = pd.read_parquet(args.table)
    # Development rows whose label date falls after 2025 did not exist in the frozen development table (their next
    # day was unknown then). They are never training rows; dropping them also keeps the same-day cross-sections that
    # rank/zscore/dmean see on development days identical to those of the loop.
    late = (ev["trade_date"] <= core.HARD_END) & ~(ev["next_date"].fillna("99999999") <= core.HARD_END)
    ev = ev[~late].sort_values(["trade_date", "ts_code"]).reset_index(drop=True)
    meta = os.path.join(os.path.dirname(os.path.abspath(args.table)), "events_sealed.json")
    info = json.load(open(meta))
    if not info["development_identical_to_frozen"] or info["problems"]:
        raise SystemExit("the sealed table did not pass the development identity check")
    if int((ev["trade_date"] <= core.HARD_END).sum()) != info["development_rows"] or int(late.sum()) != info["development_rows_new_on_last_days"]:
        raise SystemExit("development rows kept (%d) differ from the frozen table (%d)" % ((ev["trade_date"] <= core.HARD_END).sum(), info["development_rows"]))
    alpha = [c for c in ev.columns if c.startswith("a_prev_")] if args.task == "seal" else \
        [c for c in ev.columns if c.startswith("a_") and not c.startswith("a_prev_")]
    day_all = pd.factorize(ev["trade_date"], sort=True)[0]
    hold = ev["hold_sample"].to_numpy(bool) & ev["next_ok"].to_numpy(bool) if args.task == "hold" else ev["sealed"].notna().to_numpy()
    date, nxt = ev["trade_date"].to_numpy(str), ev["next_date"].fillna("99999999").to_numpy(str)
    if args.task == "seal":
        nxt = date                                    # the seal label is known the same day
    tr = np.flatnonzero(hold & (date >= core.FIRST_TRAIN) & (date <= core.HARD_END) & (nxt <= core.HARD_END))
    te = np.flatnonzero(hold & (date >= SEAL_START))
    y = ev["cont" if args.task == "hold" else "sealed"].to_numpy(float)
    seeds = (0,) if args.fit == "logit" else core.SEEDS
    if len(te) < 500:
        raise SystemExit("only %d sealed events" % len(te))
    days = {"full": sorted(set(date[date >= SEAL_START])), "post_cutoff": sorted(set(date[date >= POST_CUTOFF]))}

    spec = {}
    for root in ("R1", "R2"):
        if args.task == "seal":
            base, inputs = (list(alpha) if root == "R1" else core.SEAL_EVENT + alpha), core.SEAL_EVENT + core.SEAL_RAW + alpha
        else:
            base = (list(alpha) if root == "R1" else core.HOLD_BASE + alpha)
            inputs = core.RAW + alpha + ([] if root == "R1" else core.ENGINEERED)
        if args.smoke:
            base, inputs = [c for c in base if c in ev.columns] or ["ret5", "ret20"], [c for c in inputs if c in ev.columns]
        spec[root] = (base, set(inputs))
    numeric = {c: ev[c].to_numpy(float) for c in set().union(*(set(b) | i for b, i in spec.values()))}

    runs = []
    for d in args.runs:
        for p in sorted(glob.glob(os.path.join(d, "**", "summary.json"), recursive=True)):
            s = json.load(open(p))
            a0 = json.loads(open(os.path.join(os.path.dirname(p), "ledger.jsonl")).readline())["args"]
            if (a0.get("task", "hold"), a0.get("fit", "hgb")) != (args.task, args.fit) or a0["proposer"] == "planted":
                continue
            if "deployed" in s:
                runs.append({"run": os.path.basename(os.path.dirname(p)), "root": s["root"], "proposer": s["proposer"],
                             "heads": {**{r: s["deployed"][r]["features"] for r in RULES}, "explore": s["head"]},
                             "promo": {r: s["deployed"][r]["promo_gain_over_root"] for r in RULES}})
    if default and len(runs) != 40 and not args.smoke:
        raise SystemExit("expected the 40 runs of stages B and C, found %d" % len(runs))
    if not runs:
        raise SystemExit("no runs for task %s, model %s" % (args.task, args.fit))
    models = {}
    for r in runs:
        for h in [[]] + list(r["heads"].values()):
            models[(r["root"], tuple(h))] = None
    for root in ("R1", "R2"):
        models[(root, ())] = None

    def losses(root, exprs):
        base, inputs = spec[root]
        mid = hashlib.sha256(json.dumps([root, base, list(exprs), core.HGB, len(tr), len(te)] + core.model_cache_spec(args.task, args.fit)).encode()).hexdigest()[:20]
        path = os.path.join(args.cache, "sealed_%s.npy" % mid)
        if os.path.exists(path):
            return np.load(path)
        cols = [numeric[c] for c in base] + [dsl.evaluate(dsl.parse(e, inputs, by_day=args.task == "hold"), numeric, day_all) for e in exprs]
        X = np.column_stack(cols)
        ps = Parallel(n_jobs=5)(delayed(core._fit)(X[tr], y[tr], X[te], s, args.fit, root) for s in seeds)
        ll = np.mean([-(y[te] * np.log(p) + (1 - y[te]) * np.log(1 - p)) for p in ps], axis=0)
        tmp = "%s.%d.tmp.npy" % (path, os.getpid())
        np.save(tmp, ll)
        os.replace(tmp, path)
        return ll

    keys = list(models)
    out_l = Parallel(n_jobs=max(1, args.n_jobs // 5))(delayed(losses)(root, h) for root, h in keys)
    L = dict(zip(keys, out_l))

    def gain(d, window="full"):
        """d: per-event (reference loss - model loss) on the sealed test events; positive = model better."""
        dd, dt = (d, date[te]) if window == "full" else (d[date[te] >= POST_CUTOFF], date[te][date[te] >= POST_CUTOFF])
        ds = days[window]
        s = pd.Series(dd).groupby(dt).sum().reindex(ds).fillna(0.0).to_numpy() * len(ds) / len(dd)
        mean, se = core.hac(s)
        return {"mean": mean, "se": se, "z": mean / se if se > 0 else 0.0, "lower95": mean - 1.645 * se, "events": int(len(dd)), "days": len(ds)}

    both = lambda d: {w: gain(d, w) for w in ("full", "post_cutoff")}
    res = {"task": args.task, "fit": args.fit, "registered_sealed_evaluation": default, "implementation": core.model_cache_spec(args.task, args.fit), "sealed_events": int(len(te)), "train_events": int(len(tr)), "first_day": days["full"][0], "last_day": days["full"][-1],
           "sealed_base_rate": float(y[te].mean()), "models_fitted": len(keys), "runs": [], "pooled": {}, "contrasts": {}}
    for r in runs:
        root_l = L[(r["root"], ())]
        res["runs"].append({"run": r["run"], "root": r["root"], "proposer": r["proposer"],
                            "heads": {k: {"features": len(h), "moved": bool(h), "promo_gain": r["promo"].get(k),
                                          "sealed": both(root_l - L[(r["root"], tuple(h))])} for k, h in r["heads"].items()}})
    def pooled_loss(root, prop, rule, moved_only=False):
        rs = [r for r in runs if r["root"] == root and r["proposer"] == prop and (r["heads"][rule] or not moved_only)]
        return (np.mean([L[(root, tuple(r["heads"][rule]))] for r in rs], axis=0), rs) if rs else (None, rs)
    for root in ("R1", "R2"):
        for prop in ("llm", "random"):
            for rule in RULES + ("explore",):
                for tag, mo in (("all_runs", False), ("moved_runs", True)):
                    pl, rs = pooled_loss(root, prop, rule, mo)
                    if pl is None:
                        continue
                    promo = float(np.mean([r["promo"][rule] for r in rs])) if rule in RULES else None
                    g = both(L[(root, ())] - pl)
                    res["pooled"]["%s/%s/%s/%s" % (root, prop, rule, tag)] = {
                        "runs": len(rs), "promo_gain_mean": promo, "sealed": g,
                        "sealed_over_promo": (g["full"]["mean"] / promo) if promo and promo > 0 else None,
                        "runs_with_positive_sealed_gain": sum(float((L[(root, ())] - L[(root, tuple(r["heads"][rule]))]).mean()) > 0 for r in rs)}
    for root in ("R1", "R2"):                         # language model against random search, same rule, all ten runs each
        for rule in RULES:
            a, b = pooled_loss(root, "llm", rule)[0], pooled_loss(root, "random", rule)[0]
            if a is not None and b is not None:
                res["contrasts"]["%s/%s/llm_minus_random" % (root, rule)] = both(b - a)
    res["contrasts"]["R2_root_over_R1_root"] = both(L[("R1", ())] - L[("R2", ())])
    pl = pooled_loss("R1", "llm", "F", True)[0]
    if pl is not None:
        res["contrasts"]["R1_llm_F_moved_over_R2_root"] = both(L[("R2", ())] - pl)
    with open(args.out, "w") as f:
        json.dump(res, f, indent=1)
    show = lambda g: "%+.5f (z %+.1f, lower %+.5f)" % (g["mean"], g["z"], g["lower95"])
    print("sealed events %d on %d days (%s..%s), base rate %.3f, %d models" % (
        len(te), len(days["full"]), days["full"][0], days["full"][-1], res["sealed_base_rate"], len(keys)))
    for k in ("R1/llm/F/moved_runs", "R1/random/F/moved_runs", "R1/llm/naive/all_runs", "R2/llm/naive/all_runs", "R2/random/naive/all_runs"):
        if k in res["pooled"]:
            p = res["pooled"][k]
            print("%-26s runs %2d  promo %s  sealed full %s  post-cutoff %s  positive in %d runs" % (
                k, p["runs"], "%+.5f" % p["promo_gain_mean"], show(p["sealed"]["full"]), show(p["sealed"]["post_cutoff"]),
                p["runs_with_positive_sealed_gain"]))
    for k, g in res["contrasts"].items():
        print("%-34s full %s  post-cutoff %s" % (k, show(g["full"]), show(g["post_cutoff"])))


if __name__ == "__main__":
    main()
