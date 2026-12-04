import datetime as dt
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time

BASE = Path('/workspace/public/paper3')
PILOT = BASE / 'limitup_pilot'
REPO = Path('/tmp/recap_sealed_2830147')
OUT = PILOT / 'sealed_execution_003'
RAW = BASE / 'data/raw_sealed_2026_to_20261116_001'
TABLE = PILOT / 'events_sealed_002'
PYTHON = '/root/mambaforge/envs/mamba_qlib_26/bin/python'
OUT.mkdir(exist_ok=False)
start = time.monotonic()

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

meta = {'source_commit': '28301473acd41adeac256025e09cf753ce9d13cf', 'amendment': 1, 'user_cutoff_amendment': '20261116',
        'started_at_utc': now(), 'steps': {}, 'formal_evaluation_started': False,
        'raw_2026': str(RAW), 'sealed_table_directory': str(TABLE),
        'previous_failed_directory_preserved': True, 'no_2026_tick_data': True}
dump(OUT / 'preparation.json', meta)
previous = json.load(gzip.open(PILOT / 'sealed_execution_001/development_inputs_before.sha256.json.gz', 'rt'))
paths = [Path(p) for p in previous]
paths += sorted(p for kind in ('daily', 'stk_limit', 'limit_list_d', 'stock_st')
                for p in (RAW / kind).glob('*.csv.gz'))
paths += [REPO / p for p in ('docs/limitup/SEALED_EVAL_PLAN_20261117.md',
    'experiments/limitup_pilot/diagnose_code_conflict.py', 'experiments/limitup_pilot/freeze_events_sealed.py',
    'experiments/limitup_pilot/limitup_pilot.py', 'experiments/limitup_pilot/alpha158.py',
    'experiments/limitup_loop/sealed_eval.py', 'experiments/limitup_loop/knowledge_probe.py',
    'experiments/limitup_loop/proposer.py', 'experiments/limitup_loop/core.py', 'experiments/limitup_loop/dsl.py')]
before = {str(p): sha(p) for p in paths}
assert all(before[p] == v for p, v in previous.items()), 'original inputs changed since prior run'
with gzip.open(OUT / 'inputs_before.sha256.json.gz', 'wt') as f:
    json.dump(before, f, sort_keys=True)

def run(step, cmd, cwd):
    meta['steps'][step] = {'command': cmd, 'started_at_utc': now()}
    dump(OUT / 'preparation.json', meta)
    with (OUT / f'{step}.stdout.txt').open('w') as stdout, (OUT / f'{step}.stderr.txt').open('w') as stderr:
        process = subprocess.Popen(cmd, cwd=cwd, stdout=stdout, stderr=stderr)
        meta['steps'][step]['pid'] = process.pid
        dump(OUT / 'preparation.json', meta)
        code = process.wait()
    meta['steps'][step].update(returncode=code, finished_at_utc=now())
    dump(OUT / 'preparation.json', meta)
    (OUT / f'{step}.md').write_text(f'# {step}: 原始终端输出\n\n退出码 `{code}`。\n\n## stdout\n\n```text\n'
        + (OUT / f'{step}.stdout.txt').read_text() + '\n```\n\n## stderr\n\n```text\n'
        + (OUT / f'{step}.stderr.txt').read_text() + '\n```\n')
    print(step + ': exit ' + str(code), flush=True)
    return code

try:
    cmd = [PYTHON, '-u', str(REPO / 'experiments/limitup_pilot/diagnose_code_conflict.py'), str(RAW)]
    assert run('step1_diagnose', cmd, REPO / 'experiments/limitup_pilot') == 0, 'diagnostic failed'
    log = (OUT / 'step1_diagnose.stdout.txt').read_text()
    rows, sections, seen, duplicates, unexpected = [], [], set(), [], []
    section = None
    allowed = {'300114.SZ', '302132.SZ'}
    for line in log.splitlines():
        match = re.match(r'^(daily|stk_limit|limit_list_d|stock_st) (\S+): (\d+) conflicting \(code, date\);', line)
        if match:
            section = {'kind': match[1], 'file': match[2], 'pairs': int(match[3])}
            sections.append(section)
        match = re.match(r'^\s*(\d{6}\.[A-Z]+)\s+(\d{6}\.[A-Z]+)\s+(\d{8})(?:\s|$)', line)
        if match:
            assert section is not None, 'unscoped conflict row'
            row = {'kind': section['kind'], 'file': section['file'], 'orig_code': match[1],
                   'mapped_code': match[2], 'trade_date': match[3], 'printed_row': line.strip()}
            key = (row['kind'], row['file'], row['orig_code'], row['trade_date'])
            if key in seen:
                duplicates.append(row)
            seen.add(key)
            if row['orig_code'] not in allowed or row['mapped_code'] != '302132.SZ':
                unexpected.append(row)
            rows.append(row)
    unique_pairs = {(r['kind'], r['file'], r['mapped_code'], r['trade_date']) for r in rows}
    assert len(unique_pairs) == sum(s['pairs'] for s in sections), 'diagnostic row parser coverage mismatch'
    for kind, file, code, date in unique_pairs:
        pair_codes = {r['orig_code'] for r in rows if (r['kind'], r['file'], r['mapped_code'], r['trade_date']) == (kind, file, code, date)}
        if pair_codes != allowed:
            unexpected.append({'kind': kind, 'file': file, 'mapped_code': code, 'trade_date': date, 'orig_codes': sorted(pair_codes)})
    permitted = not duplicates and not unexpected
    dump(OUT / 'diagnostic_decision.json', {'permitted_to_build': permitted, 'conflicting_pairs': len(unique_pairs),
         'printed_rows': len(rows), 'sections': sections, 'rows': rows, 'duplicate_same_orig_code_date': duplicates,
         'unexpected_codes_or_pairs': unexpected, 'decision': 'continue with registered current-code rule' if permitted else 'stop'})
    assert permitted, 'unexpected codes or duplicate orig_code/day: stop and report diagnostic'
    cmd = [PYTHON, '-u', str(REPO / 'experiments/limitup_pilot/freeze_events_sealed.py'),
           '--raw', str(BASE / 'data/raw'), '--raw-2026', str(RAW),
           '--frozen', str(PILOT / 'events_frozen_001/events.parquet'), '--end', '20261116',
           '--out', str(TABLE), '--alias-conflict', 'current']
    assert run('step3_build', cmd, REPO / 'experiments/limitup_pilot') == 0, 'build failed: do not evaluate'
    built = json.loads((TABLE / 'events_sealed.json').read_text())
    assert built['development_identical_to_frozen'] and not built['problems'], 'development identity guard failed'
    assert built['last_day'] == '20261116', 'construction does not reach registered end'
    meta['ready_for_one_shot_evaluation'] = True
except Exception as e:
    meta['ready_for_one_shot_evaluation'] = False
    meta['stopped_reason'] = str(e)
    print('Stopped before formal evaluation; see Markdown logs', flush=True)
finally:
    after = {str(p): sha(p) for p in paths}
    with gzip.open(OUT / 'inputs_after_preparation.sha256.json.gz', 'wt') as f:
        json.dump(after, f, sort_keys=True)
    meta['original_inputs_unchanged'] = before == after
    meta['input_files'] = len(before)
    meta['finished_at_utc'] = now()
    meta['seconds'] = time.monotonic() - start
    dump(OUT / 'preparation.json', meta)
sys.exit(0 if meta.get('ready_for_one_shot_evaluation') and meta['original_inputs_unchanged'] else 1)
