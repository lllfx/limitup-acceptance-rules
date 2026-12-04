from pathlib import Path
import datetime,hashlib,importlib.metadata,json,os,subprocess,sys,time,urllib.parse
REPO=Path('/tmp/recap_stage_B_808561d');BASE=Path('/workspace/public/paper3/limitup_pilot');OUT=BASE/'loop_B_001'
TABLE=BASE/'events_frozen_001/events.parquet';CREDS=Path('/tmp/recap_anthropic_credentials.json');SUPPORT=Path('/tmp/recap_stage_B_runtime_001')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def progress(state,pid=None):
 summaries=[]
 for p in sorted(OUT.glob('loop_R1_*/summary.json')):
  d=json.loads(p.read_text());summaries.append({'run':p.parent.name,'seconds':d['seconds'],'valid':d['valid'],'returned':d['returned'],'spend_usd':d['spend_usd']})
 active=[]
 for p in sorted(OUT.glob('loop_R1_*/ledger.jsonl')):
  if (p.parent/'summary.json').exists():continue
  rows=[]
  for line in p.read_text().splitlines():
   try:rows.append(json.loads(line))
   except json.JSONDecodeError:pass
  active.append({'run':p.parent.name,'calls_logged':sum(r['type']=='call' for r in rows),'proposals_logged':sum(r['type']=='proposal' for r in rows)})
 b=OUT/'loop_budget.json';budget=json.loads(b.read_text()) if b.exists() else {'usd':0,'calls':0}
 status={'state':state,'pid':pid,'updated_at_utc':utc(),'completed_runs':len(summaries),'planned_runs':20,'completed':summaries,'active':active,'stage_B_budget':budget,'stage_A_usd':prior,'combined_usd':prior+budget['usd']}
 write(OUT/'status.json',status)
 lines=['# 阶段 B 进度','',f"状态：{state}；已完成 {len(summaries)}/20 次运行。",'',f"阶段 B 费用 ${budget['usd']:.6f}；加阶段 A 合计 ${prior+budget['usd']:.6f} / $200。",'',f'更新时间（UTC）：{utc()}','']
 for a in active:lines.append(f"当前：{a['run']}；已记录 {a['calls_logged']}/6 轮调用、{a['proposals_logged']} 个提议。")
 (OUT/'PROGRESS.md').write_text('\n'.join(lines)+'\n')
assert not OUT.exists(),'New output root required'
assert CREDS.stat().st_mode&0o077==0
assert sha(TABLE)=='3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf'
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip();assert commit.startswith('808561d')
credentials=json.loads(CREDS.read_text());endpoint=urllib.parse.urlsplit(credentials['base_url'])
assert endpoint.scheme=='https' and endpoint.hostname=='api.anthropic.com' and endpoint.port in (None,443)
proxy=credentials.get('proxy');assert urllib.parse.urlsplit(proxy).scheme in ('http','https')
secret=credentials['api_key'];prior=json.loads((BASE/'loop_budget.json').read_text())['usd']
OUT.mkdir();(OUT/'audit').mkdir()
env=dict(os.environ);env['ANTHROPIC_API_KEY']=secret;env.pop('ANTHROPIC_BASE_URL',None)
for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy']:env[k]=proxy
for k in ['ALL_PROXY','all_proxy','NO_PROXY','no_proxy']:env.pop(k,None)
env['PATH']=str(Path(sys.executable).parent)+os.pathsep+env.get('PATH','')
env['PYTHONPATH']=str(SUPPORT)+os.pathsep+'/tmp/recap_freeze_events_deps'
env.pop('N_JOBS',None)
env.update({'RECAP_STAGE_B_AUDIT':str(OUT/'audit'),'RECAP_STAGE_B_BUDGET':str(OUT/'loop_budget.json'),'RECAP_STAGE_A_USD':str(prior),'RECAP_STAGE_B_SOURCE':str(REPO/'experiments/limitup_loop')})
files=sorted((REPO/'experiments/limitup_loop').glob('*.py'))+[REPO/'experiments/limitup_loop/run_stage.sh',REPO/'docs/limitup/LOOP_PLAN_20261115.md']
sources={str(p.relative_to(REPO)):sha(p) for p in files}
command=['bash',str(REPO/'experiments/limitup_loop/run_stage.sh'),'R1',str(TABLE),str(OUT),'4','20']
plan={'source_commit':commit,'source_sha256':sources,'command':command,'table':str(TABLE),'table_sha256':sha(TABLE),'model':'claude-opus-5-5','official_api':'https://api.anthropic.com/v1/messages','proxy_enabled':True,'credentials_source':'Private external JSON; contents not logged','budget_cap_combined_usd':200,'stage_A_budget_file':str(BASE/'loop_budget.json'),'stage_A_budget_sha256':sha(BASE/'loop_budget.json'),'stage_A_usd':prior,'stage_B_budget_file':str(OUT/'loop_budget.json'),'prices_usd_per_million':{'input':4,'output':20,'source':'Frozen command 808561d and official pricing snapshot from stage A (2026-11-16 local)'},'configuration':{'root':'R1','random_runs':10,'llm_runs':10,'rounds':6,'per_round':8,'n_jobs':32},'instrumentation_sha256':sha(SUPPORT/'sitecustomize.py'),'instrumentation_scope':'External timers, API request bodies without headers, responses and combined A+B budget guard; frozen source unchanged','python':sys.version,'packages':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scikit-learn','joblib','scipy','threadpoolctl']},'started_at_utc':utc()}
write(OUT/'run_plan.json',plan)
t=time.monotonic()
with (OUT/'terminal.log').open('x') as log:
 child=subprocess.Popen(command,cwd=REPO,env=env,stdout=log,stderr=subprocess.STDOUT)
 progress('running',child.pid)
 while True:
  try:code=child.wait(timeout=30);break
  except subprocess.TimeoutExpired:progress('running',child.pid)
 if code==0:
  result=subprocess.run([sys.executable,str(REPO/'experiments/limitup_loop/summarize.py'),str(OUT),'R1'],cwd=REPO,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  text=result.stdout.replace(secret,'[REDACTED]');(OUT/'summary_output.md').write_text('# summarize.py 完整输出\n\n```text\n'+text+'\n```\n')
  log.write('\nSUMMARY\n'+text);log.flush()
  if result.returncode:code=result.returncode
execution={**plan,'returncode':code,'seconds':time.monotonic()-t,'finished_at_utc':utc(),'sources_unchanged':all(sha(REPO/n)==v for n,v in sources.items()),'table_unchanged':sha(TABLE)==plan['table_sha256'],'stage_A_budget_unchanged':sha(BASE/'loop_budget.json')==plan['stage_A_budget_sha256']}
write(OUT/'execution.json',execution)
progress('completed' if code==0 else 'failed')
terminal=(OUT/'terminal.log').read_text().replace(secret,'[REDACTED]')
(OUT/'TERMINAL.md').write_text('# 阶段 B 完整终端输出\n\n```text\n'+terminal+'\n```\n')
print('Stage B finished; returncode',code,'seconds',round(execution['seconds'],1),'report root',str(OUT),flush=True)
