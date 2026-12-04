"""Exp0 raw data downloader (stdlib only).

Pulls A-share daily data from tushare (via relay) into
  <out>/<api>/<YYYYMMDD>.csv.gz      per-trade-date tables
  <out>/static/<name>.csv.gz          reference tables
Idempotent: existing files are skipped, so it can be re-run / resumed.

Usage: python download_tushare.py --out /data/paper3/data/raw --start 20150101 --end 20261031
"""
import argparse, csv, gzip, io, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

ENV = '/data/paper3/.env'


def load_env():
    env = {}
    for line in open(ENV):
        if '=' in line:
            k, v = line.strip().split('=', 1)
            env[k] = v
    return env['TUSHARE_TOKEN'], env.get('TUSHARE_HTTP_URL', 'http://api.tushare.pro')


TOKEN, URL = load_env()
# Connect to the tushare relay directly: ignore http_proxy/https_proxy from the environment.
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def query(api, fields='', retries=30, **params):
    body = json.dumps({'api_name': api, 'token': TOKEN, 'params': params, 'fields': fields}).encode()
    for attempt in range(retries):
        try:
            req = urllib.request.Request(URL, data=body, headers={
                'Content-Type': 'application/json', 'Accept-Encoding': 'gzip'})
            with OPENER.open(req, timeout=60) as r:
                raw = r.read()
                if r.headers.get('Content-Encoding') == 'gzip':
                    raw = gzip.decompress(raw)
            d = json.loads(raw)
            if d.get('code'):
                raise RuntimeError(f"{d.get('code')} {d.get('msg')}")
            return d['data']['fields'], d['data']['items']
        except Exception as e:
            if attempt == retries - 1:
                raise
            # rate limit (429): short fixed wait; other errors: exponential backoff
            time.sleep(10 if '429' in str(e) else min(60, 2 ** attempt))


def save(path, fields, items):
    tmp = path + '.tmp'
    with gzip.open(tmp, 'wt', newline='') as f:
        w = csv.writer(f)
        w.writerow(fields)
        w.writerows(items)
    os.replace(tmp, path)


def fetch_paged(api, limit, **params):
    """Some APIs cap rows per call; page with offset."""
    fields, out, off = None, [], 0
    while True:
        f, items = query(api, limit=limit, offset=off, **params)
        fields = fields or f
        out += items
        if len(items) < limit:
            return fields, out
        off += limit


# Request plan (the relay is rate-limited, so minimise calls):
#  - DAILY_APIS: one call per trade date (~5000 rows/day; per-stock queries would need more calls).
#  - MONTHEND_APIS: one call per month-end trade date (daily_basic: only market cap is needed for slicing).
#  - RANGE_APIS: sparse tables, one date-range call per month, paged (stock_st caps at 1000 rows/call).
DAILY_APIS = {
    'daily': ('daily', 6000),
    'adj_factor': ('adj_factor', 6000),
    'stk_limit': ('stk_limit', 6000),
    # limit-up/down/failed-limit board details (seal amount, first/last seal time, open times);
    # available on the relay from ~2020; used to calibrate the execution-layer queue simulator
    'limit_list_d': ('limit_list_d', 3000),
}
MONTHEND_APIS = {
    'daily_basic': ('daily_basic', 6000),
}
RANGE_APIS = {
    'suspend_d': ('suspend_d', 1000),
    'stock_st': ('stock_st', 1000),
}
ALL_APIS = {**DAILY_APIS, **MONTHEND_APIS, **RANGE_APIS}
INDEXES = {'000300.SH': 'csi300', '000905.SH': 'csi500', '000906.SH': 'csi800', '000852.SH': 'csi1000'}


