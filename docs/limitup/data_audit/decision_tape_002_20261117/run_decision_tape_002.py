from pathlib import Path
import concurrent.futures,datetime,gzip,hashlib,importlib.metadata,json,os,subprocess,sys,time
import pandas as pd
BASE=Path('/workspace/public/paper3/limitup_pilot');REPO=Path('/tmp/recap_stage_B_808561d');RAW=Path('/workspace/public/paper3/data/raw')
OUT=BASE/'decision_tape_002';INPUT=BASE/'decision_tape_inputs_002'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert not OUT.exists() and not INPUT.exists();INPUT.mkdir()
inputs=[BASE/f'tick_tape_{year}_001_validation/fills.csv' for year in [2024,2025]]
frames=[]; source=[]
for year,p in zip([2024,2025],inputs):
 f=pd.read_csv(p,dtype={'trade_date':str,'ts_code':str},keep_default_na=False)
 assert f.trade_date.str.startswith(str(year)).all() and f.trade_date.max()<='20251231'
 assert f.columns.tolist()==(frames[0].columns.tolist() if frames else f.columns.tolist())
 # Supplied files were independently reproduced; pin them against those independent copies.
 review=BASE/('tick_tape_2024_001_review_001' if year==2024 else 'tick_tape_2025_001_review_001b')
 assert sha(p)==sha(review/'validation/fills.csv')
 frames.append(f);source.append({'year':year,'path':str(p),'sha256':sha(p),'rows':len(f)})
f=pd.concat(frames,ignore_index=True)
assert not f.duplicated(['trade_date','ts_code','latency_ms']).any()
assert set(f.latency_ms)=={10,50,200,1000} and f.filled.isin([-1,0,1]).all()
assert (f.groupby(['trade_date','ts_code']).size()==4).all()
merged=INPUT/'fills_2024_2025.csv';f.to_csv(merged,index=False,lineterminator='\n')
write(INPUT/'merge_manifest.json',{'sources':source,'output':str(merged),'sha256':sha(merged),'rows':len(f),'stock_days':len(f)//4,'sorting':'Concatenate original 2024 then 2025; preserve within-year rows','new_exclusions':False})
old=json.loads(gzip.decompress((BASE/'decision_tape_001/raw_input_sha256.json.gz').read_bytes()))
assert len(old)==4437
assert all(n.split('/')[1].split('.')[0]<='20251231' for n in old)
def fingerprint(n):
 p=RAW/n; st=p.stat();return n,{'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'sha256':sha(p)}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:raw=dict(pool.map(fingerprint,old))
(INPUT/'raw_input_sha256.json.gz').write_bytes(gzip.compress((json.dumps(raw,indent=2)+'\n').encode(),mtime=0))
files=['experiments/limitup_tick/decision_tape.py','experiments/limitup_pilot/decision_pilot.py','experiments/limitup_pilot/limitup_pilot.py','experiments/limitup_pilot/alpha158.py','docs/limitup/STAGE2B_TAPE_PLAN_20261115.md']
sources={n:sha(REPO/n) for n in files};prior=json.loads((BASE/'decision_tape_001/execution.json').read_text())
assert all(sources[n]==prior['source_sha256'][n] for n in files)
command=[sys.executable,str(REPO/'experiments/limitup_tick/decision_tape.py'),'--raw',str(RAW),'--fills',str(merged),'--out',str(OUT),'--test-years','2024,2025']
plan={'command':command,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),'source_sha256':sources,'same_frozen_sources_as_2023':True,'merged_fills_sha256':sha(merged),'merge_manifest':str(INPUT/'merge_manifest.json'),'raw_files':len(raw),'raw_path':str(RAW),'raw_manifest_sha256':sha(INPUT/'raw_input_sha256.json.gz'),'raw_sha256_match_previous_2023_run':all(raw[n]['sha256']==v['sha256'] for n,v in old.items()),'extra_model_seed_cost_or_threshold_options':False,'python':sys.version,'packages':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scikit-learn']}}
write(INPUT/'run_plan.json',plan)
t=time.monotonic();started=utc()
env=dict(os.environ);env['PYTHONPATH']='/tmp/recap_freeze_events_deps'
with (INPUT/'terminal.log').open('x') as log:
 child=subprocess.Popen(command,cwd=REPO/'experiments/limitup_tick',env=env,stdout=log,stderr=subprocess.STDOUT)
 write(INPUT/'status.json',{'state':'running','pid':child.pid,'started_at_utc':started})
 code=child.wait()
record={**plan,'returncode':code,'started_at_utc':started,'finished_at_utc':utc(),'seconds':time.monotonic()-t,'sources_unchanged':all(sha(REPO/n)==h for n,h in sources.items()),'merged_fills_unchanged':sha(merged)==plan['merged_fills_sha256'],'source_fills_unchanged':all(sha(Path(d['path']))==d['sha256'] for d in source),'raw_selected_files_stat_unchanged':all((RAW/n).stat().st_size==v['bytes'] and (RAW/n).stat().st_mtime_ns==v['mtime_ns'] for n,v in raw.items())}
write(INPUT/'execution.json',record);write(INPUT/'status.json',{'state':'completed' if code==0 else 'failed','returncode':code,'at_utc':utc()})
text='# 2024–2025 年带子决策实验完整终端输出\n\n```text\n'+(INPUT/'terminal.log').read_text()+'\n```\n'
(INPUT/'TERMINAL.md').write_text(text)
if OUT.exists():
 write(OUT/'execution.json',record);(OUT/'TERMINAL.md').write_text(text)
print('Decision tape experiment finished; returncode',code,'seconds',round(record['seconds'],1),'out',str(OUT),flush=True)
