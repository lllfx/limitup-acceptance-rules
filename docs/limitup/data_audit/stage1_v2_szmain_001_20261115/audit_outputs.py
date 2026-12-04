"""Read-only audit and frozen gate evaluation. Never fits or rebuilds raw events."""
from pathlib import Path
import hashlib,json,math

base=Path('/workspace/public/paper3/limitup_pilot')
root=base/'stage1_v2_szmain_001'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan=read(root/'run_plan.json');state=read(root/'queue_status.json')
assert state['status'] in ['completed','stopped_for_registered_reassessment']
years=[2023,2024,2025];scenarios=['optimistic','neutral','pessimistic']
groups={'seal_time','streak','size','price_history','market','alpha158'}
hold_groups=(groups-{'seal_time'})|{'seal_quality'}

def finite_stat(s,keys):
    assert all(math.isfinite(s[k]) for k in keys),s
    assert s['se']>=0

def classification(rows,stat_getter):
    groups=set(stat_getter(rows[0]))
    by_group={g:[r['year'] for r in rows if stat_getter(r)[g]['z']>=3] for g in groups}
    good=[g for g,ys in by_group.items() if len(ys)>=2]
    if good:v='可确认'
    elif not any(stat_getter(r)[g]['z']>=2 for r in rows for g in groups):v='不可确认'
    else:v='介于两者之间'
    return {'verdict':v,'qualifying_groups':good,'group_years_z_ge_3':by_group}

def forecast_verdict(rows,task):
    groups=hold_groups if task=='hold' else globals()['groups']
    rs=[r for r in rows if r['task']==task and r['label']=='bin']
    assert sorted(r['year'] for r in rs)==years
    a=[r['year'] for r in rs if r['headroom']['z']>=3]
    b=classification(rs,lambda r:r['edits'])
    b_good=[g for g,ys in b['group_years_z_ge_3'].items() if len(ys)>=2]
    detail=[{'year':r['year'],'mde80':r['null_seed']['mde80_mean'],
             'max_group':max(r['edits'],key=lambda g:r['edits'][g]['gain']),
             'half_max_gain':max(s['gain'] for s in r['edits'].values())/2} for r in rs]
    c=[r['year'] for r in detail if r['mde80']<=r['half_max_gain']]
    passed=len(a)>=2 and len(b_good)>=2 and len(c)>=2
    stop=not any(r['edits'][g]['z']>=2 for r in rs for g in groups)
    return {'passed':passed,'verdict':'继续' if passed else ('停止' if stop else '讨论'),
            'a_years':a,'a_passed':len(a)>=2,'b_groups':sorted(b_good),'b_passed':len(b_good)>=2,
            'b_group_years':b['group_years_z_ge_3'],'c_years':c,'c_passed':len(c)>=2,'c_details':detail}

result={'passed':True,'run_commit':plan['commit'],'queue_status':state['status'],
        'completed':state['completed'],'forecasts':{},'decisions':{},'proportional':{},'threshold_consistency':{},
        'interpretation':'forecast gate uses binary labels only; c requires at least two years; all tests use full precision'}
