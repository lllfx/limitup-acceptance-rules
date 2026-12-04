"""Read-only work accounting for existing LightGBM ledgers/caches."""
import hashlib,json
from pathlib import Path
import core,dsl

base=Path('/workspace/public/paper3/limitup_pilot/generalization_001/hold_lgbm')
table='/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet'
out=[]
for root in ['R1','R2']:
 b=core.Bench(table,str(base/'cache'),1,root,model='lgbm')
 def mid(exprs,seeds=core.SEEDS):
  keys=[dsl.canonical(dsl.parse(e,b.allowed,by_day=True)) for e in exprs]
  blob=json.dumps([b.table_id,b.root,b.base,keys,list(seeds),core.HGB]+core.model_cache_spec(b.task,b.model),sort_keys=True)
  return hashlib.sha256(blob.encode()).hexdigest()[:20]
 seen=set();root_noise=set()
 for seeds in [core.SEEDS]+[tuple(range(5*k,5*k+5)) for k in range(1,9)]:
  for year in [2024,2025]:root_noise.add((mid([],seeds),year))
 for run in sorted(base.glob('loop_%s_random_*'%root)):
  if not (run/'ledger.jsonl').exists():continue
  records=[json.loads(s) for s in (run/'ledger.jsonl').read_text().splitlines()]
  proposal_models=set();head_models=set();dup=0;valid=0;missing=[]
  for r in records:
   if r['type']=='proposal' and r.get('reject') is None:
    valid+=1;exprs=r['parent']+[f['expr'] for f in r['features']];identity=mid(exprs)
    new={(identity,Y) for Y in [2023,2024,2025]}
    dup+=sum(v in seen for v in new);seen|=new;proposal_models|=new
   if r['type']=='head_test':
    for exprs in [r['head']]+[x['against'] for x in r['tests'].values()]:
     head_models|={(mid(exprs),Y) for Y in [2024,2025]}
  missing=[str(base/'cache'/('%s_%d.npy'%key)) for key in proposal_models if not (base/'cache'/('%s_%d.npy'%key)).exists()]
  sm=json.loads((run/'summary.json').read_text()) if (run/'summary.json').exists() else {}
  row=dict(run=run.name,returned=sum(r['type']=='proposal' for r in records),valid=valid,proposal_model_years=len(proposal_models),fits_if_all_uncached=len(proposal_models)*5,already_seen_proposal_model_years=dup,head_check_model_years=len(head_models),head_checks_not_already_proposal_or_root=len(head_models-proposal_models-root_noise),missing_proposal_cache_paths=missing,summary_seconds=sm.get('seconds'))
  out.append(row)
 result=dict(root=root,root_noise_model_years=len(root_noise),root_noise_native_fits=len(root_noise)*5,proposal_model_years_across_recorded_runs=len(seen),cached_proposal_model_years=sum((base/'cache'/('%s_%d.npy'%key)).exists() for key in seen))
 out.append(result)
print(json.dumps(out,indent=2))
Path('/tmp/recap_lgbm_agent_profile/ledger_work.json').write_text(json.dumps(out,indent=2))
