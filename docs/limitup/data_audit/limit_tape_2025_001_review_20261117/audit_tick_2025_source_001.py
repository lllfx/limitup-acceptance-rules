from pathlib import Path
import concurrent.futures,hashlib,json,subprocess
import pyarrow.parquet as pq
BASE=Path('/workspace/public/paper3/limitup_pilot')
ROOT=BASE/'tick_tape_2025_001'; OUT=BASE/'tick_tape_2025_001_review_001b'
RAW=Path('/workspace/public/paper3/new_stock_c/data/wind_data_2025/parquet_data')
manifest=json.loads((ROOT/'manifest_2025.json').read_text())
dates=sorted(p.name for p in ROOT.iterdir() if p.is_dir() and len(p.name)==8 and p.name.startswith('2025'))
assert all(d.startswith('2025') for d in dates)
def audit(d):
 result={'trade_date':d,'tables':{}}
 for t in ['逐笔成交','逐笔委托','行情']:
  f=RAW/d/(t+'.parquet'); md=pq.ParquetFile(f).metadata
  names=[md.schema.column(i).name for i in range(md.num_columns)]
  j=names.index('时间')
  vals=[md.row_group(g).column(j).statistics.max for g in range(md.num_row_groups) if md.row_group(g).column(j).statistics is not None]
  result['tables'][t]={'rows':md.num_rows,'max_time':int(max(vals)) if vals else 0,'file_bytes':f.stat().st_size}
  if d in manifest['source_unusable_days'] and t=='逐笔成交':
   j=names.index('成交编号')
   nulls=[md.row_group(g).column(j).statistics.null_count if md.row_group(g).column(j).statistics else None for g in range(md.num_row_groups)]
   result['deal_sequence_all_null']=all(v is not None for v in nulls) and sum(nulls)==md.num_rows
 return result
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: rows=list(ex.map(audit,dates))
truncated={r['trade_date']:{t:v['max_time'] for t,v in r['tables'].items()} for r in rows if r['tables']['逐笔成交']['max_time']<150000000 or r['tables']['行情']['max_time']<150000000}
# Entirely unusable days can have otherwise complete time coverage.
checks={'coverage_matches_manifest':truncated==manifest.get('day_truncated',{}),'unusable_all_null':all(r.get('deal_sequence_all_null') for r in rows if r['trade_date'] in manifest['source_unusable_days'])}
cpp=Path('/workspace/public/paper3/new_stock_c')
result={'checks':checks,'footer_only':True,'no_raw_rows_read':True,'dates':dates,'coverage':rows,'truncated':truncated,'cpp_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=cpp,text=True).strip(),'exporter_sha256':hashlib.sha256((cpp/'tools/limit_tape_export.py').read_bytes()).hexdigest()}
(OUT/'source_footer_audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
assert all(checks.values()),checks
print('Source footer audit passed:',len(dates),'dates; truncation and NULL sequence flags reproduced.')
