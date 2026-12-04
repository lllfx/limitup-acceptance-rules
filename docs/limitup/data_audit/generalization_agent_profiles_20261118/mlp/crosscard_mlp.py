import os,time,json
from pathlib import Path
import numpy as np
import torch
from threadpoolctl import threadpool_limits
import core,gpu_models,fit_dispatch
out=Path('/tmp/recap_mlp_agent_profile');out.mkdir(exist_ok=True)
rows=[]
with threadpool_limits(limits=1):
 for root,year,seed in [('R1',2023,0),('R1',2025,4),('R2',2023,3),('R2',2025,3)]:
  b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet',str(out/'unused_cache'),1,root,model='mlp')
  X=b.matrix([]);tr,te=b.split[year];A,B=fit_dispatch.standardize(X[tr],X[te]);y=b.y[tr]
  predictions=[];seconds=[]
  for index in [0,1]:
   gpu_models.device_index=lambda *a,index=index,**kw:index
   t=time.perf_counter();p=gpu_models.fit_mlp(A,y,B,seed,root);seconds.append(time.perf_counter()-t);predictions.append(p)
  row=dict(root=root,year=year,seed=seed,n=len(A),d=A.shape[1],physical_gpus=[1,4],seconds=seconds,max_prediction_diff=float(np.max(np.abs(predictions[0]-predictions[1]))),bitwise_equal=bool(np.array_equal(*predictions)))
  rows.append(row);print(json.dumps(row),flush=True)
  assert np.array_equal(*predictions)
 t=time.perf_counter()
 for _ in range(1000):torch.manual_seed(3);torch.cuda.manual_seed_all(3)
 seed_seconds=time.perf_counter()-t
print(json.dumps(dict(seed_all_two_calls_per_fit_seconds=seed_seconds/1000,visible_gpus=2)),flush=True)
(out/'crosscard.json').write_text(json.dumps(dict(cases=rows,seed_all_two_calls_per_fit_seconds=seed_seconds/1000,visible_gpus=2),indent=2))
