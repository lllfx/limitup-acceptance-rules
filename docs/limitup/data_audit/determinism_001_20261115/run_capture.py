"""Run the submitted diagnostic once; capture existing fit returns without extra fits."""
from pathlib import Path
import datetime,gzip,hashlib,importlib.metadata,json,os,platform,runpy,subprocess,sys,time,traceback
repo=Path('/tmp/recap_determinism_4a68b13');base=Path('/workspace/public/paper3/limitup_pilot')
raw=Path('/workspace/public/paper3/data/raw');out=base/'determinism_001';control=base/'determinism_001_execution'
assert not out.exists() and not control.exists();control.mkdir()
utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo).decode().strip()
sources={n:sha(repo/n) for n in ['experiments/limitup_pilot/'+n for n in ['determinism_check.py','limitup_pilot.py','decision_pilot.py','alpha158.py']]}
inputs={}
for table in ['daily','stk_limit','limit_list_d','stock_st']:
    for p in sorted((raw/table).glob('*.csv.gz')):
        lab=p.name[:6] if table=='stock_st' else p.name[:8]
        lo,hi=('202001','202512') if table=='stock_st' else ('20200101','20251231')
        if lo<=lab<=hi:
            st=p.stat();inputs[str(p.relative_to(raw))]={'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'sha256':sha(p)}
assert inputs and not any(n.split('/')[-1].startswith('2026') for n in inputs)
(control/'raw_input_sha256.json.gz').write_bytes(gzip.compress((json.dumps(inputs,indent=2)+'\n').encode(),mtime=0))
sys.path.insert(0,str(repo/'experiments/limitup_pilot'))
import numpy as np
import pandas as pd
import limitup_pilot as lp
from threadpoolctl import threadpool_info
original_fit=lp.fit_predict
calls=[];predictions={};reference_input=None
def frame_hash(frame):return hashlib.sha256(pd.util.hash_pandas_object(frame,index=True).to_numpy().tobytes()).hexdigest()
def capture_fit(*args,**kwargs):
    global reference_input
    kind,cols,tr,te,target=args[:5];seed=kwargs.get('seed',0);i=len(calls)
    mode='default' if i<15 else 'single';repeat=i%3
    assert i<30 and kind=='ret' and target=='next_intraday' and seed==[0,1,2,3,4][(i%15)//3]
    key=f'{mode}_seed{seed}_repeat{repeat}'
    # These are hashes of the same frames that the original function is about to consume.
    fingerprints={'train':frame_hash(tr[['trade_date','ts_code']+cols+[target]]),
                  'test':frame_hash(te[['trade_date','ts_code']+cols+[target]])}
    if reference_input is None:
        reference_input=fingerprints
        tr[['trade_date','ts_code']].to_csv(out/'train_event_keys.csv.gz',index=False,compression={'method':'gzip','mtime':0})
        te[['trade_date','ts_code',target]].to_csv(out/'test_events.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    assert fingerprints==reference_input,'input frame changed between diagnostic fits'
    pools=threadpool_info();started=utc();t=time.monotonic()
    result=original_fit(*args,**kwargs)
    elapsed=time.monotonic()-t
    predictions[key]=result.copy()
    calls.append({'index':i,'key':key,'mode':mode,'seed':seed,'repeat':repeat,'started_at_utc':started,
                  'fit_elapsed_seconds':elapsed,'threadpools_during_fit':pools,'input_fingerprints':fingerprints,
                  'prediction_sha256':hashlib.sha256(result.tobytes()).hexdigest()})
    write(control/'fit_calls.json',calls)
    np.savez_compressed(out/'predictions.npz',**predictions)
    return result
lp.fit_predict=capture_fit
command=[sys.executable,str(repo/'experiments/limitup_pilot/determinism_check.py'),'--raw',str(raw),'--out',str(out)]
environment={'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
             'packages':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scikit-learn','threadpoolctl']},
             'thread_env':{n:os.environ.get(n) for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']},
             'affinity_cpus':len(os.sched_getaffinity(0))}
plan={'commit':commit,'command':command,'source_sha256':sources,'raw_files':len(inputs),'environment':environment,
      'capture_only':'Original script and original fit function are unchanged. A delegating observer saves return arrays, keys, frame fingerprints, per-fit threads and timing. No additional fit or parameter override.',
      'purpose':'Exploratory diagnostic only; no frozen outputs touched and no experiment verdict recomputed.'}
write(control/'run_plan.json',plan)
started=utc();start=time.monotonic();code=0
log=control/'terminal.log'
with log.open('x') as fh:
    oldout,olderr=sys.stdout,sys.stderr;sys.stdout=sys.stderr=fh
    try:
        sys.argv=command[1:]
        runpy.run_path(command[1],run_name='__main__')
    except BaseException:
        code=1;traceback.print_exc()
    finally:
        sys.stdout,sys.stderr=oldout,olderr;lp.fit_predict=original_fit
record={**plan,'returncode':code,'started_at_utc':started,'finished_at_utc':utc(),
        'elapsed_seconds':time.monotonic()-start,'fit_calls':len(calls),
        'sources_unchanged':all(sha(repo/n)==h for n,h in sources.items()),
        'raw_selected_files_stat_unchanged':all((raw/n).stat().st_size==v['bytes'] and (raw/n).stat().st_mtime_ns==v['mtime_ns'] for n,v in inputs.items()),
        'all_fit_inputs_identical':all(c['input_fingerprints']==reference_input for c in calls)}
write(control/'execution.json',record)
if out.exists():
    write(out/'execution.json',record);write(out/'fit_calls.json',calls)
    (out/'terminal.log').write_bytes(log.read_bytes())
    (out/'TERMINAL.md').write_text('# determinism_001 完整终端输出\n\n```text\n'+log.read_text()+'\n```\n')
print('Submitted diagnostic completed: exit',code,'fits',len(calls),'seconds',round(record['elapsed_seconds'],3),'out',str(out),flush=True)
