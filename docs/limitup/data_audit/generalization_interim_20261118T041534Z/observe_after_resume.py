"""Observe resumed random queues; elapsed rates start after the pause."""
from pathlib import Path
import datetime as dt
import json
import time

O = Path('/workspace/public/paper3/limitup_pilot/generalization_001')
resume = json.loads((O/'resume_after_speed_profile.json').read_text())

def save(path, value):
    tmp = path.with_suffix('.resumed.tmp')
    tmp.write_text(json.dumps(value, indent=2)+'\n')
    tmp.replace(path)

while True:
    state = json.loads((O/'status_random.json').read_text())
    elapsed = time.time() - resume['epoch']
    anomaly_path = O/'lgbm_interim_anomaly_pause.json'
    lgbm_paused = anomaly_path.exists() and json.loads(anomaly_path.read_text()).get('status') == 'lgbm_only_paused_for_interim_anomaly'
    queues = []
    for setting in ('hold_lgbm','hold_mlp','hold_logit','seal_hgb'):
        for root in ('R1','R2'):
            records = []
            for path in (O/setting).glob('loop_'+root+'_random_*/ledger.jsonl'):
                for line in path.read_text().splitlines():
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if rec['type'] == 'proposal': records.append(rec)
            total = len(records)
            fresh = total - resume['baseline']['proposals'][setting+'/'+root]
            rate = fresh / max(elapsed, 1)
            queues.append(dict(queue=setting+'/'+root, recorded=total, planned=480,
                               paused_for_anomaly=bool(lgbm_paused and setting=='hold_lgbm'),
                               new_proposals_since_resume=fresh,
                               proposals_per_minute_since_resume=rate*60,
                               remaining_minutes_provisional=(480-total)/rate/60 if fresh>=16 and elapsed>=180 and not (lgbm_paused and setting=='hold_lgbm') else None,
                               complete_runs=len(list((O/setting).glob('loop_'+root+'_random_*/summary.json')))))
    fits = {}
    for setting in ('hold_lgbm','hold_mlp','seal_hgb','hold_logit'):
        added = len(list((O/setting/'cache').glob('*.npy'))) - resume['baseline']['cache_files'][setting]
        fits[setting] = added*(1 if setting=='hold_logit' else 5)
    progress = dict(at_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                    status=('running_with_lgbm_paused' if lgbm_paused and state['status']=='running' else state['status']), source_commit=state['source_commit'],
                    completed_random=len(list(O.glob('*_*/loop_*_random_*/summary.json'))), planned_random=80,
                    elapsed_minutes_since_resume=elapsed/60,
                    allowed_gpus=[0,1,2,3,4], forbidden_gpus=[5,6,7],
                    new_completed_seed_fits_from_cache=fits, queues=queues,
                    llm='Paused at first-round validity gate; no additional calls')
    save(O/'resumed_progress.json', progress)
    save(O/'optimized_progress.json', progress)
    (O/'PROGRESS.md').write_text('# Generalization progress\n\nUpdated UTC: '+progress['at_utc']+
       '\n\nRandom: '+str(progress['completed_random'])+'/80 complete; '+state['status']+
       '. Resumed existing processes after user accepted the measured time.\n\n'+
       'Source 326e240; no new optimization deployed. GPUs 0–4 only; GPUs 5–7 reserved.\n\n'+
       'Rate window starts at resume, excluding profiling pause. See resumed_progress.json and status_random.json.\n\n'+
       'LLM remains paused at first-round validity gate; no additional calls.\n')
    if state['status'] not in ('running','paused_for_speed_optimization'):
        break
    time.sleep(15)
