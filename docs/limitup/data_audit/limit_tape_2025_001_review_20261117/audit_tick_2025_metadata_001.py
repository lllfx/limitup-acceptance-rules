from pathlib import Path
from decimal import Decimal
import collections,csv,hashlib,json
import pandas as pd

BASE=Path('/workspace/public/paper3/limitup_pilot');ROOT=BASE/'tick_tape_2025_001';OUT=BASE/'tick_tape_2025_001_review_001b'
rows=list(csv.DictReader((ROOT/'days_2025.csv').open()))
requests={(r['trade_date'],r['ts_code']):r for r in csv.DictReader((BASE/'tick_export_2024_2025_001/request_2025.csv').open())}
stats={p.parent.name:json.loads(p.read_text()) for p in ROOT.glob('2025*/_convert_stats.json')}
issues=[];empty_dup=0;conflicts=[];noseal=[]
for row in rows:
    date,code=row['trade_date'],row['code6']
    p=ROOT/date/(code+'.day.csv')
    rr=list(csv.DictReader(p.open()))
    if len(rr)!=1:issues.append({'date':date,'code':code,'issue':'day row count','rows':len(rr)});continue
    day=rr[0]
    differences=[c for c in day if row.get(c)!=day[c]]
    if differences:issues.append({'date':date,'code':code,'issue':'summary differs from individual day','columns':differences})
    req=requests[(date,row['ts_code'])]
    for col,request_col in [('upper','up_limit'),('pre_close','pre_close')]:
        expected=int(Decimal(req[request_col])*10000)
        if int(day[col])!=expected:issues.append({'date':date,'code':code,'issue':'request price mismatch','column':col})
    if row['reason']!=req['reason']:issues.append({'date':date,'code':code,'issue':'reason differs from request'})
    st=stats.get(date,{}).get(code,{})
    reasons=[]
    if date in json.loads((ROOT/'manifest_2025.json').read_text()).get('day_truncated',{}):reasons.append('day_truncated')
    if int(day.get('unknown_ref',0))>0:reasons.append('unknown_ref')
    if int(day.get('crossed_unrepaired',0))>0:reasons.append('crossed_unrepaired')
    if any(isinstance(st.get(c,''),int) and st.get(c,0)>0 for c in ['src_dup_order_conflict','src_dup_deal_conflict']):reasons.append('src_dup_conflict')
    tol=day.get('snap_match_rate_tol1s','')
    if tol not in ('','nan') and float(tol)<0.95:reasons.append('snap_tol1s<0.95')
    if row['qc']!=('bad' if reasons else 'ok') or row['qc_reasons']!='|'.join(reasons):
        issues.append({'date':date,'code':code,'issue':'QC differs from metadata rule','expected_reasons':reasons})
    dc=['src_dup_order_exact','src_dup_order_conflict','src_dup_deal_exact','src_dup_deal_conflict']
    if any(row.get(c,'')=='' for c in dc):empty_dup+=1
    if any(int(float(row.get(c,'') or 0))>0 for c in dc[1::2]):conflicts.append((date,code))
    for c in dc:
        if str(st.get(c,''))!=row.get(c,''):issues.append({'date':date,'code':code,'issue':'duplicate counter differs from conversion record','column':c})
    if row['qc']=='ok' and row['reason'].startswith('record_') and int(day['first_seal_seq'])==0:
        tape=pd.read_csv(ROOT/date/(code+'.tape.csv.gz'),usecols=['time','ask1_qty','limit_bid_qty'])
        cont=tape[(tape.time>=93000000)&(tape.time<145700000)]
        noseal.append({'trade_date':date,'ts_code':row['ts_code'],'reason':row['reason'],'continuous_rows':len(cont),
                       'min_ask_qty_on_continuous_tape_rows':int(cont.ask1_qty.min()) if len(cont) else None,
                       'any_seal_row':bool(((cont.limit_bid_qty>0)&(cont.ask1_qty==0)).any()),
                       'close_at_limit':int(day['close_px'])==int(day['upper'])})
legacy=json.loads(Path('/workspace/public/paper3/new_stock_c/config/backtest_v2.json').read_text())['data_quality']['legacy_bad_trade_id_dates']
manifest=json.loads((ROOT/'manifest_2025.json').read_text())
result={'individual_days_checked':len(rows),'issues':issues,'issue_count':len(issues),
        'missing_source_duplicate_counters_rows':empty_dup,'source_duplicate_conflict_stock_days':conflicts,
        'no_continuous_seal_record_days':noseal,
        'known_bad_dates_match_2025':{d for d in legacy if d.startswith('2025')}==set(manifest['source_unusable_days']),
        'raw_ticks_read':False,'cpp_executed':False,
        'limitations':'Source-root-cause claims and 149-day binary equivalence are not independently reproduced. Individual day and queue tape audits do not reconstruct missing Wind orders.'}
(OUT/'metadata_audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
assert not issues
assert result['known_bad_dates_match_2025']
assert all(not r['any_seal_row'] for r in noseal)
print('Metadata audit passed:',len(rows),'days;',len(noseal),'record days without a continuous seal; missing duplicate counters:',empty_dup,flush=True)
