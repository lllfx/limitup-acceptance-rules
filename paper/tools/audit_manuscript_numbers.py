"""Check the current manuscript numbers against committed results, without fitting.

Run: python paper/tools/audit_manuscript_numbers.py
Only writes its own new audit directory; never modifies an experiment or figure.
Standard library only. Numeric table checks parse the actual LaTeX cells.
"""
from collections import Counter, defaultdict
import ast
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys

REPO = Path(__file__).resolve().parents[2]
BASE = REPO / 'docs/limitup/data_audit'
MANUSCRIPT_COMMIT = subprocess.check_output(
    ['rtk','proxy','git','log','-1','--format=%H','--','paper/main_limitup.tex'],
    cwd=REPO,text=True).strip()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out',type=Path,
                    default=BASE / f'manuscript_numbers_{MANUSCRIPT_COMMIT[:7]}_20261118',
                    help='New output directory; existing audits are never overwritten.')
OUT = parser.parse_args().out.resolve()
if OUT.exists():
    raise SystemExit(f'{OUT} exists; use --out with a new directory to preserve prior audits')
RULES = ('F', 'naive', 'ttest', 'sign')
inputs, checks, findings, derived = {}, [], [], {}


def read(path):
    path = REPO / path if not path.is_absolute() else path
    b = path.read_bytes()
    inputs[str(path.relative_to(REPO))] = hashlib.sha256(b).hexdigest()
    return b.decode()


def load(path):
    return json.loads(read(path))


def check(name, actual, expected, source, tol=None):
    ok = actual == expected if tol is None else abs(actual - expected) <= tol
    checks.append(dict(claim=name, actual=actual, expected=expected,
                       source=source, tolerance=tol, passed=ok))
    return ok


def rounded(name, actual, printed, source):
    """Permit at most half a unit in the printed final decimal place."""
    value = float(printed)
    decimals = len(printed.split('.')[1]) if '.' in printed else 0
    return check(name, actual, value, source, 0.5 * 10 ** -decimals + 1e-14)


tex = read(REPO / 'paper/main_limitup.tex')
read(Path(__file__).resolve())


def match_claim(name,pattern,section):
    matches=list(re.finditer(pattern,section,re.S))
    check(name+'/source_match_count',len(matches),1,'paper/main_limitup.tex')
    if len(matches)!=1:
        raise ValueError('Claim wording needs a new explicit source mapping: '+name)
    return matches[0]


def table(label):
    s = tex.split('\\label{' + label + '}', 1)[1]
    s = s.split('\\end{tabular}', 1)[0]
    s = s.split('\\midrule', 1)[1]
    s = s.replace('\\midrule', '').replace('\\bottomrule', '')
    s = re.sub(r'\\\\(?=\{\}\[)', ' ', s)  # shortstack's internal line break
    return [[c.strip() for c in r.strip().split('&')]
            for r in s.split('\\\\') if r.strip()]


def nums(s):
    s = s.replace('$-$', '-').replace('{,}', '')
    return re.findall(r'(?<![A-Za-z])[-+]?(?:\d*\.\d+|\d+)', s)


def cells(name, actual, printed, source):
    n = nums(printed)
    check(name + '/cell_count', len(n), len(actual), source)
    for i, (v, p) in enumerate(zip(actual, n)):
        rounded(f'{name}/{i}', v, p, source)


