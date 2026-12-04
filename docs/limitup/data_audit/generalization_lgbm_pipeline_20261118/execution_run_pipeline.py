"""Resume independent random/LLM queues without overwriting any run."""
import argparse,datetime as dt,json,os,signal,subprocess,time,traceback
from pathlib import Path
BASE=Path('/workspace/public/paper3/limitup_pilot')
OUT=BASE/'generalization_001'
PY='/root/mambaforge/envs/mamba_qlib_26/bin/python'
RUNTIME=Path(__file__).resolve().parent
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def save(p,data):
 t=p.with_suffix('.tmp.json');t.write_text(json.dumps(data,indent=2)+'\n');t.replace(p)
def alive(pid):
 try:return Path('/proc/%d/status'%pid).exists() and '\nState:\tZ' not in Path('/proc/%d/status'%pid).read_text()
 except FileNotFoundError:return False
def main(source,proposer):
 previous_state=json.loads((OUT/'status_before_lgbm_pipeline.json').read_text())
 code=source/'experiments/limitup_loop'
 sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()
 assert not subprocess.check_output(['git','status','--porcelain'],cwd=source,text=True)
 env=os.environ.copy()
 env['PYTHONPATH']=str(RUNTIME)+':/tmp/recap_generalization_gpu_deps:/tmp/recap_freeze_events_deps'
 env['RECAP_GENERALIZATION_OUT']=str(OUT);env['RECAP_GPU_LOCK_DIR']=str(OUT/'gpu_locks')
 env['JOBLIB_TEMP_FOLDER']=str(OUT/'joblib_tmp');env['CUDA_VISIBLE_DEVICES']='0,1,2,3,4'
 env['CUDA_DEVICE_ORDER']='PCI_BUS_ID';env['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
 env['PYTHONUNBUFFERED']='1';env['PATH']=str(Path(PY).parent)+os.pathsep+env['PATH']
 for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):env[k]='1'
 if proposer=='llm':
  gate=json.loads((OUT/'first_round_gate.json').read_text());assert gate['status']=='passed'
  credentials=json.loads(Path('/tmp/recap_anthropic_credentials.json').read_text())
  env['ANTHROPIC_API_KEY']=credentials['api_key'];env.pop('ANTHROPIC_BASE_URL',None)
  for k in ('HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy'):env[k]=credentials['proxy']
  for k in ('ALL_PROXY','all_proxy','NO_PROXY','no_proxy'):env.pop(k,None)
 lanes={}
 for task,fit in [('hold','lgbm'),('hold','mlp'),('hold','logit'),('seal','hgb')]:
  for root in ('R1','R2'):
   lanes[task+'_'+fit+'_'+root]=dict(task=task,fit=fit,root=root,pending=list(range(10)),active=None)
 state=dict(status='running',controller_pid=os.getpid(),started_utc=previous_state['started_utc'],source_commit=sha,source=str(source),
            proposer=proposer,planned_runs=80,jobs={},backend='ordinary CUDA / PyTorch CUDA',
            n_jobs='LGBM CPU preparation=6, GPU slots=2; MLP=5; HGB=16; logit=3; RAM memfd inputs',budgets='LLM: original 5 USD per setting/root; random: no API calls')
 def progress():
  summaries=list(OUT.glob('*_*/loop_*_'+proposer+'_*/summary.json'))
  state.update(updated_utc=now(),completed_runs=len(summaries),active=[k for k,v in lanes.items() if v['active']],
    pending_runs=sum(len(v['pending']) for v in lanes.values()))
  save(OUT/('status_'+proposer+'.json'),state)
 try:
  while any(x['pending'] or x['active'] for x in lanes.values()):
   for label,lane in lanes.items():
    item=lane['active']
    if item:
     summary=item['dest']/'summary.json'
     done=item['p'].poll() is not None if item.get('p') else not alive(item['pid'])
     if done:
      ret=item['p'].returncode if item.get('p') else (0 if summary.exists() else -1)
      if item.get('log'):item['log'].close()
      state['jobs'][str(item['dest'].relative_to(OUT))].update(exitcode=ret,ended_utc=now())
      if ret or not summary.exists():raise RuntimeError('Run failed; preserved: '+str(item['dest']))
      lane['active']=None
    if not lane['active'] and lane['pending']:
     i=lane['pending'].pop(0);setting=lane['task']+'_'+lane['fit']
     dest=OUT/setting/('loop_%s_%s_%d'%(lane['root'],proposer,i));dest.parent.mkdir(exist_ok=True)
     if (dest/'summary.json').exists():continue
     key=str(dest.relative_to(OUT))
     if dest.exists():
      original=previous_state['jobs'].get(key)
      assert original and alive(original['pid'])
      pid=original['pid'];os.killpg(pid,signal.SIGCONT)
      lane['active']=dict(dest=dest,pid=pid)
      state['jobs'][key]=dict(pid=pid,source_commit=original.get('source_commit','67938a5'),preserved_existing_run=True,status='running',started_utc=now())
      continue
     cmd=[PY,'-u','run_loop.py','--table',str(BASE/'events_frozen_001/events.parquet'),
      '--cache',str(dest.parent/'cache'),'--out',str(dest),'--task',lane['task'],'--fit',lane['fit'],
      '--root',lane['root'],'--proposer',proposer,'--run-id',str(i),'--n-jobs',str(16 if lane['fit']=='hgb' else 3 if lane['fit']=='logit' else 6 if lane['fit']=='lgbm' else 5),
      '--model','claude-opus-5-5','--price-in','4','--price-out','20','--budget','5','--budget-file',str(dest.parent/('budget_'+lane['root']+'.json'))]
     log=(OUT/'logs'/('pipeline_cpu_gpu_'+setting+'_'+dest.name+'.md')).open('x')
     p=subprocess.Popen(cmd,cwd=code,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
     lane['active']=dict(dest=dest,p=p,pid=p.pid,log=log)
     state['jobs'][key]=dict(pid=p.pid,command=cmd,source_commit=sha,status='running',started_utc=now())
     print('Started',key,'PID',p.pid,flush=True)
   progress();time.sleep(2)
  state.update(status='completed',ended_utc=now());progress()
 except BaseException:
  for lane in lanes.values():
   item=lane['active']
   if item and alive(item['pid']):
    try:os.killpg(item['pid'],signal.SIGSTOP)
    except ProcessLookupError:pass
  state.update(status='stopped_preserved_no_retry',error=traceback.format_exc());progress();raise
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--proposer',choices=['random','llm'],required=True)
 a=p.parse_args();main(a.source,a.proposer)