def job(out, name, key, month_dates=None):
    """key = trade date (YYYYMMDD) for daily/month-end APIs, month (YYYYMM) for range APIs."""
    path = f'{out}/{name}/{key}.csv.gz'
    if os.path.exists(path):
        return 'skip'
    if name in RANGE_APIS:
        api, limit = RANGE_APIS[name]
        fields, items = fetch_paged(api, limit, start_date=month_dates[0], end_date=month_dates[-1])
        if 'trade_date' in fields and items:
            i = fields.index('trade_date')
            got = {r[i] for r in items}
            missing = [d for d in month_dates if d not in got]
            if missing and name == 'stock_st':  # ST list is never empty on a trade date
                raise RuntimeError(f'{name} {key}: no rows for {len(missing)} trade dates, e.g. {missing[:3]}')
    else:
        api, limit = ALL_APIS[name]
        fields, items = fetch_paged(api, limit, trade_date=key)
    save(path, fields, items)
    return len(items)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', required=True)
    p.add_argument('--start', default='20150101')
    p.add_argument('--end', default='20261031')
    p.add_argument('--workers', type=int, default=2)
    p.add_argument('--apis', default=','.join(ALL_APIS))
    a = p.parse_args()
    os.makedirs(f'{a.out}/static', exist_ok=True)

    # --- static / reference tables ---
    st = f'{a.out}/static'
    f, cal = query('trade_cal', exchange='SSE', start_date=a.start, end_date=a.end)
    save(f'{st}/trade_cal.csv.gz', f, cal)
    i_open, i_date = f.index('is_open'), f.index('cal_date')
    dates = sorted(r[i_date] for r in cal if int(r[i_open]) == 1)
    print(f'{len(dates)} trade dates {dates[0]}..{dates[-1]}', flush=True)

    if not os.path.exists(f'{st}/stock_basic.csv.gz'):
        fields, rows = None, []
        for status in ('L', 'D', 'P'):
            fl, it = query('stock_basic', list_status=status,
                           fields='ts_code,symbol,name,area,industry,market,exchange,list_status,list_date,delist_date')
            fields = fl; rows += it
        save(f'{st}/stock_basic.csv.gz', fields, rows)
        print(f'stock_basic {len(rows)}', flush=True)

    if not os.path.exists(f'{st}/namechange.csv.gz'):
        fl, it = fetch_paged('namechange', 3000)
        save(f'{st}/namechange.csv.gz', fl, it)
        print(f'namechange {len(it)}', flush=True)

    if not os.path.exists(f'{st}/sw2021_members.csv.gz'):
        fl, l1 = query('index_classify', level='L1', src='SW2021')
        fields, rows = None, []
        for r in l1:
            code = r[fl.index('index_code')]
            for is_new in ('Y', 'N'):
                f2, it = query('index_member_all', l1_code=code, is_new=is_new)
                fields = f2; rows += it
        save(f'{st}/sw2021_members.csv.gz', fields, rows)
        print(f'sw2021_members {len(rows)}', flush=True)

    # index weights, monthly windows (index_weight is month-granular)
    os.makedirs(f'{a.out}/index_weight', exist_ok=True)
    months = sorted({d[:6] for d in dates})
    for code, nm in INDEXES.items():
        for m in months:
            path = f'{a.out}/index_weight/{nm}_{m}.csv.gz'
            if os.path.exists(path):
                continue
            fl, it = query('index_weight', index_code=code, start_date=m + '01', end_date=m + '31')
            save(path, fl, it)
        print(f'index_weight {nm} done', flush=True)

    # index daily bars (benchmarks)
    for code, nm in INDEXES.items():
        path = f'{st}/index_daily_{nm}.csv.gz'
        if not os.path.exists(path):
            fl, it = query('index_daily', ts_code=code, start_date=a.start, end_date=a.end)
            save(path, fl, it)

    # --- per-trade-date tables ---
    names = a.apis.split(',')
    for n in names:
        os.makedirs(f'{a.out}/{n}', exist_ok=True)
    by_month = {}
    for d in dates:
        by_month.setdefault(d[:6], []).append(d)
    jobs = []
    for n in names:
        if n in DAILY_APIS:
            jobs += [(n, d, None) for d in dates]
        elif n in MONTHEND_APIS:
            jobs += [(n, ds[-1], None) for ds in by_month.values()]
        elif n in RANGE_APIS:
            jobs += [(n, m, ds) for m, ds in by_month.items()]
        else:
            raise SystemExit(f'unknown api {n}')
    todo = sum(not os.path.exists(f'{a.out}/{n}/{k}.csv.gz') for n, k, _ in jobs)
    print(f'{len(jobs)} jobs, {todo} to fetch', flush=True)
    done = errs = 0
    t0 = time.time()
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(job, a.out, n, k, md): (n, k) for n, k, md in jobs}
        for fu in as_completed(futs):
            n, d = futs[fu]
            try:
                fu.result()
            except Exception as e:
                errs += 1
                print(f'ERROR {n} {d}: {e}', flush=True)
            done += 1
            if done % 500 == 0:
                print(f'{done}/{len(jobs)} errs={errs} {time.time()-t0:.0f}s', flush=True)
    print(f'DONE {done} jobs, {errs} errors, {time.time()-t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
