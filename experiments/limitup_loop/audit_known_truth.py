"""Read-only compatibility entry point for the frozen planted-loop audit.

The c3c8526 auditor constructs Bench without planted=True, so it cannot name
the zn_/zs columns when looking up caches. This entry point changes only that
constructor setting, requires the entire preregistered 60-run grid, and then
uses the original ledger replay and independently implemented loss statistics.
It never fits a model and does not modify any frozen script or run output.

  python audit_known_truth.py --runs <known_truth_002> --table <events.parquet> \
      --cache <known_truth_002/cache> --ordered-ids
"""
import argparse
import glob
import json
import os
import sys

import audit_loop
import core


def main():
    if "--help" in sys.argv or "-h" in sys.argv:
        audit_loop.main()
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--runs", nargs="+", required=True)
    parser.add_argument("--refit", type=int, default=0)
    args, _ = parser.parse_known_args()
    if args.refit:
        raise SystemExit("This compatibility audit is read-only; --refit is disabled.")
    paths = sorted({p for d in args.runs for p in glob.glob(os.path.join(d, "**", "ledger.jsonl"), recursive=True)})
    expected = {f"loop_{r}_planted{s:02d}_{i}" for r in ("R1", "R2")
                for s in (0, 10, 20) for i in range(10)}
    actual = {os.path.basename(os.path.dirname(p)) for p in paths}
    if actual != expected or len(paths) != 60:
        raise SystemExit(f"Incomplete or unexpected run grid: missing={sorted(expected - actual)}, extra={sorted(actual - expected)}")
    for path in paths:
        with open(path) as f:
            first = json.loads(next(f))
        if first.get("type") != "start" or first["args"]["proposer"] != "planted":
            raise SystemExit(f"Not a planted run: {path}")

    original = core.Bench

    class PlantedAuditBench(original):
        def __init__(self, *a, **kw):
            kw["planted"] = True
            super().__init__(*a, **kw)

    core.Bench = PlantedAuditBench
    print("Compatibility: Bench(planted=True); 60-run grid verified; no refits.")
    audit_loop.main()


if __name__ == "__main__":
    main()
