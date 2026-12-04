"""Section 14 of docs/limitup/GENERALIZATION_PLAN_20261117.md: how much does a root model's promotion-window loss move
when its inputs change in the last bits, and what would rule F have deployed with that noise in its line?

  python perturb_noise.py <events.parquet> <cache dir of the setting> <hold|seal> <model> <R1|R2> <setting dir with the runs>

1. Refit the root 8 times on inputs multiplied elementwise by 1 + 1e-15 * z, z standard normal (generator seeded 1..8),
   with the registered seeds; sigma_p is the RMS of the promotion-window gains against the cached, unperturbed root.
2. Replay rule F in every finished ledger of this root from cached losses only (no fit), with the line delta + 2 * s for
   s = the ledger's sigma0 (as registered) and s = max(sigma0, sigma_p), and count the runs whose deployed head moved.
Development data only. A model missing from the cache stops the script. Nothing is written but the JSON on stdout.
"""
import glob
import json
import os
import sys

import numpy as np

import core
from rules_ext import cached


def loss(p, y):
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


if __name__ == "__main__":
    if len(sys.argv) < 7:
        raise SystemExit(__doc__)
    table, cache, task, model, root, runs = sys.argv[1:7]
    smoke = "--smoke" in sys.argv                         # synthetic tables only
    b = core.Bench(table, cache, 1, root, smoke, task=task, model=model, planted="--planted" in sys.argv)
    base = cached(b, [], core.PROMO_YEARS)
    X, gains = b.matrix([]), []
    for k in range(1, 9):
        Xk = X * (1.0 + 1e-15 * np.random.default_rng(k).standard_normal(X.shape))
        pert = {}
        for Y in core.PROMO_YEARS:
            tr, te = b.split[Y]
            pert[Y] = np.mean([loss(core._fit(Xk[tr], b.y[tr], Xk[te], s, model, root), b.y[te]) for s in b.seeds], axis=0)
        gains.append(b.gain(base, pert, "promo")["mean"])
    sigma_p = float(np.sqrt(np.mean(np.square(gains))))
    out = {"task": task, "model": model, "root": root, "perturbed_gains": gains, "sigma_p": sigma_p, "cells": {}}
    for p in sorted(glob.glob(os.path.join(runs, "**", "ledger.jsonl"), recursive=True)):
        recs = [json.loads(x) for x in open(p)]
        a = recs[0].get("args", {})
        if recs[-1]["type"] != "summary" or a.get("root") != root or recs[0]["sigma0"] is None:
            continue
        s0 = recs[0]["sigma0"]
        cell = out["cells"].setdefault(a["proposer"], {"runs": 0, "sigma0": s0, "moved_registered": 0, "moved_with_sigma_p": 0,
                                                       "ledger_disagrees": []})
        cell["runs"] += 1
        for name, s in (("moved_registered", s0), ("moved_with_sigma_p", max(s0, sigma_p))):
            deployed = []
            for t in (r for r in recs if r["type"] == "head_test"):
                g = b.gain(cached(b, deployed, core.PROMO_YEARS), cached(b, t["head"], core.PROMO_YEARS), "promo")
                ok = core.verdicts(g, s)["F"]
                if name == "moved_registered" and ok != t["tests"]["F"]["accepted"]:
                    cell["ledger_disagrees"].append("%s round %d" % (os.path.basename(os.path.dirname(p)), t["round"]))
                if ok:
                    deployed = list(t["head"])
            cell[name] += bool(deployed)
    print(json.dumps(out, indent=1))
