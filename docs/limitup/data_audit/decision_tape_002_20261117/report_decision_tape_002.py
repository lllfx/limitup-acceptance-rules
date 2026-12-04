from pathlib import Path
import gzip,hashlib,json,math,shutil
BASE=Path('/workspace/public/paper3/limitup_pilot');OUT=BASE/'decision_tape_002';INPUT=BASE/'decision_tape_inputs_002';REPO=Path('/tmp/recap_stage_B_808561d')
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
x=read(OUT/'execution.json');j=read(OUT/'decision_tape.json');old=read(BASE/'decision_tape_001/decision_tape.json');merge=read(INPUT/'merge_manifest.json')
assert x['returncode']==0 and x['same_frozen_sources_as_2023']
for k in ['sources_unchanged','merged_fills_unchanged','source_fills_unchanged','raw_selected_files_stat_unchanged']:assert x[k],k
assert j['primary']=='ms50_und0' and j['seeds']==[0,1,2,3,4] and j['quantile']==0.8 and j['cost']==0.002
assert len(j['results'])==4
by={(r['year'],r['score']):r for r in j['results']};assert set(by)=={(y,s) for y in [2024,2025] for s in ['payoff','p_seal']}
expected={f'ms{m}_und{u}' for m in [10,50,200,1000] for u in [0,1]}|{'optimistic','neutral','pessimistic'}
for r in by.values():
 assert r['task']=='seal' and r['events_with_tape_order']+r['events_without_tape_order']==r['events_daily_sample']
 for stat in ['sel','sel_winsor','pnl']:
  assert set(r[stat])==expected
  for v in r[stat].values():
   assert all(math.isfinite(v['level'][k]) for k in ['mean','se','z'])
   assert set(v['edits'])=={'seal_time','streak','size','price_history','market','alpha158'}
   assert all(math.isfinite(e[k]) for e in v['edits'].values() for k in ['mean','se','z'])
 assert all(0<=r['fill_rate'][s]<=1 and 0<=r['fill_rate_all_events'][s]<=1 for s in expected)
for y in [2024,2025]:
 for k in ['events_daily_sample','events_with_tape_order','events_without_tape_order','sealed_share_all','sealed_share_with_order','undetermined']:
  assert by[(y,'payoff')][k]==by[(y,'p_seal')][k]
primary=[r for r in old['results']+j['results'] if r['score']=='payoff'];primary.sort(key=lambda r:r['year'])
passed=[r['year'] for r in primary if r['sel']['ms50_und0']['level']['z']>=2 and r['sel']['ms50_und1']['level']['z']>=2]
verdict='可确认' if len(passed)>=2 else '不可确认'
a={'passed':True,'frozen_three_year_verdict':verdict,'years_both_scenarios_z_ge_2':passed,'three_year_primary':{str(r['year']):{s:r['sel'][s]['level'] for s in ['ms50_und0','ms50_und1']} for r in primary},'new_results_json_sha256':sha(OUT/'decision_tape.json'),'new_model_fits_by_this_audit':False,'full_precision_reading':True,'2024_scope':'可完整重建的子集；13.9068% 请求未保留，20241008 隔离 661/934','extra_rule_or_rerun':False}
(OUT/'audit_summary.json').write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n')
lines=[];add=lines.append
add('# 逐单成交决策实验 decision_tape_002：2024–2025 年正式结果');add('')
add(f'三年冻结判定：**{verdict}**。2023–2025 年中，{len(passed)} 年在 50 ms、未定两种处理下的主分数选择价值 z 均不小于 2；达标年份：{passed}。2023 年沿用已完成的正式结果，没有重新拟合。');add('')
add('| 年份 | 主分数 sel z：未定算未成交 | 主分数 sel z：未定算成交 | 双情景均 ≥ 2 |')
add('| --- | ---: | ---: | --- |')
for r in primary:add(f"| {r['year']} | {r['sel']['ms50_und0']['level']['z']:+.9f} | {r['sel']['ms50_und1']['level']['z']:+.9f} | {'是' if r['year'] in passed else '否'} |")
add('');add('判定只看预测收益分数 payoff、50 ms、选择价值 sel 的水平，不用特征组编辑 z、次分数或净盈利替代。未定全算成交/未成交是敏感性情景，不是选择价值的严格上下界。');add('')
add('## 适用范围与运行');add('')
add('2024 年请求股票日中 1,683/12,102 = 13.9068% 未保留，其中 2024-10-08 隔离 661/934 = 70.7709%。2025 年总未保留 690/9,889 = 6.9774%。缺失集中于特定行情，非随机；结论只适用于可完整重建且有首封订单、并进入日线测试样本的子集。');add('')
add(f"冻结提交 `{x['source_commit']}`；模型、特征、成本、种子和登记稿哈希均与 2023 年首次正式运行一致。本次只指定输入输出及 --test-years 2024,2025。耗时 {x['seconds']:.3f} 秒，退出码 0。合并文件共 {merge['rows']:,} 行、{merge['stock_days']:,} 个股票日，未增加剔除。运行前后输入与源文件校验均通过。");add('')
add('## 日线样本与带子订单的交集');add('')
add('| 年份 | 交易日 | 日线测试事件 | 有带子订单 | 无带子订单 | 全样本封板率 | 有订单封板率 | 主分数每种子下单数 |')
add('| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |')
for y in [2024,2025]:
 r=by[(y,'payoff')];add(f"| {y} | {r['test_days']} | {r['events_daily_sample']} | {r['events_with_tape_order']} | {r['events_without_tape_order']} | {r['sealed_share_all']:.4%} | {r['sealed_share_with_order']:.4%} | {r['orders_per_seed']:.1f} |")
