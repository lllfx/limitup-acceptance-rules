"""Transfer orchestration of known_truth_002 without signalling any fitting process.

The old controller and its sequential shell drivers are stopped individually.
Their live Python children are observed, never restarted. New independent run IDs
use eight joblib workers under the same aggregate 128-worker ceiling. Linux only.
The frozen fitting sources, cache, input and all statistical settings are retained.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time
import traceback


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def save(path, obj):
    tmp = path.with_suffix(path.suffix + '.scheduler.tmp')
    tmp.write_text(json.dumps(obj, indent=2) + '\n')
    tmp.replace(path)


def proc(pid):
    p = Path('/proc') / str(pid)
    try:
        a = (p / 'stat').read_text().rsplit(')', 1)[1].split()
        return dict(pid=pid, state=a[0], ppid=int(a[1]), start=int(a[19]),
                    waitstatus=int(a[49]), argv=(p / 'cmdline').read_bytes().decode().split('\0')[:-1])
    except FileNotFoundError:
        return None


def same(identity):
    now = proc(identity['pid'])
    if now is None or now['start'] != identity['start']:
        raise RuntimeError('Process disappeared or PID was reused: %s' % identity['pid'])
    return now


def send(identity, sig):
    same(identity)
    os.kill(identity['pid'], sig)  # Never killpg: fits must continue.


def stop(identity):
    send(identity, signal.SIGSTOP)
    for _ in range(100):
        if same(identity)['state'] in ('T', 't'):
            return
        time.sleep(.02)
    raise RuntimeError('Process did not stop: %s' % identity['pid'])


def children(pid):
    return [int(x) for x in (Path('/proc') / str(pid) / 'task' / str(pid) / 'children').read_text().split()]


def grid():
    # Round robin over cells, independent of any observed gain or acceptance.
    return [(f'loop_{root}_planted{s:02d}_{i}', root, s, i)
            for i in range(10) for root in ('R1', 'R2') for s in (0, 10, 20)]


def completed(root, name):
    path = root / name
    summary = json.loads((path / 'summary.json').read_text())
    rows = [json.loads(line) for line in (path / 'ledger.jsonl').read_text().splitlines()]
    assert rows[-1] == dict(type='summary', **summary), name
    assert summary['rounds'] == 6 and summary['returned'] == 48, name
    assert summary['proposer'] == 'planted', name
    assert name == 'loop_%s_planted%02d_%d' % (summary['root'],
        next(s for s in (0, 10, 20) if f'planted{s:02d}_' in name), summary['run_id'])
    assert sum(r['type'] == 'proposal' for r in rows) == 48, name
    return True


def available(active, limit=128, size=8):
    return max(0, (limit - sum(x['workers'] for x in active.values())) // size)


def prefix(path):
    data = path.read_bytes()
    return dict(path=str(path), length=len(data), sha256=hashlib.sha256(data).hexdigest())


def check_prefix(item):
    with open(item['path'], 'rb') as f:
        data = f.read(item['length'])
    assert len(data) == item['length'] and hashlib.sha256(data).hexdigest() == item['sha256'], item['path']


def validate_finish(root, name):
    if name.startswith('calib_'):
        meta = json.loads((root / name / 'meta.json').read_text())
        assert meta['root'] == name[-2:]
        assert len((root / name / 'edits.jsonl').read_text().splitlines()) == 390
    else:
        completed(root, name)


def main(args):
    out, code = args.out.resolve(), args.code.resolve()
    manifest = json.loads((out / 'manifest.json').read_text())
    assert manifest['commit'].startswith('c3c8526')
    for name, sha in manifest['source_sha256'].items():
        assert hashlib.sha256((code / name).read_bytes()).hexdigest() == sha, name
    assert hashlib.sha256(args.table.read_bytes()).hexdigest() == manifest['table_sha256']
    original = json.loads((out / 'status.json').read_text())
    assert original['status'] == 'running'
    old = proc(manifest['controller_pid'])
    assert old and any('recap_known_truth_controller_002.py' in x for x in old['argv'])
    drivers = {k: proc(v['pid']) for k, v in original['jobs'].items() if k.startswith('planted_')}
    assert len(drivers) == 6
    for name, ident in drivers.items():
        assert ident and ident['ppid'] == old['pid'] and 'run_planted.sh' in ident['argv'], name
    print('Preflight: frozen sources/input verified; six sequential drivers identified.', flush=True)
    if not args.execute:
        print('Plan only. --execute transfers scheduling; no fit will receive a signal.')
        return
    (out / 'reschedule_lock').mkdir(exist_ok=False)
    claims = out / 'scheduling_claims'
    claims.mkdir(exist_ok=False)
    paused, active, done, snapshots = [], {}, [], []
    committed = False
    try:
        stop(old)
        paused.append(old)
        for ident in drivers.values():
            stop(ident)
            paused.append(ident)
        # A stopped shell cannot start another run. Its current Python child
        # may finish and become a zombie; the exit status remains readable.
        original = json.loads((out / 'status.json').read_text())
        for name in ('calib_R1', 'calib_R2'):
            ident = proc(original['jobs'][name]['pid'])
            if ident is None and original['jobs'][name]['status'] == 'completed':
                validate_finish(out, name)
                done.append(name)
                continue
            assert ident and ident['ppid'] == old['pid'] and 'calibrate_rules.py' in ident['argv']
            active[name] = dict(identity=ident, workers=16, inherited=True)
        for lane, driver in drivers.items():
            kids = [proc(pid) for pid in children(driver['pid'])]
            assert len(kids) <= 1, (lane, kids)
            if not kids:
                continue
            ident = kids[0]
            if ident['state'] == 'Z':
                assert os.waitstatus_to_exitcode(ident['waitstatus']) == 0, lane
                continue
            argv = ident['argv']
            assert 'run_loop.py' in argv and argv[argv.index('--n-jobs')+1] == '16', lane
            dest = Path(argv[argv.index('--out')+1])
            lane_root, lane_strength = lane[len('planted_'):].split('_')
            assert dest.parent == out and dest.name.startswith(f'loop_{lane_root}_planted{lane_strength}_'), lane
            active[dest.name] = dict(identity=ident, workers=16, inherited=True)
        expected = {name for name, _, _, _ in grid()}
        assert {n for n in active if n.startswith('loop_')} <= expected
        for name, root, strength, run_id in grid():
            path = out / name
            if path.exists():
                if name not in active:
                    completed(out, name)
                    done.append(name)
                for f in ('ledger.jsonl', 'summary.json'):
                    if (path / f).exists():
                        snapshots.append(prefix(path / f))
        for root in ('R1', 'R2'):
            path = out / ('calib_' + root) / 'edits.jsonl'
            if path.exists():
                snapshots.append(prefix(path))
        pending = [item for item in grid() if item[0] not in active and item[0] not in done]
        assert len(done) + len(active) + len(pending) == 62
        for name in list(done) + list(active):
            with (claims / (name + '.json')).open('x') as f:
                json.dump(dict(name=name, ownership='preserved', at=utc()), f)
        change = dict(at=utc(), scheduler_pid=os.getpid(), previous_controller=old,
                      stopped_drivers=drivers, adopted=active, completed=done, pending=[x[0] for x in pending],
                      prefix_snapshots=snapshots, worker_limit=128, new_run_workers=8,
                      reason='User authorized more independent queues to reduce batch tail idle time.',
                      frozen_commit=manifest['commit'], table_sha256=manifest['table_sha256'],
                      estimator_seeds_rounds_rules_changed=False)
        save(out / 'scheduling_change.json', change)
        state = dict(started_utc=original['started_utc'], status='running',
                     scheduler_pid=os.getpid(), scheduling_change='scheduling_change.json',
                     jobs={n: dict(status='completed', preserved=True) for n in done})
        for name, item in active.items():
            state['jobs'][name] = dict(pid=item['identity']['pid'], status='running',
                                       workers=item['workers'], preserved=True)
        save(out / 'status_before_reschedule.json', original)
        committed = True  # From here forward, old drivers must never resume.
        save(out / 'status.json', state)
        (out / 'controller.pid').write_text(str(os.getpid()) + '\n')
        env = os.environ.copy()
        env['PATH'] = str(Path(args.python).parent) + os.pathsep + env['PATH']
        env['PYTHONPATH'] = '/tmp/recap_freeze_events_deps'
        env['PYTHONUNBUFFERED'] = '1'
        env['JOBLIB_TEMP_FOLDER'] = str(out / 'joblib_tmp')
        for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
            env[key] = '1'
        (out / 'scheduled_logs').mkdir(exist_ok=False)
        failures = []
        print('Transferred: %d active, %d complete, %d pending; fits untouched.' %
              (len(active), len(done), len(pending)), flush=True)
        while active or (pending and not failures):
            changed = False
            for name, item in list(active.items()):
                if item['inherited']:
                    ident = same(item['identity'])
                    ret = os.waitstatus_to_exitcode(ident['waitstatus']) if ident['state'] == 'Z' else None
                else:
                    ret = item['process'].poll()
                if ret is None:
                    continue
                try:
                    if ret != 0:
                        raise RuntimeError('exit code %d' % ret)
                    validate_finish(out, name)
                except Exception as exc:
                    failures.append(dict(name=name, error=str(exc)))
                state['jobs'][name].update(status='failed' if any(x['name'] == name for x in failures) else 'completed',
                                           exitcode=ret, ended_utc=utc())
                if not item['inherited']:
                    item['log'].write('\n```\n\nExit code: %s\n' % ret)
                    item['log'].close()
                del active[name]
                changed = True
            while pending and not failures and available(active):
                name, root, strength, run_id = pending.pop(0)
                assert not (out / name).exists(), name
                cmd = [args.python, '-u', 'run_loop.py', '--table', str(args.table),
                       '--cache', str(out / 'cache'), '--out', str(out / name), '--root', root,
                       '--proposer', 'planted', '--strength', str(strength), '--run-id', str(run_id),
                       '--n-jobs', '8']
                with (claims / (name + '.json')).open('x') as f:
                    json.dump(dict(name=name, command=cmd, claimed_utc=utc()), f)
                log = (out / 'scheduled_logs' / (name + '.md')).open('x', buffering=1)
                log.write('# ' + name + '\n\n```text\n')
                p = subprocess.Popen(cmd, cwd=code, env=env, stdout=log, stderr=subprocess.STDOUT)
                active[name] = dict(process=p, workers=8, inherited=False, log=log)
                state['jobs'][name] = dict(pid=p.pid, status='running', workers=8, started_utc=utc())
                print('Started %s pid=%d workers=8' % (name, p.pid), flush=True)
                changed = True
            state['queue'] = dict(pending=[x[0] for x in pending], running=len(active),
                                  worker_slots=sum(x['workers'] for x in active.values()),
                                  updated_utc=utc())
            assert state['queue']['worker_slots'] <= 128
            if changed:
                print('Queue: active=%d pending=%d slots=%d' % (len(active), len(pending), state['queue']['worker_slots']), flush=True)
            save(out / 'status.json', state)
            if active:
                time.sleep(5)
        # Every adopted fitting process has now exited. Only the stopped
        # orchestration processes are terminated, individually, never a group.
        for ident in reversed(paused):
            send(ident, signal.SIGKILL)
        for item in snapshots:
            check_prefix(item)
        save(out / 'scheduling_preservation_check.json', dict(at=utc(), unchanged_prefixes=len(snapshots), passed=True))
        if failures:
            state.update(status='failed_jobs_preserved', failures=failures, pending=[x[0] for x in pending])
            save(out / 'status.json', state)
            return
        for name, *_ in grid():
            completed(out, name)
        commands = [
            ('calibration_summary', [args.python, 'calibrate_rules.py', '--summarize', str(out/'calib_R1'), str(out/'calib_R2')]),
            ('planted_summary', [args.python, 'summarize_planted.py', str(out)]),
            ('audit_original', [args.python, 'audit_loop.py', '--runs', str(out), '--table', str(args.table), '--cache', str(out/'cache'), '--ordered-ids'])]
        state['postprocess'] = {}
        for name, cmd in commands:
            with (out / (name+'.md')).open('x') as log:
                log.write('# '+name+'\n\n```text\n')
                log.flush()
                p = subprocess.run(cmd, cwd=code, env=env, stdout=log, stderr=subprocess.STDOUT)
                log.write('\n```\n\nExit code: %s\n' % p.returncode)
            state['postprocess'][name] = dict(exitcode=p.returncode)
            save(out / 'status.json', state)
        state.update(status='completed' if all(x['exitcode']==0 for x in state['postprocess'].values())
                     else 'completed_with_postprocess_failure', ended_utc=utc())
        save(out / 'status.json', state)
    except BaseException:
        if not committed:
            # No new run was started; return orchestration to the original owner.
            for ident in reversed(paused):
                send(ident, signal.SIGCONT)
        else:
            save(out / 'scheduler_error.json', dict(at=utc(), traceback=traceback.format_exc(),
                 note='No training process was signalled. Original drivers stay stopped to prevent duplicate IDs.'))
        raise


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--code', type=Path, required=True)
    ap.add_argument('--table', type=Path, required=True)
    ap.add_argument('--python', required=True)
    ap.add_argument('--execute', action='store_true')
    main(ap.parse_args())
