"""Seal decision with order-level fills from the limit tape (stage 2b''; plan: docs/limitup/STAGE2B_TAPE_PLAN_20261115.md).

Same models, threshold rule, statistics and seeds as decision_pilot.py; only the fill of each order changes: it is
read from fills.csv (limit_tape.py, rules r4) instead of being assumed. Sample: Shenzhen main board, contract v2.

  python decision_tape.py --raw <raw> --fills <dir>/fills.csv --out <new dir> --test-years 2023
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "limitup_pilot"))
from decision_pilot import COST, QUANTILE, SCENARIOS, fill_weights, split, variants      # noqa: E402
from limitup_pilot import (CONTRACT_REPORT, HARD_END, SEAL_GROUPS, SEEDS, build_events, fit_predict,   # noqa: E402
                           restrict_market)

LATENCIES = (10, 50, 200, 1000)
PRIMARY = "ms50_und0"


def tape_fills(path):
    """(trade_date, ts_code) -> filled per latency; -1 marks an undetermined order."""
    f = pd.read_csv(path, dtype={"trade_date": str, "ts_code": str})
    if f["trade_date"].max() > HARD_END:
        raise SystemExit("fills.csv contains days after %s" % HARD_END)
    if set(f["latency_ms"].unique()) != set(LATENCIES):
        raise SystemExit("fills.csv must hold exactly the latencies %s" % (LATENCIES,))
    if not f["filled"].isin([-1, 0, 1]).all() or f.duplicated(["trade_date", "ts_code", "latency_ms"]).any():
        raise SystemExit("fills.csv: filled must be -1/0/1 and keys unique")
    return f.pivot(index=["trade_date", "ts_code"], columns="latency_ms", values="filled")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--fills", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", default="20200101")
    ap.add_argument("--end", default=HARD_END)
    ap.add_argument("--first-train", default="20200301")
    ap.add_argument("--test-years", required=True, help="years fully covered by the tape")
    ap.add_argument("--seeds", default=",".join(map(str, SEEDS)), help="smoke tests only; the run uses five")
    ap.add_argument("--no-alpha158", action="store_true", help="smoke tests only")
    args = ap.parse_args()
    if args.end > HARD_END:
        raise SystemExit("refusing to read past %s" % HARD_END)
    seeds = [int(x) for x in args.seeds.split(",")]
    if len(seeds) < 2:
        raise SystemExit("at least two seeds are needed")
    groups = dict(SEAL_GROUPS)
    if args.no_alpha158:
        groups.pop("alpha158")
    os.makedirs(args.out, exist_ok=False)
    fills = tape_fills(args.fills)
    ev, days = build_events(args.raw, args.start, args.end, not args.no_alpha158, keep_suspended=True, contract="v2")
    ev = restrict_market(ev, "szmain")
    names = (["ms%d_und0" % m for m in LATENCIES] + ["ms%d_und1" % m for m in LATENCIES] + list(SCENARIOS))
    rows = []
    for year in [int(y) for y in args.test_years.split(",")]:
        tr, te_all = split(ev, year, args.first_train)
        ctr, cte = split(ev, year - 1, args.first_train)
        key = pd.MultiIndex.from_frame(te_all[["trade_date", "ts_code"]])
        has = key.isin(fills.index)
        te = te_all[has]
        if min(len(tr), len(ctr)) < 2000 or min(len(te), len(cte)) < 500:
            raise SystemExit("year %d: too few events (train %d, calibration %d/%d, test %d)"
                             % (year, len(tr), len(ctr), len(cte), len(te)))
        f = fills.reindex(pd.MultiIndex.from_frame(te[["trade_date", "ts_code"]]))[list(LATENCIES)].to_numpy()
        w = np.column_stack([np.where(f < 0, 0.0, f), np.where(f < 0, 1.0, f), fill_weights(te)]).astype(float)
        ydays = [d for d in days if d[:4] == str(year)]
        didx = te["trade_date"].map({d: i for i, d in enumerate(ydays)}).to_numpy()
        payoff = te["seal_ret"].to_numpy(float) - COST
        lo, hi = np.quantile(tr["seal_ret"].to_numpy(float) - COST, [0.01, 0.99])
        contrib = {"raw": w * payoff[:, None], "winsor": w * np.clip(payoff, lo, hi)[:, None]}
        for score, (kind, target) in {"payoff": ("ret", "seal_ret"), "p_seal": ("bin", "sealed")}.items():
            def decide(cols):
                per_seed = []
                for s in seeds:
                    thr = np.quantile(fit_predict(kind, cols, ctr, cte, target, seed=s), QUANTILE)
                    per_seed.append(fit_predict(kind, cols, tr, te, target, seed=s) >= thr)
                return np.array(per_seed)
            buy, summ = variants(decide, groups, didx, len(ydays), contrib, names)
            rec = {"task": "seal", "score": score, "year": year, "test_days": len(ydays),
                   "events_daily_sample": int(len(te_all)), "events_with_tape_order": int(len(te)),
                   "events_without_tape_order": int((~has).sum()),
                   "undetermined": {int(m): int((f[:, j] < 0).sum()) for j, m in enumerate(LATENCIES)},
                   "sealed_share_all": float(te_all["sealed"].mean()), "sealed_share_with_order": float(te["sealed"].mean()),
                   "orders_per_seed": float(buy.sum(axis=1).mean()),
                   "fill_rate": {n: float((buy * w[:, j]).sum() / max(buy.sum(), 1)) for j, n in enumerate(names)},
                   "fill_rate_all_events": {n: float(w[:, j].mean()) for j, n in enumerate(names)},
                   "net_payoff_per_fill": {n: float((buy * contrib["raw"][:, j]).sum() / max((buy * w[:, j]).sum(), 1e-9))
                                           for j, n in enumerate(names)},
                   "net_payoff_per_fill_all_events": {n: float(contrib["raw"][:, j].sum() / max(w[:, j].sum(), 1e-9))
                                                      for j, n in enumerate(names)}}
            rec.update(summ)
            rows.append(rec)
    with open(os.path.join(args.out, "decision_tape.json"), "w") as fh:
        json.dump({"note": "seal decision with tape fills; development data only", "primary": PRIMARY, "seeds": seeds,
                   "cost": COST, "quantile": QUANTILE, "contract": dict(CONTRACT_REPORT), "results": rows}, fh, indent=1)
    print("seal decision, tape fills: level of sel (mean, z); primary column %s, primary score payoff" % PRIMARY)
    for r in rows:
        print("%d %-7s orders %.0f  " % (r["year"], r["score"], r["orders_per_seed"]) + "  ".join(
            "%s %+.4f (%+.1f) fill %.2f net %+.2f%%" % (n, r["sel"][n]["level"]["mean"], r["sel"][n]["level"]["z"],
                                                      r["fill_rate"][n], 100 * r["net_payoff_per_fill"][n])
            for n in ("ms50_und0", "ms50_und1", "ms1000_und0", "optimistic", "pessimistic")))
        print("     edits (z, %s): " % PRIMARY + "  ".join("%s %+.1f" % (g, v["z"]) for g, v in r["sel"][PRIMARY]["edits"].items()))


if __name__ == "__main__":
    main()