def audit_m3_m4(sealed):
    """Explicitly check the example trajectory and derived scale claims."""
    source='loop_B_001_20261117/loop_R1_llm_2/ledger.jsonl'
    rows=[json.loads(line) for line in read(BASE/source).splitlines()]
    proposals=[r for r in rows if r['type']=='proposal' and r['round']==1 and r['name']=='seal_strength']
    check('M3/unique_round1_seal_strength',len(proposals),1,source)
    heads={r['round']:r for r in rows if r['type']=='head_test'}
    p=proposals[0];h1=heads[1];h5=heads[5]
    example=' '.join(tex.split('\\paragraph{An example.}',1)[1]
                     .split('\\paragraph{Proposers and cost.}',1)[0].split())
    number=r'([-+]?(?:\d*\.\d+|\d+))'
    search=match_claim('M3/search',rf'It gained\s+{number}\s+on the search window\s+\(\$z={number}\$\)',example)
    promo=match_claim('M3/promotion',rf'on the promotion window it gained\s+{number}\s+with lower bound\s+\${number}\$',example)
    later=match_claim('M3/round5',rf'By round (\d+) the head held (\d+) features and gained\s+{number}\s+over the root, lower bound\s+{number}',example)
    check('M3/round_number',int(later[1]),5,'actual manuscript example')
    check('M3/root_and_run',(rows[0]['args']['root'],rows[0]['args']['run_id']),('R1',2),source)
    check('M3/proposal_adopted',p.get('adopted'),True,source)
    check('M3/round1_head_is_proposal',h1['head'],[f['expr'] for f in p['features']],source)
    for rule in ['F','ttest']:
        check('M3/round5/'+rule+'/compared_against_root',h5['tests'][rule]['against'],[],source)
    check('M3/round5/F_and_ttest_gain_equal',h5['tests']['F']['mean'],h5['tests']['ttest']['mean'],source,1e-12)
    check('M3/round5/F_and_ttest_lower_equal',h5['tests']['F']['lower95'],h5['tests']['ttest']['lower95'],source,1e-12)
    claims=[]

    def record(name,printed,actual,field,scope,kind='archived',formula='',z_printed=None,z_actual=None):
        evidence=source if name.startswith('M3/') else 'sealed_eval_001_20261117/sealed_eval_001/sealed_eval.json'
        passed=rounded(name,actual,printed,evidence+':'+field)
        if z_printed is not None:
            passed=rounded(name+'/z',z_actual,z_printed,evidence) and passed
        claims.append(dict(claim=name,kind=kind,printed=printed,exact_value=actual,
                           z_printed=z_printed,z_exact=z_actual,pooling=scope,
                           formula=formula,source_file=evidence,json_field=field,passed=passed))

    record('M3/round1_search',search[1],p['search']['mean'],
           'proposal[round=1,name=seal_strength].search.mean','R1 LLM run 2, round 1 proposal vs parent',
           z_printed=search[2],z_actual=p['search']['z'])
    record('M3/round1_promotion',promo[1],p['promo']['mean'],
           'proposal[round=1,name=seal_strength].promo.mean','same proposal, promotion window')
    record('M3/round1_promotion_lower95',promo[2],p['promo']['lower95'],
           'proposal[round=1,name=seal_strength].promo.lower95','same proposal, promotion window')
    record('M3/round5_promotion',later[3],h5['tests']['F']['mean'],
           'head_test[round=5].tests.F.mean','R1 LLM run 2, round 5 head vs R1 root')
    record('M3/round5_promotion_lower95',later[4],h5['tests']['F']['lower95'],
           'head_test[round=5].tests.F.lower95','same head vs R1 root')
    record('M3/round5_features',later[2],len(h5['head']),
           'len(head_test[round=5].head)','13 added expressions; excludes the Alpha158 root columns')
    expected1={'F':False,'naive':True,'ttest':False,'sign':True}
    actual1={rule:h1['tests'][rule]['accepted'] for rule in RULES}
    actual5={rule:h5['tests'][rule]['accepted'] for rule in ['F','ttest']}
    check('M3/round1_head_moves',actual1,expected1,source)
    check('M3/round5_F_and_ttest_head_moves',actual5,{'F':True,'ttest':True},source)
    check('M3/round1_prose_rule_mapping',
          'naive and sign rules moved and rule F and the t-test did not' in example,True,'actual manuscript example')
    check('M3/round5_prose_rule_mapping','and both moved' in example,True,'actual manuscript example')
    derived['M3_rule_states']={'round1':actual1,'round5_F_and_ttest':actual5}

    scale=' '.join(tex.split('\\paragraph{The accepted edits hold.}',1)[1]
                   .split('\\paragraph{The deployments do not reach the hand-built model.}',1)[0].split())
    scale_values=match_claim('M4/scale',
        rf'For scale,\s+{number}\\% of the sealed events are positive, so a constant forecast has log loss\s+{number}, and the hand-built features gain\s+{number} over the same root; the moved runs recover\s+{number}\\% of that',scale)
    primary=match_claim('M4/primary_gain_literal',rf'\):\s+{number}\s+with lower bound',scale)
    prevalence=sealed['sealed_base_rate']
    entropy=-prevalence*math.log(prevalence)-(1-prevalence)*math.log1p(-prevalence)
    g=sealed['pooled']['R1/llm/F/moved_runs']['sealed']['full']['mean']
    full=sealed['contrasts']['R2_root_over_R1_root']['full']['mean']
    rounded('M4/primary_gain_input',g,primary[1],'sealed_eval.json R1 LLM F moved_runs')
    rounded('M4/handbuilt_gain_input',full,scale_values[3],'sealed_eval.json R2_root_over_R1_root')
    percentage_from_printed=100*float(primary[1])/float(scale_values[3])
    percentage_from_exact=100*g/full
    record('M4/sealed_positive_share',scale_values[1],100*prevalence,
           '100 * sealed_base_rate','all sealed-window hold events',formula='100 * sealed_base_rate (%)')
    record('M4/constant_log_loss',scale_values[2],entropy,
           'sealed_base_rate','constant probability p = sealed_base_rate; natural-log loss',
           kind='derived',formula=f'-p*ln(p) - (1-p)*ln(1-p), p={prevalence!r}; units=nats')
    record('M4/recovered_handbuilt_gain',scale_values[4],percentage_from_printed,
           'pooled[R1/llm/F/moved_runs].sealed.full.mean; contrasts[R2_root_over_R1_root].full.mean',
           '8 moved R1 LLM F runs vs R2-root gain, same sealed events',kind='derived',
           formula=f'100 * ({primary[1]} / {scale_values[3]}) = {percentage_from_printed!r} (%); rounded manuscript inputs')
    rounded('M4/recovered_gain_using_unrounded_inputs',percentage_from_exact,scale_values[4],
            '100 * archived exact R1 gain / archived exact R2-root gain')
    derived['M4_derivations']=dict(prevalence=prevalence,entropy_nats=entropy,
        numerator_printed=primary[1],denominator_printed=scale_values[3],
        percentage_from_printed=percentage_from_printed,
        numerator_exact=g,denominator_exact=full,percentage_from_exact=percentage_from_exact)
    derived['M3_M4_claims']=claims
    # Keep named-source and submission-source numerical examples aligned.
    named=read(REPO/'paper/arxiv_limitup/main.tex')
    for label,start,end in [
        ('M3','\\paragraph{An example.}','\\paragraph{Proposers and cost.}'),
        ('M4','\\paragraph{The accepted edits hold.}',
         '\\paragraph{The deployments do not reach the hand-built model.}')]:
        original=tex.split(start,1)[1].split(end,1)[0]
        mirrored=named.split(start,1)[1].split(end,1)[0]
        check(label+'/named_source_matches',original.split(),mirrored.split(),
              'submission and named-source paragraphs, whitespace normalized')
    return claims


