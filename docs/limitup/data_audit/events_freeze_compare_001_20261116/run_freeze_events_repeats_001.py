"""Complete three-process frozen-event comparison; never fit models or read 2026 data."""
from pathlib import Path
import datetime,gzip,hashlib,importlib.metadata,json,os,platform,statistics,subprocess,sys,time

BASE=Path('/workspace/public/paper3/limitup_pilot')
REPO=Path('/tmp/recap_freeze_events_repeat_21f359a')
RAW=Path('/workspace/public/paper3/data/raw')
DEPS=Path('/tmp/recap_freeze_events_deps')
SUMMARY=BASE/'events_freeze_compare_001'
PYTHON='/root/mambaforge/envs/mamba_qlib_26/bin/python'
sys.path.insert(0,str(DEPS))
UTC=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
SHA=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,obj):
    temporary=p.with_suffix(p.suffix+'.tmp')
    temporary.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
    temporary.replace(p)
def sample():
    stat=Path('/proc/stat').read_text().splitlines()[0].split()
    return {'at_utc':UTC(),'loadavg':os.getloadavg(),'cpu_ticks':[int(x) for x in stat[1:]],
            'cpu_pressure':Path('/proc/pressure/cpu').read_text().strip()}
def selected_files():
    result=[]
    for table in ['daily','stk_limit','limit_list_d','stock_st']:
        for p in sorted((RAW/table).glob('*.csv.gz')):
            label=p.name[:6] if table=='stock_st' else p.name[:8]
            lo,hi=('202001','202512') if table=='stock_st' else ('20200101','20251231')
            if lo<=label<=hi:result.append(str(p.relative_to(RAW)))
    return result
