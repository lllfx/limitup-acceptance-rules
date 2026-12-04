import datetime as dt,json,os,subprocess,time
from pathlib import Path
O=Path('/workspace/public/paper3/limitup_pilot/generalization_001')
SOURCE=Path('/tmp/recap_generalization_rootgate_c9ea23e')
CODE=SOURCE/'experiments/limitup_loop'
PY='/root/mambaforge/envs/mamba_qlib_26/bin/python'
TABLE='/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet'
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def save(data):
 p=O/'root_gates_status.json';tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2)+'\n');tmp.replace(p)
assert not (O/'root_gates_status.json').exists()
env=os.environ.copy();env['PYTHONPATH']='/tmp/recap_freeze_events_deps';env['CUDA_VISIBLE_DEVICES']='0,1,2,3,4'
env['CUDA_DEVICE_ORDER']='PCI_BUS_ID';env['RECAP_GPU_LOCK_DIR']=str(O/'gpu_locks');env['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
env.pop('ANTHROPIC_API_KEY',None)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:env[k]='1'
state=dict(status='running',controller_pid=os.getpid(),source_commit='c9ea23e',started_utc=now(),jobs={})
active={}
for task,model in [('hold','lgbm_cpu'),('hold','logit'),('seal','hgb'),('hold','mlp')]:
 for root in ['R1','R2']:
  label=task+'_'+model+'_'+root;report=O/('gate_'+label+'.json');err=O/('gate_'+label+'.stderr.log')
  stdout=report.open('x');stderr=err.open('x')
  cmd=[PY,'-u','root_gate.py',TABLE,str(O/(task+'_'+model)/'cache'),task,model,root,'5' if model=='mlp' else '16']
  p=subprocess.Popen(cmd,cwd=CODE,env=env,stdout=stdout,stderr=stderr,start_new_session=True)
  active[label]=(p,stdout,stderr,report)
  state['jobs'][label]=dict(pid=p.pid,command=cmd,status='running',started_utc=now(),report=str(report))
  save(state)
while active:
 for label,(p,stdout,stderr,report) in list(active.items()):
  ret=p.poll()
  if ret is None:continue
  stdout.close();stderr.close();j=state['jobs'][label];j.update(exitcode=ret,ended_utc=now())
  try:result=json.loads(report.read_text())
  except ValueError:result={}
  j.update(status='passed' if ret==0 and result.get('pass') else 'failed',checks=result.get('checks'),
           max_abs_difference_on_refit=result.get('max_abs_difference_on_refit'))
  print(label,j['status'],j.get('checks'),flush=True);del active[label];save(state)
 time.sleep(1)
state.update(status='completed',ended_utc=now());save(state)
print(json.dumps(state,indent=2),flush=True)
