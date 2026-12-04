from pathlib import Path
import os,subprocess,sys
base=Path('/workspace/public/paper3/limitup_pilot')
log=base/'tick_tape_2025_review_driver_001b.md'
with log.open('x') as f:
 f.write('# 2025 独立复核驱动日志\n\n```text\n'); f.flush()
 for script in ['preflight_tick_2025_review_001.py','run_tick_2025_review_001.py','audit_tick_2025_metadata_001.py','audit_tick_2025_results_001.py']:
  f.write('Running '+script+'\n'); f.flush()
  r=subprocess.run([sys.executable,'/tmp/'+script],stdout=f,stderr=subprocess.STDOUT)
  f.flush()
  if r.returncode: sys.exit(r.returncode)
 f.write('```\n')
