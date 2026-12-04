import collections
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

repo=Path('/workspace/public/paper3/Recap')
sys.path.insert(0,str(repo/'experiments/limitup_tick'))
from limit_tape import read_tape
root=Path('/workspace/public/paper3/limitup_pilot/tick_tape_002')
out=Path('/workspace/public/paper3/limitup_pilot/tick_tape_validation_002')
checks=json.loads((out/'checks.json').read_text())
with (root/'days_2023.csv').open() as f:
    meta={(r['trade_date'],r['ts_code']):r for r in csv.DictReader(f)}
assert len(checks['problems'])==checks['failed_checks']
failures=[]
examples={}
stats=collections.Counter()
tape_hashes={}
for p in checks['problems']:
    date,code=p['trade_date'],p['ts_code']
    m=meta[(date,code)]
    failures.append({**p,'problems':' | '.join(p['problems']),'qc':m['qc'],
                     'qc_reasons':m['qc_reasons'],'unknown_ref':m['unknown_ref'],
                     'ref_without_a':m['ref_without_a'],'row_seq_regress':m['row_seq_regress'],
                     'crossed_bid_unrepaired':m['crossed_bid_unrepaired']})
    path=root/date/(code[:6]+'.tape.csv.gz')
    tape_hashes[str(path.relative_to(root))]=hashlib.sha256(path.read_bytes()).hexdigest()
    t=read_tape(path)
    seq=t.seq.to_numpy(np.int64)
    ds=np.diff(seq)
    stats['bad_stock_days_with_duplicate_seq']+=int(t.seq.duplicated().any())
    stats['bad_stock_days_with_seq_regression']+=int((ds<0).any())
    stats['bad_stock_days_with_time_regression']+=int((np.diff(t.time.to_numpy(np.int64))<0).any())
    locations={}
    noninc=np.flatnonzero(ds<=0)
    if len(noninc):
        locations['seq not strictly increasing']=int(noninc[0]+1)
    neg=(t[['qty','order_rest','limit_bid_qty','ask1_qty']]<0).any(axis=1).to_numpy()
    if neg.any(): locations['negative quantity']=int(np.flatnonzero(neg)[0])
    known=set(t.loc[t.kind=='A','order_seq'])
    missing=(t.kind!='A')&~t.order_seq.isin(known)
    if missing.any():
        i=int(np.flatnonzero(missing.to_numpy())[0])
        locations['F/C/X row refers to an order without an A row']=i
        locations['F/C/X row precedes the A row of its order']=i
    prev=t.groupby('order_seq').order_rest.shift(1).fillna(0).to_numpy(np.int64)
    reconstructed=np.cumsum(t.order_rest.to_numpy(np.int64)-prev)
    mismatch=reconstructed!=t.limit_bid_qty.to_numpy(np.int64)
    if mismatch.any(): locations['limit_bid_qty differs from the sum of order remainders']=int(np.flatnonzero(mismatch)[0])
    x=(t.kind=='X')&(t.time>=93000000)&(t.time<145700000)
    if x.any(): locations['X row inside continuous trading']=int(np.flatnonzero(x.to_numpy())[0])
    if 'queue left at the close but close price is below the limit' in p['problems']:
        locations['queue left at the close but close price is below the limit']=len(t)-1
    for kind,i in locations.items():
        if kind in examples:
            continue
        item={'trade_date':date,'ts_code':code,'tape_data_row_1based':i+1,
              'csv_line_1based':i+2,'row':t.iloc[i].to_dict(),
              'previous_row':t.iloc[i-1].to_dict() if i else None,
              'source_qc':m['qc'],'source_qc_reasons':m['qc_reasons']}
        if kind.startswith('limit_bid_qty'):
            item['sum_latest_order_remainders']=int(reconstructed[i])
            item['reported_limit_bid_qty']=int(t.limit_bid_qty.iloc[i])
        if kind.startswith('queue left'):
            item['close_px']=m['close_px'];item['upper']=m['upper']
        examples[kind]=item
with (out/'failed_stock_days.csv').open('x',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(failures[0]));w.writeheader();w.writerows(failures)
(out/'failure_examples.json').write_text(json.dumps(examples,ensure_ascii=False,indent=2,default=lambda n:n.item())+'\n')
(out/'failed_tape_sha256.json').write_text(json.dumps(tape_hashes,indent=2)+'\n')
summary={'failed_stock_days':len(failures),
         'by_date':dict(collections.Counter(r['trade_date'] for r in failures)),
         'by_problem':dict(collections.Counter(s for r in checks['problems'] for s in r['problems'])),
         'failed_source_qc':dict(collections.Counter(r['qc'] for r in failures)),
         'source_bad_total':sum(r['qc']=='bad' for r in meta.values()),
         'source_bad_that_passed_structure':sum(r['qc']=='bad' for r in meta.values())-sum(r['qc']=='bad' for r in failures),
         'sequence_detail':dict(stats)}
(out/'failure_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
