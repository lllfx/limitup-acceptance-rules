import json,tempfile,hashlib,time
from pathlib import Path
import numpy as np
import lightgbm as lgb
from threadpoolctl import threadpool_limits
import core,gpu_models
rows=[]
with tempfile.TemporaryDirectory(prefix='recap_parallel_bins_',dir='/tmp') as tmp,threadpool_limits(limits=1):
 for root in ['R1','R2']:
  b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet','/tmp/recap_profile_unused_cache',1,root,model='lgbm')
  X=b.matrix(['rank(fd_amount / float_mv)']);tr,te=b.split[2025];A,y=X[tr],b.y[tr]
  hashes=[]
  for threads in [1,2,4,8,16]:
   p=lgb.LGBMClassifier(**{k:v for k,v in gpu_models.LGBM_CONFIG.items() if k not in ('implementation','version')})._process_params(stage='fit')
   p.update(objective='binary',metric=['binary'],random_state=3,gpu_device_id=0,num_threads=threads,verbose=-1)
   t=time.perf_counter();data=lgb.Dataset(A,label=y,params=p).construct();elapsed=time.perf_counter()-t
   file=tmp+'/%s_%d.bin'%(root,threads);data.save_binary(file);sha=hashlib.sha256(Path(file).read_bytes()).hexdigest();hashes.append(sha)
   row=dict(root=root,threads=threads,seconds=elapsed,binary_sha256=sha);rows.append(row);print(json.dumps(row),flush=True)
  assert len(set(hashes))==1,hashes
Path('/tmp/recap_parallel_binning_benchmark.json').write_text(json.dumps(rows,indent=2))
