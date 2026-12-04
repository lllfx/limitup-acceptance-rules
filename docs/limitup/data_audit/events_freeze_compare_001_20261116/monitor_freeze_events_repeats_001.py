"""Record CPU contention without touching market inputs or frozen code."""
from pathlib import Path
import datetime,json,os,time

root=Path('/workspace/public/paper3/limitup_pilot/events_freeze_compare_001')
cores=sorted(os.sched_getaffinity(0))[:4]
samples=[]
marker=('freeze-events-'+'contention').encode()
def usage(pid):
    fields=(Path('/proc')/str(pid)/'stat').read_text().rsplit(')',1)[1].split()
    return {'utime_ticks':int(fields[11]),'stime_ticks':int(fields[12]),'affinity':sorted(os.sched_getaffinity(int(pid)))}
start=time.monotonic()
while time.monotonic()-start<2400:
    state=json.loads((root/'status.json').read_text())
    if state.get('run')=='events_frozen_003' and state['state']=='running':
        workers={}
        for proc in Path('/proc').iterdir():
            if not proc.name.isdigit():continue
            try:
                if marker in (proc/'cmdline').read_bytes():workers[proc.name]=usage(proc.name)
            except (FileNotFoundError,ProcessLookupError,PermissionError):pass
        cpu={line.split()[0]:list(map(int,line.split()[1:])) for line in Path('/proc/stat').read_text().splitlines() if line.split()[0] in {f'cpu{x}' for x in cores}}
        try:child=usage(state['pid'])
        except (FileNotFoundError,ProcessLookupError):child=None
        samples.append({'at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':state['elapsed_seconds'],'workers':workers,'freeze_process':child,'selected_cpu_ticks':cpu})
        tmp=root/'busy_cpu_samples.json.tmp'
        tmp.write_text(json.dumps({'clock_ticks_per_second':os.sysconf('SC_CLK_TCK'),'cpus':cores,'samples':samples},indent=2)+'\n')
        tmp.replace(root/'busy_cpu_samples.json')
    if state['state']=='completed':break
    time.sleep(5)
print('CPU monitoring completed; busy-run samples:',len(samples),flush=True)
