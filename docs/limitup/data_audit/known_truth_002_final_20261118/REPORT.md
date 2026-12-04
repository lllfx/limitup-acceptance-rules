# Known-truth calibration — completed computation

Frozen fitting code: `c3c8526`. This report uses the original frozen summaries; no extra fit or selection.

Original postprocessing exit codes: `{'calibration_summary': {'exitcode': 0}, 'planted_summary': {'exitcode': 0}, 'audit_original': {'exitcode': 1}}`.

Separate planted-name compatibility audit exit code: **0**. Original audit output is retained.

The first attempt `known_truth_001` stopped on joblib temporary-storage ENOSPC. `known_truth_002` uses the shared disk through JOBLIB_TEMP_FOLDER; statistical parameters are unchanged.

## Single edits: R1

Gain below is the measured promotion-window average, not an oracle population effect.

| Group | n | Mean measured gain | F | naive | ttest | sign | hac | hac_bonf48 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| seed_null | 40 | +0.000134 | 0/40 (0.0%) | 32/40 (80.0%) | 2/40 (5.0%) | 9/40 (22.5%) | 1/40 (2.5%) | 0/40 (0.0%) |
| noise_null | 200 | -0.000061 | 0/200 (0.0%) | 58/200 (29.0%) | 0/200 (0.0%) | 13/200 (6.5%) | 0/200 (0.0%) | 0/200 (0.0%) |
| planted_05 | 30 | -0.000039 | 0/30 (0.0%) | 12/30 (40.0%) | 0/30 (0.0%) | 8/30 (26.7%) | 0/30 (0.0%) | 0/30 (0.0%) |
| planted_10 | 30 | +0.000437 | 0/30 (0.0%) | 30/30 (100.0%) | 16/30 (53.3%) | 18/30 (60.0%) | 16/30 (53.3%) | 2/30 (6.7%) |
| planted_15 | 30 | +0.001317 | 4/30 (13.3%) | 30/30 (100.0%) | 30/30 (100.0%) | 25/30 (83.3%) | 30/30 (100.0%) | 26/30 (86.7%) |
| planted_20 | 30 | +0.002785 | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) |
| planted_30 | 30 | +0.006193 | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) |

## Single edits: R2

Gain below is the measured promotion-window average, not an oracle population effect.

| Group | n | Mean measured gain | F | naive | ttest | sign | hac | hac_bonf48 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| seed_null | 40 | +0.000732 | 0/40 (0.0%) | 40/40 (100.0%) | 6/40 (15.0%) | 4/40 (10.0%) | 6/40 (15.0%) | 0/40 (0.0%) |
| noise_null | 200 | +0.000134 | 0/200 (0.0%) | 149/200 (74.5%) | 0/200 (0.0%) | 0/200 (0.0%) | 0/200 (0.0%) | 0/200 (0.0%) |
| planted_05 | 30 | +0.000187 | 0/30 (0.0%) | 25/30 (83.3%) | 0/30 (0.0%) | 1/30 (3.3%) | 0/30 (0.0%) | 0/30 (0.0%) |
| planted_10 | 30 | +0.000733 | 0/30 (0.0%) | 30/30 (100.0%) | 7/30 (23.3%) | 10/30 (33.3%) | 20/30 (66.7%) | 1/30 (3.3%) |
| planted_15 | 30 | +0.001534 | 0/30 (0.0%) | 30/30 (100.0%) | 29/30 (96.7%) | 24/30 (80.0%) | 30/30 (100.0%) | 19/30 (63.3%) |
| planted_20 | 30 | +0.003108 | 13/30 (43.3%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 29/30 (96.7%) |
| planted_30 | 30 | +0.006459 | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) |

## Full planted loops

| Cell | Rule | Runs moved | Mean moves | Mean signal columns | Mean noise columns | Measured gain |
|---|---|---:|---:|---:|---:|---:|
| R1/00 | F | 0/10 | 0.00 | 0.00 | 0.00 | +0.000000 |
| R1/00 | naive | 4/10 | 0.40 | 0.00 | 0.60 | +0.000010 |
| R1/00 | ttest | 0/10 | 0.00 | 0.00 | 0.00 | +0.000000 |
| R1/00 | sign | 2/10 | 0.20 | 0.00 | 0.20 | -0.000029 |
| R1/10 | F | 6/10 | 0.70 | 2.50 | 0.70 | +0.001446 |
| R1/10 | naive | 10/10 | 4.80 | 4.20 | 1.20 | +0.002168 |
| R1/10 | ttest | 10/10 | 3.00 | 3.90 | 1.00 | +0.002071 |
| R1/10 | sign | 10/10 | 3.50 | 3.70 | 1.20 | +0.001942 |
| R1/20 | F | 10/10 | 5.90 | 6.00 | 0.00 | +0.016552 |
| R1/20 | naive | 10/10 | 6.00 | 6.00 | 0.00 | +0.016552 |
| R1/20 | ttest | 10/10 | 6.00 | 6.00 | 0.00 | +0.016552 |
| R1/20 | sign | 10/10 | 6.00 | 6.00 | 0.00 | +0.016552 |
| R2/00 | F | 0/10 | 0.00 | 0.00 | 0.00 | +0.000000 |
| R2/00 | naive | 10/10 | 1.40 | 0.00 | 1.60 | +0.000210 |
| R2/00 | ttest | 0/10 | 0.00 | 0.00 | 0.00 | +0.000000 |
| R2/00 | sign | 0/10 | 0.00 | 0.00 | 0.00 | +0.000000 |
| R2/10 | F | 2/10 | 0.20 | 1.00 | 0.10 | +0.000767 |
| R2/10 | naive | 10/10 | 5.00 | 4.40 | 1.00 | +0.002890 |
| R2/10 | ttest | 10/10 | 3.10 | 4.20 | 0.80 | +0.002769 |
| R2/10 | sign | 10/10 | 2.90 | 4.30 | 1.00 | +0.002771 |
| R2/20 | F | 10/10 | 3.20 | 5.40 | 0.00 | +0.015376 |
| R2/20 | naive | 10/10 | 5.90 | 5.90 | 0.00 | +0.016607 |
| R2/20 | ttest | 10/10 | 5.90 | 5.90 | 0.00 | +0.016607 |
| R2/20 | sign | 10/10 | 5.90 | 5.90 | 0.00 | +0.016607 |

## Interpretation limits

The artificial feature strength is known; the fixed learner's population loss gain is not. An independent noise column can change feature subsampling and regularization. The nominal null rates are therefore not a proof of oracle zero-gain error control. Treat the claimed power upper bound for real factors as a preregistered expectation, not a theorem. No sealed-period data were used.
