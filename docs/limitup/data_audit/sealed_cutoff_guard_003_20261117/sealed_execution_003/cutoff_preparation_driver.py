"""Record user's cutoff amendment before diagnosis; use unchanged frozen scripts."""
import datetime as dt
import json
from pathlib import Path

BASE = Path('/workspace/public/paper3')
ORIGINAL = BASE / 'data/raw_sealed_2026_001'
VIEW = BASE / 'data/raw_sealed_2026_to_20261116_001'
OUT = BASE / 'limitup_pilot/sealed_execution_003'
assert not OUT.exists()
VIEW.mkdir(exist_ok=False)
counts = {}
excluded = {}
for kind in ('daily', 'stk_limit', 'limit_list_d', 'stock_st'):
    (VIEW / kind).mkdir()
    counts[kind] = 0
    excluded[kind] = []
    cutoff = '202611' if kind == 'stock_st' else '20261116'
    for p in sorted((ORIGINAL / kind).glob('*.csv.gz')):
        key = p.name.split('.')[0]
        if key <= cutoff:
            (VIEW / kind / p.name).symlink_to(p)
            counts[kind] += 1
        else:
            excluded[kind].append(p.name)
note = {'recorded_before_diagnosis_and_evaluation_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
        'user_instruction': '应该是数据还没有更新 结束日期改成 20261116',
        'source_commit': '28301473acd41adeac256025e09cf753ce9d13cf',
        'effective_input_end': '20261116', 'expected_last_scored_event_day': '20261113',
        'reason_for_last_event': '2026-11-14/15 are weekends; 11-16 supplies the next-trading-day label',
        'unchanged': ['model', 'seeds', 'features', 'acceptance_thresholds', 'primary_endpoint_definition', 'strict_subwindow_start'],
        'raw_files_modified': False, 'fresh_symlink_view': str(VIEW), 'counts': counts, 'excluded_filenames': excluded,
        'stock_st_note': 'Monthly file retained; frozen builder filters ST rows to --end',
        'previous_failed_execution': 'sealed_execution_002', 'formal_evaluation_previously_started': False}
# Save the amendment beside the view before the diagnostic can read any row.
(VIEW / 'CUTOFF_AMENDMENT.json').write_text(json.dumps(note, indent=2, ensure_ascii=False) + '\n')
text = Path('/tmp/recap_sealed_revision1_prepare_002.py').read_text()
text = text.replace("OUT = PILOT / 'sealed_execution_002'", "OUT = PILOT / 'sealed_execution_003'")
text = text.replace("RAW = BASE / 'data/raw_sealed_2026_001'", "RAW = BASE / 'data/raw_sealed_2026_to_20261116_001'")
text = text.replace("'--end', '20261117'", "'--end', '20261116'")
text = text.replace("built['last_day'] == '20261117'", "built['last_day'] == '20261116'")
text = text.replace("'amendment': 1,", "'amendment': 1, 'user_cutoff_amendment': '20261116',")
driver = Path('/tmp/recap_sealed_prepare_driver_003.py')
driver.write_text(text)
exec(compile(text, str(driver), 'exec'))
