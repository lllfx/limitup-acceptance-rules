from pathlib import Path
import json,time,datetime
O=Path('/workspace/public/paper3/limitup_pilot/generalization_001')
def read(p):
 if not p.exists():return []
 result=[]
 for line in p.read_text().splitlines():
  try:result.append(json.loads(line))
  except json.JSONDecodeError:pass
 return result
def save(p,data):
 t=p.with_suffix('.observer.tmp');t.write_text(json.dumps(data,indent=2)+'\n');t.replace(p)
m=json.loads((O/'dispatch_migration.json').read_text())
baseline={x['run'].rsplit('/',1)[0]+'/'+x['run'].rsplit('/',1)[1].split('_')[1]:
 48*int(x['replay_seed'])+x['recorded_proposals'] for x in m['interrupted']}
while True:
 s=json.loads((O/'status_random.json').read_text())
 started=datetime.datetime.fromisoformat(s['started_utc']).timestamp()
 elapsed=time.time()-started
 rates=[]
 for setting in ('hold_lgbm','hold_mlp','hold_logit','seal_hgb'):
  for root in ('R1','R2'):
   rows=[r for p in (O/setting).glob('loop_'+root+'_random_*/ledger.jsonl') for r in read(p) if r['type']=='proposal']
   total=len(rows);key=setting+'/'+root
   rate_elapsed=elapsed
   rate_baseline=baseline[key]
   if setting=='hold_lgbm' and (O/'lgbm_pipeline_migration.json').exists():
    phase=json.loads((O/'lgbm_pipeline_migration.json').read_text())
    rate_elapsed=time.time()-datetime.datetime.fromisoformat(phase['at_utc']).timestamp()
    rate_baseline=phase['baseline_proposals_by_root'][root]
   fresh=total-rate_baseline
   rate=max(fresh,0)/max(rate_elapsed,1)
   # Mark estimates provisional until at least 32 genuinely new proposals.
   rates.append(dict(queue=key,recorded=total,planned=480,new_work=fresh,rate_window_minutes=rate_elapsed/60,
      new_proposals_per_minute=rate*60,
      provisional_remaining_minutes=(480-total)/rate/60 if fresh>=32 and rate>0 else None,
      complete_runs=len(list((O/setting).glob('loop_'+root+'_random_*/summary.json')))))
 p=dict(at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status=s['status'],
       completed_random=s['completed_runs'],planned_random=80,elapsed_optimized_minutes=elapsed/60,
       source_commit=s['source_commit'],allowed_gpus=[0,1,2,3,4],forbidden_gpus=[5,6,7],queues=rates,
       llm='paused pending explicit first-round gate decision; original 7/8 valid preserved')
 save(O/'optimized_progress.json',p)
 (O/'PROGRESS.md').write_text('# Generalization progress\n\nUpdated UTC: '+p['at_utc']+'\n\nRandom: '+str(p['completed_random'])+'/80 complete; state '+s['status']+'.\n\nSource: 326e240 (new jobs), RAM-shared inputs and pipelined LightGBM preparation. Only GPUs 0-4; GPUs 5-7 reserved. Prior completed outputs/caches retained; all eight interrupted ledger proposal prefixes reproduced exactly.\n\nLLM: paused after 7/8 valid in first round, pending user decision. No retry.\n\nLive details: status_random.json; optimized_progress.json. Historical status.json belongs to the initial stopped controller. Queue-time estimates are provisional and exclude pending LLM work and audits.\n')
 if s['status']!='running':break
 time.sleep(15)
