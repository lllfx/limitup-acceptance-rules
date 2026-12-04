import json
from pathlib import Path
import numpy as np
import core
O=Path('/workspace/public/paper3/limitup_pilot/generalization_001')
table='/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet'
rows=[]
for model in ['lgbm','mlp']:
 for root in ['R1','R2']:
  b=core.Bench(table,str(O/('hold_'+model)/'cache'),1,root,model=model)
  for group in range(9):
   seeds=tuple(range(5*group,5*group+5));mid=b.model_id([],seeds)
   for year in [2023,2024,2025]:
    p=O/('hold_'+model)/'cache'/('%s_%d.npy'%(mid,year))
    if not p.exists():continue
    x=np.load(p);row=dict(model=model,root=root,group=group,seeds=list(seeds),year=year,
       mean=float(x.mean()),min=float(x.min()),max=float(x.max()),q99=float(np.quantile(x,.99)),
       loss_above_5_fraction=float((x>5).mean()),nonfinite=int((~np.isfinite(x)).sum()),path=str(p))
    rows.append(row)
  z=[r for r in rows if r['model']==model and r['root']==root]
  print(json.dumps(dict(model=model,root=root,loss_means_by_group={str(g):{str(r['year']):r['mean'] for r in z if r['group']==g} for g in range(9)})),flush=True)
out=O/'interim_root_loss_inspection_20261118.json'
with out.open('x') as f:json.dump(rows,f,indent=2)
print('PATH='+str(out))
