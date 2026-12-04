"""Read-only 2023 structural/QC review; no model or strategy evaluation."""
from pathlib import Path
import collections,csv,gzip,hashlib,json,sys,time
repo=Path('/workspace/public/paper3/Recap')
root=Path('/data/paper3/limitup_pilot/tick_tape_003')
provided=root.parent/'tick_tape_003_validation'
out=Path('/workspace/public/paper3/limitup_pilot/tick_tape_003_review_001b')
out.mkdir(exist_ok=False)
sys.path.insert(0,str(repo/'experiments/limitup_tick'))
from limit_tape import read_tape,check_tape
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
names=['experiments/limitup_tick/limit_tape.py','experiments/limitup_tick/test_limit_tape.py','docs/limitup/LIMIT_TAPE_FORMAT_20261114.md']
versions={n:sha(repo/n) for n in names}
for n in names:(out/(Path(n).name+'.source')).write_bytes((repo/n).read_bytes())
with (root/'days_2023.csv').open() as f:
    reader=csv.DictReader(f); rows=list(reader)
required=['qc','qc_reasons','ghost_dropped_orders','ghost_new_dropped','unknown_ref','src_dup_order_conflict','src_dup_deal_conflict']
assert all(c in reader.fieldnames for c in required)
meta={(r['trade_date'],r['ts_code']):r for r in rows}
assert len(meta)==len(rows)==6059
assert all(len(d)==8 and d.startswith('2023') for d,c in meta)
assert all(p.name.startswith('2023') and len(p.name)==8 for p in root.iterdir() if p.is_dir())
exclusions=[];eligible=set()
for key,r in meta.items():
    reasons=[]
    if r['qc']!='ok':reasons.append('source_qc_not_ok')
    if int(r['ghost_dropped_orders'])>0 or int(r['ghost_new_dropped'])>0:reasons.append('full_day_lookahead_repair')
    if reasons:exclusions.append({'trade_date':key[0],'ts_code':key[1],'excluded_by':'|'.join(reasons),**{c:r[c] for c in required}})
    else:
        assert int(r['unknown_ref'])==0
        assert int(r['src_dup_order_conflict'])==int(r['src_dup_deal_conflict'])==0
        eligible.add(key)
assert len(eligible)==5887 and len(exclusions)==172
with (out/'excluded_stock_days.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(exclusions[0]),lineterminator='\n');w.writeheader();w.writerows(exclusions)
with (out/'eligible_stock_days.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['trade_date','ts_code']);w.writerows(sorted(eligible))
start=time.monotonic();problems=[];seal_counts=collections.Counter();examples=[];audit=[];hashes={};seen=set()
for dayfile in sorted(root.glob('2023*/*.day.csv')):
    with dayfile.open() as f: ds=list(csv.DictReader(f))
    assert len(ds)==1
    day=ds[0];key=(day['trade_date'],day['ts_code'])
    assert key in meta and key not in seen
    assert dayfile.parent.name==key[0] and dayfile.name[:6]==key[1][:6]
    # qc and src_dup_* are added by the exporter to the aggregate only.
    for c in required:
        if c in day:assert day[c]==meta[key][c],(key,c)
    seen.add(key)
    tape=read_tape(dayfile.with_name(dayfile.name[:-8]+'.tape.csv.gz'))
    bad=check_tape(tape,day)
    if bad:problems.append({'trade_date':key[0],'ts_code':key[1],'eligible':key in eligible,'problems':bad})
    record={'trade_date':key[0],'ts_code':key[1],'eligible':int(key in eligible),'has_first_seal':0,'first_seal_has_executable_ask':0}
    seal=int(day['first_seal_seq'])
    if seal:
        hit=tape[tape.seq==seal];assert len(hit)==1
        s=hit.iloc[0];assert int(s.time)==int(day['first_seal_time'])
        executable=int(s.ask1_px)>0 and int(s.ask1_px)<=int(day['upper']) and int(s.ask1_qty)>0
        record.update(has_first_seal=1,first_seal_has_executable_ask=int(executable))
        scope='eligible' if key in eligible else 'excluded'
        seal_counts[scope+'_with_first_seal']+=1
        seal_counts[scope+'_seal_has_executable_ask']+=int(executable)
        if executable and key in eligible and len(examples)<8:
            i=int(hit.index[0]);examples.append({'trade_date':key[0],'ts_code':key[1],'upper':int(day['upper']),'rows':tape.iloc[max(0,i-1):i+4].to_dict('records')})
    audit.append(record)
    hashes[str(dayfile.relative_to(root))]=sha(dayfile)
assert seen==set(meta)
expected=json.loads((provided/'checks.json').read_text())
assert [(p['trade_date'],p['ts_code'],p['problems']) for p in problems]==[(p['trade_date'],p['ts_code'],p['problems']) for p in expected['problems']]
assert not any(p['eligible'] for p in problems)
fillstats=collections.Counter()
with (provided/'fills.csv').open() as f:
    for r in csv.DictReader(f):
        scope='eligible' if (r['trade_date'],r['ts_code']) in eligible else 'excluded'
        fillstats[scope+'_rows']+=1
        fillstats[scope+'_marketable_rows']+=int(r['fill_kind']=='marketable')
summary={'raw_stock_days':len(rows),'raw_failed_stock_days':len(problems),'source_qc_bad':sum(r['qc']!='ok' for r in rows),'additional_lookahead_repaired_qc_ok':sum(r['qc']=='ok' for r in exclusions),'excluded_stock_days':len(exclusions),'eligible_stock_days':len(eligible),'eligible_failed_stock_days':sum(p['eligible'] for p in problems),'exclusion_by_date':dict(collections.Counter(r['trade_date'] for r in exclusions)),'seal_diagnostics':dict(seal_counts),'provided_fills_qc_audit':dict(fillstats),'elapsed_seconds':time.monotonic()-start,'source_sha256':versions,'source_unchanged':all(sha(repo/n)==h for n,h in versions.items()),'metadata_sha256':{n:sha(root/n) for n in ['days_2023.csv','manifest_2023.json']},'provided_checks_sha256':sha(provided/'checks.json')}
assert summary['source_unchanged']
for n,j in [('summary.json',summary),('raw_problems.json',problems),('first_seal_examples.json',examples)]:
    (out/n).write_text(json.dumps(j,indent=2,ensure_ascii=False,default=lambda x:x.item())+'\n')
(out/'day_sha256.json.gz').write_bytes(gzip.compress((json.dumps(hashes,indent=2)+'\n').encode(),mtime=0))
with gzip.open(out/'first_seal_audit.csv.gz','wt',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(audit[0]),lineterminator='\n');w.writeheader();w.writerows(audit)
print(json.dumps(summary,indent=2))
