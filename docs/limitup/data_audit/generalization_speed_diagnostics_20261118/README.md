# Speed diagnostics after the explicit no-restart instruction

All formal random queues and their controller remain stopped by SIGSTOP, at
39/80 complete runs. LLM calls remain stopped at their separate first-round
validity gate. These tests do not resume any queue, score a new proposal, select
a feature, or change frozen model configurations. Only physical GPUs 0--4 were
used. The diagnostic GPU locks are separate from the stopped queues' locks.
SIGSTOP retains the original processes' GPU memory and locks.

Source: `326e240`, Python `mamba_qlib_26`, LightGBM 4.6.0 ordinary CUDA,
PyTorch 2.1.1. Development input: `events_frozen_001/events.parquet`.
All reported times below are diagnostic timings, not experiment completion
estimates. No candidate implementation in this directory is deployed.

## Results and decisions

* **Reusable whole-epoch MLP CUDA graphs:** predictions matched bit for bit on
  synthetic datasets of 1,137, 30,000 and 69,841 rows, including changed seeds,
  data and labels. At the largest size, warmed fits took about 0.96 s instead of
  1.07--1.18 s. First capture took 2.28 s instead of 1.12 s. Cache misses across
  changing feature counts/processes are not included in the warmed improvement.
  There is no demonstrated overall gain sufficient to deploy this prototype.
* **One LightGBM binary Dataset shared across seeds:** actual R1/R2 datasets in
  all three development years had identical binary SHA256 values across seeds
  0, 1, 4, 39 and 44. Full sampling is used (all train sizes below 200,000),
  matching the native full-sample path. Loading bins reduces an individual fit
  from roughly 2--3 s to about 1 s, excluding bin preparation. But resizing the
  worker pool from six workers to three and back produced 17--22 s batches,
  versus 9--14 s for the existing pipeline. Keeping six workers avoids that
  overhead, but the warmed R1 15-fit batch still took 9.89 s versus 9.05 s for
  the existing pipeline. Rejected as a speed optimization.
* **Parallel CPU binning, unchanged single-thread native training:** individual
  real 2025 datasets took about 2.2--2.4 s at one binning thread, 0.59--0.77 s at
  eight threads. Binary SHA256 values were identical at 1/2/4/8/16 threads for
  both roots. However the actual R2 three-year, five-seed batch took 9.399 s
  warmed at one thread, versus 8.445 s at eight threads (10.2% less elapsed
  time; 1.11x speed). GPU serialization is still a throughput limit. The cold
  one-thread batch was 14.717 s and must not be used as the warmed baseline.
  This local gain does not demonstrate a 1--2 hour overall completion time.
* **Reuse MLP base-column standardization:** full float64 inputs did not match
  exactly when columns were processed separately (maximum differences around
  1e-14). A follow-up also found one float32 input mismatch among 11,104,719
  values for R1/2025. Neither variant is adopted; prediction equivalence has not
  been established. Failure is intentional evidence in the archived scripts.

## Ordinary CUDA repeatability observed during diagnostics

The raw/binary control used the same training parameters and data. CPU raw and
binary predictions were identical. Ordinary CUDA raw-versus-raw repetition
itself differed by about 0.0112 in maximum per-event probability on the tested
real R1/2023 example. Thus the raw-versus-binary difference cannot be attributed
solely to serialization, nor can it establish prediction equivalence. One
overlapping, unlocked diagnostic GPU run also produced an anomalous 0.983
difference; it is not used as timing or equivalence evidence. Formal fits keep
their per-GPU serialization. These observations do not change audit tolerance,
model parameters, existing caches or results, and must not be described as
bitwise determinism or merely 3e-9 variation.

## Disposition

No new optimization has yet demonstrated the requested overall speed target.
In accordance with the user's instruction, formal experiments remain paused.
No LLM call, formal fit, manuscript change, or cache replacement is authorized
by this diagnostic record. Scripts are archived prototypes and require their
original dependency/source PYTHONPATH setup; none is a replacement formal
runner. The separate first-round LLM validity decision remains unresolved.
