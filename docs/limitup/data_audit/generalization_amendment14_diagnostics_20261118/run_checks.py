"""Amendment 14: publish diagnostics first, apply the three fixed conditions, then descriptive transfer."""
import concurrent.futures,datetime as dt,fcntl,gzip,hashlib,json,math,os,shutil,subprocess,sys,threading
from pathlib import Path
R=Path('/workspace/public/paper3/limitup_pilot');O=R/'generalization_001'
SRC=Path('/tmp/recap_generalization_checks_3b53317');CWD=SRC/'experiments/limitup_loop'
OUT=O/'checks_amendment14_001';TABLE=R/'events_frozen_001/events.parquet';SEALED=R/'events_sealed_003/events_sealed.parquet'
PY='/root/mambaforge/envs/mamba_qlib_26/bin/python';WORK=Path('/tmp/recap_generalization_amendment14_results_001')
ENV=os.environ.copy()
for k in ['ANTHROPIC_API_KEY','ANTHROPIC_BASE_URL','RECAP_LLM_INTERFACE_GUARD']:ENV.pop(k,None)
ENV['PYTHONPATH']=str(CWD)+':/tmp/recap_freeze_events_deps';ENV['CUDA_VISIBLE_DEVICES']='0,1,2,3,4';ENV['CUDA_DEVICE_ORDER']='PCI_BUS_ID'
ENV['RECAP_GPU_LOCK_DIR']=str(O/'gpu_locks');ENV['CUBLAS_WORKSPACE_CONFIG']=':4096:8';ENV['JOBLIB_TEMP_FOLDER']=str(O/'joblib_tmp');ENV['PYTHONUNBUFFERED']='1'
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:ENV[k]='1'
LOCK=threading.Lock()
STATE={'authorization_commit':'3b53317','controller_pid':os.getpid(),'status':'starting','started_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'steps':[],'branches':{},'gates':{},'published':{}}
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def save_unlocked():
 STATE['updated_utc']=now();p=OUT/'status.json';q=p.with_suffix('.tmp');q.write_text(json.dumps(STATE,ensure_ascii=False,indent=2)+'\n');q.replace(p)
def change(name,status,**kwargs):
 with LOCK:STATE['branches'][name]=dict(status=status,**kwargs);save_unlocked()
def command(name,args,as_json=False):
 stdout=OUT/(name+('.json' if as_json else '.log'));stderr=OUT/(name+'.stderr.log')
 step={'name':name,'command':[PY,*args],'started_utc':now(),'stdout':stdout.name,'stderr':stderr.name}
 with LOCK:STATE['steps'].append(step);save_unlocked()
 with open(stdout,'w') as so,open(stderr,'w') as se:proc=subprocess.Popen([PY,'-u',*args],cwd=CWD,env=ENV,stdout=so,stderr=se,start_new_session=True)
 with LOCK:step['pid']=proc.pid;save_unlocked()
 code=proc.wait()
 with LOCK:step.update(exitcode=code,ended_utc=now());save_unlocked()
 print(name,'exit',code,flush=True)
 if code:raise RuntimeError('command_failed:'+name)
 return stdout

def phase1_job(name,args):
 change(name,'running')
 try:
  path=command(name,args,True);value=json.loads(path.read_text())
  if name=='diag_refit_hold_lgbm_cpu':
   if len(value.get('models',[]))!=6 or any(set(x['years'])!={'2023','2024','2025'} for x in value['models']):raise RuntimeError('diagnostic_schema_incomplete')
  else:
   if len(value.get('perturbed_gains',[]))!=8 or set(value.get('cells',{}))!={'random','llm'}:raise RuntimeError('perturbation_schema_incomplete')
   if any(cell['runs']!=10 for cell in value['cells'].values()):raise RuntimeError('perturbation_missing_registered_runs')
  change(name,'completed_uninterpreted',output=path.name);return True
 except BaseException as exc:
  change(name,'failed_no_retry',error_type=type(exc).__name__);return False

def assess(diag,perturbations):
 for root in ['R1','R2']:
  cells=perturbations[root]['cells']
  if set(cells)!={'random','llm'} or any(cell['runs']!=10 for cell in cells.values()):raise ValueError('Incomplete perturbation ledgers')
 rows=[v for m in diag['models'] for v in m['years'].values()]
 if len(diag['models'])!=6 or len(rows)!=18:raise ValueError('Incomplete diagnostic')
 exact=all(math.isfinite(v['direct_vs_cache']['max_per_event']) and v['direct_vs_cache']['max_per_event']==0 for v in rows)
 matrix=all(math.isfinite(v['largest_matrix_difference']) and v['largest_matrix_difference']<=1e-12 for v in rows)
 ledgers=all(not cell['ledger_disagrees'] for root in ['R1','R2'] for cell in perturbations[root]['cells'].values())
 return {'direct_equals_cache_per_event':exact,'matrix_difference_at_most_1e_12':matrix,'ledger_disagrees_empty_both_roots':ledgers,'eligible':exact and matrix and ledgers,'max_direct_loss_difference':max(v['direct_vs_cache']['max_per_event'] for v in rows),'max_matrix_difference':max(v['largest_matrix_difference'] for v in rows),'criteria_source':'GENERALIZATION_PLAN section 14 step 4; no transfer results inspected'}

def mlp_retry():
 name='transfer_hold_mlp_retry_1';change(name,'running',retry='1 of 1 authorized; no automatic retry')
 try:
  command(name,['sealed_eval.py','--table',str(SEALED),'--runs',str(O/'hold_mlp'),'--cache',str(O/'checks_amendment13_001/transfer_cache/hold_mlp'),'--out',str(OUT/'transfer_hold_mlp.json'),'--task','hold','--fit','mlp','--n-jobs','15'])
  change(name,'completed_descriptive_only',retry='1 of 1')
 except BaseException as exc:change(name,'failed_stop_no_more_retries',retry='1 of 1',error_type=type(exc).__name__)

def transfer(setting,fit):
 name='transfer_'+setting;change(name,'running_after_published_diagnostics_and_gate')
 try:
  command(name,['sealed_eval.py','--table',str(SEALED),'--runs',str(O/setting),'--cache',str(OUT/'transfer_cache'/setting),'--out',str(OUT/(name+'.json')),'--task','hold','--fit',fit,'--n-jobs','15'])
  change(name,'completed_descriptive_only')
 except BaseException as exc:change(name,'failed_stop_no_retry',error_type=type(exc).__name__)

def git(*args,cwd=SRC):
 p=subprocess.run(['rtk','proxy','git',*args],cwd=cwd,text=True,capture_output=True)
 if p.returncode:raise RuntimeError('git_'+args[0]+'_failed')
 return p.stdout.strip()

def copy_file(source,target,formatting):
 target.parent.mkdir(parents=True,exist_ok=True);raw=source.read_bytes();shutil.copyfile(source,target)
 if target.suffix=='.log':
  clean=b'\n'.join(line.rstrip(b' \t\r') for line in raw.split(b'\n'))
  if clean!=raw:
   with open(str(target)+'.gz','wb') as stream:
    with gzip.GzipFile(fileobj=stream,mode='wb',mtime=0) as z:z.write(raw)
   target.write_bytes(clean);formatting.append({'display':str(target.name),'raw':target.name+'.gz','original_sha256':hashlib.sha256(raw).hexdigest(),'change':'display removes trailing whitespace only; gzip preserves original exactly'})

def publish(phase):
 if not WORK.exists():git('worktree','add','--detach',str(WORK),'3b53317')
 label='generalization_amendment14_'+phase+'_20261118';dest=WORK/'docs/limitup/data_audit'/label
 if dest.exists():raise RuntimeError('Refuse to overwrite archive')
 dest.mkdir(parents=True);formatting=[]
 if phase=='diagnostics':
  names=['diag_refit_hold_logit.json','environment.json']
  for prefix in ['diag_refit_hold_lgbm_cpu','perturb_noise_hold_logit_R1','perturb_noise_hold_logit_R2','perturb_noise_hold_lgbm_cpu_R1','perturb_noise_hold_lgbm_cpu_R2']:
   names.extend([prefix+'.json',prefix+'.stderr.log'])
  snapshot={k:STATE[k] for k in ['authorization_commit','started_utc']};snapshot.update(phase='diagnostics_before_transfer_gates',steps=[v for v in STATE['steps'] if not v['name'].startswith('transfer_')],branches={k:v for k,v in STATE['branches'].items() if not k.startswith('transfer_')})
 else:
  names=[p.name for p in OUT.iterdir() if p.is_file()];snapshot=dict(STATE)
 for name in names:
  source=OUT/name
  if source.exists():copy_file(source,dest/name,formatting)
 (dest/'status_snapshot.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n')
 shutil.copyfile(Path(__file__),dest/'run_checks.py')
 (dest/'archive_format.json').write_text(json.dumps(formatting,indent=2)+'\n')
 lines=['# 第 14 节'+('诊断与扰动测量原始输出' if phase=='diagnostics' else '条件放行与描述性转移执行记录'),'','固定代码和执行授权：`3b53317`。','', '本目录原样交付登记输出，不对结果方向作解读。不重跑任何循环，不更改模型、求解器、容差、接受阈值或提议路径。独立求值器的第三层审计未通过记录保留，不因本次放行改成通过。','', '## 执行顺序','', '1. hold_lgbm_cpu 运行 diag_refit.py --refit 6；hold_logit 与 hold_lgbm_cpu 的 R1、R2 各运行 perturb_noise.py（固定 8 个扰动种子）。逻辑回归诊断复用第 13 节原始 JSON，不重跑。','2. 以上诊断 JSON 先归档并成功推送，之后才按第 14 节第 4 步三个条件逐设置检查。只有直接损失与缓存逐事件相同、矩阵差不超过 1e-12、两起点 ledger_disagrees 均为空，才进入该设置的 2026 年描述性转移。结果好坏不参与条件。','3. hold_mlp 按原脚本、参数、表和原空缓存独立重跑转移一次，只改输出位置以保留旧失败记录；再失败立即停止，不追加重试。其 core.py、gpu_models.py、fit_dispatch.py、sealed_eval.py 与上次相同，文件哈希见 environment.json。','', '全部子进程移除语言模型密钥，不调用语言模型；GPU 仅允许物理卡 0–4。诊断和扰动仅使用开发期数据，写入新的输出目录；原循环结果不动。','']
 if phase=='diagnostics':lines+=['此提交先于 G1/G3 的条件判定和转移读取，包含诊断与扰动的原始 JSON、stderr、实际包版本及源文件哈希。`status_snapshot.json` 不包含任何转移数值。']
 else:
  lines+=['诊断先行提交：`'+STATE['published'].get('diagnostics',{}).get('commit','unavailable')+'`。','', '## 条件检查','', '| 设置 | 直接拟合与缓存相同 | 矩阵差 ≤ 1e-12 | ledger_disagrees 空 | 放行 |','|---|---|---|---|---|']
  for setting_name,g in STATE['gates'].items():lines.append('| '+setting_name+' | '+str(g.get('direct_equals_cache_per_event'))+' | '+str(g.get('matrix_difference_at_most_1e_12'))+' | '+str(g.get('ledger_disagrees_empty_both_roots'))+' | '+str(g.get('eligible'))+' |')
  lines+=['', '## 分支状态','', '| 分支 | 状态 |','|---|---|']
  for name,value in sorted(STATE['branches'].items()):lines.append('| '+name+' | '+value['status']+' |')
 lines+=['', 'JSON、日志无论方向如何都保留。若原始 traceback 含行尾空白，原件以同名 .gz 精确保留，文本副本仅去除行尾空白；映射与原始 SHA256 在 archive_format.json。manifest.sha256.json 给出本归档的文件哈希。']
 (dest/'README.md').write_text('\n'.join(lines)+'\n')
 manifest={str(p.relative_to(dest)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.rglob('*')) if p.is_file()}
 (dest/'manifest.sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
 git('add',str(dest.relative_to(WORK)),cwd=WORK);git('diff','--cached','--check',cwd=WORK)
 git('commit','-q','-m','Archive amendment 14 '+phase+' without result interpretation',cwd=WORK)
 git('fetch','origin','limitup-rsi',cwd=WORK);git('rebase','origin/limitup-rsi',cwd=WORK);git('push','origin','HEAD:limitup-rsi',cwd=WORK)
 return {'commit':git('rev-parse','HEAD',cwd=WORK),'archive':str(dest),'pushed_utc':now()}

def main():
 lock=open(O/'amendment14_controller.lock','a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 if OUT.exists():raise RuntimeError('Output exists; no automatic restart')
 OUT.mkdir();STATE['status']='diagnostics_running';save_unlocked()
 # Check the retry uses unchanged numerical code before its one permitted attempt.
 old=Path('/tmp/recap_generalization_checks_38e29a5/experiments/limitup_loop')
 files=['core.py','gpu_models.py','fit_dispatch.py','sealed_eval.py','diag_refit.py']
 for name in files:
  if hashlib.sha256((CWD/name).read_bytes()).hexdigest()!=hashlib.sha256((old/name).read_bytes()).hexdigest():raise RuntimeError('Frozen numerical code changed: '+name)
 import platform
 from importlib.metadata import version
 envinfo={'python':sys.version,'platform':platform.platform(),'source_commit':'3b53317','packages':{name:version(name) for name in ['numpy','scipy','scikit-learn','lightgbm','torch','joblib','pandas']},'source_hashes':{name:hashlib.sha256((CWD/name).read_bytes()).hexdigest() for name in files+['perturb_noise.py']},'frozen_table_sha256':hashlib.sha256(TABLE.read_bytes()).hexdigest(),'key_recorded':False,'allowed_gpus':[0,1,2,3,4]}
 (OUT/'environment.json').write_text(json.dumps(envinfo,indent=2)+'\n')
 shutil.copyfile(O/'checks_amendment13_001/diag_refit_hold_logit.json',OUT/'diag_refit_hold_logit.json')
 jobs=[('diag_refit_hold_lgbm_cpu',['diag_refit.py','--runs',str(O/'hold_lgbm_cpu'),'--table',str(TABLE),'--cache',str(O/'hold_lgbm_cpu/cache'),'--task','hold','--fit','lgbm_cpu','--refit','6'])]
 for setting_name,fit in [('hold_logit','logit'),('hold_lgbm_cpu','lgbm_cpu')]:
  for root in ['R1','R2']:jobs.append(('perturb_noise_'+setting_name+'_'+root,['perturb_noise.py',str(TABLE),str(O/setting_name/'cache'),'hold',fit,root,str(O/setting_name)]))
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
  retry=pool.submit(mlp_retry)
  phase1=[pool.submit(phase1_job,name,args) for name,args in jobs]
  outcomes=[f.result() for f in phase1]
  try:
   published=publish('diagnostics')
   with LOCK:STATE['published']['diagnostics']=published;STATE['status']='diagnostics_pushed_checking_conditions';save_unlocked()
  except BaseException as e:
   with LOCK:STATE.update(status='diagnostic_publication_failed_no_G1_G3_transfer',publish_error_type=type(e).__name__);save_unlocked()
   retry.result();raise
  transfers=[]
  for setting_name in ['hold_logit','hold_lgbm_cpu']:
   try:
    required=['perturb_noise_'+setting_name+'_'+root for root in ['R1','R2']]
    if setting_name=='hold_lgbm_cpu':required.append('diag_refit_hold_lgbm_cpu')
    if any(STATE['branches'][name]['status']!='completed_uninterpreted' for name in required):raise ValueError('Required diagnostic command failed')
    diag=json.loads((OUT/('diag_refit_'+setting_name+'.json')).read_text())
    pert={root:json.loads((OUT/('perturb_noise_'+setting_name+'_'+root+'.json')).read_text()) for root in ['R1','R2']}
    gate=assess(diag,pert)
   except BaseException as exc:gate={'eligible':False,'reason':'diagnostic_or_perturbation_not_complete','error_type':type(exc).__name__}
   with LOCK:STATE['gates'][setting_name]=gate;save_unlocked()
   if gate['eligible']:transfers.append((setting_name,'logit' if setting_name=='hold_logit' else 'lgbm_cpu'))
   else:change('transfer_'+setting_name,'not_run_gate_failed',gate=gate)
  (OUT/'transfer_gates.json').write_text(json.dumps({'checked_utc':now(),'diagnostics_already_pushed':STATE['published']['diagnostics'],'criteria_source':'GENERALIZATION_PLAN section 14 step 4','settings':STATE['gates']},indent=2)+'\n')
  # Write all decisions before any G1/G3 sealed-table access.
  with LOCK:STATE['status']='authorized_transfers_running';save_unlocked()
  calls=[pool.submit(transfer,setting_name,fit) for setting_name,fit in transfers]
  for f in calls:f.result()
  retry.result()
 with LOCK:STATE['status']='calculations_complete_uninterpreted';save_unlocked()
 try:
  published=publish('transfer')
  with LOCK:STATE['published']['transfer']=published;STATE['status']='archived_and_pushed';save_unlocked()
  print(json.dumps(STATE['published']),flush=True)
 except BaseException as exc:
  with LOCK:STATE.update(status='final_publication_failed',publish_error_type=type(exc).__name__);save_unlocked()
  raise
if __name__=='__main__':main()
