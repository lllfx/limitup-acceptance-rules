"""Sample OS counters; no model or market-data access."""
from pathlib import Path
import collections,datetime,json,os,time
root=Path('/workspace/public/paper3/limitup_pilot/stage1_v2_szmain_001')
parent=2713973
children=(Path('/proc')/str(parent)/'task'/str(parent)/'children').read_text().split()
found=[]
for pid in children:
    p=Path('/proc')/pid
    cmd=(p/'cmdline').read_text().replace('\x00',' ')
    if '/experiments/limitup_pilot/' not in cmd:continue
    getcpu=lambda:sum(int(x) for x in (p/'stat').read_text().split()[13:15])/os.sysconf('SC_CLK_TCK')
    start=time.monotonic();cpu=getcpu();time.sleep(3)
    elapsed=time.monotonic()-start;spent=getcpu()-cpu
    status=dict(s.split(':',1) for s in (p/'status').read_text().splitlines() if ':' in s)
    states=collections.Counter();waits=collections.Counter()
    for thread in (p/'task').iterdir():
        try:
            states[(thread/'stat').read_text().split()[2]]+=1
            waits[(thread/'wchan').read_text().strip()]+=1
        except FileNotFoundError:pass
    found.append({'pid':int(pid),'command':cmd,'sample_wall_seconds':elapsed,'sample_cpu_seconds':spent,
                  'equivalent_busy_cpu_cores':spent/elapsed,'status':{k:status.get(k,'').strip() for k in ['State','VmRSS','VmSwap','Threads','Cpus_allowed_list']},
                  'thread_states':dict(states),'thread_wait_channels':dict(waits)})
paths=['/sys/fs/cgroup/cpu.max','/sys/fs/cgroup/cpu.stat','/proc/pressure/cpu','/proc/pressure/memory','/proc/loadavg']
record={'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'processes':found,
        'host_cgroup_counters':{n:Path(n).read_text() for n in paths},
        'caveat':'A short OS sample diagnoses liveness only; no speedup benchmark or causal performance attribution.'}
(root/'runtime_diagnostics.json').write_text(json.dumps(record,indent=2)+'\n')
print('Read-only runtime diagnostic saved.')
