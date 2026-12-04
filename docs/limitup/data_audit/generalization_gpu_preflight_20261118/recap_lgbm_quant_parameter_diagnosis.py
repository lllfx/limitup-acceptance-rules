import json
import numpy as np
import lightgbm as lgb
from pathlib import Path

rng=np.random.default_rng(29)
X=rng.normal(size=(2200,16));y=(X[:,0]+X[:,1]-.4*X[:,2]>0).astype(int)
rows=[]
cases=[('defaults',{}),('deterministic_rounding',{'stochastic_rounding':False}),
       ('renew_leaf',{'quant_train_renew_leaf':True}),
       ('no_minimum',{'min_child_samples':1,'min_child_weight':0.,'reg_lambda':0.}),
       ('one_gpu',{'num_gpu':1}),('float32',{})]
for name,extra in cases:
    params=dict(n_estimators=10,n_jobs=1,random_state=3,device_type='cuda',gpu_device_id=1,
                use_quantized_grad=True,verbosity=-1)
    params.update(extra)
    data=X.astype(np.float32) if name=='float32' else X
    m=lgb.LGBMClassifier(**params).fit(data[:1600],y[:1600])
    p=m.predict_proba(data[1600:])[:,1]
    row=dict(case=name,trees=m.booster_.num_trees(),accuracy=float(((p>.5)==y[1600:]).mean()),
             prediction_min=float(p.min()),prediction_max=float(p.max()))
    rows.append(row);print(json.dumps(row),flush=True)
Path('/tmp/recap_lgbm_quant_parameter_diagnosis.json').write_text(json.dumps(rows,indent=2))