for job in plan['jobs']:
    name=job['name']
    if name not in state['completed']:continue
    x=read(root/(name+'.execution.json'));j=read(base/name/job['output'])
    assert x['returncode']==0 and x['sources_unchanged'] and x['raw_selected_files_stat_unchanged']
    assert x['commit']==plan['commit'] and sha(base/name/job['output'])==x['output_sha256']
    if 'summary' in j:
        summary=j['summary'];contract=summary['contract'];assert summary['seeds']==[0,1,2,3,4]
    else:contract=j['contract'];assert j['seeds']==[0,1,2,3,4]
    assert contract['contract']=='v2'
    if job['market']=='szmain':
        assert contract['market']['name']=='szmain' and contract['market']['dropped_not_10pct_limit']==133
    rs=j['results']
    if job['output']=='pilot.json':
        assert len(rs)==12 and j['summary']['alpha158'] and not j['summary']['legacy']
        assert j['summary']['range'][-1]<='20251231'
        assert {(r['task'],r['label'],r['year']) for r in rs}=={(t,l,y) for t in ['seal','hold'] for l in ['bin','ret'] for y in years}
        for r in rs:
            finite_stat(r['headroom'],['gain','se','z','mde80'])
            assert set(r['edits'])==(hold_groups if r['task']=='hold' else groups)
            for e in r['edits'].values():finite_stat(e,['gain','se','z','mde80'])
        result['forecasts'][name]={task:forecast_verdict(rs,task) for task in ['seal','hold']}
    elif job['output']=='decision.json':
        assert len(rs)==9 and math.isclose(j['summary']['cost'],0.002,abs_tol=1e-15)
        for r in rs:
            assert r['year'] in years
            for label in ['sel','sel_winsor','pnl']:
                expected=scenarios if r['task']=='seal' else ['gain_over_open']
                assert set(r[label])==set(expected)
                for s in r[label].values():
                    finite_stat(s['level'],['mean','se','z']);assert set(s['edits'])==(hold_groups if r['task']=='hold' else groups)
                    for e in s['edits'].values():finite_stat(e,['mean','se','z'])
        hold=[r for r in rs if r['task']=='hold']
        result['decisions'][name]={'hold':classification(hold,lambda r:r['sel']['gain_over_open']['edits'])}
        seal=[r for r in rs if r['task']=='seal' and r['score']=='payoff']
        gy={g:[r['year'] for r in seal if all(r['sel'][s]['edits'][g]['mean']>0 for s in scenarios)
               and sum(r['sel'][s]['edits'][g]['z']>=3 for s in scenarios)>=2] for g in groups}
        good=[g for g,ys in gy.items() if len(ys)>=2]
        stop=not any(r['sel'][s]['edits'][g]['z']>=2 for r in seal for s in scenarios for g in groups)
        result['decisions'][name]['seal']={'verdict':'可确认' if good else ('不可确认' if stop else '介于两者之间'),
            'qualifying_groups':sorted(good),'qualifying_years_by_group':gy,
            'rule':'At least two years in which all three gains are positive and at least two scenario z values >=3.'}
    else:
        assert len(rs)==3 and sorted(r['year'] for r in rs)==years
        for r in rs:
            for label in ['forecast','threshold','proportional','proportional_winsor']:
                finite_stat(r[label]['level'],['mean','se','z']);assert set(r[label]['edits'])==hold_groups
                for e in r[label]['edits'].values():finite_stat(e,['mean','se','z'])
        result['proportional'][name]=classification(rs,lambda r:r['proportional']['edits'])
        prev='decision_c2_001' if job['market']=='all' else 'decision_szmain_001'
        hold={r['year']:r for r in read(base/prev/'decision.json')['results'] if r['task']=='hold'}
        maxdiff=0.0;issues=[]
        for r in rs:
            old=hold[r['year']];assert r['test_events']==old['test_events'] and r['test_days']==old['test_days']
            a=r['threshold'];b=old['sel']['gain_over_open']
            pairs=[('level',a['level'],b['level'])]+[('edits.'+g,a['edits'][g],b['edits'][g]) for g in hold_groups]
            for field,aa,bb in pairs:
                for k in ['mean','se','z']:
                    diff=abs(aa[k]-bb[k]);maxdiff=max(maxdiff,diff)
                    if not math.isclose(aa[k],bb[k],rel_tol=1e-12,abs_tol=1e-12):
                        issues.append({'year':r['year'],'field':field+'.'+k,'reference':bb[k],'observed':aa[k],'absolute_difference':diff})
            for k in ['se_mean','mde80_mean']:
                diff=abs(a['null_seed'][k]-b['null_seed'][k]);maxdiff=max(maxdiff,diff)
                if not math.isclose(a['null_seed'][k],b['null_seed'][k],rel_tol=1e-12,abs_tol=1e-12):
                    issues.append({'year':r['year'],'field':'null_seed.'+k,'reference':b['null_seed'][k],'observed':a['null_seed'][k],'absolute_difference':diff})
        result['threshold_consistency'][name]={'passed':not issues,'compared_to':prev,'max_absolute_difference':maxdiff,
            'failed_years':sorted({v['year'] for v in issues}),'differences':issues,
            'acceptance_tolerance':{'relative':1e-12,'absolute':1e-12}}
if 'pilot_c2_001' in result['forecasts']:
    result['all_market_hold_gate']=result['forecasts']['pilot_c2_001']['hold']['passed']
    assert result['all_market_hold_gate']==read(root/'all_market_hold_gate.json')['passed']
if 'pilot_szmain_001' in result['forecasts']:
    result['szmain_hold_gate']=result['forecasts']['pilot_szmain_001']['hold']['passed']
result['structural_checks_passed']=True
result['threshold_consistency_all_passed']=all(c['passed'] for c in result['threshold_consistency'].values())
result['passed']=result['threshold_consistency_all_passed']
result['no_rerun_or_output_changes']=True
(root/'audit_summary.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print('Output audit completed; frozen verdicts recorded in audit_summary.json.')
