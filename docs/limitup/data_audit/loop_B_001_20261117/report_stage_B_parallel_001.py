from pathlib import Path
import gzip,hashlib,json,math,shutil,statistics,sys
from types import SimpleNamespace
BASE=Path('/workspace/public/paper3/limitup_pilot');OUT=BASE/'loop_B_001';REPO=Path('/tmp/recap_stage_B_lanes_8b1cd9c')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
legacy=read(OUT/'execution.json');parallel=read(OUT/'execution_parallel.json');plan=read(OUT/'run_plan.json');status=read(OUT/'status_parallel.json')
assert status['state']=='completed' and status['completed_runs']==20
assert parallel['expected_original_driver_directory_conflict'] and all(v==0 for v in parallel['lane_returncodes'].values())
assert all(parallel[k] for k in ['source_llm_unchanged','source_random_unchanged','table_unchanged','stage_A_budget_unchanged'])
import datetime
elapsed=(datetime.datetime.fromisoformat(parallel['finished_at_utc'])-datetime.datetime.fromisoformat(plan['started_at_utc'])).total_seconds()
x={**legacy,'returncode':0,'source_commit':parallel['source_commit_random']+' (random) / '+parallel['source_commit_llm']+' (llm)','seconds':elapsed,'sources_unchanged':True,'table_unchanged':True,'stage_A_budget_unchanged':True}
sys.path.insert(0,str(REPO/'experiments/limitup_loop'));import core,proposer,dsl
import pyarrow.parquet as pq
alpha=[c for c in pq.read_schema(plan['table']).names if c.startswith('a_') and not c.startswith('a_prev_')]
bench=SimpleNamespace(inputs=core.RAW+alpha,base=alpha,root='R1')
results={};audits=[];all_timings=[];api_usd=0;api_calls=0;run_table=[]
for prop in ['random','llm']:
 runs=[];acc={r:{'proposals':0,'accepted':0} for r in core.RULES}
 for i in range(10):
  name=f'loop_R1_{prop}_{i}';root=OUT/name;s=read(root/'summary.json');runs.append(s)
  records=[json.loads(v) for v in (root/'ledger.jsonl').read_text().splitlines()]
  start=[r for r in records if r['type']=='start'];assert len(start)==1
  args=start[0]['args'];assert args['root']=='R1' and args['proposer']==prop and args['run_id']==i
  assert args['rounds']==6 and args['per_round']==8 and args['n_jobs']==(32 if prop=='random' else 24) and not args['no_promotion'] and not args['smoke']
  assert args['table']==plan['table'] and args['cache']==str(OUT/'loop_cache')
  if prop=='llm':assert args['model']=='claude-opus-5-5' and args['price_in']==4 and args['price_out']==20 and args['budget']==60 and args['budget_file']==str(OUT/('loop_budget_lane_%d.json'%(0 if i<=3 else (4 if i<=6 else 7))))
  calls=[r for r in records if r['type']=='call'];proposals=[r for r in records if r['type']=='proposal'];heads=[r for r in records if r['type']=='head_test']
  assert len(calls)==6 and s['rounds']==6 and s['run_id']==i and s['root']=='R1'
  assert s['returned']==len(proposals)==sum(c['returned'] for c in calls)
  assert s['valid']==sum(p['reject'] is None for p in proposals)
  assert len(heads)<=6 and len({h['round'] for h in heads})==len(heads)
  for p in proposals:
   if p['reject'] is None:
    assert set(p['accept'])==set(core.RULES)
    expected=core.verdicts(p['promo'],s['sigma0']);assert p['accept']==expected
    for rule,ok in p['accept'].items():acc[rule]['proposals']+=1;acc[rule]['accepted']+=int(ok)
  # Reconstruct every official prompt from search-only history; never generate a new proposal or fit.
  history=[];head=[]
  for k,c in enumerate(calls,1):
   assert c['round']==k
   if prop=='llm':
    request=read(OUT/'audit_parallel'/name/('api_request_body_%03d.json'%k));reply=read(OUT/'audit_parallel'/name/('api_response_%03d.json'%k))
    assert request['system']==proposer.SYSTEM and request['model']=='claude-opus-5-5' and request['max_tokens']==4000
    assert request['messages']==[{'role':'user','content':proposer.user_message(bench,head,history,8)}]
    use=reply['usage'];usd=(use.get('input_tokens',0)*4+use.get('output_tokens',0)*20)/1e6
    assert math.isclose(usd,c['meta']['usd'],rel_tol=1e-12,abs_tol=1e-12)
    assert reply['model'].startswith('claude-opus-5-5')
    api_usd+=usd;api_calls+=1
   round_props=[p for p in proposals if p['round']==k]
   history.extend({key:p[key] for key in ['round','features','reject','keys','search','adopted'] if key in p} for p in round_props)
   chosen=[p for p in round_props if p.get('adopted')];assert len(chosen)<=1
   if chosen:head=head+[f['expr'] for f in chosen[0]['features']]
  assert head==s['head']
  timings=[json.loads(v) for v in (OUT/('audit' if prop=='random' else 'audit_parallel')/name/'runtime_timings.jsonl').read_text().splitlines()]
  all_timings.extend(timings)
  assert all(set(t['years'])<=set([2023,2024,2025]) for t in timings if t['type']=='losses_start')
  run_table.append({'name':name,'proposer':prop,'run_id':i,'returned':s['returned'],'valid':s['valid'],'seconds':s['seconds'],'usd':s['spend_usd'],'F_moved':bool(s['deployed']['F']['features']),'F_gain':s['deployed']['F']['promo_gain_over_root']})
  audits.append({'run':name,'passed':True,'prompt_reconstructed_from_search_only':prop=='llm','calls':len(calls),'valid':s['valid']})
 results[prop]={'runs':len(runs),'spend_usd':sum(s['spend_usd'] for s in runs),'returned':sum(s['returned'] for s in runs),'valid':sum(s['valid'] for s in runs),'sigma0':sorted({s['sigma0'] for s in runs}),'per_proposal':acc,'deployed':{rule:{'runs_moved':sum(bool(s['deployed'][rule]['features']) for s in runs),'promo_gain_over_root':[s['deployed'][rule]['promo_gain_over_root'] for s in runs]} for rule in core.RULES}}
