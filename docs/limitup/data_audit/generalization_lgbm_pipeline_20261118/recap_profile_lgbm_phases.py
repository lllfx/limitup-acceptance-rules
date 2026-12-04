import time,json
from pathlib import Path
from threadpoolctl import threadpool_limits
import core,gpu_models,lightgbm as lgb
import lightgbm.sklearn as sk
b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet','/tmp/recap_profile_unused_cache',1,'R2',model='lgbm')
X=b.matrix([]);tr,te=b.split[2025]
Xtr,y,Xte=X[tr],b.y[tr],X[te]
original=sk.train;rows=[]
def wrapped(*args,**kwargs):
 data=kwargs.get('train_set',args[1] if len(args)>1 else None)
 t=time.perf_counter();data.construct();construction=time.perf_counter()-t
 t=time.perf_counter()
 with gpu_models.gpu_slot(0):
  wait=time.perf_counter()-t;t=time.perf_counter();result=original(*args,**kwargs);training=time.perf_counter()-t
 rows.append(dict(dataset_construction_seconds=construction,lock_wait_seconds=wait,training_seconds=training))
 return result
sk.train=wrapped
params={k:v for k,v in gpu_models.LGBM_CONFIG.items() if k not in ('implementation','version')}
params.update(random_state=3,gpu_device_id=0,verbose=-1)
with threadpool_limits(limits=1):
 for i in range(2):
  t=time.perf_counter();m=lgb.LGBMClassifier(**params).fit(Xtr,y);m.predict_proba(Xte)
  rows[-1]['total_seconds']=time.perf_counter()-t;print(json.dumps(rows[-1]),flush=True)
Path('/tmp/recap_profile_lgbm_phases.json').write_text(json.dumps(rows,indent=2))
