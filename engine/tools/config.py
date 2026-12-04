#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_FILE = REPO_ROOT / "back_test_config.json"
_PATH_ENV = {
    "raw_root": "STOCK_BT_RAW_ROOT",
    "synth_root": "STOCK_BT_SYNTH_ROOT",
    "parquet_root": "STOCK_BT_PARQUET_ROOT",
    "bin_root": "STOCK_BT_BIN_ROOT",
    "preflight_cache_root": "STOCK_BT_PREFLIGHT_CACHE_ROOT",
}


def _config_file() -> Path:
    if "STOCK_BT_CONFIG_FILE" not in os.environ:
        return DEFAULT_CONFIG_FILE
    value = os.environ["STOCK_BT_CONFIG_FILE"].strip()
    if not value:
        raise RuntimeError("STOCK_BT_CONFIG_FILE must be a non-empty path")
    return Path(value)


def load_backtest_config() -> dict[str, str]:
    path = _config_file()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"backtest config file not found: {path}") from exc
    except OSError as exc:
        raise RuntimeError(f"cannot read backtest config file {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"invalid JSON in backtest config {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise RuntimeError(f"backtest config root must be an object: {path}")

    result: dict[str, str] = {}
    for key in _PATH_ENV:
        if key not in data:
            raise RuntimeError(f"missing required field {key!r} in backtest config: {path}")
        value = data[key]
        if not isinstance(value, str) or not value.strip():
            raise RuntimeError(f"backtest config field {key!r} must be a non-empty string")
        result[key] = value.strip()
    return result


def _get_path(key: str) -> Path:
    env_name = _PATH_ENV[key]
    if env_name in os.environ:
        value = os.environ[env_name].strip()
        if not value:
            raise RuntimeError(f"{env_name} must be a non-empty path")
        return Path(value)
    return Path(load_backtest_config()[key])


def get_bt_raw_root() -> Path:
    return _get_path("raw_root")


def get_bt_synth_root() -> Path:
    return _get_path("synth_root")


def get_bt_parquet_root() -> Path:
    return _get_path("parquet_root")


def get_bt_bin_root() -> Path:
    return _get_path("bin_root")


def get_bt_preflight_cache_root() -> Path:
    return _get_path("preflight_cache_root")


def get_bt_bad_trade_id_dates() -> set[str]:
    path = _config_file()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"backtest config file not found: {path}") from exc
    except OSError as exc:
        raise RuntimeError(f"cannot read backtest config file {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"invalid JSON in backtest config {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise RuntimeError(f"backtest config root must be an object: {path}")
    values = data.get("bad_trade_id_dates", [])
    if not isinstance(values, list):
        raise RuntimeError("backtest config field 'bad_trade_id_dates' must be an array")
    dates: set[str] = set()
    for value in values:
        if not isinstance(value, str) or len(value) != 8 or not value.isdigit():
            raise RuntimeError(
                "backtest config field 'bad_trade_id_dates' must contain YYYYMMDD strings"
            )
        dates.add(value)
    return dates


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resolve backtest data paths")
    parser.add_argument("--get", choices=tuple(_PATH_ENV), required=True)
    args = parser.parse_args(argv)
    try:
        print(_get_path(args.get))
    except RuntimeError as exc:
        print(f"config error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
