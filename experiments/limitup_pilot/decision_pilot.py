"""Limit-up decision-layer pilot (stage 2b): do edits that are confirmable at the forecast layer stay confirmable
once they are turned into decisions?  No agent, no LLM.  Same raw tables, features and models as limitup_pilot.py.

Decision rules (fixed in advance, no tuning)
  seal   At a stock's first seal time, place a buy order at the limit price when the model score is at least a
         threshold.  The decision cannot rank the day's events (later ones have not happened), so the threshold is
         the 80% quantile of the same model's scores on the previous year, produced by a model trained only on
         data before that year.  If filled, sell at the next open (the stock's next trading day).
         Primary score: predicted payoff.  Secondary score: predicted probability that the board holds.
         Fill, three scenarios (the end-of-day board statistics are used here only, never as features):
           optimistic   every order fills
           neutral      broken boards and boards that reopened after sealing fill; a board that never reopened
                        fills with probability amount / (amount + seal amount at the close), taken in expectation
           pessimistic  only broken boards and boards that reopened fill
         Net payoff of a filled order = (next open / limit price) - 1 - COST.
  hold   A holder of a stock that closed limit-up on day t decides at that close: sell at the next open (the
         default) or keep it to the next close.  Keep when the predicted next-day open-to-close return is above
         zero.  The decision gain over always selling at the open is that return when kept, else zero.

Two daily series per model (sum over the day's events, one unit per order):
  sel   selection value, the primary statistic: sum of (decision - the model's own order rate in the test year)
        x fill x net payoff.  A policy that orders at random has zero expected selection value whatever its
        order rate, so this does not reward or punish a model for simply placing fewer or more orders (the order
        rate is set by the arbitrary 80% quantile and drifts between the calibration and the test year).
  pnl   plain P&L, sum of decision x fill x net payoff; reported, not used for the verdict.
Comparisons per test year: the full model, the same model with another seed (retraining noise), the model without
one feature group.  Statistic: difference of the daily series between two models, mean over the trading days of
the test year, prewhitened HAC standard error.  sel_winsor repeats sel with payoffs clipped at the 1% and 99%
quantiles of the training payoffs.
Usage:
  python decision_pilot.py --raw /data/paper3/data/raw --out /data/paper3/limitup_pilot/decision_001
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

from limitup_pilot import (CONTRACT_REPORT, HARD_END, HOLD_GROUPS, SEAL_GROUPS, SEEDS, build_events, fit_predict,
                           restrict_market,
                           hac)

COST = 0.00025 + 0.00025 + 0.0005 + 0.001   # commission both sides, stamp tax on the sale, slippage on the sale
QUANTILE = 0.8
SCENARIOS = ("optimistic", "neutral", "pessimistic")


def fill_weights(te):
    """Expected fill of a seal-time order under the three scenarios (n x 3)."""
    opened = (te["limit"].to_numpy() == "Z") | (te["open_times"].fillna(0).to_numpy() >= 1)
    amt = te["amount"].to_numpy(float) * 1000            # daily.amount is in thousand yuan
    fd = te["fd_amount"].fillna(0).to_numpy(float)
    p = np.where(amt + fd > 0, amt / (amt + fd), 0.0)
    return np.column_stack([np.ones(len(te)), np.where(opened, 1.0, p), opened.astype(float)])


def split(data, year, first_train):
    """(train, test) with the label embargo of limitup_pilot.py."""
    tr = data[(data["trade_date"] >= first_train) & (data["year"] < year)]
    tr = tr[tr["next_date"].str[:4].astype(int) < year]
    return tr, data[data["year"] == year]


def pnl_series(day_idx, n_days, weights):
    """Daily P&L (n_days x k) from per-event contributions (n x k)."""
    return np.column_stack([np.bincount(day_idx, weights=weights[:, j], minlength=n_days)
                            for j in range(weights.shape[1])])


def stats(series):
    mean, se = hac(series)
    return {"mean": mean, "se": se, "z": mean / se if se > 0 else 0.0}


def variants(decide, groups, didx, n_days, contrib, names):
    """sel / sel_winsor / pnl summaries for the full model and the drop-one-group models."""
    cols = [c for g in groups.values() for c in g]
    full = decide(cols).astype(float)                                   # seeds x events
    drops = {g: decide([c for c in cols if c not in gc]).astype(float) for g, gc in groups.items()}
    out = {}
    for label, (c, centre) in {"sel": (contrib["raw"], True), "sel_winsor": (contrib["winsor"], True),
                               "pnl": (contrib["raw"], False)}.items():
        def series(b):
            w = b - b.mean(axis=1, keepdims=True) if centre else b
            return np.array([pnl_series(didx, n_days, c * w[i][:, None]) for i in range(len(w))])
        out[label] = summarise(series(full), {g: series(b) for g, b in drops.items()}, names)
    return full, out


def summarise(full, drops, names):
    """full: seeds x days x k; drops: {group: seeds x days x k}. Per column: level, seed nulls, edits."""
    out = {}
    for j, name in enumerate(names):
        avg = full[:, :, j].mean(axis=0)
        nulls = [stats(full[i, :, j] - full[i + 1, :, j]) for i in range(full.shape[0] - 1)]
        out[name] = {"level": stats(avg),
                     "null_seed": {"abs_gain_mean": float(np.mean([abs(n["mean"]) for n in nulls])),
                                   "se_mean": float(np.mean([n["se"] for n in nulls])),
                                   "mde80_mean": float(np.mean([2.49 * n["se"] for n in nulls]))},
                     "edits": {g: stats(avg - d[:, :, j].mean(axis=0)) for g, d in drops.items()}}
    return out


def run_seal(ev, days, years, first_train, seeds):
    rows = []
    for year in years:
        tr, te = split(ev, year, first_train)
        ctr, cte = split(ev, year - 1, first_train)          # calibration: the previous year, scored out of sample
        if min(len(tr), len(ctr)) < 2000 or min(len(te), len(cte)) < 500:
            continue
        ydays = [d for d in days if d[:4] == str(year)]
        didx = te["trade_date"].map({d: i for i, d in enumerate(ydays)}).to_numpy()
        fills = fill_weights(te)
        payoff = te["seal_ret"].to_numpy(float) - COST
        lo, hi = np.quantile(tr["seal_ret"].to_numpy(float) - COST, [0.01, 0.99])
        contrib = {"raw": fills * payoff[:, None], "winsor": fills * np.clip(payoff, lo, hi)[:, None]}
        for score, (kind, target) in {"payoff": ("ret", "seal_ret"), "p_seal": ("bin", "sealed")}.items():
            def decide(cols):
                per_seed = []
                for s in seeds:
                    thr = np.quantile(fit_predict(kind, cols, ctr, cte, target, seed=s), QUANTILE)
                    per_seed.append(fit_predict(kind, cols, tr, te, target, seed=s) >= thr)
                return np.array(per_seed)                      # seeds x events
            buy, summ = variants(decide, SEAL_GROUPS, didx, len(ydays), contrib, SCENARIOS)
            rec = {"task": "seal", "score": score, "year": year, "test_events": len(te), "test_days": len(ydays),
                   "orders_per_seed": float(buy.sum(axis=1).mean()),
                   "fill_rate": {n: float((buy * fills[:, j]).sum() / max(buy.sum(), 1)) for j, n in enumerate(SCENARIOS)},
                   "net_payoff_per_fill": {n: float((buy * contrib["raw"][:, j]).sum() / max((buy * fills[:, j]).sum(), 1e-9))
                                           for j, n in enumerate(SCENARIOS)}}
            rec.update(summ)
            rows.append(rec)
    return rows


def run_hold(ev, days, years, first_train, seeds):
    data = ev[ev["hold_sample"] & ev["next_intraday"].notna()]
    rows = []
    for year in years:
        tr, te = split(data, year, first_train)
        if len(tr) < 2000 or len(te) < 500:
            continue
        ydays = [d for d in days if d[:4] == str(year)]
        didx = te["trade_date"].map({d: i for i, d in enumerate(ydays)}).to_numpy()
        r = te["next_intraday"].to_numpy(float)
        lo, hi = np.quantile(tr["next_intraday"].to_numpy(float), [0.01, 0.99])
        contrib = {"raw": r[:, None], "winsor": np.clip(r, lo, hi)[:, None]}

        def decide(cols):
            return np.array([fit_predict("ret", cols, tr, te, "next_intraday", seed=s) > 0 for s in seeds])
        keep, summ = variants(decide, HOLD_GROUPS, didx, len(ydays), contrib, ("gain_over_open",))
        rec = {"task": "hold", "score": "next_intraday", "year": year, "test_events": len(te), "test_days": len(ydays),
               "kept_share": float(keep.mean()), "mean_intraday_all": float(r.mean()),
               "mean_intraday_kept": float((keep * r).sum() / max(keep.sum(), 1))}
        rec.update(summ)
        rows.append(rec)
    return rows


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
    if args.no_alpha158:
        SEAL_GROUPS.pop("alpha158")
        HOLD_GROUPS.pop("alpha158")
    os.makedirs(args.out, exist_ok=False)
    ev, days = build_events(args.raw, args.start, args.end, not args.no_alpha158, keep_suspended=True,
                            contract=args.contract)
    ev = restrict_market(ev, args.market)
    years = [int(y) for y in args.test_years.split(",")]
    rows = run_seal(ev, days, years, args.first_train, seeds) + run_hold(ev, days, years, args.first_train, seeds)
    summary = {"events": int(len(ev)), "settled_after_suspension": int((~ev["next_ok"]).sum()), "seeds": seeds,
               "cost": COST, "quantile": QUANTILE, "contract": dict(CONTRACT_REPORT)}
    with open(os.path.join(args.out, "decision.json"), "w") as f:
        json.dump({"note": "limit-up decision-layer pilot; development data only", "summary": summary,
                   "results": rows}, f, indent=1)

    print(json.dumps(summary))
    print("\nfull model: mean daily selection value (z), mean daily P&L (z), orders per seed, fill rate, net payoff per fill")
    for r in rows:
        if r["task"] == "seal":
            for n in SCENARIOS:
                sv, lv = r["sel"][n]["level"], r["pnl"][n]["level"]
                print("seal %-7s %d %-11s  sel %+.4f (z %+5.1f)  P&L %+.4f (z %+5.1f)  orders %6.0f  fill %.2f  per fill %+.4f  | sel null MDE80 %.4f" % (
                    r["score"], r["year"], n, sv["mean"], sv["z"], lv["mean"], lv["z"], r["orders_per_seed"],
                    r["fill_rate"][n], r["net_payoff_per_fill"][n], r["sel"][n]["null_seed"]["mde80_mean"]))
        else:
            sv, lv = r["sel"]["gain_over_open"]["level"], r["pnl"]["gain_over_open"]["level"]
            print("hold intraday %d              sel %+.4f (z %+5.1f)  gain over open %+.4f (z %+5.1f)  kept %.2f  intraday all %+.4f kept %+.4f | sel null MDE80 %.4f" % (
                r["year"], sv["mean"], sv["z"], lv["mean"], lv["z"], r["kept_share"], r["mean_intraday_all"],
                r["mean_intraday_kept"], r["sel"]["gain_over_open"]["null_seed"]["mde80_mean"]))
    for label in ("sel", "sel_winsor", "pnl"):
        print("\nedits (%s): z of the daily gain from keeping a feature group" % label)
        for r in rows:
            for n in (SCENARIOS if r["task"] == "seal" else ("gain_over_open",)):
                print("%-4s %-13s %d %-14s " % (r["task"], r["score"], r["year"], n) +
                      "  ".join("%s %+.1f" % (g, e["z"]) for g, e in r[label][n]["edits"].items()))


if __name__ == "__main__":
    main()
