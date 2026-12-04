from pathlib import Path
from types import SimpleNamespace
import gzip,hashlib,json,math,shutil,statistics,sys
import pyarrow.parquet as pq
BASE=Path('/workspace/public/paper3/limitup_pilot');OUT=BASE/'loop_C_001';REPO=Path('/tmp/recap_stage_C_6eabeca')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_text())
x=read(OUT/'execution_random_split.json');plan=read(OUT/'run_plan.json');post=read(OUT/'post_execution.json')
assert x['formal_runs_completed'] and x['all_20_summaries_present'] and x['expected_random_driver_directory_conflict']
assert all(x[k] for k in ['sources_unchanged','table_unchanged','prior_A_B_budgets_unchanged'])
assert all(sha(REPO/n)==h for n,h in plan['source_sha256'].items())
assert len(post['commands'])==2 and all(c['returncode']==0 for c in post['commands'])
assert [c['label'] for c in post['commands']]==['summary','headroom']
sys.path.insert(0,str(REPO/'experiments/limitup_loop'));import core,proposer
alpha=[n for n in pq.read_schema(plan['table']).names if n.startswith('a_') and not n.startswith('a_prev_')]
bench=SimpleNamespace(root='R2',inputs=core.RAW+core.ENGINEERED+alpha,base=core.HOLD_BASE+alpha)
assert len(alpha)==158 and len(bench.base)==177
results={};run_table=[];api_calls=0;api_usd=0;times=[];rejected={}
for prop in ['random','llm']:
 runs=[];acc={r:{'proposals':0,'accepted':0} for r in core.RULES}
 for i in range(10):
  name=f'loop_R2_{prop}_{i}';d=OUT/name;s=read(d/'summary.json');runs.append(s)
  ledger=[json.loads(l) for l in (d/'ledger.jsonl').read_text().splitlines()]
  start=[r for r in ledger if r['type']=='start'];assert len(start)==1
  args=start[0]['args'];assert args['root']=='R2' and args['proposer']==prop and args['run_id']==i
  assert args['rounds']==6 and args['per_round']==8 and args['n_jobs']==((32 if i<5 else 16) if prop=='random' else 24)
  assert not args['no_promotion'] and not args['smoke'] and args['table']==plan['table'] and args['cache']==str(OUT/'loop_cache')
  assert start[0]['base_features']==177 and start[0]['inputs']==len(bench.inputs)
  if prop=='llm':
   assert args['model']=='claude-opus-5-5' and args['price_in']==4 and args['price_out']==20 and args['budget']==60
   lane=0 if i<=3 else (4 if i<=6 else 7);assert args['budget_file']==str(OUT/f'loop_budget_lane_{lane}.json')
  calls=[r for r in ledger if r['type']=='call'];props=[r for r in ledger if r['type']=='proposal'];heads=[r for r in ledger if r['type']=='head_test']
  assert len(calls)==6 and s['rounds']==6 and s['root']=='R2' and s['proposer']==prop and s['run_id']==i
  assert s['returned']==len(props)==sum(c['returned'] for c in calls)
  assert s['valid']==sum(p['reject'] is None for p in props)
  assert len(heads)<=6 and len({h['round'] for h in heads})==len(heads)
  for p in props:
   if p['reject'] is None:
    assert p['accept']==core.verdicts(p['promo'],s['sigma0'])
    for rule,ok in p['accept'].items():acc[rule]['proposals']+=1;acc[rule]['accepted']+=int(ok)
  history=[];head=[]
  for k,c in enumerate(calls,1):
   assert c['round']==k
   if prop=='llm':
    request=read(OUT/'audit_parallel'/name/f'api_request_body_{k:03d}.json');reply=read(OUT/'audit_parallel'/name/f'api_response_{k:03d}.json')
    assert request['model']=='claude-opus-5-5' and request['system']==proposer.SYSTEM and request['max_tokens']==4000
    assert request['messages']==[{'role':'user','content':proposer.user_message(bench,head,history,8)}]
    assert reply['model'].startswith('claude-opus-5-5')
    use=reply['usage'];usd=(use.get('input_tokens',0)*4+use.get('output_tokens',0)*20)/1e6
    assert math.isclose(usd,c['meta']['usd'],rel_tol=1e-12,abs_tol=1e-12);api_usd+=usd;api_calls+=1
   ps=[p for p in props if p['round']==k]
   history.extend({key:p[key] for key in ['round','features','reject','keys','search','adopted'] if key in p} for p in ps)
   chosen=[p for p in ps if p.get('adopted')];assert len(chosen)<=1
   if chosen:head=head+[f['expr'] for f in chosen[0]['features']]
  assert head==s['head']
  deployed={rule:[] for rule in core.RULES};moves={rule:[] for rule in core.RULES}
  for h in heads:
   for rule,test in h['tests'].items():
    assert test['against']==deployed[rule]
    if test['accepted']:deployed[rule]=list(h['head']);moves[rule].append(h['round'])
  for rule in core.RULES:assert s['deployed'][rule]['features']==deployed[rule]
  audit=OUT/(('audit' if i<5 else 'audit_random_split') if prop=='random' else 'audit_parallel')/name/'runtime_timings.jsonl'
  logs=[json.loads(v) for v in audit.read_text().splitlines()]
  assert all(set(v['years'])<=set([2023,2024,2025]) for v in logs if v['type']=='losses_start')
  assert not any(v['type']=='api_error' for v in logs)
  times.extend(v['seconds'] for v in logs if v['type']=='fit_group_end')
  run_table.append({'name':name,'proposer':prop,'run_id':i,'returned':s['returned'],'valid':s['valid'],'seconds':s['seconds'],'usd':s['spend_usd'],'F_moved':bool(s['deployed']['F']['features']),'F_move_rounds':moves['F'],'F_gain':s['deployed']['F']['promo_gain_over_root']})
  rejected[name]=s['rejected']
 results[prop]={'runs':len(runs),'spend_usd':sum(s['spend_usd'] for s in runs),'returned':sum(s['returned'] for s in runs),'valid':sum(s['valid'] for s in runs),'sigma0':sorted({s['sigma0'] for s in runs}),'per_proposal':acc,'deployed':{rule:{'runs_moved':sum(bool(s['deployed'][rule]['features']) for s in runs),'promo_gain_over_root':[s['deployed'][rule]['promo_gain_over_root'] for s in runs]} for rule in core.RULES}}
