"""Run the registered B/C verification independently; never select new models."""
from concurrent.futures import ThreadPoolExecutor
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

ROOT = Path('/workspace/public/paper3/limitup_pilot')
OUT = ROOT / 'loop_audit_001'
WORK = Path('/tmp/recap_loop_audit_1c6f318')
SOURCE = WORK / 'experiments/limitup_loop/audit_loop.py'
PYTHON = '/root/mambaforge/envs/mamba_qlib_26/bin/python'
OBSERVER = '/tmp/recap_loop_audit_observer_001.py'
TABLE = ROOT / 'events_frozen_001/events.parquet'
STARTED = time.monotonic()


def atomic(path, value):
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2))
    tmp.replace(path)


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as file:
        for block in iter(lambda: file.read(4 * 1024 * 1024), b''):
            h.update(block)
    return str(path), {'bytes': path.stat().st_size, 'sha256': h.hexdigest()}


def snapshot():
    paths = {TABLE, SOURCE, SOURCE.parent / 'core.py', SOURCE.parent / 'dsl.py'}
    for phase in ('B', 'C'):
        run = ROOT / f'loop_{phase}_001'
        paths.update(run.rglob('ledger.jsonl'))
        paths.update(run.rglob('summary.json'))
        paths.update(run.glob('loop_budget*.json'))
        paths.update((run / 'loop_cache').rglob('*'))
    files = sorted(p for p in paths if p.is_file())
    with ThreadPoolExecutor(max_workers=8) as executor:
        return dict(executor.map(digest, files))


def save_snapshot(name, data):
    with gzip.open(OUT / name, 'wt') as file:
        json.dump(data, file, sort_keys=True)


plan = {
    'purpose': 'Verification of stored B/C results, not new proposal evaluation or selection',
    'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=WORK, text=True).strip(),
    'started_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
    'refit_per_stage': 12, 'audit_default_seed_unchanged': 20261117,
    'repeated_promotion_access': True, 'no_new_selection': True,
    'no_language_model_calls': True, 'no_2026_market_data': True,
    'concurrency': 'B and C independent; auditor fits five single-thread seeds per year',
    'progress_observer': 'sys.settrace in parent process only; no numerical/state mutation',
    'commands': {},
}
atomic(OUT / 'run_plan.json', plan)
atomic(OUT / 'status.json', {'state': 'snapshot_before', 'started_at_utc': plan['started_at_utc']})
before = snapshot()
save_snapshot('inputs_before.sha256.json.gz', before)
env = os.environ.copy()
env['PYTHONPATH'] = '/tmp/recap_freeze_events_deps'
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    env[key] = '1'
for key in ('AUDIT_SMOKE', 'ANTHROPIC_API_KEY', 'ANTHROPIC_AUTH_TOKEN', 'OPENAI_API_KEY', 'GEMINI_API_KEY'):
    env.pop(key, None)
jobs = {}
for phase in ('B', 'C'):
    args = ['--runs', str(ROOT / f'loop_{phase}_001'), '--table', str(TABLE),
            '--cache', str(ROOT / f'loop_{phase}_001/loop_cache'), '--refit', '12']
    command = [PYTHON, '-u', OBSERVER, str(SOURCE), str(OUT / f'progress_{phase}.jsonl'), *args]
    log = (OUT / f'phase_{phase}_AUDIT.md').open('w')
    log.write(f'# Phase {phase}: independent loop audit\n\nSecond/third level verification; repeated promotion access, no new selection.\n\n```text\n')
    log.flush()
    process = subprocess.Popen(command, cwd=SOURCE.parent, env=env, stdout=log, stderr=subprocess.STDOUT)
    jobs[phase] = {'process': process, 'log': log, 'pid': process.pid, 'command': command}
    plan['commands'][phase] = command
atomic(OUT / 'run_plan.json', plan)


