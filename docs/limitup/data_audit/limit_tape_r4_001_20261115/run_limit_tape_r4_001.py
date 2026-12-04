from pathlib import Path
import csv,gzip,hashlib,json,subprocess,time,datetime
repo=Path('/tmp/recap_limit_tape_r4_07dfb63')
base=Path('/workspace/public/paper3/limitup_pilot')
root=base/'tick_tape_004';out=base/'tick_tape_validation_004_r4_001'
exclude=repo/'docs/limitup/data_audit/limit_tape_003_review_20261114/excluded_stock_days.csv'
assert not out.exists()
assert all(p.name.isdigit() and len(p.name)==8 and p.name.startswith('2023') for p in root.iterdir() if p.is_dir())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with exclude.open() as f:ex={(r['trade_date'],r['ts_code']) for r in csv.DictReader(f)}
with (root/'days_2023.csv').open() as f:days=list(csv.DictReader(f))
assert len(days)==len({(r['trade_date'],r['ts_code']) for r in days})==6059
assert len(ex)==172 and ex=={(r['trade_date'],r['ts_code']) for r in days if r['qc']!='ok' or int(r['ghost_dropped_orders'])>0 or int(r['ghost_new_dropped'])>0}
with gzip.open(repo/'docs/limitup/data_audit/limit_tape_004_validation_20261114/day_sha256.json.gz','rt') as f:day_hashes=json.load(f)
assert len(day_hashes)==6059
assert all(sha(root/n)==h for n,h in day_hashes.items())
names=['experiments/limitup_tick/limit_tape.py','experiments/limitup_tick/test_limit_tape.py','docs/limitup/LIMIT_TAPE_FORMAT_20261114.md']
source_hashes={n:sha(repo/n) for n in names}
old_hashes={n:sha(base/'tick_tape_validation_004'/n) for n in ['fills.csv','checks.json']}
metadata_hashes={n:sha(root/n) for n in ['days_2023.csv','manifest_2023.json']}
py='/root/mambaforge/envs/mamba_qlib_26/bin/python'
with Path('/tmp/limit_tape_r4_001_tests.log').open('x') as log:
 test=subprocess.run([py,str(repo/'experiments/limitup_tick/test_limit_tape.py')],cwd=repo,stdout=log,stderr=subprocess.STDOUT)
assert test.returncode==0,'known-answer tests failed; see /tmp/limit_tape_r4_001_tests.log'
command=[py,str(repo/'experiments/limitup_tick/limit_tape.py'),'--root',str(root),'--out',str(out),'--exclude',str(exclude)]
start=time.monotonic();started=datetime.datetime.now(datetime.timezone.utc).isoformat()
with Path('/tmp/limit_tape_r4_001_terminal.log').open('x') as log:r=subprocess.run(command,cwd=repo,stdout=log,stderr=subprocess.STDOUT)
record={'command':command,'returncode':r.returncode,'elapsed_seconds':time.monotonic()-start,'started_at_utc':started,'finished_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo).decode().strip(),'source_sha256':source_hashes,'sources_unchanged':all(sha(repo/n)==h for n,h in source_hashes.items()),'exclude_sha256':sha(exclude),'input_metadata_sha256':metadata_hashes,'input_metadata_unchanged':all(sha(root/n)==h for n,h in metadata_hashes.items()),'day_hashes_match_r3':True,'r3_artifact_sha256_before':old_hashes,'r3_artifacts_unchanged':all(sha(base/'tick_tape_validation_004'/n)==h for n,h in old_hashes.items()),'known_answer_tests_returncode':test.returncode,'rules_override_provided':False}
if out.exists():
 (out/'execution.json').write_text(json.dumps(record,indent=2)+'\n')
 (out/'terminal.log').write_bytes(Path('/tmp/limit_tape_r4_001_terminal.log').read_bytes())
 (out/'known_answer_tests.log').write_bytes(Path('/tmp/limit_tape_r4_001_tests.log').read_bytes())
print('r4 run completed: exit',r.returncode,'seconds',round(record['elapsed_seconds'],3),'out',str(out))