lanes={str(k):read(OUT/f'loop_budget_lane_{k}.json') for k in [0,4,7]}
assert [lanes[str(k)]['calls'] for k in [0,4,7]]==[24,18,18] and all(v['usd']<=60 for v in lanes.values())
budget={k:sum(v[k] for v in lanes.values()) for k in ['usd','calls','in','out']}
assert budget['calls']==api_calls==60 and math.isclose(budget['usd'],api_usd,rel_tol=1e-12)
assert math.isclose(results['llm']['spend_usd'],api_usd,rel_tol=1e-12)
assert budget['usd']+plan['prior_A_B_usd']<=200
legacy_budget=read(OUT/'loop_budget.json') if (OUT/'loop_budget.json').exists() else {'usd':0,'calls':0}
assert legacy_budget['usd']==0 and legacy_budget['calls']==0
attempt=OUT/'audit/loop_R2_random_5/runtime_timings.jsonl'
if attempt.exists():assert not any(v['type'] in ['api_start','api_response','fit_group_start'] for v in [json.loads(l) for l in attempt.read_text().splitlines()])
def md_output(name):
 text=(OUT/name).read_text();return text.split('```text\n',1)[1].rsplit('\n```',1)[0]
raw_summary=md_output('summary_output.md');summ,_=json.JSONDecoder().raw_decode(raw_summary[raw_summary.find('{'):]);assert summ==results
raw_headroom=md_output('headroom_output.md');headroom,_=json.JSONDecoder().raw_decode(raw_headroom[raw_headroom.find('{'):]);assert set(headroom)=={'search','promo'}
assert all(math.isfinite(v[k]) for v in headroom.values() for k in ['mean','se','z','lower95'])
B=read(BASE/'loop_B_001/summary.json');gap=headroom['promo']['mean'];fractions={}
for prop in ['llm','random']:
 gains=B[prop]['deployed']['F']['promo_gain_over_root'];ratios=[g/gap for g in gains] if gap>0 else None
 positive=[g for g in gains if g>0]
 fractions[prop]={'all_10_gains':gains,'all_10_fractions':ratios,'mean_all_10_fraction':statistics.mean(ratios) if ratios is not None else None,'mean_moved_only_fraction':statistics.mean(positive)/gap if positive and gap>0 else None}
