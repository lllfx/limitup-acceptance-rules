"""Prepare only CSV requests and a C++-container launcher. Never launches the exporter."""
from pathlib import Path
import collections,csv,datetime,hashlib,json,shutil,subprocess
base=Path('/workspace/public/paper3');out=base/'limitup_pilot/tick_export_2024_2025_001'
assert not out.exists();out.mkdir()
ready=base/'limitup_pilot/tick_request_001_backfilled/tick_request_ready.csv'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected=json.loads(ready.with_suffix('.json').read_text())['sha256'];assert sha(ready)==expected
with ready.open() as f:
    reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
assert len(rows)==59142 and all('20200101'<=r['trade_date']<='20251231' for r in rows)
cpp=base/'new_stock_c'
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=cpp,text=True).strip()
assert commit=='c640b14b6e6f6d61b668c37362f98d53b55abfb4'
assert not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=cpp,text=True)
shutil.copy2('/tmp/run_cpp_export_2024_2025.py',out/'run_exports.py')
manifest={'prepared_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'cpp_commit':commit,'cpp_branch':'limit-tape-r3','tracked_cpp_worktree_clean':True,
          'ready_sha256':sha(ready),'ready_rows':len(rows),'launcher_sha256':sha(out/'run_exports.py'),
          'scope':'2024/2025 only; same frozen ready list, all reason categories retained; no C++ execution in the Python container',
          'csv_line_ending':'LF','years':{}}
for year in ['2024','2025']:
    subset=[r for r in rows if r['trade_date'].startswith(year)]
    target=out/f'request_{year}.csv'
    with target.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(subset)
    manifest['years'][year]={'rows':len(subset),'days':len({r['trade_date'] for r in subset}),
                             'range':[min(r['trade_date'] for r in subset),max(r['trade_date'] for r in subset)],
                             'reason_counts':dict(collections.Counter(r['reason'] for r in subset)),
                             'sha256':sha(target)}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print('Prepared requests and launcher only; C++ not executed.')
