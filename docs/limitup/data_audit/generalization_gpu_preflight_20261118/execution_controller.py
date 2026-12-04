"""Execute amended generalization once; gate on G1's first real proposer round.
No experiment selection depends on promotion/transfer statistics.
"""
import argparse,datetime as dt,hashlib,json,os,signal,subprocess,sys,time,traceback
from pathlib import Path
BASE=Path('/workspace/public/paper3/limitup_pilot')
OUT=BASE/'generalization_001'
TABLE=BASE/'events_frozen_001/events.parquet'
SEALED=BASE/'events_sealed_003/events_sealed.parquet'
RUNTIME=Path(__file__).resolve().parent
PY='/root/mambaforge/envs/mamba_qlib_26/bin/python'

def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def save(path,obj):
 t=path.with_suffix(path.suffix+'.controller.tmp');t.write_text(json.dumps(obj,indent=2)+'\n');t.replace(path)
def records(path):
 if not path.exists():return []
 result=[]
 for line in path.read_text().splitlines():
  try:result.append(json.loads(line))
  except json.JSONDecodeError:break
 return result

def check_first_round(path):
 rows=records(path)
 call=next((r for r in rows if r['type']=='call' and r['round']==1),None)
 if call is None:return None
 if call['returned']!=8 or call['meta'].get('parse_error'):
  return dict(passed=False,returned=call['returned'],meta=call['meta'],reason='missing proposals or parse error')
 props=[r for r in rows if r['type']=='proposal' and r['round']==1]
 if len(props)<8:return None
 valid=sum(r['reject'] is None for r in props)
 return dict(passed=valid==8 and call['meta'].get('model')=='claude-opus-5-5',returned=8,valid=valid,
             meta=call['meta'],rejections=[r['reject'] for r in props if r['reject']],
             checked='interface/model/proposal validity only; no gain used')