write=lambda p,d:p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
a={'passed':True,'stage':'C','root':'R2','reading':'Descriptive; no directional hypothesis and no stage B gate imposed','llm_F_runs_moved':results['llm']['deployed']['F']['runs_moved'],'random_F_runs_moved':results['random']['deployed']['F']['runs_moved'],'llm_F_multiple_deploy_moves_runs':sum(len(v['F_move_rounds'])>=2 for v in run_table if v['proposer']=='llm'),'API_calls':api_calls,'stage_C_usd':budget['usd'],'prior_A_B_usd':plan['prior_A_B_usd'],'cumulative_usd':budget['usd']+plan['prior_A_B_usd'],'all_60_prompts_exact_search_only_reconstruction':True,'frozen_summary_matches_audit':True,'fit_groups_observed_in_loop':len(times),'fit_group_seconds_mean':statistics.mean(times) if times else None,'headroom':headroom,'R1_recovery_fractions':fractions,'no_extra_proposals_or_runs':True,'no_2026_market_data_read':True,'expected_random_driver_exit_no_extra_call_or_fit':True,'random_split_authorized':True,'random_lane_jobs':{'runs_0_to_4':32,'runs_5_to_9':16},'maximum_scheduled_fit_jobs':120,'promotion_window_scoring_complete_after_registered_headroom':True}
write(OUT/'audit_summary.json',a);write(OUT/'summary.json',results);write(OUT/'headroom.json',headroom)
write(OUT/'budget_total.json',{'stage_C':budget,'lanes':lanes,'prior_A_B_usd':plan['prior_A_B_usd'],'cumulative_usd':a['cumulative_usd']})
write(OUT/'promotion_evaluation_closed.json',{'stage':'C','registered_proposal_runs_complete':True,'registered_headroom_complete':True,'further_promotion_scoring_authorized':False,'2026_evaluation_requires_new_registration':True})
lines=[];add=lines.append
add('# 闭环阶段 C：R2 完整人工基线上的正式结果');add('')
add(f"阶段 C 已完成。主规则 F 的部署头在语言模型 **{a['llm_F_runs_moved']}/10** 次、随机对照 **{a['random_F_runs_moved']}/10** 次离开根模型。按冻结方案这里只报告，不设方向性假设，不把阶段 B 的 6/10 门槛用作阶段 C 的通过/失败判定。");add('')
add(f"语言模型中有 {a['llm_F_multiple_deploy_moves_runs']} 次运行发生至少两次主规则部署头更新。各次接受的轮次在下表列出；一个提议含多条特征仍只算一次编辑，不能把特征数当作递归步数。");add('')
add('晋级窗增益参与了验收，属于开发期结果，不能替代封存期效果；语言模型与随机的比较同样需要封存期确认。本次不读 2026 年行情，不执行提议模型知识探测或未登记的封存评价。');add('')
add('## 冻结执行和费用');add('')
add(f"源码提交 `{plan['source_commit']}`；冻结表 SHA256 `{plan['table_sha256']}`。R2 根模型 177 列，提议者可读 {len(bench.inputs)} 列；20 次运行各 6 轮 × 8 个提议，五种子与四验收规则保持冻结。原随机 0–4 的拟合调度 n_jobs=32，新增随机 5–9 队列 n_jobs=16，三条语言模型队列各 n_jobs=24，合计调度上限 120/128，每次拟合均固定单线程。正式运行墙钟 {x['seconds']/3600:.3f} 小时；后续汇总与 headroom 的耗时另记 post_execution.json。");add('')
add(f"官方 claude-opus-5-5 调用 60 次，输入 $4/百万 token、输出 $20/百万 token。阶段 C 费用 **${budget['usd']:.6f}**；A+B 已花 ${plan['prior_A_B_usd']:.6f}，累计 **${a['cumulative_usd']:.6f} / $200**。三个独立账本各上限 $60，事先最大累计 ${plan['maximum_cumulative_usd']:.6f}。账本、逐次 summary 和所有响应用量已对账。密钥和请求头不入归档。");add('')
add('随机对照进一步并发经过用户明确授权：保留原随机 0–4，在尚无 5–9 目录时新增 5–9 队列（n_jobs=16），未停止或重跑任何已有模型。原 run_stage.sh 在完成 0–4 后尝试创建已被新增队列创建的 loop_R2_random_5，以 FileExistsError 退出，是拆分后的预期交接点。原 execution.json 只识别此前语言模型编号 0 的冲突，因此保留其 formal_runs_completed=false 原记录；execution_random_split.json 根据明确的随机编号 5 冲突、20 份完整 summary、三条语言模型队列及新增随机队列的正常退出复核总体完成，不将旧监督器的判断直接当作实验失败。该目录冲突尝试没有任何额外 API 调用或拟合。');add('')
add('| 提议者 | 运行 | 返回提议 | 有效提议 | USD | sigma0 |');add('| --- | ---: | ---: | ---: | ---: | --- |')
for prop,r in results.items():add(f"| {prop} | {r['runs']} | {r['returned']} | {r['valid']} | {r['spend_usd']:.6f} | {r['sigma0']} |")
add('');add('## 四条验收规则');add('')
add('| 提议者 | 规则 | 逐提议接受 / 有效数 | 部署头前移运行数 | 晋级窗相对根增益均值 | 最小 | 最大 |');add('| --- | --- | ---: | ---: | ---: | ---: | ---: |')
for prop,r in results.items():
 for rule in core.RULES:
  p=r['per_proposal'][rule];d=r['deployed'][rule];g=d['promo_gain_over_root'];add(f"| {prop} | {rule} | {p['accepted']}/{p['proposals']} | {d['runs_moved']}/10 | {statistics.mean(g):+.8f} | {min(g):+.8f} | {max(g):+.8f} |")
