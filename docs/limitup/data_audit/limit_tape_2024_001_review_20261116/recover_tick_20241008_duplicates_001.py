"""Recover resume-lost counters from 2024-10-08 raw Parquet; never run C++.

Use the exporter commit's exact _dedupe helper and filters. Original delivered
files stay unchanged; recovered and reconciled metadata go to the review folder.
"""
from pathlib import Path
import ast,collections,hashlib,json,time
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

BASE=Path('/workspace/public/paper3/limitup_pilot');ROOT=BASE/'tick_tape_2024_001';OUT=BASE/'tick_tape_2024_001_review_001'
CPP=Path('/workspace/public/paper3/new_stock_c');RAW=CPP/'data/wind_data_2024/parquet_data/20241008'
SOURCE=CPP/'tools/limit_tape_export.py'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
start=time.monotonic();source=SOURCE.read_text();tree=ast.parse(source)
dedupe_node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_dedupe')
namespace={'np':np}
exec(compile(ast.Module(body=[dedupe_node],type_ignores=[]),str(SOURCE),'exec'),namespace)
dedupe=namespace['_dedupe']
days=pd.read_csv(ROOT/'days_2024.csv',dtype=str,keep_default_na=False)
target=days[days.trade_date=='20241008'];codes=target.ts_code.tolist()
assert len(codes)==934
stats=json.loads((ROOT/'20241008/_convert_stats.json').read_text())
fields=['src_dup_order_exact','src_dup_order_conflict','src_dup_deal_exact','src_dup_deal_conflict']
missing=set(target.loc[target[fields].eq('').any(axis=1),'ts_code'])
assert len(missing)==243
recovered={c:{'trade_date':'20241008','ts_code':c} for c in codes}
raw_files={}
specs=[('逐笔委托','交易所委托号',['万得代码','时间','委托编号','交易所委托号','委托类型','委托代码','委托价格','委托数量']),
       ('逐笔成交','成交编号',['万得代码','时间','成交编号','成交代码','BS标志','成交价格','成交数量','叫卖序号','叫买序号'])]
for name,seq,columns in specs:
    path=RAW/(name+'.parquet');raw_files[str(path)]={'sha256_before':sha(path),'bytes':path.stat().st_size}
    table=pq.read_table(path,columns=columns,filters=[('万得代码','in',codes)])
    arrays={c:table.column(c).to_numpy(zero_copy_only=False) for c in columns}
    nulls={c:table.column(c).null_count for c in ([seq] if name=='逐笔委托' else [seq,'叫买序号','叫卖序号'])}
    assert not any(nulls.values()),nulls
    groups=pd.Series(np.arange(table.num_rows)).groupby(arrays['万得代码'],sort=False).indices
    for code in codes:
        ix=groups[code]
        if name=='逐笔委托':
            typ=np.char.strip(arrays['委托类型'][ix].astype(str));side=np.char.strip(arrays['委托代码'][ix].astype(str))
            valid=np.isin(typ,['1','0','2','3','U','u'])&np.isin(side,['B','S'])
            kept,exact,conflict=dedupe(ix[valid],arrays,seq,columns)
            recovered[code].update(src_dup_order_exact=exact,src_dup_order_conflict=conflict,
                                   orders_skipped=int((~valid).sum()),orders=len(kept))
        else:
            typ=np.char.strip(arrays['成交代码'][ix].astype(str));valid=np.isin(typ,['C','0'])
            kept,exact,conflict=dedupe(ix[valid],arrays,seq,columns)
            recovered[code].update(src_dup_deal_exact=exact,src_dup_deal_conflict=conflict,
                                   deals_skipped=int((~valid).sum()+exact+conflict),deals=len(kept))
            tm=arrays['时间'][ix].astype(np.int64);qty=arrays['成交数量'][ix].astype(np.int64)
            recovered[code]['raw_open_auction_trades']=int(((tm>=92500000)&(tm<92600000)&(typ=='0')&(qty>0)).sum())
    raw_files[str(path)]['sha256_after']=sha(path)
    assert raw_files[str(path)]['sha256_after']==raw_files[str(path)]['sha256_before']
    print('Recovered',name,'counters for',len(codes),'stock-days',flush=True)
    del table,arrays,groups
existing_issues=[]
for code,row in recovered.items():
    old=stats.get(code[:6])
    if old:
        for f in fields+['orders','deals','orders_skipped','deals_skipped']:
            if row[f]!=old.get(f):existing_issues.append({'ts_code':code,'field':f,'old':old.get(f),'recomputed':row[f]})
assert not existing_issues,existing_issues[:10]
frame=pd.DataFrame(list(recovered.values())).sort_values('ts_code')
frame.to_csv(OUT/'raw_20241008_duplicate_recount.csv',index=False)
recovered_missing=frame[frame.ts_code.isin(missing)]
recovered_missing.to_csv(OUT/'recovered_source_duplicate_counters_243.csv',index=False)
new_conflicts=frame[(frame.src_dup_order_conflict>0)|(frame.src_dup_deal_conflict>0)]
reconciled=days.copy()
for _,r in recovered_missing.iterrows():
    idx=(reconciled.trade_date=='20241008')&(reconciled.ts_code==r.ts_code)
    for f in fields:reconciled.loc[idx,f]=str(r[f])
reconciled.to_csv(OUT/'days_2024_reconciled.csv',index=False)
info={'date':'20241008','stocks_recounted':len(frame),'missing_counters_recovered':len(recovered_missing),
      'recovered_eligible':int(target.loc[target.ts_code.isin(missing),'qc'].eq('ok').sum()),
      'existing_691_recount_matches':not existing_issues,'existing_records_compared':len(stats),
      'source_conflict_stock_days':new_conflicts.ts_code.tolist(),
      'recovered_missing_conflict_stock_days':recovered_missing[(recovered_missing.src_dup_order_conflict>0)|(recovered_missing.src_dup_deal_conflict>0)].ts_code.tolist(),
      'missing_open_auction_trade_count':int((frame.raw_open_auction_trades==0).sum()),
      'orders_duplicate_exact_total':int(frame.src_dup_order_exact.sum()),'deals_duplicate_exact_total':int(frame.src_dup_deal_exact.sum()),
      'raw_files':raw_files,'source_exporter_sha256':sha(SOURCE),'dedupe_function_sha256':hashlib.sha256(ast.get_source_segment(source,dedupe_node).encode()).hexdigest(),
      'cpp_run':False,'original_metadata_modified':False,'seconds':time.monotonic()-start}
(OUT/'raw_recovery.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
assert not info['recovered_missing_conflict_stock_days'], 'Recovered conflicts require reapplying the frozen quality rule before acceptance'
print('243 missing counters recovered; existing 691 agree; newly recovered conflicts:',len(info['recovered_missing_conflict_stock_days']),flush=True)
