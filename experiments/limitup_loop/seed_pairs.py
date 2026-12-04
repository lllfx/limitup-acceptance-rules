"""Known-truth addendum A1: acceptance rates on seed nulls without a shared reference fit.

calibrate_rules.py compares every seed null with the same root fit (seeds 0-4), so all 40 comparisons share that
fit's luck. Here every pair of the 41 available seed sets (the root's and the 40 nulls) is compared in both
directions, using only losses already in the cache. Nothing is fitted.

  python seed_pairs.py <events.parquet> <known-truth cache> R1 [R2]
"""
import itertools
import json
import os
import sys

import numpy as np

import core
from calibrate_rules import rules

out = {}
for root in sys.argv[3:]:
    b = core.Bench(sys.argv[1], sys.argv[2], 1, root, planted=True)
    sets = [core.SEEDS] + [tuple(range(5 * k, 5 * k + 5)) for k in range(100, 140)]
    for s in sets:
        for Y in core.PROMO_YEARS:
            if not os.path.exists(os.path.join(sys.argv[2], "%s_%d.npy" % (b.model_id([], s), Y))):
                raise SystemExit("%s: seed set %s not in the cache; nothing is fitted here" % (root, s[0]))
    L = [b.losses([], core.PROMO_YEARS, s) for s in sets]
    s0 = b.sigma0()[0]
    g = [b.gain(L[i], L[j], "promo") for i, j in itertools.permutations(range(len(sets)), 2)]
    names = list(rules(g[0], s0))
    means = np.array([x["mean"] for x in g])
    out[root] = {"pairs": len(g), "sigma0": s0, "sd_of_pair_gain": float(means.std()),
                 "rate": {n: float(np.mean([rules(x, s0)[n] for x in g])) for n in names},
                 "against_root_fit_only": {n: float(np.mean([rules(b.gain(L[0], L[j], "promo"), s0)[n] for j in range(1, len(sets))])) for n in names}}
print(json.dumps(out, indent=1))
