"""Known headroom of R1: promotion-window gain of the R2 root (pilot's full hold model) over the R1 root (Alpha158 only).
Report only; uses the same fits and cache as the loop.   python headroom.py <events.parquet> <cache dir>"""
import json
import sys

import core

task, fit = (sys.argv[3:5] + ["hold", "hgb"])[:2] if len(sys.argv) >= 5 else ("hold", "hgb")      # optional: <task> <fit>
r1 = core.Bench(sys.argv[1], sys.argv[2], 32, "R1", task=task, model=fit)
r2 = core.Bench(sys.argv[1], sys.argv[2], 32, "R2", task=task, model=fit)
import root_gate
root_gate.verify(r1)
root_gate.verify(r2)
years = core.SEARCH_YEARS + core.PROMO_YEARS
a, b = r1.losses([], years), r2.losses([], years)
out = {w: {k: v for k, v in r1.gain(a, b, w).items() if k in ("mean", "se", "z", "lower95")} for w in ("search", "promo")}
out["task"], out["fit"], out["sigma0_R1"], out["sigma0_R2"] = task, fit, r1.sigma0()[0], r2.sigma0()[0]
print(json.dumps(out, indent=1))
