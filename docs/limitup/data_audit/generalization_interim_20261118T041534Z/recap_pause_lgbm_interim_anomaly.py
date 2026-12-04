import datetime as dt,json,os,signal
from pathlib import Path
O=Path('/workspace/public/paper3/limitup_pilot/generalization_001')
s=json.loads((O/'status_random.json').read_text())
jobs=[]
for name,item in s['jobs'].items():
 if not name.startswith('hold_lgbm/') or 'exitcode' in item:continue
 pid=item['pid'];proc=Path('/proc/%d'%pid)
 assert proc.exists(),(name,pid)
 cmd=(proc/'cmdline').read_bytes().replace(b'\0',b' ').decode()
 assert '--fit lgbm' in cmd and '--proposer random' in cmd and name.split('/')[-1] in cmd
 assert os.getpgid(pid)==pid
 jobs.append(dict(run=name,pid=pid))
assert len(jobs)==2,jobs
record=dict(at_utc=dt.datetime.now(dt.timezone.utc).isoformat(),reason='Interim review: sigma0 0.43-0.64 and R1 promo gain ~0.30 require cache/root diagnosis before further G3 fitting',jobs=jobs,
            other_models='continue',controller_pid=s['controller_pid'],status='lgbm_only_paused_for_interim_anomaly')
path=O/'lgbm_interim_anomaly_pause.json'
with path.open('x') as f:json.dump(record,f,indent=2)
for item in jobs:os.killpg(item['pid'],signal.SIGSTOP)
print(json.dumps(record,indent=2))
