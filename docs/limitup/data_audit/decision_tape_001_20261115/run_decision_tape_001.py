"""Run exactly the registered command once, with original settings and captured provenance."""
from pathlib import Path
import csv,datetime,hashlib,json,os,subprocess,time,sys,importlib.metadata,platform
repo=Path('/tmp/recap_decision_tape_cc5644c')
raw=Path('/workspace/public/paper3/data/raw')
base=Path('/workspace/public/paper3/limitup_pilot')
fills=base/'tick_tape_validation_004_r4_001/fills.csv'
out=base/'decision_tape_001'
assert not out.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
fills_hash=sha(fills)
expected=json.loads((repo/'docs/limitup/data_audit/limit_tape_r4_001_20261115/external_artifacts.json').read_text())['r4_fills']['sha256']
assert fills_hash==expected
names=['experiments/limitup_tick/decision_tape.py','experiments/limitup_pilot/decision_pilot.py','experiments/limitup_pilot/limitup_pilot.py','experiments/limitup_pilot/alpha158.py','docs/limitup/STAGE2B_TAPE_PLAN_20261115.md']
source_hashes={n:sha(repo/n) for n in names}
# Limit all raw-file content reads to the script's frozen 2020-2025 input window.
inputs={}
for table in ['daily','stk_limit','limit_list_d','stock_st']:
 for p in sorted((raw/table).glob('*.csv.gz')):
  label=p.name[:6] if table=='stock_st' else p.name[:8]
  lower,upper=('202001','202512') if table=='stock_st' else ('20200101','20251231')
  if lower<=label<=upper:
   st=p.stat();inputs[str(p.relative_to(raw))]={'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'sha256':sha(p)}
assert inputs and not any(p.split('/')[-1].startswith('2026') for p in inputs)
python=sys.executable
command=[python,str(repo/'experiments/limitup_tick/decision_tape.py'),'--raw',str(raw),'--fills',str(fills),'--out',str(out),'--test-years','2023']
start=time.monotonic();started=datetime.datetime.now(datetime.timezone.utc).isoformat()
with Path('/tmp/decision_tape_001_terminal.log').open('x') as log:
 result=subprocess.run(command,cwd=repo/'experiments/limitup_tick',stdout=log,stderr=subprocess.STDOUT)
record={'command':command,'returncode':result.returncode,'elapsed_seconds':time.monotonic()-start,'started_at_utc':started,'finished_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo).decode().strip(),'fills_path':str(fills),'fills_sha256':fills_hash,'fills_unchanged':sha(fills)==fills_hash,'source_sha256':source_hashes,'sources_unchanged':all(sha(repo/n)==h for n,h in source_hashes.items()),'raw_path':str(raw),'raw_files':len(inputs),'raw_selected_files_stat_unchanged':all((raw/n).stat().st_size==v['bytes'] and (raw/n).stat().st_mtime_ns==v['mtime_ns'] for n,v in inputs.items()),'environment':{'python':sys.version,'executable':python,'platform':platform.platform(),'packages':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scikit-learn']},'thread_env':{n:os.environ.get(n) for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']},'affinity_cpus':len(os.sched_getaffinity(0))},'first_real_run':True,'extra_model_seed_cost_or_threshold_options':False}
if out.exists():
 (out/'execution.json').write_text(json.dumps(record,indent=2)+'\n')
 import gzip
 (out/'raw_input_sha256.json.gz').write_bytes(gzip.compress((json.dumps(inputs,indent=2)+'\n').encode(),mtime=0))
 (out/'terminal.log').write_bytes(Path('/tmp/decision_tape_001_terminal.log').read_bytes())
print('Registered decision run completed: exit',result.returncode,'seconds',round(record['elapsed_seconds'],3),'out',str(out))
