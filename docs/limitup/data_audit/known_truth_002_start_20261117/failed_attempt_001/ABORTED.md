# Failed execution attempt preserved

The eight-lane attempt hit `OSError: [Errno 28] No space left on device` while joblib wrote temporary model input arrays. All lanes were stopped as one execution attempt; frozen code, partial ledgers, cache files and error logs are retained. No outcome-based selection was made. The next attempt uses a fresh directory and sets `JOBLIB_TEMP_FOLDER` on the shared data filesystem. Statistical parameters are unchanged.
