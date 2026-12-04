"""Hold task, decision layer, second rule (stage 2b'): proportional sizing instead of a yes/no threshold.

Designed after the 2b results were seen (the threshold rule lost most of the forecast-layer confirmability),
registered before this script was run on market data.  One rule, one run.

Same events, features, model (regression on the next-day open-to-close return), seeds, test years and feature
groups as decision_pilot.py.  For every model variant the same predictions are scored three ways:
  forecast      squared error divided by the test-year label variance (the forecast layer)
  threshold     keep the position to the next close when the prediction is above zero (the 2b rule; this column
                must reproduce the 2b numbers)
  proportional  keep a share w = clip(0.5 + prediction / (2 x sd), 0, 1) of the position to the next close and sell
                the rest at the next open, sd = standard deviation of the label in the training period.
                The primary rule of this pilot.
Decision statistics are selection values as in decision_pilot.py: sum over the day's events of
(w - the model's mean w in the test year) x next-day open-to-close return.  proportional_winsor clips that return
at the 1% and 99% quantiles of the training period.
Usage:
  python decision_pilot_v2.py --raw /data/paper3/data/raw --out /data/paper3/limitup_pilot/decision_002
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

from decision_pilot import pnl_series, split, stats
from limitup_pilot import CONTRACT_REPORT, HARD_END, HOLD_GROUPS, SEEDS, build_events, fit_predict, restrict_market

LAYERS = ("forecast", "threshold", "proportional", "proportional_winsor")


def layer_series(layer, pred, r, r_w, sd, didx, n_days):
    """Daily series (seeds x days); larger is better in every layer."""
    if layer == "forecast":
        c = -((r[None, :] - pred) ** 2) / r.var()
    else:
        w = (pred > 0).astype(float) if layer == "threshold" else np.clip(0.5 + pred / (2 * sd), 0.0, 1.0)
        c = (w - w.mean(axis=1, keepdims=True)) * (r_w if layer.endswith("winsor") else r)[None, :]
    return np.array([pnl_series(didx, n_days, c[i][:, None])[:, 0] for i in range(len(c))])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", default="20200101")
    ap.add_argument("--end", default=HARD_END)
    ap.add_argument("--first-train", default="20200301")
    ap.add_argument("--test-years", default="2023,2024,2025")
    ap.add_argument("--seeds", default=",".join(map(str, SEEDS)), help="smoke tests only; the pilot uses five")
    ap.add_argument("--no-alpha158", action="store_true", help="smoke tests only")
    ap.add_argument("--market", choices=("all", "szmain"), default="all")
    ap.add_argument("--contract", choices=("v1", "v2"), default="v2",
                    help="label contract (see limitup_pilot.py); v1 reproduces the runs made before 2026-11-14")
    args = ap.parse_args()
    if args.end > HARD_END:
        raise SystemExit("refusing to read past %s: 2026 is reserved for the one-shot evaluation" % HARD_END)
    seeds = [int(x) for x in args.seeds.split(",")]
    if len(seeds) < 2:
        raise SystemExit("at least two seeds are needed")
    groups = dict(HOLD_GROUPS)
    if args.no_alpha158:
        groups.pop("alpha158")
    os.makedirs(args.out, exist_ok=False)
    ev, days = build_events(args.raw, args.start, args.end, not args.no_alpha158, keep_suspended=True,
                            contract=args.contract)
    ev = restrict_market(ev, args.market)
    data = ev[ev["hold_sample"] & ev["next_intraday"].notna()]
    cols = [c for g in groups.values() for c in g]
    rows = []
    for year in [int(y) for y in args.test_years.split(",")]:
        tr, te = split(data, year, args.first_train)
        if len(tr) < 2000 or len(te) < 500:
            continue
        ydays = [d for d in days if d[:4] == str(year)]
        didx = te["trade_date"].map({d: i for i, d in enumerate(ydays)}).to_numpy()
        r = te["next_intraday"].to_numpy(float)
        r_tr = tr["next_intraday"].to_numpy(float)
        sd = float(r_tr.std())
        r_w = np.clip(r, *np.quantile(r_tr, [0.01, 0.99]))
        predict = lambda use: np.array([fit_predict("ret", use, tr, te, "next_intraday", seed=s) for s in seeds])
        full = predict(cols)
        drops = {g: predict([c for c in cols if c not in gc]) for g, gc in groups.items()}
        w = np.clip(0.5 + full / (2 * sd), 0.0, 1.0)
        rec = {"year": year, "test_events": len(te), "test_days": len(ydays), "label_sd_train": sd,
               "share_w_at_bounds": float(((w == 0) | (w == 1)).mean()), "mean_w": float(w.mean()),
               "kept_share_threshold": float((full > 0).mean())}
        for layer in LAYERS:
            f = layer_series(layer, full, r, r_w, sd, didx, len(ydays))
            nulls = [stats(f[i] - f[i + 1]) for i in range(len(seeds) - 1)]
            rec[layer] = {"level": stats(f.mean(axis=0)),
                          "null_seed": {"se_mean": float(np.mean([n["se"] for n in nulls])),
                                        "mde80_mean": float(np.mean([2.49 * n["se"] for n in nulls]))},
                          "edits": {g: stats(f.mean(axis=0) - layer_series(layer, d, r, r_w, sd, didx, len(ydays)).mean(axis=0))
                                    for g, d in drops.items()}}
        rows.append(rec)
    with open(os.path.join(args.out, "decision_v2.json"), "w") as f:
        json.dump({"note": "hold task, proportional sizing; designed after 2b, registered before this run",
                   "seeds": seeds, "contract": dict(CONTRACT_REPORT), "results": rows}, f, indent=1)

    print("full model: selection value of each rule (z); share of w at 0 or 1; mean w")
    for rec in rows:
        print("%d  threshold %+.4f (z %+5.1f)  proportional %+.4f (z %+5.1f)  winsor (z %+5.1f)  | at bounds %.2f  mean w %.2f" % (
            rec["year"], rec["threshold"]["level"]["mean"], rec["threshold"]["level"]["z"],
            rec["proportional"]["level"]["mean"], rec["proportional"]["level"]["z"],
            rec["proportional_winsor"]["level"]["z"], rec["share_w_at_bounds"], rec["mean_w"]))
    print("\nedits: z of the daily gain from keeping a feature group, by layer")
    for rec in rows:
        for layer in LAYERS:
            print("%d %-19s " % (rec["year"], layer) +
                  "  ".join("%s %+.1f" % (g, e["z"]) for g, e in rec[layer]["edits"].items()))


if __name__ == "__main__":
    main()
