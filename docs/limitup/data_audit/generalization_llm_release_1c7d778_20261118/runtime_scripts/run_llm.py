import datetime as dt,fcntl,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
O=Path('/workspace/public/paper3/limitup_pilot/generalization_001')
SRC=Path('/tmp/recap_generalization_llm_1c7d778');CWD=SRC/'experiments/limitup_loop'
RUNTIME=Path(__file__).resolve().parent
PY='/root/mambaforge/envs/mamba_qlib_26/bin/python'
TABLE='/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet'
RELEASE=O/'llm_release_1c7d778'
OLD_PID=2874557
SETTINGS=[('hold_logit','hold','logit',3),('seal_hgb','seal','hgb',15),('hold_mlp','hold','mlp',5),('hold_lgbm_cpu','hold','lgbm_cpu',15)]
sys.path.insert(0,str(CWD));import core,root_gate,proposer

def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def save(p,d):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_name(p.name+'.tmp');q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');q.replace(p)
def budget_read(path):
 for attempt in range(100):
  try:return json.loads(Path(path).read_text())
  except json.JSONDecodeError:time.sleep(.01)
 raise RuntimeError('Budget file remained unreadable')
def alive(pid):
 try:return not (Path('/proc')/str(pid)/'stat').read_text().split(') ',1)[1].startswith('Z')
 except FileNotFoundError:return False
def stopped(pid):
 try:return (Path('/proc')/str(pid)/'stat').read_text().split(') ',1)[1].startswith('T')
 except FileNotFoundError:return False

