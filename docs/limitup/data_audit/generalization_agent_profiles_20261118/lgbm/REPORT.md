# LightGBM elapsed-time localization (diagnostic only)

Formal experiment processes remain paused. No formal queue, model selection,
LLM call or production edit was performed. The only GPU benchmark used physical
GPUs 0 and 1, isolated diagnostic locks, and the unchanged R1 model on the frozen
development table. It wrote no formal cache. GPU work has finished.

## Main finding

The work unit is not one fit. Every valid proposal is trained in 2023, 2024 and
2025 with five seeds: **15 native fits per proposal**, up to 120 per round and
720 per six-round run. The frozen plan intentionally checks every proposal on
the promotion window; fitting only a search winner there would change the
experiment and is not an execution optimization.

Four finished LightGBM random runs had 35, 39, 34 and 40 valid proposals, or
525, 585, 510 and 600 native fits. Their observed seconds are historical wall
times under different execution versions and contention and are not clean
benchmarks.

## Instrumented representative three-year batch

R1 with 158 base columns plus `rank(fd_amount / float_mv)`, training rows
43,575 / 52,322 / 69,841, test rows 8,764 / 17,503 / 15,272.
Six CPU preparation workers; fixed seed-to-GPU parity; no competing MLP fit.

| Mean per fit (seconds) | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| CPU Dataset.construct | 1.3641 | 1.5121 | 2.0668 |
| GPU slot wait | 0.5562 | 0.7699 | 0.2054 |
| Native training while slot held | 0.8196 | 0.8309 | 0.8678 |
| Prediction | 0.0806 | 0.1577 | 0.1398 |
| Other fit overhead | 0.0173 | 0.0111 | 0.0130 |

The warmed 15-fit batch took **8.9800 seconds**, versus 12.6636 seconds cold.
Sum across workers: CPU construction 24.7153 s, lock wait 7.6574 s,
native training 12.5913 s, prediction 1.8901 s, other 0.2071 s.
These cumulative concurrent intervals must not be added as wall-clock phases.

Initial table/Bench load cost 1.1278 s, expression/matrix formation 0.3344 s,
and three-year slicing/memfd sharing 0.2298 s. The latter two precede this batch
but are not the dominant time. This test did not evaluate gains or select a
model.

## Fixed affinity limits throughput

Seeds 0/2/4 map to GPU 0; seeds 1/3 map to GPU 1. Consequently each three-year
batch schedules 9 fits to GPU 0 and 6 to GPU 1. Native-slot busy times were
7.5692 s and 5.0221 s: **84.3% and 55.9% of the 8.9800 s batch**, respectively.
The exact measured percentages are R1 only; R2 has the same static 9:6
imbalance on physical GPUs 2/3, with different feature width.

Even making all CPU preparation/dispatch free cannot beat the fixed-affinity
critical-path lower bound of 7.5692 s: at most **1.19x** this warmed batch.
Perfectly balanced two-card training would have an ideal lower bound of
12.5913 / 2 = 6.2956 s, at most **1.43x**, before copies/preparation/dispatch.
This explains why an isolated CPU-binning 3--4x improvement produced only about
10% lower elapsed time in the earlier full-batch test.

The formal MLP workers also acquire these same physical GPU locks. They can
increase LightGBM's waiting beyond this isolated benchmark. Thus launching more
independent root runs without changing global resource scheduling cannot create
more GPU capacity and may increase waits. The light-loaded GPU 1/3 and GPU 4
are the plausible resource-balancing opportunity, rather than CPU binning alone.
Any migration requires separate numerical and cache-safety validation.

## Cache and extra-fit accounting

Read-only replay of existing proposal identities found:

* R1: 300 distinct recorded proposal model-years; all 300 cached.
* R2: 318 distinct recorded proposal model-years; all 318 cached.
* Combined: 206 valid proposals = 618 model-years = 3,090 native fits represented.
* Recorded proposal models duplicated across these independent random runs: 0.
* Deployment-head checks requiring a model not already in proposal/root caches: 0.
* Root noise: 18 model-years = 90 native fits per root, already cached for reuse.

Thus caches are functioning for root/noise, parents, and rule-head comparisons.
They cannot eliminate distinct randomly proposed models. Repeated head tests
do not secretly multiply training cost.

## Runtime implication

Using the scheduler agent's separate remaining-work estimate of 8,147 random
LightGBM fits, the measured mean native time (0.8394 s) implies about 114 native
GPU-minutes. Four perfectly balanced dedicated cards would need at least 28.5
minutes; fixed 3:2 affinity raises the balanced-root lower bound to roughly
34.2 minutes. This excludes MLP competition, preparation, expression evaluation,
cache IO and future numerical variation and **is not a promised completion ETA**.

Adding the 20 not-yet-started LLM LightGBM runs increases work substantially.
The 1--2 hour question must distinguish random-only remaining work from the full
LLM-plus-random experiment. This diagnostic cannot justify a full-experiment
1--2 hour guarantee, nor a formal restart by itself.

Files: `profile_batch.py`, `profile_batch.json`, `count_ledger_work.py`,
`ledger_work.json`. Production source and frozen outputs remain unchanged.