def ledger_group(directory, root, proposer):
    counts, moves, sigmas, gains = Counter(), defaultdict(list), [], defaultdict(list)
    accept_rounds, paths, cost = Counter(), {}, 0.
    for run_id in range(10):
        d = directory / f'loop_{root}_{proposer}_{run_id}'
        summary = load(d / 'summary.json')
        rows = [json.loads(l) for l in read(d / 'ledger.jsonl').splitlines()]
        src = str(d.relative_to(REPO))
        start = rows[0]
        sigmas.append(start['sigma0'])
        proposals = [r for r in rows if r['type'] == 'proposal']
        valid = [r for r in proposals if r.get('promo') is not None]
        check(src + '/rounds', summary['rounds'], 6, src)
        check(src + '/valid', len(valid), summary['valid'], src)
        check(src + '/returned', len(proposals), summary['returned'], src)
        counts['valid'] += len(valid)
        call_cost = 0.
        verdict_errors=[]
        for row in rows:
            if row['type'] == 'call':
                meta = row.get('meta') or {}
                if 'usd' in meta:
                    call_cost += meta['usd']
                    expected_cost = (meta.get('input_tokens',0) * (start['args']['price_in'] or 0)
                                     + meta.get('output_tokens',0) * (start['args']['price_out'] or 0)) / 1e6
                    check(src + f"/call_{row['round']}/cost", meta['usd'], expected_cost, src, 1e-12)
            if row['type'] == 'proposal' and row.get('promo') is not None:
                stat=row['promo']
                expected_verdicts={'F':stat['lower95']>start['delta']+2*start['sigma0'],
                                  'naive':stat['mean']>0,'ttest':stat['t_iid']>1.645,
                                  'sign':stat['sign_p']<.05}
                if row['accept']!=expected_verdicts:
                    verdict_errors.append([row['round'],row['index']])
                counts.update(k for k, v in row['accept'].items() if v)
                if row['accept']['F']:
                    accept_rounds[row['round']] += 1
            if row['type'] == 'head_test':
                for rule in RULES:
                    if row['tests'][rule]['accepted']:
                        moves[rule].append((run_id, row['round']))
        check(src + '/spend', call_cost, summary['spend_usd'], src, 1e-10)
        check(src + '/proposal_rule_replay',verdict_errors,[],src)
        cost += call_cost
        for rule in RULES:
            path = [(i, r) for i, r in moves[rule] if i == run_id]
            check(src + '/' + rule + '/moved', bool(path),
                  bool(summary['deployed'][rule]['features']), src)
            gains[rule].append(summary['deployed'][rule]['promo_gain_over_root'])
        paths[str(run_id)] = [r for i, r in moves['F'] if i == run_id]
    return dict(counts=dict(counts), sigma0=sigmas[0],
                sigma0_values=sorted(set(sigmas)), cost=cost,
                moved={r:len(set(i for i,_ in moves[r])) for r in RULES},
                promo_gain={r:sum(gains[r])/10 for r in RULES},
                F_accept_rounds=dict(sorted(accept_rounds.items())), F_paths=paths,
                F_move_distribution=dict(Counter(map(len, paths.values()))))


