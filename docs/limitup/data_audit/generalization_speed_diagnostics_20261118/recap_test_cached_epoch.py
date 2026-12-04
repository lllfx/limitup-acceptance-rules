import time,json
from pathlib import Path
import numpy as np
import gpu_models
import recap_cached_epoch_runner as candidate
gpu_models.device_index=lambda *args,**kwargs:0
rows=[]
for n,d in [(1137,12),(30000,158),(69841,177)]:
 rng=np.random.default_rng(72);A=rng.normal(size=(n,d));B=rng.normal(size=(1000,d));y=(A[:,0]+A[:,1]>0).astype(float)
 for rep in range(4):
  # Verify resets when seeds, data and labels change with identical shapes.
  seed=3 if rep in (0,2) else 17
  aa=A if rep<2 else A*.3+1.
  yy=y if rep<2 else 1-y
  t=time.perf_counter();p=gpu_models.fit_mlp(aa,yy,B,seed);old=time.perf_counter()-t
  t=time.perf_counter();q=candidate.fit(aa,yy,B,seed);new=time.perf_counter()-t
  diff=float(np.max(np.abs(p-q)))
  row=dict(n=n,d=d,rep=rep,old_seconds=old,candidate_seconds=new,max_prediction_diff=diff)
  print(json.dumps(row),flush=True);rows.append(row)
  np.testing.assert_array_equal(p,q)
Path('/tmp/recap_cached_epoch_benchmark.json').write_text(json.dumps(rows,indent=2))
