"""Run freeze_events.py once, unmodified and with default arguments; record provenance."""
from pathlib import Path
import datetime,gzip,hashlib,importlib.metadata,json,os,platform,subprocess,sys,time
repo=Path('/tmp/recap_freeze_events_21f359a');raw=Path('/workspace/public/paper3/data/raw')
out=Path('/workspace/public/paper3/limitup_pilot/events_frozen_001')
deps=Path('/tmp/recap_freeze_events_deps');assert not out.exists()
sys.path.insert(0,str(deps))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
sources={n:sha(repo/n) for n in ['experiments/limitup_pilot/'+n for n in ['freeze_events.py','limitup_pilot.py','alpha158.py']]}
inputs={}
for table in ['daily','stk_limit','limit_list_d','stock_st']:
    for p in sorted((raw/table).glob('*.csv.gz')):
        lab=p.name[:6] if table=='stock_st' else p.name[:8]
        lo,hi=('202001','202512') if table=='stock_st' else ('20200101','20251231')
        if lo<=lab<=hi:
            st=p.stat();inputs[str(p.relative_to(raw))]={'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'sha256':sha(p)}
assert inputs and not any(n.split('/')[-1].startswith('2026') for n in inputs)
manifest=gzip.compress((json.dumps(inputs,indent=2)+'\n').encode(),mtime=0)
env=dict(os.environ);env['PYTHONPATH']=str(deps)+(os.pathsep+env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
command=[sys.executable,str(repo/'experiments/limitup_pilot/freeze_events.py'),'--raw',str(raw),'--out',str(out)]
plan={'commit':commit,'command':command,'source_sha256':sources,'raw_path':str(raw),'raw_files':len(inputs),
      'environment':{'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
                     'packages':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scikit-learn','pyarrow']},
                     'additional_dependency_path':str(deps),'dependency_install':'pyarrow 18.1.0 --no-deps in an isolated temporary target',
                     'thread_env':{n:env.get(n) for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']}},
      'scope':'First freeze_events run only; no model fitting, independent-process comparisons, stress load, C++ or paid calls.'}
write(Path('/tmp/freeze_events_001_plan.json'),plan)
started=utc();t=time.monotonic();log=Path('/tmp/freeze_events_001.terminal.log')
with log.open('x') as fh:p=subprocess.run(command,cwd=repo,env=env,stdout=fh,stderr=subprocess.STDOUT)
record={**plan,'started_at_utc':started,'finished_at_utc':utc(),'elapsed_seconds':time.monotonic()-t,'returncode':p.returncode,
        'sources_unchanged':all(sha(repo/n)==h for n,h in sources.items()),
        'raw_selected_files_stat_unchanged':all((raw/n).stat().st_size==v['bytes'] and (raw/n).stat().st_mtime_ns==v['mtime_ns'] for n,v in inputs.items()),
        'artifacts':{n:{'bytes':(out/n).stat().st_size,'sha256':sha(out/n)} for n in ['events.parquet','events.sha256.json'] if (out/n).exists()}}
write(Path('/tmp/freeze_events_001_execution.json'),record)
if out.exists():
    write(out/'execution.json',record);write(out/'run_plan.json',plan)
    (out/'raw_input_sha256.json.gz').write_bytes(manifest)
    (out/'terminal.log').write_bytes(log.read_bytes())
    (out/'TERMINAL.md').write_text('# freeze_events 首次运行完整终端输出\n\n```text\n'+log.read_text()+'\n```\n')
print('freeze_events completed: exit',p.returncode,'seconds',round(record['elapsed_seconds'],3),'out',str(out),flush=True)
