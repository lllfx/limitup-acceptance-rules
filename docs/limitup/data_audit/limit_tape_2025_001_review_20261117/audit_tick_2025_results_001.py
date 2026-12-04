from pathlib import Path
import collections,concurrent.futures,gzip,hashlib,json
import numpy as np
import pandas as pd

BASE=Path('/workspace/public/paper3/limitup_pilot');ROOT=BASE/'tick_tape_2025_001';OUT=BASE/'tick_tape_2025_001_review_001b'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
checks=json.loads((OUT/'validation/checks.json').read_text())
delivered=json.loads((BASE/'tick_tape_2025_001_validation/checks.json').read_text())
fills=pd.read_csv(OUT/'validation/fills.csv',dtype={'trade_date':str,'ts_code':str},keep_default_na=False)
previous=pd.read_csv(BASE/'tick_tape_2025_001_validation/fills.csv',dtype={'trade_date':str,'ts_code':str},keep_default_na=False)
days=pd.read_csv(ROOT/'days_2025.csv',dtype=str,keep_default_na=False)
excluded=pd.read_csv(ROOT/'excluded_stock_days_2025.csv',dtype=str)
ek=set(zip(excluded.trade_date,excluded.ts_code))
expected=days[(days.qc=='ok')&(days.ghost_dropped_orders.astype(int)==0)&(days.ghost_new_dropped.astype(int)==0)&
              (days.first_seal_seq.astype(int)>0)&(days.open_at_limit.astype(int)==0)]
actual=set(zip(fills.trade_date,fills.ts_code))
want=set(zip(expected.trade_date,expected.ts_code))
merged=fills.merge(days[['trade_date','ts_code','reason']],on=['trade_date','ts_code'],validate='many_to_one')
counts={}
for ms,g in fills.groupby('latency_ms'):
    counts[str(ms)]={'n':len(g),'filled':int((g.filled==1).sum()),'unfilled':int((g.filled==0).sum()),
                    'undetermined':int((g.filled==-1).sum()),'undetermined_rate':float((g.filled==-1).mean()),
                    'lower':float((g.filled==1).mean()),'upper':float((g.filled!=0).mean()),
                    'kind':g.fill_kind.value_counts().to_dict()}
raw_input=json.loads(gzip.decompress((OUT/'input_tapes_sha256.json.gz').read_bytes()))
def verify(item):
    n,h=item;return sha(ROOT/n)==h['sha256']
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    all_hashes_unchanged=all(pool.map(verify,raw_input.items()))
mechanical={'returncode_zero':json.loads((OUT/'execution.json').read_text())['returncode']==0,
 'r4_default':checks['rules']=='r4','eligible_zero_failures':checks['failed_checks_eligible']==0,
 'checks_match_delivered_exactly':checks==delivered,
 'fills_match_delivered_exactly':fills.equals(previous),'fills_file_sha256_equal':sha(OUT/'validation/fills.csv')==sha(BASE/'tick_tape_2025_001_validation/fills.csv'),
 'expected_stock_day_keys':actual==want,'no_excluded_fills':not bool(actual&ek),
 'no_duplicate_stock_date_latency':not fills.duplicated(['trade_date','ts_code','latency_ms']).any(),
 'all_four_delays_each_event':bool((fills.groupby(['trade_date','ts_code']).size()==4).all()) and set(fills.latency_ms)=={10,50,200,1000},
 'fill_values_valid':bool(fills.filled.isin([-1,0,1]).all()),'all_uncertainty_below_1pct':all(c['undetermined_rate']<=0.01 for c in counts.values()),
 'input_tape_sha256_unchanged':all_hashes_unchanged}
metadata=json.loads((OUT/'metadata_audit.json').read_text())
eligible=days[~days.set_index(['trade_date','ts_code']).index.isin(pd.MultiIndex.from_tuples(list(ek)))]
missing_cols=['src_dup_order_exact','src_dup_order_conflict','src_dup_deal_exact','src_dup_deal_conflict']
missing=days[days[missing_cols].eq('').any(axis=1)]
eligible_missing=missing[missing.qc=='ok']
result={'mechanical_checks':mechanical,'mechanical_passed':all(mechanical.values()),
        'source_duplicate_metadata_complete':len(missing)==0,
        'missing_duplicate_counters_rows':len(missing),'missing_duplicate_counters_eligible_rows':len(eligible_missing),
        'missing_counter_source_dates':missing.trade_date.value_counts().to_dict(),
        'review_status':'r4 output reproduced; source deduplication metadata incomplete' if len(missing) else 'r4 output reproduced; metadata complete',
        'stock_days':checks['stock_days'],'excluded':checks['excluded'],'eligible':len(eligible),
        'failed_checks_raw':checks['failed_checks_raw'],'failed_checks_eligible':checks['failed_checks_eligible'],
        'qualifying_stock_days':len(actual),'fills_rows':len(fills),'fill_rates':counts,
        'eligible_diagnostic_by_reason':expected.reason.value_counts().to_dict(),
        'eligible_open_at_limit':int((eligible.open_at_limit.astype(int)==1).sum()),
        'eligible_no_first_seal':int((eligible.first_seal_seq.astype(int)==0).sum()),
        'qc_ok_mean_snap_match_tol1s':float(pd.to_numeric(eligible.snap_match_rate_tol1s,errors='coerce').mean()),
        'qc_ok_mean_limit_queue_match_tol1s':float(pd.to_numeric(eligible.limit_snap_match_rate_tol1s,errors='coerce').mean()),
        'fill_kind_all_delays':fills.fill_kind.value_counts().to_dict(),
        'no_new_exclusions':True,'no_cpp_or_models_or_raw_ticks':True,
        'independent_raw_root_cause_or_149_equivalence_test':False,
        'output_sha256':{n:sha(OUT/'validation'/n) for n in ['checks.json','fills.csv']}}
(OUT/'audit_summary.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
assert all(mechanical.values()),mechanical
print('Independent r4 results reproduced. Eligible failures:',checks['failed_checks_eligible'],
      '; source-counter gaps:',len(missing),'including',len(eligible_missing),'qc=ok.',flush=True)
