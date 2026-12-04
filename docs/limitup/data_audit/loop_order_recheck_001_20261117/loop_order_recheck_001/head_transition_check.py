"""Read-only check of every recorded deployment-head transition, not only final heads."""
import json
from pathlib import Path
import sys
import numpy as np

BASE = Path('/workspace/public/paper3/limitup_pilot')
OUT = BASE / 'loop_order_recheck_001'
SRC = Path('/tmp/recap_order_recheck_8512bff/experiments/limitup_loop')
sys.path.insert(0, str(SRC))
import core

result = {}
for stage, root in [('B', 'R1'), ('C', 'R2')]:
    runs = BASE / f'loop_{stage}_001'
    bench = core.Bench(str(BASE / 'events_frozen_001/events.parquet'), str(runs / 'loop_cache'), root=root, legacy_ids=True)
    preflight = json.loads((OUT / f'preflight_{stage}.json').read_text())
    aliased = {frozenset(bench.expr_column(e)[0] for e in xs) for xs in preflight['refit_expressions']}
    memo = {}
    def losses(exprs):
        keys = tuple(bench.expr_column(e)[0] for e in exprs)
        if keys not in memo:
            is_new = bool(exprs) and frozenset(keys) in aliased
            bench.legacy_ids = not is_new
            mid = bench.model_id(exprs, core.SEEDS)
            cache = BASE / f'loop_{stage}_001_recheck/cache' if is_new else runs / 'loop_cache'
            memo[keys] = {y: np.load(cache / f'{mid}_{y}.npy') for y in core.PROMO_YEARS}
        return memo[keys]
    changes = []
    comparisons = 0
    for ledger in sorted(runs.rglob('ledger.jsonl')):
        recs = [json.loads(x) for x in ledger.read_text().splitlines()]
        deployed = {rule: [] for rule in core.RULES}
        sigma0 = recs[0]['sigma0']
        for rec in recs:
            if rec['type'] != 'head_test':
                continue
            candidate = losses(rec['head'])
            for rule in core.RULES:
                corrected = core.verdicts(bench.gain(losses(deployed[rule]), candidate, 'promo'), sigma0)[rule]
                stored = rec['tests'][rule]
                if stored['accepted'] != corrected or stored['against'] != deployed[rule]:
                    changes.append({'run': ledger.parent.name, 'round': rec['round'], 'rule': rule,
                                    'stored_accepted': stored['accepted'], 'corrected_accepted': corrected,
                                    'stored_against': stored['against'], 'corrected_against': deployed[rule]})
                if corrected:
                    deployed[rule] = list(rec['head'])
                comparisons += 1
    result[stage] = {'head_test_rule_comparisons': comparisons, 'changes': changes,
                     'read_only_cache_loads': True, 'no_fits': True}
    del bench
(OUT / 'head_transition_check.json').write_text(json.dumps(result, indent=2) + '\n')
print('Read-only head-transition verification complete')