def main():
 lock=open(O/'llm_controller.lock','a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 if RELEASE.exists():raise RuntimeError('Release record exists; refuse an automatic restart')
 # Import the official experiment key from the paused process environment, never from a credentials file.
 old_alive=alive(OLD_PID)
 if not old_alive:raise RuntimeError('Paused official-credential environment is no longer available; stop without falling back to other credentials')
 previous=dict(x.split(b'=',1) for x in (Path('/proc')/str(OLD_PID)/'environ').read_bytes().split(b'\0') if b'=' in x)
 env=os.environ.copy()
 env['ANTHROPIC_API_KEY']=previous[b'ANTHROPIC_API_KEY'].decode()
 env.pop('ANTHROPIC_BASE_URL',None)
 for key in ('HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy'):
  value=previous.get(key.encode())
  if not value:raise RuntimeError('Official experiment proxy absent')
  env[key]=value.decode()
 for key in ('ALL_PROXY','all_proxy','NO_PROXY','no_proxy'):env.pop(key,None)
 env['PYTHONPATH']=str(RUNTIME)+':'+str(CWD)+':/tmp/recap_freeze_events_deps'
 env['RECAP_LLM_INTERFACE_GUARD']='1';env['RECAP_GENERALIZATION_OUT']=str(O)
 env['CUDA_VISIBLE_DEVICES']='0,1,2,3,4';env['CUDA_DEVICE_ORDER']='PCI_BUS_ID'
 env['RECAP_GPU_LOCK_DIR']=str(O/'gpu_locks');env['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
 env['JOBLIB_TEMP_FOLDER']=str(O/'joblib_tmp');env['PYTHONUNBUFFERED']='1'
 for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):env[key]='1'
 # All eight gates must pass before any signal or new API call. Do not open the old run ledger.
 for setting,task,model,n_jobs in SETTINGS:
  for root in ('R1','R2'):root_gate.verify(core.Bench(TABLE,str(O/setting/'cache'),1,root,task=task,model=model))
 initial={}
 for setting,task,model,n_jobs in SETTINGS:
  for root in ('R1','R2'):
   path=O/setting/('budget_'+root+'.json');exists=path.exists()
   rec=json.loads(path.read_text()) if exists else {'usd':0.,'calls':0,'in':0,'out':0}
   if rec['usd']>5:raise RuntimeError('A queue already exceeds its registered budget')
   if not exists:save(path,rec)
   initial[setting+'/'+root]={'path':str(path),'existed':exists,'initial':rec,'cap_usd':5}
 action='continue' if old_alive else 'archive_and_restart'
 RELEASE.mkdir()
 gatepath=O/'first_round_gate.json';before=json.loads(gatepath.read_text());save(RELEASE/'first_round_gate_before.json',before)
 release={'authorization_commit':'1c7d778','at_utc':now(),'run0_action':action,'run0_pid':OLD_PID,'run0_initial_state':'stopped' if stopped(OLD_PID) else 'running','decision_inputs':'process state only; old run ledger not opened before release','budgets':initial,'interface_gate':'correct response model and at least one parsed proposal; no all-valid requirement','prompts_seeds_rules_rounds_thresholds':'unchanged','key_source':'ANTHROPIC_API_KEY from the existing official experiment process environment; never serialized','official_api':'https://api.anthropic.com/v1/messages','proxy_enabled':True,'source_commit':'1c7d778','run0_source_exception':'existing process at 692c26e continued unchanged as explicitly registered','forbidden_gpus':[5,6,7]}
 save(RELEASE/'release.json',release)
 gate=dict(before,status='passed',released_utc=release['at_utc'],authorization_commit='1c7d778',active_requirement='interface/model/parsing only; invalid proposals do not block')
 save(gatepath,gate)
 lanes=[]
 for setting,task,model,n_jobs in SETTINGS:
  for root in ('R1','R2'):
   lane={'setting':setting,'task':task,'fit':model,'root':root,'n_jobs':n_jobs,'next_id':0,'active':None,'blocked':None}
   if setting=='hold_logit' and root=='R1':lane['active']={'pid':OLD_PID,'external':True,'run_id':0,'started_utc':now()};lane['next_id']=1
   lanes.append(lane)
 state={'status':'running','controller_pid':os.getpid(),'started_utc':now(),'source_commit':'1c7d778','run0_action':action,'jobs':{},'postprocess':'waiting for all 160 runs'}
 # Record the decision before resuming. No old ledger has been read.
 save(O/'llm_controller.json',state)
 if os.getpgid(OLD_PID)==OLD_PID:os.killpg(OLD_PID,signal.SIGCONT)
 else:os.kill(OLD_PID,signal.SIGCONT)
 print('Released original run 0 PID',OLD_PID,'at',release['at_utc'],flush=True)
 seen_old=set()
 def old_interface_error():
  folder=O/'api_audit/hold_logit/loop_R1_llm_0'
  for f in sorted(folder.glob('response_*.json')):
   if f.name.endswith('_meta.json') or f.name in seen_old:continue
   seen_old.add(f.name)
   try:
    obj=json.loads(f.read_text());text=''.join(b.get('text','') for b in obj.get('content',[]) if b.get('type')=='text')
    proposals=proposer.parse_reply(text,8)
    if obj.get('model')!='claude-opus-5-5' or not proposals:return 'response model or parsed proposals failed interface check'
   except (ValueError,TypeError,AttributeError):return 'response parsing failed'
  if list(folder.glob('error_*.json')):return 'API transport error recorded'
  return None
 while True:
  for lane in lanes:
   if lane['blocked']:continue
   s,root=lane['setting'],lane['root'];active=lane['active']
   if active:
    dest=O/s/('loop_'+root+'_llm_'+str(active['run_id']))
    if active.get('external'):
     error=old_interface_error()
     if error:
      if alive(active['pid']):os.killpg(active['pid'],signal.SIGSTOP)
      lane['blocked']=error;continue
     if alive(active['pid']):continue
     rc=0 if (dest/'summary.json').exists() else 1
    else:
     rc=active['process'].poll()
     if rc is None:continue
     active['log'].close()
    item={'pid':active['pid'],'run_id':active['run_id'],'started_utc':active['started_utc'],'ended_utc':now(),'exitcode':rc,'external':active.get('external',False)}
    state['jobs'][s+'/'+root+'/'+str(active['run_id'])]=item
    if rc!=0 or not (dest/'summary.json').exists():
     lane['blocked']='run exited without success; no retry';lane['active']=None;continue
    lane['active']=None
   if lane['next_id']>=10:continue
   budget=O/s/('budget_'+root+'.json')
   if budget_read(budget)['usd']>=5:lane['blocked']='registered 5 USD cap reached';continue
   i=lane['next_id'];dest=O/s/('loop_'+root+'_llm_'+str(i))
   if dest.exists():lane['blocked']='unexpected existing run directory; preserved without reading';continue
   cmd=[PY,'-u','run_loop.py','--table',TABLE,'--cache',str(O/s/'cache'),'--out',str(dest),'--task',lane['task'],'--fit',lane['fit'],'--root',root,'--proposer','llm','--run-id',str(i),'--n-jobs',str(lane['n_jobs']),'--model','claude-opus-5-5','--price-in','4','--price-out','20','--budget','5','--budget-file',str(budget)]
   log=open(O/'logs'/('llm_released_'+s+'_'+root+'_'+str(i)+'.log'),'w')
   proc=subprocess.Popen(cmd,cwd=CWD,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
   lane['active']={'pid':proc.pid,'process':proc,'log':log,'run_id':i,'started_utc':now()};lane['next_id']+=1
   print('Started',s,root,i,'PID',proc.pid,flush=True)
  counts={s:len(list((O/s).glob('loop_*_llm_*/summary.json'))) for s,_,_,_ in SETTINGS}
  state.update(updated_utc=now(),completed_llm=sum(counts.values()),planned_llm=80,completed_random=80,completed_total=80+sum(counts.values()),planned_total=160,by_setting=counts,active=[{'setting':l['setting'],'root':l['root'],'run_id':l['active']['run_id'],'pid':l['active']['pid']} for l in lanes if l['active']],blocked=[{'setting':l['setting'],'root':l['root'],'reason':l['blocked']} for l in lanes if l['blocked']],budgets={s+'/'+root:budget_read(O/s/('budget_'+root+'.json')) for s,_,_,_ in SETTINGS for root in ('R1','R2')})
  save(O/'llm_controller.json',state)
  (O/'PROGRESS.md').write_text('# Generalization progress\n\nUpdated UTC: '+now()+'\n\nRandom 80/80; LLM '+str(state['completed_llm'])+'/80; total '+str(state['completed_total'])+'/160.\n\nSource 1c7d778, eight independent budget files capped at $5 each. CUDA G3 excluded.\n')
  if state['completed_llm']==80:
   state.update(status='loops_completed',postprocess='starting sequential audit, descriptive transfer, rules extension');save(O/'llm_controller.json',state)
   post=RUNTIME/'postprocess.py'
   if not post.exists():raise RuntimeError('Postprocessing driver absent; loops preserved')
   postenv=env.copy();postenv.pop('ANTHROPIC_API_KEY',None);postenv.pop('RECAP_LLM_INTERFACE_GUARD',None)
   result=subprocess.run([PY,'-u',str(post)],env=postenv)
   state.update(status='completed' if result.returncode==0 else 'postprocess_failed',postprocess_exitcode=result.returncode,updated_utc=now());save(O/'llm_controller.json',state);return
  if not any(l['active'] for l in lanes) and all(l['blocked'] or l['next_id']>=10 for l in lanes):
   state.update(status='stopped_with_blocked_queues',updated_utc=now());save(O/'llm_controller.json',state);return
  time.sleep(1)
if __name__=='__main__':
 try:main()
 except BaseException as exc:
  save(O/'llm_controller_error.json',{'at_utc':now(),'error_type':type(exc).__name__,'automatic_retry':False});raise