add('');add('## 各次运行与主规则部署更新轮次');add('')
add('| 运行 | 返回 | 有效 | 主规则更新轮次 | 主规则晋级窗增益 | 秒 | USD |');add('| --- | ---: | ---: | --- | ---: | ---: | ---: |')
for r in run_table:add(f"| {r['name']} | {r['returned']} | {r['valid']} | {r['F_move_rounds']} | {r['F_gain']:+.8f} | {r['seconds']:.3f} | {r['usd']:.6f} |")
add('');add('## R1 已知可提升空间与找回比例');add('')
add('按指定 headroom.py 计算 R2 根模型相对 R1 根模型的平均对数损失降低。它只作参照，不是新的提议，也不用于改变验收或增加运行。');add('')
add('| 窗口 | 增益 | SE | z | 单侧 95% 下界 |');add('| --- | ---: | ---: | ---: | ---: |')
for w,v in headroom.items():add(f"| {w} | {v['mean']:+.9f} | {v['se']:.9f} | {v['z']:+.6f} | {v['lower95']:+.9f} |")
add('');add('找回比例 = 阶段 B 主规则部署头相对 R1 根的晋级窗增益 / 上表晋级窗已知空间。总体均值包括未前移的运行（其增益为 0），另列只在前移运行中的均值。参照非正时不计算比例；该比值不截断到 0–1，也不解释成封存期表现。');add('')
add('| 提议者 | 全部 10 次均值比例 | 仅前移运行均值比例 |');add('| --- | ---: | ---: |')
for prop,v in fractions.items():
 f1='不计算' if v['mean_all_10_fraction'] is None else f"{v['mean_all_10_fraction']:.4%}"
 f2='不计算' if v['mean_moved_only_fraction'] is None else f"{v['mean_moved_only_fraction']:.4%}"
 add(f'| {prop} | {f1} | {f2} |')
