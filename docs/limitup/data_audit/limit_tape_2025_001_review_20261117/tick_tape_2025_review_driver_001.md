# 2025 独立复核驱动日志

```text
Running preflight_tick_2025_review_001.py
Traceback (most recent call last):
  File "/tmp/preflight_tick_2025_review_001.py", line 13, in <module>
    req=pd.read_csv(request,dtype={'trade_date':str,'ts_code':str},keep_default_na=False)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/util/_decorators.py", line 211, in wrapper
    return func(*args, **kwargs)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/util/_decorators.py", line 331, in wrapper
    return func(*args, **kwargs)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/io/parsers/readers.py", line 950, in read_csv
    return _read(filepath_or_buffer, kwds)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/io/parsers/readers.py", line 605, in _read
    parser = TextFileReader(filepath_or_buffer, **kwds)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/io/parsers/readers.py", line 1442, in __init__
    self._engine = self._make_engine(f, self.engine)
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/io/parsers/readers.py", line 1735, in _make_engine
    self.handles = get_handle(
  File "/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/io/common.py", line 856, in get_handle
    handle = open(
FileNotFoundError: [Errno 2] No such file or directory: '/workspace/public/paper3/limitup_pilot/tick_export_2025_2025_001/request_2025.csv'
