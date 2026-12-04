"""Audit captured predictions and compare historical summaries without additional fitting."""
from pathlib import Path
import csv,gzip,hashlib,json,math,sys
import numpy as np
import pandas as pd
root=Path('/workspace/public/paper3/limitup_pilot');out=root/'determinism_001'
repo=Path('/tmp/recap_determinism_4a68b13')
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
x=read(out/'execution.json');j=read(out/'determinism.json');calls=read(out/'fit_calls.json')
assert x['returncode']==0 and x['fit_calls']==len(calls)==30
assert x['sources_unchanged'] and x['raw_selected_files_stat_unchanged'] and x['all_fit_inputs_identical']
assert j['year']==2025 and j['train']==69964 and j['test']==15310 and j['features']==177
assert len(j['rows'])==10
arrays=np.load(out/'predictions.npz',allow_pickle=False)
assert set(arrays.files)=={c['key'] for c in calls}
checks=[]
for row in j['rows']:
    mode='default' if row['threads']=='default' else 'single';seed=row['seed']
    assert seed in range(5)
    p=np.array([arrays[f'{mode}_seed{seed}_repeat{repeat}'] for repeat in range(3)])
    assert p.shape==(3,15310) and np.isfinite(p).all()
    delta=np.abs(p-p[0]);flips=[int(((v>0)!=(p[0]>0)).sum()) for v in p]
    fullhash=[hashlib.sha256(v.tobytes()).hexdigest() for v in p]
    assert row['sha256']==[h[:16] for h in fullhash]
    assert row['max_abs_diff']==float(delta.max()) and row['events_with_any_diff']==int((delta.max(axis=0)>0).sum())
    assert row['decision_flips_vs_first']==flips
    checks.append({'mode':mode,'seed':seed,'max_abs_diff':float(delta.max()),'events_with_any_diff':int((delta.max(axis=0)>0).sum()),
                   'decision_flips_vs_first':flips,'full_prediction_sha256':fullhash})
for call in calls:
    assert call['prediction_sha256']==hashlib.sha256(arrays[call['key']].tobytes()).hexdigest()
    pools=call['threadpools_during_fit']
    assert pools
    if call['mode']=='single':assert all(p['num_threads']==1 for p in pools)
    else:assert any(p['user_api']=='openmp' and p['num_threads']==128 for p in pools)
cross=[]
for seed in range(5):
    a=arrays[f'default_seed{seed}_repeat0'];b=arrays[f'single_seed{seed}_repeat0']
    cross.append({'seed':seed,'max_abs_diff':float(np.abs(a-b).max()),'events_with_any_diff':int((a!=b).sum()),
                  'decision_flips':int(((a>0)!=(b>0)).sum())})
default_diff=any(c['events_with_any_diff'] for c in checks if c['mode']=='default')
single_diff=any(c['events_with_any_diff'] for c in checks if c['mode']=='single')
if single_diff:verdict='单线程仍有差异，按约定暂停闭环冻结'
elif default_diff:verdict='本次默认线程有差异、单线程无差异，符合约定的单线程处理分支'
else:verdict='两种线程模式均未复现；原 2025 年差异仍未解释，不能记为已解决'

# Compare only pre-existing provenance: no raw market file contents are read here.
old_inputs=json.loads(gzip.decompress((root/'stage1_v2_szmain_001/raw_input_sha256.json.gz').read_bytes()))
new_inputs=json.loads(gzip.decompress((root/'determinism_001_execution/raw_input_sha256.json.gz').read_bytes()))
same_raw=set(old_inputs)==set(new_inputs) and all(old_inputs[k]['sha256']==new_inputs[k]['sha256'] for k in old_inputs)
assert same_raw
frozen=[]
plan=read(root/'stage1_v2_szmain_001/run_plan.json')
for job in plan['jobs']:
    record=read(root/'stage1_v2_szmain_001'/(job['name']+'.execution.json'))
    assert sha(root/job['name']/job['output'])==record['output_sha256']
    frozen.append(job['name'])

# Reconstruct a diagnostic full-model threshold summary from saved predictions and labels only.
# This is forensic comparison, never a new verdict or replacement for frozen files.
sys.path.insert(0,str(repo/'experiments/limitup_pilot'))
from decision_pilot import pnl_series,stats
events=pd.read_csv(out/'test_events.csv.gz',dtype={'trade_date':str,'ts_code':str},float_precision='round_trip')
assert len(events)==15310 and not events.duplicated(['trade_date','ts_code']).any()
assert events['trade_date'].str.startswith('2025').all()
# Include trading days with zero held events, as in the original script. Read filenames only.
dates=sorted({p.name[:8] for p in Path('/workspace/public/paper3/data/raw/daily').glob('2025*.csv.gz')
              if p.name[:8].isdigit() and '20250101'<=p.name[:8]<='20251231'})
assert len(dates)==243 and set(events['trade_date'])<=set(dates)
idx=events['trade_date'].map({d:i for i,d in enumerate(dates)}).to_numpy()
r=events['next_intraday'].to_numpy()
p=np.array([arrays[f'default_seed{s}_repeat0'] for s in range(5)])
buy=(p>0).astype(float);w=buy-buy.mean(axis=1,keepdims=True)
daily=np.array([pnl_series(idx,len(dates),(w[i]*r)[:,None])[:,0] for i in range(5)])
reconstructed={'kept_share':float(buy.mean()),'sel_level':stats(daily.mean(axis=0))}
historical=[]
for name in ['decision_c2_001','decision_c2_002']:
    if name.endswith('001'):
        rr=next(z for z in read(root/name/'decision.json')['results'] if z['task']=='hold' and z['year']==2025)
        level=rr['sel']['gain_over_open']['level'];share=rr['kept_share']
    else:
        rr=next(z for z in read(root/name/'decision_v2.json')['results'] if z['year']==2025)
        level=rr['threshold']['level'];share=rr['kept_share_threshold']
    historical.append({'reference':name,'reference_kept_share':share,'kept_share_difference':reconstructed['kept_share']-share,
                        'net_held_seed_event_count_difference':int(round((reconstructed['kept_share']-share)*15310*5)),
                        'sel_level_difference':{k:reconstructed['sel_level'][k]-level[k] for k in ['mean','se','z']},
                        'matches_within_1e_12':all(math.isclose(reconstructed['sel_level'][k],level[k],rel_tol=1e-12,abs_tol=1e-12) for k in ['mean','se','z']) and math.isclose(reconstructed['kept_share'],share,rel_tol=1e-12,abs_tol=1e-12)})
summary={'audit_passed':True,'verdict':verdict,'default_has_within_seed_differences':default_diff,
         'single_has_within_seed_differences':single_diff,'within_mode':checks,'between_modes':cross,
         'raw_files_identical_to_stage1_sha256':same_raw,'raw_files':len(new_inputs),'frozen_outputs_unchanged':frozen,
         'same_input_frames_before_all_30_fits':True,'actual_single_thread_pools_verified':True,
         'diagnostic_reconstructed_summary':reconstructed,'historical_summary_comparison':historical,
         'limits':'One process and one build_events call. Does not test independent processes or the complete historical call order. Not used to accept a model or revise frozen verdicts.'}
(out/'audit_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print('Captured prediction audit completed; no additional models fitted.')
