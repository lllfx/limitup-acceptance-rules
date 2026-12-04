import time,json,os
from pathlib import Path
import numpy as np
from joblib import Parallel,delayed
import core,fit_dispatch
base=Path('/workspace/public/paper3/limitup_pilot')
b=core.Bench(str(base/'events_frozen_001/events.parquet'),str(base/'generalization_001/hold_mlp/cache'),5,'R1',model='mlp')
X=b.matrix([]);mid=b.model_id([],core.SEEDS);rows={}
years=[2023,2025];expected={Y:np.load(Path(b.cache)/('%s_%d.npy'%(mid,Y))) for Y in years}
t=time.perf_counter();ps=fit_dispatch.predictions(X,b.y,b.split,years,core.SEEDS,'mlp','R1',5)
rows['two_years_ram_seconds']=time.perf_counter()-t
for i,Y in enumerate(years):
 y=b.y[b.split[Y][1]]
 actual=np.mean([-(y*np.log(p)+(1-y)*np.log(1-p)) for p in ps[i*5:i*5+5]],axis=0)
 diff=float(np.max(np.abs(actual-expected[Y])))
 rows['cache_max_loss_diff_'+str(Y)]=diff
 print('MLP cache refit',Y,'max loss difference',diff,flush=True)
 assert diff<=1e-9
Y=2025;tr,te=b.split[Y];jobs=[(Y,s) for s in core.SEEDS]
for name in ('old','ram'):
 times=[]
 for rep in range(2):
  t=time.perf_counter()
  if name=='old':
   result=Parallel(n_jobs=8)(delayed(core._fit)(X[tr],b.y[tr],X[te],s,'mlp','R1') for _,s in jobs)
  else:result=fit_dispatch.predictions(X,b.y,b.split,[Y],core.SEEDS,'mlp','R1',5)
  elapsed=time.perf_counter()-t;times.append(elapsed)
  print('Actual 2025 model / five seeds',name,rep,elapsed,flush=True)
  for p,q in zip(result,ps[5:]):np.testing.assert_array_equal(p,q)
 rows[name+'_seconds']=times
rows['purpose']='same real root model, timing and cache refit only; no proposal choice or tuning'
Path('/tmp/recap_validate_ram_dispatch.json').write_text(json.dumps(rows,indent=2))
