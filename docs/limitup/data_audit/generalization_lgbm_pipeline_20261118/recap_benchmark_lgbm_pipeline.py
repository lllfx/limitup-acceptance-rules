import time,json
from pathlib import Path
import numpy as np
from joblib import Parallel,delayed
import core,gpu_models,fit_dispatch
import recap_old_gpu_models as old
b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet','/tmp/recap_profile_unused_cache',1,'R1',model='lgbm')
X=b.matrix([]);tr,te=b.split[2025];result={}
with fit_dispatch.SharedInputs() as shared:
 A,y,B=shared.share(X[tr]),shared.share(b.y[tr]),shared.share(X[te])
 for name,fn,workers in [('old',old.fit_lgbm,2),('pipeline',gpu_models.fit_lgbm,6)]:
  times=[]
  for rep in range(2):
   t=time.perf_counter();ps=Parallel(n_jobs=workers)(delayed(fn)(A,y,B,s,'R1') for s in core.SEEDS)
   elapsed=time.perf_counter()-t;times.append(elapsed)
   assert all(np.isfinite(p).all() for p in ps)
   print(name,rep,elapsed,flush=True)
  result[name]=times
result['purpose']='Timing only, same actual 2025 root and parameters, no cache write or score selection'
Path('/tmp/recap_benchmark_lgbm_pipeline.json').write_text(json.dumps(result,indent=2))
