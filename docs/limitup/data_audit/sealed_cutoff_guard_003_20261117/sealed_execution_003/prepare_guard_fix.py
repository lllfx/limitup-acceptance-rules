"""Prepare a reviewable, unapplied guard fix; no model evaluation or source mutation."""
from pathlib import Path
import ast
import difflib
import json
import numpy as np
import pandas as pd

BASE = Path('/workspace/public/paper3/limitup_pilot')
OUT = BASE / 'sealed_execution_003'
SRC = Path('/tmp/recap_sealed_2830147/experiments/limitup_pilot/freeze_events_sealed.py')
original = SRC.read_text()
old_extra = '''    if len(extra) and extra["trade_date"].min() <= frozen["trade_date"].max():
        problems.append("%d development rows before the frozen table's last day are not in the frozen table" % len(extra))'''
new_extra = '''    # Appending future daily data can reveal the next date of historical suspended stocks.
    # New historical rows are allowed only if all their labels are strictly after HARD_END;
    # sealed_eval.py excludes such rows from training with nxt <= HARD_END.
    if not extra_have_only_future_labels(extra, HARD_END):
        problems.append("new development rows include a missing or development-period label date")'''
old_compare = '''            same = np.array_equal(a.to_numpy(float), b.to_numpy(float), equal_nan=True) if frozen[c].dtype.kind in "fiub" \\
                else a.astype(str).equals(b.astype(str))'''
new_compare = '''            same = same_values(a, b, frozen[c].dtype.kind in "fiub")'''
helper = '''
def extra_have_only_future_labels(extra, cutoff):
    """Allow extra historical rows only when none can be used by the registered training rule."""
    return bool((extra["next_date"].notna() & (extra["next_date"] > cutoff)).all())


def same_values(a, b, numeric):
    """Keep exact numerical comparison; normalize only missing representations in text columns."""
    if numeric:
        return np.array_equal(a.to_numpy(float), b.to_numpy(float), equal_nan=True)
    both_missing = a.isna() & b.isna()
    both_present = a.notna() & b.notna()
    return bool((both_missing | (both_present & a.astype(str).eq(b.astype(str)))).all())

'''
assert original.count(old_extra) == 1 and original.count(old_compare) == 1
proposed = original.replace(old_extra, new_extra).replace(old_compare, new_compare)
proposed = proposed.replace('\ndef main():', helper + '\ndef main():', 1)
ast.parse(proposed)
dest = OUT / 'proposed_guard_fix'
dest.mkdir(exist_ok=False)
(dest / 'freeze_events_sealed.py').write_text(proposed)
patch = ''.join(difflib.unified_diff(original.splitlines(True), proposed.splitlines(True),
             fromfile='a/experiments/limitup_pilot/freeze_events_sealed.py',
             tofile='b/experiments/limitup_pilot/freeze_events_sealed.py'))
(dest / 'guard_fix.patch').write_text(patch)
scope = {'np': np, 'pd': pd}
exec(helper, scope)
equal, future = scope['same_values'], scope['extra_have_only_future_labels']
tests = {
    'nan_vs_none_text_accepted': equal(pd.Series([np.nan, '093000']), pd.Series([None, '093000']), False),
    'changed_text_rejected': not equal(pd.Series(['A']), pd.Series(['B']), False),
    'missing_vs_literal_nan_rejected': not equal(pd.Series([np.nan]), pd.Series(['nan']), False),
    'missing_vs_empty_text_rejected': not equal(pd.Series([None]), pd.Series(['']), False),
    'tiny_numeric_change_rejected': not equal(pd.Series([1.0]), pd.Series([1.0 + 1e-12]), True),
    'same_numeric_nan_accepted': equal(pd.Series([np.nan, 1.0]), pd.Series([np.nan, 1.0]), True),
    'future_only_extra_accepted': future(pd.DataFrame({'next_date': ['20260105']}), '20251231'),
    'settled_extra_rejected': not future(pd.DataFrame({'next_date': ['20251231']}), '20251231'),
    'missing_label_date_rejected': not future(pd.DataFrame({'next_date': [None]}), '20251231'),
    'empty_extras_accepted': future(pd.DataFrame({'next_date': pd.Series([], dtype=str)}), '20251231')}
assert all(tests.values())
(dest / 'known_answer_checks.json').write_text(json.dumps({'all_passed': True, 'checks': tests,
    'production_source_modified': False, 'build_rerun': False, 'sealed_evaluation_started': False}, indent=2) + '\n')
print('Unapplied guard patch prepared; 10 known-answer checks passed; no evaluation run')