def main():
    assert not SUMMARY.exists()
    for number in [2,3]: assert not (BASE/f'events_frozen_{number:03d}').exists()
    SUMMARY.mkdir()
    original=json.loads((BASE/'events_frozen_001/execution.json').read_text())
    old_raw=json.loads(gzip.decompress((BASE/'events_frozen_001/raw_input_sha256.json.gz').read_bytes()))
    files=selected_files()
    assert set(files)==set(old_raw)
    sources={n:SHA(REPO/n) for n in original['source_sha256']}
    assert sources==original['source_sha256']
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()==original['commit']
    write(SUMMARY/'status.json',{'state':'verifying_inputs','at_utc':UTC()})
    raw_manifest={n:{'sha256':SHA(RAW/n),'bytes':(RAW/n).stat().st_size,'mtime_ns':(RAW/n).stat().st_mtime_ns} for n in files}
    assert all(v['sha256']==old_raw[n]['sha256'] for n,v in raw_manifest.items())
    (SUMMARY/'raw_input_sha256.json.gz').write_bytes(gzip.compress((json.dumps(raw_manifest,indent=2)+'\n').encode(),mtime=0))
    env=dict(os.environ)
    env['PYTHONPATH']=str(DEPS)+(os.pathsep+env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    environment={'python':sys.version,'platform':platform.platform(),
                 'packages':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scikit-learn','pyarrow']},
                 'thread_env':{n:env.get(n) for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']},
                 'PYTHONHASHSEED':env.get('PYTHONHASHSEED'),'PYTHONPATH':env['PYTHONPATH']}
    assert environment['packages']==original['environment']['packages']
    assert environment['thread_env']==original['environment']['thread_env']
    cores=sorted(os.sched_getaffinity(0))[:4]
    plan={'source_commit':original['commit'],'source_sha256':sources,'environment':environment,
          'runs':['events_frozen_001','events_frozen_002','events_frozen_003'],
          'scope':'Two additional independent Python processes; default script arguments. Existing first run unchanged.',
          'busy_run':'events_frozen_003',
          'busy_protocol':{'cpus':cores,'cpu_workers':4,'worker_priority':'normal',
                           'affinity':'Freeze process and four synthetic CPU workers share these four CPUs; other host CPUs untouched.',
                           'worker_max_seconds':1800,'monitor_interval_seconds':5},
          'raw_files':len(files),'raw_sha256_equal_first_run':True}
    write(SUMMARY/'plan.json',plan)
    results=[]
    for number in [2,3]:
        out=BASE/f'events_frozen_{number:03d}'
        log=SUMMARY/f'events_frozen_{number:03d}.terminal.log'
        command=[PYTHON,str(REPO/'experiments/limitup_pilot/freeze_events.py'),'--raw',str(RAW),'--out',str(out)]
        workers=[]
        worker_files=[]
        started=UTC(); t=time.monotonic(); monitoring=[]
        try:
            if number==3:
                worker_code='import hashlib,os,sys,time; os.sched_setaffinity(0,set(map(int,sys.argv[1].split(",")))); t=time.monotonic(); b=b"freeze-events-contention"*4096; n=0\nwhile time.monotonic()-t<1800:\n b=hashlib.sha256(b).digest()*3072; n+=1\n'
                for i in range(4):
                    fh=(SUMMARY/f'busy_worker_{i}.log').open('x'); worker_files.append(fh)
                    workers.append(subprocess.Popen([PYTHON,'-c',worker_code,','.join(map(str,cores))],stdout=fh,stderr=subprocess.STDOUT))
                command=['taskset','-c',','.join(map(str,cores))]+command
            with log.open('x') as fh:
                child=subprocess.Popen(command,cwd=REPO,env=env,stdout=fh,stderr=subprocess.STDOUT)
                while True:
                    monitoring.append(sample())
                    write(SUMMARY/'status.json',{'state':'running','run':out.name,'pid':child.pid,'elapsed_seconds':time.monotonic()-t,
                          'busy_workers_running':sum(p.poll() is None for p in workers),'at_utc':UTC()})
                    try: code=child.wait(timeout=5);break
                    except subprocess.TimeoutExpired:pass
            monitoring.append(sample())
            record={**plan,'out':str(out),'command':command,'pid':child.pid,'started_at_utc':started,'finished_at_utc':UTC(),
                    'elapsed_seconds':time.monotonic()-t,'returncode':code,'busy':number==3,
                    'worker_pids':[p.pid for p in workers], 'workers_alive_at_end':sum(p.poll() is None for p in workers),
                    'source_unchanged':all(SHA(REPO/n)==h for n,h in sources.items()),
                    'raw_stat_unchanged':all((RAW/n).stat().st_size==v['bytes'] and (RAW/n).stat().st_mtime_ns==v['mtime_ns'] for n,v in raw_manifest.items()),
                    'artifacts':{n:{'bytes':(out/n).stat().st_size,'sha256':SHA(out/n)} for n in ['events.parquet','events.sha256.json'] if (out/n).exists()}}
            if out.exists():
                write(out/'execution.json',record)
                (out/'terminal.log').write_bytes(log.read_bytes())
                (out/'TERMINAL.md').write_text('# freeze_events 完整终端输出\n\n```text\n'+log.read_text()+'\n```\n')
            write(SUMMARY/f'{out.name}.execution.json',record)
            write(SUMMARY/f'{out.name}.load.json',monitoring)
            results.append(record)
            assert code==0, f'{out.name} failed; retain directory and inspect log'
            assert record['source_unchanged'] and record['raw_stat_unchanged']
            print(out.name,'finished',round(record['elapsed_seconds'],1),'seconds',flush=True)
        finally:
            for p in workers:
                if p.poll() is None:p.terminate()
            for p in workers:
                try:p.wait(timeout=5)
                except subprocess.TimeoutExpired:p.kill();p.wait()
            for fh in worker_files:fh.close()
    write(SUMMARY/'status.json',{'state':'verifying_final_inputs','at_utc':UTC()})
    assert selected_files()==files
    assert all(SHA(RAW/n)==v['sha256'] for n,v in raw_manifest.items())
    records=[json.loads((BASE/f'events_frozen_{n:03d}/events.sha256.json').read_text()) for n in [1,2,3]]
    reference=records[0]
    comparisons=[]
    for number,info in enumerate(records,1):
        cols=info['columns']; basecols=reference['columns']
        comparisons.append({'run':f'events_frozen_{number:03d}','rows':info['rows'],'all':info['all'],
                            'column_hash_mismatches':[c for c in sorted(set(cols)|set(basecols)) if cols.get(c)!=basecols.get(c)],
                            'hold_by_year_equal_first':info['hold_by_year']==reference['hold_by_year'],
                            'metadata_json_equal_first':info==reference,
                            'parquet_sha256':SHA(BASE/f'events_frozen_{number:03d}/events.parquet'),
                            'metadata_file_sha256':SHA(BASE/f'events_frozen_{number:03d}/events.sha256.json')})
    write(SUMMARY/'comparison.json',{'comparisons':comparisons,'raw_sha256_equal_before_after':True,
          'raw_sha256_equal_first_run':True,'completed_at_utc':UTC()})
    write(SUMMARY/'status.json',{'state':'completed','at_utc':UTC(),'comparisons':comparisons})
    print('Three-process comparison completed. Results saved to',SUMMARY,flush=True)

if __name__=='__main__':main()
