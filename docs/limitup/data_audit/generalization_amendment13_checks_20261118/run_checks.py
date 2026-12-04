"""Execute amendment 13 as independent checks; never interpret or repair failed results."""
import concurrent.futures,datetime as dt,fcntl,hashlib,json,os,shutil,subprocess,sys,threading
from pathlib import Path
R=Path('/workspace/public/paper3/limitup_pilot');O=R/'generalization_001'
SRC=Path('/tmp/recap_generalization_checks_38e29a5');CWD=SRC/'experiments/limitup_loop'
OUT=O/'checks_amendment13_001';TABLE=R/'events_frozen_001/events.parquet'
SEALED=R/'events_sealed_003/events_sealed.parquet';KT=R/'known_truth_002'
PY='/root/mambaforge/envs/mamba_qlib_26/bin/python'
ENV=os.environ.copy()
for k in ['ANTHROPIC_API_KEY','ANTHROPIC_BASE_URL','RECAP_LLM_INTERFACE_GUARD']:ENV.pop(k,None)
ENV['PYTHONPATH']=str(CWD)+':/tmp/recap_freeze_events_deps'
ENV['CUDA_VISIBLE_DEVICES']='0,1,2,3,4';ENV['CUDA_DEVICE_ORDER']='PCI_BUS_ID'
ENV['RECAP_GPU_LOCK_DIR']=str(O/'gpu_locks');ENV['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
ENV['JOBLIB_TEMP_FOLDER']=str(O/'joblib_tmp');ENV['PYTHONUNBUFFERED']='1'
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:ENV[k]='1'
LOCK=threading.Lock()
STATE={'authorization_commit':'38e29a5','status':'starting','controller_pid':os.getpid(),'started_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'hold_logit':'pending recheck; diagnostic only; transfer prohibited','branches':{},'steps':[]}
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def save_unlocked():
 STATE['updated_utc']=now();p=OUT/'status.json';q=p.with_suffix('.tmp');q.write_text(json.dumps(STATE,ensure_ascii=False,indent=2)+'\n');q.replace(p)
def branch(name,status,**kwargs):
 with LOCK:STATE['branches'][name]=dict(status=status,**kwargs);save_unlocked()
def command(branch_name,name,args,json_output=False):
 stdout=OUT/(name+('.json' if json_output else '.log'));stderr=OUT/(name+'.stderr.log')
 step={'branch':branch_name,'name':name,'command':[PY,*args],'started_utc':now(),'stdout':stdout.name,'stderr':stderr.name}
 with LOCK:STATE['steps'].append(step);save_unlocked()
 with open(stdout,'w') as so,open(stderr,'w') as se:p=subprocess.Popen([PY,'-u',*args],cwd=CWD,env=ENV,stdout=so,stderr=se,start_new_session=True)
 with LOCK:step['pid']=p.pid;save_unlocked()
 rc=p.wait()
 with LOCK:step.update(exitcode=rc,ended_utc=now());save_unlocked()
 print(name,'exit',rc,flush=True)
 if rc:raise RuntimeError('command_failed:'+name)
 return stdout

def diagnose():
 name='hold_logit_diagnostic';branch(name,'running')
 try:
  p=command(name,'diag_refit_hold_logit',['diag_refit.py','--runs',str(O/'hold_logit'),'--table',str(TABLE),'--cache',str(O/'hold_logit/cache'),'--task','hold','--fit','logit','--refit','6'],True)
  d=json.loads(p.read_text())
  if d.get('task')!='hold' or d.get('fit')!='logit' or len(d.get('models',[]))!=6:raise RuntimeError('diagnostic_output_contract_failed')
  branch(name,'completed_uninterpreted',json=p.name,hold_logit='pending recheck; no transfer')
 except BaseException as e:branch(name,'failed',error_type=type(e).__name__,hold_logit='pending recheck; no transfer')

def setting(name,task,fit):
 branch(name,'auditing')
 try:
  for root in ['R1','R2']:command(name,'summary_'+name+'_'+root,['summarize.py',str(O/name),root])
  command(name,'headroom_'+name,['headroom.py',str(TABLE),str(O/name/'cache'),task,fit])
  command(name,'audit_'+name,['audit_loop.py','--runs',str(O/name),'--table',str(TABLE),'--cache',str(O/name/'cache'),'--ordered-ids','--task',task,'--fit',fit,'--refit','6'])
 except BaseException as e:
  branch(name,'audit_failed_transfer_blocked',error_type=type(e).__name__);return
 branch(name,'audit_passed_transfer_running')
 try:
  command(name,'transfer_'+name,['sealed_eval.py','--table',str(SEALED),'--runs',str(O/name),'--cache',str(OUT/'transfer_cache'/name),'--out',str(OUT/('transfer_'+name+'.json')),'--task',task,'--fit',fit,'--n-jobs','15'])
  branch(name,'audit_and_descriptive_transfer_completed')
 except BaseException as e:branch(name,'audit_passed_transfer_failed',error_type=type(e).__name__)

def rule(name,args):
 branch(name,'running')
 try:
  p=command(name,name,args,True);d=json.loads(p.read_text())
  mismatch=({r:v['records_not_reproduced'] for r,v in d.items() if v['records_not_reproduced']} if name=='rules_single' else d['frozen_tests_not_reproduced'])
  branch(name,'frozen_checks_failed_no_interpretation' if mismatch else 'completed_frozen_checks_passed',mismatch_count=sum(len(v) for v in mismatch.values()) if isinstance(mismatch,dict) else len(mismatch))
 except BaseException as e:branch(name,'failed_no_retry',error_type=type(e).__name__)

def git(*args,cwd=SRC):
 p=subprocess.run(['rtk','proxy','git',*args],cwd=cwd,text=True,capture_output=True)
 if p.returncode:raise RuntimeError('git_'+args[0]+'_failed')
 return p.stdout.strip()

def publish():
 work=Path('/tmp/recap_generalization_amendment13_results_001')
 if work.exists():raise RuntimeError('artifact_worktree_exists')
 git('worktree','add','--detach',str(work),'38e29a5')
 dest=work/'docs/limitup/data_audit/generalization_amendment13_checks_20261118';dest.mkdir(parents=True)
 for p in sorted(OUT.iterdir()):
  if p.is_file():shutil.copyfile(p,dest/p.name)
 shutil.copyfile(Path(__file__),dest/'run_checks.py')
 gates=dest/'root_gates'
 for name in ['hold_logit','seal_hgb','hold_lgbm_cpu','hold_mlp']:
  for p in (O/name).glob('root_gate_R*.json'):
   target=gates/name/p.name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
 lines=['# 第 13 节诊断与独立审计执行记录','', '执行授权和固定源代码：`38e29a5`，GENERALIZATION_PLAN 第 13 节。','', '**逻辑回归全部结果仍为待重核，未运行其 2026 年转移检验。** `diag_refit_hold_logit.json` 是登记诊断脚本的原始输出，本报告不对其作归因或判读。','', '封板 HGB、CPU LightGBM、GPU MLP 分别独立审计；只有该设置自己的审计退出码为 0 才读取 2026 年冻结表进行描述性转移检验。失败的设置停止，不放宽 1e-9 容差，不改模型、求解器、提示词、样本、种子、规则或阈值，不重跑旧结果。','', 'RULES_EXT_PLAN 第 7 节四条只读缓存命令独立运行；核对不通过的结果不作解读。已知真值实验使用已完成的 known_truth_002，阶段 B、C 使用原缓存和 --legacy-ids。','', '## 各分支状态','', '| 分支 | 状态 |','|---|---|']
 for name,value in sorted(STATE['branches'].items()):lines.append('| '+name+' | '+value['status']+' |')
 lines+=['','## 文件与验证范围','', '- `status.json` 记录精确命令、进程、开始与结束时间、退出码以及每个分支的状态；各项 stdout 与 stderr 原样保留。','- 诊断使用和旧审计相同的 --refit 6 和默认种子，只读开发期表及原缓存，调度器比较写入脚本自己的临时目录并删除；不读 2026 年数据。','- 非逻辑回归设置的审计包含账本重放、缓存逐事件统计重算、6 个抽样模型独立求值及重拟合。各设置根模型门槛回执保留在 root_gates/。','- 转移检验的 JSON 及日志仅对审计通过的设置存在，不能把缺失的设置视为零增益。','- 本次执行不调用语言模型，子进程环境移除了 API 密钥。GPU 仅允许物理卡 0–4，未使用 5、6、7。','- 大缓存保留在实验磁盘，不提交；本目录的文件哈希在 manifest.sha256.json。原 160 次训练账本仍在先前 generalization_final_1c7d778_20261118 归档中。','', '所有结果交由登记作者判读；本报告不据诊断或转移结果修改结论。']
 (dest/'README.md').write_text('\n'.join(lines)+'\n')
 manifest={str(p.relative_to(dest)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.rglob('*')) if p.is_file()}
 (dest/'manifest.sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
 git('add',str(dest.relative_to(work)),cwd=work);git('diff','--cached','--check',cwd=work)
 git('commit','-q','-m','Archive amendment 13 logit diagnosis and independent generalization checks',cwd=work)
 git('fetch','origin','limitup-rsi',cwd=work);git('rebase','origin/limitup-rsi',cwd=work)
 git('push','origin','HEAD:limitup-rsi',cwd=work)
 return {'commit':git('rev-parse','HEAD',cwd=work),'archive':str(dest)}

def main():
 lock=open(O/'amendment13_controller.lock','a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 if OUT.exists():raise RuntimeError('Output exists; refuse overwrite or automatic retry')
 OUT.mkdir()
 STATE.update(status='running',table_sha256=hashlib.sha256(TABLE.read_bytes()).hexdigest(),environment={'python':PY,'model_threads':1,'allowed_physical_gpus':[0,1,2,3,4],'llm_calls':0});save_unlocked()
 rules=[('rules_single',['rules_ext.py','single',str(TABLE),str(KT/'cache'),str(KT/'calib_R1'),str(KT/'calib_R2')]),('rules_loops_planted',['rules_ext.py','loops',str(TABLE),str(KT/'cache'),str(KT)]),('rules_loops_B',['rules_ext.py','loops',str(TABLE),str(R/'loop_B_001/loop_cache'),str(R/'loop_B_001'),'--legacy-ids']),('rules_loops_C',['rules_ext.py','loops',str(TABLE),str(R/'loop_C_001/loop_cache'),str(R/'loop_C_001'),'--legacy-ids'])]
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
  futures=[pool.submit(diagnose),pool.submit(setting,'seal_hgb','seal','hgb'),pool.submit(setting,'hold_lgbm_cpu','hold','lgbm_cpu'),pool.submit(setting,'hold_mlp','hold','mlp')]
  futures.extend(pool.submit(rule,name,args) for name,args in rules)
  for f in concurrent.futures.as_completed(futures):f.result()
 with LOCK:STATE['status']='checks_finished_uninterpreted';save_unlocked()
 try:
  published=publish()
  with LOCK:STATE.update(status='archived_and_pushed',published=published);save_unlocked()
  print(json.dumps(published),flush=True)
 except BaseException as e:
  with LOCK:STATE.update(status='checks_finished_publish_failed',publish_error_type=type(e).__name__);save_unlocked()
  raise
if __name__=='__main__':main()
