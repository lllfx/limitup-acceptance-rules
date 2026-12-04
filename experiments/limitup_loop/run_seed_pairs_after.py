"""Run preregistered addendum A1 once, after the original computation/summaries.

The wait process neither reads cache results nor changes the original controller.
The evaluation child runs seed_pairs.py unchanged under strict cache-only guards.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time
import traceback


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def save(path, obj):
    tmp=path.with_suffix(path.suffix+'.a1.tmp')
    tmp.write_text(json.dumps(obj,indent=2)+'\n')
    tmp.replace(path)


def install_cache_guards(core):
    original=core.Bench.losses
    def forbidden(*args, **kwargs):
        raise RuntimeError('A1 is cache-only: fitting or job dispatch is forbidden')
    def cached_losses(self, exprs, years, seeds=None):
        seeds=core.SEEDS if seeds is None else seeds
        years=tuple(years)
        mid=self.model_id(exprs,seeds)
        missing=[str(Path(self.cache)/('%s_%d.npy'%(mid,year))) for year in years
                 if not (Path(self.cache)/('%s_%d.npy'%(mid,year))).is_file()]
        if missing:
            raise RuntimeError('A1 missing cache; no refit permitted: '+', '.join(missing))
        return original(self,exprs,years,seeds)
    core.Bench.losses=cached_losses
    core._fit=forbidden
    core.Parallel=forbidden  # Also stop before a missing-cache path can dispatch a fit.


def ready(out, state):
    if state['status']=='running':
        return False
    if state['status'] not in ('completed','completed_with_postprocess_failure'):
        raise RuntimeError('Original execution did not finish successfully: '+state['status'])
    required={'calibration_summary','planted_summary','audit_original'}
    if set(state.get('postprocess',{})) != required:
        raise RuntimeError('Original three postprocessing steps are incomplete')
    for key in ('calibration_summary','planted_summary'):
        if state['postprocess'][key]['exitcode']!=0:
            raise RuntimeError('Original summary failed: '+key)
    # The original auditor has a documented planted-name compatibility failure;
    # its exit code remains recorded, with the separate compatible audit unchanged.
    for root in ('R1','R2'):
        meta=json.loads((out/('calib_'+root)/'meta.json').read_text())
        if meta['root']!=root or len((out/('calib_'+root)/'edits.jsonl').read_text().splitlines())!=390:
            raise RuntimeError('Incomplete single edits: '+root)
        for strength in (0,10,20):
            for i in range(10):
                path=out/('loop_%s_planted%02d_%d'%(root,strength,i))
                summary=json.loads((path/'summary.json').read_text())
                rows=[json.loads(line) for line in (path/'ledger.jsonl').read_text().splitlines()]
                if rows[-1]!=dict(type='summary',**summary) or summary['rounds']!=6 or summary['returned']!=48:
                    raise RuntimeError('Incomplete planted run: '+str(path))
    return True


def evaluate(args):
    assert args.cache.is_dir()
    sys.path.insert(0,str(args.code))
    import core
    install_cache_guards(core)
    # Execute the registered script and preserve its ordinary JSON stdout.
    sys.argv=[str(args.code/'seed_pairs.py'),str(args.table),str(args.cache),'R1','R2']
    runpy.run_path(str(args.code/'seed_pairs.py'),run_name='__main__')


def main(args):
    if args.evaluate:
        evaluate(args)
        return
    out=args.out
    (out/'seed_pairs_waiter_lock').mkdir(exist_ok=False)
    statepath=out/'seed_pairs_execution.json'
    version=subprocess.check_output(['git','rev-parse','HEAD'],cwd=args.code,text=True).strip()
    assert version.startswith('045ecc3'),version
    record={'status':'waiting_for_original_completion','registered_commit':version,
            'registered_after_interim':True,'manuscript_changed':False,'started_utc':utc(),
            'pid':os.getpid(),'script_sha256':hashlib.sha256((args.code/'seed_pairs.py').read_bytes()).hexdigest(),
            'cache_only_guard':True,'out':str(out)}
    save(statepath,record)
    try:
        while True:
            state=json.loads((out/'status.json').read_text())
            if ready(out,state):
                break
            time.sleep(30)
        record.update(status='running',evaluation_started_utc=utc(),original_postprocess=state['postprocess'])
        save(statepath,record)
        cmd=[sys.executable,'-u',str(Path(__file__).resolve()),'--evaluate','--out',str(out),
             '--table',str(args.table),'--cache',str(args.cache),'--code',str(args.code)]
        env=os.environ.copy()
        env['PYTHONPATH']='/tmp/recap_freeze_events_deps'
        for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
            env[key]='1'
        with (out/'seed_pairs.json').open('x') as stdout, (out/'seed_pairs_stderr.md').open('x') as stderr:
            result=subprocess.run(cmd,stdout=stdout,stderr=stderr,env=env,cwd=args.code)
        record.update(exitcode=result.returncode,ended_utc=utc())
        if result.returncode!=0:
            record['status']='failed_preserved_no_retry'
        else:
            obj=json.loads((out/'seed_pairs.json').read_text())
            assert set(obj)=={'R1','R2'} and all(x['pairs']==1640 for x in obj.values())
            names=list(obj['R1']['rate'])
            text=['# Supplement A1: seed-pair descriptive acceptance rates','',
                  'Registered at `045ecc3` after interim inspection and before final results. '+
                  'Executed once after the original summaries. The registered script is unchanged; '+
                  'a cache-only execution guard forbids missing-cache fits and job dispatch.','',
                  '| Root/comparison | Ordered comparisons | '+' | '.join(names)+' |',
                  '|---|---:|'+'---:|'*len(names)]
            for root,x in obj.items():
                for label,key,n in [('all ordered seed pairs','rate',1640),('against original root only','against_root_fit_only',40)]:
                    text.append('| '+root+'/'+label+' | '+str(n)+' | '+' | '.join('%.2f%%'%(100*x[key][name]) for name in names)+' |')
            text+=['','The 1,640 directed comparisons share 41 seed sets. They are dependent, '+
                   'and are not treated as 1,640 independent samples. This addendum is descriptive '+
                   'and changes no original result, threshold, selection or manuscript.','']
            (out/'seed_pairs.md').write_text('\n'.join(text))
            record.update(status='completed',json=str(out/'seed_pairs.json'),markdown=str(out/'seed_pairs.md'))
        save(statepath,record)
    except BaseException:
        record.update(status='failed_preserved_no_retry',error=traceback.format_exc(),ended_utc=utc())
        save(statepath,record)
        raise


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('out','table','cache','code'):
        ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--evaluate',action='store_true')
    main(ap.parse_args())
