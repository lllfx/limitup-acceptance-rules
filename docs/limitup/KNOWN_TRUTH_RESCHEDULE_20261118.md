# Known-truth execution: independent-run queue split

Recorded 2026-11-18 Asia/Shanghai. This is an execution-only deviation authorized by the user to reduce idle CPU time at the end of fitting batches. No result-dependent scheduling is used.

The formal run remains `known_truth_002`; the frozen fitting checkout remains `c3c8526a8a2134c27190f858c9df9334eebdc15e`. The input remains `/workspace/public/paper3/limitup_pilot/events_frozen_001/events.parquet`, SHA256 `3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf`. The estimator, seeds, feature order, 60 run IDs, six rounds, eight proposals per round and acceptance rules are unchanged. All jobs use the existing shared cache and shared-disk joblib temporary folder. Neither language-model calls nor sealed-period data are involved.

## Ownership transfer

At 2026-11-17 16:22 UTC, the replacement scheduler adopted two calibration processes and six in-flight planted-run Python processes. It retained 18 completed planted runs, and queued the remaining 36 unstarted IDs. It sent SIGSTOP only to the original controller and six sequential shell drivers, individually. No fitting Python process or process group received a signal. Stopping the shell drivers prevents them from launching IDs now owned by the replacement queue. The original manifest remains unchanged.

At takeover, all eight live Python process identities were retained. A follow-up check confirmed all seven orchestration processes were stopped while all eight training parents remained running or sleeping normally. All 44 recorded pre-existing output prefixes matched their hashes. The scheduler checks those prefixes again after the fits finish.

## Resource allocation

Inherited jobs retain 16 joblib workers each. Every new independent planted run uses eight workers. The aggregate reservation never exceeds 128 worker slots, matching the original ceiling on this 128-logical-CPU machine. When an inherited 16-worker run finishes, two eight-worker runs may start. With both calibrations active, the steady-state maximum is twelve planted runs plus two calibrations; after calibration completes, up to sixteen planted runs. Pending IDs use a fixed round-robin order over root and strength, not gains or verdicts.

Exclusive scheduler and per-run claims prevent duplicate launches. An existing partial output without a live owner causes an abort; no run directory is overwritten and failed runs are not retried automatically. Training tasks already underway are neither stopped nor restarted. The old controller and stopped shell drivers are removed individually only after their adopted Python children have exited. A pre-transfer validation failure resumes the original orchestration.

## Completion and audit

The replacement retains the original three postprocessing commands and keeps the existing observer active. The original audit's planted-name compatibility issue and its separate read-only audit are unchanged. Runtime queue state is in `known_truth_002/status.json`; the takeover record is `scheduling_change.json`; new logs are `scheduled_logs/*.md`. Progress remains in `PROGRESS.md`.

Three scheduling-only tests pass: exact run grid and admission limits; completed-ledger and prefix validation; and a synthetic parent/child check proving that stopping a driver leaves its child advancing. No scientific-model test was rerun for this scheduling change.

## Performance claims

At this record, the new scheduler has transferred ownership but is still waiting for inherited runs to release resources. Thus there is no measured throughput speedup attributable to this change yet. A 15-second sample while all inherited jobs were still active used approximately 95.8 CPU cores, compared with an earlier short sample of approximately 75; these show short-term variation, not a controlled speedup estimate. The previous observed 16.2% throughput difference between first and second runs is not evidence for the queue split. Neither doubling the count of independent runs nor higher instantaneous CPU occupancy implies a twofold speedup.

The repository includes a read-only CPU sampler for later comparison. Report actual completion throughput only after the smaller runs are active; task difficulty, cache hits and hardware multithreading make an exact causal comparison unavailable within this single formal execution.

## First observed replacements

By 2026-11-17 16:29 UTC, three inherited planted runs had completed successfully and six eight-worker runs had started. Nine independent planted runs and two calibrations were active, with 128 reserved worker slots. The completed-run count was 21/60. Live `/proc` checks verified distinct output paths, actual `--n-jobs` values, shared-disk joblib storage, and all 44 original output prefixes. There were 32 unique claims (completed, adopted and newly started jobs); no duplicate run was launched.

The first 30-second utilization sample after the replacements used approximately 86.7 CPU cores, versus 95.8 in the earlier 15-second inherited-job sample. This early observation does **not** demonstrate a speedup; CPU occupancy was lower in that sample. New jobs had only recently started. No smaller-worker run had completed at the time, and the two short observations cover different fitting work and initialization. Report no achieved throughput gain or updated completion-time saving on this evidence. The new queue remains subject to the same worker ceiling; performance must be judged from sustained progress rather than its count of concurrent runs.
