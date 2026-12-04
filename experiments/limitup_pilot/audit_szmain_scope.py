"""Preflight the registered szmain price filter without fitting any models."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd

from limitup_pilot import build_events, restrict_market, CONTRACT_REPORT, HARD_END


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw', required=True)
    ap.add_argument('--expected-listing-days', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    a = ap.parse_args()
    a.out.mkdir(exist_ok=False)
    expected = pd.read_csv(a.expected_listing_days, dtype=str)
    expected_keys = set(zip(expected.trade_date, expected.ts_code))
    assert len(expected_keys) == 133
    # Alpha features do not affect cohort selection. This is a read-only cohort
    # audit, not a pilot with an overridden feature configuration.
    ev, days = build_events(a.raw, '20200101', HARD_END, with_alpha=False,
                            keep_suspended=True, contract='v2')
    report = {'note': 'Preflight only; no fits; Alpha158 values not computed; cohort logic unchanged',
              'commit': subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),
              'source_sha256': {n:hashlib.sha256((Path(__file__).parent/n).read_bytes()).hexdigest()
                                for n in ('limitup_pilot.py','audit_szmain_scope.py')},
              'expected_list_sha256': hashlib.sha256(a.expected_listing_days.read_bytes()).hexdigest(),
              'default_read_range': ['20200101', HARD_END], 'market_days': len(days),
              'contract_before_market_filter': copy.deepcopy(CONTRACT_REPORT), 'cohorts': {}}
    columns = [c for c in ('trade_date','ts_code','name','limit','pre_close','up_limit','close',
                           'first_time','first_secs','next_date','next_ok','hold_sample') if c in ev]
    for label,data in [('prediction',ev[ev.next_ok].copy()),('decision',ev.copy())]:
        selected = restrict_market(data, 'szmain')
        counts = copy.deepcopy(CONTRACT_REPORT['market'])
        code = data.ts_code
        board = code.str.endswith('.SZ') & code.str[:3].isin(('000','001','002','003'))
        selected_keys = set(zip(selected.trade_date,selected.ts_code))
        rejected = data[board & pd.Series([(d,c) not in selected_keys
                        for d,c in zip(data.trade_date,data.ts_code)],index=data.index)][columns].copy()
        rejected['expected_rounded_10pct_up'] = np.floor(rejected.pre_close*110+0.5+1e-6)/100
        rejected['is_known_listing_day'] = [(d,c) in expected_keys for d,c in zip(rejected.trade_date,rejected.ts_code)]
        assert len(rejected) == counts['dropped_not_10pct_limit']
        rejected.to_csv(a.out / (label+'_dropped_not_10pct.csv'),index=False)
        extra = rejected[~rejected.is_known_listing_day]
        extra.to_csv(a.out / (label+'_unexpected_drops.csv'),index=False)
        missing = expected_keys - set(zip(rejected.trade_date,rejected.ts_code))
        report['cohorts'][label] = {'market':counts,'by_year':{str(y):int(n) for y,n in rejected.groupby(rejected.trade_date.str[:4]).size().items()},
                                  'unexpected_drops':len(extra),
                                  'expected_listing_days_not_in_rejected_cohort':[{'trade_date':d,'ts_code':c} for d,c in sorted(missing)]}
    report['safe_to_continue_scope_check'] = all(c['unexpected_drops']==0 and c['market']['dropped_not_10pct_limit']<=133
                                               for c in report['cohorts'].values())
    (a.out/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Preflight complete; scope findings saved to',a.out)


if __name__ == '__main__':
    main()
