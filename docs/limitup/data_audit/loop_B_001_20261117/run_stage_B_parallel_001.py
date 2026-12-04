from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,time,urllib.parse
BASE=Path('/workspace/public/paper3/limitup_pilot');OUT=BASE/'loop_B_001';REPO=Path('/tmp/recap_stage_B_lanes_8b1cd9c');OLD=Path('/tmp/recap_stage_B_808561d')
TABLE=BASE/'events_frozen_001/events.parquet';CREDS=Path('/tmp/recap_anthropic_credentials.json');SUPPORT=Path('/tmp/recap_stage_B_parallel_runtime_001')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def read(p):
 try:return json.loads(p.read_text())
 except (FileNotFoundError,json.JSONDecodeError):return None
assert not (OUT/'parallel_run_plan.json').exists()
assert not list(OUT.glob('loop_R1_llm_*')) and not list(OUT.glob('loop_budget_lane_*.json'))
assert not (OUT/'loop_budget.json').exists() or read(OUT/'loop_budget.json')['usd']==0
assert sha(TABLE)=='3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf'
assert 'loop: expression language, input whitelist and rules OK' in (OUT/'parallel_preflight_tests.md').read_text()
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip();assert commit.startswith('8b1cd9c')
for n in ['dsl.py','proposer.py','run_loop.py','summarize.py']:
 assert sha(REPO/'experiments/limitup_loop'/n)==sha(OLD/'experiments/limitup_loop'/n)
credentials=read(CREDS);assert CREDS.stat().st_mode&0o077==0
url=urllib.parse.urlsplit(credentials['base_url']);assert url.scheme=='https' and url.hostname=='api.anthropic.com' and url.port in (None,443)
secret=credentials['api_key'];proxy=credentials['proxy'];assert urllib.parse.urlsplit(proxy).scheme in ['http','https']
prior=read(BASE/'loop_budget.json')['usd'];assert prior+3*60<200
sources={str(p.relative_to(REPO)):sha(p) for p in sorted((REPO/'experiments/limitup_loop').glob('*.py'))+[REPO/'experiments/limitup_loop/run_llm_lane.sh']}
oldplan=read(OUT/'run_plan.json');assert all(sha(OLD/n)==v for n,v in oldplan['source_sha256'].items())
lanes=[('a',[0,1,2,3]),('b',[4,5,6]),('c',[7,8,9])]
plan={'source_commit_llm':commit,'source_commit_random':oldplan['source_commit'],'source_sha256_llm':sources,'original_run_plan_sha256':sha(OUT/'run_plan.json'),'table':str(TABLE),'table_sha256':sha(TABLE),'started_at_utc':utc(),'stage_A_usd':prior,'stage_A_budget_sha256':sha(BASE/'loop_budget.json'),'lane_cap_usd':60,'three_lane_caps_total_usd':180,'maximum_combined_spend_usd':prior+180,'model':'claude-opus-5-5','official_api':'https://api.anthropic.com/v1/messages','prices_usd_per_million':{'input':4,'output':20},'proxy_enabled':True,'random_driver_untouched':True,'n_jobs_random':32,'n_jobs_llm':24,'execution_deviation':'User authorized 8b1cd9c: three concurrent LLM lanes, atomic writes in LLM code, per-lane budgets; run IDs, rounds, proposal counts, seeds, acceptance rules unchanged. Original sequential driver will fail at pre-existing llm_0 directory after completing random 9.','lane_commands':[],'runtime_instrumentation_sha256':sha(SUPPORT/'sitecustomize.py'),'combined_report_watcher_replaces_sequential_report_only':True}
(OUT/'audit_parallel').mkdir(exist_ok=False)
handles=[];files=[]
for label,ids in lanes:
 command=['bash',str(REPO/'experiments/limitup_loop/run_llm_lane.sh'),'R1',str(TABLE),str(OUT),'4','20','60']+list(map(str,ids))
 budget=OUT/f'loop_budget_lane_{ids[0]}.json';env=dict(os.environ)
 env['ANTHROPIC_API_KEY']=secret;env.pop('ANTHROPIC_BASE_URL',None)
 for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy']:env[k]=proxy
 for k in ['ALL_PROXY','all_proxy','NO_PROXY','no_proxy','N_JOBS']:env.pop(k,None)
 env['PATH']=str(Path(sys.executable).parent)+os.pathsep+env.get('PATH','')
 env['PYTHONPATH']=str(SUPPORT)+os.pathsep+'/tmp/recap_freeze_events_deps'
 env.update({'RECAP_STAGE_B_AUDIT':str(OUT/'audit_parallel'),'RECAP_STAGE_B_BUDGET':str(budget),'RECAP_STAGE_A_USD':str(prior),'RECAP_STAGE_B_SOURCE':str(REPO/'experiments/limitup_loop')})
 log=(OUT/f'lane_{label}.log').open('x');files.append(log)
 child=subprocess.Popen(command,cwd=REPO/'experiments/limitup_loop',env=env,stdout=log,stderr=subprocess.STDOUT)
 handles.append((label,ids,child,budget));plan['lane_commands'].append({'lane':label,'run_ids':ids,'command':command,'budget_file':str(budget),'pid':child.pid})
