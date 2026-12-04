"""Collect the runs of one stage: python summarize.py <out root> <R1|R2>"""
import glob
import json
import os
import sys

import root_gate

out, root = sys.argv[1], sys.argv[2]
root_gate.assert_not_voided(out)
root_gate.verify_ledger_paths(sorted(glob.glob(os.path.join(out, "loop_%s_*" % root, "ledger.jsonl"))))
res = {}
for prop in ("llm", "random"):
    summaries = sorted(glob.glob(os.path.join(out, "loop_%s_%s_*" % (root, prop), "summary.json")))
    runs = [json.load(open(p)) for p in summaries]
    acc = {r: {"proposals": 0, "accepted": 0} for r in ("F", "naive", "ttest", "sign")}
    for p in [os.path.join(os.path.dirname(s), "ledger.jsonl") for s in summaries]:
        for line in open(p):
            rec = json.loads(line)
            if rec["type"] == "proposal" and rec.get("accept"):
                for r, ok in rec["accept"].items():
                    acc[r]["proposals"] += 1
                    acc[r]["accepted"] += int(ok)
    res[prop] = {"runs": len(runs), "spend_usd": sum(r["spend_usd"] for r in runs),
                 "returned": sum(r["returned"] for r in runs), "valid": sum(r["valid"] for r in runs),
                 "sigma0": sorted({r["sigma0"] for r in runs}), "per_proposal": acc,
                 "deployed": {rule: {"runs_moved": sum(bool(r["deployed"][rule]["features"]) for r in runs),
                                     "promo_gain_over_root": [r["deployed"][rule]["promo_gain_over_root"] for r in runs]}
                              for rule in ("F", "naive", "ttest", "sign")}}
print(json.dumps(res, indent=1))
print("\nGate 3 reading (%s, llm, rule F): deployed head moved in %d of %d runs"
      % (root, res["llm"]["deployed"]["F"]["runs_moved"], res["llm"]["runs"]))
