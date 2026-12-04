from pathlib import Path
import csv,hashlib,json,subprocess,time,datetime
repo=Path('/tmp/recap_limit_tape_r3_327b163')
root=Path('/workspace/public/paper3/limitup_pilot/tick_tape_004')
out=root.parent/'tick_tape_validation_004'
exclude=repo/'docs/limitup/data_audit/limit_tape_003_review_20261114/excluded_stock_days.csv'
assert not out.exists()
assert all(p.name.isdigit() and len(p.name)==8 and p.name.startswith('2023') for p in root.iterdir() if p.is_dir())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with exclude.open() as f:ex=list(csv.DictReader(f))
with (root/'days_2023.csv').open() as f:days=list(csv.DictReader(f))
keys={(r['trade_date'],r['ts_code']) for r in days}
exkeys={(r['trade_date'],r['ts_code']) for r in ex}
assert len(exkeys)==172 and len(keys)==len(days)==6059
assert exkeys=={(r['trade_date'],r['ts_code']) for r in days if r['qc']!='ok' or int(r['ghost_dropped_orders'])>0 or int(r['ghost_new_dropped'])>0}
names=['experiments/limitup_tick/limit_tape.py','experiments/limitup_tick/test_limit_tape.py','docs/limitup/LIMIT_TAPE_FORMAT_20261114.md']
hashes={n:sha(repo/n) for n in names}
command=['/root/mambaforge/envs/mamba_qlib_26/bin/python',str(repo/'experiments/limitup_tick/limit_tape.py'),'--root',str(root),'--out',str(out),'--exclude',str(exclude)]
start=time.monotonic();started=datetime.datetime.now(datetime.timezone.utc).isoformat()
with Path('/tmp/tick_tape_validation_004.log').open('x') as log:r=subprocess.run(command,cwd=repo,stdout=log,stderr=subprocess.STDOUT)
record={'command':command,'returncode':r.returncode,'elapsed_seconds':time.monotonic()-start,'started_at_utc':started,'finished_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo).decode().strip(),'source_sha256':hashes,'sources_unchanged':all(sha(repo/n)==h for n,h in hashes.items()),'exclude_sha256':sha(exclude),'input_metadata_sha256':{n:sha(root/n) for n in ['days_2023.csv','manifest_2023.json']}}
if out.exists():
 (out/'execution.json').write_text(json.dumps(record,indent=2)+'\n')
 (out/'terminal.log').write_bytes(Path('/tmp/tick_tape_validation_004.log').read_bytes())
print('Run finished:',r.returncode,'seconds',round(record['elapsed_seconds'],3),'out',str(out))
