"""Addendum A2: acceptance rules from the neighbouring literature, evaluated on losses already in the cache
(plan: docs/limitup/RULES_EXT_PLAN_20261117.md). Nothing is fitted: a missing cache file stops the script.

Rules added to the four frozen ones (F, naive, ttest, sign) and the two comparison rules (hac, hac_bonf48):
  sign_day      one-sided exact sign test over promotion-window days, level 5% (the day-level McNemar test)
  pace_day      PACE (Shawn 2026) with the day as the paired unit: wealth starts at 1, is multiplied by 1.5 on a
                day the child wins and by 0.5 on a day it loses, days in calendar order; accept iff the wealth
                ever reaches 20 (alpha 0.05, bet 0.5, as published)
  pace_day_l20  the same with bet 0.2 (secondary)
  pace_event    PACE as published, with the event as the paired unit, events in table order
  confirm       select-then-confirm (Hu and Tang 2026) adapted to the windows: the candidate was chosen on the
                search window; accept iff its mean gain is positive in 2024 and in 2025 separately

  python rules_ext.py single <events.parquet> <known-truth cache> <calibration out dir> [...]  > single.json
  python rules_ext.py loops  <events.parquet> <cache> <dir holding run directories> [--legacy-ids]  > loops.json
"""
import glob
import itertools
import json
import os
import sys

import numpy as np
from scipy.stats import binomtest

import core

ALPHA = 0.05
FROZEN = core.RULES
NEW = ("sign_day", "pace_day", "pace_day_l20", "pace_event", "confirm")


def cached(b, exprs, years, seeds=None):
    """Bench.losses, but a cache miss is an error instead of a fit."""
    mid = b.model_id(exprs, b.seeds if seeds is None else seeds)
    for Y in years:
        if not os.path.exists(os.path.join(b.cache, "%s_%d.npy" % (mid, Y))):
            raise SystemExit("not in the cache (nothing is fitted here): %s %s year %d" % (b.root, list(exprs)[-3:], Y))
    return b.losses(exprs, years, seeds)


def eprocess(wins, bet):
    """True iff the betting wealth ever reaches 1/ALPHA; wins is a boolean sequence of discordant pairs in order."""
    if len(wins) == 0:
        return False
    return bool(np.cumsum(np.where(wins, np.log1p(bet), np.log1p(-bet))).max() >= np.log(1 / ALPHA))


def judge(b, parent, child, s0):
    years, didx, n_days, _ = b.window["promo"]
    g = b.gain(parent, child, "promo")
    v = core.verdicts(g, s0)
    v["hac"] = bool(g["lower95"] > 0)
    v["hac_bonf48"] = bool(g["mean"] - 3.08 * g["se"] > 0)
    d = np.concatenate([parent[Y] for Y in years]) - np.concatenate([child[Y] for Y in years])
    series = np.bincount(didx, weights=d, minlength=n_days)
    nz = series[series != 0]                                   # days without events, and exact ties, are discarded
    v["sign_day"] = bool(len(nz) and binomtest(int((nz > 0).sum()), len(nz), 0.5, alternative="greater").pvalue < ALPHA)
    v["pace_day"] = eprocess(nz > 0, 0.5)
    v["pace_day_l20"] = eprocess(nz > 0, 0.2)
    ev = d[d != 0]
    v["pace_event"] = eprocess(ev > 0, 0.5)
    v["confirm"] = bool(all(float((parent[Y] - child[Y]).mean()) > 0 for Y in years))
    return g, v


def rate(vs):
    return {n: [int(sum(v[n] for v in vs)), len(vs)] for n in vs[0]} if vs else {}


