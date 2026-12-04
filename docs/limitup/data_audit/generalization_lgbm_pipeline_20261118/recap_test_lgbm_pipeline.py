import hashlib,json,time
from pathlib import Path
import numpy as np
import lightgbm as lgb,lightgbm.sklearn as sk
import gpu_models
gpu_models.device_index=lambda *a,**k:0
original=sk.train
rng=np.random.default_rng(721);X=rng.normal(size=(4000,40));y=(X[:,0]+X[:,1]*.5>0).astype(int)
X[::13,5]=np.nan
captured=[]
def capture(*args,**kwargs):
 data=kwargs.get('train_set',args[1] if len(args)>1 else None)
 result=original(*args,**kwargs)
 f=Path('/tmp/recap_pipeline_dataset_%d.bin'%len(captured))
 if f.exists():raise RuntimeError('preserve prior diagnostic')
 data.save_binary(str(f));captured.append((hashlib.sha256(f.read_bytes()).hexdigest(),dict(result.params)))
 return result
sk.train=capture
params={k:v for k,v in gpu_models.LGBM_CONFIG.items() if k not in ('implementation','version')}
params.update(random_state=3,gpu_device_id=0,verbose=-1)
m=lgb.LGBMClassifier(**params)
with gpu_models.gpu_slot(0):p=m.fit(X[:3000],y[:3000]).predict_proba(X[3000:])[:,1]
q=gpu_models.fit_lgbm(X[:3000],y[:3000],X[3000:],3)
assert sk.train is capture
assert captured[0]==captured[1],captured
assert ((q>.5)==y[3000:]).mean()>.9
result=dict(dataset_binary_identical=captured[0][0]==captured[1][0],native_parameters_identical=captured[0][1]==captured[1][1],
 max_prediction_difference=float(np.abs(p-q).max()),implementation='same sklearn estimator/native train, CPU Dataset.construct moved before GPU lock')
print(json.dumps(result,indent=2),flush=True)
Path('/tmp/recap_lgbm_pipeline_equivalence.json').write_text(json.dumps(result,indent=2))
