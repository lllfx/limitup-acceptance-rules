"""List the stock-days whose tick data is needed (Shenzhen main board limit-up events).

Runs on the machine that holds the daily raw files. Output goes to the tick-data machine, which exports
order/trade ticks for exactly these (trade_date, ts_code) pairs. Nothing after 2025-12-31 is listed.

  python export_tick_request.py --raw <raw> --out <dir>

Writes <dir>/tick_request.csv, one row per stock-day:
  trade_date, ts_code, code6, reason, pre_close, up_limit, down_limit, prev_vol_shares
reason: record_U / record_Z  supplier board record (the sample of label contract v2)
        price_only           high reached the limit price but the supplier has no record (audit only)
and <dir>/tick_request.json with counts by year and the sha256 of the csv.
"""
import argparse
import hashlib
import json
import os

import numpy as np
import pandas as pd

from limitup_pilot import HARD_END, MARKETS, read_dir, read_st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", default="20200101")
    ap.add_argument("--end", default=HARD_END)
    ap.add_argument("--no-price-only", action="store_true", help="leave out the audit-only stock-days")
    args = ap.parse_args()
    if args.end > HARD_END:
        raise SystemExit("refusing to list days past %s: 2026 is reserved for the one-shot evaluation" % HARD_END)
    os.makedirs(args.out, exist_ok=False)

    daily = read_dir(args.raw, "daily", args.start, args.end, ["ts_code", "trade_date", "high", "pre_close", "vol"])
    lim = read_dir(args.raw, "stk_limit", args.start, args.end, ["ts_code", "trade_date", "up_limit", "down_limit"])
    ll = read_dir(args.raw, "limit_list_d", args.start, args.end, ["ts_code", "trade_date", "limit"])
    st = read_st(args.raw, args.start, args.end)

    daily = daily.sort_values(["ts_code", "trade_date"]).reset_index(drop=True)
    daily["prev_vol_shares"] = (daily.groupby("ts_code", sort=False)["vol"].shift(1) * 100).round()   # vol is in lots
    d = daily.merge(lim, on=["ts_code", "trade_date"], how="left")
    ll = ll[ll["limit"].isin(["U", "Z"])].drop_duplicates(["ts_code", "trade_date"])
    d = d.merge(ll, on=["ts_code", "trade_date"], how="left")
    if "down_limit" not in d.columns:
        d["down_limit"] = np.nan
    code = d["ts_code"]
    szmain = code.str.endswith(".SZ") & code.str[:3].isin(MARKETS["szmain"])
    touch = (d["high"] - d["up_limit"]).abs() < 0.005
    d["reason"] = np.where(d["limit"].notna(), "record_" + d["limit"].fillna(""), np.where(touch, "price_only", ""))
    is_st = pd.Series([k in st for k in zip(d["ts_code"], d["trade_date"])], index=d.index)
    keep = szmain & ~is_st & d["up_limit"].notna() & (d["reason"] != "")
    if args.no_price_only:
        keep &= d["reason"] != "price_only"
    out = d[keep].copy()
    out["code6"] = out["ts_code"].str[:6]
    out = out[["trade_date", "ts_code", "code6", "reason", "pre_close", "up_limit", "down_limit", "prev_vol_shares"]]
    out = out.sort_values(["trade_date", "ts_code"]).reset_index(drop=True)
    path = os.path.join(args.out, "tick_request.csv")
    out.to_csv(path, index=False)
    by_year = {y: {r: int(n) for r, n in g["reason"].value_counts().sort_index().items()}
               for y, g in out.groupby(out["trade_date"].str[:4])}
    info = {"rows": int(len(out)), "days": int(out["trade_date"].nunique()), "stocks": int(out["ts_code"].nunique()),
            "range": [out["trade_date"].min(), out["trade_date"].max()] if len(out) else None,
            "excluded_st": int((szmain & is_st & (d["reason"] != "")).sum()), "by_year": by_year,
            "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}
    with open(os.path.join(args.out, "tick_request.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