def main(source):
 assert not OUT.exists(),'Output must be new'
 assert hashlib.sha256(TABLE.read_bytes()).hexdigest()=='3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf'
 assert json.loads((BASE/'known_truth_002/observer_status.json').read_text())['status']=='report_ready'
 code=source/'experiments/limitup_loop'
 commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()
 credentials=json.loads(Path('/tmp/recap_anthropic_credentials.json').read_text())
 OUT.mkdir();(OUT/'logs').mkdir();(OUT/'joblib_tmp').mkdir();(OUT/'execution').mkdir()
 original_sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in code.iterdir() if p.suffix in ('.py','.sh')}
 env=os.environ.copy();env['ANTHROPIC_API_KEY']=credentials['api_key'];env.pop('ANTHROPIC_BASE_URL',None)
 for k in ('HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy'):env[k]=credentials['proxy']
 for k in ('ALL_PROXY','all_proxy','NO_PROXY','no_proxy'):env.pop(k,None)
 env['PATH']=str(Path(PY).parent)+os.pathsep+env['PATH']
 env['PYTHONPATH']=str(RUNTIME)+':/tmp/recap_generalization_opencl_deps:/tmp/recap_freeze_events_deps'
 env['RECAP_GENERALIZATION_OUT']=str(OUT);env['JOBLIB_TEMP_FOLDER']=str(OUT/'joblib_tmp')
 env['RECAP_GPU_LOCK_DIR']=str(OUT/'gpu_locks');env['CUDA_VISIBLE_DEVICES']='0,1,2,3,4,5,6,7'
 env['CUDA_DEVICE_ORDER']='PCI_BUS_ID'
 env['OCL_ICD_FILENAMES']='/usr/lib/x86_64-linux-gnu/libnvidia-opencl.so.1'
 env['CUBLAS_WORKSPACE_CONFIG']=':4096:8';env['PYTHONUNBUFFERED']='1'
 for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):env[k]='1'
 first=OUT/'hold_logit/loop_R1_llm_0'
 gate=dict(status='pending',first_run=str(first),required_returned=8,required_valid=8,at_utc=utc())
 save(OUT/'first_round_gate.json',gate)
 # Prioritize the first registered LLM run before the random queues to check the
 # new prompt early. IDs, number of runs, feedback and shared budgets are unchanged.
 lanes={}
 for root in ('R1','R2'):
  for proposer in ('llm','random'):
   lanes['hold_logit_'+root+'_'+proposer]=dict(task='hold',fit='logit',root=root,workers=3,
                      pending=[(proposer,i) for i in range(10)],active=None)
 for task,fit in [('hold','lgbm'),('seal','hgb'),('hold','mlp')]:
  for root in ('R1','R2'):
   lanes[task+'_'+fit+'_'+root]=dict(task=task,fit=fit,root=root,workers=16 if fit=='hgb' else 8,
          pending=[(proposer,i) for proposer in ('random','llm') for i in range(10)],active=None)
 plan=dict(started_utc=utc(),source_commit=commit,source=str(source),source_sha256=original_sources,
           table=str(TABLE),table_sha256=hashlib.sha256(TABLE.read_bytes()).hexdigest(),model='claude-opus-5-5',
           official_api='https://api.anthropic.com/v1/messages',proxy_enabled=True,prices={'in':4,'out':20},
           budget_per_setting_root=5,total_budget_cap=40,planned_runs=160,rounds=6,per_round=8,
           execution_order_change='G1 R1 LLM run 0 first for prompt quality gate; G1 independent proposer queues parallel thereafter.',
           gpu_layout={'hold_lgbm/R1':[0,1],'hold_lgbm/R2':[2,3],'hold_mlp/R1':[4,5],'hold_mlp/R2':[6,7]},
           n_jobs={k:v['workers'] for k,v in lanes.items()},runtime_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in RUNTIME.glob('*.py')})
 save(OUT/'manifest.json',plan)
 for p in code.iterdir():
  if p.suffix in ('.py','.sh'):(OUT/'execution'/p.name).write_bytes(p.read_bytes())
 state=dict(status='running',started_utc=utc(),controller_pid=os.getpid(),jobs={},first_round_gate='pending')
 def progress():
  summaries=list(OUT.glob('*_*/loop_*/summary.json'))
  count=sum(sum(x['type']=='proposal' for x in records(p)) for p in OUT.glob('*_*/loop_*/ledger.jsonl'))
  costs={str(p.relative_to(OUT)):json.loads(p.read_text()) for p in OUT.glob('*/budget_*.json')}
  state.update(updated_utc=utc(),completed_runs=len(summaries),planned_runs=160,proposals_recorded=count,
               usd=sum(c.get('usd',0) for c in costs.values()),budgets=costs,
               active=[k for k,v in lanes.items() if v['active']],pending_runs=sum(len(v['pending']) for v in lanes.values()))
  save(OUT/'status.json',state)
  (OUT/'PROGRESS.md').write_text('# Generalization progress\n\nUpdated UTC: '+utc()+'\n\nState: '+state['status']+'; completed '+str(len(summaries))+'/160; recorded proposals '+str(count)+'/7680; spend $'+format(state['usd'],'.6f')+'/40.\n\nFirst-round gate: '+state['first_round_gate']+'.\n')
 def launch(label,lane):
  proposer,i=lane['pending'].pop(0);setting=lane['task']+'_'+lane['fit']
  dest=OUT/setting/('loop_%s_%s_%d'%(lane['root'],proposer,i));dest.parent.mkdir(exist_ok=True)
  cmd=[PY,'-u','run_loop.py','--table',str(TABLE),'--cache',str(dest.parent/'cache'),'--out',str(dest),
       '--task',lane['task'],'--fit',lane['fit'],'--root',lane['root'],'--proposer',proposer,'--run-id',str(i),
       '--n-jobs',str(lane['workers']),'--model','claude-opus-5-5','--price-in','4','--price-out','20',
       '--budget','5','--budget-file',str(dest.parent/('budget_'+lane['root']+'.json'))]
  log=(OUT/'logs'/(setting+'_'+dest.name+'.md')).open('x',buffering=1)
  log.write('# '+setting+'/'+dest.name+'\n\n```text\n')
  child=subprocess.Popen(cmd,cwd=code,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  lane['active']=dict(process=child,log=log,dest=dest)
  state['jobs'][setting+'/'+dest.name]=dict(pid=child.pid,command=cmd,started_utc=utc(),status='running')
  print('Started',setting,dest.name,'pid',child.pid,flush=True)
 try:
  while any(v['pending'] or v['active'] for v in lanes.values()):
   errors=list((OUT/'api_audit').glob('**/error_*.json')) if (OUT/'api_audit').exists() else []
   if errors:raise RuntimeError('API error preserved at '+str(errors[0]))
   if gate['status']=='pending':
    result=check_first_round(first/'ledger.jsonl')
    if result is not None:
     gate.update(status='passed' if result['passed'] else 'failed',result=result,checked_utc=utc())
     save(OUT/'first_round_gate.json',gate);state['first_round_gate']=gate['status']
     if not result['passed']:raise RuntimeError('First-round proposal quality gate failed')
     print('First-round gate passed: returned 8, valid 8.',flush=True)
   for label,lane in lanes.items():
    item=lane['active']
    if item:
     ret=item['process'].poll()
     if ret is not None:
      item['log'].write('\n```\n\nExit code: '+str(ret)+'\n');item['log'].close()
      key=item['dest'].parent.name+'/'+item['dest'].name
      state['jobs'][key].update(status='completed' if ret==0 else 'failed',exitcode=ret,ended_utc=utc())
      lane['active']=None
      if ret:raise RuntimeError('Run failed: '+key)
      if not (item['dest']/'summary.json').exists():raise RuntimeError('Summary missing: '+key)
    if not lane['active'] and lane['pending'] and (gate['status']=='passed' or label=='hold_logit_R1_llm'):
     launch(label,lane)
   progress();time.sleep(2)
  state['status']='postprocessing';progress()
  postenv=env.copy()
  # Four setting postprocessors may proceed independently, with identical code.
  post=[]
  for task,fit in [('hold','logit'),('hold','lgbm'),('seal','hgb'),('hold','mlp')]:
   setting=task+'_'+fit
   log=(OUT/'logs'/('post_'+setting+'.md')).open('x')
   child=subprocess.Popen([PY,'-u',str(Path(__file__).resolve()),'--postprocess',str(source),'--task',task,'--fit',fit],env=postenv,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
   post.append((setting,child,log))
  state['postprocess']={}
  while post:
   for item in list(post):
    setting,child,log=item
    if child.poll() is not None:
     log.close();state['postprocess'][setting]=dict(exitcode=child.returncode);post.remove(item)
   progress();time.sleep(5)
  assert len(list(OUT.glob('*_*/loop_*/summary.json')))==160
  assert all(hashlib.sha256((code/name).read_bytes()).hexdigest()==sha for name,sha in original_sources.items())
  state.update(status='completed' if all(x['exitcode']==0 for x in state['postprocess'].values()) else 'postprocess_failed',ended_utc=utc())
  progress()
 except BaseException:
  gate.update(status='failed',reason='Execution error; see controller status');save(OUT/'first_round_gate.json',gate)
  for lane in lanes.values():
   item=lane['active']
   if item and item['process'].poll() is None:os.killpg(item['process'].pid,signal.SIGSTOP)
  state.update(status='stopped_preserved_no_retry',error=traceback.format_exc(),ended_utc=utc())
  progress();raise

def postprocess(source,task,fit):
 code=source/'experiments/limitup_loop';setting=task+'_'+fit;dest=OUT/setting
 commands=[('summarize_'+r,[PY,'summarize.py',str(dest),r]) for r in ('R1','R2')]
 commands += [('headroom',[PY,'headroom.py',str(TABLE),str(dest/'cache'),task,fit]),
 ('audit',[PY,'audit_loop.py','--runs',str(dest),'--table',str(TABLE),'--cache',str(dest/'cache'),'--ordered-ids','--task',task,'--fit',fit,'--refit','6']),
 ('transfer',[PY,'sealed_eval.py','--table',str(SEALED),'--runs',str(dest),'--cache',str(OUT/'transfer_cache'),'--out',str(OUT/('transfer_'+setting+'.json')),'--task',task,'--fit',fit,'--n-jobs','10'])]
 record=[]
 for name,cmd in commands:
  with (dest/(name+'.md')).open('x') as log:
   log.write('# '+setting+'/'+name+'\n\n```text\n');log.flush()
   r=subprocess.run(cmd,cwd=code,stdout=log,stderr=subprocess.STDOUT)
   log.write('\n```\n\nExit code: '+str(r.returncode)+'\n')
  record.append(dict(name=name,command=cmd,exitcode=r.returncode,at_utc=utc()));save(dest/'postprocess.json',record)
  if r.returncode:raise SystemExit(r.returncode)
 transfer=json.loads((OUT/('transfer_'+setting+'.json')).read_text());assert transfer['registered_sealed_evaluation'] is False

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path);ap.add_argument('--postprocess',type=Path);ap.add_argument('--task');ap.add_argument('--fit');args=ap.parse_args()
 if args.postprocess:postprocess(args.postprocess,args.task,args.fit)
 else:main(args.source)
