"""Share each year's inputs once in RAM; preserve ordered seed predictions.

memfd files are anonymous RAM objects, independent of /dev/shm mount capacity.
No feature, sample, fit parameter, random seed, or averaging order changes.
"""
import ctypes
import os

import numpy as np
from joblib import Parallel, delayed
from threadpoolctl import threadpool_limits


def standardize(Xtr, Xte):
    """The original training-only operations, in their original float64 order."""
    with threadpool_limits(limits=1):
        lo, hi = np.nanquantile(Xtr, [0.01, 0.99], axis=0)
        med = np.nanmedian(np.clip(Xtr, lo, hi), axis=0)
        med = np.where(np.isfinite(med), med, 0.0)
        A = np.clip(Xtr, lo, hi)
        A = np.where(np.isfinite(A), A, med)
        B = np.clip(Xte, lo, hi)
        B = np.where(np.isfinite(B), B, med)
        mu, sd = A.mean(axis=0), A.std(axis=0)
        sd = np.where(sd > 0, sd, 1.0)
        return (A - mu) / sd, (B - mu) / sd


class SharedInputs:
    def __init__(self):
        self.fds = []
        self.arrays = []

    def share(self, array):
        a = np.ascontiguousarray(array)
        if a.nbytes == 0:
            return a
        libc = ctypes.CDLL(None, use_errno=True)
        libc.memfd_create.argtypes = [ctypes.c_char_p, ctypes.c_uint]
        libc.memfd_create.restype = ctypes.c_int
        fd = libc.memfd_create(b'recap_fit_inputs', 1)
        if fd < 0:
            raise OSError(ctypes.get_errno(), 'memfd_create failed; no silent disk fallback')
        self.fds.append(fd)
        os.ftruncate(fd, a.nbytes)
        name = '/proc/%d/fd/%d' % (os.getpid(), fd)
        write = np.memmap(name, dtype=a.dtype, mode='r+', shape=a.shape)
        write[:] = a
        write._mmap.close()
        read = np.memmap(name, dtype=a.dtype, mode='r', shape=a.shape)
        self.arrays.append(read)
        return read

    def close(self):
        for a in self.arrays:
            a._mmap.close()
        for fd in self.fds:
            os.close(fd)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


def fit_prepared(A, y, B, seed, model, root):
    if model == 'mlp':
        from gpu_models import fit_mlp
        with threadpool_limits(limits=1):
            p = fit_mlp(A, y, B, seed, root)
        return np.clip(p, 1e-6, 1 - 1e-6)
    from core import _fit
    return _fit(A, y, B, seed, model, root)


def predictions(X, y, split, years, seeds, model, root, n_jobs):
    """Return the same (year,seed) order as Bench.losses, without seed copies."""
    with SharedInputs() as shared:
        data = {}
        for year in years:
            tr, te = split[year]
            A, B = X[tr], X[te]
            if model == 'mlp':
                A, B = standardize(A, B)
            data[year] = (shared.share(A), shared.share(y[tr]), shared.share(B))
        workers = n_jobs
        if model in ('lgbm', 'mlp'):
            workers = min(workers, 6 if model == 'lgbm' else 5)
        return Parallel(n_jobs=workers)(
            delayed(fit_prepared)(*data[year], seed, model, root)
            for year in years for seed in seeds)