add('');add('训练和上一年阈值校准使用原日线样本，测试取与带子首封订单的交集。无订单事件混合了开盘即涨停、从未形成连续竞价首封、质量隔离等情况，现有统计不把它们全部归因于源数据坏。100 股订单不能支持容量结论。');add('')
add('## 所有情景与分数的水平结果');add('')
add('选择价值比较同下单比例的随机选择；选择价值显著不等于策略净盈利。sel 日均是日贡献之和的均值，不是组合收益率。完整 mean/se/z、编辑和重训噪声保存在 JSON；下列全部非主情景不参与判定。')
for (y,s),r in sorted(by.items()):
 add('');add(f'### {y} / {s}');add('')
 add('| 情景 | sel 日均 | sel z | 截尾 sel z | P&L 日均 | P&L z | 选中成交率 | 选中每笔净收益 | 全事件成交率 | 全事件每笔净收益 |')
 add('| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |')
 for scenario in r['sel']:
  sl=r['sel'][scenario]['level'];p=r['pnl'][scenario]['level'];add(f"| {scenario} | {sl['mean']:+.8f} | {sl['z']:+.6f} | {r['sel_winsor'][scenario]['level']['z']:+.6f} | {p['mean']:+.8f} | {p['z']:+.6f} | {r['fill_rate'][scenario]:.4%} | {r['net_payoff_per_fill'][scenario]:.4%} | {r['fill_rate_all_events'][scenario]:.4%} | {r['net_payoff_per_fill_all_events'][scenario]:.4%} |")
 add('');add('未定事件数（实验交集）：`'+str(r['undetermined'])+'`。')
add('');add('## 所有编辑 z 与重训噪声');add('')
for (y,s),r in sorted(by.items()):
 for stat in ['sel','sel_winsor','pnl']:
  add('');add(f'### {y} / {s} / {stat}');add('')
  groups=list(r[stat]['ms50_und0']['edits'])
  add('| 情景 | 水平 SE | 重训绝对差均值 | 重训 SE 均值 | 重训 MDE80 | '+' | '.join(g+' z' for g in groups)+' |')
  add('| --- |'+' ---: |'*(4+len(groups)))
  for scenario,v in r[stat].items():
   n=v['null_seed'];values=[v['level']['se'],n['abs_gain_mean'],n['se_mean'],n['mde80_mean']]
   add('| '+scenario+' | '+' | '.join([f'{v:.8f}' for v in values]+[f"{v['edits'][g]['z']:+.6f}" for g in groups])+' |')
add('');add('## 输入与可复现证据');add('')
add(f"- 合并 fills SHA256：`{x['merged_fills_sha256']}`。")
for p in merge['sources']:add(f"- {p['year']} fills：`{p['path']}`；SHA256 `{p['sha256']}`。")
add(f"- decision_tape.json SHA256：`{a['new_results_json_sha256']}`。")
add(f"- 选取的原始文件 {x['raw_files']:,} 个，仅 2020–2025；与 2023 年运行的 raw SHA256 全部一致：{x['raw_sha256_match_previous_2023_run']}。未读取 2026 年行情。")
add('- 未启动 C++；200 条撮合交叉验证的覆盖范围维持原披露，未新增特殊分支验证。')
add(f'- 本容器结果目录：`{OUT}`；用户容器：`/data/paper3/limitup_pilot/decision_tape_002/`。')
add('');add('## 完整终端输出');add('');add('```text');add((INPUT/'terminal.log').read_text().rstrip());add('```');add('')
report='\n'.join(lines);(OUT/'REPORT.md').write_text(report)
target=REPO/'docs/limitup/DECISION_TAPE_002_RESULTS_20261117.md';assert not target.exists();target.write_text(report)
dest=REPO/'docs/limitup/data_audit/decision_tape_002_20261117';dest.mkdir()
for p in OUT.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
for n in ['run_plan.json','merge_manifest.json','raw_input_sha256.json.gz']:shutil.copy2(INPUT/n,dest/n)
(dest/'fills_2024_2025.csv.gz').write_bytes(gzip.compress((INPUT/'fills_2024_2025.csv').read_bytes(),mtime=0))
for n in ['run_decision_tape_002.py','report_decision_tape_002.py']:shutil.copy2(Path('/tmp')/n,dest/n)
manifest={str(p.relative_to(dest)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(dest.rglob('*')) if p.is_file()}
(dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Decision report and evidence prepared; frozen three-year verdict written to Markdown.')
