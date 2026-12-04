import os,time,json,importlib.util
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
import core
spec=importlib.util.spec_from_file_location('original_cpu_core','/tmp/recap_generalization_5357eb1/experiments/limitup_loop/core.py')
original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
rng=np.random.default_rng(3107)
X=rng.normal(size=(40000,158));y=(X[:,0]+X[:,1]*X[:,2]+.3*rng.normal(size=len(X))>0).astype(float)
X[::25,7]=np.nan
results={}
for name in ['lgbm','mlp']:
 entries=[]
 for backend,module in [('cpu_original',original),('gpu_amended',core)]:
  ts=[];pred=[]
  for rep in range(3):
   t=time.monotonic()
   p=module._fit(X[:30000],y[:30000],X[30000:],3,name)
   ts.append(time.monotonic()-t);pred.append(p)
   print(name,backend,rep,ts[-1],flush=True)
  ll=lambda p:-(y[30000:]*np.log(p)+(1-y[30000:])*np.log(1-p))
  entries.append(dict(backend=backend,seconds=ts,median_seconds=float(np.median(ts)),max_same_seed_loss_difference=float(max(np.abs(ll(pred[0])-ll(x)).max() for x in pred))))
 results[name]=dict(entries=entries,observed_median_speed_ratio=entries[0]['median_seconds']/entries[1]['median_seconds'],identical_estimator_implementation=False)
Path('/tmp/recap_lightgbm_cuda_build_001/synthetic_benchmark_opencl.json').write_text(json.dumps(dict(synthetic_only=True,rows=40000,features=158,train_rows=30000,results=results,note='OpenCL double-precision gradients and PyTorch CUDA graphs are pre-run implementation revisions, not bitwise-equivalent sklearn fits.'),indent=2)+'\n')
print(json.dumps(results,indent=2),flush=True)
