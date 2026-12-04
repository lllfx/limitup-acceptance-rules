"""Observe audit progress without modifying its code, inputs, or calculations."""
import datetime
import json
import os
from pathlib import Path
import runpy
import sys
import time

source = Path(sys.argv[1]).resolve()
events = Path(sys.argv[2])
arguments = sys.argv[3:]
lines = source.read_text().splitlines()
model_count = 0
started = time.monotonic()


def record(kind, **extra):
    data = {"event": kind, "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "seconds": time.monotonic() - started, **extra}
    with events.open("a") as file:
        file.write(json.dumps(data) + "\n")


def observe(frame, event, arg):
    global model_count
    function = frame.f_code.co_name
    if event == "line":
        text = lines[frame.f_lineno - 1].strip()
        loc = frame.f_locals
        if function == "level2" and text.startswith('NOTE.append("level 2:'):
            record("level2_complete", proposals=loc.get("checked"), missing_cache=loc.get("missing"))
        elif function == "level3" and text == "b = benches[root]":
            if model_count:
                record("refit_model_complete", index=model_count)
            model_count += 1
            record("refit_model_start", index=model_count, total=len(loc["picks"]),
                   run=loc["run"], root=loc["root"], expressions=loc["exprs"])
        elif function == "level3" and text.startswith('path = os.path.join(cache,'):
            record("refit_year_start", index=model_count, year=int(loc["Y"]), model_id=loc["mid"])
        elif function == "level3" and text.startswith('NOTE.append("level 3:'):
            record("refit_model_complete", index=model_count)
            record("level3_complete", models=len(loc["picks"]), worst_loss_difference=loc["worst"])
    return observe


def trace(frame, event, arg):
    if frame.f_code.co_filename == str(source) and frame.f_code.co_name in {"level2", "level3"}:
        return observe
    return None


sys.path.insert(0, str(source.parent))
sys.argv = [str(source), *arguments]
record("audit_started", command=[sys.executable, str(source), *arguments])
code = 0
sys.settrace(trace)
try:
    runpy.run_path(str(source), run_name="__main__")
except SystemExit as exc:
    code = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
finally:
    sys.settrace(None)
    record("audit_finished", returncode=code)
raise SystemExit(code)
