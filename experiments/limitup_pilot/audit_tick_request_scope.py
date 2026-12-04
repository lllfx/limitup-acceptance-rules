"""Read-only audit of missing prior volume and limit-price scope; no relabeling."""
import argparse
import collections
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import gzip
import hashlib
import json
from pathlib import Path
import re

import pandas as pd


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def classify(row):
    try:
        up, pre = Decimal(row['up_limit']), Decimal(row['pre_close'])
        if not (up.is_finite() and pre.is_finite()) or up <= 0 or pre <= 0:
            return 'invalid', ''
        side = 'below' if up < pre * Decimal('1.095') else 'above' if up > pre * Decimal('1.105') else 'inside'
        return side, str(up / pre)
    except (InvalidOperation, ValueError, KeyError):
        return 'invalid', ''


def write_csv(path, rows, fields):
    with path.open('x', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def matches_rounded_10pct(row):
    side, _ = classify(row)
    if side == 'invalid':
        return False
    return Decimal(row['up_limit']) == (Decimal(row['pre_close']) * Decimal('1.10')).quantize(
        Decimal('0.01'), rounding=ROUND_HALF_UP)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw', required=True, type=Path)
    ap.add_argument('--request', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    args = ap.parse_args()
    with args.request.open(newline='') as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    if not rows or any(not ('20200101' <= r['trade_date'] <= '20251231') for r in rows):
        raise ValueError('Request must contain only 2020..2025 stock-days')
    args.out.mkdir(parents=True, exist_ok=False)
    hashes = {str(args.request): sha256(args.request)}
    summary_path = args.request.with_suffix('.json')
    info = json.loads(summary_path.read_text())
    assert hashes[str(args.request)] == info['sha256']
    first_request_date = min(r['trade_date'] for r in rows)
    missing = [r for r in rows if not r['prev_vol_shares'].strip()]
    suspects = [r for r in missing if r['trade_date'] != first_request_date]
    codes = {r['ts_code'] for r in suspects}
    assert len(codes) == len(suspects)
    last_needed = max(r['trade_date'] for r in suspects)
    earliest, first_in_window, latest_before = {}, {}, {}
    requested_dates = {r['ts_code']: r['trade_date'] for r in suspects}
    scanned_dates = []
    for path in sorted((args.raw / 'daily').glob('*.csv.gz')):
        if not re.fullmatch(r'\d{8}\.csv\.gz', path.name):
            continue
        day = path.name[:8]
        if day > last_needed or day > '20251231':
            continue
        hashes[str(path)] = sha256(path)
        df = pd.read_csv(path, usecols=['ts_code', 'trade_date', 'vol'], dtype=str)
        if not df['trade_date'].eq(day).all():
            raise ValueError('File/row date mismatch: ' + str(path))
        for r in df[df['ts_code'].isin(codes)].to_dict('records'):
            code = r['ts_code']
            earliest.setdefault(code, day)
            if day >= '20200101':
                first_in_window.setdefault(code, day)
            if day < requested_dates[code]:
                latest_before[code] = {'date': day, 'vol_lots': r['vol']}
        scanned_dates.append(day)
    basic_path = args.raw / 'static/stock_basic.csv.gz'
    hashes[str(basic_path)] = sha256(basic_path)
    # Existing downloader requested these fields in this order; the relay
    # supplied no header. This is also the schema used by pipeline/common.py.
    basic_fields = ['ts_code', 'symbol', 'name', 'area', 'industry', 'market',
                    'exchange', 'list_status', 'list_date', 'delist_date']
    with gzip.open(basic_path, 'rt') as f:
        records = [r for r in csv.reader(f) if r]
    has_header = records[0][0] == 'ts_code'
    if has_header:
        basic_fields, records = records[0], records[1:]
    if any(len(r) != len(basic_fields) for r in records):
        raise ValueError('Unexpected stock_basic row length')
    basic_rows = [dict(zip(basic_fields, r)) for r in records if r[0] in codes]
    assert len({r['ts_code'] for r in basic_rows}) == len(basic_rows)
    basic = {r['ts_code']: r for r in basic_rows}
    checks = []
    for r in suspects:
        side, ratio = classify(r)
        list_date = basic.get(r['ts_code'], {}).get('list_date', '')
        checks.append({**r, 'first_local_daily_date': earliest.get(r['ts_code'], ''),
                       'is_first_local_daily': earliest.get(r['ts_code']) == r['trade_date'],
                       'first_daily_date_in_2020_window': first_in_window.get(r['ts_code'], ''),
                       'latest_prior_local_daily_date': latest_before.get(r['ts_code'], {}).get('date', ''),
                       'latest_prior_local_vol_lots': latest_before.get(r['ts_code'], {}).get('vol_lots', ''),
                       'stock_basic_list_date': list_date,
                       'is_listing_date': list_date == r['trade_date'],
                       'limit_ratio': ratio, 'ratio_class': side})
    by_year = {str(y): collections.Counter() for y in range(2020, 2026)}
    outside = []
    for r in rows:
        side, ratio = classify(r)
        c = by_year[r['trade_date'][:4]]
        c['total'] += 1
        c[side] += 1
        if side in ('below', 'above'):
            c['outside'] += 1
            c['outside_' + r['reason']] += 1
            rounded = matches_rounded_10pct(r)
            c['outside_matches_rounded_10pct'] += int(rounded)
            outside.append({**r, 'limit_ratio': ratio, 'ratio_class': side,
                            'matches_10pct_rounded_to_cent': rounded})
    # Inspect existing prior-day input without changing the export or its defaults.
    prior_path = args.raw / 'daily/20191231.csv.gz'
    hashes[str(prior_path)] = sha256(prior_path)
    with gzip.open(prior_path, 'rt') as f:
        prior = {r['ts_code']: r for r in csv.DictReader(f)}
    boundary = []
    for r in missing:
        if r['trade_date'] != first_request_date:
            continue
        bar = prior.get(r['ts_code'], {})
        vol = bar.get('vol', '')
        shares = str(Decimal(vol) * 100) if vol else ''
        boundary.append({**r, 'prior_date': bar.get('trade_date', ''),
                         'prior_vol_lots': vol, 'available_prior_vol_shares': shares})
    first_fields = fields + ['first_local_daily_date', 'is_first_local_daily',
                             'first_daily_date_in_2020_window', 'latest_prior_local_daily_date',
                             'latest_prior_local_vol_lots',
                             'stock_basic_list_date', 'is_listing_date', 'limit_ratio', 'ratio_class']
    write_csv(args.out / 'missing_prior_volume_135.csv', checks, first_fields)
    write_csv(args.out / 'outside_10pct_band.csv', outside,
              fields + ['limit_ratio', 'ratio_class', 'matches_10pct_rounded_to_cent'])
    write_csv(args.out / 'boundary_prior_volume_36.csv', boundary,
              fields + ['prior_date', 'prior_vol_lots', 'available_prior_vol_shares'])
    report = {
        'request_sha256': hashes[str(args.request)], 'scope': 'Read-only; no 2026 market files opened',
        'daily_scan': {'files': len(scanned_dates), 'range': [min(scanned_dates), max(scanned_dates)]},
        'missing_prior_volume': len(missing), 'nonboundary_missing': len(suspects),
        'first_local_daily_matches': sum(r['is_first_local_daily'] for r in checks),
        'first_daily_in_2020_window_matches': sum(r['first_daily_date_in_2020_window'] == r['trade_date']
                                                 for r in checks),
        'stock_basic_listing_date_matches': sum(r['is_listing_date'] for r in checks),
        'listing_metadata_not_found': sum(not r['stock_basic_list_date'] for r in checks),
        'stock_basic_has_header': has_header,
        'stock_basic_columns': basic_fields,
        'suspect_reason_counts': dict(collections.Counter(r['reason'] for r in suspects)),
        'suspect_ratio_counts': dict(collections.Counter(r['ratio_class'] for r in checks)),
        'boundary_missing': len(boundary),
        'boundary_prior_volume_available': sum(bool(r['available_prior_vol_shares']) for r in boundary),
        'band': {'low': '1.095', 'high': '1.105', 'endpoints': 'inclusive',
                 'comparison': 'Exact Decimal cross multiplication; no float tolerance'},
        'by_year': {y: {k: c[k] for k in ('total','inside','outside','below','above','invalid',
                                        'outside_record_U','outside_record_Z','outside_price_only',
                                        'outside_matches_rounded_10pct')}
                    for y, c in by_year.items()},
        'outside_listing_suspect_overlap': sum((r['trade_date'],r['ts_code']) in
                     {(s['trade_date'],s['ts_code']) for s in suspects} for r in outside),
        'audit_script_sha256': sha256(Path(__file__)),
        'output_sha256': {p.name: sha256(p) for p in sorted(args.out.glob('*.csv'))},
        'limitations': ['Earliest local row is bounded by existing local daily history.',
                        'Listing dates are from the existing stock_basic snapshot, not independent exchange filings.',
                        'Outside-band status alone does not establish the trading regime or justify relabeling.'],
    }
    (args.out / 'summary.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    (args.out / 'input_sha256.json').write_text(json.dumps(hashes, ensure_ascii=False, indent=2)+'\n')
    print('Audit complete; evidence saved to', args.out)


if __name__ == '__main__':
    main()
