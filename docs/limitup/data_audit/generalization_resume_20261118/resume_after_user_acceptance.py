"""Resume the existing random processes only; do not create or retry runs."""
import datetime as dt
import json
import os
from pathlib import Path
import signal
import subprocess
import time

OUT = Path('/workspace/public/paper3/limitup_pilot/generalization_001')
PY = '/root/mambaforge/envs/mamba_qlib_26/bin/python'
RUNTIME = Path(__file__).resolve().parent

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def snapshot():
    queues = {}
    for setting in ('hold_lgbm', 'hold_mlp', 'hold_logit', 'seal_hgb'):
        for root in ('R1', 'R2'):
            files = list((OUT / setting).glob('loop_' + root + '_random_*/ledger.jsonl'))
            count = 0
            for f in files:
                for line in f.read_text().splitlines():
                    rec = json.loads(line)
                    count += rec['type'] == 'proposal'
            queues[setting + '/' + root] = count
    return dict(proposals=queues,
                cache_files={s: len(list((OUT/s/'cache').glob('*.npy')))
                             for s in ('hold_lgbm','hold_mlp','hold_logit','seal_hgb')},
                completed_runs=len(list(OUT.glob('*_*/loop_*_random_*/summary.json'))))

pause = json.loads((OUT/'speed_optimization_pause.json').read_text())
controller = pause['controller_pid']
jobs = pause['paused']
state = json.loads((OUT/'status_random.json').read_text())
assert state['status'] == 'paused_for_speed_optimization'
assert state['proposer'] == 'random'
assert len(jobs) == 6
for item in jobs:
    pid = item['pid']
    cmd = Path('/proc/%d/cmdline' % pid).read_bytes().replace(b'\0', b' ').decode()
    assert '--proposer random' in cmd and item['run'].split('/')[-1] in cmd, (pid, cmd)
    assert os.getpgid(pid) == pid
    assert '\nState:\tT' in Path('/proc/%d/status' % pid).read_text()
    env = dict(s.split('=',1) for s in Path('/proc/%d/environ' % pid).read_bytes().decode().split('\0') if '=' in s)
    assert env['CUDA_VISIBLE_DEVICES'] == '0,1,2,3,4'
    assert env['RECAP_GPU_LOCK_DIR'] == str(OUT/'gpu_locks')
cmd = Path('/proc/%d/cmdline' % controller).read_bytes().replace(b'\0',b' ').decode()
assert 'run_pipeline.py' in cmd and '--proposer random' in cmd
assert os.getpgid(controller) == controller
assert '\nState:\tT' in Path('/proc/%d/status' % controller).read_text()
record = dict(at_utc=now(), epoch=time.time(),
              authorization='这个时间我可以接受 继续跑实验吧',
              scope='Resume random-only existing process groups after speed profiling; no code migration',
              source_commit=pause['source'], controller_pid=controller, jobs=jobs,
              allowed_gpus=[0,1,2,3,4], forbidden_gpus=[5,6,7], baseline=snapshot(),
              llm='unchanged: paused at first-round validity gate')
with (OUT/'resume_after_speed_profile.json').open('x') as f:
    json.dump(record, f, indent=2)
for item in jobs:
    os.killpg(item['pid'], signal.SIGCONT)
os.killpg(controller, signal.SIGCONT)
record['signals_sent_utc'] = now()
(OUT/'resume_after_speed_profile.json').write_text(json.dumps(record, indent=2)+'\n')
log = (OUT/'logs'/'observer_after_speed_resume.log').open('x')
observer = subprocess.Popen([PY, '-u', str(RUNTIME/'observe_after_resume.py')],
                            stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
log.close()
record['observer_pid'] = observer.pid
(OUT/'resume_after_speed_profile.json').write_text(json.dumps(record, indent=2)+'\n')
print(json.dumps(record, indent=2), flush=True)
