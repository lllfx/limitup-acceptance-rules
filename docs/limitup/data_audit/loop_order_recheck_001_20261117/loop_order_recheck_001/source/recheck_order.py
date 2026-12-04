"""Sensitivity check for the cache column-order defect of stages A-C (docs/limitup/LOOP_CACHE_ORDER_20261117.md).

Defect: the loss cache was keyed on the sorted feature set, while the model was fitted with the columns in the
order given. Two proposals with the same features in a different order therefore shared one cached fit, made with
whichever order came first. The fit is a valid model of that feature set, but not the one the ledger describes.

This script refits every affected model (a feature list that occurs in more than one order within the stage; with
--all, every model) with exactly its recorded column order, into a new cache, and recomputes along the recorded
path: every proposal's statistics and four verdicts, which proposal would have been adopted each round, and each
rule's deployed head. Nothing in the original run directories or the original cache is changed.

  python recheck_order.py --runs <stage out dir> --table <events.parquet> --cache <stage loop_cache> \
      --new-cache <new dir> --out <new dir>/recheck.json [--all]
"""
import argparse
import glob
import json
import os

import core

RULES = core.RULES


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--table", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--new-cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--all", action="store_true", help="refit every model, not only the aliased ones")
    ap.add_argument("--n-jobs", type=int, default=32)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    if os.path.exists(args.out):
        raise SystemExit("%s exists" % args.out)
    ledgers = {os.path.basename(os.path.dirname(p)): [json.loads(x) for x in open(p)]
               for p in sorted(glob.glob(os.path.join(args.runs, "**", "ledger.jsonl"), recursive=True))}
    roots = {r[0]["args"]["root"] for r in ledgers.values()}
    if len(roots) != 1:
        raise SystemExit("one stage (one root) at a time")
    root = roots.pop()
    old = core.Bench(args.table, args.cache, args.n_jobs, root, args.smoke, legacy_ids=True)
    new = core.Bench(args.table, args.new_cache, args.n_jobs, root, args.smoke, legacy_ids=False)
    years = core.SEARCH_YEARS + core.PROMO_YEARS

    orders = {}                                    # feature set -> the distinct orders it was evaluated in
    def note(exprs):
        keys = tuple(old.expr_column(e)[0] for e in exprs)
        orders.setdefault(frozenset(keys), set()).add(keys)
    for recs in ledgers.values():
        for r in recs:
            if r["type"] == "proposal" and r["reject"] is None:
                note(r["parent"]), note(r["parent"] + [f["expr"] for f in r["features"]])
            elif r["type"] == "head_test":
                note(r["head"])
    aliased = {k for k, v in orders.items() if len(v) > 1}

    def losses(exprs):
        key = frozenset(old.expr_column(e)[0] for e in exprs)
        if exprs and (args.all or key in aliased):
            return new.losses(exprs, years), True
        return old.losses(exprs, years), False     # one order only: the cached fit is the recorded model

    out = {"root": root, "feature_sets": len(orders), "aliased_feature_sets": len(aliased), "refit_all": args.all, "runs": {}}
    tot = {"proposals": 0, "touched": 0, "verdict_changes": {r: 0 for r in RULES}, "adoption_changes": 0}
    for run, recs in ledgers.items():
        s0, promo = recs[0]["sigma0"], not recs[0]["args"]["no_promotion"]
        if not promo:
            continue
        info = {"touched": 0, "verdict_changes": [], "adoption_changes": [], "max_abs_change_promo_mean": 0.0}
        deployed = {r: [] for r in RULES}
        rounds = sorted({r["round"] for r in recs if r["type"] == "proposal"})
        for rnd in rounds:
            ps = [r for r in recs if r["type"] == "proposal" and r["round"] == rnd and r["reject"] is None]
            fixed = []
            for p in ps:
                (par, t1), (ch, t2) = losses(p["parent"]), losses(p["parent"] + [f["expr"] for f in p["features"]])
                gs, gp = old.gain(par, ch, "search"), old.gain(par, ch, "promo")
                fixed.append((p, gs))
                tot["proposals"] += 1
                if t1 or t2:
                    info["touched"] += 1
                    info["max_abs_change_promo_mean"] = max(info["max_abs_change_promo_mean"], abs(gp["mean"] - p["promo"]["mean"]))
                v = core.verdicts(gp, s0)
                for rule in RULES:
                    if v[rule] != p["accept"][rule]:
                        tot["verdict_changes"][rule] += 1
                        info["verdict_changes"].append({"round": rnd, "index": p["index"], "rule": rule, "stored": p["accept"][rule],
                                                        "stored_lower95": p["promo"]["lower95"], "corrected_lower95": gp["lower95"]})
            best = max(fixed, key=lambda x: x[1]["mean"], default=None)
            was = next((p for p in ps if p.get("adopted")), None)
            now = best[0] if best and best[1]["mean"] > 0 else None
            if (was is None) != (now is None) or (was is not None and was["index"] != now["index"]):
                tot["adoption_changes"] += 1
                info["adoption_changes"].append({"round": rnd, "stored": was and was["index"], "corrected": now and now["index"]})
            t = next((r for r in recs if r["type"] == "head_test" and r["round"] == rnd), None)
            if t:                                      # recorded path; corrected numbers
                nl = losses(t["head"])[0]
                for rule in RULES:
                    if core.verdicts(old.gain(losses(deployed[rule])[0], nl, "promo"), s0)[rule]:
                        deployed[rule] = list(t["head"])
        summ = recs[-1]["deployed"]
        info["deployed_moved"] = {rule: {"stored": bool(summ[rule]["features"]), "corrected": bool(deployed[rule]),
                                         "same_head": summ[rule]["features"] == deployed[rule]} for rule in RULES}
        tot["touched"] += info["touched"]
        out["runs"][run] = info
    out["totals"] = tot
    for prop in ("llm", "random"):
        rs = [v for k, v in out["runs"].items() if "_%s_" % prop in k]
        out["rule_F_runs_moved_" + prop] = {"stored": sum(r["deployed_moved"]["F"]["stored"] for r in rs),
                                            "corrected": sum(r["deployed_moved"]["F"]["corrected"] for r in rs), "runs": len(rs)}
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "runs"}, indent=1))
    for run, info in out["runs"].items():
        if info["verdict_changes"] or info["adoption_changes"] or not all(v["same_head"] for v in info["deployed_moved"].values()):
            print(run, json.dumps({k: info[k] for k in ("touched", "verdict_changes", "adoption_changes")}),
                  {r: v for r, v in info["deployed_moved"].items() if not v["same_head"]})


if __name__ == "__main__":
    main()
