"""For the C++ container only. Build the committed exporter and export 2024/2025 sequentially."""
from pathlib import Path
import argparse,csv,datetime,hashlib,json,platform,subprocess,time,traceback
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--paper3-root',required=True,type=Path)
a=ap.parse_args();base=a.paper3_root.resolve();repo=base/'new_stock_c'
handoff=base/'limitup_pilot/tick_export_2024_2025_001'
control=base/'limitup_pilot/cpp_export_2024_2025_001'
ready=base/'limitup_pilot/tick_request_001_backfilled/tick_request_ready.csv'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
write=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
plan=json.loads((handoff/'manifest.json').read_text())
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
dirty=subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=repo,text=True)
assert head==plan['cpp_commit'] and not dirty,'C++ commit differs or tracked files are dirty'
assert sha(ready)==plan['ready_sha256']
assert sha(Path(__file__))==plan['launcher_sha256']
outputs={y:base/f'limitup_pilot/tick_tape_{y}_001' for y in ['2024','2025']}
assert not control.exists() and all(not p.exists() for p in outputs.values()),'Use fresh output directories'
for year in outputs:
    request=handoff/f'request_{year}.csv'
    assert sha(request)==plan['years'][year]['sha256']
    with request.open() as f:rows=list(csv.DictReader(f))
    assert len(rows)==plan['years'][year]['rows']
    assert all(r['trade_date'].startswith(year) and r['trade_date']<='20251231' for r in rows)
control.mkdir()
state={'status':'running','started_at_utc':utc(),'cpp_commit':head,'tracked_dirty':False,
       'platform':platform.platform(),'libc':platform.libc_ver(),'handoff_manifest_sha256':sha(handoff/'manifest.json'),
       'ready_sha256':sha(ready),'commands':[],'years':{}}
def save():write(control/'execution.json',state)
def run(command,logname):
    rec={'command':command,'started_at_utc':utc()};t=time.monotonic();state['commands'].append(rec);save()
    with (control/logname).open('x') as log:
        p=subprocess.run(command,cwd=repo,stdout=log,stderr=subprocess.STDOUT)
    rec.update(returncode=p.returncode,elapsed_seconds=time.monotonic()-t);save()
    assert p.returncode==0,f'Command failed; preserved log: {control/logname}'
try:
    run(['cmake','--build','build','--target','limit_tape_dump','-j8'],'build.log')
    binary=repo/'build/limit_tape_dump'
    state['binary_sha256']=sha(binary)
    state['exporter_sha256']=sha(repo/'tools/limit_tape_export.py')
    state['cmake_cache_sha256']=sha(repo/'build/CMakeCache.txt');save()
    for year,tape in outputs.items():
        run(['python','tools/limit_tape_export.py','--year',year,
             '--request',str(handoff/f'request_{year}.csv'),'--ready',str(ready),
             '--tape-root',str(tape)],f'export_{year}.log')
        manifest=tape/f'manifest_{year}.json';m=json.loads(manifest.read_text())
        assert m['jobs']==plan['years'][year]['rows'] and m['failed']==0
        assert m['day_rows']==m['jobs'],'Missing daily summaries; stop before the next year'
        state['years'][year]={'tape_root':str(tape),'manifest_sha256':sha(manifest),
                              'jobs':m['jobs'],'failed':m['failed'],'day_rows':m['day_rows']};save()
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()==head
    assert not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=repo,text=True)
    assert sha(ready)==plan['ready_sha256']
    state['status']='completed'
except BaseException:
    state['status']='failed';state['error']=traceback.format_exc()
    (control/'error.txt').write_text(state['error'])
    raise
finally:
    state['finished_at_utc']=utc();save()
