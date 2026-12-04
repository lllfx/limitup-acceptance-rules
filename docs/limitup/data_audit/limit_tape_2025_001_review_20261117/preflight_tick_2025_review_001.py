from pathlib import Path
import collections,concurrent.futures,csv,gzip,hashlib,json,subprocess,sys,time
import pandas as pd

BASE=Path('/workspace/public/paper3/limitup_pilot')
ROOT=BASE/'tick_tape_2025_001'
OUT=BASE/'tick_tape_2025_001_review_001b'
OUT.mkdir(exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,d:p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
request=BASE/'tick_export_2024_2025_001/request_2025.csv'
days=pd.read_csv(ROOT/'days_2025.csv',dtype={'trade_date':str,'ts_code':str,'code6':str},keep_default_na=False)
req=pd.read_csv(request,dtype={'trade_date':str,'ts_code':str},keep_default_na=False)
ex=pd.read_csv(ROOT/'excluded_stock_days_2025.csv',dtype=str,keep_default_na=False)
manifest=json.loads((ROOT/'manifest_2025.json').read_text())
keys=lambda df:set(zip(df.trade_date,df.ts_code))
dk,rk,ek=keys(days),keys(req),keys(ex)
mask=(days.qc!='ok')|(days.ghost_dropped_orders.astype(int)>0)|(days.ghost_new_dropped.astype(int)>0)
expected=keys(days[mask])
files=sorted(ROOT.glob('2025*/*.day.csv'))
physical={(p.parent.name,p.name.removesuffix('.day.csv')+'.SZ') for p in files}
missing=rk-dk
checks={'request_unique':len(rk)==len(req),'days_unique':len(dk)==len(days),'excluded_unique':len(ek)==len(ex),
 'only_2025':bool(req.trade_date.str.startswith('2025').all() and days.trade_date.str.startswith('2025').all()),
 'all_produced_requested':dk<=rk,'physical_day_keys_match':physical==dk,
 'all_tape_pairs_present':all(p.with_name(p.name.removesuffix('.day.csv')+'.tape.csv.gz').is_file() for p in files),
 'isolation_exact_frozen_rule':ek==expected,'isolations_all_produced':ek<=dk,
 'missing_exact_source_unusable_dates':{d for d,c in missing}==set(manifest['source_unusable_days']),
 'no_partial_production_on_unusable_dates':not any(d in manifest['source_unusable_days'] for d,c in dk),
 'request_count_matches_manifest':len(req)==manifest['jobs'],
 'produced_count_matches_manifest':len(days)==manifest['day_rows'],
 'missing_count_matches_manifest':len(missing)==manifest['source_unusable_jobs']}
table=[]
for date,g in req.groupby('trade_date',sort=True):
    d=days[days.trade_date==date];iso=sum(x[0]==date for x in ek);skipped=sum(x[0]==date for x in missing)
    table.append({'trade_date':date,'requested':len(g),'produced':len(d),'source_unusable':skipped,
                  'qc_bad':int((d.qc!='ok').sum()),'lookahead':int(((d.ghost_dropped_orders.astype(int)>0)|(d.ghost_new_dropped.astype(int)>0)).sum()),
                  'excluded':iso,'eligible':len(d)-iso})
with (OUT/'attrition_by_date.csv').open('w') as f:
    writer=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n');writer.writeheader();writer.writerows(table)
with (OUT/'source_unusable_stock_days.csv').open('w') as f:
    writer=csv.writer(f,lineterminator='\n');writer.writerow(['trade_date','ts_code','reason'])
    writer.writerows((d,c,manifest['source_unusable_days'][d]) for d,c in sorted(missing))
no_seal=days[(days.qc=='ok')&days.reason.str.startswith('record_')&(days.first_seal_seq.astype(int)==0)]
no_seal.to_csv(OUT/'record_no_continuous_seal.csv',index=False)
summary={'checks':checks,'requested':len(req),'produced':len(days),'source_unusable':len(missing),'excluded':len(ex),
         'eligible':len(dk-ek),'qc':days.qc.value_counts().to_dict(),'total_attrition_requested':(len(missing)+len(ex))/len(req),
         'isolation_rate_produced':len(ex)/len(days),'no_seal_record_qc_ok':len(no_seal),
         'source_unusable_by_date':dict(collections.Counter(d for d,c in missing)),
         'excluded_by_date':dict(collections.Counter(d for d,c in ek)),
         'input_metadata_sha256':{str(p):sha(p) for p in [request,ROOT/'days_2025.csv',ROOT/'manifest_2025.json',ROOT/'excluded_stock_days_2025.csv']},
         'cpp_current_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd='/workspace/public/paper3/new_stock_c',text=True).strip()}
write(OUT/'preflight.json',summary)
assert all(checks.values()),checks
print('Preflight passed:',len(req),'requested,',len(days),'produced,',len(ex),'excluded; hashing',2*len(files),'files',flush=True)
artifacts=[]
for p in files:
    artifacts.extend([p,p.with_name(p.name.removesuffix('.day.csv')+'.tape.csv.gz')])
def fingerprint(p):
    st=p.stat();return str(p.relative_to(ROOT)),{'sha256':sha(p),'bytes':st.st_size,'mtime_ns':st.st_mtime_ns}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    fingerprints=dict(pool.map(fingerprint,artifacts))
(OUT/'input_tapes_sha256.json.gz').write_bytes(gzip.compress((json.dumps(fingerprints,indent=2)+'\n').encode(),mtime=0))
summary['input_files']=len(fingerprints);summary['input_bytes']=sum(v['bytes'] for v in fingerprints.values())
summary['input_tapes_manifest_sha256']=sha(OUT/'input_tapes_sha256.json.gz')
write(OUT/'preflight.json',summary)
print('Input fingerprinting finished; metadata and list unchanged.',flush=True)
