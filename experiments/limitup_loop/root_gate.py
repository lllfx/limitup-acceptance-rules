"""Root-only eligibility gate (GENERALIZATION_PLAN amendment 11).

python root_gate.py <table> <cache> <hold|seal> <model> <R1|R2> [n_jobs]
The JSON receipt is saved beside the setting's cache. --check-only verifies it
without fitting. Historical hold/HGB stages retain their original protocol.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import tempfile

import numpy as np
import core

SCHEMA = 1
THRESHOLDS = {"spread": 0.01, "level": float(np.log(2)), "tail": 0.001}


class GateError(RuntimeError):
    pass


def required(task, model):
    return (task, model) != ("hold", "hgb")


def gate_path(cache, root):
    return Path(cache).resolve().parent / ("root_gate_%s.json" % root)


def assert_not_voided(directory):
    marker = Path(directory) / "VOIDED.json"
    if marker.exists():
        raise GateError("voided setting cannot run or count: %s" % marker)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def seed_sets(b):
    # Logistic has no stochastic fit: all conceptual groups reuse its one root.
    return [b.seeds] * 9 if b.model == "logit" else [tuple(range(5*k, 5*k+5)) for k in range(9)]


def identity(b):
    stat = Path(b.table_path).stat()
    return {"task": b.task, "model": b.model, "root": b.root, "table_id": b.table_id,
            "table_path": b.table_path, "table_size": stat.st_size, "table_mtime_ns": stat.st_mtime_ns,
            "implementation": core.model_cache_spec(b.task, b.model),
            "root_model_ids": [b.model_id([], s) for s in seed_sets(b)], "smoke": b.smoke}


def cache_hashes(b):
    names = {"%s_%d.npy" % (b.model_id([], s), y) for s in seed_sets(b) for y in core.PROMO_YEARS}
    return {name: sha256(Path(b.cache) / name) for name in sorted(names)}


def evaluate(b):
    """Only roots; the four preregistered thresholds remain unchanged."""
    L = [b.losses([], core.PROMO_YEARS, s) for s in seed_sets(b)]
    means = {y: [float(l[y].mean()) for l in L] for y in core.PROMO_YEARS}
    finite = all(np.isfinite(l[y]).all() for l in L for y in core.PROMO_YEARS)
    spread = {y: float(np.max(np.abs(np.array(m) - np.median(m)))) for y, m in means.items()}
    tail = max(float((l[y] > 5).mean()) for l in L for y in core.PROMO_YEARS)
    with tempfile.TemporaryDirectory(prefix="root_gate_") as scratch:
        again = core.Bench(b.table_path, scratch, b.n_jobs, b.root, b.smoke,
                           task=b.task, model=b.model).losses([], core.PROMO_YEARS)
    finite = finite and all(np.isfinite(again[y]).all() for y in core.PROMO_YEARS)
    repeat = max(float(np.max(np.abs(again[y] - L[0][y]))) for y in core.PROMO_YEARS)
    checks = {"spread": bool(finite and max(spread.values()) <= THRESHOLDS["spread"]),
              "level": bool(finite and max(max(m) for m in means.values()) < THRESHOLDS["level"]),
              "tail": bool(finite and tail <= THRESHOLDS["tail"]),
              "repeat": bool(finite and repeat <= core.REFIT_LOSS_ATOL[b.model])}
    return {"schema": SCHEMA, **identity(b), "at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "thresholds": dict(THRESHOLDS, repeat=core.REFIT_LOSS_ATOL[b.model]),
            "table_sha256": sha256(b.table_path), "root_cache_sha256": cache_hashes(b),
            "mean_loss_by_year_and_seed_set": means, "max_deviation_from_median": spread,
            "max_share_of_losses_above_5": tail, "max_abs_difference_on_refit": repeat,
            "checks": checks, "pass": all(checks.values())}


def publish(b, result):
    path = gate_path(b.cache, b.root)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".%d.tmp" % os.getpid())
    tmp.write_text(json.dumps(result, indent=1) + "\n")
    tmp.replace(path)
    return path


def verify(b):
    """Reject missing/failed/stale receipts or changed roots, without fitting."""
    assert_not_voided(Path(b.cache).resolve().parent)
    if not required(b.task, b.model):
        return None
    path = gate_path(b.cache, b.root)
    try:
        report = json.loads(path.read_text())
        checks = report["checks"]
        if report.get("schema") != SCHEMA or report.get("pass") is not True:
            raise GateError("root gate has not passed: %s" % path)
        if set(checks) != {"spread", "level", "tail", "repeat"} or not all(v is True for v in checks.values()):
            raise GateError("root gate checks failed: %s" % path)
        if report.get("thresholds") != dict(THRESHOLDS, repeat=core.REFIT_LOSS_ATOL[b.model]):
            raise GateError("root gate thresholds differ: %s" % path)
        for key, value in identity(b).items():
            if report.get(key) != value:
                raise GateError("root gate identity differs (%s): %s" % (key, path))
        if b.smoke:
            raise GateError("a synthetic receipt cannot qualify formal loops")
        if report.get("root_cache_sha256") != cache_hashes(b):
            raise GateError("root cache changed since gate: %s" % path)
    except (OSError, KeyError, ValueError) as exc:
        raise GateError("valid root gate required at %s: %s" % (path, exc)) from exc
    return report


def verify_ledger_paths(paths):
    """Verify development-source gates before reading loops into a result."""
    checked = set()
    for path in paths:
        path = Path(path)
        assert_not_voided(path.parent.parent)
        with path.open() as f:
            start = json.loads(f.readline())
        args = start.get("args", {})
        task, model = args.get("task", "hold"), args.get("fit", "hgb")
        if not required(task, model) or args.get("smoke", False):
            continue
        key = (args["table"], args["cache"], task, model, args["root"])
        if key not in checked:
            verify(core.Bench(args["table"], args["cache"], 1, args["root"], task=task, model=model))
            checked.add(key)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("table")
    ap.add_argument("cache")
    ap.add_argument("task", choices=("hold", "seal"))
    ap.add_argument("model", choices=core.MODELS)
    ap.add_argument("root", choices=("R1", "R2"))
    ap.add_argument("n_jobs", nargs="?", type=int, default=8)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args()
    assert_not_voided(Path(args.cache).resolve().parent)
    b = core.Bench(args.table, args.cache, args.n_jobs, args.root, args.smoke,
                   task=args.task, model=args.model)
    if args.check_only:
        verify(b)
        print(json.dumps({"pass": True, "gate": str(gate_path(b.cache, b.root)), "checked_only": True}))
    else:
        report = evaluate(b)
        publish(b, report)
        print(json.dumps(report, indent=1))
        if not report["pass"]:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
