"""Readback audit of the three frozen tables; no feature build or model fitting."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import pandas as pd

base=Path('/workspace/public/paper3/limitup_pilot')
out=base/'events_freeze_compare_001'
repo=Path('/tmp/recap_freeze_events_repeat_21f359a')
sys.path.insert(0,str(repo/'experiments/limitup_pilot'))
from freeze_events import col_hash
from limitup_pilot import HOLD_GROUPS
sha=lambda b:hashlib.sha256(b).hexdigest()
reference=None; results=[]
for number in [1,2,3]:
    root=base/f'events_frozen_{number:03d}'
    ev=pd.read_parquet(root/'events.parquet')
    declared=json.loads((root/'events.sha256.json').read_text())
    columns={c:col_hash(ev[c]) for c in ev}
    annual={}
    for year in [2023,2024,2025]:
        g=ev[(ev.year==year)&ev.hold_sample&ev.next_ok]
        annual[str(year)]={'rows':len(g),'keys':sha('\x1f'.join(g.trade_date+g.ts_code).encode()),'cont':col_hash(g.cont)}
    entry={'run':root.name,'rows':len(ev),'columns':len(ev.columns),
           'date_min':ev.trade_date.min(),'date_max':ev.trade_date.max(),
           'unique_date_code':not ev.duplicated(['trade_date','ts_code']).any(),
           'sorted_date_code':ev[['trade_date','ts_code']].equals(ev[['trade_date','ts_code']].sort_values(['trade_date','ts_code']).reset_index(drop=True)),
           'readback_column_hashes':columns,'readback_all':sha(json.dumps(columns,sort_keys=True).encode()),
           'serialization_changed_columns':[c for c in ev if columns[c]!=declared['columns'][c]],
           'hold_177_features_match_prewrite':all(columns[c]==declared['columns'][c] for group in HOLD_GROUPS.values() for c in group),
           'labels_match_prewrite':{c:columns[c]==declared['columns'][c] for c in ['cont','hold_ret','next_intraday']},
           'forecast_samples':annual}
    # Recreate only the in-memory representation, in an audit copy. Never rewrite source artifacts.
    restored=ev.copy()
    for c in ['industry','last_time']:restored[c]=restored[c].fillna(np.nan)
    restored['next_px_u']=restored['next_px_u'].astype(object)
    entry['restored_representation_matches_prewrite']=all(col_hash(restored[c])==declared['columns'][c] for c in restored)
    if reference is None:reference=entry
    entry['readback_hash_mismatches_first']=[c for c in sorted(set(columns)|set(reference['readback_column_hashes'])) if columns.get(c)!=reference['readback_column_hashes'].get(c)]
    entry['forecast_samples_match_first']=annual==reference['forecast_samples']
    results.append(entry)
(out/'readback_audit.json').write_text(json.dumps({'runs':results,'scope':'Read-only audits; no fits, no feature regeneration, no frozen output rewrites.'},indent=2)+'\n')
print('Readback audit saved. Runs:',len(results),'mismatch counts:',[len(r['readback_hash_mismatches_first']) for r in results],flush=True)