def single(table, cache, dirs):
    out = {}
    for d in dirs:
        meta = json.load(open(os.path.join(d, "meta.json")))
        root, s0 = meta["root"], meta["sigma0"]
        b = core.Bench(table, cache, 1, root, SMOKE, planted=True)
        base = cached(b, [], core.PROMO_YEARS)
        groups, mismatch, sets = {}, [], [core.SEEDS]
        for line in open(os.path.join(d, "edits.jsonl")):
            r = json.loads(line)
            if r["kind"] == "seed_null":
                k = int(r["name"].split("_")[1])
                sets.append(tuple(range(5 * k, 5 * k + 5)))
                child = cached(b, [], core.PROMO_YEARS, sets[-1])
            else:
                child = cached(b, [r["name"]], core.PROMO_YEARS)
            g, v = judge(b, base, child, s0)
            if abs(g["mean"] - r["promo"]["mean"]) > 1e-12 or any(v[n] != core.verdicts(r["promo"], s0)[n] for n in FROZEN):
                mismatch.append(r["name"])
            groups.setdefault(r["kind"] if r["kind"] != "planted" else "planted_%02d" % r["strength"], []).append(v)
        L = [cached(b, [], core.PROMO_YEARS, s) for s in sets]
        pairs = [judge(b, L[i], L[j], s0)[1] for i, j in itertools.permutations(range(len(sets)), 2)]
        out[root] = {"sigma0": s0, "accepted": {k: rate(v) for k, v in groups.items()},
                     "seed_pairs": rate(pairs), "records_not_reproduced": mismatch}
    return out


def loops(table, cache, runs, legacy):
    benches, cells, bad = {}, {}, []
    for p in sorted(glob.glob(os.path.join(runs, "**", "ledger.jsonl"), recursive=True)):
        recs = [json.loads(x) for x in open(p)]
        if recs[-1]["type"] != "summary" or recs[0]["sigma0"] is None:
            continue
        a, s0 = recs[0]["args"], recs[0]["sigma0"]
        if (a.get("task", "hold"), a.get("fit", "hgb")) != ("hold", "hgb"):
            continue
        planted = a["proposer"] == "planted"
        key = (a["root"], planted)
        if key not in benches:
            benches[key] = core.Bench(table, cache, 1, a["root"], SMOKE, legacy_ids=legacy, planted=planted)
        b = benches[key]
        root_l = cached(b, [], core.PROMO_YEARS)
        deployed = {n: [] for n in FROZEN + ("hac",) + NEW}
        moves = {n: 0 for n in deployed}
        for t in (r for r in recs if r["type"] == "head_test"):
            new = cached(b, t["head"], core.PROMO_YEARS)
            for n in deployed:
                v = judge(b, cached(b, deployed[n], core.PROMO_YEARS), new, s0)[1][n]
                if n in FROZEN and v != t["tests"][n]["accepted"]:
                    bad.append("%s round %d rule %s" % (p, t["round"], n))
                if v:
                    deployed[n], moves[n] = list(t["head"]), moves[n] + 1
        cell = cells.setdefault("%s/%s%s" % (a["root"], a["proposer"], "%02d" % a["strength"] if planted else ""), {})
        for n, feats in deployed.items():
            c = cell.setdefault(n, {"runs": 0, "moved": 0, "moves": [], "signal": [], "noise": [], "gain": []})
            c["runs"] += 1
            c["moved"] += bool(feats)
            c["moves"].append(moves[n])
            c["signal"].append(sum(e.startswith("zs") for e in feats))
            c["noise"].append(sum(e.startswith("zn") for e in feats))
            c["gain"].append(b.gain(root_l, cached(b, feats, core.PROMO_YEARS), "promo")["mean"])
    out = {k: {n: {"runs": c["runs"], "runs_moved": c["moved"], "mean_moves": float(np.mean(c["moves"])),
                   "mean_signal_columns": float(np.mean(c["signal"])), "mean_noise_columns": float(np.mean(c["noise"])),
                   "mean_promo_gain_over_root": float(np.mean(c["gain"]))} for n, c in cell.items()}
           for k, cell in sorted(cells.items())}
    return {"cells": out, "frozen_tests_not_reproduced": bad}


if __name__ == "__main__":
    SMOKE = "--smoke" in sys.argv                     # synthetic tables only
    sys.argv = [x for x in sys.argv if x != "--smoke"]
    if len(sys.argv) >= 5 and sys.argv[1] == "single":
        res = single(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif len(sys.argv) >= 5 and sys.argv[1] == "loops":
        res = loops(sys.argv[2], sys.argv[3], sys.argv[4], "--legacy-ids" in sys.argv[5:])
    else:
        raise SystemExit(__doc__)
    print(json.dumps(res, indent=1))
