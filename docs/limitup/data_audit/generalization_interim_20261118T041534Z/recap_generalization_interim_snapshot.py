"""Read a fixed list of completed random runs; exclude incomplete ledgers."""
import datetime as dt
import json
from pathlib import Path
import numpy as np

O = Path('/workspace/public/paper3/limitup_pilot/generalization_001')
paths = sorted(O.glob('*_*/loop_*_random_*/summary.json'))
result = dict(at_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
              scope='completed random runs only; not final and not independently audited',
              completed_random=len(paths), rows=[], consistency_problems=[])
for setting in ('hold_logit','seal_hgb','hold_lgbm','hold_mlp'):
    for root in ('R1','R2'):
        selected = [p for p in paths if p.parent.parent.name==setting and p.parent.name.startswith('loop_'+root+'_random_')]
        summaries = [json.loads(p.read_text()) for p in selected]
        rules = {r:dict(runs_moved=0, accepted_proposals=0, gains=[], head_advances=0) for r in ('F','naive','ttest','sign')}
        n_valid = 0
        for path, summary in zip(selected, summaries):
            records = [json.loads(line) for line in (path.parent/'ledger.jsonl').read_text().splitlines()]
            proposals = [r for r in records if r['type']=='proposal']
            valid = [r for r in proposals if r['reject'] is None]
            n_valid += len(valid)
            if (len(proposals),len(valid)) != (summary['returned'],summary['valid']):
                result['consistency_problems'].append(str(path)+': summary count mismatch')
            for rule in rules:
                deployed = summary['deployed'][rule]
                rules[rule]['runs_moved'] += bool(deployed['features'])
                rules[rule]['gains'].append(deployed['promo_gain_over_root'])
                rules[rule]['accepted_proposals'] += sum(bool(r['accept'][rule]) for r in valid)
                rules[rule]['head_advances'] += sum(bool(r['tests'][rule]['accepted']) for r in records if r['type']=='head_test')
        for rule, values in rules.items():
            g = values.pop('gains')
            values.update(promo_gain_mean=float(np.mean(g)) if g else None,
                          promo_gain_min=min(g) if g else None,
                          promo_gain_max=max(g) if g else None)
        result['rows'].append(dict(setting=setting,root=root,completed=len(summaries),valid=n_valid,
                                  sigma0=sorted({s['sigma0'] for s in summaries}),rules=rules))
out = O / ('interim_completed_random_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.json')
with out.open('x') as f: json.dump(result,f,indent=2)
print(json.dumps(result,indent=2))
print('SNAPSHOT_PATH='+str(out))
