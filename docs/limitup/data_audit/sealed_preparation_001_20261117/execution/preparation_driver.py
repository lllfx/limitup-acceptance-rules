import datetime as dt
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

BASE = Path('/workspace/public/paper3')
PILOT = BASE / 'limitup_pilot'
REPO = Path('/tmp/recap_sealed_7ccae98')
OUT = PILOT / 'sealed_execution_001'
RAW = BASE / 'data/raw_sealed_2026_001'
PYTHON = '/root/mambaforge/envs/mamba_qlib_26/bin/python'
KINDS = ('daily', 'stk_limit', 'limit_list_d', 'stock_st')
OUT.mkdir(exist_ok=False)
RAW.mkdir(exist_ok=False)
start = time.monotonic()

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n')

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

info = {'source_commit': '7ccae988bd036c0abde180866d6cc7675ca01040', 'started_at_utc': now(),
        'raw_development': str(BASE / 'data/raw'), 'raw_2026': str(RAW),
        'frozen_table': str(PILOT / 'events_frozen_001/events.parquet'),
        'sealed_table_directory': str(PILOT / 'events_sealed_001'),
        'stage3_started': False, 'no_2026_tick_data': True, 'steps': {}}
dump(OUT / 'preparation.json', info)

sources = [REPO / p for p in ('experiments/exp0_timersi_ashare/scripts/download_tushare.py',
    'experiments/limitup_pilot/freeze_events_sealed.py', 'experiments/limitup_pilot/limitup_pilot.py',
    'experiments/limitup_pilot/alpha158.py', 'experiments/limitup_loop/sealed_eval.py',
    'experiments/limitup_loop/core.py', 'experiments/limitup_loop/dsl.py',
    'experiments/limitup_loop/knowledge_probe.py', 'experiments/limitup_loop/proposer.py',
    'experiments/limitup_loop/promo_decomp.py')]
old = [PILOT / 'events_frozen_001/events.parquet'] + sources
for kind in KINDS:
    old += sorted(p for p in (BASE / 'data/raw' / kind).glob('*.csv.gz')
                  if ('202001' <= p.name[:6] <= '202512' if kind == 'stock_st' else '20200101' <= p.name[:8] <= '20251231'))
for stage in ('B', 'C'):
    old += sorted(p for p in (PILOT / f'loop_{stage}_001').rglob('*') if p.is_file() and p.suffix in ('.json', '.jsonl', '.npy'))
before = {str(p): digest(p) for p in old}
with gzip.open(OUT / 'development_inputs_before.sha256.json.gz', 'wt') as f:
    json.dump(before, f, sort_keys=True)
assert before[str(PILOT / 'events_frozen_001/events.parquet')] == '3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf'
prior = json.loads((PILOT / 'events_frozen_001/execution.json').read_text())
for rel in ('experiments/limitup_pilot/limitup_pilot.py', 'experiments/limitup_pilot/alpha158.py'):
    assert digest(REPO / rel) == prior['source_sha256'][rel], 'development feature source changed: ' + rel

def run(step, cmd, cwd):
    info['steps'][step] = {'command': cmd, 'started_at_utc': now()}
    dump(OUT / 'preparation.json', info)
    with (OUT / f'{step}.stdout.txt').open('w') as stdout, (OUT / f'{step}.stderr.txt').open('w') as stderr:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=stdout, stderr=stderr)
        info['steps'][step]['pid'] = p.pid
        dump(OUT / 'preparation.json', info)
        code = p.wait()
    info['steps'][step].update(returncode=code, finished_at_utc=now())
    dump(OUT / 'preparation.json', info)
    (OUT / f'{step}.md').write_text(f'# {step}: 原始终端输出\n\n退出码 `{code}`。\n\n## stdout\n\n```text\n'
        + (OUT / f'{step}.stdout.txt').read_text() + '\n```\n\n## stderr\n\n```text\n'
        + (OUT / f'{step}.stderr.txt').read_text() + '\n```\n')
    print(step + ': exit ' + str(code), flush=True)
    return code

try:
    cmd = [PYTHON, '-u', str(REPO / 'experiments/exp0_timersi_ashare/scripts/download_tushare.py'),
           '--out', str(RAW), '--start', '20260101', '--end', '20261117',
           '--apis', ','.join(KINDS)]
    code = run('step1_download', cmd, REPO)
    log = (OUT / 'step1_download.stdout.txt').read_text()
    assert code == 0, 'download failed; sealed construction not started'
    assert not re.search(r'^ERROR ', log, re.M), 'download reports job errors; construction not started'
    calendar = re.search(r'^(\d+) trade dates (\d{8})\.\.(\d{8})$', log, re.M)
    assert calendar, 'download calendar count unavailable'
    counts = {kind: len(list((RAW / kind).glob('*.csv.gz'))) for kind in KINDS}
    dates = {kind: {p.name[:8] for p in (RAW / kind).glob('*.csv.gz')} for kind in KINDS[:3]}
    assert all(counts[k] == int(calendar[1]) for k in KINDS[:3]), 'download file count mismatch'
    assert dates['daily'] == dates['stk_limit'] == dates['limit_list_d'], 'download date filenames differ'
    assert calendar[3] == '20261117', 'download calendar does not reach registered end'
    assert all(p.name[:4] == '2026' for kind in KINDS for p in (RAW / kind).glob('*.csv.gz'))
    dump(OUT / 'download_file_counts.json', {'kinds': counts, 'trade_dates': int(calendar[1]),
         'first_day': calendar[2], 'last_day': calendar[3], 'contents_opened_after_download': False,
         'filenames': {kind: sorted(p.name for p in (RAW / kind).glob('*.csv.gz')) for kind in KINDS}})
    cmd = [PYTHON, '-u', str(REPO / 'experiments/limitup_pilot/freeze_events_sealed.py'),
           '--raw', str(BASE / 'data/raw'), '--raw-2026', str(RAW),
           '--frozen', str(PILOT / 'events_frozen_001/events.parquet'), '--end', '20261117',
           '--out', str(PILOT / 'events_sealed_001')]
    code = run('step2_build', cmd, REPO / 'experiments/limitup_pilot')
    assert code == 0, 'step 2 failed: do not run sealed evaluation; report error to user'
    built = json.loads((PILOT / 'events_sealed_001/events_sealed.json').read_text())
    assert built['development_identical_to_frozen'], 'development identity guard failed'
    assert built['last_day'] == '20261117', 'daily data does not reach registered end'
    info['ready_for_one_shot_evaluation'] = True
except Exception as e:
    info['stopped_reason'] = str(e)
    info['ready_for_one_shot_evaluation'] = False
    print('Preparation stopped; see preparation.json and Markdown logs', flush=True)
finally:
    after = {str(p): digest(p) for p in old}
    with gzip.open(OUT / 'development_inputs_after_preparation.sha256.json.gz', 'wt') as f:
        json.dump(after, f, sort_keys=True)
    info['original_inputs_unchanged'] = before == after
    info['original_input_files'] = len(before)
    info['finished_at_utc'] = now()
    info['seconds'] = time.monotonic() - start
    dump(OUT / 'preparation.json', info)
sys.exit(0 if info.get('ready_for_one_shot_evaluation') and info['original_inputs_unchanged'] else 1)
