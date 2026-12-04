"""Execute registered amendment 15 once; no changes to numerical code or retries."""
from pathlib import Path
import datetime as dt
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from importlib.metadata import version

SRC=Path('/tmp/recap_generalization_amendment15_001')
CWD=SRC/'experiments/limitup_loop'
BASE=Path('/workspace/public/paper3/limitup_pilot')
RUNS=BASE/'generalization_001/hold_mlp'
OUT=BASE/'generalization_001/checks_amendment15_001'
FROZEN=BASE/'events_frozen_001/events.parquet'
SEALED=BASE/'events_sealed_003/events_sealed.parquet'
REFERENCE=SRC/'docs/limitup/data_audit/generalization_amendment14_transfer_20261118/environment.json'
FILES=['core.py','gpu_models.py','fit_dispatch.py','sealed_eval.py']

def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
    tmp.replace(p)

state={'registration_commit':'a126239','status':'preflight','started_utc':now(),
       'controller_pid':os.getpid(),'steps':[],'automatic_retries':0,
       'scientific_interpretation':False,'sealed_table_read_authorized':False}
def status(**values):
    state.update(values,updated_utc=now())
    write(OUT/'status.json',state)
def run(name,args):
    entry=dict(name=name,command=[sys.executable,'-u',*args],cwd=str(CWD),started_utc=now(),
               stdout=name+'.log',stderr=name+'.stderr.log')
    state['steps'].append(entry)
    status(status=name+'_running')
    with open(OUT/entry['stdout'],'w') as so,open(OUT/entry['stderr'],'w') as se:
        proc=subprocess.Popen(entry['command'],cwd=CWD,env=env,stdout=so,stderr=se,start_new_session=True)
        entry['pid']=proc.pid
        status()
        entry['exitcode']=proc.wait()
    entry['ended_utc']=now()
    status()
    print(name,'exit',entry['exitcode'],flush=True)
    if entry['exitcode']:
        raise RuntimeError(name+'_runtime_failure_no_retry')

if OUT.exists():
    raise SystemExit('Output already exists; refusing automatic restart or overwrite')
OUT.mkdir()
env=os.environ.copy()
for key in list(env):
    if key.startswith('ANTHROPIC_') or key in ['OPENAI_API_KEY','RECAP_LLM_INTERFACE_GUARD']:
        env.pop(key,None)
