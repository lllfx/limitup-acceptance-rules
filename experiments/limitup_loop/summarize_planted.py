"""Known-truth calibration, part 2: loop runs fed by the planted proposal stream.
  python summarize_planted.py <out root with loop_<root>_planted<pp>_<i> directories>
For each root and strength: how often each rule moved its deployed head, how many times, and what it deployed
(planted signal columns against null columns)."""
import glob
import json
import os
import sys

import numpy as np

RULES = ("F", "naive", "ttest", "sign")
cells = {}
for p in sorted(glob.glob(os.path.join(sys.argv[1], "**", "ledger.jsonl"), recursive=True)):
    recs = [json.loads(x) for x in open(p)]
    if recs[0]["args"]["proposer"] != "planted" or recs[-1]["type"] != "summary":
        continue
    key = (recs[0]["args"]["root"], recs[0]["args"]["strength"])
    c = cells.setdefault(key, {"runs": 0, "explore_real": [], "explore_null": [],
                               **{r: {"moved": 0, "moves": [], "real": [], "null": [], "gain": []} for r in RULES}})
    c["runs"] += 1
    s = recs[-1]
    c["explore_real"].append(sum(e.startswith("zs") for e in s["head"]))
    c["explore_null"].append(sum(e.startswith("zn") for e in s["head"]))
    for r in RULES:
        feats = s["deployed"][r]["features"]
        c[r]["moved"] += bool(feats)
        c[r]["moves"].append(sum(t["tests"][r]["accepted"] for t in recs if t["type"] == "head_test"))
        c[r]["real"].append(sum(e.startswith("zs") for e in feats))
        c[r]["null"].append(sum(e.startswith("zn") for e in feats))
        c[r]["gain"].append(s["deployed"][r]["promo_gain_over_root"])
out = {}
print("%-4s %-8s %4s  %-6s %6s %6s %8s %8s %9s" % ("root", "strength", "runs", "rule", "moved", "moves", "planted", "null", "gain"))
for (root, pp), c in sorted(cells.items()):
    out["%s/%02d" % (root, pp)] = {"runs": c["runs"], "exploration_head_planted": float(np.mean(c["explore_real"])),
                                   "exploration_head_null": float(np.mean(c["explore_null"])),
                                   **{r: {"runs_moved": c[r]["moved"], "mean_moves": float(np.mean(c[r]["moves"])),
                                          "mean_planted_deployed": float(np.mean(c[r]["real"])), "mean_null_deployed": float(np.mean(c[r]["null"])),
                                          "runs_with_null_deployed": int(sum(x > 0 for x in c[r]["null"])),
                                          "mean_promo_gain": float(np.mean(c[r]["gain"]))} for r in RULES}}
    for r in RULES:
        o = out["%s/%02d" % (root, pp)][r]
        print("%-4s %-8s %4d  %-6s %6d %6.2f %8.2f %8.2f %+9.5f" % (root, "%.2f" % (pp / 100), c["runs"], r, o["runs_moved"], o["mean_moves"],
                                                                 o["mean_planted_deployed"], o["mean_null_deployed"], o["mean_promo_gain"]))
print(json.dumps(out, indent=1))
