"""Known-truth calibration of the acceptance rules, part 1: single edits against the root
(plan: docs/limitup/KNOWN_TRUTH_PLAN_20261117.md). Development data only; no proposer model, no cost.

For one root, fits and compares with the root:
  seed nulls     the root refitted with other seed sets (true gain exactly 0)
  noise nulls    the root plus one unit-normal noise column zn_<j> (true gain <= 0)
  planted edits  the root plus one column zs<pp>_<j> = s*(y - mean y) + noise, strengths s = pp/100

  python calibrate_rules.py --table <events.parquet> --cache <new dir> --out <new dir> --root R1
then
  python calibrate_rules.py --summarize <out dir of R1> <out dir of R2>
"""
import argparse
import json
import os
import sys

import numpy as np

import core

STRENGTHS = (5, 10, 15, 20, 30)
N_NULL, N_SEED, N_PLANT = 200, 40, 30
C_GRID = [0.0, 0.0005, 0.001, 0.0015, 0.002, 0.003, 0.004]


def run(args):
    os.makedirs(args.out, exist_ok=False)
    b = core.Bench(args.table, args.cache, args.n_jobs, args.root, args.smoke, planted=True)
    years = core.SEARCH_YEARS + core.PROMO_YEARS
    root = b.losses([], years)
    s0, _ = b.sigma0()
    n_null, n_seed, n_plant = (9, 1, 1) if args.smoke else (N_NULL, N_SEED, N_PLANT)
    with open(os.path.join(args.out, "edits.jsonl"), "w") as f:
        def emit(kind, name, strength, child):
            rec = {"kind": kind, "name": name, "strength": strength,
                   "search": b.gain(root, child, "search"), "promo": b.gain(root, child, "promo")}
            rec["promo_by_year"] = {str(Y): float((root[Y] - child[Y]).mean()) for Y in core.PROMO_YEARS}
            f.write(json.dumps(rec) + "\n")
            f.flush()
        for k in range(100, 100 + n_seed):
            emit("seed_null", "seeds_%d" % k, 0, b.losses([], years, tuple(range(5 * k, 5 * k + 5))))
        for j in range(n_null):
            emit("noise_null", "zn_%d" % j, 0, b.losses(["zn_%d" % j], years))
        for pp in STRENGTHS:
            for j in range(n_plant):
                name = "zs%02d_%d" % (pp, j)
                emit("planted", name, pp, b.losses([name], years))
    with open(os.path.join(args.out, "meta.json"), "w") as f:
        json.dump({"root": args.root, "sigma0": s0, "delta": core.DELTA, "threshold_F": core.DELTA + 2 * s0,
                   "rows": len(b.rows), "base_rate": float(b.y.mean())}, f, indent=1)
    print("done", args.root, "sigma0 %.6f" % s0)


def rules(g, s0):
    v = core.verdicts(g, s0)
    v["hac"] = g["lower95"] > 0                                  # HAC test without the noise margin
    v["hac_bonf48"] = g["mean"] - 3.08 * g["se"] > 0             # one-sided 5% split over the 48 proposals of a run
    return v


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [float(c - h), float(c + h)]


def summarize(dirs):
    out = {}
    for d in dirs:
        meta = json.load(open(os.path.join(d, "meta.json")))
        recs = [json.loads(x) for x in open(os.path.join(d, "edits.jsonl"))]
        s0, res = meta["sigma0"], {"meta": meta, "groups": {}, "threshold_curve": {}, "selection": {}}
        groups = {"seed_null": [r for r in recs if r["kind"] == "seed_null"],
                  "noise_null": [r for r in recs if r["kind"] == "noise_null"]}
        for pp in STRENGTHS:
            groups["planted_%02d" % pp] = [r for r in recs if r["strength"] == pp]
        names = list(rules(recs[0]["promo"], s0))
        for g, rs in groups.items():
            m = np.array([r["promo"]["mean"] for r in rs])
            acc = {n: int(sum(rules(r["promo"], s0)[n] for r in rs)) for n in names}
            res["groups"][g] = {"n": len(rs), "true_gain_estimate": float(m.mean()), "true_gain_se": float(m.std(ddof=1) / np.sqrt(len(m))),
                                "sd_of_measured_gain": float(m.std(ddof=1)), "mean_hac_se": float(np.mean([r["promo"]["se"] for r in rs])),
                                "search_gain_mean": float(np.mean([r["search"]["mean"] for r in rs])),
                                "accepted": acc, "rate": {n: acc[n] / len(rs) for n in names},
                                "rate_ci95": {n: wilson(acc[n], len(rs)) for n in names}}
        for c in C_GRID:      # accept iff the one-sided 95% lower bound exceeds c
            res["threshold_curve"]["%.4f" % c] = {g: float(np.mean([r["promo"]["lower95"] > c for r in rs])) for g, rs in groups.items()}
        # what the loop does: the best of eight by search-window gain, then one promotion test
        rng, nulls = np.random.default_rng(20261117), groups["noise_null"]
        for label, pool_real in [("all_null", None)] + [("one_planted_%02d" % pp, groups["planted_%02d" % pp]) for pp in STRENGTHS]:
            hit = {n: 0 for n in names}
            picked_real, B = 0, 2000
            for _ in range(B):
                cand = [nulls[i] for i in rng.choice(len(nulls), 8 if pool_real is None else 7, replace=False)]
                if pool_real is not None:
                    cand.append(pool_real[int(rng.integers(len(pool_real)))])
                best = max(cand, key=lambda r: r["search"]["mean"])
                if best["search"]["mean"] <= 0:
                    continue
                picked_real += best["kind"] == "planted"
                for n, ok in rules(best["promo"], s0).items():
                    hit[n] += ok
            res["selection"][label] = {"rounds": B, "picked_the_planted_edit": picked_real / B, "accepted_rate": {n: hit[n] / B for n in names}}
        out[meta["root"]] = res
    print(json.dumps(out, indent=1))
    for root, res in out.items():
        print("\n%s  sigma0 %.5f  rule-F threshold %.5f" % (root, res["meta"]["sigma0"], res["meta"]["threshold_F"]))
        print("%-12s %4s %9s  " % ("group", "n", "true gain") + "  ".join("%10s" % n for n in names))
        for g, r in res["groups"].items():
            print("%-12s %4d %+.5f  " % (g, r["n"], r["true_gain_estimate"]) + "  ".join("%9.1f%%" % (100 * r["rate"][n]) for n in names))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--summarize":
        summarize(sys.argv[2:])
    else:
        ap = argparse.ArgumentParser()
        ap.add_argument("--table", required=True)
        ap.add_argument("--cache", required=True)
        ap.add_argument("--out", required=True)
        ap.add_argument("--root", choices=("R1", "R2"), required=True)
        ap.add_argument("--n-jobs", type=int, default=48)
        ap.add_argument("--smoke", action="store_true")
        run(ap.parse_args())
