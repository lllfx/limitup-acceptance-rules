import json,time
from pathlib import Path
from joblib import Parallel,delayed
from threadpoolctl import threadpool_limits
import core,gpu_models,fit_dispatch

def fit(A,y,B,seed,root,threads):
 import lightgbm as lgb,lightgbm.sklearn as sk
 index=gpu_models.device_index(seed,'lgbm',root);original=sk.train
 def train(*args,**kwargs):
  data=kwargs['train_set'];saved=data.params['num_threads']
  data.params['num_threads']=threads
  try:data.construct()
  finally:data.params['num_threads']=saved
  with gpu_models.gpu_slot(index):return original(*args,**kwargs)
 sk.train=train
 try:
  params={k:v for k,v in gpu_models.LGBM_CONFIG.items() if k not in ('implementation','version')}
  params.update(random_state=seed,gpu_device_id=index,verbose=-1)
  with threadpool_limits(limits=1):return lgb.LGBMClassifier(**params).fit(A,y).predict_proba(B)[:,1]
 finally:sk.train=original

if __name__=='__main__':
 rows=[]
 b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet','/tmp/recap_profile_unused_cache',1,'R2',model='lgbm');X=b.matrix(['rank(fd_amount / float_mv)'])
 with fit_dispatch.SharedInputs() as shared:
  data={Y:(shared.share(X[b.split[Y][0]]),shared.share(b.y[b.split[Y][0]]),shared.share(X[b.split[Y][1]])) for Y in [2023,2024,2025]}
  for threads in [1,4,8,1,8,4]:
   t=time.perf_counter();ps=Parallel(n_jobs=6)(delayed(fit)(*data[Y],s,'R2',threads) for Y in data for s in core.SEEDS)
   row=dict(threads=threads,seconds=time.perf_counter()-t,fit_count=len(ps));rows.append(row);print(json.dumps(row),flush=True)
 Path('/tmp/recap_binning_dispatch_benchmark.json').write_text(json.dumps(rows,indent=2))
