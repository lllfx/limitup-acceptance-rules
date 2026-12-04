from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,time,urllib.parse
BASE=Path('/workspace/public/paper3/limitup_pilot');OUT=BASE/'loop_C_001';REPO=Path('/tmp/recap_stage_C_6eabeca')
TABLE=BASE/'events_frozen_001/events.parquet';CREDS=Path('/tmp/recap_anthropic_credentials.json');SUPPORT=Path('/tmp/recap_stage_C_runtime_001')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def read(p):
 try:return json.loads(p.read_text())
 except (FileNotFoundError,json.JSONDecodeError):return None
assert not OUT.exists(),'Stage C output must be new'
assert sha(TABLE)=='3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf'
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip();assert commit.startswith('6eabeca')
prior_budget_files=[BASE/'loop_budget.json']+[BASE/f'loop_B_001/loop_budget_lane_{i}.json' for i in [0,4,7]]
prior_records={str(p):{'sha256':sha(p),'budget':read(p)} for p in prior_budget_files}
assert read(BASE/'loop_B_001/audit_summary.json')['passed']
prior=sum(v['budget']['usd'] for v in prior_records.values());assert abs(prior-2.704004)<1e-9 and prior+180<200
assert CREDS.stat().st_mode&0o077==0
credentials=read(CREDS);endpoint=urllib.parse.urlsplit(credentials['base_url'])
assert endpoint.scheme=='https' and endpoint.hostname=='api.anthropic.com' and endpoint.port in (None,443)
secret=credentials['api_key'];proxy=credentials['proxy'];assert urllib.parse.urlsplit(proxy).scheme in ['http','https']
files=sorted((REPO/'experiments/limitup_loop').glob('*.py'))+[REPO/'experiments/limitup_loop/run_stage.sh',REPO/'experiments/limitup_loop/run_llm_lane.sh',REPO/'docs/limitup/LOOP_PLAN_20261115.md']
sources={str(p.relative_to(REPO)):sha(p) for p in files}
OUT.mkdir();(OUT/'audit').mkdir();(OUT/'audit_parallel').mkdir()
plan={'stage':'C','root':'R2','source_commit':commit,'source_sha256':sources,'table':str(TABLE),'table_sha256':sha(TABLE),'started_at_utc':utc(),'prior_A_B_usd':prior,'prior_A_B_budget_files':prior_records,'lane_cap_usd':60,'three_lane_caps_total_usd':180,'maximum_cumulative_usd':prior+180,'model':'claude-opus-5-5','official_api':'https://api.anthropic.com/v1/messages','prices_usd_per_million':{'input':4,'output':20},'proxy_enabled':True,'random_runs':10,'llm_runs':10,'rounds':6,'per_round':8,'n_jobs_random':32,'n_jobs_llm':24,'C_reading':'Descriptive only; no directional hypothesis or B gate applied to C. No extra runs.','requested_post_runs':['summarize.py R2','headroom.py frozen_table C_cache'],'sequestered_market_data_2026_read':False,'expected_random_driver_exit':'After all ten random runs, pre-existing loop_R2_llm_0 causes FileExistsError; no duplicate LLM call/fitting.','runtime_instrumentation_sha256':sha(SUPPORT/'sitecustomize.py'),'commands':[]}
baseenv=dict(os.environ);baseenv['ANTHROPIC_API_KEY']=secret;baseenv.pop('ANTHROPIC_BASE_URL',None)
for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy']:baseenv[k]=proxy
for k in ['ALL_PROXY','all_proxy','NO_PROXY','no_proxy','N_JOBS']:baseenv.pop(k,None)
baseenv['PATH']=str(Path(sys.executable).parent)+os.pathsep+baseenv.get('PATH','')
baseenv['PYTHONPATH']=str(SUPPORT)+os.pathsep+'/tmp/recap_freeze_events_deps'
baseenv['RECAP_STAGE_B_SOURCE']=str(REPO/'experiments/limitup_loop');baseenv['RECAP_STAGE_A_USD']=str(prior)
handles=[];logs=[]
for label,ids in [('random',None),('a',[0,1,2,3]),('b',[4,5,6]),('c',[7,8,9])]:
 env=dict(baseenv)
 if ids is None:
  command=['bash',str(REPO/'experiments/limitup_loop/run_stage.sh'),'R2',str(TABLE),str(OUT),'4','20']
  env['RECAP_STAGE_B_AUDIT']=str(OUT/'audit');env['RECAP_STAGE_B_BUDGET']=str(OUT/'loop_budget.json')
 else:
  command=['bash',str(REPO/'experiments/limitup_loop/run_llm_lane.sh'),'R2',str(TABLE),str(OUT),'4','20','60']+list(map(str,ids))
  env['RECAP_STAGE_B_AUDIT']=str(OUT/'audit_parallel');env['RECAP_STAGE_B_BUDGET']=str(OUT/f'loop_budget_lane_{ids[0]}.json')
 log=(OUT/('random.log' if ids is None else f'lane_{label}.log')).open('x');logs.append(log)
 child=subprocess.Popen(command,cwd=REPO/'experiments/limitup_loop',env=env,stdout=log,stderr=subprocess.STDOUT)
 handles.append((label,ids,child));plan['commands'].append({'label':label,'run_ids':ids,'command':command,'pid':child.pid,'budget_file':env['RECAP_STAGE_B_BUDGET']})
