# Known-truth calibration: interim snapshot

Snapshot UTC: 2026-11-17 17:22:05 (Asia/Shanghai: 2026-11-18 01:22:05).

This archives the exact partial results shared with the user, not a later checkpoint. The fitting code is frozen at `c3c8526`; the input hash is recorded in `provenance.json`. There are 36/60 completed loops (IDs 0–5 in every cell), 334/390 R1 single-edit records and 289/390 R2 records. Results remain preliminary until all planned jobs and the final audits finish.

- `INTERIM_20261117T172205Z.md`: readable counts and interpretation limits.
- `INTERIM_20261117T172205Z.json`: machine-readable counts, measured gains and noise/signal composition of deployed heads.
- `provenance.json`: source hashes, exact lengths of the two single-edit prefixes, and hashes of the 36 completed ledgers and summaries. Later appends to single-edit files do not change the archived checkpoint.

Before archiving, each displayed count and mean was recomputed from the corresponding saved records and compared exactly with the snapshot JSON. This is an aggregation check, not the final independent audit of model fits and statistics. No model was fitted, no language model was called, and no sealed-period data were read.

`F` means the frozen main rule: one-sided lower bound greater than `0.0005 + 2*sigma0`. Other rules retain their frozen definitions. Loop counts refer to a nonempty final deployed feature list; a head containing any signal or noise column is counted once for that category. Single-edit counts include only the listed flushed prefix; incomplete strength groups are not final detection rates.

At this checkpoint, no all-noise run advanced under the main rule; all completed strength-0.20 runs advanced under every rule. At strength 0.10, the main rule advanced in 4/6 R1 and 2/6 R2 runs; three and one of those deployed heads respectively also contained noise columns. The main rule therefore does not establish column-wise noise exclusion. The operational noise and seed nulls do not provide a universal oracle of zero learner population gain. None of these intermediate observations changes the registered experiment or its execution.
