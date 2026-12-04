"""Maintain progress Markdown and finish read-only reporting of a background run.

This observer never launches or repeats any fit. The frozen execution controller
owns all fits and the three original postprocessing commands. Once it finishes,
this observer separately runs audit_known_truth.py and saves a readable report.
"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import time


def write_json(path, value):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2) + "\n")
    tmp.replace(path)


def ledger(path):
    rows = []
    for line in path.read_text().splitlines():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            pass  # Last line may still be in the process of being flushed.
    return rows


def progress(root):
    status = json.loads((root / "status.json").read_text())
    now = dt.datetime.now(dt.timezone.utc)
    edits = {r: sum(1 for _ in (root / f"calib_{r}/edits.jsonl").open())
             if (root / f"calib_{r}/edits.jsonl").exists() else 0 for r in ("R1", "R2")}
    runs = []
    for path in sorted(root.glob("loop_*/ledger.jsonl")):
        rows = ledger(path)
        runs.append({"run": path.parent.name, "proposals": sum(x["type"] == "proposal" for x in rows),
                     "complete": bool(rows and rows[-1]["type"] == "summary")})
    elapsed = (now - dt.datetime.fromisoformat(status["started_utc"])).total_seconds()
    info = {"updated_utc": now.isoformat(), "elapsed_seconds": elapsed, "status": status["status"],
            "single_edits": edits, "runs_completed": sum(r["complete"] for r in runs),
            "proposals_evaluated": sum(r["proposals"] for r in runs), "runs": runs}
    write_json(root / "progress.json", info)
    (root / "PROGRESS.md").write_text(
        f"# Known-truth execution progress\n\nUpdated UTC: {info['updated_utc']}\n\n"
        f"State: `{info['status']}`; elapsed: {elapsed / 60:.1f} minutes.\n\n"
        f"- Single edits R1: **{edits['R1']}/390**; R2: **{edits['R2']}/390**.\n"
        f"- Completed planted runs: **{info['runs_completed']}/60**.\n"
        f"- Recorded planted proposals: **{info['proposals_evaluated']}/2,880**.\n\n"
        "Frozen source: `c3c8526`. Outputs are partial until all jobs and audits finish. "
        "No parameter or model selection is based on this progress page.\n"
    )
    return status


def extract_json(path):
    text = path.read_text()
    return json.JSONDecoder().raw_decode(text[text.index("{"):])[0]


def report(root, status, exitcode):
    calibration = extract_json(root / "calibration_summary.md")
    planted = extract_json(root / "planted_summary.md")
    assert set(calibration) == {"R1", "R2"}
    assert all(sum(v["n"] for v in r["groups"].values()) == 390 for r in calibration.values())
    assert len(planted) == 6 and all(r["runs"] == 10 for r in planted.values())
    write_json(root / "calibration_summary.json", calibration)
    write_json(root / "planted_summary.json", planted)
    text = ["# Known-truth calibration — completed computation", "",
            "Frozen fitting code: `c3c8526`. This report uses the original frozen summaries; no extra fit or selection.", "",
            f"Original postprocessing exit codes: `{status['postprocess']}`.", "",
            f"Separate planted-name compatibility audit exit code: **{exitcode}**. Original audit output is retained.", "",
            "The first attempt `known_truth_001` stopped on joblib temporary-storage ENOSPC. "
            "`known_truth_002` uses the shared disk through JOBLIB_TEMP_FOLDER; statistical parameters are unchanged.", ""]
    names = ["F", "naive", "ttest", "sign", "hac", "hac_bonf48"]
    for r, obj in calibration.items():
        text += [f"## Single edits: {r}", "",
                 "Gain below is the measured promotion-window average, not an oracle population effect.", "",
                 "| Group | n | Mean measured gain | " + " | ".join(names) + " |",
                 "|---|---:|---:|" + "---:|" * len(names)]
        for name, g in obj["groups"].items():
            text.append(f"| {name} | {g['n']} | {g['true_gain_estimate']:+.6f} | " +
                        " | ".join(f"{g['accepted'][n]}/{g['n']} ({100*g['rate'][n]:.1f}%)" for n in names) + " |")
        text.append("")
    text += ["## Full planted loops", "",
             "| Cell | Rule | Runs moved | Mean moves | Mean signal columns | Mean noise columns | Measured gain |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for cell, obj in planted.items():
        for rule in ("F", "naive", "ttest", "sign"):
            x = obj[rule]
            text.append(f"| {cell} | {rule} | {x['runs_moved']}/10 | {x['mean_moves']:.2f} | "
                        f"{x['mean_planted_deployed']:.2f} | {x['mean_null_deployed']:.2f} | {x['mean_promo_gain']:+.6f} |")
    text += ["", "## Interpretation limits", "",
             "The artificial feature strength is known; the fixed learner's population loss gain is not. "
             "An independent noise column can change feature subsampling and regularization. "
             "The nominal null rates are therefore not a proof of oracle zero-gain error control. "
             "Treat the claimed power upper bound for real factors as a preregistered expectation, not a theorem. "
             "No sealed-period data were used.", ""]
    (root / "REPORT.md").write_text("\n".join(text))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = args.out
    (root / "observer_lock").mkdir(exist_ok=False)
    while True:
        status = progress(root)
        if status["status"] != "running":
            break
        time.sleep(30)
    if status["status"] not in ("completed", "completed_with_postprocess_failure"):
        write_json(root / "observer_status.json", {"status": "execution_failed_preserved"})
        return
    cmd = [os.environ.get("KNOWN_TRUTH_PYTHON", "/root/mambaforge/envs/mamba_qlib_26/bin/python"),
           str(Path(__file__).with_name("audit_known_truth.py")), "--runs", str(root),
           "--table", "/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet",
           "--cache", str(root / "cache"), "--ordered-ids"]
    env = os.environ.copy()
    env["PYTHONPATH"] = "/tmp/recap_freeze_events_deps"
    with (root / "audit_compatible.md").open("w") as f:
        f.write("# Separate read-only audit compatibility pass\n\n```text\n")
        f.flush()
        result = subprocess.run(cmd, env=env, stdout=f, stderr=subprocess.STDOUT)
        f.write(f"\n```\n\nExit code: {result.returncode}\n")
    report(root, status, result.returncode)
    write_json(root / "observer_status.json", {"status": "report_ready" if result.returncode == 0 else "audit_failed",
                                               "audit_compat_exitcode": result.returncode,
                                               "report": str(root / "REPORT.md")})


if __name__ == "__main__":
    main()
