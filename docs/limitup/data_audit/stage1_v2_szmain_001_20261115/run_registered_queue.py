"""Execute each registered stage-1 command once, sequentially, preserving all evidence."""
from pathlib import Path
import datetime,gzip,hashlib,importlib.metadata,json,os,platform,subprocess,sys,time,traceback

repo=Path('/tmp/recap_stage1_ac9cf36')
raw=Path('/workspace/public/paper3/data/raw')
base=Path('/workspace/public/paper3/limitup_pilot')
root=base/'stage1_v2_szmain_001'
jobs=[('pilot_c2_001','limitup_pilot.py','pilot.json','all'),
      ('decision_c2_001','decision_pilot.py','decision.json','all'),
      ('decision_c2_002','decision_pilot_v2.py','decision_v2.json','all'),
      ('pilot_szmain_001','limitup_pilot.py','pilot.json','szmain'),
      ('decision_szmain_001','decision_pilot.py','decision.json','szmain'),
      ('decision_szmain_002','decision_pilot_v2.py','decision_v2.json','szmain')]
assert not root.exists() and all(not (base/n).exists() for n,*_ in jobs)
root.mkdir()
utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,obj:p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo).decode().strip()
source_names=['experiments/limitup_pilot/'+n for n in ['limitup_pilot.py','decision_pilot.py','decision_pilot_v2.py','alpha158.py']]
source_names+=['docs/limitup/'+n for n in ['DIRECTION_AND_PILOT_20261113.md','LABEL_CONTRACT_V2_20261114.md','SZMAIN_TICK_PLAN_DRAFT_20261114.md','STAGE2_PLAN_DRAFT_20261113.md','SZMAIN_SCOPE_PREFLIGHT_20261114.md']]
source_hashes={n:sha(repo/n) for n in source_names}
inputs={}
for table in ['daily','stk_limit','limit_list_d','stock_st']:
    for p in sorted((raw/table).glob('*.csv.gz')):
        lab=p.name[:6] if table=='stock_st' else p.name[:8]
        lo,hi=('202001','202512') if table=='stock_st' else ('20200101','20251231')
        if lo<=lab<=hi:
            st=p.stat();inputs[str(p.relative_to(raw))]={'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'sha256':sha(p)}
assert inputs and not any(n.split('/')[-1].startswith('2026') for n in inputs)
(root/'raw_input_sha256.json.gz').write_bytes(gzip.compress((json.dumps(inputs,indent=2)+'\n').encode(),mtime=0))
environment={'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
             'packages':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scikit-learn']},
             'thread_env':{n:os.environ.get(n) for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']},
             'affinity_cpus':len(os.sched_getaffinity(0))}
plan={'commit':commit,'started_at_utc':utc(),'raw_path':str(raw),'raw_files':len(inputs),
      'source_sha256':source_hashes,'environment':environment,
      'authorization':'2026-11-15 user: 帮我跑 给我结果; six runs as explained in the preceding turn.',
      'scope_note':'S0 execution authorized by user; no other sections of the szmain draft are started or re-frozen.',
      'defaults':'No seed, years, cutoff, model, cost, feature or statistics override. szmain alone adds --market szmain.',
      'execution_order':'Three all-market contract-v2 runs, then the three szmain runs if all-market hold passes a/b/c.',
      'jobs':[]}
for name,script,output,market in jobs:
    command=[sys.executable,str(repo/'experiments/limitup_pilot'/script),'--raw',str(raw),'--out',str(base/name)]
    if market=='szmain':command+=['--market','szmain']
    plan['jobs'].append({'name':name,'script':script,'output':output,'market':market,'command':command})
write(root/'run_plan.json',plan)
state={'status':'running','active_job':None,'completed':[],'stopped_reason':None}
def save():
    state['updated_at_utc']=utc();write(root/'queue_status.json',state)
    text='# 第 1 关运行状态\n\n'+f"状态：{state['status']}；当前：{state['active_job']}。\n\n"
    for n in state['completed']:text+='- 已完成：`'+n+'`\n'
    if state['stopped_reason']:text+='\n停止原因：'+state['stopped_reason']+'\n'
    (root/'STATUS.md').write_text(text)
save()

def pilot_gate(path):
    data=json.loads(path.read_text())
    rows=[r for r in data['results'] if r['task']=='hold' and r['label']=='bin']
    assert sorted(r['year'] for r in rows)==[2023,2024,2025]
    a=[r['year'] for r in rows if r['headroom']['z']>=3]
    groups={g:[r['year'] for r in rows if r['edits'][g]['z']>=3] for g in rows[0]['edits']}
    b=[g for g,years in groups.items() if len(years)>=2]
    details=[{'year':r['year'],'null_mde80':r['null_seed']['mde80_mean'],
              'half_max_edit_gain':max(e['gain'] for e in r['edits'].values())/2} for r in rows]
    c=[v['year'] for v in details if v['null_mde80']<=v['half_max_edit_gain']]
    return {'passed':len(a)>=2 and len(b)>=2 and len(c)>=2,'a_years':a,'b_groups':b,
            'group_years':groups,'c_years':c,'c_details':details,'task':'hold','label':'bin',
            'rule':'frozen a/b/c, including c in at least two of three years; full-precision JSON'}

try:
    for i,job in enumerate(plan['jobs']):
        if i==3:
            gate=pilot_gate(base/'pilot_c2_001/pilot.json');write(root/'all_market_hold_gate.json',gate)
            if not gate['passed']:
                state.update(status='stopped_for_registered_reassessment',active_job=None,
                             stopped_reason='合同 v2 全样本 hold 的 (a)(b)(c) 未全部通过；依冻结合同停下重新评估，未启动子集。')
                save();break
        name=job['name'];out=base/name
        assert not out.exists()
        assert all(sha(repo/n)==h for n,h in source_hashes.items())
        assert all((raw/n).stat().st_size==v['bytes'] and (raw/n).stat().st_mtime_ns==v['mtime_ns'] for n,v in inputs.items())
        state['active_job']=name;save()
        print('Starting registered run:',name,flush=True)
        started=utc();start=time.monotonic();log=root/(name+'.terminal.log')
        with log.open('x') as fh:
            result=subprocess.run(job['command'],cwd=repo,stdout=fh,stderr=subprocess.STDOUT)
        record={'name':name,'command':job['command'],'commit':commit,'started_at_utc':started,'finished_at_utc':utc(),
                'elapsed_seconds':time.monotonic()-start,'returncode':result.returncode,'source_sha256':source_hashes,
                'sources_unchanged':all(sha(repo/n)==h for n,h in source_hashes.items()),
                'raw_files':len(inputs),'raw_selected_files_stat_unchanged':all((raw/n).stat().st_size==v['bytes'] and (raw/n).stat().st_mtime_ns==v['mtime_ns'] for n,v in inputs.items()),
                'environment':environment,'registered_output':job['output'],'market':job['market'],
                'first_v2_real_run_for_this_job':True,'no_default_override_except_registered_market':True}
        if (out/job['output']).exists():record['output_sha256']=sha(out/job['output'])
        write(root/(name+'.execution.json'),record)
        (root/(name+'.terminal.md')).write_text('# '+name+' 完整终端输出\n\n```text\n'+log.read_text()+'\n```\n')
        if out.exists():
            write(out/'execution.json',record)
            (out/'terminal.log').write_bytes(log.read_bytes())
            (out/'TERMINAL.md').write_bytes((root/(name+'.terminal.md')).read_bytes())
        if result.returncode or not (out/job['output']).exists() or not record['sources_unchanged'] or not record['raw_selected_files_stat_unchanged']:
            state.update(status='failed',active_job=None,stopped_reason='正式运行失败或证据稳定性核验失败：'+name+'；保留输出，不自动重跑。');save();break
        state['completed'].append(name);save()
        print('Completed registered run:',name,'seconds',round(record['elapsed_seconds'],3),flush=True)
        if job['market']=='szmain':
            data=json.loads((out/job['output']).read_text())
            contract=data['summary']['contract'] if 'summary' in data else data['contract']
            if contract['market']['dropped_not_10pct_limit']!=133:
                state.update(status='stopped_for_scope_review',active_job=None,stopped_reason='10% 范围排除数量不是已核对的 133；依用户要求停下核查。');save();break
    else:
        state.update(status='completed',active_job=None);save()
except Exception:
    (root/'runner_error.txt').write_text(traceback.format_exc())
    state.update(status='runner_failed',active_job=None,stopped_reason='运行包装脚本出错，见 runner_error.txt；未自动重跑。');save()
    raise
print('Registered queue stopped with status:',state['status'],flush=True)
