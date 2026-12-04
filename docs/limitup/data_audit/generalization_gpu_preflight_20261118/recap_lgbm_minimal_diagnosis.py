import json,time
import numpy as np
import lightgbm as lgb
from pathlib import Path

rng=np.random.default_rng(29)
X=rng.normal(size=(2200,16));y=(X[:,0]+X[:,1]-.4*X[:,2]>0).astype(int)
X[::19,4]=np.nan
rows=[]
for device,quant in [('cpu',False),('cpu',True),('cuda',False),('cuda',True)]:
    print('\nCASE',device,'quantized',quant,flush=True)
    params=dict(n_estimators=30,num_leaves=15,min_child_samples=50,
                learning_rate=.05,reg_lambda=1.,colsample_bytree=.8,
                n_jobs=1,random_state=3,device_type=device,verbosity=1)
    if device=='cuda':params['gpu_device_id']=1
    if quant:params.update(use_quantized_grad=True,num_grad_quant_bins=4,
                           stochastic_rounding=False,quant_train_renew_leaf=True)
    t=time.monotonic()
    try:
        m=lgb.LGBMClassifier(**params).fit(X[:1600],y[:1600])
        p=m.predict_proba(X[1600:])[:,1]
        row=dict(device=device,quantized=quant,trees=m.booster_.num_trees(),
                 accuracy=float(((p>.5)==y[1600:]).mean()),
                 prediction_min=float(p.min()),prediction_max=float(p.max()),
                 seconds=time.monotonic()-t)
    except Exception as e:row=dict(device=device,quantized=quant,error=repr(e))
    rows.append(row);print(json.dumps(row),flush=True)
Path('/tmp/recap_lgbm_minimal_diagnosis.json').write_text(json.dumps(rows,indent=2))
