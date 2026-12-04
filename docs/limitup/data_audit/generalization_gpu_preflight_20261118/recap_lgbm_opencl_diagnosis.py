import json,time
from pathlib import Path
import numpy as np
import lightgbm as lgb
rng=np.random.default_rng(29)
X=rng.normal(size=(2200,16));y=(X[:,0]+X[:,1]-.4*X[:,2]>0).astype(int)
X[::19,4]=np.nan
rows=[];preds=[]
for i in range(4):
    t=time.monotonic()
    m=lgb.LGBMClassifier(n_estimators=200,num_leaves=15,min_child_samples=50,
            learning_rate=.05,reg_lambda=1.,colsample_bytree=.8,n_jobs=1,random_state=3,
            device_type='gpu',gpu_platform_id=0,gpu_device_id=1,gpu_use_dp=True,verbosity=1)
    m.fit(X[:1600],y[:1600]);p=m.predict_proba(X[1600:])[:,1];preds.append(p)
    loss=lambda a:-(y[1600:]*np.log(a)+(1-y[1600:])*np.log(1-a))
    row=dict(iteration=i,trees=m.booster_.num_trees(),accuracy=float(((p>.5)==y[1600:]).mean()),
             max_prediction_diff=float(np.abs(p-preds[0]).max()),
             max_loss_diff=float(np.abs(loss(p)-loss(preds[0])).max()),seconds=time.monotonic()-t)
    rows.append(row);print(json.dumps(row),flush=True)
Path('/tmp/recap_lgbm_opencl_diagnosis.json').write_text(json.dumps(rows,indent=2))
