# planted_R2_10

Frozen commit: c3c8526a8a2134c27190f858c9df9334eebdc15e

```text
joblib.externals.loky.process_executor._RemoteTraceback: 
"""
Traceback (most recent call last):
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/externals/loky/backend/queues.py", line 159, in _feed
    obj_ = dumps(obj, reducers=reducers)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/externals/loky/backend/reduction.py", line 215, in dumps
    dump(obj, buf, reducers=reducers, protocol=protocol)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/externals/loky/backend/reduction.py", line 208, in dump
    _LokyPickler(file, reducers=reducers, protocol=protocol).dump(obj)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/externals/cloudpickle/cloudpickle_fast.py", line 632, in dump
    return Pickler.dump(self, obj)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/_memmapping_reducer.py", line 446, in __call__
    for dumped_filename in dump(a, filename):
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/numpy_pickle.py", line 553, in dump
    NumpyPickler(f, protocol=protocol).dump(value)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/pickle.py", line 487, in dump
    self.save(obj)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/numpy_pickle.py", line 352, in save
    wrapper.write_array(obj, self)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/numpy_pickle.py", line 134, in write_array
    pickler.file_handle.write(chunk.tobytes('C'))
OSError: [Errno 28] No space left on device
"""

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/run_loop.py", line 131, in <module>
    main()
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/run_loop.py", line 83, in main
    child = bench.losses(head + exprs, years)
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/core.py", line 197, in losses
    preds = Parallel(n_jobs=self.n_jobs)(
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/parallel.py", line 1952, in __call__
    return output if self.return_generator else list(output)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/parallel.py", line 1595, in _get_outputs
    yield from self._retrieve()
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/parallel.py", line 1699, in _retrieve
    self._raise_error_fast()
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/parallel.py", line 1734, in _raise_error_fast
    error_job.get_result(self.timeout)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/parallel.py", line 736, in get_result
    return self._return_or_raise()
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/joblib/parallel.py", line 754, in _return_or_raise
    raise self._result
_pickle.PicklingError: Could not pickle the task to send it to the workers.

```

Exit code: 1