def progress():
    output = {}
    for phase, job in jobs.items():
        path = OUT / f'progress_{phase}.jsonl'
        events = []
        if path.exists():
            for line in path.read_text().splitlines():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
        last = events[-1] if events else None
        done = [e for e in events if e['event'] == 'refit_model_complete']
        output[phase] = {'pid': job['pid'], 'returncode': job['process'].poll(),
                         'refit_models_complete': len(done), 'last_event': last}
    return output


while True:
    phases = progress()
    state = {'state': 'running', 'updated_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
             'seconds': time.monotonic() - STARTED, 'phases': phases}
    atomic(OUT / 'status.json', state)
    text = '# B/C loop verification progress\n\n'
    for phase, entry in phases.items():
        last = entry['last_event'] or {}
        text += f"- {phase}: {entry['refit_models_complete']}/12 models complete; last event `{last.get('event')}`; exit `{entry['returncode']}`.\n"
    (OUT / 'PROGRESS.md').write_text(text)
    if all(job['process'].poll() is not None for job in jobs.values()):
        break
    time.sleep(15)
for job in jobs.values():
    job['log'].write(f"\n```\n\nExit code: {job['process'].returncode}\n")
    job['log'].close()
after = snapshot()
save_snapshot('inputs_after.sha256.json.gz', after)
unchanged = before == after
results = {}
for phase, job in jobs.items():
    text = (OUT / f'phase_{phase}_AUDIT.md').read_text()
    matches = re.findall(r'(\d+) ledgers replayed, (\d+) failed checks', text)
    results[phase] = {'returncode': job['process'].returncode,
                      'ledgers': int(matches[-1][0]) if matches else None,
                      'failed_checks': int(matches[-1][1]) if matches else None,
                      'notes': re.findall(r'^note: (.*)$', text, re.MULTILINE),
                      'failure_lines': re.findall(r'^FAIL (.*)$', text, re.MULTILINE)}
passed = unchanged and all(r['returncode'] == 0 and r['ledgers'] == 20 and r['failed_checks'] == 0 for r in results.values())
manifest = {**plan, 'results': results, 'input_files_verified': len(before), 'inputs_unchanged': unchanged,
            'passed': passed, 'seconds': time.monotonic() - STARTED,
            'finished_at_utc': dt.datetime.now(dt.timezone.utc).isoformat()}
atomic(OUT / 'summary.json', manifest)
report = '# 阶段 B/C 独立核对报告\n\n'
report += '本次再次读取 2023 搜索窗和 2024–2025 晋级窗，仅重算并核对已存结果，不做新提议、模型选择或验收规则调整。未调用语言模型，未读取 2026 年行情。\n\n'
report += f"审计脚本提交：`{plan['source_commit']}`；每阶段按脚本默认固定种子抽样重拟合 12 个模型配置。\n\n"
report += f"总体：**{'全部通过' if passed else '存在失败，见下方记录'}**；原输入文件哈希 {'全部不变' if unchanged else '发生变化'}。\n\n"
for phase, result in results.items():
    report += f"## 阶段 {phase}\n\n退出码 `{result['returncode']}`；重放账本 `{result['ledgers']}`；失败项 `{result['failed_checks']}`。\n\n"
    report += '\n'.join('- ' + note for note in result['notes']) + '\n\n'
    report += f"[完整输出](phase_{phase}_AUDIT.md)\n\n"
    if result['failure_lines']:
        report += '```text\n' + '\n'.join(result['failure_lines']) + '\n```\n\n'
report += f"输入快照覆盖 {len(before)} 个文件（冻结表、账本、汇总、费用账本、缓存和相关源码），前后 SHA256 对比结果 `{unchanged}`。\n"
(OUT / 'REPORT.md').write_text(report)
atomic(OUT / 'status.json', {'state': 'completed' if passed else 'failed', 'updated_at_utc': manifest['finished_at_utc'],
                            'seconds': manifest['seconds'], 'phases': progress(), 'passed': passed, 'inputs_unchanged': unchanged})
print(json.dumps({'state': 'completed' if passed else 'failed', 'report': str(OUT / 'REPORT.md')}, ensure_ascii=False))
raise SystemExit(0 if passed else 1)
