"""Build the event table once, write it to disk with per-column hashes.

Two uses:
  1. Diagnostic for the 2025 mismatch: run it in separate processes (and once while the machine is busy) and
     compare events.sha256.json. Model fits were shown to be bit-identical inside one process, so the remaining
     suspect is the feature table itself.
  2. The loop reads this frozen table instead of rebuilding features in every process.

  python freeze_events.py --raw <raw> --out <new dir>

Writes events.parquet (contract v2, suspended stocks kept, all markets) and events.sha256.json: one hash per
column over rows sorted by (trade_date, ts_code), plus hashes of the hold sample of each test year.
"""
import argparse
import hashlib
import json
import os

import numpy as np
import pandas as pd

from limitup_pilot import CONTRACT_REPORT, HARD_END, build_events


def col_hash(s):
    if s.dtype.kind in "fiub":
        return hashlib.sha256(np.ascontiguousarray(s.to_numpy()).tobytes()).hexdigest()
    return hashlib.sha256("\x1f".join(s.astype(str)).encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-alpha158", action="store_true", help="smoke tests only")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=False)
    ev, days = build_events(args.raw, "20200101", HARD_END, not args.no_alpha158, keep_suspended=True, contract="v2")
    ev = ev.sort_values(["trade_date", "ts_code"]).reset_index(drop=True)
    ev.to_parquet(os.path.join(args.out, "events.parquet"), index=False)
    info = {"rows": int(len(ev)), "days": len(days), "last_day": days[-1], "contract": dict(CONTRACT_REPORT),
            "columns": {c: col_hash(ev[c]) for c in ev.columns}, "hold_by_year": {}}
    hold = ev[ev["hold_sample"] & ev["next_intraday"].notna()]
    num = [c for c in hold.columns if hold[c].dtype.kind in "fiub"]
    for y, g in hold.groupby("year"):
        info["hold_by_year"][int(y)] = {
            "rows": int(len(g)),
            "keys": hashlib.sha256("\x1f".join(g["trade_date"] + g["ts_code"]).encode()).hexdigest(),
            "numeric": hashlib.sha256(np.ascontiguousarray(g[num].to_numpy(float)).tobytes()).hexdigest()}
    info["all"] = hashlib.sha256(json.dumps(info["columns"], sort_keys=True).encode()).hexdigest()
    with open(os.path.join(args.out, "events.sha256.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps({"rows": info["rows"], "all": info["all"], "hold_by_year": info["hold_by_year"]}, indent=1))


if __name__ == "__main__":
    main()
