"""Launch the frozen stage A once; capture terminal output and non-secret provenance."""
from pathlib import Path
import datetime,hashlib,importlib.metadata,json,os,platform,subprocess,sys,time

REPO=Path('/tmp/recap_loop_A_3a0f00e')
BASE=Path('/workspace/public/paper3/limitup_pilot')
AUDIT=BASE/'loop_A_001_preflight'
OUT=BASE/'loop_A_001'
TABLE=BASE/'events_frozen_001/events.parquet'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
utc=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
write=lambda p,d:p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def main():
    assert not OUT.exists()
    assert not (BASE/'loop_budget.json').exists(), 'Do not reset an existing shared budget'
    assert not (AUDIT/'execution.json').exists()
    assert sha(TABLE)=='3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf'
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    assert commit.startswith('3a0f00e')
    sources={str(p.relative_to(REPO)):sha(p) for p in sorted((REPO/'experiments/limitup_loop').glob('*.py'))}
    sources['docs/limitup/LOOP_PLAN_20261115.md']=sha(REPO/'docs/limitup/LOOP_PLAN_20261115.md')
    env=dict(os.environ)
    env['PYTHONPATH']='/tmp/recap_freeze_events_deps'+(os.pathsep+env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    command=[sys.executable,'/tmp/loop_A_runtime_001.py']
    plan={'source_commit':commit,'source_sha256':sources,'command':command,
          'runtime_instrumentation_sha256':sha(Path('/tmp/loop_A_runtime_001.py')),
          'table':str(TABLE),'table_sha256':sha(TABLE),'out':str(OUT),
          'budget_file':str(BASE/'loop_budget.json'),'budget_cap_usd':200,
          'model':'claude-opus-5-5','official_api':'https://api.anthropic.com/v1/messages','proxy_enabled':True,
          'credentials_source':'Private external file; no values recorded',
          'pricing':{'url':'https://claude.com/pricing','retrieved_at_utc':'2026-11-15T16:20:52.018813+00:00',
                     'input_usd_per_million_tokens':4,'output_usd_per_million_tokens':20},
          'configuration':{'root':'R1','proposer':'llm','run_id':0,'rounds':3,'per_round':8,'no_promotion':True,'n_jobs':32},
          'environment':{'python':sys.version,'platform':platform.platform(),
                         'packages':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scikit-learn','joblib','scipy','threadpoolctl']},
                         'pyarrow':'18.1.0 (isolated /tmp/recap_freeze_events_deps)',
                         'thread_environment':{k:env.get(k) for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']}},
          'known_limitation':'Frozen Bench physically loads the full 2020-2025 table and builds split/window metadata; --no-promotion skips all 2024/2025 model scoring, gains and sigma0. A runtime guard forbids losses calls for years other than 2023.'}
    write(AUDIT/'run_plan.json',plan)
    started=utc();t=time.monotonic()
    with (AUDIT/'terminal.log').open('x') as fh:
        child=subprocess.Popen(command,cwd=REPO/'experiments/limitup_loop',env=env,stdout=fh,stderr=subprocess.STDOUT)
        write(AUDIT/'status.json',{'state':'running','pid':child.pid,'started_at_utc':started})
        code=child.wait()
    record={**plan,'started_at_utc':started,'finished_at_utc':utc(),'seconds':time.monotonic()-t,
            'returncode':code,'sources_unchanged':all(sha(REPO/n)==s for n,s in sources.items()),
            'table_unchanged':sha(TABLE)==plan['table_sha256'],
            'budget':json.loads((BASE/'loop_budget.json').read_text()) if (BASE/'loop_budget.json').exists() else None}
    write(AUDIT/'execution.json',record)
    write(AUDIT/'status.json',{'state':'completed' if code==0 else 'failed','returncode':code,'at_utc':utc()})
    text=(AUDIT/'terminal.log').read_text()
    (AUDIT/'TERMINAL.md').write_text('# 阶段 A 完整终端输出\n\n```text\n'+text+'\n```\n')
    if OUT.exists():
        write(OUT/'execution.json',record)
        (OUT/'TERMINAL.md').write_bytes((AUDIT/'TERMINAL.md').read_bytes())
    print('Stage A finished: returncode',code,'seconds',round(record['seconds'],1),'output',str(OUT),flush=True)

if __name__=='__main__':main()