write(OUT/'parallel_run_plan.json',plan)
def progress(state):
 done=[];active=[]
 for p in sorted(OUT.glob('loop_R1_*/summary.json')):
  r=read(p)
  if r:done.append({'run':p.parent.name,'proposer':r['proposer'],'run_id':r['run_id'],'seconds':r['seconds'],'valid':r['valid'],'returned':r['returned'],'usd':r['spend_usd']})
 for p in sorted(OUT.glob('loop_R1_*/ledger.jsonl')):
  if (p.parent/'summary.json').exists():continue
  records=[]
  for line in p.read_text().splitlines():
   try:records.append(json.loads(line))
   except json.JSONDecodeError:pass
  active.append({'run':p.parent.name,'calls_logged':sum(r['type']=='call' for r in records),'proposals_logged':sum(r['type']=='proposal' for r in records)})
 budgets={str(b.name):(read(b) or {'usd':0,'calls':0}) for _,_,_,b in handles}
 total=sum(b['usd'] for b in budgets.values());status={'state':state,'updated_at_utc':utc(),'completed_runs':len(done),'planned_runs':20,'random_completed':sum(d['proposer']=='random' for d in done),'llm_completed':sum(d['proposer']=='llm' for d in done),'completed':done,'active':active,'budgets':budgets,'stage_B_usd':total,'combined_stage_A_B_usd':prior+total,'lanes':{label:{'pid':c.pid,'returncode':c.poll()} for label,_,c,_ in handles},'original_driver_execution_exists':(OUT/'execution.json').exists()}
 write(OUT/'status_parallel.json',status)
 lines=['# 阶段 B 并发执行进度','',f"状态：{state}；已完成 {len(done)}/20（随机 {status['random_completed']}/10，语言模型 {status['llm_completed']}/10）。",'',f"阶段 B 三账本合计 ${total:.6f}；加阶段 A ${prior+total:.6f} / $200。",'',f'更新时间（UTC）：{utc()}','']
 for r in active:lines.append(f"- {r['run']}：已记录 {r['calls_logged']}/6 轮调用，{r['proposals_logged']} 个提议。")
 (OUT/'PROGRESS_PARALLEL.md').write_text('\n'.join(lines)+'\n')
 if (OUT/'execution.json').exists():(OUT/'PROGRESS.md').write_text((OUT/'PROGRESS_PARALLEL.md').read_text())
 return status
t=time.monotonic();status=progress('running')
while True:
 finished=all(c.poll() is not None for _,_,c,_ in handles)
 legacy=read(OUT/'execution.json')
 if finished and legacy is not None:break
 time.sleep(20);status=progress('running')
for f in files:f.close()
status=progress('completed' if all(c.returncode==0 for _,_,c,_ in handles) and status['completed_runs']==20 else 'failed')
legacy=read(OUT/'execution.json');text=(OUT/'terminal.log').read_text()
expected_legacy_exit=(legacy['returncode']!=0 and status['random_completed']==10 and 'FileExistsError' in text and 'loop_R1_llm_0' in text)
record={**plan,'seconds_since_parallel_launch':time.monotonic()-t,'finished_at_utc':utc(),'lane_returncodes':{label:c.returncode for label,_,c,_ in handles},'expected_original_driver_directory_conflict':expected_legacy_exit,'original_driver_returncode':legacy['returncode'],'all_20_summaries_present':status['completed_runs']==20,'source_llm_unchanged':all(sha(REPO/n)==v for n,v in sources.items()),'source_random_unchanged':all(sha(OLD/n)==v for n,v in oldplan['source_sha256'].items()),'table_unchanged':sha(TABLE)==plan['table_sha256'],'stage_A_budget_unchanged':sha(BASE/'loop_budget.json')==plan['stage_A_budget_sha256'],'stage_B_budgets':status['budgets'],'stage_B_usd':status['stage_B_usd'],'combined_stage_A_B_usd':status['combined_stage_A_B_usd']}
write(OUT/'execution_parallel.json',record)
for label,_,_,_ in handles:(OUT/f'lane_{label}_TERMINAL.md').write_text('# 阶段 B 语言模型队列 '+label+' 完整输出\n\n```text\n'+(OUT/f'lane_{label}.log').read_text().replace(secret,'[REDACTED]')+'\n```\n')
if status['state']=='completed' and expected_legacy_exit:
 env=dict(os.environ);env['PYTHONPATH']='/tmp/recap_freeze_events_deps'
 result=subprocess.run([sys.executable,str(REPO/'experiments/limitup_loop/summarize.py'),str(OUT),'R1'],env=env,cwd=REPO,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 (OUT/'summary_output.md').write_text('# summarize.py 完整输出\n\n```text\n'+result.stdout.replace(secret,'[REDACTED]')+'\n```\n')
 assert result.returncode==0
 with (OUT/'parallel_report_log.md').open('x') as f:
  f.write('# 并发阶段 B 报告审计日志\n\n```text\n');f.flush()
  result=subprocess.run([sys.executable,'/tmp/report_stage_B_parallel_001.py'],env=env,stdout=f,stderr=subprocess.STDOUT)
  f.write('\nReturncode '+str(result.returncode)+'\n```\n');f.flush()
 write(OUT/'parallel_report_status.json',{'returncode':result.returncode,'at_utc':utc()})
print('Parallel stage B supervision finished; outputs are in Markdown.',flush=True)
