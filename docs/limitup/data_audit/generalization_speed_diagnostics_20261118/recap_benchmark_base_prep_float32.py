import time,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
import core,fit_dispatch
rows=[]
with threadpool_limits(limits=1):
 for root in ['R1','R2']:
  b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet','/tmp/recap_profile_unused_cache',1,root,model='mlp')
  base=b.matrix([]);width=base.shape[1];cached={}
  for year in [2023,2024,2025]:
   tr,te=b.split[year];cached[year]=fit_dispatch.standardize(base[tr],base[te])
  for exprs in [['rank(fd_amount / float_mv)'],['rank(fd_amount / float_mv)','pct_chg / (1 + open_times)'],['rank(fd_amount / float_mv)','pct_chg / (1 + open_times)','rank(first_secs)']]:
   X=b.matrix(exprs)
   for year in [2023,2024,2025]:
    tr,te=b.split[year];A,B=X[tr],X[te]
    t=time.perf_counter();oldA,oldB=fit_dispatch.standardize(A,B);oldsec=time.perf_counter()-t
    t=time.perf_counter();extraA,extraB=fit_dispatch.standardize(A[:,width:],B[:,width:]);newA=np.column_stack([cached[year][0],extraA]);newB=np.column_stack([cached[year][1],extraB]);newsec=time.perf_counter()-t
    row=dict(root=root,year=year,extra=len(exprs),old_seconds=oldsec,new_seconds=newsec,max_diff=max(float(np.max(np.abs(oldA-newA))),float(np.max(np.abs(oldB-newB)))))
    print(json.dumps(row),flush=True);rows.append(row)
    np.testing.assert_array_equal(oldA.astype(np.float32),newA.astype(np.float32));np.testing.assert_array_equal(oldB.astype(np.float32),newB.astype(np.float32))
Path('/tmp/recap_base_prep_benchmark.json').write_text(json.dumps(rows,indent=2))
