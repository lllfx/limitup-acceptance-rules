"""Read-only explanation of the failed identity guard; inspect development rows only."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

BASE = Path('/workspace/public/paper3/limitup_pilot')
OUT = BASE / 'sealed_execution_003'
frozen = pd.read_parquet(BASE / 'events_frozen_001/events.parquet').sort_values(['trade_date', 'ts_code']).reset_index(drop=True)
dev = pd.read_parquet(BASE / 'events_sealed_002/events_sealed.parquet',
                      filters=[('trade_date', '<=', '20251231')]).sort_values(['trade_date', 'ts_code']).reset_index(drop=True)
assert (dev.trade_date <= '20251231').all()
key = pd.MultiIndex.from_frame(dev[['trade_date', 'ts_code']])
fkey = pd.MultiIndex.from_frame(frozen[['trade_date', 'ts_code']])
extra = dev[~key.isin(fkey)]
matched = dev[key.isin(fkey)].reset_index(drop=True)
assert len(matched) == len(frozen)
assert pd.MultiIndex.from_frame(matched[['trade_date', 'ts_code']]).equals(fkey)
details = {'scope': 'development rows <= 20251231 only; no sealed-period outcome statistics',
           'changed_rule': False, 'additional_fits': False,
           'frozen_last_day': frozen.trade_date.max(), 'extra_rows': len(extra),
           'extra_by_date': {str(k): int(v) for k, v in extra.groupby('trade_date').size().items()},
           'extra_label_date_after_development_cutoff': int((extra.next_date > '20251231').sum()),
           'extra_label_date_in_development': int((extra.next_date <= '20251231').sum()),
           'extra_training_eligible_under_registered_rule': int(((extra.next_date <= '20251231') & extra.hold_sample & extra.next_ok & (extra.trade_date >= '20200301')).sum()),
           'extra_keys_and_label_dates': extra[['trade_date', 'ts_code', 'next_date']].to_dict('records'),
           'text_columns': {}}
for col in ('industry', 'last_time'):
    a, b = matched[col], frozen[col]
    raw_same = a.astype(str).eq(b.astype(str))
    a_missing, b_missing = a.isna(), b.isna()
    normalized_same = (a_missing & b_missing) | (~a_missing & ~b_missing & raw_same)
    details['text_columns'][col] = {
        'guard_differences': int((~raw_same).sum()),
        'both_missing_among_differences': int((~raw_same & a_missing & b_missing).sum()),
        'differences_after_missing_normalization': int((~normalized_same).sum()),
        'new_types_on_differences': sorted({type(x).__name__ for x in a[~raw_same]}),
        'frozen_types_on_differences': sorted({type(x).__name__ for x in b[~raw_same]})}

settled = (matched.next_date.fillna('9') <= '20251231').to_numpy() & (frozen.next_date.fillna('9') <= '20251231').to_numpy()
future = {c for c in frozen if c.startswith('next_')} | {'cont', 'hold_ret', 'seal_ret'}
numeric_checked, numeric_differences = [], []
for col in frozen:
    if frozen[col].dtype.kind not in 'fiub':
        continue
    mask = settled if col in future else np.ones(len(frozen), bool)
    same = np.array_equal(matched.loc[mask, col].to_numpy(float), frozen.loc[mask, col].to_numpy(float), equal_nan=True)
    numeric_checked.append(col)
    if not same:
        numeric_differences.append(col)
details['numeric_columns_checked'] = len(numeric_checked)
details['numeric_columns_with_differences'] = numeric_differences
(OUT / 'development_guard_diagnosis.json').write_text(json.dumps(details, indent=2, ensure_ascii=False) + '\n')
print(json.dumps({k:v for k,v in details.items() if k not in ('extra_keys_and_label_dates',)}, ensure_ascii=False))
