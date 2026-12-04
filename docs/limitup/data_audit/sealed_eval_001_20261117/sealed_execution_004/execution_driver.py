"""Run approved revision 2 sequentially, preserving defaults and one-shot evaluation."""
import datetime as dt
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

PAPER = Path('/workspace/public/paper3')
BASE = PAPER / 'limitup_pilot'
REPO = Path('/tmp/recap_sealed_8c03b01')
EXEC = BASE / 'sealed_execution_004'
TABLE_DIR = BASE / 'events_sealed_003'
EVAL = BASE / 'sealed_eval_001'
PYTHON = '/root/mambaforge/envs/mamba_qlib_26/bin/python'
RAW = PAPER / 'data/raw_sealed_2026_to_20261116_001'

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n')

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

assert not TABLE_DIR.exists() and not EVAL.exists()
EXEC.mkdir(exist_ok=False)
start = time.monotonic()
meta = {'source_commit': '8c03b01bc69330cfe4c980bb08860c97d3adfa86',
        'registered_amendments': [1, 2], 'started_at_utc': now(), 'steps': {},
        'build_attempt': 3, 'end': '20261116', 'expected_last_event_date': '20261113',
        'formal_evaluation_started': False, 'knowledge_probe_started': False,
        'raw': str(PAPER / 'data/raw'), 'raw_2026': str(RAW),
        'table_directory': str(TABLE_DIR), 'evaluation_directory': str(EVAL),
        'defaults_unchanged': True, 'no_2026_tick_data': True,
        'original_failed_builds_preserved': ['events_sealed_001', 'events_sealed_002']}
dump(EXEC / 'execution.json', meta)
shutil.copy2(BASE / 'sealed_execution_003/CUTOFF_AMENDMENT.json', EXEC / 'CUTOFF_AMENDMENT.json')
shutil.copy2(BASE / 'sealed_execution_003/environment.json', EXEC / 'environment.json')
heads = json.loads((BASE / 'sealed_execution_003/heads_before_evaluation.json').read_text())
assert len(heads['runs']) == 40 and heads['counts']['R1/llm']['F_moved'] == 8 and heads['distinct_models'] == 85
assert all(sha(Path(p)) == h for p,h in heads['summary_sha256'].items())
dump(EXEC / 'heads_before_evaluation.json', heads)

previous = json.load(gzip.open(BASE / 'sealed_execution_003/inputs_before.sha256.json.gz', 'rt'))
source_names = ('docs/limitup/SEALED_EVAL_PLAN_20261117.md',
    'experiments/limitup_pilot/freeze_events_sealed.py', 'experiments/limitup_pilot/limitup_pilot.py',
    'experiments/limitup_pilot/alpha158.py', 'experiments/limitup_loop/sealed_eval.py',
    'experiments/limitup_loop/knowledge_probe.py', 'experiments/limitup_loop/core.py',
    'experiments/limitup_loop/dsl.py', 'experiments/limitup_loop/proposer.py')
paths = [Path(p) for p in previous] + [REPO / p for p in source_names]
before = {str(p): sha(p) for p in paths}
assert all(before[p] == h for p,h in previous.items()), 'prior input changed'
with gzip.open(EXEC / 'inputs_before.sha256.json.gz', 'wt') as f:
    json.dump(before, f, sort_keys=True)
source_copy = EXEC / 'source'
for rel in source_names:
    dest = source_copy / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / rel, dest)
shutil.copy2('/tmp/recap_sealed_execution_004.py', EXEC / 'execution_driver.py')

def run(step, cmd, cwd):
    meta['steps'][step] = {'command': cmd, 'started_at_utc': now()}
    dump(EXEC / 'execution.json', meta)
    with (EXEC / f'{step}.stdout.txt').open('w') as stdout, (EXEC / f'{step}.stderr.txt').open('w') as stderr:
        process = subprocess.Popen(cmd, cwd=cwd, stdout=stdout, stderr=stderr)
        meta['steps'][step]['pid'] = process.pid
        dump(EXEC / 'execution.json', meta)
        code = process.wait()
    meta['steps'][step].update(returncode=code, finished_at_utc=now())
    dump(EXEC / 'execution.json', meta)
    (EXEC / f'{step}.md').write_text(f'# {step}: 原始终端输出\n\n退出码 `{code}`。\n\n## stdout\n\n```text\n'
        + (EXEC / f'{step}.stdout.txt').read_text() + '\n```\n\n## stderr\n\n```text\n'
        + (EXEC / f'{step}.stderr.txt').read_text() + '\n```\n')
    print(step + ': exit ' + str(code), flush=True)
    return code

