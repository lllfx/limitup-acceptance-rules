"""Compare an independent C++ injection delivery against frozen Python requests.

This reads CSV files only. It never launches an engine or reads market data.
"""
import argparse
import csv
from decimal import Decimal
import json
from pathlib import Path


def read_rows(path):
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def compare(requests, actual):
    issues = []
    expected = {(r["trade_date"], r["ts_code"]): r for r in requests}
    if len(expected) != 200 or len(requests) != 200:
        raise ValueError("expected exactly 200 unique frozen requests")
    if any(not d.startswith("2023") or len(d) != 8 for d, c in expected):
        raise ValueError("only the frozen 2023 comparison is allowed")
    seen = set()
    partial = 0
    for number, r in enumerate(actual, 2):
        key = (r.get("trade_date", ""), r.get("ts_code", ""))
        bad = []
        if key not in expected:
            issues.append({"csv_line": number, "key": key, "issues": ["unexpected key"]})
            continue
        if key in seen:
            issues.append({"csv_line": number, "key": key, "issues": ["duplicate key"]})
            continue
        seen.add(key)
        ref = expected[key]
        try:
            numeric = ["first_seal_seq", "first_seal_time", "latency_ms", "qty_shares", "price_raw",
                       "arrival_time", "prev_market_seq", "prev_market_time", "next_market_seq",
                       "next_market_time", "front_qty", "ask1_px", "ask1_qty", "filled_qty",
                       "first_fill_time"]
            values = {c: int(r[c]) for c in numeric}
            if any(v < 0 for v in values.values()):
                bad.append("negative output field")
            for c in ["first_seal_seq", "first_seal_time", "latency_ms", "qty_shares", "arrival_time", "front_qty"]:
                if values[c] != int(ref[c]):
                    bad.append(c + " differs from frozen Python request/result")
            if r["side"] != "buy" or values["price_raw"] != int(Decimal(ref["up_limit"]) * 10000):
                bad.append("side or limit price differs from request")
            if r["engine_mode"] != "raw_after_timestamp":
                bad.append("engine_mode must be raw_after_timestamp")
            if r["status"] != "ok" or r.get("error", ""):
                bad.append("engine replay did not complete cleanly")
            if values["filled_qty"] > int(ref["qty_shares"]):
                bad.append("filled_qty exceeds order size")
            if int(ref["filled"]) not in [0, 1]:
                bad.append("Python reference is undetermined; not a binary agreement")
            elif int(values["filled_qty"] >= int(ref["qty_shares"])) != int(ref["filled"]):
                bad.append("full-lot fill decision differs")
            partial += int(0 < values["filled_qty"] < int(ref["qty_shares"]))
            if not (0 < values["prev_market_seq"] and
                    int(ref["first_seal_time"]) <= values["prev_market_time"] <= values["arrival_time"]):
                bad.append("invalid previous market cursor")
            if values["next_market_seq"]:
                if not (values["next_market_seq"] > values["prev_market_seq"] and
                        values["next_market_time"] > values["arrival_time"]):
                    bad.append("arrival precedes unprocessed same-timestamp market events")
            elif values["next_market_time"] != 0:
                bad.append("next_market_time requires next_market_seq")
            if values["filled_qty"] > 0 and values["first_fill_time"] < values["arrival_time"]:
                bad.append("fill before arrival")
            if values["filled_qty"] == 0 and values["first_fill_time"] != 0:
                bad.append("nonzero fill time without a fill")
        except (KeyError, ValueError) as exc:
            bad.append("missing or invalid field: " + str(exc))
        if bad:
            issues.append({"csv_line": number, "key": key, "issues": bad})
    for key in sorted(expected.keys() - seen):
        issues.append({"key": key, "issues": ["missing result"]})
    return {"expected_requests": len(expected), "actual_rows": len(actual),
            "unique_expected_keys_seen": len(seen), "partial_fill_rows": partial,
            "passed": len(actual) == 200 and not issues, "issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", required=True)
    parser.add_argument("--actual", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = compare(read_rows(args.requests), read_rows(args.actual))
    out = Path(args.out)
    out.mkdir(exist_ok=False, parents=True)
    (out / "comparison.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    lines = ["# C++ 200 股票日订单注入对照", "", "通过：" + str(result["passed"]), "",
             "请求数：%s；回传行数：%s；问题记录：%s；部分成交：%s。" %
             (result["expected_requests"], result["actual_rows"], len(result["issues"]), result["partial_fill_rows"]), "",
             "此程序只比较回传字段，不能替代 C++ 原始轨迹与执行规则审查。", ""]
    for issue in result["issues"]:
        lines.append("- " + json.dumps(issue, ensure_ascii=False))
    (out / "REPORT.md").write_text("\n".join(lines) + "\n")
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
