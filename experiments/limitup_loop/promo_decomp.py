"""Descriptive diagnostic (no fits, no selection): why is the gain of the human feature set over Alpha158 unstable on
2024-2025? Decomposes the cached per-event loss difference (R1 root minus R2 root) by year, quarter and day.

  python promo_decomp.py <events_frozen.parquet> <stage C loop_cache>
"""
import json
import sys

import numpy as np
import pandas as pd

import core

r1 = core.Bench(sys.argv[1], sys.argv[2], 1, "R1", legacy_ids=True)
r2 = core.Bench(sys.argv[1], sys.argv[2], 1, "R2", legacy_ids=True)
ev = pd.read_parquet(sys.argv[1]).sort_values(["trade_date", "ts_code"]).reset_index(drop=True)
date = ev["trade_date"].to_numpy(str)[r1.rows]
out = {}
for Y in core.SEARCH_YEARS + core.PROMO_YEARS:
    import os
    for b in (r1, r2):
        if not os.path.exists(os.path.join(sys.argv[2], "%s_%d.npy" % (b.model_id([], core.SEEDS), Y))):
            raise SystemExit("root losses for %d are not in this cache; nothing is fitted here" % Y)
    a, b = r1.losses([], (Y,))[Y], r2.losses([], (Y,))[Y]
    d, dt = a - b, date[r1.split[Y][1]]
    daily = pd.Series(d).groupby(dt).sum()
    days = sorted(set(ev["trade_date"][ev["year"] == Y]))
    s = daily.reindex(days).fillna(0.0).to_numpy() * len(days) / len(d)
    mean, se = core.hac(s)
    order = daily.sort_values()
    out[Y] = {"events": int(len(d)), "mean": mean, "se": se, "z": mean / se, "sum": float(d.sum()),
              "by_quarter": {q: float(v) for q, v in pd.Series(d).groupby([x[:4] + "Q" + str((int(x[4:6]) - 1) // 3 + 1) for x in dt]).mean().items()},
              "worst_days": [{"date": k, "sum": float(v), "events": int((dt == k).sum())} for k, v in order.head(8).items()],
              "best_days": [{"date": k, "sum": float(v), "events": int((dt == k).sum())} for k, v in order.tail(5).items()],
              "sum_without_worst_5_days": float(d.sum() - order.head(5).sum()),
              "event_loss_diff_quantiles": {str(q): float(np.quantile(d, q)) for q in (0.001, 0.01, 0.5, 0.99, 0.999)},
              "r2_root_max_event_loss": float(b.max()), "r1_root_max_event_loss": float(a.max())}
print(json.dumps(out, indent=1))
