import concurrent.futures
import datetime as dt
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

BASE = Path('/workspace/public/paper3/limitup_pilot')
SRC = Path('/tmp/recap_order_recheck_8512bff/experiments/limitup_loop')
TABLE = BASE / 'events_frozen_001/events.parquet'
OUT = BASE / 'loop_order_recheck_001'
PYTHON = '/root/mambaforge/envs/mamba_qlib_26/bin/python'
sys.path.insert(0, str(SRC))
import core

def dump(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def snapshot(paths, target):
    data = {str(p): sha(p) for p in paths}
    with gzip.open(target, 'wt') as f:
        json.dump(data, f, sort_keys=True)
    return data

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

OUT.mkdir(exist_ok=False)
start = time.monotonic()
meta = {'source_commit': '8512bffabc3f2f04c8beeacc7606fe9ba079198c',
        'started_at_utc': now(), 'purpose': 'Registered order-cache sensitivity recheck along recorded paths',
        'no_llm_calls': True, 'no_2026_market_data': True,
        'promotion_access': 'Verification/sensitivity recheck only; no new proposals',
        'execution': 'B/C parallel; unchanged script defaults; original inputs preserved', 'stages': {}}
dump(OUT / 'summary.json', meta)
paths = [TABLE] + sorted(SRC.glob('*.py'))
for stage in ('B', 'C'):
    paths += sorted(p for p in (BASE / f'loop_{stage}_001').rglob('*')
                    if p.is_file() and p.suffix in ('.npy', '.json', '.jsonl'))
before = snapshot(paths, OUT / 'inputs_before.sha256.json.gz')
expected_sha = '3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf'
assert before[str(TABLE)] == expected_sha, 'frozen table hash mismatch'

test = subprocess.run([PYTHON, str(SRC / 'test_loop.py')], cwd=SRC, capture_output=True, text=True)
(OUT / 'test_loop.stdout.txt').write_text(test.stdout)
(OUT / 'test_loop.stderr.txt').write_text(test.stderr)
assert test.returncode == 0, 'synthetic tests failed'

for stage, root in [('B', 'R1'), ('C', 'R2')]:
    runs = BASE / f'loop_{stage}_001'
    target = BASE / f'loop_{stage}_001_recheck'
    target.mkdir(exist_ok=False)
    bench = core.Bench(str(TABLE), str(runs / 'loop_cache'), root=root, legacy_ids=True)
    expressions = {}
    orders = {}
    for ledger in sorted(runs.rglob('ledger.jsonl')):
        for line in ledger.read_text().splitlines():
            rec = json.loads(line)
            lists = []
            if rec['type'] == 'proposal' and rec['reject'] is None:
                lists = [rec['parent'], rec['parent'] + [f['expr'] for f in rec['features']]]
            elif rec['type'] == 'head_test':
                lists = [rec['head']]
            for exprs in lists:
                keys = tuple(bench.expr_column(e)[0] for e in exprs)
                orders.setdefault(frozenset(keys), set()).add(keys)
                expressions[keys] = exprs
    expressions.setdefault((), [])
    missing = []
    for exprs in expressions.values():
        mid = bench.model_id(exprs, core.SEEDS)
        for year in core.SEARCH_YEARS + core.PROMO_YEARS:
            p = runs / 'loop_cache' / f'{mid}_{year}.npy'
            if not p.is_file():
                missing.append(str(p))
    assert not missing, f'original cache incomplete: {missing}'
    aliases = {k for k, v in orders.items() if len(v) > 1}
    refits = [v for k, v in expressions.items() if k and frozenset(k) in aliases]
    dump(OUT / f'preflight_{stage}.json', {'root': root, 'unique_ordered_models': len(expressions),
         'aliased_feature_sets': len(aliases), 'ordered_models_to_refit': len(refits),
         'seed_fits_expected': len(refits) * 15, 'refit_expressions': refits, 'missing_cache_files': missing})
    meta['stages'][stage] = {'root': root, 'new_directory': str(target),
                            'ordered_models_to_refit': len(refits), 'expected_cache_files': len(refits) * 3}
    del bench
dump(OUT / 'summary.json', meta)

def run(stage):
    target = BASE / f'loop_{stage}_001_recheck'
    cmd = [PYTHON, '-u', str(SRC / 'recheck_order.py'), '--runs', str(BASE / f'loop_{stage}_001'),
           '--table', str(TABLE), '--cache', str(BASE / f'loop_{stage}_001/loop_cache'),
           '--new-cache', str(target / 'cache'), '--out', str(target / 'recheck.json')]
    dump(OUT / f'command_{stage}.json', cmd)
    with (target / 'stdout.txt').open('w') as stdout, (target / 'stderr.txt').open('w') as stderr:
        p = subprocess.Popen(cmd, cwd=SRC, stdout=stdout, stderr=stderr)
        dump(OUT / f'process_{stage}.json', {'pid': p.pid, 'started_at_utc': now(), 'command': cmd})
        code = p.wait()
    dump(target / 'exit.json', {'returncode': code, 'finished_at_utc': now()})
    return stage, code

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    futures = [pool.submit(run, s) for s in ('B', 'C')]
    for future in concurrent.futures.as_completed(futures):
        stage, code = future.result()
        meta['stages'][stage]['returncode'] = code
        meta['stages'][stage]['finished_at_utc'] = now()
        dump(OUT / 'summary.json', meta)
        print(f'Stage {stage} finished: exit {code}', flush=True)

after = snapshot(paths, OUT / 'inputs_after.sha256.json.gz')
meta['original_input_files'] = len(before)
meta['original_inputs_unchanged'] = before == after
meta['changed_inputs'] = [p for p in before if before[p] != after[p]]
meta['seconds'] = time.monotonic() - start
meta['finished_at_utc'] = now()
dump(OUT / 'summary.json', meta)
print('Rechecks complete; provenance written to ' + str(OUT), flush=True)
sys.exit(0 if before == after and all(s['returncode'] == 0 for s in meta['stages'].values()) else 1)
