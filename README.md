# limitup-acceptance-rules

Code, registered plans, run ledgers and audit scripts for

> Fengxin Li and Xiaofeng Zhang. *Calibrating Acceptance Rules for Language-Model Feature Search on Limit-Up Events.* Manuscript under review.

A language model proposes feature expressions for a forecaster of Chinese A-share limit-up events; four acceptance rules judge the same proposals; what each rule deploys is scored once on sealed 2026 data; a known-truth calibration with planted columns gives each rule's false-acceptance and detection rates.

## Layout

| Path | Content |
|---|---|
| `experiments/limitup_pilot/` | event construction, label contract, Alpha158 factors, the confirmability pilot (Section 4 of the paper) |
| `experiments/limitup_tick/` | reader, checks and fill simulation for the limit-price tape; buying-decision evaluation (Section 5) |
| `experiments/limitup_loop/` | the expression language, proposers, loop, acceptance rules, sealed evaluation, known-truth calibration, audits (Sections 6–7, appendices) |
| `engine/` | C++ program and Python driver that build the limit-price tape from order and trade ticks |
| `recap/metrics/` | shared decision metrics |
| `docs/limitup/*.md` | every registered plan, its results report, deviations and reviews, in the order they were written |
| `docs/limitup/data_audit/` | run ledgers, LLM request/response records, manifests, input hashes and audit outputs |
| `paper/tools/`, `paper/figures/` | the script that checks every manuscript number against the committed results, and the figure script with its data |
| `PROVENANCE.tsv` | for every file: SHA-256, its git blob id in the original (private) repository and the first commit that contains it |
| `EXCLUDED.tsv` | files of the original runs that are not published here, with the reason |

## Quick start on synthetic data

The raw vendor data cannot be redistributed (see below). `make_synth_raw.py` writes tables with the same schema and a planted signal, so the pipeline can be run end to end without them:

```bash
pip install -r requirements.txt
cd experiments/limitup_pilot
python make_synth_raw.py /tmp/synth_raw
python limitup_pilot.py --raw /tmp/synth_raw --out /tmp/synth_out --seeds 0,1 --no-alpha158
```

This takes under a minute. The synthetic data plant an effect of the first-seal time and of market mood on whether a board holds, and make next-day outcomes pure noise: the `seal_time` group should come out with a large positive z (around 10) and the hold-task comparisons near zero.

## Data

- Daily bars, limit prices and limit-up lists: [Tushare Pro](https://tushare.pro) (`experiments/exp0_timersi_ashare/scripts/download_tushare.py`, needs your own `TUSHARE_TOKEN`).
- Shenzhen order and trade ticks: Wind. The limit-price tape is produced from them by the C++ program in `engine/` (see `engine/README.md`), extracted from the first author's order-book code base and checked to regenerate the study's tapes byte for byte. The order-injection replay used for the 200-stock-day cross-check is part of a larger simulator and is not included; its sources and patches as reviewed during the study are kept under `docs/limitup/data_audit/`.

Neither source may be redistributed. Files of the original runs that contain vendor prices, volumes or tick-derived quantities are therefore not published; they are listed in `EXCLUDED.tsv`, and every committed input hash is kept, so a holder of the same data can check that a rebuild matches.

## Provenance and registration

The study was run in a private repository in which each plan was committed before its run. This repository is a selection of that history at one commit. `PROVENANCE.tsv` gives, for every file, the git blob id it has in the original repository (for unmodified files, `git hash-object <file>` reproduces it) and the first original commit that contains it, with its date. The full original history, including the excluded files, can be made available to the editors and reviewers on request.

`docs/limitup/data_audit/known_truth_002_start_20261117/` holds two files whose names differ only in case (`MANIFEST.json`, `manifest.json`), as in the original repository; check out on a case-sensitive file system to get both.

## License

Code: MIT (see `LICENSE`). Documents and ledgers: CC BY 4.0.
