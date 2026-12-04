"""Reader, checks and fill simulation for the limit-price tape (format: docs/limitup/LIMIT_TAPE_FORMAT_20261114.md).

The tape is produced by the C++ order-book engine on the tick-data machine: one file per stock-day with every
event that touches the buy queue at the upper limit price. This module never reads raw ticks.

  python limit_tape.py --root <tape_root> --out <dir> [--latency-ms 10,50,200,1000]

Writes <dir>/fills.csv (one row per stock-day and latency) and <dir>/checks.json.
"""
import argparse
import glob
import json
import os

import numpy as np
import pandas as pd

HARD_END = "20251231"
LOT = 100
TAPE_COLS = ["seq", "time", "kind", "order_seq", "qty", "aggr", "order_rest", "limit_bid_qty", "ask1_px", "ask1_qty"]
DAY_COLS = ["trade_date", "ts_code", "upper", "pre_close", "open_px", "close_px", "open_at_limit",
            "first_touch_seq", "first_touch_time", "first_seal_seq", "first_seal_time"]
AM_END, PM_START = 113000000, 130000000


def to_ms(t):
    t = np.asarray(t, dtype=np.int64)
    return ((t // 10000000) * 3600 + (t // 100000 % 100) * 60 + (t // 1000 % 100)) * 1000 + t % 1000


def from_ms(ms):
    s, r = divmod(int(ms), 1000)
    return (s // 3600) * 10000000 + (s // 60 % 60) * 100000 + (s % 60) * 1000 + r


def read_tape(path):
    df = pd.read_csv(path, dtype={"kind": str, "aggr": str}, keep_default_na=False)
    missing = [c for c in TAPE_COLS if c not in df.columns]
    if missing:
        raise ValueError("%s lacks columns %s" % (path, missing))
    return df[TAPE_COLS]


def check_tape(tape, day):
    """Internal consistency of one stock-day. Returns a list of problems (empty = pass)."""
    bad = []
    if not tape["seq"].is_monotonic_increasing or tape["seq"].duplicated().any():
        bad.append("seq not strictly increasing")
    if not tape["time"].is_monotonic_increasing:
        bad.append("time decreases")
    if not tape["kind"].isin(["A", "F", "C", "X"]).all():
        bad.append("unknown kind")
    if (tape[["qty", "order_rest", "limit_bid_qty", "ask1_qty"]] < 0).any().any():
        bad.append("negative quantity")
    if ((tape["kind"] == "A") & (tape["order_seq"] != tape["seq"])).any():
        bad.append("A row: order_seq differs from seq")
    known = set(tape.loc[tape["kind"] == "A", "order_seq"])
    if not set(tape.loc[tape["kind"] != "A", "order_seq"]).issubset(known):
        bad.append("F/C/X row refers to an order without an A row")
    first_a = tape[tape["kind"] == "A"].groupby("order_seq")["seq"].min()
    ref = tape[tape["kind"] != "A"]
    if (ref["seq"].to_numpy() <= first_a.reindex(ref["order_seq"]).fillna(float("inf")).to_numpy()).any():
        bad.append("F/C/X row precedes the A row of its order")
    xs = tape[tape["kind"] == "X"]
    if ((xs["time"] >= 93000000) & (xs["time"] < 145700000)).any():
        bad.append("X row inside continuous trading")
    # the queue total must equal the sum of the latest remainders of all orders, after every row
    rest = tape["order_rest"].to_numpy(np.int64)
    prev = tape.groupby("order_seq")["order_rest"].shift(1).fillna(0).to_numpy(np.int64)
    if not np.array_equal(np.cumsum(rest - prev), tape["limit_bid_qty"].to_numpy(np.int64)):
        bad.append("limit_bid_qty differs from the sum of order remainders")
    cont = tape[(tape["time"] >= 93000000) & (tape["time"] < 145700000)]
    # r3: a seal is a settled book, not the transient state of a buy that is still taking the ask
    seal = cont[(cont["limit_bid_qty"] > 0) & (cont["ask1_qty"] == 0)]
    first = int(seal["seq"].iloc[0]) if len(seal) else 0
    if first != int(day["first_seal_seq"]):
        bad.append("first_seal_seq %s differs from tape %s" % (day["first_seal_seq"], first))
    end = int(tape["limit_bid_qty"].iloc[-1]) if len(tape) else 0
    if end > 0 and int(day["close_px"]) != int(day["upper"]):
        bad.append("queue left at the close but close price is below the limit")
    return bad


def simulate_fill(tape, first_seal_time, latency_ms, rules="r4"):
    """One lot at the limit price, sent when the first seal is seen, never cancelled.

    The order arrives latency_ms later and is placed behind every event stamped at or before its arrival time
    (the least favourable position inside the 10 ms bucket). It fills when (a) an order behind it receives a
    passive fill, (b) the queue at the limit price empties and an ask of at least one lot is left, or (c) the
    closing call clears below the limit (an X row): every buy at the limit then trades in full at the close.
    """
    arrive = int(to_ms(first_seal_time)) + latency_ms
    if to_ms(AM_END) < arrive < to_ms(PM_START):
        arrive = int(to_ms(PM_START))
    t = to_ms(tape["time"])
    n_before = int(np.searchsorted(t, arrive, side="right"))
    before, after = tape.iloc[:n_before], tape.iloc[n_before:]
    out = {"latency_ms": latency_ms, "arrival_time": from_ms(arrive), "front_qty": 0, "relation": "queued",
           "filled": 0, "fill_time": 0, "fill_kind": ""}
    last = before.groupby("order_seq")["order_rest"].last()
    ahead = last[last > 0]
    out["front_qty"] = int(ahead.sum())
    if out["front_qty"] == 0:
        # r3: the board is open when the order arrives. The tape has rows only for events on the limit-price
        # queue, so the ask at the arrival time is not known: no fill is claimed either way (filled = -1).
        out.update(relation="open_at_arrival", filled=-1, fill_kind="undetermined")
        return out
    is_ahead = np.isin(after["order_seq"].to_numpy(), ahead.index.to_numpy())
    passive = (after["kind"].to_numpy() == "F") & (after["aggr"].to_numpy() != "B") & ~is_ahead
    got = np.cumsum(np.where(passive, after["qty"].to_numpy(np.int64), 0))
    i_behind = int(np.argmax(got >= LOT)) if len(got) and got[-1] >= LOT else -1
    empty = after["limit_bid_qty"].to_numpy() == 0
    i_open = int(np.argmax(empty)) if empty.any() else -1
    is_x = after["kind"].to_numpy() == "X"
    i_x = int(np.argmax(is_x)) if is_x.any() else -1
    if i_x >= 0 and (i_behind < 0 or i_x < i_behind) and (i_open < 0 or i_x <= i_open):
        out.update(filled=1, fill_time=int(after["time"].iloc[i_x]), fill_kind="call_below_limit")
    elif i_behind >= 0 and (i_open < 0 or i_behind <= i_open):
        out.update(filled=1, fill_time=int(after["time"].iloc[i_behind]), fill_kind="behind_filled")
    elif i_open >= 0 and rules == "r4":
        # r4: the row that empties the queue is written before the remainder of the sell order rests, and
        # later resting has no tape row, so its ask1 says nothing about whether one lot was available.
        out.update(filled=-1, fill_kind="undetermined_after_queue_empty")
    elif i_open >= 0:
        row = after.iloc[i_open]
        if int(row["ask1_qty"]) >= LOT and int(row["ask1_px"]) > 0:
            out.update(filled=1, fill_time=int(row["time"]), fill_kind="board_opened")
        else:
            out.update(fill_kind="emptied_without_ask")    # counted and reported; not treated as a fill
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--latency-ms", default="10,50,200,1000")
    ap.add_argument("--exclude", help="csv with trade_date and ts_code: stock-days set aside for source-data quality; "
                                      "they are still checked and counted, but get no fills")
    ap.add_argument("--rules", choices=("r3", "r4"), default="r4", help="r3 reproduces the earlier output")
    args = ap.parse_args()
    excluded = set()
    if args.exclude:
        ex = pd.read_csv(args.exclude, dtype=str)
        excluded = set(zip(ex["trade_date"], ex["ts_code"]))
    lat = [int(x) for x in args.latency_ms.split(",")]
    os.makedirs(args.out, exist_ok=False)
    rows, problems, n = [], [], 0
    for day_path in sorted(glob.glob(os.path.join(args.root, "*", "*.day.csv"))):
        date = os.path.basename(os.path.dirname(day_path))
        if date > HARD_END:
            raise SystemExit("refusing to read %s: nothing after %s may be read" % (date, HARD_END))
        day = pd.read_csv(day_path, dtype={"trade_date": str, "ts_code": str}).iloc[0]
        tape = read_tape(day_path[:-len(".day.csv")] + ".tape.csv.gz")
        n += 1
        bad = check_tape(tape, day)
        out = (date, day["ts_code"]) in excluded
        if bad:
            problems.append({"trade_date": date, "ts_code": day["ts_code"], "excluded": out, "problems": bad})
        if bad or out:
            continue
        if int(day["first_seal_seq"]) == 0 or int(day["open_at_limit"]) == 1:
            continue
        for ms in lat:
            rows.append({"trade_date": date, "ts_code": day["ts_code"], **simulate_fill(tape, day["first_seal_time"], ms, args.rules)})
    fills = pd.DataFrame(rows)
    fills.to_csv(os.path.join(args.out, "fills.csv"), index=False)
    info = {"rules": args.rules, "stock_days": n, "excluded": len(excluded), "failed_checks_raw": len(problems),
            "failed_checks_eligible": sum(not p["excluded"] for p in problems), "problems": problems[:200]}
    if len(fills):
        g = fills.groupby("latency_ms")["filled"]      # undetermined rows give the two bounds
        info["fill_rate_by_latency"] = {int(k): {"n": int(len(v)), "undetermined": int((v < 0).sum()),
                                                 "lower": float((v > 0).mean()), "upper": float((v != 0).mean())}
                                        for k, v in g}
        info["fill_kind"] = {str(k): int(v) for k, v in fills["fill_kind"].value_counts().items()}
    with open(os.path.join(args.out, "checks.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps({k: v for k, v in info.items() if k != "problems"}, indent=1))


if __name__ == "__main__":
    main()