def main():
    main_groups = {}
    for stage, root in [('B', 'R1'), ('C', 'R2')]:
        for proposer in ['llm', 'random']:
            main_groups[root + '/' + proposer] = ledger_group(
                BASE / f'loop_{stage}_001_20261117', root, proposer)
    derived['main_groups'] = main_groups
    check('text/1672_valid', sum(g['counts']['valid'] for g in main_groups.values()),
          1672, 'B/C 40 original ledgers')
    check('text/R2_830_valid', sum(g['counts']['valid'] for k,g in main_groups.items()
                                    if k.startswith('R2')), 830, 'C 20 original ledgers')
    root = proposer = None
    present = set()
    for row in table('tab:loop'):
        root = row[0] or root
        proposer = row[1].lower() or proposer
        rule = row[2].replace('t-test', 'ttest')
        g = main_groups[root + '/' + proposer]
        src = f'{root}/{proposer} original ledgers and summaries'
        present.add((root, proposer, rule))
        cells(f'table4/{root}/{proposer}/{rule}/accepted',
              [g['counts'].get(rule, 0), g['counts']['valid']], row[3], src)
        cells(f'table4/{root}/{proposer}/{rule}/moved', [g['moved'][rule]], row[4], src)
        cells(f'table4/{root}/{proposer}/{rule}/gain', [g['promo_gain'][rule]], row[5], src)
    missing = []
    for root in ['R1','R2']:
        for proposer in ['llm','random']:
            for rule in RULES:
                if (root,proposer,rule) not in present:
                    g=main_groups[root+'/'+proposer]
                    missing.append(dict(root=root,proposer=proposer,rule=rule,
                                        accepted=g['counts'].get(rule,0),valid=g['counts']['valid'],
                                        moved=g['moved'][rule],gain=g['promo_gain'][rule]))
    derived['table4_missing_rows'] = missing
    check('table4/all_four_rules_both_proposers', len(missing), 0, 'actual LaTeX table4 rows')
    check('text/F_parent_accept_rounds', main_groups['R1/llm']['F_accept_rounds'],
          {1:11,2:4,3:2}, 'B original ledgers')
    check('text/F_move_distribution', main_groups['R1/llm']['F_move_distribution'],
          {0:2,1:7,2:1}, 'B original ledgers')
    check('text/run7_moves', main_groups['R1/llm']['F_paths']['7'],[4,6],'B run7 ledger')

    sealed = load(BASE / 'sealed_eval_001_20261117/sealed_eval_001/sealed_eval.json')
    m3_m4_claims=audit_m3_m4(sealed)
    transfers = dict(hgb=sealed)
    for setting,path in [
        ('seal_hgb','generalization_amendment13_checks_20261118/transfer_seal_hgb.json'),
        ('hold_lgbm_cpu','generalization_amendment14_transfer_20261118/transfer_hold_lgbm_cpu.json'),
        ('hold_logit','generalization_amendment14_transfer_20261118/transfer_hold_logit.json'),
        ('hold_mlp','generalization_amendment15_mlp_transfer_20261118/transfer_hold_mlp.json')]:
        transfers[setting] = load(BASE / path)
    for setting,ev in transfers.items():
        for key,pool in ev['pooled'].items():
            root,proposer,rule,which = key.split('/')
            heads=[r['heads'][rule] for r in ev['runs'] if r['root']==root and r['proposer']==proposer
                   and (which=='all_runs' or r['heads'][rule]['moved'])]
            src=f'{setting}:pooled/{key}'
            check(src+'/runs',len(heads),pool['runs'],src)
            if not heads:
                continue
            if pool['promo_gain_mean'] is not None:
                check(src+'/promotion_mean',sum(h['promo_gain'] for h in heads)/len(heads),
                      pool['promo_gain_mean'],src,1e-12)
            for window in ['full','post_cutoff']:
                stat=pool['sealed'][window]
                check(src+'/'+window+'/pooled_mean',
                      sum(h['sealed'][window]['mean'] for h in heads)/len(heads),stat['mean'],src,1e-12)
                if stat['se']:
                    check(src+'/'+window+'/z',stat['mean']/stat['se'],stat['z'],src,1e-12)
                    # Registered code uses the rounded 1.645 constant.
                    check(src+'/'+window+'/lower95',stat['mean']-1.645*stat['se'],
                          stat['lower95'],src,1e-12)
        for root in ['R1','R2']:
            for rule in RULES:
                con=ev['contrasts'][f'{root}/{rule}/llm_minus_random']
                for window in ['full','post_cutoff']:
                    x=ev['pooled'][f'{root}/llm/{rule}/all_runs']['sealed'][window]['mean']
                    y=ev['pooled'][f'{root}/random/{rule}/all_runs']['sealed'][window]['mean']
                    check(f'{setting}/{root}/{rule}/{window}/contrast_mean',x-y,con[window]['mean'],
                          'LLM and random all10 pooled means',1e-12)
    for field,value in zip(['train_events','sealed_events','models_fitted'],[85159,12929,85]):
        check('text/sealed/'+field,sealed[field],value,'sealed_eval.json')
    check('text/sealed_days',sealed['pooled']['R1/llm/F/moved_runs']['sealed']['full']['days'],188,'sealed_eval.json')
    endpoints=[sealed['pooled']['R1/llm/F/moved_runs']['sealed'],
               sealed['contrasts']['R1/F/llm_minus_random'],
               sealed['pooled']['R2/llm/naive/all_runs']['sealed'],
               sealed['contrasts']['R1_llm_F_moved_over_R2_root'],
               sealed['contrasts']['R2_root_over_R1_root']]
    for i,(row,endpoint) in enumerate(zip(table('tab:sealed'),endpoints)):
        for j,window in enumerate(['full','post_cutoff']):
            st=endpoint[window]
            values=[st['mean'],st['z']]+([] if i==3 else [st['lower95']])
            cells(f'table5/{i}/{window}',values,row[j+1],'sealed_eval.json pooled/contrasts')
    root=proposer=None
    for row in table('tab:shrink'):
        root=row[0] or root; proposer=row[1].lower() or proposer
        rule=row[2].replace('t-test','ttest')
        q=sealed['pooled'][f'{root}/{proposer}/{rule}/all_runs']
        src=f'sealed_eval.json:pooled/{root}/{proposer}/{rule}/all_runs'
        cells(f'table6/{root}/{proposer}/{rule}/promotion',[q['promo_gain_mean']],row[3],src)
        cells(f'table6/{root}/{proposer}/{rule}/sealed',[q['sealed']['full']['mean'],q['sealed']['full']['z']],row[4],src)
        cells(f'table6/{root}/{proposer}/{rule}/ratio',[q['sealed_over_promo']],row[5],src)

    general={}
    gd=BASE/'generalization_final_1c7d778_20261118/completed_runs'
    for setting in ['hold_lgbm_cpu','seal_hgb','hold_logit','hold_mlp']:
        general[setting]={}
        for root in ['R1','R2']:
            for proposer in ['llm','random']:
                general[setting][root+'/'+proposer]=ledger_group(gd/setting,root,proposer)
    derived['generalization_groups']=general
    settings=['hgb','hold_lgbm_cpu','seal_hgb','hold_logit','hold_mlp']
    for row,setting in zip(table('tab:general'),settings):
        g=main_groups if setting=='hgb' else general[setting]
        src='40 original ledgers' if setting=='hgb' else f'completed_runs/{setting} 40 ledgers'
        if setting=='hold_logit':
            cells('table8/logit/sigma0',[0.],row[1],src)
        else:
            cells(f'table8/{setting}/sigma0',[g[r+'/llm']['sigma0']*1000 for r in ['R1','R2']],row[1],src)
        for i,root in enumerate(['R1','R2']):
            cells(f'table8/{setting}/{root}/moved',[g[root+'/'+p]['moved']['F'] for p in ['llm','random']],row[i+2],src)
        if setting!='hold_mlp':
            ev=transfers[setting]
            st=ev['pooled']['R1/llm/F/all_runs']['sealed']['full']
            co=ev['contrasts']['R1/F/llm_minus_random']['full']
            cells(f'table8/{setting}/gain',[st['mean'],st['z']],row[4],f'transfer {setting} R1 all10')
            cells(f'table8/{setting}/contrast',[co['mean'],co['z']],row[5],f'transfer {setting} LLM-random all10')
        else:
            for i in [4,5]:
                check(f'table8/network/no_R1_F_deployment/{i}',
                      row[i].startswith('none'),g['R1/llm']['moved']['F']==0,
                      'Table8: none means no deployment; naive transfer is in the footnote')
    mlp=general['hold_mlp']
    for rule,expected in [('F',0),('ttest',0),('naive',17),('sign',17)]:
        check('text/network_R1/'+rule,sum(mlp['R1/'+p]['moved'][rule] for p in ['llm','random']),expected,'40 network ledgers')
    check('text/network_R2_F_llm',mlp['R2/llm']['moved']['F'],4,'network R2 LLM ledgers')
    # Amendment 15: explicit claim-to-source mappings, including the denominator.
    # R2's 0.0016 and 0.0086 use four moved runs; the all-ten means differ by 0.4.
    neural=tex.split('\\paragraph{The neural network.}',1)[1].split('\\paragraph{The logistic model.}',1)[0]
    r2=match_claim('new_mlp/R2_F',r'four deployments keep\s+(\d*\.\d+)\s+of\s+(\d*\.\d+)\s+in 2026\s*\(\$z=(\d*\.\d+)\$\)',neural)
    r1=match_claim('new_mlp/R1_naive',r'deployments there gain\s+(\d*\.\d+)\s+in 2026\s*\(\$z=(\d*\.\d+)\$\)\s+against\s+(\d*\.\d+)\s+on the promotion',neural)
    contrast=match_claim('new_mlp/R1_naive_contrast',r'exceed random search by\s+(\d*\.\d+)\s*\(\$z=(\d*\.\d+)\$\)',neural)
    mlp_file='generalization_amendment15_mlp_transfer_20261118/transfer_hold_mlp.json'
    m=transfers['hold_mlp']
    r1key='R1/llm/naive/all_runs';r2key='R2/llm/F/moved_runs'
    a=m['pooled'][r1key];b=m['pooled'][r2key];c=m['contrasts']['R1/naive/llm_minus_random']['full']
    check('new_mlp/R1_naive/run_count',a['runs'],10,mlp_file)
    check('new_mlp/R2_F/run_count',b['runs'],4,mlp_file)
    check('new_mlp/R1_random_naive/run_count',m['pooled']['R1/random/naive/all_runs']['runs'],10,mlp_file)
    all_r2=m['pooled']['R2/llm/F/all_runs']
    for name,moved_value,all_value in [
        ('sealed_mean',b['sealed']['full']['mean'],all_r2['sealed']['full']['mean']),
        ('promotion_mean',b['promo_gain_mean'],all_r2['promo_gain_mean'])]:
        check('new_mlp/R2_F/moved_vs_all/'+name,
              moved_value*b['runs']/all_r2['runs'],all_value,mlp_file,1e-12)
    new_claims=[]
    for name,printed,actual,z_printed,z_actual,pointer,scope,n in [
        ('R1_naive_sealed_gain',r1[1],a['sealed']['full']['mean'],r1[2],a['sealed']['full']['z'],
         'pooled/'+r1key+'/sealed/full/mean','R1/LLM/naive, all runs',10),
        ('R1_naive_llm_minus_random',contrast[1],c['mean'],contrast[2],c['z'],
         'contrasts/R1/naive/llm_minus_random/full/mean','R1/naive, all LLM minus all random runs','10 vs 10'),
        ('R2_F_sealed_gain',r2[1],b['sealed']['full']['mean'],r2[3],b['sealed']['full']['z'],
         'pooled/'+r2key+'/sealed/full/mean','R2/LLM/F, moved runs only',4),
        ('R2_F_promotion_gain',r2[2],b['promo_gain_mean'],None,None,
         'pooled/'+r2key+'/promo_gain_mean','R2/LLM/F, moved runs only',4),
        ('R1_naive_promotion_gain',r1[3],a['promo_gain_mean'],None,None,
         'pooled/'+r1key+'/promo_gain_mean','R1/LLM/naive, all runs',10)]:
        rounded('new_mlp/'+name,actual,printed,mlp_file+':'+pointer)
        if z_printed is not None:
            rounded('new_mlp/'+name+'/z',z_actual,z_printed,mlp_file)
        new_claims.append(dict(claim=name,printed=printed,exact_value=actual,
                               z_printed=z_printed,z_exact=z_actual,pooling=scope,runs=n,
                               source_file=mlp_file,json_field=pointer))
    # The fifth row of Table8 has no rule-F transfer; its dagger reports naive.
    section=tex.split('\\label{tab:general}',1)[1].split('\\end{table}',1)[0]
    footnote=match_claim('new_mlp/table8_footnote',r"deployments there gain\s+(\d*\.\d+)\s*\((\d*\.\d+)\),\s*(\d*\.\d+)\s*\((\d*\.\d+)\)\s+over random",section)
    for field,actual,printed in [('naive_gain',a['sealed']['full']['mean'],footnote[1]),
                                ('naive_z',a['sealed']['full']['z'],footnote[2]),
                                ('contrast_gain',c['mean'],footnote[3]),('contrast_z',c['z'],footnote[4])]:
        rounded('new_mlp/table8_footnote/'+field,actual,printed,mlp_file)
    derived['new_mlp_claims']=new_claims
    arxiv=read(REPO/'paper/arxiv_limitup/main.tex')
    for section_name,start,end in [
        ('neural_paragraph','\\paragraph{The neural network.}','\\paragraph{The logistic model.}'),
        ('abstract','\\begin{abstract}','\\end{abstract}')]:
        submission=tex.split(start,1)[1].split(end,1)[0]
        named=arxiv.split(start,1)[1].split(end,1)[0]
        check('new_mlp/arxiv/'+section_name,submission.split(),named.split(),
              'submission vs named-source copy, whitespace normalized')
    # Other repeated claims are compared within their own paragraph, avoiding
    # unrelated occurrences of 0.0033 in the pilot table.
    for location,section,pattern in [
        ('abstract',tex.split('\\begin{abstract}')[1].split('\\end{abstract}')[0],r'refused gain\s+(\d*\.\d+)'),
        ('introduction',tex.split('\\section{Introduction}')[1].split('\\section{Setting and Data}')[0],r'refused edits gain\s+(\d*\.\d+)'),
        ('main_summary',tex.split('\\label{sec:generalsum}')[1].split('\\section{Related Work}')[0],r'gain\s+(\d*\.\d+)\s+in 2026\s*\(\$z=7\.4\$\)')]:
        claim=match_claim('new_mlp/'+location,pattern,section)
        rounded('new_mlp/'+location+'/gain',a['sealed']['full']['mean'],claim[1],mlp_file)
    def pooled(setting,key):
        return transfers[setting]['pooled'][key]
    for setting,key,promo,gain,z in [
        ('hold_lgbm_cpu','R2/llm/naive/all_runs','.0048','.0009','1.7'),
        ('hold_lgbm_cpu','R2/llm/ttest/all_runs','.0010','.0007','5.6'),
        ('seal_hgb','R1/llm/F/all_runs','.0042','.0018','1.5'),
        ('hold_logit','R2/llm/F/all_runs',None,'.0047','6.4')]:
        q=pooled(setting,key)
        if promo: rounded(f'text/general/{setting}/{key}/promotion',q['promo_gain_mean'],promo,'transfer JSON')
        rounded(f'text/general/{setting}/{key}/sealed',q['sealed']['full']['mean'],gain,'transfer JSON')
        rounded(f'text/general/{setting}/{key}/z',q['sealed']['full']['z'],z,'transfer JSON')
    strict=pooled('seal_hgb','R1/llm/F/all_runs')['sealed']['post_cutoff']
    rounded('text/seal_transfer/strict_gain',strict['mean'],'.0041','transfer_seal_hgb.json')
    rounded('text/seal_transfer/strict_z',strict['z'],'2.1','transfer_seal_hgb.json')
    check('text/lgbm_R2_ttest_moves',general['hold_lgbm_cpu']['R2/llm']['moved']['ttest'],3,'LightGBM original ledgers')
    cost=sum(x['cost'] for g in general.values() for x in g.values())
    derived['generalization_spend']=cost
    cost_printed=match_claim('text/generalization_cost',r'a further US\\\$(\d*\.\d+)',tex)[1]
    rounded('text/generalization_cost',cost,cost_printed,'all 80 LLM run call usage at registered list prices')
    for setting,g in general.items():
        budget=sum(load(f)['usd'] for f in (BASE/'generalization_final_1c7d778_20261118/budgets'/setting).glob('*.json'))
        check(f'cost/{setting}/budget_equals_calls',sum(x['cost'] for x in g.values()),budget,'budgets vs calls',1e-10)
    trial=load(BASE/'loop_A_001_20261116/summary.json')['spend_usd']
    probe_spend=load(BASE/'sealed_eval_001_20261117/sealed_eval_001/probe.json')['spend_usd']
    main_cost=trial+sum(g['cost'] for g in main_groups.values())+probe_spend
    derived['main_study_spend']=main_cost
    rounded('text/main_study_cost',main_cost,'5.23','A summary + B/C all call usage + probe.json')

    calib=load(BASE/'known_truth_002_final_20261118/calibration_summary.json')
    pairs=load(BASE/'known_truth_002_final_20261118/seed_pairs.json')
    single=load(BASE/'generalization_amendment13_checks_20261118/rules_single.json')
    loops=load(BASE/'generalization_amendment13_checks_20261118/rules_loops_planted.json')['cells']
    planted=load(BASE/'known_truth_002_final_20261118/planted_summary.json')
    for row,group in zip(table('tab:known'),['noise_null','planted_05','planted_10','planted_15','planted_20','planted_30']):
        for offset,root in [(1,'R1'),(5,'R2')]:
            c=calib[root]['groups'][group]
            cells(f'table9/{root}/{group}/gain',[c['true_gain_estimate']],row[offset],'calibration_summary.json')
            for j,rule in enumerate(['F','ttest','naive']):
                cells(f'table9/{root}/{group}/{rule}',[100*c['rate'][rule]],row[offset+j+1],'calibration_summary.json')
    for root in ['R1','R2']:
        for group,c in calib[root]['groups'].items():
            for rule in ['F','naive','ttest','sign','hac','hac_bonf48']:
                check(f'calibration/{root}/{group}/{rule}/count',c['accepted'][rule],
                      single[root]['accepted'][group][rule][0],'original calibration vs independent A2')
                check(f'calibration/{root}/{group}/{rule}/n',c['n'],
                      single[root]['accepted'][group][rule][1],'original calibration vs independent A2')
                check(f'calibration/{root}/{group}/{rule}/rate',c['rate'][rule],
                      c['accepted'][rule]/c['n'],'original calibration rate/count',1e-12)
        for rule,pair in single[root]['seed_pairs'].items():
            if rule in pairs[root]['rate']:
                check(f'seedpairs/{root}/{rule}/rate',pair[0]/pair[1],pairs[root]['rate'][rule],'original seed_pairs vs independent A2',1e-12)
        for strength in ['00','10','20']:
            for rule in RULES:
                q=planted[root+'/'+strength][rule]
                s=loops[root+'/planted'+strength][rule]
                for a,b in [('runs_moved','runs_moved'),('mean_moves','mean_moves'),
                            ('mean_planted_deployed','mean_signal_columns'),('mean_null_deployed','mean_noise_columns'),
                            ('mean_promo_gain','mean_promo_gain_over_root')]:
                    check(f'planted/{root}/{strength}/{rule}/{a}',q[a],s[b],'original planted summary vs independent A2',1e-12)
    for row,rule in zip(table('tab:ext'),['F','ttest','sign_day','pace_day','pace_event','confirm']):
        for col,group in [(1,'seed_pairs'),(2,'noise_null'),(3,'planted_10'),(4,'planted_15')]:
            vals=[]
            for root in ['R1','R2']:
                count,n=(single[root]['seed_pairs'][rule] if group=='seed_pairs'
                         else single[root]['accepted'][group][rule])
                vals.append(count/n*100 if group=='seed_pairs' else count)
            cells(f'table7/{rule}/{group}',vals,row[col],'rules_single.json')
        cells(f'table7/{rule}/noise_loops',
              [sum(loops[r+'/planted00'][rule]['runs_moved'] for r in ['R1','R2'])],row[5],'rules_loops_planted.json')
    detection=tex.split('\\paragraph{Detection.}',1)[1].split('\\paragraph{Accumulation.}',1)[0]
    comparison=match_claim('text/HAC_ttest_R2_difference',r'\((\d+) against (\d+) of (\d+) at \$s=0\.10\$ on R2\)',detection)
    cells('text/HAC_ttest_R2_difference',
          [calib['R2']['groups']['planted_10']['accepted']['hac'],
           calib['R2']['groups']['planted_10']['accepted']['ttest'],30],
          ' '.join(comparison.groups()),'calibration_summary.json accepted counts')
    check('text/obsolete_HAC_equality_claim_removed','same way on every group' not in tex,True,'paper/main_limitup.tex')

    pilot=load(BASE/'stage1_v2_szmain_001_20261115/pilot_c2_001/pilot.json')
    read(REPO/'docs/limitup/DIRECTION_AND_PILOT_20261113.md')
    read(REPO/'docs/limitup/LABEL_CONTRACT_V2_20261114.md')
    gate={}
    criterion=match_claim('text/pilot_gate_b/quantifier',
                         r'\(b\) at least two feature groups each have.*?in at\s+least two of the three years',
                         tex.split('\\label{sec:pilot}',1)[1].split('\\begin{table}',1)[0])
    for task in ['hold','seal']:
        results=[r for r in pilot['results'] if r['task']==task and r['label']=='bin']
        by_year={r['year']:sum(v['z']>=3 for v in r['edits'].values()) for r in results}
        by_group={g:sum(r['edits'][g]['z']>=3 for r in results) for g in results[0]['edits']}
        registered=sum(n>=2 for n in by_group.values())>=2
        manuscript=sum(n>=2 for n in by_group.values())>=2
        gate[task]=dict(groups_ge3_by_year=by_year,years_ge3_by_group=by_group,
                        registered_b_pass=registered,manuscript_b_literal_pass=manuscript)
        check(f'text/pilot_gate_b/{task}',manuscript,registered,'pilot.json; frozen pilot plan section 5 vs manuscript section 3')
    derived['pilot_gate_b']=gate
    for task in ['hold','seal']:
        for year in [2023,2024,2025]:
            q=next(r for r in pilot['results'] if r['task']==task and r['label']=='bin' and r['year']==year)
            if task=='hold':
                check(f'text/hold_noise_le_half_gain/{year}',q['null_seed']['mde80_mean']<=max(v['gain'] for v in q['edits'].values())/2,True,'pilot.json')
    subset=load(BASE/'stage1_v2_szmain_001_20261115/pilot_szmain_001/pilot.json')
    rounded('text/szmain_fraction',100*subset['summary']['events']/pilot['summary']['events'],'45','two pilot JSON event counts')
    task=None
    for row in table('tab:pilot'):
        task=row[0] or task
        group={'seal quality':'seal_quality','seal time':'seal_time','Alpha158':'alpha158'}.get(row[1],row[1])
        for i,year in enumerate([2023,2024,2025]):
            q=next(x for x in pilot['results'] if x['task']==task and x['year']==year and x['label']=='bin')['edits'][group]
            cells(f'table2/{task}/{group}/{year}',[q['gain'],q['z']],row[i+2],'pilot_c2_001/pilot.json')
    tape=[]
    for stage in ['001_20261115','002_20261117']:
        d=load(BASE/f'decision_tape_{stage}/decision_tape.json')
        tape.extend(x for x in d['results'] if x['score']=='payoff')
    tape.sort(key=lambda x:x['year'])
    rows=table('tab:tape')
    metrics=[lambda q:[q['events_with_tape_order']],
             lambda q:[q['sel'][k]['level']['z'] for k in ['ms50_und0','ms50_und1']],
             lambda q:[q['fill_rate_all_events']['ms50_und0']*100],
             lambda q:[q['net_payoff_per_fill_all_events']['ms50_und0']*100],
             lambda q:[q['net_payoff_per_fill']['ms50_und0']*100],
             lambda q:[q['sel']['optimistic']['level']['z']],
             lambda q:[q['sel']['pessimistic']['level']['z']]]
    numeric_rows=[r for r in rows if len(r)==4]
    for row,fn in zip(numeric_rows,metrics):
        for i,q in enumerate(tape):
            cells(f'table3/{row[0]}/{q["year"]}',fn(q),row[i+1],'decision_tape.json payoff score')
    check('text/20671_order_events',sum(q['events_with_tape_order'] for q in tape),20671,'decision_tape 3 years')
    # Independent tape review's request/retention accounting; raw ticks not read.
    tape_report=read(REPO/'docs/limitup/LIMIT_TAPE_2025_001_REVIEW_20261117.md')
    for requested,kept,percentage in [(6059,5887,'2.8'),(12102,10419,'13.9'),(9889,9199,'7.0')]:
        for n in [requested,kept]:
            check('text/tape_count_evidence/'+str(n),f'{n:,}' in tape_report,True,'2025 tape review three-year table')
        rounded('text/tape_excluded/'+str(requested),(requested-kept)/requested*100,percentage,'2025 tape review')
    check('text/25505_retained',5887+10419+9199,25505,'2025 tape review three-year table')
    read(REPO/'docs/limitup/LIMIT_TAPE_2024_001_REVIEW_20261116.md')
    rounded('text/extreme_day_excluded',661/934*100,'71','2024 tape review')
    injection=read(REPO/'docs/limitup/LIMIT_TAPE_INJECTION_004_REVIEW_20261115.md')
    check('text/injection_total',144+56,200,'injection review (archived result, no new simulation)')
    check('text/injection_report_evidence',all(str(n) in injection for n in [200,144,56]),True,'injection review')
    derived['tape_years']=[{k:q[k] for k in ['year','events_with_tape_order','orders_per_seed']} for q in tape]
    for q,orders,mde,mean in zip(tape,['134','2039','304'],['.0056','.040','.0073'],['.0029','.048','.0076']):
        y=q['year'];s=q['sel']['ms50_und0']
        rounded(f'text/orders/{y}',q['orders_per_seed'],orders,'decision_tape.json')
        rounded(f'text/MDE/{y}',s['null_seed']['mde80_mean'],mde,'decision_tape.json')
        rounded(f'text/selection_mean/{y}',s['level']['mean'],mean,'decision_tape.json')

    # Figure source data, including observations hidden by coincident markers.
    figure=list(csv.DictReader(read(REPO/'paper/figures/promotion_sealed.csv').splitlines()))
    check('figure2/observations',len(figure),160,'promotion_sealed.csv')
    for row in figure:
        head=next(x for x in sealed['runs'] if x['run']==row['run'])['heads'][row['rule']]
        for field,value in [('promotion_gain',head['promo_gain']),('sealed_gain',head['sealed']['full']['mean'])]:
            check(f'figure2/{row["run"]}/{row["rule"]}/{field}',float(row[field]),value,'figure CSV vs sealed run heads',1e-12)
    # A distinct deployment means the same final feature list within one run;
    # original summaries preserve expressions, unlike the scalar head size in sealed JSON.
    distinct=shared=0
    for stage,root in [('B','R1'),('C','R2')]:
        for proposer in ['llm','random']:
            for i in range(10):
                s=load(BASE/f'loop_{stage}_001_20261117/loop_{root}_{proposer}_{i}/summary.json')
                counts=Counter(tuple(s['deployed'][r]['features']) for r in RULES if s['deployed'][r]['features'])
                distinct+=len(counts);shared+=sum(n>=2 for n in counts.values())
    check('figure2/distinct_moved',distinct,75,'40 original summaries, grouped by final expressions within run')
    check('figure2/shared',shared,30,'40 original summaries, grouped by final expressions within run')
    probe=load(BASE/'sealed_eval_001_20261117/sealed_eval_001/probe.json')
    for key,want in [('items',240),('unknown',239),('correct',1),('answered',1)]:
        check('text/probe/'+key,sum(v[key] for v in probe.values() if isinstance(v,dict)),want,'probe.json')
    # Function counts are checked statically, without importing experiment code.
    tree=ast.parse(read(REPO/'experiments/limitup_loop/dsl.py'))
    for node in tree.body:
        if isinstance(node,ast.Assign) and isinstance(node.value,ast.Dict):
            for target in node.targets:
                if isinstance(target,ast.Name) and target.id in ['ELEMENTWISE','BY_DAY']:
                    check('text/DSL/'+target.id,len(node.value.keys),10 if target.id=='ELEMENTWISE' else 5,'dsl.py static AST')
    for setting in ['seal_hgb','hold_mlp']:
        log=read(BASE/f'generalization_amendment13_checks_20261118/audit_{setting}.log')
        check('text/audit_pass/'+setting,'40 ledgers replayed, 0 failed checks' in log,True,'archived audit log')
        check('text/refit_exact/'+setting,'largest per-event loss difference 0;' in log,True,'archived audit log')
    for path in ['generalization_amendment13_checks_20261118/transfer_hold_mlp.stderr.log',
                 'generalization_amendment14_transfer_20261118/transfer_hold_mlp_retry_1.stderr.log']:
        log=read(BASE/path)
        check('text/network_transfer_error/'+path,'RuntimeError: CUDA error: operation not permitted when stream is capturing' in log,True,path)

    # Direct diagnostic maxima: no refitting is performed by this audit.
    diag_stats={}
    for setting in ['hold_logit','hold_lgbm_cpu']:
        d=load(BASE/f'generalization_amendment14_transfer_20261118/diag_refit_{setting}.json')
        years=[y for m in d['models'] for y in m['years'].values()]
        diag_stats[setting]=dict(models=len(d['models']),model_years=len(years),
            max_direct_cache=max(y['direct_vs_cache']['max_per_event'] for y in years),
            max_matrix=max(y['largest_matrix_difference'] for y in years),
            max_mean_loss_difference=max(abs(y['auditpath_vs_direct']['mean_loss_difference']) for y in years),
            discrepant_models=sum(any(y['auditpath_vs_direct']['max_per_event']>1e-9 for y in m['years'].values()) for m in d['models']),
            discrepant_model_years=sum(y['auditpath_vs_direct']['max_per_event']>1e-9 for y in years))
        check(f'text/{setting}/direct_equals_cache',diag_stats[setting]['max_direct_cache'],0.,'diag_refit JSON')
        for root in ['R1','R2']:
            p=load(BASE/f'generalization_amendment14_transfer_20261118/perturb_noise_{setting}_{root}.json')
            for proposer in ['llm','random']:
                check(f'perturb/{setting}/{root}/{proposer}/ledger_disagrees',p['cells'][proposer]['ledger_disagrees'],[],'perturb_noise JSON')
            diag_stats[setting][root]=p
    derived['diagnostics']=diag_stats
    check('text/logit_audit_failed_models',diag_stats['hold_logit']['discrepant_models'],3,'diag_refit_hold_logit.json')
    check('text/lgbm_audit_failed_model_years',diag_stats['hold_lgbm_cpu']['discrepant_model_years'],2,'diag_refit_hold_lgbm_cpu.json')

    OUT.mkdir(parents=True,exist_ok=False)
    result=dict(manuscript_commit=MANUSCRIPT_COMMIT,scope='No training, API, raw-market reads, new selection or figure regeneration.',
                table_scope='Tables 2–9; Table 1 is a feature availability map.',
                checks=checks,derived=derived,input_sha256=inputs,
                counts=dict(total=len(checks),passed=sum(c['passed'] for c in checks),failed=sum(not c['passed'] for c in checks)))
    (OUT/'checks.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    with (OUT/'new_mlp_claims.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(new_claims[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(new_claims)
    with (OUT/'m3_m4_claims.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(m3_m4_claims[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(m3_m4_claims)
    # A cumulative table appends M3/M4 coverage to the five previously checked
    # MLP claims without editing either historical audit directory.
    cumulative=[dict(c,kind='archived',formula='',
                     passed=all(q['passed'] for q in checks
                                if q['claim'] in ('new_mlp/'+c['claim'],
                                                  'new_mlp/'+c['claim']+'/z')))
                for c in new_claims]+m3_m4_claims
    fields=['claim','kind','printed','exact_value','z_printed','z_exact','pooling',
            'runs','formula','source_file','json_field','passed']
    with (OUT/'claims_comparison.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        writer.writeheader();writer.writerows(cumulative)
    failed=[c for c in checks if not c['passed']]
    print(json.dumps(result['counts']))
    print('Failed claims:')
    for c in failed: print(json.dumps(c,ensure_ascii=False))
    print('Missing Table 4 rows:',json.dumps(missing))
    print('Generalization USD:',cost)
    print('New MLP comparisons:',json.dumps(new_claims,ensure_ascii=False))
    print('M3/M4 comparisons:',json.dumps(m3_m4_claims,ensure_ascii=False))
    print('Output:',OUT/'checks.json')
    return bool(failed)


if __name__=='__main__':
    sys.exit(main())
