"""Read existing C++ delivery only; never launches a replay or reads raw market parquet."""
import collections,csv,gzip,hashlib,json,subprocess
from decimal import Decimal
from pathlib import Path
repo=Path('/tmp/recap_limit_tape_r3_327b163')
base=Path('/workspace/public/paper3/limitup_pilot')
root=base/'tick_tape_injection_004_001'
out=base/'tick_tape_injection_004_review_001'
requestfile=repo/'docs/limitup/data_audit/limit_tape_004_validation_20261114/injection_requests_200.csv'
rows=lambda p:list(csv.DictReader(p.open(newline="")))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def to_ms(t):
 t=int(t);return ((t//10000000)*3600+(t//100000%100)*60+t//1000%100)*1000+t%1000
reqs=rows(requestfile);results=rows(root/'injection_results_200.csv');manifest=json.loads((root/'run_manifest.json').read_text())
assert len(reqs)==len(results)==200
assert sha(requestfile)==manifest['requests_sha256']
req={(r['trade_date'],r['ts_code']):r for r in reqs}
actual={(r['trade_date'],r['ts_code']):r for r in results}
assert set(req)==set(actual) and len(req)==len(actual)==200
fills=rows(base/'tick_tape_validation_004/fills.csv')
py={(r['trade_date'],r['ts_code']):r for r in fills if r['latency_ms']=='50'}
agg=rows(root/'own_fills_all.csv');from_runs=[];offsets=collections.Counter();first_time_matches=0;facts=collections.Counter();proofs=[]
assert {p.name for p in (root/'runs').iterdir() if p.is_dir()}=={d+'_'+c[:6] for d,c in req}
for key,r in req.items():
 d,c=key;assert d.startswith('2023') and len(d)==8
 a=actual[key];folder=root/'runs'/(d+'_'+c[:6]);rd=folder/'run'
 cfg=json.loads((folder/'config.json').read_text());plan=json.loads((folder/'plan.json').read_text());command=json.loads((folder/'command.json').read_text())
 assert cfg['dates']=={'from':'20230103','to':'20231229'}
 assert cfg['simulation']['bucket']['scenario']=='raw_after_timestamp'
 for seg in ['market_delivery','strategy_compute','order_uplink']:
  assert cfg['simulation']['latency_ns'][seg]=={'fixed_ns':0,'jitter_ns':0}
 assert len(plan)==1;p=plan[0]
 assert p['trigger']=='timer' and p['exchange_ts']==int(r['arrival_time'])
 assert p['security_id']==int(c[:6]) and p['price_raw']==int(Decimal(r['up_limit'])*10000)
 assert p['qty']==100 and p['side']=='buy' and p['cancel_after_ms']==0 and p['assert_seal_seq']==int(r['first_seal_seq'])
 for flag,value in [('--date',d),('--code',c[:6]),('--scenario','raw_after_timestamp')]:assert command[command.index(flag)+1]==value
 orders=rows(rd/'own_orders.csv');seals=rows(rd/'seal_checks.csv');fs=rows(rd/'own_fills.csv')
 assert len(orders)==len(seals)==1
 o=orders[0];s=seals[0]
 assert o['scenario']=='raw_after_timestamp' and o['exec_accepted']=='1' and o['exec_front_qty_known']=='1'
 assert int(o['qty'])==100 and o['side']=='buy' and int(o['price_raw'])==p['price_raw']
 assert int(o['front_qty_at_price'])==int(o['exec_front_qty_at_arrival'])==int(a['front_qty'])==int(r['front_qty'])
 for field in ['cancel_decision_ns','cancel_arrival_ns']:assert int(o[field])==-1
 for field,target in [('arrival_cursor_prev_seq','prev_market_seq'),('arrival_cursor_prev_time','prev_market_time'),('arrival_cursor_next_seq','next_market_seq'),('arrival_cursor_next_time','next_market_time')]:assert o[field]==a[target]
 assert int(a['prev_market_time'])<=int(r['arrival_time'])<int(a['next_market_time'])
 assert int(s['found'])==1 and int(s['appl_seq_num'])==int(r['first_seal_seq']) and int(s['exchange_time_raw'])==int(r['first_seal_time'])
 assert Decimal(s['bid1_px'])*10000==p['price_raw'] and int(s['bid1_qty'])>0 and int(s['ask1_qty'])==0
 model_arrival=int(o['arrival_ns']);raw_arrival_ns=to_ms(r['arrival_time'])*1000000
 assert raw_arrival_ns<=model_arrival<raw_arrival_ns+10000000
 offsets[model_arrival-raw_arrival_ns]+=1
 total=sum(int(f['qty']) for f in fs)
 assert total==int(o['fact_filled'])==int(a['filled_qty'])
 assert int(total>=100)==int(py[key]['filled'])
 assert int(o['fact_cancelled'])==(100-total)
 facts[o['fact_status']]+=1
 if total:
  assert total==100 and len(fs)==1 and fs[0]['aggressive']=='0'
  assert int(fs[0]['exchange_ns'])>=model_arrival
  assert int(a['first_fill_time'])==int(py[key]['fill_time'])
  first_time_matches+=1
 else:assert int(a['first_fill_time'])==0
 for f in fs:
  from_runs.append({'trade_date':d,'ts_code':c,**{k:f[k] for k in ['order_id','execution_id','market_appl_seq_num','exchange_ns','price_raw','qty','aggressive']}})
 proofs.append({'trade_date':d,'ts_code':c,'raw_arrival_time':r['arrival_time'],'model_arrival_ns':model_arrival,'model_offset_ns':model_arrival-raw_arrival_ns,'prev_market_seq':a['prev_market_seq'],'next_market_seq':a['next_market_seq'],'front_qty':a['front_qty'],'filled_qty':total,'first_fill_time':a['first_fill_time'],'first_seal_check_ok':True,'no_cancel_request':True})
normalize=lambda rows:sorted(tuple(str(r.get(k,'')) for k in ['trade_date','ts_code','order_id','execution_id','market_appl_seq_num','exchange_ns','price_raw','qty','aggressive']) for r in rows)
assert normalize(from_runs)==normalize(agg)
# Read the provided known-answer output, without running the C++ generator.
case=root/'board_opened_case'
with gzip.open(case/'out/999999.tape.csv.gz','rt') as f:tape=list(csv.DictReader(f))
assert [(int(r['seq']),r['kind']) for r in tape]==[(1,'A'),(2,'A'),(4,'F'),(5,'F')]
assert sum(int(r['qty']) for r in tape if r['kind']=='F')==500
last=tape[-1];assert int(last['limit_bid_qty'])==0 and int(last['ask1_qty'])==0 and int(last['ask1_px'])==0
log=(case/'debug.log').read_text();assert log.index('[tape-row] 5,')<log.index('[finalize] aggressive id=3 side=S rest=500')
# Preserve hashes of every delivery artifact, including the full timelines.
hashes={}
for file in sorted(root.rglob('*')):
 if file.is_file():
  digest=hashlib.sha256()
  with file.open('rb') as f:
   for block in iter(lambda:f.read(1024*1024),b''):digest.update(block)
  hashes[str(file.relative_to(root))]={'sha256':digest.hexdigest(),'bytes':file.stat().st_size}
source=Path('/data/paper3/new_stock_c')
binary_matches=sha(source/'build/backtest_v2')==manifest['binary_sha256']
diff=subprocess.check_output(['git','diff'],cwd=source).decode().strip().encode()
source_diff_matches=hashlib.sha256(diff).hexdigest()==manifest['repo_diff_sha256']
summary={'requests_match_frozen_hash':True,'rows':200,'comparator_passed':json.loads((out/'comparison.json').read_text())['passed'],'per_run_config_plan_seal_cursor_and_no_cancel_checks':200,'filled_100':sum(int(a['filled_qty'])==100 for a in results),'unfilled':sum(int(a['filled_qty'])==0 for a in results),'partial':sum(0<int(a['filled_qty'])<100 for a in results),'first_fill_time_matches_python':first_time_matches,'aggregate_fills_match_per_run':True,'all_fills_passive':True,'model_arrival_offset_from_raw_label_ns':dict(offsets),'fact_status':dict(facts),'binary_hash_matches_manifest':binary_matches,'current_tracked_diff_hash_matches_manifest':source_diff_matches,'board_case':{'result':'fails_required_ask_semantics','queue_before':500,'incoming_sell_qty':1000,'expected_sell_rest':500,'observed_ask1_px':0,'observed_ask1_qty':0,'F_written_before_sell_rest_in_book':True},'delivery_files':len(hashes),'delivery_bytes':sum(v['bytes'] for v in hashes.values()),'source_market_scope':'2023 delivery only; no original market parquet read; no C++ process launched'}
(out/'audit_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(out/'arrival_and_fill_proofs.json.gz').write_bytes(gzip.compress((json.dumps(proofs,indent=2)+'\n').encode(),mtime=0))
(out/'delivery_hashes.json.gz').write_bytes(gzip.compress((json.dumps(hashes,indent=2)+'\n').encode(),mtime=0))
print('Independent existing-file review complete:',summary['rows'],'rows;',first_time_matches,'fill times; board check fails as reported.')
