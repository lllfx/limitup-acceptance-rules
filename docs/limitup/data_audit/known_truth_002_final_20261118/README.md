# Known-truth calibration: completed results and A1

Computation and the original summaries finished on 2026-11-18 at 02:17 Asia/Shanghai. Supplement A1 finished at 02:17:20. All 60 planned loops, 2,880 proposals, and 390 single edits per root completed. The registered experiment, acceptance rules and manuscript were not changed.

## Verification scope

The original frozen auditor exited 1 because it does not recognize planted `zn_` columns; its complete traceback is retained in `audit_original.md`. The separate compatibility wrapper enables the planted vocabulary without changing the underlying replay/statistical audit: all 60 ledgers replayed, 2,880 proposal statistics were recomputed from cached losses, and **0 failed checks** were reported. This verifies cached-loss statistics and ledger consistency; it is not a new full model-refitting audit or an independent audit of every single-edit fit.

The final archive also checks every single-edit acceptance count and mean against its saved rows, all loop deployed-head counts and means against the 60 summaries, and A1's against-root rates against the original seed-null summary. All match. All 44 output prefixes captured at the scheduling transfer remained unchanged. Source hashes and paths are in `provenance.json`; large loss arrays and raw data remain on the experiment disk.

## Primary observed contrasts

Across the 400 single noise-column edits, the main rule and ordinary t-test each accepted 0; the naive rule accepted 207. Across the 20 all-noise loops, the main rule and t-test each advanced 0 times, while the naive rule advanced in 14 runs.

For single planted edits, acceptance counts out of 30 are:

| Root/strength | Main | t-test |
|---|---:|---:|
| R1/0.10 | 0 | 16 |
| R1/0.15 | 4 | 30 |
| R1/0.20 | 30 | 30 |
| R1/0.30 | 30 | 30 |
| R2/0.10 | 0 | 7 |
| R2/0.15 | 0 | 29 |
| R2/0.20 | 13 | 30 |
| R2/0.30 | 30 | 30 |

With strength 0.10 in the full loops, the main rule advanced in 6/10 R1 and 2/10 R2 runs, compared with 10/10 for the t-test in both. At strength 0.20 every rule advanced in 10/10 runs in both roots. Accepted weak-signal feature bundles can contain noise columns: the main rule's final heads contained noise in 5 R1/0.10 runs and 1 R2/0.10 run. Bundle acceptance does not prove that every included column contributes positively.

## Descriptive A1

A1 was registered at `045ecc3` after the interim snapshot and before final results. It ran once on existing caches with execution guards that forbid cache-miss fitting and job dispatch. Its stdout, execution provenance and stderr status are preserved separately.

| Root | Directed pairs | Main | Naive | t-test | Sign |
|---|---:|---:|---:|---:|---:|
| R1 | 1,640 | 0.00% | 50.00% | 7.38% | 40.18% |
| R2 | 1,640 | 0.00% | 50.00% | 4.88% | 38.29% |

All pairs share 41 seed sets per root and are dependent. No independent-sample inference is based on 1,640. Directional symmetry yields the naive rule's 50% rate on these data; it does not by itself prove any other rule's calibration. The original against-root seed-null rates remain unchanged. The t-test's zero accepts among the noise-column edits does not imply zero accepts among seed-pair nulls, where its rates are 7.38% and 4.88%.

## Interpretation limits

The measured operational comparisons show the main rule's sensitivity cost and provide extra seed-null contrasts; they do not prove universal dominance of either rule. An independent noise column may alter feature subsampling or regularization. Known injected strength does not fix a learner population loss gain; shared-root comparisons are conditional on that root fit. These results use development data only and make no new selections on the sealed period. The manuscript is left unchanged for review.
