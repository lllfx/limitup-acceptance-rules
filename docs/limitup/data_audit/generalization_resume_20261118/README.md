# Resume after the user accepted the measured remaining time

At 2026-11-18 03:52:00 UTC (11:52 Asia/Shanghai), the user-authorized random
queues resumed from the existing stopped processes. The six process groups
were validated as the original random runs, with `CUDA_VISIBLE_DEVICES=0,1,2,3,4`
and the shared formal GPU lock directory. They were continued before their
original controller, PID 2888861. No run directory, ledger, cache, model
configuration, seed stream or proposal was recreated or replaced.

The pipeline remains source `326e240`; the agent profiling and candidate
optimizations are not deployed. Completed runs at resume: 39/80 random.
GPUs 5/6/7 remain excluded. The separate LLM first-round validity gate remains
paused; no additional LLM calls are implied by this random-only resumption.

The new observer reports rates from the resumption timestamp, excluding the
profiling pause. Runtime files are `resumed_progress.json`,
`optimized_progress.json`, `status_random.json` and `PROGRESS.md` in
`/workspace/public/paper3/limitup_pilot/generalization_001`. Initial verification
confirmed `running`, all six queues active, no controller error, new completed
seed fits written to cache, and no GPU memory on physical cards 5--7.

The pre-resume estimate was approximately 96 minutes for the remaining random
GPU work at the observed validity rate, or 123 minutes if all remaining
proposals were valid at the same throughput. These are workload scenarios,
not a completion guarantee, and exclude future LLM work and audits.

The scripts here are provenance copies. The resume script intentionally refuses
to run again once its resume record exists. The paused process wall clocks
include the pause; summaries from interrupted/resumed runs must not be used as
clean throughput benchmarks. Use the observer's post-resume interval instead.
