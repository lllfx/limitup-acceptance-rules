"""Run frozen post-loop checks in order, then archive and push without interpreting results."""
import datetime as dt,gzip,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
R=Path('/workspace/public/paper3/limitup_pilot')
O=R/'generalization_001';SRC=Path('/tmp/recap_generalization_llm_1c7d778');CWD=SRC/'experiments/limitup_loop'
RUNTIME=Path(__file__).resolve().parent
TABLE=R/'events_frozen_001/events.parquet';SEALED=R/'events_sealed_003/events_sealed.parquet'
KT=R/'known_truth_002';POST=O/'final_checks_1c7d778'
PY='/root/mambaforge/envs/mamba_qlib_26/bin/python'
SETTINGS=[('hold_logit','hold','logit'),('seal_hgb','seal','hgb'),('hold_mlp','hold','mlp'),('hold_lgbm_cpu','hold','lgbm_cpu')]
STATE={'started_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'steps':[],'source_commit':'1c7d778','status':'starting'}
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def save():
 p=POST/'status.json';q=p.with_suffix('.tmp');q.write_text(json.dumps(STATE,indent=2)+'\n');q.replace(p)
def command(name,args):
 log=POST/(name+'.log');err=POST/(name+'.stderr.log')
 step={'name':name,'args':args,'started_utc':now()};STATE['steps'].append(step);save()
 with open(log,'w') as stdout,open(err,'w') as stderr:
  result=subprocess.run([PY,*args],cwd=CWD,env=ENV,stdout=stdout,stderr=stderr)
 step.update(exitcode=result.returncode,ended_utc=now());save()
 if result.returncode:raise RuntimeError('A registered command failed: '+name)
 return log

def git(*args,cwd=SRC):
 p=subprocess.run(['rtk','proxy','git',*args],cwd=cwd,text=True,capture_output=True)
 if p.returncode:raise RuntimeError('Git operation failed: '+args[0])
 return p.stdout.strip()

def archive():
 work=Path('/tmp/recap_generalization_final_results_1c7d778')
 if work.exists():raise RuntimeError('Results worktree already exists; preserved without overwrite')
 git('worktree','add','--detach',str(work),'1c7d778')
 dest=work/'docs/limitup/data_audit/generalization_final_1c7d778_20261118';dest.mkdir(parents=True)
 for setting,_,_ in SETTINGS:
  for p in sorted((O/setting).glob('loop_*/summary.json')):
   if '_llm_' not in p.parent.name and '_random_' not in p.parent.name:continue
   for name in ['summary.json','ledger.jsonl']:
    target=dest/'completed_runs'/setting/p.parent.name/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p.parent/name,target)
  for p in (O/setting).glob('root_gate_R*.json'):
   target=dest/'root_gates'/setting/p.name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
  for p in (O/setting).glob('budget_R*.json'):
   target=dest/'budgets'/setting/p.name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
 shutil.copytree(O/'llm_release_1c7d778',dest/'release')
 shutil.copytree(POST,dest/'checks')
 for name in ['llm_controller.json','root_gate_migration.json','root_gate_replay_checks.json']:
  shutil.copyfile(O/name,dest/name)
 shutil.copyfile(O/'hold_lgbm/VOIDED.json',dest/'CUDA_G3_VOIDED.json')
 shutil.copytree(RUNTIME,dest/'runtime_scripts',ignore=shutil.ignore_patterns('__pycache__'))
 # Preserve exact model request/response bodies (never headers) in deterministic gzip JSONL.
 records=[]
 for setting,_,_ in SETTINGS:
  folder=O/'api_audit'/setting
  for p in sorted(folder.glob('loop_*_llm_*/*.json')):
   records.append({'path':str(p.relative_to(O/'api_audit')),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'body':json.loads(p.read_text())})
 with open(dest/'api_bodies.jsonl.gz','wb') as raw:
  with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as z:
   for rec in records:z.write((json.dumps(rec,ensure_ascii=False)+'\n').encode())
 manifest={str(p.relative_to(dest)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.rglob('*')) if p.is_file()}
 (dest/'manifest.sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
 lines=['# 泛化实验完成记录','', '代码及放行登记：`1c7d778`。状态：`'+STATE['status']+'`。','', '本归档保留逐运行账本、预算、根模型门槛、首次放行记录、审计输出、描述性 2026 年转移检验，以及 RULES_EXT_PLAN 第 7 节结果。不作论文判读，不更改主张、模型或阈值。','', '只有全部 160 次运行完成后才执行本流程；最终审计全部通过后才读取 2026 年表；转移检验只描述、不参与提议或选择。任何命令失败或核对不一致都停止后续步骤，不自动修改代码或重跑。','', '原运行 0 根据进程状态原样继续，放行前未读取其账本；它沿用既有进程版本，其余新运行固定在 `1c7d778`。所有新调用使用环境变量传入的官方接口密钥和原代理。每个设置与起点独占一个 5 美元预算文件；接口、模型名或解析异常会停止对应队列，无自动重试。CUDA G3 全部作废。','', '精确结果见 `checks/` 的各项日志及 JSON；当前流程状态见 `checks/status.json`。`api_bodies.jsonl.gz` 保存请求和应答正文及原文件哈希，不含 HTTP 请求头。`budgets/` 的账本包含放行前 0.03018 美元的首轮费用。','', '| 设置 | 起点 | 提议者 | 完成数 | 主规则前移 |','|---|---|---|---:|---:|']
 for setting,_,_ in SETTINGS:
  for root in ('R1','R2'):
   for prop in ('random','llm'):
    runs=[json.loads(p.read_text()) for p in (dest/'completed_runs'/setting).glob('loop_'+root+'_'+prop+'_*/summary.json')]
    lines.append('| '+setting+' | '+root+' | '+prop+' | '+str(len(runs))+'/10 | '+str(sum(bool(r['deployed']['F']['features']) for r in runs))+'/'+str(len(runs))+' |')
 (dest/'README.md').write_text('\n'.join(lines)+'\n')
 # Include the README in the final manifest.
 manifest={str(p.relative_to(dest)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.rglob('*')) if p.is_file() and p.name!='manifest.sha256.json'}
 (dest/'manifest.sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
 git('add',str(dest.relative_to(work)),cwd=work);git('diff','--cached','--check',cwd=work)
 git('commit','-m','Archive registered generalization results, audits and descriptive transfer checks',cwd=work)
 git('fetch','origin','limitup-rsi',cwd=work)
 git('rebase','origin/limitup-rsi',cwd=work)
 git('push','origin','HEAD:limitup-rsi',cwd=work)
 return {'commit':git('rev-parse','HEAD',cwd=work),'archive':str(dest)}

ENV=os.environ.copy();ENV.pop('ANTHROPIC_API_KEY',None);ENV.pop('RECAP_LLM_INTERFACE_GUARD',None)
ENV['PYTHONPATH']=str(CWD)+':/tmp/recap_freeze_events_deps'
if __name__=='__main__':
 if POST.exists():raise SystemExit('Postprocessing already attempted; no automatic overwrite')
 POST.mkdir()
 try:
  # Count only summaries. Do not touch the sealed table before all runs and all audits pass.
  for setting,_,_ in SETTINGS:
   for root in ('R1','R2'):
    for prop in ('random','llm'):
     fs=list((O/setting).glob('loop_'+root+'_'+prop+'_*/summary.json'))
     if len(fs)!=10:raise RuntimeError('Incomplete registered cell')
  STATE['status']='auditing';save()
  for setting,task,fit in SETTINGS:
   for root in ('R1','R2'):command('summary_'+setting+'_'+root,['summarize.py',str(O/setting),root])
   command('headroom_'+setting,['headroom.py',str(TABLE),str(O/setting/'cache'),task,fit])
   command('audit_'+setting,['audit_loop.py','--runs',str(O/setting),'--table',str(TABLE),'--cache',str(O/setting/'cache'),'--ordered-ids','--task',task,'--fit',fit,'--refit','6'])
  STATE['status']='descriptive_transfer';save()
  for setting,task,fit in SETTINGS:
   command('transfer_'+setting,['sealed_eval.py','--table',str(SEALED),'--runs',str(O/setting),'--cache',str(O/'transfer_cache_1c7d778'),'--out',str(POST/('transfer_'+setting+'.json')),'--task',task,'--fit',fit,'--n-jobs','15'])
  STATE['status']='rules_extension';save()
  jobs=[('single',['rules_ext.py','single',str(TABLE),str(KT/'cache'),str(KT/'calib_R1'),str(KT/'calib_R2')]),('loops_planted',['rules_ext.py','loops',str(TABLE),str(KT/'cache'),str(KT)]),('loops_B',['rules_ext.py','loops',str(TABLE),str(R/'loop_B_001/loop_cache'),str(R/'loop_B_001'),'--legacy-ids']),('loops_C',['rules_ext.py','loops',str(TABLE),str(R/'loop_C_001/loop_cache'),str(R/'loop_C_001'),'--legacy-ids'])]
  for name,args in jobs:
   log=command(name,args);data=json.loads(log.read_text());(POST/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
   if name=='single':
    if any(v['records_not_reproduced'] for v in data.values()):raise RuntimeError('Single-edit frozen records did not reproduce')
   elif data['frozen_tests_not_reproduced']:raise RuntimeError('Frozen loop tests did not reproduce')
  STATE['status']='checks_passed';save()
 except BaseException as exc:
  STATE.update(status='stopped_at_check',error_type=type(exc).__name__,stopped_utc=now());save()
  # Preserve and publish the failure without proceeding to later checks.
  try:STATE['published']=archive();save()
  except BaseException as archive_error:STATE['archive_error_type']=type(archive_error).__name__;save()
  raise
 else:
  STATE['published']=archive();STATE['finished_utc']=now();save();print(json.dumps(STATE['published']),flush=True)
