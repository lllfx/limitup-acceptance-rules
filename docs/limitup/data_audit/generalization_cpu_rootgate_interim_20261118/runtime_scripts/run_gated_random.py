"""Random-only continuation. Root gates qualify settings; CUDA G3 is excluded."""
import datetime as dt,json,os,signal,subprocess,sys,time,traceback
from pathlib import Path

O=Path('/workspace/public/paper3/limitup_pilot/generalization_001')
SOURCE=Path('/tmp/recap_generalization_rootgate_c9ea23e')
CODE=SOURCE/'experiments/limitup_loop'
PY='/root/mambaforge/envs/mamba_qlib_26/bin/python'
TABLE='/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet'
sys.path.insert(0,str(CODE))
import core,root_gate

def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def save(path,value):
 tmp=path.with_suffix('.gated.tmp');tmp.write_text(json.dumps(value,indent=2)+'\n');tmp.replace(path)
def props(path):
 if not path.exists():return []
 result=[]
 for line in path.read_text().splitlines():
  try:r=json.loads(line)
  except ValueError:continue
  if r['type'] in ('proposal','head_test'):result.append(r)
 return result

assert not (O/'gated_random_controller.json').exists()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=SOURCE,text=True).strip().startswith('c9ea23e')
assert not subprocess.check_output(['git','status','--porcelain'],cwd=SOURCE,text=True).strip()
env=os.environ.copy();env['PYTHONPATH']='/tmp/recap_freeze_events_deps';env.pop('ANTHROPIC_API_KEY',None)
env['CUDA_VISIBLE_DEVICES']='0,1,2,3,4';env['CUDA_DEVICE_ORDER']='PCI_BUS_ID'
env['RECAP_GPU_LOCK_DIR']=str(O/'gpu_locks');env['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):env[k]='1'
settings={'hold_logit':('hold','logit'),'seal_hgb':('seal','hgb'),
          'hold_mlp':('hold','mlp'),'hold_lgbm_cpu':('hold','lgbm_cpu')}
eligible=set();blocked=set();lanes={};jobs={};prefix_checked=set()
migration=json.loads((O/'root_gate_migration.json').read_text())
old_prefix={item['run']:props(Path(item['archive'])/'ledger.jsonl') for item in migration['interrupted']}
state=dict(status='running',controller_pid=os.getpid(),started_utc=now(),source_commit='c9ea23e',
 planned_runs=80,proposer='random',eligible_settings=[],voided_setting='hold_lgbm',jobs=jobs,
 allowed_gpus=[0,1,2,3,4],forbidden_gpus=[5,6,7],llm='paused at original first-call validity gate',
 execution='CPU LightGBM: three independent ID lanes per root, 15 one-thread fits/lane; MLP one lane/root, five workers')

def check_prefix(item):
 key=item['run']
 if key not in old_prefix or key in prefix_checked:return
 actual=props(item['dest']/'ledger.jsonl');expected=old_prefix[key]
 if len(actual)<len(expected):return
 if actual[:len(expected)]!=expected:raise RuntimeError('Replay prefix changed: '+key)
 prefix_checked.add(key)
 save(O/'root_gate_replay_checks.json',dict(at_utc=now(),checked=sorted(prefix_checked),
    counts={k:len(old_prefix[k]) for k in sorted(prefix_checked)},exact=True))

def progress():
 counts={s:len(list((O/s).glob('loop_*_random_*/summary.json'))) for s in sorted(eligible)}
 state.update(updated_utc=now(),eligible_settings=sorted(eligible),blocked_settings=sorted(blocked),
   completed_runs_eligible=sum(counts.values()),completed_runs=sum(counts.values()),completed_by_setting=counts,
   active=[j['run'] for lane in lanes.values() if (j:=lane['active']) is not None],
   pending_runs=sum(len(x['pending']) for x in lanes.values()))
 save(O/'gated_random_controller.json',state);save(O/'status_random.json',state)
 queues=[]
 for s in sorted(eligible):
  for root in ('R1','R2'):
   total=sum(r['type']=='proposal' for p in (O/s).glob('loop_'+root+'_random_*/ledger.jsonl') for r in props(p))
   queues.append(dict(queue=s+'/'+root,complete_runs=len(list((O/s).glob('loop_'+root+'_random_*/summary.json'))),
                      recorded_proposals=total,planned_proposals=480,gate='passed'))
 p=dict(at_utc=now(),status=state['status'],completed_random=sum(counts.values()),planned_random=80,
        eligible_settings=sorted(eligible),blocked_settings=sorted(blocked),voided_setting='hold_lgbm',
        queues=queues,allowed_gpus=[0,1,2,3,4],forbidden_gpus=[5,6,7],source_commit='c9ea23e',llm=state['llm'])
 save(O/'gated_progress.json',p);save(O/'optimized_progress.json',p)
 (O/'PROGRESS.md').write_text('# Generalization progress\n\nUpdated UTC: '+p['at_utc']+
   '\n\nRoot-gate-qualified random runs: '+str(p['completed_random'])+'/80; '+state['status']+
   '.\n\nVoided CUDA G3 excluded. Replacement: hold_lgbm_cpu, CPU deterministic one-thread fits.\n\n'+
   'MLP uses GPUs 0–4 only; GPUs 5–7 reserved. LLM remains paused.\n\n'+
   'See root_gates_status.json, gated_random_controller.json and gated_progress.json.\n')

try:
 while True:
  gates=json.loads((O/'root_gates_status.json').read_text())
  for setting,(task,model) in settings.items():
   if setting in eligible or setting in blocked:continue
   statuses=[gates['jobs'].get(setting+'_'+root,{}).get('status') for root in ('R1','R2')]
   if 'failed' in statuses:blocked.add(setting);continue
   if statuses!=['passed','passed']:continue
   for root in ('R1','R2'):root_gate.verify(core.Bench(TABLE,str(O/setting/'cache'),1,root,task=task,model=model))
   eligible.add(setting)
   for root in ('R1','R2'):
    partitions=[list(range(k,10,3)) for k in range(3)] if model=='lgbm_cpu' else [list(range(10))]
    for k,ids in enumerate(partitions):
     pending=[i for i in ids if not (O/setting/('loop_%s_random_%d'%(root,i))/'summary.json').exists()]
     lanes[setting+'_'+root+'_'+str(k)]=dict(setting=setting,task=task,model=model,root=root,pending=pending,active=None)
  for lane in lanes.values():
   item=lane['active']
   if item:
    check_prefix(item)
    ret=item['p'].poll()
    if ret is not None:
     item['log'].close();jobs[item['run']].update(exitcode=ret,ended_utc=now())
     if ret or not (item['dest']/'summary.json').exists():raise RuntimeError('Run failed: '+item['run'])
     check_prefix(item)
     if item['run'] in old_prefix and item['run'] not in prefix_checked:raise RuntimeError('Replay prefix incomplete')
     lane['active']=None
   if lane['active'] is None and lane['pending']:
    i=lane['pending'].pop(0);name='loop_%s_random_%d'%(lane['root'],i);dest=O/lane['setting']/name
    assert not dest.exists(),str(dest)
    cmd=[PY,'-u','run_loop.py','--table',TABLE,'--cache',str(dest.parent/'cache'),'--out',str(dest),
       '--root',lane['root'],'--proposer','random','--run-id',str(i),'--task',lane['task'],'--fit',lane['model'],
       '--n-jobs','5' if lane['model']=='mlp' else '15','--model','claude-opus-5-5',
       '--price-in','4','--price-out','20','--budget','5','--budget-file',str(dest.parent/('budget_'+lane['root']+'.json'))]
    log=(O/'logs'/('gated_'+lane['setting']+'_'+name+'.log')).open('x')
    p=subprocess.Popen(cmd,cwd=CODE,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    key=str(dest.relative_to(O));lane['active']=dict(p=p,log=log,dest=dest,run=key)
    jobs[key]=dict(pid=p.pid,command=cmd,started_utc=now(),source_commit='c9ea23e',root_gate='passed')
    print('Started',key,'PID',p.pid,flush=True)
  progress()
  if gates['status']=='completed' and all(not x['pending'] and x['active'] is None for x in lanes.values()):break
  time.sleep(2)
 state.update(status='completed' if not blocked else 'blocked_on_failed_root_gates',ended_utc=now());progress()
except BaseException:
 for lane in lanes.values():
  item=lane['active']
  if item and item['p'].poll() is None:os.killpg(item['p'].pid,signal.SIGSTOP)
 state.update(status='stopped_preserved_no_retry',error=traceback.format_exc());progress();raise