try:
    cmd = [PYTHON, '-u', str(REPO / 'experiments/limitup_pilot/freeze_events_sealed.py'),
           '--raw', str(PAPER / 'data/raw'), '--raw-2026', str(RAW),
           '--frozen', str(BASE / 'events_frozen_001/events.parquet'), '--end', '20261116',
           '--out', str(TABLE_DIR), '--alias-conflict', 'current']
    assert run('step1_build', cmd, REPO / 'experiments/limitup_pilot') == 0, 'build failed; no evaluation'
    build = json.loads((TABLE_DIR / 'events_sealed.json').read_text())
    assert build['development_identical_to_frozen'] and not build['problems'], 'identity guard did not pass'
    assert build['last_day'] == '20261116' and build['development_rows'] == 120488
    assert sha(TABLE_DIR / 'events_sealed.parquet') == build['sha256']
    allowed = ('end', 'new_raw_files', 'rows', 'development_rows', 'development_rows_new_on_last_days',
               'rows_2026', 'days_2026', 'last_day', 'development_identical_to_frozen', 'alias_conflict_rule',
               'alias_conflicts_resolved', 'problems', 'sha256')
    dump(EXEC / 'build_counts_and_guard.json', {k:build[k] for k in allowed if k in build})
    EVAL.mkdir(exist_ok=False)
    meta['formal_evaluation_started'] = True
    meta['formal_evaluation_started_at_utc'] = now()
    meta['sealed_table_sha256'] = build['sha256']
    dump(EVAL / 'STARTED.json', {'source_commit': meta['source_commit'], 'started_at_utc': now(),
        'sealed_table_sha256': build['sha256'], 'one_shot': True, 'identity_guard_passed': True})
    cmd = [PYTHON, '-u', str(REPO / 'experiments/limitup_loop/sealed_eval.py'),
           '--table', str(TABLE_DIR / 'events_sealed.parquet'), '--runs', str(BASE / 'loop_B_001'), str(BASE / 'loop_C_001'),
           '--cache', str(EVAL / 'cache'), '--out', str(EVAL / 'sealed_eval.json')]
    assert run('step2_sealed_eval', cmd, REPO / 'experiments/limitup_loop') == 0, 'formal evaluation failed; do not rerun'
    meta['knowledge_probe_started'] = True
    wrapper = EXEC / 'probe_transport_wrapper.py'
    wrapper.write_text(Path('/tmp/recap_sealed_probe_transport_001.py').read_text().replace('/tmp/recap_sealed_7ccae98/', str(REPO) + '/'))
    cmd = [PYTHON, '-u', str(wrapper), '--table', str(TABLE_DIR / 'events_sealed.parquet'),
           '--out', str(EVAL / 'probe.json'), '--price-in', '4', '--price-out', '20',
           '--budget-file', str(EVAL / 'probe_budget.json')]
    assert run('step3_knowledge_probe', cmd, REPO / 'experiments/limitup_loop') == 0, 'knowledge probe failed; no automatic retry'
    meta['complete'] = True
except Exception as e:
    meta['complete'] = False
    meta['stopped_reason'] = str(e)
finally:
    after = {str(p): sha(p) for p in paths}
    with gzip.open(EXEC / 'inputs_after.sha256.json.gz', 'wt') as f:
        json.dump(after, f, sort_keys=True)
    meta['original_inputs_unchanged'] = before == after
    meta['input_files'] = len(before)
    if 'sealed_table_sha256' in meta:
        meta['sealed_table_unchanged'] = sha(TABLE_DIR / 'events_sealed.parquet') == meta['sealed_table_sha256']
    meta['seconds'] = time.monotonic() - start
    meta['finished_at_utc'] = now()
    dump(EXEC / 'execution.json', meta)
print('Registered execution finished; raw outputs saved as Markdown', flush=True)
sys.exit(0 if meta.get('complete') and meta['original_inputs_unchanged'] else 1)
