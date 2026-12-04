import datetime as dt,json,os,signal,time
from pathlib import Path
O=Path('/workspace/public/paper3/limitup_pilot/generalization_001')
p=O/'lgbm_interim_anomaly_pause.json';rec=json.loads(p.read_text())
controller=rec['controller_pid'];os.killpg(controller,signal.SIGSTOP)
def holders(pgid):
 result=[]
 for line in Path('/proc/locks').read_text().splitlines():
  fields=line.split()
  if '->' in fields or len(fields)<6 or fields[1]!='FLOCK':continue
  try:
   pid=int(fields[4])
   if os.getpgid(pid)==pgid:result.append(dict(pid=pid,lock=fields[5]))
  except (ProcessLookupError,ValueError):pass
 return result
out=[]
try:
 for job in rec['jobs']:
  pid=job['pid'];before=holders(pid);tries=0
  while holders(pid):
   tries+=1
   if tries>150:raise RuntimeError('Cannot reach unlocked pause boundary: '+str(pid))
   os.killpg(pid,signal.SIGCONT);time.sleep(.08);os.killpg(pid,signal.SIGSTOP)
  out.append(dict(run=job['run'],pid=pid,previous_lock_holders=before,release_probes=tries,held_locks_after=holders(pid)))
  print(json.dumps(out[-1]),flush=True)
 time.sleep(.2)
 assert all(not holders(j['pid']) for j in rec['jobs'])
 rec['lock_release_verification']=dict(at_utc=dt.datetime.now(dt.timezone.utc).isoformat(),jobs=out,
    description='Allowed original in-flight batches to release native GPU locks, then SIGSTOP with no held locks; no model/code change')
 p.write_text(json.dumps(rec,indent=2)+'\n')
finally:
 os.killpg(controller,signal.SIGCONT)
