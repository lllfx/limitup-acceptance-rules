"""Reproduction of the read-only inline training identity check used in this report; no fits."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

base = Path('/workspace/public/paper3/limitup_pilot')
frozen = pd.read_parquet(base / 'events_frozen_001/events.parquet').sort_values(['trade_date', 'ts_code']).reset_index(drop=True)
dev = pd.read_parquet(base / 'events_sealed_002/events_sealed.parquet', filters=[('trade_date', '<=', '20251231')]).sort_values(['trade_date', 'ts_code']).reset_index(drop=True)
def select(x):
    return x[x.hold_sample.astype(bool) & x.next_ok.astype(bool) & (x.trade_date >= '20200301') & (x.next_date <= '20251231')].reset_index(drop=True)
a, b = select(frozen), select(dev)
assert a[['trade_date', 'ts_code']].equals(b[['trade_date', 'ts_code']])
numeric = [c for c in frozen if frozen[c].dtype.kind in 'fiub']
different = [c for c in numeric if not np.array_equal(a[c].to_numpy(float), b[c].to_numpy(float), equal_nan=True)]
assert not different
print(json.dumps({'frozen_rows': len(a), 'new_rows': len(b), 'keys_identical': True, 'numeric_columns_checked': len(numeric), 'numeric_mismatches': different}, indent=2))
