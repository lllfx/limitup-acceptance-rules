from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,time
BASE=Path('/workspace/public/paper3/limitup_pilot');OUT=BASE/'loop_C_001';REPO=Path('/tmp/recap_stage_C_6eabeca')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(p):
 try:return json.loads(p.read_text())
 except (FileNotFoundError,json.JSONDecodeError):return None
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
plan=read(OUT/'run_plan.json');TABLE=Path(plan['table'])
assert not (OUT/'random_split_plan.json').exists()
assert all(not (OUT/f'loop_R2_random_{i}').exists() for i in range(5,10))
assert read(OUT/'status.json')['state']=='running' and all(sha(REPO/n)==h for n,h in plan['source_sha256'].items())
assert len(os.sched_getaffinity(0))>=120
(OUT/'audit_random_split').mkdir(exist_ok=False)
commands=[[sys.executable,str(REPO/'experiments/limitup_loop/run_loop.py'),'--table',str(TABLE),'--cache',str(OUT/'loop_cache'),'--out',str(OUT/f'loop_R2_random_{i}'),'--root','R2','--proposer','random','--run-id',str(i),'--n-jobs','16'] for i in range(5,10)]
sp={'authorized_execution_change':'User explicitly permitted splitting random runs; preserve original run_stage for 0-4, add 5-9 lane. No restart or refit of completed runs.','started_at_utc':utc(),'source_commit':plan['source_commit'],'original_random_n_jobs':32,'added_random_n_jobs':16,'llm_n_jobs_each':24,'maximum_scheduled_fit_jobs':120,'available_affinity_cpus':len(os.sched_getaffinity(0)),'added_run_ids':list(range(5,10)),'commands':commands,'expected_original_stop_at':'loop_R2_random_5 already exists; original 0-4 preserved','no_new_model_seed_round_proposal_or_gate_options':True,'new_random_lane_API_cost':0,'prior_run_plan_sha256':sha(OUT/'run_plan.json')}
write(OUT/'random_split_plan.json',sp)
(OUT/'EXECUTION_RANDOM_SPLIT.md').write_text('# 阶段 C 随机对照并发执行记录\n\n用户明确授权进一步拆分随机运行。现有随机队列保留 0–4（n_jobs=32），另开 5–9（n_jobs=16），三条语言模型队列维持各 24。调度总量最多 120，不超过 128 个可用核。已有和在途运行均未停止或重跑。\n\n原驱动在完成 0–4 后尝试创建已存在的随机编号 5 时按预期退出。原 execution.json 会因只识别此前语言模型编号 0 的冲突而记为未完成；完整完成状态另存 execution_random_split.json，以 20 份 summary、实际退出码及明确的随机编号 5 冲突复核。两份记录均保留。模型、种子、轮数、提议数和判定规则不变。随机对照不调用 API，不改变预算文件。\n')
env=dict(os.environ);env.pop('ANTHROPIC_API_KEY',None);env.pop('ANTHROPIC_BASE_URL',None)
env['PYTHONPATH']='/tmp/recap_stage_C_runtime_001:/tmp/recap_freeze_events_deps'
env.update({'RECAP_STAGE_B_SOURCE':str(REPO/'experiments/limitup_loop'),'RECAP_STAGE_B_AUDIT':str(OUT/'audit_random_split'),'RECAP_STAGE_B_BUDGET':str(OUT/'loop_budget.json'),'RECAP_STAGE_A_USD':str(plan['prior_A_B_usd'])})
log=(OUT/'random_split_5_9.log').open('x');lane=[];current=None;started=time.monotonic()
def progress(state):
 records=[];active=[]
 for p in sorted(OUT.glob('loop_R2_*/summary.json')):
  s=read(p)
  if s:records.append({'run':p.parent.name,'proposer':s['proposer'],'run_id':s['run_id'],'seconds':s['seconds'],'valid':s['valid'],'usd':s['spend_usd']})
 for p in sorted(OUT.glob('loop_R2_*/ledger.jsonl')):
  if (p.parent/'summary.json').exists():continue
  rs=[]
  for line in p.read_text().splitlines():
   try:rs.append(json.loads(line))
   except json.JSONDecodeError:pass
  active.append({'run':p.parent.name,'calls_logged':sum(r['type']=='call' for r in rs),'proposals_logged':sum(r['type']=='proposal' for r in rs)})
 budgets={f'loop_budget_lane_{i}.json':read(OUT/f'loop_budget_lane_{i}.json') or {'usd':0,'calls':0} for i in [0,4,7]};total=sum(v['usd'] for v in budgets.values())
 s={'state':state,'updated_at_utc':utc(),'completed_runs':len(records),'random_completed':sum(r['proposer']=='random' for r in records),'llm_completed':sum(r['proposer']=='llm' for r in records),'active':active,'completed':records,'budgets':budgets,'stage_C_usd':total,'cumulative_usd':total+plan['prior_A_B_usd'],'split_lane_runs':lane,'split_lane_active_pid':current.pid if current and current.poll() is None else None}
 write(OUT/'status_random_split.json',s)
 lines=['# 阶段 C 进度（随机两路、语言模型三路）','',f"状态：{state}；完成 {len(records)}/20（随机 {s['random_completed']}/10，语言模型 {s['llm_completed']}/10）。",'',f"C 费用 ${total:.6f}；含 A/B 累计 ${s['cumulative_usd']:.6f} / $200。",'',f'UTC 更新：{utc()}','']
 for r in active:lines.append(f"- {r['run']}：已记录 {r['calls_logged']}/6 轮调用，{r['proposals_logged']} 个提议。")
 (OUT/'PROGRESS_RANDOM_PARALLEL.md').write_text('\n'.join(lines)+'\n');return s