lane_budgets={str(k):read(OUT/f'loop_budget_lane_{k}.json') for k in [0,4,7]}
assert all(b['usd']<=60 for b in lane_budgets.values())
assert [lane_budgets[str(k)]['calls'] for k in [0,4,7]]==[24,18,18]
attempt=OUT/'audit/loop_R1_llm_0/runtime_timings.jsonl'
if attempt.exists():
 attempt_rows=[json.loads(v) for v in attempt.read_text().splitlines()]
 assert not any(v['type'] in ['api_start','api_response','fit_group_start'] for v in attempt_rows)
legacy_budget=read(OUT/'loop_budget.json') if (OUT/'loop_budget.json').exists() else {'usd':0,'calls':0}
assert legacy_budget['usd']==0 and legacy_budget['calls']==0
budget={k:sum(b[k] for b in lane_budgets.values()) for k in ['usd','calls','in','out']}
(OUT/'budget_total.json').write_text(json.dumps({'stage_B':budget,'lanes':lane_budgets,'stage_A_usd':plan['stage_A_usd'],'combined_usd':budget['usd']+plan['stage_A_usd']},indent=2)+'\n')
assert budget['calls']==api_calls==60
assert math.isclose(budget['usd'],api_usd,rel_tol=1e-12) and budget['usd']+plan['stage_A_usd']<=200
# Verify the frozen summarizer printed the same aggregates.
text=(OUT/'summary_output.md').read_text();raw=text.split('```text\n',1)[1].rsplit('\n```',1)[0]
summary,_=json.JSONDecoder().raw_decode(raw);assert summary==results
n=results['llm']['deployed']['F']['runs_moved'];verdict='通过' if n>=6 else ('不通过' if n<=2 else '讨论，不追加运行')
times=[t['seconds'] for t in all_timings if t['type']=='fit_group_end']
a={'passed':True,'gate_3_verdict':verdict,'R1_llm_F_runs_moved':n,'random_F_runs_moved':results['random']['deployed']['F']['runs_moved'],'API_calls':api_calls,'stage_B_usd':budget['usd'],'stage_A_plus_B_usd':budget['usd']+plan['stage_A_usd'],'all_60_prompts_exact_search_only_reconstruction':True,'frozen_summary_matches_audit':True,'fit_groups':len(times),'fit_group_seconds_mean':statistics.mean(times),'stage_A_excluded_from_gate':True,'stage_C_started':False,'concurrent_execution_authorized_by_user':True,'source_versions':{'random':parallel['source_commit_random'],'llm':parallel['source_commit_llm']},'expected_original_driver_exit_not_experiment_failure':True,'lane_budgets':lane_budgets,'known_improvement_space_R2_reference':'Not computed by the frozen stage driver; this audit adds no fits.'}
(OUT/'audit_summary.json').write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n');(OUT/'summary.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
lines=[];add=lines.append
add('# 闭环阶段 B：R1 正对照正式结果');add('')
add(f"**第 3 关：{verdict}。** 10 次语言模型运行中，主规则 F 的部署头在 **{n}/10** 次离开根模型。按冻结规则，至少 6 次通过，至多 2 次不通过，其余讨论且不追加运行。阶段 A 未计入。");add('')
add(f"随机提议者同一指标为 **{a['random_F_runs_moved']}/10**。语言模型与随机对照必须一起阅读；主规则通过本身不证明语言模型优于随机搜索，也不证明在 2026 年封存期有效。本次未启动阶段 C 或读取 2026 年市场数据。");add('')
add('## 规模、费用和运行');add('')
add(f"冻结源提交 `{x['source_commit']}`。随机对照沿用原 run_stage.sh；用户在其完成 8 次、正在第 9 次时授权 8b1cd9c，将语言模型编号 0–3、4–6、7–9 分为三条并发队列。每次仍为 6 轮 × 8 个提议；随机 n_jobs=32，语言模型沿用新队列脚本默认 n_jobs=24，单次拟合均为单线程。无追加提议、种子、运行或调参。全阶段耗时 {x['seconds']/3600:.3f} 小时。");add('')
add(f"官方 claude-opus-5-5 调用 {api_calls} 次；输入 $4/百万 token、输出 $20/百万 token，与冻结命令及阶段 A 官方定价存档一致。阶段 B 费用 **${budget['usd']:.6f}**，加阶段 A 为 **${a['stage_A_plus_B_usd']:.6f} / $200**。阶段 B 用 loop_budget_lane_0/4/7.json 三份账本，每条上限 $60，合计上限 $180，加阶段 A 仍低于 $200；原顺序账本未产生调用。阶段 A 账本保持原样，费用取三个队列账本之和并与 60 次响应及各次 summary 对账。密钥仅在内存和进程环境中使用，未写入报告。");add('')
add('| 提议者 | 运行数 | 返回提议 | 有效提议 | 费用 USD | sigma0 |')
add('| --- | ---: | ---: | ---: | ---: | --- |')
for prop,r in results.items():add(f"| {prop} | {r['runs']} | {r['returned']} | {r['valid']} | {r['spend_usd']:.6f} | {r['sigma0']} |")
add('');add('## 执行偏离记录');add('')
add('并发是在阶段 B 已开始后、语言模型任何正式调用之前由用户明确批准的执行修订。保存原 808561d 随机源码与 8b1cd9c 语言模型源码哈希；新 core 只把 np.save 改为临时文件写完后 os.replace，统计、特征、种子和验收规则不变。没有改动或重跑已完成的随机对照。');add('')
add('原顺序驱动在随机 10 次全部完成后尝试创建 loop_R1_llm_0，因三队列已创建该目录而 FileExistsError 退出，这是用户事先说明的预期退出。原 execution.json 及终端保持该非零退出记录；总体完成根据 20 份完整 summary 和三队列均为退出码 0 判断，另存 execution_parallel.json，不把预期的驱动目录冲突写成实验失败，也不隐藏原记录。');add('')
add(f"从并发启动到结束耗时 {parallel['seconds_since_parallel_launch']/60:.3f} 分钟；含此前随机运行的总墙钟时间为 {x['seconds']/3600:.3f} 小时。原顺序版只读报告守护进程被替换，不涉及终止模型或随机队列。");add('')
add('## 四条验收规则');add('')
add('| 提议者 | 规则 | 逐提议接受数 / 有效数 | 部署头前移运行数 / 10 | 晋级窗相对根增益：均值 | 最小 | 最大 |')
add('| --- | --- | ---: | ---: | ---: | ---: | ---: |')
for prop,r in results.items():
 for rule in core.RULES:
  p=r['per_proposal'][rule];d=r['deployed'][rule];v=d['promo_gain_over_root'];add(f"| {prop} | {rule} | {p['accepted']}/{p['proposals']} | {d['runs_moved']}/10 | {statistics.mean(v):+.8f} | {min(v):+.8f} | {max(v):+.8f} |")
