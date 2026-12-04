import os,time,json,contextlib
from pathlib import Path
import numpy as np
import torch
from threadpoolctl import threadpool_limits
import core,gpu_models,fit_dispatch

out=Path('/tmp/recap_mlp_agent_profile');out.mkdir(exist_ok=True)
gpu_models.device_index=lambda *a,**kw:0
rows=[]
for year in [2023,2025]:
 with threadpool_limits(limits=1):
  t=time.perf_counter();b=core.Bench('/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet',str(out/'unused_cache'),1,'R2',model='mlp');setup=time.perf_counter()-t
  t=time.perf_counter();X=b.matrix([]);matrix=time.perf_counter()-t
  tr,te=b.split[year];t=time.perf_counter();A,B=X[tr],X[te];slicing=time.perf_counter()-t
  t=time.perf_counter();A,B=fit_dispatch.standardize(A,B);prep=time.perf_counter()-t
  t=time.perf_counter()
  with fit_dispatch.SharedInputs() as shared:
   Ash,ys,Bsh=shared.share(A),shared.share(b.y[tr]),shared.share(B)
   sharing=time.perf_counter()-t
   fits=[]
   for seed in [0,1,2]:
    t=time.perf_counter();p=gpu_models.fit_mlp(Ash,ys,Bsh,seed);elapsed=time.perf_counter()-t;fits.append(elapsed)
   row=dict(year=year,n_train=len(A),n_test=len(B),d=A.shape[1],sgd_steps_per_fit=20*((len(A)+511)//512),bench_setup_seconds=setup,matrix_seconds=matrix,slice_seconds=slicing,standardization_seconds=prep,sharing_seconds=sharing,fit_seconds=fits)
   rows.append(row);print(json.dumps(row),flush=True)
   if year==2025:
    t=time.perf_counter()
    with torch.profiler.profile(activities=[torch.profiler.ProfilerActivity.CPU,torch.profiler.ProfilerActivity.CUDA],record_shapes=False,profile_memory=False,with_stack=False) as prof:
     p=gpu_models.fit_mlp(Ash,ys,Bsh,3)
    row['profiled_seconds']=time.perf_counter()-t
    avgs=prof.key_averages()
    (out/'torch_cpu_table.txt').write_text(avgs.table(sort_by='self_cpu_time_total',row_limit=40))
    (out/'torch_cuda_table.txt').write_text(avgs.table(sort_by='cuda_time_total',row_limit=40))
    cuda_events=[e for e in prof.events() if e.device_type==torch.autograd.DeviceType.CUDA]
    intervals=sorted((e.time_range.start,e.time_range.end) for e in cuda_events)
    merged=[]
    for a,z in intervals:
     if merged and a<=merged[-1][1]:merged[-1][1]=max(merged[-1][1],z)
     else:merged.append([a,z])
    row['profile_cuda_kernel_events']=len(cuda_events)
    row['profile_cuda_busy_seconds']=sum(z-a for a,z in merged)/1e6
    row['profile_cuda_span_seconds']=(merged[-1][1]-merged[0][0])/1e6 if merged else 0
    row['profile_cpu_self_seconds']=sum(e.self_cpu_time_total for e in avgs)/1e6
    print(json.dumps({k:v for k,v in row.items() if k.startswith('profile')}),flush=True)
(out/'mlp_profile.json').write_text(json.dumps(rows,indent=2))