write(OUT/'run_plan.json',plan)
def progress(state):
 done=[];active=[]
 for p in sorted(OUT.glob('loop_R2_*/summary.json')):
  r=read(p)
  if r:done.append({'run':p.parent.name,'proposer':r['proposer'],'run_id':r['run_id'],'seconds':r['seconds'],'returned':r['returned'],'valid':r['valid'],'usd':r['spend_usd']})
 for p in sorted(OUT.glob('loop_R2_*/ledger.jsonl')):
  if (p.parent/'summary.json').exists():continue
  records=[]
  for line in p.read_text().splitlines():
   try:records.append(json.loads(line))
   except json.JSONDecodeError:pass
  active.append({'run':p.parent.name,'calls_logged':sum(v['type']=='call' for v in records),'proposals_logged':sum(v['type']=='proposal' for v in records)})
 budgets={f'loop_budget_lane_{i}.json':(read(OUT/f'loop_budget_lane_{i}.json') or {'usd':0,'calls':0}) for i in [0,4,7]}
 total=sum(v['usd'] for v in budgets.values())
 s={'state':state,'updated_at_utc':utc(),'completed_runs':len(done),'planned_runs':20,'random_completed':sum(v['proposer']=='random' for v in done),'llm_completed':sum(v['proposer']=='llm' for v in done),'completed':done,'active':active,'budgets':budgets,'stage_C_usd':total,'prior_A_B_usd':prior,'cumulative_usd':prior+total,'processes':{label:{'pid':c.pid,'returncode':c.poll()} for label,_,c in handles}}
 write(OUT/'status.json',s)
 lines=['# 阶段 C 进度','',f"状态：{state}；完成 {len(done)}/20（随机 {s['random_completed']}/10，语言模型 {s['llm_completed']}/10）。",'',f"C 费用 ${total:.6f}；含 A、B 累计 ${prior+total:.6f} / $200。",'',f'更新 UTC：{utc()}','']
 for r in active:lines.append(f"- {r['run']}：已记录 {r['calls_logged']}/6 轮调用、{r['proposals_logged']} 个提议。")
 (OUT/'PROGRESS.md').write_text('\n'.join(lines)+'\n');return s
t=time.monotonic();progress('running')
while not all(c.poll() is not None for _,_,c in handles):
 time.sleep(20);progress('running')
for f in logs:f.close()
s=progress('checking_completion');random_code=handles[0][2].returncode
random_text=(OUT/'random.log').read_text();expected=(random_code!=0 and s['random_completed']==10 and 'FileExistsError' in random_text and 'loop_R2_llm_0' in random_text)
complete=s['completed_runs']==20 and expected and all(c.returncode==0 for label,_,c in handles if label!='random')
record={**plan,'returncodes':{label:c.returncode for label,_,c in handles},'expected_random_driver_directory_conflict':expected,'all_20_summaries_present':s['completed_runs']==20,'formal_runs_completed':complete,'seconds':time.monotonic()-t,'finished_at_utc':utc(),'sources_unchanged':all(sha(REPO/n)==v for n,v in sources.items()),'table_unchanged':sha(TABLE)==plan['table_sha256'],'prior_A_B_budgets_unchanged':all(sha(Path(p))==v['sha256'] for p,v in prior_records.items()),'stage_C_budgets':s['budgets'],'stage_C_usd':s['stage_C_usd'],'cumulative_usd':s['cumulative_usd']}
write(OUT/'execution.json',record)
for label,_,_ in handles:
 name='random.log' if label=='random' else f'lane_{label}.log'
 (OUT/(label+'_TERMINAL.md')).write_text('# 阶段 C '+label+' 完整终端输出\n\n```text\n'+(OUT/name).read_text().replace(secret,'[REDACTED]')+'\n```\n')
if complete:
 env=dict(os.environ);env['PYTHONPATH']='/tmp/recap_freeze_events_deps'
 post=[]
 for label,command in [('summary',[sys.executable,str(REPO/'experiments/limitup_loop/summarize.py'),str(OUT),'R2']),('headroom',[sys.executable,str(REPO/'experiments/limitup_loop/headroom.py'),str(TABLE),str(OUT/'loop_cache')])]:
  started=utc();timer=time.monotonic()
  r=subprocess.run(command,cwd=REPO,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  text=r.stdout.replace(secret,'[REDACTED]');(OUT/(label+'_output.md')).write_text('# '+label+' 完整输出\n\n```text\n'+text+'\n```\n')
  post.append({'label':label,'command':command,'returncode':r.returncode,'started_at_utc':started,'seconds':time.monotonic()-timer})
  if r.returncode:break
 write(OUT/'post_execution.json',{'commands':post,'finished_at_utc':utc()})
 if len(post)==2 and all(p['returncode']==0 for p in post):
  with (OUT/'report_log.md').open('x') as f:
   f.write('# 阶段 C 只读审计和报告日志\n\n```text\n');f.flush()
   r=subprocess.run([sys.executable,'/tmp/report_stage_C_001.py'],env=env,stdout=f,stderr=subprocess.STDOUT)
   f.write('\nReturncode '+str(r.returncode)+'\n```\n');f.flush()
  write(OUT/'report_status.json',{'returncode':r.returncode,'at_utc':utc()})
  progress('completed' if r.returncode==0 else 'report_failed')
 else:progress('post_run_failed')
else:progress('failed')
print('Stage C supervision finished; results and requested outputs are in Markdown.',flush=True)
