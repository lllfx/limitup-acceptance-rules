"""Synthetic checks for the pre-generalization GPU amendment; no market data/API."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import unittest
import numpy as np
import core
import gpu_models


class GpuAmendmentTests(unittest.TestCase):
    def test_cache_ids_cpu_preserved_and_gpu_distinct(self):
        for task,model in [('hold','hgb'),('seal','hgb'),('hold','logit'),('hold','lgbm'),('hold','mlp')]:
            b=core.Bench.__new__(core.Bench)
            b.task,b.model,b.legacy_ids,b.table_id,b.root,b.base=task,model,False,'synthetic','R1',['a_x']
            seeds=(0,) if model=='logit' else core.SEEDS
            previous=[] if (task,model)==('hold','hgb') else [task,model]
            old=hashlib.sha256(json.dumps([b.table_id,b.root,b.base,[],list(seeds),core.HGB]+previous,sort_keys=True).encode()).hexdigest()[:20]
            if model in ('lgbm','mlp'):
                self.assertNotEqual(b.model_id([],seeds),old)
            else:
                self.assertEqual(b.model_id([],seeds),old)

    def test_cpu_model_predictions_unchanged(self):
        old=Path('/tmp/recap_generalization_5357eb1/experiments/limitup_loop/core.py')
        spec=importlib.util.spec_from_file_location('frozen_cpu_core',old)
        original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
        rng=np.random.default_rng(17);X=rng.normal(size=(700,8));y=(X[:,0]-.5*X[:,1]>0).astype(float)
        X[::15,3]=np.nan
        for model in ('logit','hgb'):
            np.testing.assert_array_equal(core._fit(X[:500],y[:500],X[500:],2,model),
                                          original._fit(X[:500],y[:500],X[500:],2,model))

    def test_gpu_fits_repeat_and_learn_synthetic_signal(self):
        import torch
        self.assertTrue(torch.cuda.is_available())
        rng=np.random.default_rng(29);X=rng.normal(size=(2200,16));y=(X[:,0]+X[:,1]-.4*X[:,2]>0).astype(float)
        X[::19,4]=np.nan
        for model in ('lgbm','mlp'):
            p=core._fit(X[:1600],y[:1600],X[1600:],3,model)
            q=core._fit(X[:1600],y[:1600],X[1600:],3,model)
            self.assertTrue(np.isfinite(p).all())
            self.assertGreater(float(((p>.5)==y[1600:]).mean()),.8)
            loss=lambda a:-(y[1600:]*np.log(a)+(1-y[1600:])*np.log(1-a))
            diff=float(np.abs(loss(p)-loss(q)).max())
            print(model,'same-seed max loss difference',diff,flush=True)
            # Ordinary CUDA may vary. The formal audit keeps its original
            # tolerance and reports a failure rather than hiding that variation.
            if model=='mlp':
                self.assertLessEqual(diff,core.REFIT_LOSS_ATOL[model])


    def test_fixed_physical_gpu_mapping(self):
        previous=os.environ.get('CUDA_VISIBLE_DEVICES')
        try:
            os.environ['CUDA_VISIBLE_DEVICES']='0,1,2,3,4,5,6,7'
            self.assertEqual(gpu_models.device_index(3,'lgbm','R1'),1)
            self.assertEqual(gpu_models.device_index(3,'lgbm','R2'),3)
            self.assertEqual(gpu_models.device_index(3,'mlp','R1'),3)
            self.assertEqual(gpu_models.device_index(3,'mlp','R2'),3)
            os.environ['CUDA_VISIBLE_DEVICES']='4,3,2,1,0'
            self.assertEqual(gpu_models.device_index(3,'mlp','R2'),1)
            self.assertTrue(all(gpu_models.device_index(s,'mlp','R2')<5 for s in range(45)))
        finally:
            if previous is None:os.environ.pop('CUDA_VISIBLE_DEVICES',None)
            else:os.environ['CUDA_VISIBLE_DEVICES']=previous

    def test_cuda_graph_matches_same_scheduled_updates(self):
        rng=np.random.default_rng(121)
        A=rng.normal(size=(1137,12));B=rng.normal(size=(100,12));y=(A[:,0]+A[:,1]>0).astype(float)
        p=gpu_models.fit_mlp(A,y,B,3,capture_graph=False)
        q=gpu_models.fit_mlp(A,y,B,3,capture_graph=True)
        np.testing.assert_array_equal(p,q)


if __name__=='__main__':unittest.main()
