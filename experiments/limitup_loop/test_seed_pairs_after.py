"""Execution tests only: no real data, caches or model fits."""
import json
from pathlib import Path
import tempfile
import types
import unittest
import run_seed_pairs_after as runner


class AddendumExecutionTests(unittest.TestCase):
    def test_cache_guard_allows_hits_and_blocks_misses_and_fits(self):
        calls=[]
        class Bench:
            def __init__(self,cache):
                self.cache=cache
            def model_id(self,exprs,seeds):
                return 'model'
            def losses(self,exprs,years,seeds):
                calls.append((years,seeds))
                return 'cached'
        core=types.SimpleNamespace(Bench=Bench,SEEDS=(0,1,2,3,4))
        runner.install_cache_guards(core)
        with tempfile.TemporaryDirectory() as tmp:
            b=core.Bench(tmp)
            (Path(tmp)/'model_2024.npy').touch()
            self.assertEqual(b.losses([], [2024]), 'cached')
            self.assertEqual(calls,[((2024,),core.SEEDS)])
            with self.assertRaisesRegex(RuntimeError,'missing cache'):
                b.losses([], [2024,2025])
            self.assertEqual(len(calls),1)
            with self.assertRaises(RuntimeError):core._fit()
            with self.assertRaises(RuntimeError):core.Parallel(n_jobs=1)

    def test_waits_then_requires_all_registered_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.assertFalse(runner.ready(root,dict(status='running')))
            with self.assertRaises(RuntimeError):
                runner.ready(root,dict(status='failed_jobs_preserved'))
            state=dict(status='completed_with_postprocess_failure',postprocess={
                'calibration_summary':dict(exitcode=0),'planted_summary':dict(exitcode=0),
                'audit_original':dict(exitcode=1)})
            for r in ('R1','R2'):
                p=root/('calib_'+r);p.mkdir()
                (p/'meta.json').write_text(json.dumps(dict(root=r)))
                (p/'edits.jsonl').write_text('{}\n'*390)
                for s in (0,10,20):
                    for i in range(10):
                        p=root/('loop_%s_planted%02d_%d'%(r,s,i));p.mkdir()
                        summary=dict(rounds=6,returned=48)
                        (p/'summary.json').write_text(json.dumps(summary))
                        (p/'ledger.jsonl').write_text(json.dumps(dict(type='summary',**summary))+'\n')
            self.assertTrue(runner.ready(root,state))
            (root/'loop_R2_planted20_9/summary.json').unlink()
            with self.assertRaises(FileNotFoundError):runner.ready(root,state)


if __name__=='__main__':unittest.main()
