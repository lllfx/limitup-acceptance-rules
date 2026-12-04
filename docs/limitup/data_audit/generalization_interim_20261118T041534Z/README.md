# Intermediate random-only results and LightGBM anomaly

Snapshot: 2026-11-18 04:15:34 UTC / 12:15:34 Asia/Shanghai. Exactly 51
completed random runs were selected before reading their immutable summaries
and ledgers. Incomplete runs and the paused LLM call were excluded. Summary
proposal/valid counts agreed with these ledgers; this is a count check, not an
independent audit, refit, final result, or transfer evaluation.

## Completed-run deployment heads

Entries count runs whose final deployment head contains an edit, divided by
completed runs in that cell. The four rules have separate deployment paths;
their counts need not be nested, even when per-proposal tests are nested.

| Task/model | Root | Complete | Main F | Naive | t test | Sign |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Hold/logistic | R1 | 10/10 | 7/10 | 10/10 | 4/10 | 7/10 |
| Hold/logistic | R2 | 10/10 | 4/10 | 9/10 | 6/10 | 6/10 |
| Seal/HGB | R1 | 8/10 | 5/8 | 8/8 | 5/8 | 3/8 |
| Seal/HGB | R2 | 7/10 | 0/7 | 6/7 | 3/7 | 2/7 |
| Hold/MLP | R1 | 4/10 | 0/4 | 4/4 | 0/4 | 4/4 |
| Hold/MLP | R2 | 4/10 | 0/4 | 4/4 | 1/4 | 3/4 |
| Hold/LightGBM | R1 | 4/10 | pending investigation | pending | pending | pending |
| Hold/LightGBM | R2 | 4/10 | pending investigation | pending | pending | pending |

The numeric LightGBM ledger values remain in the unmodified JSON snapshot for
provenance; they are withheld here as experimental conclusions because of the
anomaly below. Promotion results are used in acceptance, so gains there are not
independent generalization evidence. No LLM-versus-random claim is possible.

## LightGBM anomaly and response

The completed LightGBM runs share root-noise sigma0 values of **0.638599 (R1)**
and **0.429180 (R2)**. R1's naive/t-test deployed heads show approximately 0.30
promotion gains over the cached root. These magnitudes prompted direct,
read-only inspection of the root and noise caches.

For R1, the cached mean log losses over seed groups and promotion years range
from approximately 0.488 to 2.307. Its baseline root is about 0.816 in 2024
and 0.779 in 2025, while several other groups are near 0.521 and 0.488.
R2 also has large outlying noise groups (maximum mean about 2.270). No
nonfinite loss values were found. MLP's corresponding groups are much more
stable. This establishes a serious numerical/model/cache anomaly to investigate;
it does **not** yet identify the root cause as an upstream CUDA bug, cache
corruption, or a particular execution version. Earlier ordinary CUDA
repeatability warnings remain relevant, but are not proof of this cause.

At 04:16:23 UTC, only the two active LightGBM groups were paused by SIGSTOP:

* `hold_lgbm/loop_R2_random_4`, PID 2902642;
* `hold_lgbm/loop_R1_random_4`, PID 2902702.

Their original results/caches are preserved. The existing controller and
MLP/HGB runs continue; logistic random runs are already complete. The LLM
validity gate remains paused. No thresholds, inputs, seeds, model parameters,
or manuscript were changed; no refits were launched for this inspection.

The observer now labels progress `running_with_lgbm_paused` and suppresses
LightGBM ETA while it is stopped. The first stop retained native GPU locks, so the original in-flight batches
were briefly continued until the locks were released and then stopped again.
The pause record contains these probes; a follow-up confirmed no LightGBM
GPU lock remains held. MLP can continue using those cards. GPUs 5--7 remain excluded. The prior
overall ETA no longer describes all random queues under this partial pause.

Scripts and raw snapshots are included for reproducibility. Per-event loss
arrays remain in their original cache, not in git. The paper remains unchanged.