for i,command in zip(range(5,10),commands):
 assert not (OUT/f'loop_R2_random_{i}').exists()
 timer=time.monotonic();at=utc();current=subprocess.Popen(command,cwd=REPO,env=env,stdout=log,stderr=subprocess.STDOUT)
 progress('running')
 while True:
  try:code=current.wait(timeout=20);break
  except subprocess.TimeoutExpired:progress('running')
 lane.append({'run_id':i,'command':command,'pid':current.pid,'returncode':code,'started_at_utc':at,'seconds':time.monotonic()-timer})
 write(OUT/'random_split_lane_execution.json',{'runs':lane,'finished_at_utc':utc()})
 if code:break
log.close()
(OUT/'random_split_TERMINAL.md').write_text('# 随机队列 5–9 完整输出\n\n```text\n'+(OUT/'random_split_5_9.log').read_text()+'\n```\n')
if len(lane)!=5 or any(r['returncode'] for r in lane):progress('added_random_lane_failed');sys.exit(1)
while True:
 old=read(OUT/'execution.json');oldstatus=read(OUT/'status.json');s=progress('running')
 if old is not None and oldstatus and oldstatus['state'] in ['failed','post_run_failed','report_failed','completed']:
  break
 time.sleep(20)
randomtext=(OUT/'random.log').read_text();expected=('FileExistsError' in randomtext and 'loop_R2_random_5' in randomtext and old['returncodes']['random']!=0)
complete=(s['completed_runs']==20 and s['random_completed']==10 and s['llm_completed']==10 and expected and all(old['returncodes'][k]==0 for k in ['a','b','c']))
record={**old,'formal_runs_completed':complete,'expected_random_driver_directory_conflict':expected,'all_20_summaries_present':s['completed_runs']==20,'original_execution_path':str(OUT/'execution.json'),'original_formal_runs_completed_flag':old['formal_runs_completed'],'original_stop_at_random_5_as_authorized':expected,'execution_change_plan':sp,'random_split_lane_execution':lane,'random_split_supervision_seconds':time.monotonic()-started,'finished_at_utc':utc(),'sources_unchanged':all(sha(REPO/n)==h for n,h in plan['source_sha256'].items()),'table_unchanged':sha(TABLE)==plan['table_sha256'],'prior_A_B_budgets_unchanged':all(sha(Path(p))==v['sha256'] for p,v in plan['prior_A_B_budget_files'].items()),'stage_C_budgets':s['budgets'],'stage_C_usd':s['stage_C_usd'],'cumulative_usd':s['cumulative_usd']}
# Time since initial C launch, rather than since the added lane began.
record['seconds']=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(plan['started_at_utc'])).total_seconds()
write(OUT/'execution_random_split.json',record)
if not complete:progress('failed');sys.exit(1)
postenv=dict(os.environ);postenv['PYTHONPATH']='/tmp/recap_freeze_events_deps'
post=read(OUT/'post_execution.json')
if post is None:
 commands_post=[('summary',[sys.executable,str(REPO/'experiments/limitup_loop/summarize.py'),str(OUT),'R2']),('headroom',[sys.executable,str(REPO/'experiments/limitup_loop/headroom.py'),str(TABLE),str(OUT/'loop_cache')])];items=[]
 for label,command in commands_post:
  at=utc();timer=time.monotonic();r=subprocess.run(command,cwd=REPO,env=postenv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  (OUT/(label+'_output.md')).write_text('# '+label+' 完整输出\n\n```text\n'+r.stdout+'\n```\n')
  items.append({'label':label,'command':command,'returncode':r.returncode,'started_at_utc':at,'seconds':time.monotonic()-timer})
  if r.returncode:break
 post={'commands':items,'finished_at_utc':utc()};write(OUT/'post_execution.json',post)
if len(post['commands'])!=2 or any(r['returncode'] for r in post['commands']):progress('post_run_failed');sys.exit(1)
with (OUT/'report_random_split_log.md').open('x') as f:
 f.write('# 随机并发执行后只读审计与报告\n\n```text\n');f.flush()
 r=subprocess.run([sys.executable,'/tmp/report_stage_C_random_split_001.py'],cwd=REPO,env=postenv,stdout=f,stderr=subprocess.STDOUT)
 f.write('\nReturncode '+str(r.returncode)+'\n```\n');f.flush()
write(OUT/'report_status.json',{'returncode':r.returncode,'at_utc':utc()})
state='completed' if r.returncode==0 else 'report_failed';progress(state)
# Original supervisor has now finished writing; publish the overall reconciled status as the default.
write(OUT/'status.json',read(OUT/'status_random_split.json'))
(OUT/'PROGRESS.md').write_text((OUT/'PROGRESS_RANDOM_PARALLEL.md').read_text())
print('Stage C split-random supervision finished; registered summaries/headroom and results are in Markdown.',flush=True)
