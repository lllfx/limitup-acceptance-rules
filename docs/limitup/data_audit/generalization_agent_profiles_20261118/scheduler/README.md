# Scheduler and workload diagnosis (read-only)

All formal queues remained paused. No training, GPU work, API call, SIGCONT,
production edit, or statistical evaluation was performed by this agent.
`analyze.py` reconstructs ordered cache IDs from recorded feature expressions,
the frozen development table's schema/row count/date, and the model config.
It evaluates no feature expressions. Outputs: `workload.json` and
`last10min_all_cache.json`.

## 1. The actual unit of work

`run_loop.py` uses `years=(2023,2024,2025)` for *every valid proposal*, not only
the search winner. Five-seed backends therefore fit **15 models per proposal**;
logistic regression fits three. This matches the preregistered per-proposal
promotion-window comparison and cannot be removed as an execution optimization.
At 48 proposals/run, the maximum is 720 fits/run (144 for logit).

The four rules all reuse the same child/parent losses. Testing the selected head
and deployed heads reads cached results; it does not multiply the fit count by
four. Initial root work is 15 regular fits plus 80 retraining-noise fits per
non-logit setting/root, **95 once per cache**, not once per independent run.
All these roots/noise sets are now cached. Their repeated loading is not the
dominant training cost.

Recorded random proposals in each setting/root have zero repeated ordered
child-model IDs. Thus cache sharing currently saves root/noise fits and interrupted
prefix replay, but cannot save most new proposals. There is no evidence of a
cache-key problem or accidental refitting of completed recorded children here:
every recorded valid child has all three cached year losses.

## 2. Remaining workload, with explicit denominators

At the pause: 39/80 random runs complete, 80 LLM runs not completed. The first
LLM call's separate validity gate remains unresolved; this report authorizes no
continuation of it.

| Setting/root | Random recorded | Valid | Remaining valid estimate | Remaining random fit upper |
|---|---:|---:|---:|---:|
| LGBM R1 | 128/480 | 100 | 275.0 | 5,280 |
| LGBM R2 | 136/480 | 106 | 268.1 | 5,160 |
| MLP R1 | 112/480 | 87 | 285.9 | 5,520 |
| MLP R2 | 112/480 | 87 | 285.9 | 5,520 |
| HGB R1 | 288/480 | 187 | 124.7 | 2,880 |
| HGB R2 | 248/480 | 154 | 144.1 | 3,480 |
| Logit R1/R2 | 960/960 | 759 | 0 | 0 |

The estimate applies each setting/root's **own** observed valid fraction to its
remaining unrecorded proposals; it is not pooled across settings and is not a
confidence interval. It gives approximately **16,722 GPU + 4,031 HGB = 20,753
remaining random fits**. A conservative all-valid upper count is **21,480 GPU +
6,360 HGB = 27,840**. Some current-round fits already cached but not yet recorded
in the round-end ledger are included in these remaining counts, so they slightly
overstate remaining work.

The additional 80 LLM runs have a no-cache/all-valid upper count of **28,800 GPU
+ 14,400 HGB + 2,880 logit = 46,080 fits**. Root/noise fits add zero if the current
cache is retained. Actual LLM validity/cache reuse cannot be known in advance.

## 3. Observed production throughput, separate from microbenchmarks

Use the 600 seconds immediately before the formal pause at
2026-11-18 03:04:01.780438 UTC. Files written during this interval:

| Setting | New cached model-years | Completed fits (=years x seeds) |
|---|---:|---:|
| LGBM | 171 | 855 |
| MLP | 177 | 885 |
| HGB | 183 | 915 |
| Logit | 204 | 204 |

LGBM/MLP together completed **1,740 fits / 600 s = 2.90 fits/s**, with real
concurrent GPU contention, CPU preparation and run overhead already present.
The count includes current-round cached models not yet written into completed
proposal records. Looking only at recorded proposal IDs would count 1,605 fits
and give an overly slow 2.675 fits/s. Cache reads and prefix replay do not modify
mtime and are excluded. Existing unique keys within each root and sequential
same-root runs avoid concurrent overwrites. The window is bounded by the actual
pause time, excluding all later diagnostic benchmarks and stopped time.

