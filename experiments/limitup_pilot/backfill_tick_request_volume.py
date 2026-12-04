"""Fill request boundary volumes from existing pre-event daily history, without changing the sample."""
import argparse
import collections
import csv
from decimal import Decimal, ROUND_HALF_EVEN
import gzip
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rd = csv.DictReader(f)
        return rd.fieldnames, list(rd)


def write(path, fields, rows):
    with path.open('x', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def write_ready(out, fields, rows, info):
    """Operational export only: isolate listing-first-day rows, preserving the full master."""
    _, excluded = read(out / 'no_prior_history_133.csv')
    keys = {(r['trade_date'], r['ts_code']) for r in excluded}
    assert len(keys) == 133
    ready = [r for r in rows if (r['trade_date'], r['ts_code']) not in keys]
    assert len(ready) == len(rows) - 133
    assert all(all(r[k] for k in ('pre_close','up_limit','down_limit','prev_vol_shares')) for r in ready)
    assert all(Decimal(r['prev_vol_shares']) > 0 for r in ready)
    path = out / 'tick_request_ready.csv'
    write(path, fields, ready)
    by_year = collections.defaultdict(collections.Counter)
    for r in ready:
        by_year[r['trade_date'][:4]][r['reason']] += 1
    ready_info = {
        'rows': len(ready), 'days': len({r['trade_date'] for r in ready}),
        'stocks': len({r['ts_code'] for r in ready}),
        'range': [min(r['trade_date'] for r in ready),max(r['trade_date'] for r in ready)],
        'by_year': dict(by_year), 'sha256': sha(path),
        'source_request_sha256': info['source_request_sha256'],
        'source_backfilled_sha256': info['sha256'],
        'excluded_listing_first_day': len(keys),
        'missing_replay_input_fields': 0,
        'scope': 'Operational tick export; no change to frozen daily experiment contracts or results',
    }
    (out / 'tick_request_ready.json').write_text(json.dumps(ready_info,indent=2)+'\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw', type=Path, required=True)
    ap.add_argument('--request', type=Path, required=True)
    ap.add_argument('--audit', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    fields, rows = read(a.request)
    original = [dict(r) for r in rows]
    info = json.loads(a.request.with_suffix('.json').read_text())
    assert sha(a.request) == info['sha256']
    assert all('20200101' <= r['trade_date'] <= '20251231' for r in rows)
    _, audited = read(a.audit / 'missing_prior_volume_135.csv')
    lookup = {(r['trade_date'], r['ts_code']): r for r in audited}
    a.out.mkdir(exist_ok=False)
    cache, inputs, patches, no_history = {}, {}, [], []
    for r in rows:
        if r['prev_vol_shares']:
            continue
        evidence = lookup.get((r['trade_date'], r['ts_code']))
        if evidence and evidence['is_listing_date'] == 'True':
            no_history.append({**r, 'list_date': evidence['stock_basic_list_date'],
                               'status': 'listing_first_day_has_no_prior_trading_volume'})
            continue
        source_date = evidence['latest_prior_local_daily_date'] if evidence else '20191231'
        if not evidence:
            assert r['trade_date'] == '20200102'
        assert source_date and source_date < r['trade_date'] and source_date <= '20251231'
        p = a.raw / 'daily' / (source_date + '.csv.gz')
        if source_date not in cache:
            inputs[str(p)] = sha(p)
            with gzip.open(p, 'rt') as f:
                bars = list(csv.DictReader(f))
            assert all(b['trade_date'] == source_date for b in bars)
            assert len({b['ts_code'] for b in bars}) == len(bars)
            cache[source_date] = {b['ts_code']: b for b in bars}
        bar = cache[source_date][r['ts_code']]
        lots = Decimal(bar['vol'])
        assert lots.is_finite() and lots > 0
        value = str((lots * 100).quantize(Decimal('1'), rounding=ROUND_HALF_EVEN))
        r['prev_vol_shares'] = value
        patches.append({'trade_date': r['trade_date'], 'ts_code': r['ts_code'],
                        'source_trade_date': source_date, 'source_vol_lots': bar['vol'],
                        'prev_vol_shares': value, 'source_file': str(p),
                        'rule': 'previous_stock_daily_row; lots_times_100_round_half_even'})
    assert len(patches) == 38 and len(no_history) == 133
    changes = [(before,after) for before,after in zip(original,rows) if before != after]
    assert len(changes) == 38
    assert all(not b['prev_vol_shares'] and all(b[k] == c[k] for k in fields if k != 'prev_vol_shares')
               for b,c in changes)
    csv_path = a.out / 'tick_request.csv'
    write(csv_path, fields, rows)
    write(a.out / 'volume_backfill_38.csv', list(patches[0]), patches)
    write(a.out / 'no_prior_history_133.csv', fields + ['list_date','status'], no_history)
    after_info = dict(info)
    after_info.update(sha256=sha(csv_path), source_request_sha256=info['sha256'],
                      volume_backfilled=38, remaining_missing_prev_vol_shares=133,
                      sample_changed=False, missing_reason='listing_first_day_no_history')
    (a.out / 'tick_request.json').write_text(json.dumps(after_info,indent=2)+'\n')
    write_ready(a.out, fields, rows, after_info)
    manifest = {'input_sha256': inputs, 'request_sha256': sha(a.request),
                'audit_summary_sha256': sha(a.audit / 'summary.json'),
                'script_sha256': sha(Path(__file__)),
                'output_sha256': {p.name:sha(p) for p in a.out.iterdir() if p.is_file()},
                'raw_modified': False, 'frozen_code_modified': False,
                'only_changed_field': 'prev_vol_shares', 'changed_rows': len(changes),
                'units': 'shares; source daily.vol in lots of 100 shares',
                'semantics': 'previous observed stock trading day, matching export groupby.shift; not previous exchange calendar day'}
    (a.out / 'backfill_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Backfill complete:', a.out)


if __name__ == '__main__':
    main()
