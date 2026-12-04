"""Audit the single registered run and apply the frozen one-year reading without refitting."""
from pathlib import Path
import collections,csv,hashlib,json,math
base=Path('/workspace/public/paper3/limitup_pilot');out=base/'decision_tape_001'
record=json.loads((out/'execution.json').read_text())
assert record['returncode']==0,'formal run failed; no verdict may be inferred'
assert record['commit']=='cc5644c66f518181b2558bb00ba49bbb8fc2b6e9'
assert record['fills_unchanged'] and record['sources_unchanged'] and record['raw_selected_files_stat_unchanged']
j=json.loads((out/'decision_tape.json').read_text())
assert j['primary']=='ms50_und0' and j['seeds']==[0,1,2,3,4]
assert math.isclose(j['cost'],0.002,rel_tol=0,abs_tol=1e-15) and j['quantile']==0.8
results=j['results'];assert len(results)==2
by_score={r['score']:r for r in results};assert set(by_score)=={'payoff','p_seal'}
expected_scenarios={f'ms{ms}_und{u}' for ms in [10,50,200,1000] for u in [0,1]}|{'optimistic','neutral','pessimistic'}
for r in results:
 assert r['task']=='seal' and r['year']==2023 and r['test_days']==242
 assert r['events_with_tape_order']+r['events_without_tape_order']==r['events_daily_sample']
 for label in ['sel','sel_winsor','pnl']:
  assert set(r[label])==expected_scenarios
  for scenario in expected_scenarios:
   stat=r[label][scenario]
   for name in ['mean','se','z']:assert math.isfinite(stat['level'][name])
   assert stat['level']['se']>=0
   assert set(stat['edits'])=={'seal_time','streak','size','price_history','market','alpha158'}
   for edit in stat['edits'].values():assert all(math.isfinite(edit[k]) for k in ['mean','se','z'])
 for scenario in expected_scenarios:
  assert 0<=r['fill_rate'][scenario]<=1 and 0<=r['fill_rate_all_events'][scenario]<=1
 assert r['orders_per_seed']>=0
 assert all(r['undetermined'][str(ms)]>=0 for ms in [10,50,200,1000])
for name in ['events_daily_sample','events_with_tape_order','events_without_tape_order','sealed_share_all','sealed_share_with_order','undetermined']:
 assert by_score['payoff'][name]==by_score['p_seal'][name],name
primary=by_score['payoff'];z0=primary['sel']['ms50_und0']['level']['z'];z1=primary['sel']['ms50_und1']['level']['z']
if z0>=2 and z1>=2:
 verdict='有选择价值的迹象';next_step='按登记稿可准备其余年份带子，但正式导出前先冻结 C++ 运行版本；本次不执行 C++。'
elif z0<1:
 verdict='打板决策不可确认（2023 年单年初读）';next_step='其余年份带子暂不导出；按预测层和持有决策安排后续，不能写成三年结论。'
else:
 verdict='介于两者之间，需其余年份再判';next_step='按登记稿准备其余年份后再判；正式导出前先冻结 C++ 运行版本，本次不执行。'
with (base/'tick_tape_validation_004_r4_001/fills.csv').open() as f:fills=list(csv.DictReader(f))
known_keys={(r['trade_date'],r['ts_code']) for r in fills}
# Recover the tape/daily intersection from frozen raw inputs only if the official JSON already supplies it;
# no rebuild or fit is done by this audit. Report only aggregate size differences here.
without=primary['events_without_tape_order'];alln=primary['events_daily_sample'];withn=primary['events_with_tape_order']
allsealed=int(round(alln*primary['sealed_share_all']));withsealed=int(round(withn*primary['sealed_share_with_order']))
without_sealed=(allsealed-withsealed)/without if without else None
summary={'passed':True,'primary_score':'payoff','year':2023,'primary_scenario':'ms50_und0','z_ms50_und0':z0,'z_ms50_und1':z1,'one_year_verdict':verdict,'registered_next_step':next_step,'uses_full_precision_z':True,'no_rerun_or_tuning':True,'raw_tape_order_stock_days':len(known_keys),'events_daily_sample':alln,'events_with_tape_order':withn,'events_without_tape_order':without,'tape_order_keys_not_in_daily_test_sample':len(known_keys)-withn,'derived_sealed_share_without_tape_order':without_sealed,'undetermined_in_test':primary['undetermined'],'main_contract_market':j['contract'].get('market'), 'fills_sha256':record['fills_sha256']}
(out/'audit_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print('Frozen output audit passed; one-year verdict recorded in audit_summary.json.')
