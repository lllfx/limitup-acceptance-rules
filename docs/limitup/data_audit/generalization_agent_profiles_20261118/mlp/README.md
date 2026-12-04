# MLP end-to-end bottleneck diagnosis, 2026-11-18

No formal run was resumed, no proposal was evaluated, and no model parameter,
seed, epoch count, precision, cache or manuscript was changed. Diagnostic fits
used only the development frozen table's existing R1/R2 root matrices, physical
GPU 4 for profiling and GPUs 1/4 for the cross-card comparison. GPUs 5--7 were
not used. Diagnostic locks were separate from paused formal locks.

Source: `/tmp/recap_generalization_pipeline_326e240/experiments/limitup_loop`.
Python: `/root/mambaforge/envs/mamba_qlib_26/bin/python`, PyTorch 2.1.1+cu118.
Model: the unchanged registered 64/32 MLP, 20 epochs, batch 512, Adam,
float32, deterministic algorithms and batch CUDA graphs.

## Measured timing

Actual R2 root inputs, one otherwise idle allowed GPU:

| Component | 2023 | 2025 |
| --- | ---: | ---: |
| Training rows × columns | 43,575 × 177 | 69,841 × 177 |
| Test rows | 8,764 | 15,272 |
| SGD steps per fit | 1,720 | 2,740 |
| Training-only standardization, once/year for all five seeds | 0.451 s | 0.721 s |
| memfd sharing, once/year for all five seeds | 0.046 s | 0.080 s |
| Matrix construction, once/model | 0.188 s | 0.162 s |
| Row slicing | 0.017 s | 0.017 s |
| Warm single-seed fit | 0.838 / 0.804 s | 1.258 / 1.194 / 1.147 s |

The first 2023 fit took 1.962 s. The subsequent 2025 first fit was already
CUDA-initialized. A separate process's first fit on GPU 1 took 2.176 s, while
later warm fits took 0.79--1.22 s. Cold initialization is a roughly second-scale
startup cost, not a several-second cost repeated for every seed fit.

`Bench` construction (table read/indexing) took 1.06--1.13 s in this diagnostic;
formal runs construct the bench once, not once per candidate. Five identical
seed fits share the year's standardized inputs in the current dispatcher.

## What the GPU fit actually spends time doing

PyTorch profiler on R2/2025, one root fit, produced:

| Measurement | Value |
| --- | ---: |
| SGD steps | 2,740 |
| Batch CUDA graph replay calls | 2,734 |
| CUDA events (mostly graph node kernels) | 567,708 |
| Union of CUDA event intervals | 0.849 s |
| CUDA event execution span | 1.377 s |
| Busy fraction **within this profiled execution window** | 61.7% |
| CPU self time | 1.115 s |
| CPU `cudaGraphLaunch` self time | 0.753 s (67.5% of CPU self time) |
| CPU graph instantiation | 0.0015 s total for two graphs |
| CUDA host-to-device copies | 0.0055 s (<1% of CUDA time) |

This 61.7% is **not** an all-day or full-experiment utilization measurement.
The profiler modifies execution timing; it is evidence of the operation mix,
not a replacement for the unprofiled 1.15--1.26 s timing. The JSON field
`profiled_seconds=26.137` includes expensive profiler collection/postprocessing
of more than half a million events, and must not be quoted as model fit time.
CPU and GPU totals overlap and must not be added together.

The main cost is thousands of small SGD updates and hundreds of CUDA kernels
per update. The largest kernel groups are 1--2 microsecond pointwise kernels
from optimizer/loss/backprop operations. Matrix multiplication accounts for
roughly one fifth of device time, while host-to-device transfer is negligible.
GPU graph construction itself is not the large cost; replay dispatch and the
large number of graph nodes are. A small parameter count therefore does not
imply little total work.

