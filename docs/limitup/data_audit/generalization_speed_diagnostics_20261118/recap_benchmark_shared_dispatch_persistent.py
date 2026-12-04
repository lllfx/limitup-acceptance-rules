import json,tempfile,time
from pathlib import Path
import numpy as np
from joblib import Parallel,delayed
from threadpoolctl import threadpool_limits
import core,gpu_models,fit_dispatch

def params(seed,index):
 p={k:v for k,v in gpu_models.LGBM_CONFIG.items() if k not in ('implementation','version')}
 p.update(random_state=seed,gpu_device_id=index,verbose=-1)
 return p

def build(A,y,path,root):
 import lightgbm as lgb
 # All full-sample bins are seed-independent; checked against actual sklearn files.
 p=lgb.LGBMClassifier(**params(0,gpu_models.device_index(0,'lgbm',root)))._process_params(stage='fit')
 p.update(objective='binary',metric=['binary'])
 with threadpool_limits(limits=1):lgb.Dataset(A,label=y,params=p).construct().save_binary(path)
 return path

def fit_binary(A,y,B,seed,path,root):
 import lightgbm as lgb,lightgbm.sklearn as sk
 original=sk.train;index=gpu_models.device_index(seed,'lgbm',root)
 def wrapper(*args,**kwargs):
  data=kwargs['train_set']
  kwargs['train_set']=lgb.Dataset(path,params=data.params.copy()).construct()
  with gpu_models.gpu_slot(index):return original(*args,**kwargs)
 sk.train=wrapper
 try:
  with threadpool_limits(limits=1):return lgb.LGBMClassifier(**params(seed,index)).fit(A,y).predict_proba(B)[:,1]
 finally:sk.train=original

if __name__=='__main__':
 rows=[]
 for root in ['R1']:
  b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet','/tmp/recap_profile_unused_cache',1,root,model='lgbm')
  for rep,exprs in enumerate([[],['rank(fd_amount / float_mv)']]):
   X=b.matrix(exprs)
   with fit_dispatch.SharedInputs() as shared,tempfile.TemporaryDirectory(prefix='recap_bins_dispatch_',dir='/dev/shm') as tmp:
    data={Y:(shared.share(X[b.split[Y][0]]),shared.share(b.y[b.split[Y][0]]),shared.share(X[b.split[Y][1]])) for Y in [2023,2024,2025]}
    for name in (['old','new'] if rep==0 else ['new','old']):
     t=time.perf_counter();prep=0
     if name=='old':ps=Parallel(n_jobs=6)(delayed(gpu_models.fit_lgbm)(*data[Y],s,root) for Y in data for s in core.SEEDS)
     else:
      paths={Y:tmp+'/%d.bin'%Y for Y in data}
      Parallel(n_jobs=6)(delayed(build)(data[Y][0],data[Y][1],paths[Y],root) for Y in data)
      prep=time.perf_counter()-t
      ps=Parallel(n_jobs=6)(delayed(fit_binary)(*data[Y],s,paths[Y],root) for Y in data for s in core.SEEDS)
     row=dict(root=root,rep=rep,mode=name,seconds=time.perf_counter()-t,bin_prepare_seconds=prep,fit_count=len(ps))
     print(json.dumps(row),flush=True);rows.append(row)
 Path('/tmp/recap_shared_dispatch_persistent_benchmark.json').write_text(json.dumps(rows,indent=2))
