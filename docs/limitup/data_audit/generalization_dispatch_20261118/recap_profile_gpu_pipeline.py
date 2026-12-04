import os,time,json,resource
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
import core,gpu_models
gpu_models.device_index=lambda *args,**kwargs:0  # Only physical GPU 4 is visible.
rows={}
def timed(name,fn):
 t=time.perf_counter();value=fn();rows[name]=time.perf_counter()-t
 print(name,round(rows[name],4),'sec',flush=True);return value
with threadpool_limits(limits=1):
 b=timed('read_table_and_initialize',lambda:core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet','/tmp/recap_profile_unused_cache',1,'R2',model='mlp'))
 X=timed('build_matrix',lambda:b.matrix([]))
 tr,te=b.split[2025]
 A,y,B=timed('slice_once',lambda:(X[tr],b.y[tr],X[te]))
 print('shapes',A.shape,B.shape,flush=True)
 def prepare():
  lo,hi=np.nanquantile(A,[.01,.99],axis=0)
  med=np.nanmedian(np.clip(A,lo,hi),axis=0);med=np.where(np.isfinite(med),med,0.)
  aa=np.clip(A,lo,hi);aa=np.where(np.isfinite(aa),aa,med)
  bb=np.clip(B,lo,hi);bb=np.where(np.isfinite(bb),bb,med)
  mu,sd=aa.mean(axis=0),aa.std(axis=0);sd=np.where(sd>0,sd,1.)
  return (aa-mu)/sd,(bb-mu)/sd
 aa,bb=timed('preprocessing_once',prepare)
 for k in range(2):
  timed('mlp_batch_graph_'+str(k),lambda:gpu_models.fit_mlp(aa,y,bb,3,'R2'))
 for k in range(2):
  timed('lgbm_ordinary_cuda_'+str(k),lambda:gpu_models.fit_lgbm(A,y,B,3,'R2'))
rows.update(train_rows=len(A),test_rows=len(B),features=A.shape[1],gpu_physical=4,
            peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            purpose='Timing only, no scores, no caches, no proposal selection')
Path('/tmp/recap_profile_gpu_pipeline.json').write_text(json.dumps(rows,indent=2))
