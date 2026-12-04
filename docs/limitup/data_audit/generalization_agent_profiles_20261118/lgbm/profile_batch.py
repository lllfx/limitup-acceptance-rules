"""Diagnostic only: unchanged 15-fit year/seed batch, with elapsed phase clocks."""
import json,os,time
from pathlib import Path
import numpy as np
from joblib import Parallel,delayed
from threadpoolctl import threadpool_limits
import core,gpu_models,fit_dispatch

def profiled(A,y,B,seed,year):
 import lightgbm as lgb,lightgbm.sklearn as sk
 # This profile is R1 only: same physical GPU 0/1 seed affinity as the formal job.
 index=seed%2;original=sk.train;rec=dict(seed=seed,year=year,gpu=index,pid=os.getpid())
 def train(*args,**kwargs):
  dataset=kwargs['train_set'];start=time.monotonic();dataset.construct();rec['construct_seconds']=time.monotonic()-start
  t=time.monotonic()
  with gpu_models.gpu_slot(index):
   rec['gpu_lock_wait_seconds']=time.monotonic()-t;rec['train_start']=time.monotonic()
   result=original(*args,**kwargs);rec['train_end']=time.monotonic()
   rec['train_seconds']=rec['train_end']-rec['train_start'];return result
 sk.train=train
 try:
  params={k:v for k,v in gpu_models.LGBM_CONFIG.items() if k not in ('implementation','version')}
  params.update(random_state=seed,gpu_device_id=index,verbose=-1)
  start=time.monotonic()
  with threadpool_limits(limits=1):
   fitted=lgb.LGBMClassifier(**params).fit(A,y);fitted_at=time.monotonic();p=fitted.predict_proba(B)[:,1]
  rec.update(total_seconds=time.monotonic()-start,predict_seconds=time.monotonic()-fitted_at)
  rec['other_seconds']=rec['total_seconds']-sum(rec[k] for k in ['construct_seconds','gpu_lock_wait_seconds','train_seconds','predict_seconds'])
  assert np.isfinite(p).all()
  return rec
 finally:sk.train=original

def main():
 t=time.monotonic();b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet','/tmp/recap_lgbm_agent_profile/unused_cache',6,'R1',model='lgbm');setup=time.monotonic()-t
 t=time.monotonic();X=b.matrix(['rank(fd_amount / float_mv)']);matrix=time.monotonic()-t
 with fit_dispatch.SharedInputs() as shared:
  t=time.monotonic();data={Y:(shared.share(X[b.split[Y][0]]),shared.share(b.y[b.split[Y][0]]),shared.share(X[b.split[Y][1]])) for Y in [2023,2024,2025]};prepare=time.monotonic()-t
  result=dict(bench_setup_seconds=setup,matrix_seconds=matrix,share_seconds=prepare,arrays={Y:dict(train_shape=list(data[Y][0].shape),test_shape=list(data[Y][2].shape)) for Y in data},batches=[])
  for rep in range(2):
   start=time.monotonic();rows=Parallel(n_jobs=6)(delayed(profiled)(*data[Y],s,Y) for Y in data for s in core.SEEDS);elapsed=time.monotonic()-start
   rec=dict(rep=rep,batch_seconds=elapsed,phase_sum_seconds={k:sum(r[k] for r in rows) for k in ['construct_seconds','gpu_lock_wait_seconds','train_seconds','predict_seconds','other_seconds']},gpu_busy_seconds={g:sum(r['train_seconds'] for r in rows if r['gpu']==g) for g in [0,1]},rows=rows)
   result['batches'].append(rec);print(json.dumps({k:v for k,v in rec.items() if k!='rows'}),flush=True)
 Path('/tmp/recap_lgbm_agent_profile/profile_batch.json').write_text(json.dumps(result,indent=2))

if __name__=='__main__':main()
