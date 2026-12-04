import time,json
from pathlib import Path
import numpy as np
import gpu_models as old
import recap_mlp_epoch_graph as new
old.device_index=lambda *a,**k:0
new.device_index=lambda *a,**k:0
rows=[]
for n,d in [(1137,12),(30000,158),(69841,177)]:
 rng=np.random.default_rng(121);A=rng.normal(size=(n,d));B=rng.normal(size=(1000,d));y=(A[:,0]+A[:,1]>0).astype(float)
 preds=[];times=[]
 for name,fn in [('batch',old.fit_mlp),('epoch',new.fit_mlp_epoch),('epoch_repeat',new.fit_mlp_epoch)]:
  t=time.perf_counter();p=fn(A,y,B,3);elapsed=time.perf_counter()-t
  preds.append(p);times.append(elapsed)
  print(n,d,name,round(elapsed,4),'max difference',float(np.max(np.abs(p-preds[0]))),flush=True)
 np.testing.assert_array_equal(preds[0],preds[1]);np.testing.assert_array_equal(preds[1],preds[2])
 rows.append(dict(rows=n,features=d,times=times,bitwise_equal=True))
Path('/tmp/recap_epoch_graph_equivalence.json').write_text(json.dumps(rows,indent=2))
