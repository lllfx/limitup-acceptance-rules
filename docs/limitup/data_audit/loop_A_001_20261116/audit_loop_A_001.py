"""Summarize actual stage-A calls, rejection rates and timed fitting groups."""
from pathlib import Path
import collections,hashlib,json,statistics
import numpy as np

base=Path('/workspace/public/paper3/limitup_pilot')
out=base/'loop_A_001';audit=base/'loop_A_001_preflight'
summary=json.loads((out/'summary.json').read_text())
execution=json.loads((audit/'execution.json').read_text())
ledger=[json.loads(x) for x in (out/'ledger.jsonl').read_text().splitlines()]
timings=[json.loads(x) for x in (audit/'runtime_timings.jsonl').read_text().splitlines()]
calls=[r for r in ledger if r['type']=='call']
proposals=[r for r in ledger if r['type']=='proposal']
starts={r['call']:r for r in timings if r['type']=='losses_start'}
ends={r['call']:r for r in timings if r['type']=='losses_end'}
parallel={r['loss_call']:r for r in timings if r['type']=='parallel_end'}
loss_by_expr=collections.defaultdict(list)
for call,start in starts.items():loss_by_expr[tuple(start['expressions'])].append(call)
proposal_details=[]
for p in proposals:
    row={'round':p['round'],'index':p['index'],'name':p['name'],'rejection':p['reject']}
    if p['reject'] is None:
        exprs=p['parent']+[f['expr'] for f in p['features']]
        candidates=loss_by_expr[tuple(exprs)]
        assert candidates
        call=candidates.pop(0)
        row.update(loss_call=call,losses_seconds=ends[call]['seconds'],
                   fit_group_seconds=parallel[call]['seconds'] if call in parallel else 0.0,
                   cache_hit=not bool(ends[call]['new_cache_files']))
    proposal_details.append(row)
call_details=[]
responses=sorted(audit.glob('api_response_*.json'))
assert len(responses)==len(calls)
for c,path in zip(calls,responses):
    response=json.loads(path.read_text());use=response['usage']
    text=''.join(b.get('text','') for b in response.get('content',[]) if b.get('type')=='text')
    try:raw_count=len(json.loads(text[text.find('{'):text.rfind('}')+1]).get('proposals',[]))
    except (ValueError,TypeError):raw_count=None
    usd=(use['input_tokens']*4+use['output_tokens']*20)/1e6
    row={'round':c['round'],'response_model':response.get('model'),'response_id':response.get('id'),
         'input_tokens':use['input_tokens'],'output_tokens':use['output_tokens'],
         'cache_creation_input_tokens':use.get('cache_creation_input_tokens',0),
         'cache_read_input_tokens':use.get('cache_read_input_tokens',0),
         'usd_list_price':usd,'budget_recorded_usd':c['meta']['usd'],
         'raw_proposals':raw_count,'parsed_returned':c['returned'],'stop_reason':response.get('stop_reason')}
    assert abs(usd-c['meta']['usd'])<1e-12
    call_details.append(row)
duplicates=sum(bool(p['reject']) and any(w in p['reject'] for w in ['duplicate','identical']) for p in proposals)
invalid=sum(p['reject'] is not None for p in proposals)-duplicates
fits=[r['fit_group_seconds'] for r in proposal_details if r['rejection'] is None and not r['cache_hit']]
cache_files=sorted((base/'loop_cache').glob('*.npy'))
budget=json.loads((base/'loop_budget.json').read_text())
checks={'exit_zero':execution['returncode']==0,'sources_unchanged':execution['sources_unchanged'],
        'table_unchanged':execution['table_unchanged'],
        'three_successful_calls':len(calls)==3,
        'all_evaluations_2023_only':all(r['years']==[2023] for r in starts.values()),
        'no_promotion_fields':all('promo' not in p and 'accept' not in p for p in proposals) and 'deployed' not in summary and summary['sigma0'] is None,
        'cache_2023_only':all(p.name.endswith('_2023.npy') for p in cache_files),
        'cache_shapes_match_8764_test_events':all(np.load(p,mmap_mode='r').shape==(8764,) for p in cache_files),
        'budget_under_cap':budget['usd']<=200,
        'budget_equals_calls':abs(budget['usd']-sum(c['usd_list_price'] for c in call_details))<1e-12,
        'budget_equals_summary':abs(budget['usd']-summary['spend_usd'])<1e-12,
        'no_prompt_caching_used':all(c['cache_creation_input_tokens']==0 and c['cache_read_input_tokens']==0 for c in call_details)}
report={'checks':checks,'calls':call_details,'returned':len(proposals),'valid':sum(p['reject'] is None for p in proposals),
        'invalid_nonduplicate':invalid,'duplicate':duplicates,
        'invalid_nonduplicate_rate':invalid/len(proposals) if proposals else None,
        'duplicate_rate':duplicates/len(proposals) if proposals else None,
        'rejection_counts':dict(collections.Counter(p['reject'] for p in proposals if p['reject'])),
        'proposal_timing':proposal_details,
        'proposal_fit_group_seconds':{'count':len(fits),'mean':statistics.mean(fits) if fits else None,
             'median':statistics.median(fits) if fits else None,'min':min(fits) if fits else None,'max':max(fits) if fits else None},
        'fit_groups_total':len(parallel),'model_fits_inferred_from_five_seeds_each':len(parallel)*5,
        'cache_files':[{ 'name':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in cache_files],
        'budget':budget,'wall_seconds':execution['seconds']}
(out/'audit_summary.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
assert all(checks.values()),checks
print('Stage A audit saved; all checks passed; proposals',len(proposals),'cost USD',budget['usd'],flush=True)