The window includes the LGBM source migration/startup near its beginning; it is
not proof of perfectly steady warmed throughput. Growth in feature counts,
different validity rates, competition and per-run startup can change later rates.
There is no historical GPU-utilization trace, so actual GPU kernel utilization
must not be inferred from this file-count rate.

Applying this observed throughput:

* **Remaining random only:** estimated GPU tail about **96 minutes**; an all-valid
  work-count upper scenario at the same throughput is **123 minutes**. HGB's
  separate tail is about **44 minutes**, or 70 minutes in its all-valid scenario.
  The user's 1--2 hour target was specifically about remaining random controls;
  these data place that target within reach, but do not guarantee it. The earlier
  4--8 hour random estimate is not supported by this latest measured window.
* **Additional LLM GPU work only:** if 80--100% of returns are valid and require
  new fits, approximately **132--166 additional minutes** at the same GPU
  throughput. This validity bracket is a workload scenario, not a confidence
  interval; CPU/API time is additional and can overlap. First-call 7/8 does not
  establish later validity for all settings.
* **All remaining random plus all LLM:** roughly **228--262 minutes** of GPU tail
  under those scenarios if they consume the same pool. This must not be confused
  with the random-only target. More independent queues do not multiply GPU
  throughput when they contend for the same locked five cards.

## 4. Static device allocation limits

LGBM R1 maps seeds 0/2/4 to GPU0 and 1/3 to GPU1; R2 maps them to GPU2/GPU3.
MLP maps one of five seeds to each of GPUs0--4. For one valid child from each of
the four GPU setting/root queues (60 fits), the per-card fit counts are
**[15,12,15,12,6]**, before weighting different learner/year durations. This is
an inherent static imbalance, not something solved by opening more identical
lanes. GPU4 is available only to MLP under the current mapping.

Independent measurements from sibling agents: LGBM R1 159-column warm native
training mean across the three years is about 0.839 s per fit. MLP measured warm
lock occupancy is 0.80--0.84 s (2023) and 1.15--1.26 s (2025); the unmeasured
2024 is not a new measurement. Taking ~1.0 s MLP as an illustrative all-year
average and 0.839 s LGBM for both roots gives remaining-random per-card lock-work
estimates around **[63,52,62,51,29] minutes**. These are workload floors under
ideal preparation/no gaps, not wall-time predictions or strict physical bounds;
R2, growing features and real contention change the durations. Perfectly balancing
that same lock work across five cards gives ~51 minutes, versus a ~63 minute
static slow-card floor: roughly 20% potential from balancing in this illustrative
calculation, not an unbounded concurrency speedup.

Sibling LGBM isolated benchmark supports the imbalance: one 15-fit batch had
GPU0 locked busy 7.57/8.98 s (84%) and GPU1 5.02/8.98 s (56%). Cross-model real
contention can be worse. The MLP profiler found CPU launches are substantial
while holding its GPU slot; GPU lock occupancy is not synonymous with GPU kernels
running continuously.

## 5. Safe next optimizations to validate

1. **Use an idle-card task pool for MLP**, with one training task per card and
   reproducibility checks before deployment. It can exploit GPU4 and smooth
   cross-model load. The sibling MLP agent has initial cross-card equality tests,
   but the formal implementation is not yet changed or validated for full runs.
2. **Pipeline CPU preparation ahead of free GPU work**, bounded by memory and
   available CPU cores. Existing six LGBM preparers already overlap preparation
   with two training slots. More preparers alone have a GPU-bound ceiling.
3. **Keep fixed-size worker pools alive.** `joblib.Parallel` reuses loky workers
   at stable worker counts; constructing a Python Parallel wrapper for each
   proposal does not itself imply respawning all workers each time. Resizing
   6->3->6 caused a demonstrated startup penalty in a rejected prototype.
4. **Split remaining CPU HGB independent runs** if needed: the current two roots
   use at most 15 simultaneous year/seed tasks each (15 submitted, n_jobs16).
   There is CPU capacity beyond those ~30 workers, subject to contention with
   preprocessing. This may reduce the 44-minute CPU tail, but does not reduce
   the dominant ~96-minute GPU tail. No automatic restart is justified by this.
5. Add phase timers and lock-wait timers for the next *authorized* run. Preserve
   sample, years, seeds, learner settings and per-proposal acceptance comparisons.

No change or restart was made. The decision to resume remains with the root
agent/user after reviewing the other profiling results and the user's condition.
