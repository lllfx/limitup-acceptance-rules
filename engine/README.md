# Limit-price tape engine

The program that turns Shenzhen order and trade ticks into the *limit-price tape* used in Section 5 of the paper: one row for every event that touches the buy queue at the limit-up price (an order resting there, a trade at that price, a cancellation), with the remaining quantity of the order concerned, the total resting buy quantity at the limit and the best ask. The fill rule that reads the tape is in `../experiments/limitup_tick/limit_tape.py`; the tape format is documented in `../docs/limitup/LIMIT_TAPE_FORMAT_20261114.md`.

These files are extracted from the first author's private order-book code base (`lllfx/new_stock_c`, commit `a6b21c8fb64c64dbad02167e34d51267cb384552`, 2026-11-15), which produced the tapes of the study.

| File | Role | Relation to the source commit |
|---|---|---|
| `src/backtest_core/limit_tape_dump_main.cpp` | per stock-day exporter: replays orders and trades by exchange sequence number and writes `<code>.tape.csv.gz` and `<code>.day.csv` | identical (blob `9c5449aa`) |
| `src/backtest_core/bin_replay.h` | memory-mapped reader of the binary order, trade and snapshot files | **modified**: the include of a broker SDK header and the inline functions that map records to that SDK's structures were removed; `limit_tape_dump` uses neither |
| `tools/limit_tape_export.py` | batch driver: Wind parquet → binary files → `limit_tape_dump` → tape directory, with a manifest | identical (blob `48892cca`) |
| `tools/raw_csv_to_bin.py` | binary record layouts and the CSV → binary converter whose mapping the driver reuses | identical (blob `251aea7d`) |
| `tools/config.py` | data-path configuration read by `raw_csv_to_bin.py` | identical (blob `c0211e63`) |

The order-injection replay used for the cross-check on 200 stock-days (Section 5, *Validation*) is part of a larger simulator that also contains production trading code, and is not included.

## Check against the original tapes

Built from these files alone, `limit_tape_dump` regenerated, byte for byte, every `.tape.csv.gz` and `.day.csv` of one full day (2024-06-04, 15 stock-days) and of three stock-days on 2025-02-06 from the study's tape directories.

## Build and run

Requires a C++20 compiler, zlib, and Python 3 with `numpy` and `pyarrow`.

```bash
cmake -S . -B build && cmake --build build      # or: g++ -O3 -std=c++20 -Isrc -o build/limit_tape_dump src/backtest_core/limit_tape_dump_main.cpp -lz
cp back_test_config.example.json back_test_config.json   # edit the paths; raw_csv_to_bin.py reads it on import
python tools/limit_tape_export.py --year 2024 \
    --request tick_request.csv --ready tick_request_ready.csv \
    --parquet-root /path/to/wind_data_2024/parquet_data --tape-root /path/to/tape_2024
```

`--request` lists the stock-days and `--ready` carries their limit and previous-close prices; they are written by `../experiments/limitup_pilot/export_tick_request.py` and `../experiments/limitup_pilot/backfill_tick_request_volume.py` from the Tushare daily files. The input parquet files (`逐笔委托`, `逐笔成交`, `行情` per day) are Wind data and are not distributed.
