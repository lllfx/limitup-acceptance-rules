import datetime as dt,json,os,signal,time
from pathlib import Path
O=Path('/workspace/public/paper3/limitup_pilot/generalization_001')
s=json.loads((O/'status_random.json').read_text());controller=s['controller_pid']
cmd=Path('/proc/%d/cmdline'%controller).read_bytes().replace(b'\0',b' ').decode()
assert 'run_pipeline.py' in cmd and '--proposer random' in cmd
os.killpg(controller,signal.SIGSTOP)
stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
record=dict(at_utc=dt.datetime.now(dt.timezone.utc).isoformat(),controller_pid=controller,
            authorization_commit='c4678fc',old_status=s,voided_cuda=[],interrupted=[],preserved=[])
active=[(name,item) for name,item in s['jobs'].items() if 'exitcode' not in item and Path('/proc/%d'%item['pid']).exists()]
for name,item in active:
 pid=item['pid'];cmd=Path('/proc/%d/cmdline'%pid).read_bytes().replace(b'\0',b' ').decode()
 assert name.split('/')[-1] in cmd and '--proposer random' in cmd
 assert os.getpgid(pid)==pid
 os.killpg(pid,signal.SIGSTOP)
for name,item in active:
 pid=item['pid'];dest=O/name
 if name.startswith('hold_lgbm/'):
  os.killpg(pid,signal.SIGKILL)
  record['voided_cuda'].append(dict(run=name,pid=pid,files='preserved in place'))
 elif name.startswith('hold_mlp/'):
  os.killpg(pid,signal.SIGKILL)
  archived=O/'interrupted_runs'/('root_gate_migration_'+stamp)/name
  archived.parent.mkdir(parents=True,exist_ok=True);dest.rename(archived)
  recs=[json.loads(x) for x in (archived/'ledger.jsonl').read_text().splitlines()]
  record['interrupted'].append(dict(run=name,pid=pid,archive=str(archived),proposal_records=sum(x['type']=='proposal' for x in recs)))
 else:
  record['preserved'].append(dict(run=name,pid=pid,status='paused until root gate passes'))
os.killpg(controller,signal.SIGKILL)
void=dict(status='void',scope='all CUDA G3 runs and caches in this directory',amendment_commit='c4678fc',
          reason='Root losses themselves are numerically invalid; independent of proposal gains',
          at_utc=record['at_utc'],files='preserved; no CUDA model may count in experiment tables',llm_calls=0)
with (O/'hold_lgbm'/'VOIDED.json').open('x') as f:json.dump(void,f,indent=2)
with (O/'root_gate_migration.json').open('x') as f:json.dump(record,f,indent=2)
s.update(status='waiting_for_root_gates',controller_retired=True,voided_setting='hold_lgbm',completed_runs_eligible=0,
         eligibility='Pending root gate verification for every replacement/current setting')
(O/'status_random.json').write_text(json.dumps(s,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k!='old_status'},indent=2))
