"""Run the frozen r4 validator on the delivered 2025 tape; no C++ or models."""
from pathlib import Path
import datetime,gzip,hashlib,json,subprocess,sys,time
BASE=Path('/workspace/public/paper3/limitup_pilot')
ROOT=BASE/'tick_tape_2025_001'
OUT=BASE/'tick_tape_2025_001_review_001b'
REPO=Path('/tmp/recap_limit_tape_r4_07dfb63')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
write=lambda p,d:p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
pre=json.loads((OUT/'preflight.json').read_text())
assert all(pre['checks'].values())
assert sha(REPO/'experiments/limitup_tick/limit_tape.py')=='d79b841c0b097daf501aecb5ece86a7f4a3e63e97bda87b276d45a39587d3693'
assert not (OUT/'validation').exists()
sources={n:sha(REPO/n) for n in ['experiments/limitup_tick/limit_tape.py','experiments/limitup_tick/test_limit_tape.py','docs/limitup/LIMIT_TAPE_FORMAT_20261114.md']}
fingerprints=json.loads(gzip.decompress((OUT/'input_tapes_sha256.json.gz').read_bytes()))
metadata={p:sha(Path(p)) for p in pre['input_metadata_sha256']}
delivered={n:sha(BASE/'tick_tape_2025_001_validation'/n) for n in ['checks.json','fills.csv']}
with (OUT/'known_answer_tests.log').open('x') as log:
    tests=subprocess.run([sys.executable,str(REPO/'experiments/limitup_tick/test_limit_tape.py')],cwd=REPO/'experiments/limitup_tick',stdout=log,stderr=subprocess.STDOUT)
assert tests.returncode==0
command=[sys.executable,str(REPO/'experiments/limitup_tick/limit_tape.py'),'--root',str(ROOT),'--out',str(OUT/'validation'),
         '--exclude',str(ROOT/'excluded_stock_days_2025.csv')]
plan={'command':command,'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
      'source_sha256':sources,'input_metadata_sha256':metadata,'delivered_validation_sha256_before':delivered,
      'input_tape_manifest_sha256':sha(OUT/'input_tapes_sha256.json.gz'),'cpp_current_commit':pre['cpp_current_commit'],
      'cpp_current_binary_sha256':sha(Path('/workspace/public/paper3/new_stock_c/build/limit_tape_dump')),
      'known_answer_tests_returncode':tests.returncode,'default_rules_and_latencies':True,
      'scope':'Independent Python r4 validation; no C++ execution, raw tick reading, model evaluation or paid calls.'}
write(OUT/'run_plan.json',plan)
started=utc();t=time.monotonic()
with (OUT/'terminal.log').open('x') as log:
    child=subprocess.Popen(command,cwd=REPO/'experiments/limitup_tick',stdout=log,stderr=subprocess.STDOUT)
    write(OUT/'status.json',{'state':'validating','pid':child.pid,'started_at_utc':started})
    code=child.wait()
record={**plan,'returncode':code,'seconds':time.monotonic()-t,'started_at_utc':started,'finished_at_utc':utc(),
        'sources_unchanged':all(sha(REPO/n)==h for n,h in sources.items()),
        'metadata_unchanged':all(sha(Path(p))==h for p,h in metadata.items()),
        'tape_file_stats_unchanged':all((ROOT/n).stat().st_size==v['bytes'] and (ROOT/n).stat().st_mtime_ns==v['mtime_ns'] for n,v in fingerprints.items()),
        'delivered_validation_unchanged':all(sha(BASE/'tick_tape_2025_001_validation'/n)==h for n,h in delivered.items()),
        'artifacts':{n:{'sha256':sha(OUT/'validation'/n),'bytes':(OUT/'validation'/n).stat().st_size} for n in ['checks.json','fills.csv'] if (OUT/'validation'/n).exists()}}
write(OUT/'execution.json',record)
(OUT/'TERMINAL.md').write_text('# 2025 年 r4 独立复核终端输出\n\n```text\n'+(OUT/'terminal.log').read_text()+'\n```\n')
write(OUT/'status.json',{'state':'completed' if code==0 else 'failed','returncode':code,'at_utc':utc()})
print('Independent 2025 r4 validation finished:',code,'seconds',round(record['seconds'],1),flush=True)
