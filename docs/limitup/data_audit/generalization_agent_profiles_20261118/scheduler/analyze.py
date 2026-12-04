import json,hashlib,datetime as dt,collections,statistics
from pathlib import Path
import pyarrow.parquet as pq
import core,dsl

O=Path('/workspace/public/paper3/limitup_pilot/generalization_001')
table='/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet'
pf=pq.ParquetFile(table);cols=pf.schema.names
last=max(pq.read_table(table,columns=['trade_date']).column(0).to_pylist())
tableid=hashlib.sha256(('%s|%d|%s'%(table,pf.metadata.num_rows,last)).encode()).hexdigest()[:12]
end=dt.datetime.fromisoformat(json.loads((O/'speed_optimization_pause.json').read_text())['at_utc']).timestamp()
summary=[];allrows=[]
for setting in ['hold_lgbm','hold_mlp','hold_logit','seal_hgb']:
 task,model=setting.split('_')
 for root in ['R1','R2']:
  alpha=[c for c in cols if c.startswith('a_prev_')] if task=='seal' else [c for c in cols if c.startswith('a_') and not c.startswith('a_prev_')]
  base=alpha if root=='R1' else (core.SEAL_EVENT if task=='seal' else core.HOLD_BASE)+alpha
  seeds=[0] if model=='logit' else list(core.SEEDS)
  def canon(e):return dsl.canonical(dsl.parse(e,set(cols),by_day=task=='hold'))
  def mid(exprs,s=seeds):
   keys=[canon(e) for e in exprs]
   blob=json.dumps([tableid,root,base,keys,list(s),core.HGB]+core.model_cache_spec(task,model),sort_keys=True)
   return hashlib.sha256(blob.encode()).hexdigest()[:20]
  mids={};calls=collections.Counter();runs=[];nprops=nvalid=0
  for p in sorted((O/setting).glob('loop_'+root+'_random_*/ledger.jsonl')):
   recs=[json.loads(x) for x in p.read_text().splitlines() if x]
   props=[r for r in recs if r['type']=='proposal'];valid=[r for r in props if r['reject'] is None]
   nprops+=len(props);nvalid+=len(valid)
   seconds=next((r['seconds'] for r in recs if r['type']=='summary'),None)
   runs.append(dict(id=p.parent.name,proposals=len(props),valid=len(valid),seconds=seconds,rounds=sum(r['type']=='call' for r in recs),mtime_utc=dt.datetime.fromtimestamp(p.stat().st_mtime,dt.timezone.utc).isoformat()))
   for r in valid:
    exprs=r['parent']+[f['expr'] for f in r['features']];m=mid(exprs);mids[m]=dict(kind='proposal',feature_count=len(exprs));calls[m]+=1
  m=mid([]);mids[m]=dict(kind='root',feature_count=0)
  if model!='logit':
   for k in range(1,9):mids[mid([],range(5*k,5*k+5))]=dict(kind='noise',feature_count=0)
  cached=collections.Counter();mtimebins=collections.Counter();timed=[]
  for m,meta in mids.items():
   for year in [2023,2024,2025]:
    p=O/setting/'cache'/('%s_%d.npy'%(m,year))
    if p.exists():
     timestamp=p.stat().st_mtime;cached[meta['kind']]+=1
     if end-600<=timestamp<=end:
      mtimebins[str(year)]+=1;timed.append(timestamp)
  out=dict(setting=setting,root=root,recorded_proposals=nprops,valid=nvalid,valid_fraction=nvalid/nprops if nprops else None,
   runs_complete=sum(r['seconds'] is not None for r in runs),runs=runs,
   unique_proposal_models=sum(v['kind']=='proposal' for v in mids.values()),model_call_duplicates=sum(max(n-1,0) for n in calls.values()),
   theoretical_proposal_fits=nvalid*len(seeds)*3,cached_known_model_years=dict(cached),last10min_cached_known_model_years_by_year=dict(mtimebins),last10min_implied_fits=len(timed)*len(seeds),
   remaining_unrecorded_proposals=480-nprops,remaining_valid_estimate=(480-nprops)*nvalid/nprops if nprops else None,
   remaining_random_fits_estimate=(480-nprops)*nvalid/nprops*len(seeds)*3 if nprops else None,
   remaining_random_fits_upper=(480-nprops)*len(seeds)*3,llm_fits_upper=480*len(seeds)*3)
  summary.append(out)
print(json.dumps(summary,indent=2))
Path('/tmp/recap_scheduler_agent_profile/workload.json').write_text(json.dumps(summary,indent=2))
