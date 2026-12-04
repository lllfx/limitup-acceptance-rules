"""Execution-only optimizations: same values/order, no HDD copies per seed."""
import os
import unittest
from unittest.mock import patch
import numpy as np
import core
import fit_dispatch


class DispatchTests(unittest.TestCase):
    def test_shared_buffers_distinct_and_readonly(self):
        from joblib import Parallel, delayed
        for value in (2., 7.):
            with fit_dispatch.SharedInputs() as s:
                a=s.share(np.full((200,10),value))
                self.assertFalse(a.flags.writeable)
                self.assertTrue(a.filename.startswith('/proc/'))
                self.assertEqual(Parallel(n_jobs=2)(delayed(np.sum)(a) for _ in range(3)),[value*2000]*3)

    def test_cpu_predictions_and_seed_order_unchanged(self):
        rng=np.random.default_rng(731)
        X=rng.normal(size=(900,14));X[::13,5]=np.nan
        y=(X[:,0]+X[:,1]>.2).astype(float)
        split={2023:(np.arange(500),np.arange(500,700)),2024:(np.arange(700),np.arange(700,900))}
        for model,seeds in [('logit',(0,)),('hgb',(0,1,2))]:
            expected=[core._fit(X[split[Y][0]],y[split[Y][0]],X[split[Y][1]],s,model) for Y in split for s in seeds]
            actual=fit_dispatch.predictions(X,y,split,list(split),seeds,model,'R1',2)
            for a,b in zip(expected,actual):np.testing.assert_array_equal(a,b)

    def test_no_files_in_joblib_temp_folder(self):
        import tempfile
        from pathlib import Path
        rng=np.random.default_rng(2);X=rng.normal(size=(8000,40));y=(X[:,0]>0).astype(float)
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ,JOBLIB_TEMP_FOLDER=temp):
            fit_dispatch.predictions(X,y,{2023:(np.arange(6000),np.arange(6000,8000))},[2023],(0,),'logit','R1',2)
            self.assertEqual(list(Path(temp).iterdir()),[])


if __name__=='__main__':unittest.main()
