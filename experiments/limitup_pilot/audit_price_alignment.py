"""Read-only cross-table audit; never changes labels or trains a model.

Example: python audit_price_alignment.py --raw RAW --out NEW_OUTPUT
Only dated files from 2020 through 2025 are opened. Daily classifications are
diagnostic price definitions, not a claim that vendor data or exchange rules
have been independently validated.
"""
import argparse
import collections
import csv
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import json
from pathlib import Path
import re

YEARS = tuple(range(2020, 2026))
FIELDS = ["trade_date", "ts_code", "difference_kind", "list_status", "price_status",
          "raw_list_status", "high", "close", "up_limit", "pre_close", "list_close",
          "first_time", "last_time", "open_times", "daily_file", "limit_file", "list_file"]


def price_status(high, close, up):
    try:
        h, c, u = map(Decimal, map(str, (high, close, up)))
    except (InvalidOperation, TypeError, ValueError):
        return "invalid"
    if not all(x.is_finite() for x in (h, c, u)) or u <= 0 or c > h:
        return "invalid"
    if h > u:
        return "above_limit"
    if h < u:
        return "below_limit"
    return "U" if c == u else "Z"


def dated_files(directory, year, monthly=False):
    if year not in YEARS:
        raise ValueError("Only 2020..2025 files may be read; 2026 is reserved")
    pattern = str(year) + ("??.csv.gz" if monthly else "????.csv.gz")
    return sorted(directory.glob(pattern))


def read_rows(path, year, hashes, monthly=False):
    if year not in YEARS or not re.fullmatch(str(year) + (r"\d{2}" if monthly else r"\d{4}") + r"\.csv\.gz", path.name):
        raise ValueError("Refusing an unexpected or reserved-date file")
    hashes[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    with gzip.open(path, "rt", newline="") as f:
        rows = list(csv.DictReader(f))
    expected = path.name[:6 if monthly else 8]
    if any(not str(r.get("trade_date", "")).startswith(expected) for r in rows):
        raise ValueError("Row date does not match the requested file date: " + str(path))
    return rows


def keyed(rows, path):
    result = {r["ts_code"]: r for r in rows}
    if len(result) != len(rows):
        raise ValueError("Duplicate stock/date rows: " + str(path))
    return result


def audit(raw, out):
    out.mkdir(parents=True, exist_ok=False)
    hashes, annual, coverage = {}, {}, {}
    with (out / "mismatches_2020_2025.csv").open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for year in YEARS:
            c = collections.Counter()
            st, st_dates, unrecognised_codes = set(), set(), set()
            st_files = dated_files(raw / "stock_st", year, monthly=True)
            for path in st_files:
                for r in read_rows(path, year, hashes, monthly=True):
                    st.add((r["ts_code"], r["trade_date"]))
                    st_dates.add(r["trade_date"])
            daily_files = dated_files(raw / "daily", year)
            daily_dates = {p.name[:8] for p in daily_files}
            list_dates = {p.name[:8] for p in dated_files(raw / "limit_list_d", year)}
            limit_dates = {p.name[:8] for p in dated_files(raw / "stk_limit", year)}
            coverage[str(year)] = {
                "daily_files": len(daily_files), "missing_limit_list_dates": sorted(daily_dates - list_dates),
                "missing_stk_limit_dates": sorted(daily_dates - limit_dates), "stock_st_month_files": len(st_files),
                "dates_without_ST_rows": sorted(daily_dates - st_dates),
                "note": "ST-row absence is not independently proven to mean no ST stocks existed."}
            for path in daily_files:
                day = path.name[:8]
                lp, bp = raw / "stk_limit" / path.name, raw / "limit_list_d" / path.name
                if not lp.exists() or not bp.exists():
                    c["unpaired_days"] += 1
                    continue
                d = keyed(read_rows(path, year, hashes), path)
                limits = keyed(read_rows(lp, year, hashes), lp)
                boards = keyed(read_rows(bp, year, hashes), bp)
                c["paired_days"] += 1

                def eligible(code):
                    return code.endswith((".SH", ".SZ")) and (code, day) not in st

                listed = {code: r["limit"] for code, r in boards.items()
                          if eligible(code) and r.get("limit") in ("U", "Z")}
                for label in listed.values():
                    c["list_" + label] += 1
                prices = {}
                status_by_code = {}
                for code, bar in d.items():
                    if not eligible(code):
                        continue
                    if code not in limits:
                        c["daily_rows_without_limit"] += 1
                        continue
                    status = price_status(bar.get("high"), bar.get("close"), limits[code].get("up_limit"))
                    status_by_code[code] = status
                    if status in ("U", "Z"):
                        prices[code] = status
                        c["price_" + status] += 1
                        if code.startswith("302"):
                            unrecognised_codes.add(code)
                    elif status in ("above_limit", "invalid"):
                        c["price_" + status] += 1
                for code in sorted(set(listed) | set(prices)):
                    a, b = listed.get(code, ""), prices.get(code, "")
                    if a == b:
                        c["aligned_" + a] += 1
                        continue
                    kind = "label_" + a + "_to_" + b if a and b else "price_only_" + b if b else "list_only_" + a
                    c[kind] += 1
                    bar, limit, board = d.get(code, {}), limits.get(code, {}), boards.get(code, {})
                    if b and not a and board:
                        c["price_only_with_raw_" + board.get("limit", "unknown")] += 1
                    if a and b and price_status(board.get("close"), board.get("close"), limit.get("up_limit")) == "U":
                        c["label_disagreement_list_own_close_at_limit"] += 1
                    writer.writerow(dict(trade_date=day, ts_code=code, difference_kind=kind,
                        list_status=a, price_status=b or status_by_code.get(code, "missing_daily_or_limit"),
                        raw_list_status=board.get("limit", ""), high=bar.get("high", ""), close=bar.get("close", ""),
                        up_limit=limit.get("up_limit", ""), pre_close=bar.get("pre_close", ""),
                        list_close=board.get("close", ""), first_time=board.get("first_time", ""),
                        last_time=board.get("last_time", ""), open_times=board.get("open_times", ""),
                        daily_file=str(path.relative_to(raw)), limit_file=str(lp.relative_to(raw)), list_file=str(bp.relative_to(raw))))
            c["list_total"] = c["list_U"] + c["list_Z"]
            c["price_total"] = c["price_U"] + c["price_Z"]
            c["mismatches"] = sum(v for k, v in c.items() if k.startswith(("price_only_U", "price_only_Z", "list_only_", "label_U_to_", "label_Z_to_")))
            annual[str(year)] = {"counts": dict(c), "codes_needing_identity_and_board_mapping_check": sorted(unrecognised_codes)}
    report = {"years": list(YEARS), "scope": "SH/SZ excluding observed same-day stock_st rows",
              "price_rule": "Exact Decimal equality; high==up and close==up -> U; high==up and close<up -> Z",
              "limitations": ["Not an independent supplier validation", "No historical security-master or no-price-limit regime validation", "No first-seal-time reconstruction", "No model refit or experiment relabeling"],
              "annual": annual, "coverage": coverage,
              "audit_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (out / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    (out / "input_sha256.json").write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    audit(args.raw, args.out)
    print("Audit completed; detailed results saved to files:", args.out)


if __name__ == "__main__":
    main()
