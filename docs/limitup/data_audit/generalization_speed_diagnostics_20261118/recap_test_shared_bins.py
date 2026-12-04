import hashlib,json,tempfile,time,os
from pathlib import Path
import numpy as np
import lightgbm as lgb
import lightgbm.sklearn as sk
from threadpoolctl import threadpool_limits
import core,gpu_models

gpu_models.device_index=lambda *a,**kw:0
original=sk.train
results=[]
with tempfile.TemporaryDirectory(prefix='recap_bins_',dir='/tmp') as tmp, threadpool_limits(limits=1):
 for root in ['R1','R2']:
  b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet','/tmp/recap_profile_unused_cache',1,root,model='lgbm')
  X=b.matrix(['rank(fd_amount / float_mv)'])
  for year in [2023,2024,2025]:
   tr,te=b.split[year];A,y,B=X[tr],b.y[tr],X[te]
   hashes=[];basefile=None
   for seed in [0,1,4,39,44]:
    params={k:v for k,v in gpu_models.LGBM_CONFIG.items() if k not in ('implementation','version')}
    params.update(random_state=seed,gpu_device_id=0,verbose=-1)
    file=str(Path(tmp)/('%s_%d_%d.bin'%(root,year,seed)))
    def save(*args,**kwargs):
     data=kwargs['train_set'];data.construct();data.save_binary(file)
     hashes.append(hashlib.sha256(Path(file).read_bytes()).hexdigest())
     return original(*args,**kwargs)
    sk.train=save
    # Capture actual sklearn Dataset parameters, then fit the unchanged trainer.
    t=time.perf_counter();p=lgb.LGBMClassifier(**params).fit(A,y).predict_proba(B)[:,1];oldtime=time.perf_counter()-t
    if basefile is None:basefile=file
    captured=[]
    def load(*args,**kwargs):
     data=kwargs['train_set'];params0=data.params.copy()
     t=time.perf_counter()
     replacement=lgb.Dataset(basefile,params=params0,free_raw_data=True).construct()
     captured.append(time.perf_counter()-t)
     kwargs['train_set']=replacement
     return original(*args,**kwargs)
    sk.train=load
    t=time.perf_counter();q=lgb.LGBMClassifier(**params).fit(A,y).predict_proba(B)[:,1];newtime=time.perf_counter()-t
    row=dict(root=root,year=year,seed=seed,n=len(A),d=A.shape[1],binary_sha256=hashes[-1],max_prediction_diff=float(np.max(np.abs(p-q))),old_seconds=oldtime,new_seconds=newtime,load_seconds=captured[0])
    results.append(row);print(json.dumps(row),flush=True)
   assert len(set(hashes))==1,(root,year,hashes)
sk.train=original
Path('/tmp/recap_shared_bins_benchmark.json').write_text(json.dumps(results,indent=2))
print('ALL_DATASET_BINARIES_IDENTICAL',flush=True)