Even perfect removal of host gaps while retaining this kernel sequence has
only a roughly 1.4--1.6x single-fit upper bound suggested by the profiled
window. It cannot explain or promise a 4--8x overall speedup. Warm full-epoch
graph reuse's previously observed roughly 10% gain is consistent with this
device work floor, and its capture misses still cost more.

## Workload multiplier and contention

`run_loop.py` evaluates **all three years for every valid candidate**, with
five seeds per year: 15 fits per candidate. The four acceptance rules reuse
those cached losses; they do not each fit a separate model. A run with 39 valid
candidates therefore needs up to 585 candidate fits, plus shared root/noise
setup on its first use. Root retraining-noise setup is nine five-seed groups
on two years (90 fits) on first cache population, not 90 new fits every run.

For reference, preserved completed MLP random runs contain:

| Root/run | Valid candidates | Recorded elapsed |
| --- | ---: | ---: |
| R1/0 | 35 | 771 s |
| R1/1 | 39 | 841 s |
| R2/0 | 34 | 695 s |
| R2/1 | 40 | 869 s |

These recorded times span previous execution migrations and contention, so
they are historical context, not a clean controlled speed comparison.

Formal MLP workers use seed%5 affinity, and both roots contend with each other
on the same five GPUs. LightGBM also uses GPUs 0--3; it shares the same formal
per-GPU serialization locks. Hence current formal fit elapsed times include
waiting for another model's training. These historical logs did not instrument
lock wait time, so a numerical percentage for past contention cannot be
recovered honestly from this single-card test. Adding processes does not
remove that serialized workload.

The diagnostic used an uncontested lock, so its fit timings approximate
single-fit service time rather than formal queue latency. Joblib workers can
touch multiple GPUs as tasks rotate, producing extra CUDA contexts, but the
cold/warm measurement bounds startup at second scale per first device touch;
it is not evidence for a dominant repeated per-fit context cost. Duplicated
`torch.manual_seed` plus explicit `manual_seed_all` costs about 10.5 microseconds
per fit in the two-visible-card microbenchmark (1,000 repetitions), negligible
beside a second of training. This test does not measure five-card startup.

## Cross-card check and safe next candidate

Same-input, same-seed predictions on physical GPU 1 versus 4 were bitwise
identical for these four existing root fits:

| Root/year/seed | Maximum difference |
| --- | ---: |
| R1/2023/0 | 0 |
| R1/2025/4 | 0 |
| R2/2023/3 | 0 |
| R2/2025/3 | 0 |

This supports **further testing**, not blanket proof, of replacing fixed
seed-device affinity with a common free-GPU pool on the same hardware. Such a
pool could fill otherwise idle GPU 4 while the fixed 0--3 queues wait behind
LightGBM, preserving the registered parameter/seed streams. No dispatcher was
changed and no such pool was deployed. A controlled mixed-workload benchmark
and broader numerical checks are still required before formal restart.

Permanent per-card workers might reduce repeated context/graph initialization,
but no large gain is demonstrated by these measurements. Fused optimizer
kernels or batched-seed neural models offer a more substantial device-work
reduction; they can change floating-point arithmetic and would require an
explicit implementation revision and fresh equivalence/learning checks.

## Can the full experiment finish in 1--2 hours?

This single-fit diagnosis cannot promise that. The scheduler's independent
remaining-work count, per-GPU lock service demand, cache hits, and the paused
LLM validity gate must all be included. Approximately 8,576 remaining random
MLP fits alone represent roughly 2.4 GPU-hours at a one-second average service
time, before cache/host costs; this is about 29 minutes with perfect exclusive
use of all five cards, and longer when sharing four cards with LightGBM.
The estimated 11,520--14,400 not-yet-started LLM MLP fits add 3.2--4.0 GPU-hours.
Those counts are the scheduler agent's estimated work, not measured future
durations, and LightGBM adds its own demand. Therefore single-fit tuning alone
does not establish the requested end-to-end deadline.

Files here include the two diagnostic scripts, raw timing/operation tables and
cross-card results. No further training is running from this task.
