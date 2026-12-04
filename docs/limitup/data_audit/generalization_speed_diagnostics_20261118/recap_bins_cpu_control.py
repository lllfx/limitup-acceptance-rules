import json,tempfile,time,hashlib
from pathlib import Path
import numpy as np
import lightgbm as lgb,lightgbm.sklearn as sk
from threadpoolctl import threadpool_limits
import core,gpu_models
b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet','/tmp/recap_profile_unused_cache',1,'R1',model='lgbm')
X=b.matrix(['rank(fd_amount / float_mv)']);tr,te=b.split[2023];A,y,B=X[tr],b.y[tr],X[te]
original=sk.train
with tempfile.TemporaryDirectory(prefix='recap_cpu_bins_') as tmp,threadpool_limits(limits=1):
 file=tmp+'/data.bin';params={k:v for k,v in gpu_models.LGBM_CONFIG.items() if k not in ('implementation','version')}
 params.update(random_state=0,gpu_device_id=0,verbose=-1)
 models=[];preds=[];meta=[]
 for mode in ['raw','binary','raw_repeat','binary_repeat']:
  def capture(*args,**kwargs):
   data=kwargs['train_set']
   if mode=='raw':
    data.construct();data.save_binary(file)
   if mode.startswith('binary'):
    data=lgb.Dataset(file,params=data.params.copy()).construct();kwargs['train_set']=data
   result=original(*args,**kwargs);meta.append(dict(mode=mode,dataset_params=data.params,native_params=result.params));return result
  sk.train=capture
  m=lgb.LGBMClassifier(**params).fit(A,y);models.append(m);preds.append(m.predict_proba(B)[:,1])
 for i,mode in enumerate(['raw','binary','raw_repeat','binary_repeat']):
  print(json.dumps(dict(mode=mode,max_diff=float(np.max(np.abs(preds[0]-preds[i]))),trees=len(models[i].booster_.dump_model()['tree_info']))),flush=True)
 Path('/tmp/recap_bins_cuda_control.json').write_text(json.dumps(meta,indent=2,default=str))
 params.update(device_type='cpu')
 preds=[]
 for mode in ['raw','binary']:
  def capture(*args,**kwargs):
   if mode=='binary':kwargs['train_set']=lgb.Dataset(file,params=kwargs['train_set'].params.copy()).construct()
   return original(*args,**kwargs)
  sk.train=capture;m=lgb.LGBMClassifier(**params).fit(A,y);preds.append(m.predict_proba(B)[:,1])
 print('CPU_MAX_DIFF',float(np.max(np.abs(preds[0]-preds[1]))),flush=True)