env.update(PYTHONPATH=str(CWD)+':/tmp/recap_freeze_events_deps',CUDA_VISIBLE_DEVICES='0,1,2,3,4',
           CUDA_DEVICE_ORDER='PCI_BUS_ID',RECAP_GPU_LOCK_DIR=str(BASE/'generalization_001/gpu_locks'),
           CUBLAS_WORKSPACE_CONFIG=':4096:8',JOBLIB_TEMP_FOLDER=str(BASE/'generalization_001/joblib_tmp'),
           PYTHONUNBUFFERED='1')
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    env[key]='1'
status()
try:
    ref=json.loads(REFERENCE.read_text())
    hashes={name:sha(CWD/name) for name in FILES}
    if any(hashes[name]!=ref['source_hashes'][name] for name in FILES):
        raise RuntimeError('numerical_code_hash_mismatch')
    packages={name:version(name) for name in ref['packages']}
    if packages!=ref['packages']:
        raise RuntimeError('registered_environment_package_mismatch')
    frozen_sha=sha(FROZEN)
    if frozen_sha!=ref['frozen_table_sha256']:
        raise RuntimeError('frozen_development_table_hash_mismatch')
    snapshots={str(f.relative_to(RUNS)):sha(f) for pattern in ['loop_*/summary.json','loop_*/ledger.jsonl']
               for f in sorted(RUNS.glob(pattern))}
    if len(snapshots)!=80:
        raise RuntimeError('expected_40_summaries_and_40_ledgers')
    environment=dict(python=sys.version,source_commit='a126239',packages=packages,
                     source_hashes=hashes,reference_environment=str(REFERENCE),
                     reference_environment_sha256=sha(REFERENCE),four_numerical_hashes_identical=True,
                     frozen_table_sha256=frozen_sha,allowed_gpus=[0,1,2,3,4],
                     environment_settings={k:env[k] for k in ['PYTHONPATH','CUDA_VISIBLE_DEVICES','CUDA_DEVICE_ORDER',
                         'RECAP_GPU_LOCK_DIR','CUBLAS_WORKSPACE_CONFIG','JOBLIB_TEMP_FOLDER','OMP_NUM_THREADS',
                         'OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']},
                     api_keys_recorded=False,api_calls=False)
    write(OUT/'environment.json',environment)
    write(OUT/'input_ledger_sha256_before.json',snapshots)
    status(status='preflight_passed')
    run('audit_hold_mlp',['audit_loop.py','--runs',str(RUNS),'--table',str(FROZEN),
                         '--cache',str(RUNS/'cache'),'--ordered-ids','--task','hold','--fit','mlp','--refit','6'])
    log=(OUT/'audit_hold_mlp.log').read_text()
    ledger=re.search(r'(\d+) ledgers replayed, (\d+) failed checks',log)
    refit=re.search(r'level 3: (\d+) models refitted from scratch; largest per-event loss difference ([\deE.+-]+)',log)
    level2=re.search(r'level 2: (\d+) evaluated proposals recomputed from cached losses, (\d+) without cache files',log)
    passed=bool(ledger and refit and level2 and int(ledger[1])==40 and int(ledger[2])==0
                and int(refit[1])==6 and math.isfinite(float(refit[2])) and float(refit[2])<=1e-9
                and int(level2[2])==0)
    gate=dict(checked_utc=now(),audit_exitcode=state['steps'][-1]['exitcode'],
              ledgers=int(ledger[1]) if ledger else None,failures=int(ledger[2]) if ledger else None,
              refitted_models=int(refit[1]) if refit else None,
              max_per_event_difference=float(refit[2]) if refit else None,
              tolerance=1e-9,missing_cache_files=int(level2[2]) if level2 else None,
              evaluated_proposals=int(level2[1]) if level2 else None,
              passed=passed,decision_uses_only_development_data=True)
    write(OUT/'audit_gate.json',gate)
    if not passed:
        raise RuntimeError('development_audit_gate_failed_no_sealed_read')
    status(status='development_audit_passed',sealed_table_read_authorized=True)
    cache=OUT/'transfer_cache/hold_mlp'
    cache.mkdir(parents=True)
    if any(cache.iterdir()):raise RuntimeError('new_transfer_cache_not_empty')
    write(OUT/'transfer_preflight.json',dict(checked_utc=now(),audit_gate=str(OUT/'audit_gate.json'),
          sealed_table_sha256=sha(SEALED),sealed_meta_sha256=sha(SEALED.parent/'events_sealed.json'),
          empty_cache_verified=True,initial_cache_files=0,new_cache=str(cache),
          n_jobs=5,outer_jobs=1,inner_seed_jobs=5,source_hashes={f:sha(CWD/f) for f in FILES}))
    run('transfer_hold_mlp',['sealed_eval.py','--table',str(SEALED),'--runs',str(RUNS),
                            '--cache',str(cache),'--out',str(OUT/'transfer_hold_mlp.json'),
                            '--task','hold','--fit','mlp','--n-jobs','5'])
    result=json.loads((OUT/'transfer_hold_mlp.json').read_text())
    if (result['task'],result['fit'],len(result['runs']))!=('hold','mlp',40):
        raise RuntimeError('transfer_output_schema_incomplete_no_retry')
    if result.get('registered_sealed_evaluation') is not False:
        raise RuntimeError('transfer_must_be_descriptive_only')
    status(status='completed_descriptive_transfer_uninterpreted',ended_utc=now())
except BaseException as exc:
    status(status='stopped_no_retry',error_type=type(exc).__name__,reason=str(exc),ended_utc=now())
    print('STOP',type(exc).__name__,str(exc),flush=True)
finally:
    final_hashes={f:sha(CWD/f) for f in FILES}
    write(OUT/'source_hashes_after.json',final_hashes)
    if 'snapshots' in globals():
        after={name:sha(RUNS/name) for name in snapshots}
        write(OUT/'input_preservation.json',dict(ledger_summaries_unchanged=after==snapshots,
              source_code_unchanged=final_hashes==hashes,frozen_table_unchanged=sha(FROZEN)==frozen_sha))
    cache=OUT/'transfer_cache/hold_mlp'
    if cache.exists():
        write(OUT/'transfer_cache_sha256.json',{p.name:sha(p) for p in sorted(cache.glob('*.npy'))})
    print(json.dumps(state,ensure_ascii=False),flush=True)
sys.exit(0 if state['status']=='completed_descriptive_transfer_uninterpreted' else 1)