add('');add('晋级窗上的部署头增益已被验收过程使用，不能作为独立封存期效果；四规则共享同一提议流。未重新拟合 R2 根模型来估计已知可提升空间，因为冻结驱动没有产出该参照；此处不以额外拟合补齐。');add('')
add('## 逐次运行');add('')
add('| 运行 | 返回 | 有效 | 主规则部署头前移 | 主规则晋级增益 | 耗时秒 | USD |')
add('| --- | ---: | ---: | --- | ---: | ---: | ---: |')
for r in run_table:add(f"| {r['name']} | {r['returned']} | {r['valid']} | {'是' if r['F_moved'] else '否'} | {r['F_gain']:+.8f} | {r['seconds']:.3f} | {r['usd']:.6f} |")
add('');add('## 结果审计与边界');add('')
add('- 源文件、冻结表和阶段 A 账本前后哈希不变；冻结表 SHA256 为 `'+plan['table_sha256']+'`。')
add('- 全部 60 个官方请求的正文已从该次运行的搜索窗反馈逐字重建，与实际发送正文一致；晋级窗统计未进入给提议者的 history。存档不含请求头或密钥。')
add('- 每个有效提议的四规则接受值按冻结 verdicts 复算；20 个 summary 与原 summarize.py 输出逐项一致。审计不拟合模型、不重新调用提议者。')
add('- 缓存保存逐事件、五种子平均对数损失，不保存每种子原始概率；这沿用冻结代码，不能将它描述为完整逐种子预测存档。')
add('- 输入文件本身包含 2024–2025 年，阶段 B 正式使用晋级窗。隔离是反馈层面，非文件或内存层面；没有读取 2026 年市场数据。')
add(f"- 共记录 {len(times)} 个实际拟合组，平均墙钟耗时 {statistics.mean(times):.3f} 秒。共享缓存会复用相同模型与种子，不把缓存命中当成重新拟合。")
add(f'- 本容器：`{OUT}`；用户容器：`/data/paper3/limitup_pilot/loop_B_001/`。')
add('');add('## summarize.py 完整输出');add('');add('```text');add(raw.rstrip());add('```');add('')
report='\n'.join(lines);(OUT/'REPORT.md').write_text(report)
target=REPO/'docs/limitup/LOOP_B_001_REPORT_20261117.md';assert not target.exists();target.write_text(report)
dest=REPO/'docs/limitup/data_audit/loop_B_001_20261117';dest.mkdir()
for n in ['REPORT.md','run_plan.json','parallel_run_plan.json','execution.json','execution_parallel.json','status.json','status_parallel.json','summary.json','audit_summary.json','summary_output.md','TERMINAL.md','budget_total.json','loop_budget_lane_0.json','loop_budget_lane_4.json','loop_budget_lane_7.json','parallel_preflight_tests.md','EXECUTION_DEVIATION_8b1cd9c.md','lane_a_TERMINAL.md','lane_b_TERMINAL.md','lane_c_TERMINAL.md']:
 shutil.copy2(OUT/n,dest/n)
