# LightGBM time localization

Completed; **no formal experiments resumed**, no production edits, no LLM
calls. Representative diagnostics used only physical GPUs 0/1 and finished.

| R1 real-data diagnostic | Measurement |
|---|---:|
| One proposal | 3 years × 5 seeds = 15 fits |
| 15-fit cold batch | 12.664 s |
| 15-fit warmed batch | 8.980 s |
| Warm CPU construction, sum over workers | 24.715 s |
| Warm GPU-lock waiting, sum over workers | 7.657 s |
| Warm native training, sum over workers | 12.591 s |
| Warm prediction, sum over workers | 1.890 s |
| Other fit overhead, sum over workers | 0.207 s |
| GPU 0 / 1 native-slot busy time | 7.569 / 5.022 s |
| GPU 0 / 1 share of batch elapsed | 84.3% / 55.9% |
| Matrix / RAM sharing before dispatch | 0.334 / 0.230 s |

**Worker sums run concurrently and must not be added as wall-clock phases.**
Average native training per fit: 2023 0.8196 s, 2024 0.8309 s, 2025 0.8678 s.
CPU construction averages: 1.3641 / 1.5121 / 2.0668 s, respectively.

Fixed seed parity assigns 9 of 15 fits to GPU 0 and 6 to GPU 1; R2 has the same
structural imbalance on GPUs 2/3. At unchanged affinity, even free CPU
preparation cannot beat 7.569 s: **at most 1.19x** this warmed batch.
Perfect two-card balance gives an optimistic floor of 12.591/2 = 6.296 s:
**at most 1.43x**, before preparation/copies/dispatch. This explains why parallel
binning has large isolated speedup but only about 10% batch improvement.
Formal MLP jobs share the GPU locks and can add further waiting. Global
balancing is the resource opportunity; extra workers alone add no GPU capacity.

Read-only current-cache accounting:

* 206 recorded valid proposals = 618 model-years = 3,090 underlying fits.
* All 618 model-year loss files exist (R1 300, R2 318).
* Distinct proposal models reused across these independent random runs: 0.
* Deployment-head tests needing extra uncached model fits: 0.
* Root noise: 90 fits per root, already cached and reused.

Actual completed runs had 34--40 valid proposals, or 510--600 fits each.
Each valid proposal's promotion fits are required by the frozen plan; evaluating
promotion only for a search winner would change the experiment.

These data do not establish a full-experiment 1--2 hour ETA. Formal restart
remains a separate decision. Full detail: `REPORT.md`; raw clocks:
`profile_batch.json`; cache accounting: `ledger_work.json`; scripts are retained.
