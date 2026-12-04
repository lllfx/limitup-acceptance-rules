"""Read-only short CPU-utilization sample for the independent-queue change."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import time


def snapshot(root):
    status = json.loads((root/'status.json').read_text())
    parents = {v['pid'] for v in status['jobs'].values() if v['status']=='running'}
    rows = {}
    for p in Path('/proc').iterdir():
        if not p.name.isdecimal():
            continue
        try:
            a=(p/'stat').read_text().rsplit(')',1)[1].split()
            rows[int(p.name)] = (int(a[1]), int(a[11])+int(a[12]), int(a[19]))
        except (FileNotFoundError, ProcessLookupError):
            continue
    selected = set(parents)
    while True:
        extra = {pid for pid, (ppid,_,_) in rows.items() if ppid in selected} - selected
        if not extra:
            break
        selected.update(extra)
    cpu = list(map(int, Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
    progress = json.loads((root/'progress.json').read_text())
    return dict(at=dt.datetime.now(dt.timezone.utc).isoformat(), monotonic=time.monotonic(),
                tasks={pid:rows[pid] for pid in selected if pid in rows}, cpu=cpu,
                queue=status.get('queue'), progress=progress)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--seconds',type=float,default=15)
    ap.add_argument('--label',required=True)
    args=ap.parse_args()
    a=snapshot(args.out)
    time.sleep(args.seconds)
    b=snapshot(args.out)
    seconds=b['monotonic']-a['monotonic']
    ticks=0
    for pid, (_, end, start) in b['tasks'].items():
        if pid in a['tasks'] and a['tasks'][pid][2]==start:
            ticks+=end-a['tasks'][pid][1]
    delta=[y-x for x,y in zip(a['cpu'],b['cpu'])]
    report=dict(label=args.label,at=b['at'],seconds=seconds,
                task_cpu_cores_lower_bound=ticks/os.sysconf('SC_CLK_TCK')/seconds,
                host_busy_fraction=1-(delta[3]+delta[4])/sum(delta),host_iowait_fraction=delta[4]/sum(delta),
                task_processes=len(b['tasks']),queue=b['queue'],
                progress_before={k:a['progress'][k] for k in ('single_edits','runs_completed','proposals_evaluated')},
                progress_after={k:b['progress'][k] for k in ('single_edits','runs_completed','proposals_evaluated')},
                note='Short utilization sample; exited processes are excluded. Not a causal throughput speedup measurement.')
    (args.out/('cpu_'+args.label+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
