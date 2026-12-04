"""Read-only audit of the default r4 run; never executes C++ or models."""
from pathlib import Path
import collections,csv,gzip,hashlib,json,math
repo=Path('/tmp/recap_limit_tape_r4_07dfb63')
base=Path('/workspace/public/paper3/limitup_pilot')
r3=base/'tick_tape_validation_004';r4=base/'tick_tape_validation_004_r4_001'
read=lambda p:list(csv.DictReader(p.open(newline="")))
oldrows=read(r3/'fills.csv');newrows=read(r4/'fills.csv')
key=lambda r:(r['trade_date'],r['ts_code'],r['latency_ms'])
old={key(r):r for r in oldrows};new={key(r):r for r in newrows}
issues=[]
def require(condition,message):
 if not condition:issues.append(message)
require(len(old)==len(oldrows)==len(new)==len(newrows)==19688,'row count or duplicate keys differ')
require(old.keys()==new.keys(),'output key sets differ')
changed=[];unchanged=0
for k,before in old.items():
 if k not in new:continue
 after=new[k]
 cols=[c for c in before if before[c]!=after.get(c)]
 if not cols:unchanged+=1;continue
 changed.append({'trade_date':k[0],'ts_code':k[1],'latency_ms':k[2],'changed_columns':'|'.join(cols),'r3_filled':before['filled'],'r4_filled':after['filled'],'r3_fill_kind':before['fill_kind'],'r4_fill_kind':after['fill_kind']})
 require(set(cols)=={'filled','fill_kind'},'unexpected columns changed: '+str(k))
 require((before['filled'],after['filled'],before['fill_kind'],after['fill_kind'])==('0','-1','emptied_without_ask','undetermined_after_queue_empty'),'unexpected classification change: '+str(k))
require(len(changed)==22,'expected exactly 22 changed rows')
checks=json.loads((r4/'checks.json').read_text());oldchecks=json.loads((r3/'checks.json').read_text())
require(checks['rules']=='r4','run did not use r4')
require(checks['stock_days']==6059 and checks['excluded']==172,'coverage or exclusions changed')
require(checks['failed_checks_raw']==11 and checks['failed_checks_eligible']==0,'unexpected structure failures')
require(checks['problems']==oldchecks['problems'],'raw failure set changed')
preview=json.loads((repo/'docs/limitup/data_audit/limit_tape_injection_004_review_20261115/r4_mechanical_impact_preview.json').read_text())['by_latency']
for expected in preview:
 latency=str(expected['latency_ms']);actual=checks['fill_rate_by_latency'][latency]
 require(actual['n']==expected['n']==4922,'latency denominator differs: '+latency)
 require(actual['undetermined']==expected['r4_proposed_undetermined'],'undetermined count differs: '+latency)
 require(math.isclose(actual['lower'],expected['proposed_lower_unchanged'],rel_tol=0,abs_tol=1e-14),'lower bound differs: '+latency)
 require(math.isclose(actual['upper'],expected['proposed_upper'],rel_tol=0,abs_tol=1e-14),'upper bound differs: '+latency)
 require(actual['undetermined']/actual['n']<=0.01,'undetermined threshold exceeded: '+latency)
with (repo/'docs/limitup/data_audit/limit_tape_003_review_20261114/excluded_stock_days.csv').open() as f:ex={(r['trade_date'],r['ts_code']) for r in csv.DictReader(f)}
require(not any((r['trade_date'],r['ts_code']) in ex for r in newrows),'excluded stock-day produced fills')
require(sum(int(r['filled'])<0 for r in newrows)==102,'undetermined total is not 102')
require(not any(r['fill_kind'] in ['board_opened','emptied_without_ask'] for r in newrows),'removed r3 category remains')
# Reuse existing independent C++ records. Do not rerun C++.
cppfile=base/'tick_tape_injection_004_001/injection_results_200.csv'
actualcpp=read(cppfile)
with gzip.open(repo/'docs/limitup/data_audit/limit_tape_injection_004_review_20261115/delivery_hashes.json.gz','rt') as f:cpphashes=json.load(f)
require(hashlib.sha256(cppfile.read_bytes()).hexdigest()==cpphashes['injection_results_200.csv']['sha256'],'original C++ records changed')
require(len(actualcpp)==200,'C++ record count differs')
compared=0;time_matches=0
for a in actualcpp:
 k=(a['trade_date'],a['ts_code'],'50');r=new[k]
 require(int(r['filled'])==int(int(a['filled_qty'])>=100),'C++ full-lot mismatch: '+str(k))
 require(r['arrival_time']==a['arrival_time'] and r['front_qty']==a['front_qty'],'C++ cursor/front comparison changed: '+str(k))
 if int(a['filled_qty']):
  require(r['fill_time']==a['first_fill_time'],'C++ first fill time differs: '+str(k));time_matches+=1
 compared+=1
execution=json.loads((r4/'execution.json').read_text())
require(execution['returncode']==0 and execution['known_answer_tests_returncode']==0,'run or tests failed')
require(execution['sources_unchanged'] and execution['input_metadata_unchanged'] and execution['r3_artifacts_unchanged'],'source, input or r3 files changed')
require(not execution['rules_override_provided'],'rules default was overridden')
summary={'passed':not issues,'issues':issues,'r3_rows':len(oldrows),'r4_rows':len(newrows),'unchanged_rows':unchanged,'changed_rows':len(changed),'changed_columns':['filled','fill_kind'],'mechanical_preview_matches':not issues,'undetermined_total':sum(int(r['filled'])<0 for r in newrows),'undetermined_by_kind':dict(collections.Counter(r['fill_kind'] for r in newrows if int(r['filled'])<0)),'reused_independent_cpp_records':compared,'reused_first_fill_times':time_matches,'no_cpp_run':True,'no_model_or_decision_run':True}
(r4/'audit_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
with (r4/'changed_rows.csv').open('x',newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(changed[0]) if changed else ['trade_date','ts_code','latency_ms'],lineterminator='\n');w.writeheader();w.writerows(changed)
print('R4 audit', 'PASS' if summary['passed'] else 'STOP: mismatch', '; changed rows',len(changed))
raise SystemExit(0 if summary['passed'] else 1)