for p in OUT.glob('loop_R1_*'):
 d=dest/p.name;d.mkdir()
 for n in ['summary.json','ledger.jsonl']:shutil.copy2(p/n,d/n)
# Raw loss caches remain on shared disk, with a content manifest in Git.
cache={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted((OUT/'loop_cache').glob('*.npy'))}
(OUT/'cache_sha256.json.gz').write_bytes(gzip.compress((json.dumps(cache,indent=2)+'\n').encode(),mtime=0));shutil.copy2(OUT/'cache_sha256.json.gz',dest/'cache_sha256.json.gz')
shutil.copytree(OUT/'audit',dest/'audit')
shutil.copytree(OUT/'audit_parallel',dest/'audit_parallel')
for n in ['run_stage_B_001.py','report_stage_B_001.py','run_stage_B_parallel_001.py','report_stage_B_parallel_001.py']:shutil.copy2(Path('/tmp')/n,dest/n)
shutil.copy2('/tmp/recap_stage_B_runtime_001/sitecustomize.py',dest/'runtime_sitecustomize.py')
shutil.copy2('/tmp/recap_stage_B_parallel_runtime_001/sitecustomize.py',dest/'parallel_runtime_sitecustomize.py')
# Check private values in memory; never print them or serialize the credential document.
secrets=read(Path('/tmp/recap_anthropic_credentials.json'))
for p in dest.rglob('*'):
 if p.is_file():
  data=p.read_bytes()
  assert all(not val or str(val).encode() not in data for key,val in secrets.items() if key in ['api_key']), 'Secret in archive'
manifest={str(p.relative_to(dest)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(dest.rglob('*')) if p.is_file()}
(dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Stage B audit/report complete; no stage C run started.')
