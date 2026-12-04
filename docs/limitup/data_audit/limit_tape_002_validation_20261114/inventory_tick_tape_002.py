import collections
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path

root=Path('/workspace/public/paper3/limitup_pilot/tick_tape_002')
out=Path('/workspace/public/paper3/limitup_pilot/tick_tape_validation_002')
request=Path('/workspace/public/paper3/limitup_pilot/tick_request_001_backfilled/tick_request_ready.csv')
with request.open() as f:
    requests={(r['trade_date'],r['ts_code']):r for r in csv.DictReader(f) if r['trade_date'].startswith('2023')}
days=[]
hashes={}
sizes=collections.Counter()
issues=[]
required=['trade_date','ts_code','upper','pre_close','open_px','close_px','open_at_limit',
          'first_touch_seq','first_touch_time','first_seal_seq','first_seal_time',
          'pre_vol','pre_amount','pre_vol_at_upper','n_events','snap_match_rate']
required += [p+'_'+w for w in ('1s','5s','30s','300s') for p in
             ('buy_aggr_vol','sell_aggr_vol','buy_order_qty','buy_cancel_qty','ask_qty_at_upper')]
for path in sorted(root.glob('2023*/*.day.csv')):
    date=path.parent.name
    assert len(date)==8 and date.isdigit() and date.startswith('2023')
    with path.open() as f:
        reader=csv.DictReader(f)
        rows=list(reader)
        fields=reader.fieldnames
    missing=[c for c in required if c not in fields]
    if missing or len(rows)!=1:
        issues.append({'file':str(path),'missing_columns':missing,'rows':len(rows)})
        continue
    day=rows[0]
    key=(date,day['ts_code'])
    assert day['trade_date']==date and day['ts_code']==path.name[:6]+'.SZ'
    assert key in requests
    original=requests[key]
    assert Decimal(day['upper'])==Decimal(original['up_limit'])*10000
    assert Decimal(day['pre_close'])==Decimal(original['pre_close'])*10000
    tape=path.with_name(path.name[:-len('.day.csv')]+'.tape.csv.gz')
    assert tape.is_file()
    for p,kind in ((path,'day'),(tape,'tape')):
        sizes[kind+'_files']+=1
        sizes[kind+'_bytes']+=p.stat().st_size
    hashes[str(path.relative_to(root))]=hashlib.sha256(path.read_bytes()).hexdigest()
    days.append(day)
keys={(r['trade_date'],r['ts_code']) for r in days}
assert len(keys)==len(days)
missing_keys=requests.keys()-keys
meta={'stock_days':len(days),'request_2023_rows':len(requests),'exact_request_coverage':not missing_keys,
      'missing_request_keys':[{'trade_date':d,'ts_code':c} for d,c in sorted(missing_keys)],
      'all_identity_and_input_prices_match':True,'required_day_fields_issues':issues,
      'file_sizes':dict(sizes),'request_sha256':hashlib.sha256(request.read_bytes()).hexdigest(),
      'nonzero_first_seal_days':sum(int(r['first_seal_seq'])>0 for r in days),
      'open_at_limit_days':sum(int(r['open_at_limit'])==1 for r in days)}
with (root/'days_2023.csv').open() as f:
    aggregated=list(csv.DictReader(f))
meta['source_qc_counts']=dict(collections.Counter(r['qc'] for r in aggregated))
meta['source_qc_reasons']=dict(collections.Counter(r.get('qc_reasons','') for r in aggregated))
(out/'input_inventory.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
(out/'day_input_sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
print('2023 tape identities and input prices verified:',len(days),'stock-days')
