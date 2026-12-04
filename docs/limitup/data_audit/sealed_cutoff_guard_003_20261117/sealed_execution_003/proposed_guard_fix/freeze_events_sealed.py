"""Build the event table for the one-shot sealed evaluation (plan: docs/limitup/SEALED_EVAL_PLAN_20261117.md).

Run only after the plan is frozen. Reads the development raw files and the separately downloaded 2026 raw files,
builds events for 2020-01-01..<end> with the unchanged pipeline, and checks that every development row
(trade_date <= 2025-12-31) is identical to the frozen development table. Prints counts only, no outcome statistics.

  python freeze_events_sealed.py --raw <raw> --raw-2026 <raw_2026> --frozen <events_frozen_001>/events.parquet \
      --end 20261117 --out <new dir>
"""
import argparse
import hashlib
import json
import os

import numpy as np
import pandas as pd

import limitup_pilot
from limitup_pilot import CONTRACT_REPORT, HARD_END, build_events

KINDS = ("daily", "stk_limit", "limit_list_d", "stock_st")


def extra_have_only_future_labels(extra, cutoff):
    """Allow extra historical rows only when none can be used by the registered training rule."""
    return bool((extra["next_date"].notna() & (extra["next_date"] > cutoff)).all())


def same_values(a, b, numeric):
    """Keep exact numerical comparison; normalize only missing representations in text columns."""
    if numeric:
        return np.array_equal(a.to_numpy(float), b.to_numpy(float), equal_nan=True)
    both_missing = a.isna() & b.isna()
    both_present = a.notna() & b.notna()
    return bool((both_missing | (both_present & a.astype(str).eq(b.astype(str)))).all())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--raw-2026", required=True)
    ap.add_argument("--frozen", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-alpha158", action="store_true", help="smoke tests only")
    ap.add_argument("--alias-conflict", choices=("error", "current"), default="error",
                    help="current: where the old and the current code of a renamed stock disagree, keep the current code's row")
    args = ap.parse_args()
    limitup_pilot.ALIAS_CONFLICT = args.alias_conflict
    os.makedirs(args.out, exist_ok=False)
    merged = os.path.join(args.out, "raw_merged")
    n_new = {}
    for kind in KINDS:
        os.makedirs(os.path.join(merged, kind))
        old = {f for f in os.listdir(os.path.join(args.raw, kind)) if f[:6] <= HARD_END[:6] and f[:8] <= HARD_END + "~"}
        new = set(os.listdir(os.path.join(args.raw_2026, kind)))
        new = {f for f in new if f[:4] == "2026" and f.split(".")[0] <= (args.end if kind != "stock_st" else args.end[:6])}
        if old & new:
            raise SystemExit("%s: the two raw directories overlap" % kind)
        for src, names in ((args.raw, old), (args.raw_2026, new)):
            for f in names:
                os.symlink(os.path.abspath(os.path.join(src, kind, f)), os.path.join(merged, kind, f))
        n_new[kind] = len(new)
    ev, days = build_events(merged, "20200101", args.end, not args.no_alpha158, keep_suspended=True, contract="v2")
    ev = ev.sort_values(["trade_date", "ts_code"]).reset_index(drop=True)
    frozen = pd.read_parquet(args.frozen).sort_values(["trade_date", "ts_code"]).reset_index(drop=True)
    dev = ev[ev["trade_date"] <= HARD_END]
    problems = []
    # the frozen table has no events on its final calendar day (no next day existed then); those rows are new here
    key = pd.MultiIndex.from_frame(dev[["trade_date", "ts_code"]])
    fkey = pd.MultiIndex.from_frame(frozen[["trade_date", "ts_code"]])
    extra = dev[~key.isin(fkey)]
    n_extra = int(len(extra))
    # Appending future daily data can reveal the next date of historical suspended stocks.
    # New historical rows are allowed only if all their labels are strictly after HARD_END;
    # sealed_eval.py excludes such rows from training with nxt <= HARD_END.
    if not extra_have_only_future_labels(extra, HARD_END):
        problems.append("new development rows include a missing or development-period label date")
    dev = dev[key.isin(fkey)].reset_index(drop=True)
    if len(dev) != len(frozen) or not (dev["trade_date"].equals(frozen["trade_date"]) and dev["ts_code"].equals(frozen["ts_code"])):
        problems.append("development rows differ in number or keys: %d vs %d" % (len(dev), len(frozen)))
    else:
        settled = (dev["next_date"].fillna("9") <= HARD_END).to_numpy() & (frozen["next_date"].fillna("9") <= HARD_END).to_numpy()
        future = {c for c in frozen.columns if c.startswith("next_")} | {"cont", "hold_ret", "seal_ret"}
        for c in frozen.columns:
            if c not in dev.columns:
                problems.append("column missing: %s" % c)
                continue
            rows = settled if c in future else np.ones(len(dev), bool)     # labels of the last development day now exist
            a, b = dev[c][rows], frozen[c][rows]
            same = same_values(a, b, frozen[c].dtype.kind in "fiub")
            if not same:
                problems.append("column differs on development rows: %s" % c)
    ev.to_parquet(os.path.join(args.out, "events_sealed.parquet"), index=False)
    sealed = ev[ev["trade_date"] > HARD_END]
    info = {"end": args.end, "new_raw_files": n_new, "rows": int(len(ev)), "development_rows": int(len(dev)), "development_rows_new_on_last_days": n_extra,
            "rows_2026": int(len(sealed)), "days_2026": int(sealed["trade_date"].nunique()), "last_day": days[-1],
            "development_identical_to_frozen": not problems,
            "alias_conflict_rule": args.alias_conflict, "alias_conflicts_resolved": dict(limitup_pilot.ALIAS_CONFLICTS), "problems": problems[:50], "contract": dict(CONTRACT_REPORT),
            "sha256": hashlib.sha256(open(os.path.join(args.out, "events_sealed.parquet"), "rb").read()).hexdigest()}
    with open(os.path.join(args.out, "events_sealed.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps({k: v for k, v in info.items() if k != "contract"}, indent=1))
    if problems:
        raise SystemExit("development rows are not identical to the frozen table: do not run the sealed evaluation")


if __name__ == "__main__":
    main()
