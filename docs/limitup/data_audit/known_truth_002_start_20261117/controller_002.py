"""Execute frozen known-truth jobs once; save every stdout/stderr stream to Markdown."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import time

REPO = Path('/tmp/recap_known_truth_c3c8526')
CODE = REPO / 'experiments/limitup_loop'
OUT = Path('/workspace/public/paper3/limitup_pilot/known_truth_002')
TABLE = Path('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet')
PY = '/root/mambaforge/envs/mamba_qlib_26/bin/python'
START = time.time()


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def save(name, obj):
    p = OUT / name
    tmp = p.with_suffix(p.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2) + '\n')
    tmp.replace(p)


def main():
    (OUT / 'execution_lock').mkdir(exist_ok=False)
    assert (OUT / 'preflight_tests.exitcode.txt').read_text().strip() == '0'
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO).decode().strip()
    assert commit.startswith('c3c8526')
    sha = hashlib.file_digest(TABLE.open('rb'), 'sha256').hexdigest() if hasattr(hashlib, 'file_digest') else hashlib.sha256(TABLE.read_bytes()).hexdigest()
    assert sha == '3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf'
    source = OUT / 'execution/source'
    source.mkdir(parents=True)
    sources = {}
    for p in sorted(CODE.iterdir()):
        if p.suffix in ('.py', '.sh'):
            shutil.copyfile(p, source / p.name)
            sources[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    shutil.copyfile(REPO / 'docs/limitup/KNOWN_TRUTH_PLAN_20261117.md', source / 'KNOWN_TRUTH_PLAN_20261117.md')
    env = os.environ.copy()
    env['PATH'] = str(Path(PY).parent) + os.pathsep + env['PATH']
    env['PYTHONPATH'] = '/tmp/recap_freeze_events_deps'
    env['PYTHONUNBUFFERED'] = '1'
    env['N_JOBS'] = '16'
    tmp = OUT / 'joblib_tmp'
    tmp.mkdir(exist_ok=False)
    env['JOBLIB_TEMP_FOLDER'] = str(tmp)
    for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
        env[name] = '1'
    specs = []
    for root in ('R1', 'R2'):
        specs.append((f'calib_{root}', [PY, '-u', 'calibrate_rules.py', '--table', str(TABLE), '--cache', str(OUT / 'cache'), '--out', str(OUT / f'calib_{root}'), '--root', root, '--n-jobs', '16']))
    for root in ('R1', 'R2'):
        for strength in (0, 10, 20):
            specs.append((f'planted_{root}_{strength:02d}', ['bash', 'run_planted.sh', root, str(strength), str(TABLE), str(OUT)]))
    save('manifest.json', {'commit': commit, 'started_utc': utc(), 'controller_pid': os.getpid(),
                           'table': str(TABLE), 'table_sha256': sha, 'source_sha256': sources,
                           'n_jobs_per_lane': 16, 'lanes': 8, 'thread_limit_per_fit': 1,
                           'preserved_design': '2 roots; 390 single edits/root; 60 runs, 6 rounds x 8 proposals; no LLM or sealed data',
                           'execution_change': '8 parallel lanes, n_jobs=16 in every lane; statistical parameters unchanged',
                           'joblib_temp_folder': str(tmp), 'previous_failed_attempt': 'known_truth_001 (ENOSPC, preserved)', 'commands': dict(specs)})
    procs, state = [], {'started_utc': utc(), 'status': 'running', 'jobs': {}}
    for name, cmd in specs:
        log = (OUT / f'{name}.md').open('w', buffering=1)
        log.write(f'# {name}\n\nFrozen commit: {commit}\n\n```text\n')
        log.flush()
        p = subprocess.Popen(cmd, cwd=CODE, env=env, stdout=log, stderr=subprocess.STDOUT)
        procs.append((name, p, log))
        state['jobs'][name] = {'pid': p.pid, 'status': 'running', 'started_utc': utc()}
    save('status.json', state)
    while procs:
        pending = []
        for name, p, log in procs:
            ret = p.poll()
            if ret is None:
                pending.append((name, p, log))
            else:
                log.write(f'\n```\n\nExit code: {ret}\n')
                log.close()
                state['jobs'][name].update(status='completed' if ret == 0 else 'failed', exitcode=ret, ended_utc=utc())
                save('status.json', state)
        procs = pending
        if procs:
            time.sleep(10)
    if any(j['exitcode'] for j in state['jobs'].values()):
        state.update(status='failed_jobs_preserved', ended_utc=utc())
        save('status.json', state)
        return
    commands = [
        ('calibration_summary', [PY, 'calibrate_rules.py', '--summarize', str(OUT / 'calib_R1'), str(OUT / 'calib_R2')]),
        ('planted_summary', [PY, 'summarize_planted.py', str(OUT)]),
        ('audit_original', [PY, 'audit_loop.py', '--runs', str(OUT), '--table', str(TABLE), '--cache', str(OUT / 'cache'), '--ordered-ids']),
    ]
    state['postprocess'] = {}
    for name, cmd in commands:
        with (OUT / f'{name}.md').open('w') as log:
            log.write(f'# {name}\n\n```text\n')
            log.flush()
            p = subprocess.run(cmd, cwd=CODE, env=env, stdout=log, stderr=subprocess.STDOUT)
            log.write(f'\n```\n\nExit code: {p.returncode}\n')
        state['postprocess'][name] = {'exitcode': p.returncode}
        save('status.json', state)
    state.update(status='completed' if all(v['exitcode'] == 0 for v in state['postprocess'].values()) else 'completed_with_postprocess_failure',
                 ended_utc=utc(), elapsed_seconds=time.time() - START)
    save('status.json', state)


if __name__ == '__main__':
    main()
