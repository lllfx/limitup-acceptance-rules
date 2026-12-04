"""Diagnostic only: is a refit of the same model on the same data bit-identical?

Follows the 2025 mismatch between decision_c2_001 and the threshold column of decision_c2_002 (same code, same
inputs, different full-model summary). Fits the hold model (next_intraday, all feature groups) for one test year
several times per seed, with the default thread pool and with one thread, and compares per-event predictions.
No frozen output is touched and nothing here feeds a go/no-go.

  python determinism_check.py --raw <raw> --out <new dir> [--year 2025] [--repeats 3]
"""
import argparse
import hashlib
import json
import os

import numpy as np
from threadpoolctl import threadpool_info, threadpool_limits

from decision_pilot import split
from limitup_pilot import HARD_END, HOLD_GROUPS, SEEDS, build_events, fit_predict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--year", type=int, default=2025)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--first-train", default="20200301")
    ap.add_argument("--no-alpha158", action="store_true", help="smoke tests only")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=False)
    groups = dict(HOLD_GROUPS)
    if args.no_alpha158:
        groups.pop("alpha158")
    ev, _ = build_events(args.raw, "20200101", HARD_END, not args.no_alpha158, keep_suspended=True, contract="v2")
    data = ev[ev["hold_sample"] & ev["next_intraday"].notna()]
    tr, te = split(data, args.year, args.first_train)
    cols = [c for g in groups.values() for c in g]
    rows = []
    for threads in ("default", 1):
        for seed in SEEDS:
            preds = []
            for _ in range(args.repeats):
                if threads == 1:
                    with threadpool_limits(limits=1):
                        preds.append(fit_predict("ret", cols, tr, te, "next_intraday", seed=seed))
                else:
                    preds.append(fit_predict("ret", cols, tr, te, "next_intraday", seed=seed))
            p = np.array(preds)
            rows.append({"threads": threads, "seed": seed,
                         "sha256": [hashlib.sha256(x.tobytes()).hexdigest()[:16] for x in p],
                         "max_abs_diff": float(np.abs(p - p[0]).max()),
                         "events_with_any_diff": int((np.abs(p - p[0]).max(axis=0) > 0).sum()),
                         "decision_flips_vs_first": [int(((x > 0) != (p[0] > 0)).sum()) for x in p]})
            print(rows[-1])
    info = {"year": args.year, "train": len(tr), "test": len(te), "features": len(cols),
            "threadpools": threadpool_info(), "env": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS")},
            "rows": rows}
    with open(os.path.join(args.out, "determinism.json"), "w") as f:
        json.dump(info, f, indent=1)


if __name__ == "__main__":
    main()