add('');add('## 审计与适用边界');add('')
add('- 60 个实际请求正文均可从各次搜索窗 history 逐字重建，未包含晋级窗反馈；有效提议的四规则接受值和部署头更新均已只读复核。审计不重新拟合或调用提议模型。')
add('- 原 summarize.py 输出已逐项核对；其最后一行沿用 Gate 3 reading 字样，本阶段不据该行作通过/失败判定。')
add('- 所有源码、冻结表及 A/B 账本运行前后未变。模型缓存保存在共享磁盘，Git 只归档缓存 SHA256；缓存保存五种子平均的逐事件损失，不能称为完整逐种子概率存档。')
add('- C 的正式提议运行与已登记 headroom 结束后，晋级窗评分收口；此后仅整理已保存输出，不追加评分、运行或策略选择。2026 年行情继续封存，知识探测及封存评价等待另行登记。')
add(f'- 本容器输出：`{OUT}`；用户容器：`/data/paper3/limitup_pilot/loop_C_001/`。')
add('');add('## summarize.py 完整输出');add('');add('```text');add(raw_summary.rstrip());add('```');add('')
add('## headroom.py 完整输出');add('');add('```text');add(raw_headroom.rstrip());add('```');add('')
report='\n'.join(lines);(OUT/'REPORT.md').write_text(report)
target=REPO/'docs/limitup/LOOP_C_001_REPORT_20261117.md';assert not target.exists();target.write_text(report)
dest=REPO/'docs/limitup/data_audit/loop_C_001_20261117';dest.mkdir(exist_ok=False)
for n in ['REPORT.md','run_plan.json','execution.json','execution_random_split.json','random_split_plan.json','random_split_lane_execution.json','EXECUTION_RANDOM_SPLIT.md','random_split_TERMINAL.md','post_execution.json','summary.json','headroom.json','audit_summary.json','budget_total.json','summary_output.md','headroom_output.md','random_TERMINAL.md','a_TERMINAL.md','b_TERMINAL.md','c_TERMINAL.md','promotion_evaluation_closed.json']:
 shutil.copy2(OUT/n,dest/n)
for k in [0,4,7]:shutil.copy2(OUT/f'loop_budget_lane_{k}.json',dest/f'loop_budget_lane_{k}.json')
for p in OUT.glob('loop_R2_*'):
 d=dest/p.name;d.mkdir()
 for n in ['summary.json','ledger.jsonl']:shutil.copy2(p/n,d/n)
shutil.copytree(OUT/'audit',dest/'audit');shutil.copytree(OUT/'audit_parallel',dest/'audit_parallel');shutil.copytree(OUT/'audit_random_split',dest/'audit_random_split')
cache={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted((OUT/'loop_cache').glob('*.npy'))}
(OUT/'cache_sha256.json.gz').write_bytes(gzip.compress((json.dumps(cache,indent=2)+'\n').encode(),mtime=0));shutil.copy2(OUT/'cache_sha256.json.gz',dest/'cache_sha256.json.gz')
for n in ['run_stage_C_001.py','report_stage_C_001.py','run_stage_C_random_split_001.py','report_stage_C_random_split_001.py']:shutil.copy2(Path('/tmp')/n,dest/n)
shutil.copy2('/tmp/recap_stage_C_runtime_001/sitecustomize.py',dest/'runtime_sitecustomize.py')
secret=read(Path('/tmp/recap_anthropic_credentials.json'))['api_key'].encode()
for p in dest.rglob('*'):
 if p.is_file():assert secret not in p.read_bytes(),'Secret in archive'
(dest/'README.md').write_text('# 阶段 C 完整执行证据\n\n总体完成以 audit_summary.json 和 execution_random_split.json 为准。execution.json 保留原四进程监督器仅识别语言模型编号 0 冲突的原始记录；随机拆分后预期冲突变为随机编号 5，已明确授权并单独复核，未覆盖或隐藏原记录。模型、种子、轮数及验收规则未变。原始行情和模型缓存留在共享磁盘，此处保留哈希。\n')
manifest={str(p.relative_to(dest)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(dest.rglob('*')) if p.is_file()}
(dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Stage C descriptive audit/report and requested headroom completed; no further evaluation started.')
