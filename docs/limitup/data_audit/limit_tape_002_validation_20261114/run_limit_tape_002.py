import hashlib
import json
from pathlib import Path
import subprocess
import time
from datetime import datetime, timezone

repo=Path('/workspace/public/paper3/Recap')
root=Path('/workspace/public/paper3/limitup_pilot/tick_tape_002')
out=Path('/workspace/public/paper3/limitup_pilot/tick_tape_validation_002')
assert root.is_dir() and not out.exists()
assert all(p.name.isdigit() and p.name.startswith('2023') for p in root.iterdir() if p.is_dir())
names=['docs/limitup/LIMIT_TAPE_FORMAT_20261114.md','experiments/limitup_tick/limit_tape.py',
       'experiments/limitup_tick/test_limit_tape.py']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashes={n:sha(repo/n) for n in names}
patch=subprocess.check_output(['git','diff','--',*names],cwd=repo)
command=['/root/mambaforge/envs/mamba_qlib_26/bin/python',str(repo/'experiments/limitup_tick/limit_tape.py'),
         '--root',str(root),'--out',str(out)]
start=time.monotonic()
started=datetime.now(timezone.utc).isoformat()
with Path('/tmp/tick_tape_validation_002.log').open('x') as log:
    result=subprocess.run(command,cwd=repo,stdout=log,stderr=subprocess.STDOUT)
elapsed=time.monotonic()-start
execution={'command':command,'returncode':result.returncode,'started_at_utc':started,
           'finished_at_utc':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':elapsed,
           'base_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo).decode().strip(),
           'source_sha256':hashes,'sources_unchanged_during_run':all(sha(repo/n)==h for n,h in hashes.items()),
           'uses_uncommitted_r2_changes':bool(patch),
           'input_metadata_sha256':{n:sha(root/n) for n in ('manifest_2023.json','days_2023.csv')}}
if out.exists():
    (out/'execution.json').write_text(json.dumps(execution,indent=2)+'\n')
    (out/'source_r2.patch').write_bytes(patch)
    for n in names:
        (out/(Path(n).name+'.source')).write_bytes((repo/n).read_bytes())
    (out/'terminal.log').write_bytes(Path('/tmp/tick_tape_validation_002.log').read_bytes())
print('Validation finished; exit',result.returncode,'elapsed seconds',round(elapsed,2))
print('Output directory:',out)
