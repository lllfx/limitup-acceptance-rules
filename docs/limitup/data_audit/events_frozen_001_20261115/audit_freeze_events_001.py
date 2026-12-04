from pathlib import Path
import hashlib,json,sys
import numpy as np
import pandas as pd

repo=Path('/tmp/recap_freeze_events_21f359a')
sys.path.insert(0,str(repo/'experiments/limitup_pilot'))
from freeze_events import col_hash
from limitup_pilot import HOLD_GROUPS
out=Path('/workspace/public/paper3/limitup_pilot/events_frozen_001')
decl=json.loads((out/'events.sha256.json').read_text())
ev=pd.read_parquet(out/'events.parquet')
sha=lambda b:hashlib.sha256(b).hexdigest()
keys=lambda g:sha('\x1f'.join(g['trade_date']+g['ts_code']).encode())
cols={c:col_hash(ev[c]) for c in ev.columns}
numeric=[c for c in ev if ev[c].dtype.kind in 'fiub']
hold=ev[ev.hold_sample & ev.next_intraday.notna()]
annual={str(y):{'rows':len(g),'keys':keys(g),'numeric':sha(np.ascontiguousarray(g[numeric].to_numpy(float)).tobytes())} for y,g in hold.groupby('year')}
forecast=ev[ev.hold_sample & ev.next_ok]
forecast_meta={'scope':'Supplementary audit only: prior prediction pilot mask hold_sample & next_ok, target cont; not a new loop protocol.',
 'full_features':sum(map(len,HOLD_GROUPS.values())), 'alpha158_features':len(HOLD_GROUPS['alpha158']), 'by_year':{},'prior_pilot_counts_match':True}
expected={2023:(43575,8764),2024:(52322,17503),2025:(69841,15272)}
for y,(ntr,nte) in expected.items():
 tr=forecast[(forecast.trade_date>='20200301') & (forecast.year<y) & (forecast.next_date.str[:4].astype(int)<y)]
 te=forecast[forecast.year==y]
 forecast_meta['by_year'][str(y)]={'train_rows':len(tr),'test_rows':len(te),'train_keys':keys(tr),'test_keys':keys(te),'test_cont':col_hash(te.cont)}
 forecast_meta['prior_pilot_counts_match'] &= (len(tr),len(te))==(ntr,nte)
diag=Path('/workspace/public/paper3/limitup_pilot/determinism_001')
order={}
for label,filename,g in [('train','train_event_keys.csv.gz',hold[(hold.trade_date>='20200301') & (hold.year<2025) & (hold.next_date.str[:4].astype(int)<2025)]),('test','test_events.csv.gz',hold[hold.year==2025])]:
 prior=pd.read_csv(diag/filename,dtype={'trade_date':str,'ts_code':str})
 current=list(zip(g.trade_date,g.ts_code)); previous=list(zip(prior.trade_date,prior.ts_code))
 item={'current_rows':len(g),'prior_rows':len(prior),'same_key_set':set(current)==set(previous),'same_key_order':current==previous}
 if 'next_intraday' in prior:
  a=g.set_index(['trade_date','ts_code']).next_intraday.sort_index()
  b=prior.set_index(['trade_date','ts_code']).next_intraday.sort_index()
  item['max_abs_label_csv_roundtrip_diff']=float(np.max(np.abs(a.to_numpy()-b.to_numpy())))
 order[label]=item
audit={'rows':len(ev),'columns':len(ev.columns),'event_min_date':ev.trade_date.min(),'event_max_date':ev.trade_date.max(),
 'unique_date_code':not ev.duplicated(['trade_date','ts_code']).any(),'sorted_date_code':ev[['trade_date','ts_code']].equals(ev[['trade_date','ts_code']].sort_values(['trade_date','ts_code']).reset_index(drop=True)),
 'no_dates_after_2025':bool((ev.trade_date<='20251231').all()),'readback_column_hash_mismatches':[c for c,h in cols.items() if h!=decl['columns'][c]],
 'readback_all':sha(json.dumps(cols,sort_keys=True).encode()),'readback_annual_hashes_match':annual==decl['hold_by_year'],
 'parquet_sha256':sha((out/'events.parquet').read_bytes()),'decision_order_vs_prior_diagnostic':order}
restored=ev.copy()
for c in ['industry','last_time']:
 restored[c]=restored[c].fillna(np.nan)
restored['next_px_u']=restored['next_px_u'].astype(object)
restored_cols={c:col_hash(restored[c]) for c in restored}
rn=[c for c in restored if restored[c].dtype.kind in 'fiub']
rh=restored[restored.hold_sample & restored.next_intraday.notna()]
ra={str(y):{'rows':len(g),'keys':keys(g),'numeric':sha(np.ascontiguousarray(g[rn].to_numpy(float)).tobytes())} for y,g in rh.groupby('year')}
audit['serialization_diagnosis']={
 'industry_and_last_time':'Missing objects read back as None; replacing with np.nan recovers original hashes.',
 'next_px_u':'Object boolean column reads back as bool; casting to object recovers original hash. The dtype change also adds it to the script numeric-column selection.',
 'restored_representation_all_columns_match':restored_cols==decl['columns'],
 'restored_representation_annual_hashes_match':ra==decl['hold_by_year'],
 'hold_features_all_match':all(cols[c]==decl['columns'][c] for group in HOLD_GROUPS.values() for c in group),
 'label_hashes_match':{c:cols[c]==decl['columns'][c] for c in ['cont','next_intraday','hold_ret']},
 'original_artifacts_modified':False}
for name,obj in [('audit_summary.json',audit),('prediction_sample.sha256.json',forecast_meta)]:
 (out/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(audit,indent=2))
print(json.dumps(forecast_meta,indent=2))
