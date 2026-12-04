"""Eligibility tests: bad roots, missing/stale receipts and voided runs fail closed."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys

import numpy as np
import core
import root_gate as gate


class FakeBench:
    mode = 'normal'
    repeat_offset = 0.

    def __init__(self, table, cache, n_jobs=1, root='R1', smoke=False, task='hold', model='lgbm_cpu', **kwargs):
        self.table_path, self.cache = str(table), str(cache)
        self.n_jobs, self.root, self.smoke, self.task, self.model = n_jobs, root, smoke, task, model
        self.table_id = 'fixture'
        self.seeds = (0,) if model=='logit' else core.SEEDS
        Path(cache).mkdir(parents=True, exist_ok=True)

    def model_id(self, exprs, seeds):
        return hashlib.sha256(json.dumps([self.root,list(seeds)]).encode()).hexdigest()[:20]

    def losses(self, exprs, years, seeds=None):
        seeds = self.seeds if seeds is None else seeds
        result = {}
        for year in years:
            x = np.full(2000, .5)
            if self.mode=='spread' and seeds[0]==5: x += .02
            if self.mode=='level': x[:] = .8
            if self.mode=='tail': x[:3] = 5.5
            if self.mode=='nan': x[0] = np.nan
            if Path(self.cache).name.startswith('root_gate_'): x += self.repeat_offset
            np.save(Path(self.cache)/('%s_%d.npy'%(self.model_id([],seeds),year)),x)
            result[year] = x
        return result


class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.table = Path(self.temp.name)/'table.fixture'
        self.table.write_bytes(b'fixed input')
        self.b = FakeBench(self.table,Path(self.temp.name)/'setting/cache')
        FakeBench.mode, FakeBench.repeat_offset = 'normal', 0.

    def evaluate(self):
        with patch.object(core,'Bench',FakeBench):
            return gate.evaluate(self.b)

    def test_normal_and_each_bad_root_check(self):
        self.assertTrue(self.evaluate()['pass'])
        for mode,check in [('spread','spread'),('level','level'),('tail','tail'),('nan','level')]:
            with self.subTest(mode=mode):
                FakeBench.mode = mode
                result = self.evaluate()
                self.assertFalse(result['pass'])
                self.assertFalse(result['checks'][check])
        FakeBench.mode, FakeBench.repeat_offset = 'normal', 2e-9
        self.assertFalse(self.evaluate()['checks']['repeat'])

    def test_missing_failed_and_changed_cache_receipts(self):
        with self.assertRaises(gate.GateError): gate.verify(self.b)
        result = self.evaluate()
        gate.publish(self.b,result)
        self.assertTrue(gate.verify(self.b)['pass'])
        result['pass'] = False
        gate.publish(self.b,result)
        with self.assertRaises(gate.GateError): gate.verify(self.b)
        result['pass'] = True
        gate.publish(self.b,result)
        file = Path(self.b.cache)/next(iter(result['root_cache_sha256']))
        np.save(file,np.full(2000,.51))
        with self.assertRaises(gate.GateError): gate.verify(self.b)

    def test_threshold_identity_and_input_changes(self):
        result = self.evaluate()
        result['thresholds']['repeat'] = 1.
        gate.publish(self.b,result)
        with self.assertRaises(gate.GateError): gate.verify(self.b)
        result = self.evaluate()
        gate.publish(self.b,result)
        self.table.write_bytes(b'changed input')
        with self.assertRaises(gate.GateError): gate.verify(self.b)

    def test_voided_and_synthetic_receipts_cannot_count(self):
        gate.publish(self.b,self.evaluate())
        marker=Path(self.b.cache).parent/'VOIDED.json'
        marker.write_text('{}')
        with self.assertRaises(gate.GateError): gate.verify(self.b)
        marker.unlink()
        self.b.smoke=True
        gate.publish(self.b,self.evaluate())
        with self.assertRaises(gate.GateError): gate.verify(self.b)

    def test_logistic_uses_existing_one_seed_identity(self):
        self.b.model='logit';self.b.seeds=(0,)
        self.assertEqual(gate.seed_sets(self.b),[(0,)]*9)
        result=self.evaluate()
        self.assertEqual(len(result['root_cache_sha256']),2)
        gate.publish(self.b,result)
        self.assertTrue(gate.verify(self.b)['pass'])

    def test_historical_hold_hgb_protocol_unchanged(self):
        self.b.model='hgb'
        self.assertIsNone(gate.verify(self.b))
        self.assertTrue(gate.required('seal','hgb'))

    def test_loop_rejects_missing_gate_before_creating_run(self):
        import run_loop
        out=Path(self.temp.name)/'new_run'
        args=['run_loop.py','--table',str(self.table),'--cache',self.b.cache,'--out',str(out),
              '--root','R1','--proposer','random','--run-id','0','--fit','lgbm_cpu']
        with patch.object(sys,'argv',args),patch.object(core,'Bench',FakeBench):
            with self.assertRaises(gate.GateError):run_loop.main()
        self.assertFalse(out.exists())

    def test_result_reader_requires_gate_even_for_existing_run(self):
        run=Path(self.b.cache).parent/'loop_R1_random_0'
        run.mkdir()
        path=run/'ledger.jsonl'
        path.write_text(json.dumps(dict(type='start',args=dict(table=str(self.table),cache=self.b.cache,
                              task='hold',fit='lgbm_cpu',root='R1')))+'\n')
        with patch.object(core,'Bench',FakeBench):
            with self.assertRaises(gate.GateError):gate.verify_ledger_paths([path])
            gate.publish(self.b,self.evaluate())
            gate.verify_ledger_paths([path])
            (run.parent/'VOIDED.json').write_text('{}')
            with self.assertRaises(gate.GateError):gate.verify_ledger_paths([path])

    def test_cpu_lightgbm_learns_and_repeats(self):
        rng=np.random.default_rng(17)
        X=rng.normal(size=(1600,9));y=(X[:,0]+X[:,1]>.15).astype(float)
        a=core._fit(X[:1200],y[:1200],X[1200:],3,'lgbm_cpu')
        b=core._fit(X[:1200],y[:1200],X[1200:],3,'lgbm_cpu')
        np.testing.assert_array_equal(a,b)
        self.assertGreater(((a>.5)==y[1200:]).mean(),.9)
        self.assertNotEqual(core.model_cache_spec('hold','lgbm_cpu'),core.model_cache_spec('hold','lgbm'))


if __name__=='__main__': unittest.main()
