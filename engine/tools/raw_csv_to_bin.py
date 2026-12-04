#!/usr/bin/env python3
"""Pack raw Wind CSV trees into the repo's packed replay bin layout.

Input layout:
  <input-root>/<trading-day>/<code>/{逐笔委托.csv,逐笔成交.csv,行情.csv}

Output layout:
  <output-root>/<trading-day>/<code>/{orders.bin,deals.bin,snapshots.bin}

This intentionally writes only the three bin files. No meta files are emitted.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable

import numpy as np
from config import get_bt_bin_root, get_bt_raw_root, get_bt_synth_root

# 数据根均可经 env 覆盖。须与 backtest_batch.py / run_inline_backtest.sh
# 同名 env 取同值,否则写出的 bin 与 exchange_sim 读取的 --data-root 会分叉。
RAW_ROOT = get_bt_raw_root()
BIN_ROOT = get_bt_bin_root()
# Orders/deals are sourced from here when available (UTF-8 CSVs carrying a leading
# synthetic_recv_mono_ns column produced by synth_recv_mono_ns); snapshots stay on RAW_ROOT.
SYNTH_ROOT = get_bt_synth_root()


ORDER_DTYPE = np.dtype(
    [
        ("BizIndex", "<i8"),
        ("Channel", "<i8"),
        ("DBOrderID", "<i8"),
        ("LastPrice", "<i8"),
        ("OrderID", "<i8"),
        ("OrderTime", "<i8"),
        ("OrderType", "<i8"),
        ("Price", "<i8"),
        ("SecuCode", "<i8"),
        ("TradingDay", "<i8"),
        ("Volume", "<f8"),
        ("SyntheticRecvMonoNs", "<i8"),
    ],
    align=False,
)
assert ORDER_DTYPE.itemsize == 96

DEAL_DTYPE = np.dtype(
    [
        ("BizIndex", "<i4"),
        ("BuyID", "<i4"),
        ("Channel", "<i4"),
        ("DealID", "<i4"),
        ("DealTime", "<i4"),
        ("Price", "<i4"),
        ("SecuCode", "<i4"),
        ("SellID", "<i4"),
        ("Side", "<i1"),
        ("TradingDay", "<i4"),
        ("Volume", "<f4"),
        ("SyntheticRecvMonoNs", "<i8"),
    ],
    align=False,
)
assert DEAL_DTYPE.itemsize == 49

SNAP_DTYPE = np.dtype(
    [
        ("AskOrder1", "<f4"),
        ("AskOrder10", "<f4"),
        ("AskOrder2", "<f4"),
        ("AskOrder3", "<f4"),
        ("AskOrder4", "<f4"),
        ("AskOrder5", "<f4"),
        ("AskOrder6", "<f4"),
        ("AskOrder7", "<f4"),
        ("AskOrder8", "<f4"),
        ("AskOrder9", "<f4"),
        ("AskPrice1", "<i4"),
        ("AskPrice10", "<i4"),
        ("AskPrice2", "<i4"),
        ("AskPrice3", "<i4"),
        ("AskPrice4", "<i4"),
        ("AskPrice5", "<i4"),
        ("AskPrice6", "<i4"),
        ("AskPrice7", "<i4"),
        ("AskPrice8", "<i4"),
        ("AskPrice9", "<i4"),
        ("AskVolume1", "<f4"),
        ("AskVolume10", "<f4"),
        ("AskVolume2", "<f4"),
        ("AskVolume3", "<f4"),
        ("AskVolume4", "<f4"),
        ("AskVolume5", "<f4"),
        ("AskVolume6", "<f4"),
        ("AskVolume7", "<f4"),
        ("AskVolume8", "<f4"),
        ("AskVolume9", "<f4"),
        ("BidOrder1", "<f4"),
        ("BidOrder10", "<f4"),
        ("BidOrder2", "<f4"),
        ("BidOrder3", "<f4"),
        ("BidOrder4", "<f4"),
        ("BidOrder5", "<f4"),
        ("BidOrder6", "<f4"),
        ("BidOrder7", "<f4"),
        ("BidOrder8", "<f4"),
        ("BidOrder9", "<f4"),
        ("BidPrice1", "<i4"),
        ("BidPrice10", "<i4"),
        ("BidPrice2", "<i4"),
        ("BidPrice3", "<i4"),
        ("BidPrice4", "<i4"),
        ("BidPrice5", "<i4"),
        ("BidPrice6", "<i4"),
        ("BidPrice7", "<i4"),
        ("BidPrice8", "<i4"),
        ("BidPrice9", "<i4"),
        ("BidVolume1", "<f4"),
        ("BidVolume10", "<f4"),
        ("BidVolume2", "<f4"),
        ("BidVolume3", "<f4"),
        ("BidVolume4", "<f4"),
        ("BidVolume5", "<f4"),
        ("BidVolume6", "<f4"),
        ("BidVolume7", "<f4"),
        ("BidVolume8", "<f4"),
        ("BidVolume9", "<f4"),
        ("DealNum", "<f4"),
        ("Price", "<i4"),
        ("SecuCode", "<i4"),
        ("TickTime", "<i4"),
        ("TickTimeDiff", "<i4"),
        ("TotalAskVolume", "<f8"),
        ("TotalBidVolume", "<f8"),
        ("TotalDealNum", "<f8"),
        ("TotalTurnover", "<f8"),
        ("TotalVolume", "<f8"),
        ("TradingDay", "<i4"),
        ("Turnover", "<f4"),
        ("Volume", "<f4"),
        ("WeightAskPrice", "<f4"),
        ("WeightBidPrice", "<f4"),
    ],
    align=False,
)
assert SNAP_DTYPE.itemsize == 320


DEFAULT_CHANNEL_SZ = 2014
DEFAULT_CHANNEL_SH = 1014
DEFAULT_BIZ_INDEX = -9
DEFAULT_DB_ORDER_ID = -9
DEFAULT_LAST_PRICE = 0
SNAPSHOT_START_TIME = 91500000
LEGACY_FORMAT_VERSION = "strong_order_v1"
FORMAT_VERSION = "strong_order_v3"
TIMESTAMP_POLICY_NONE = "none"
TIMESTAMP_POLICY_SYNTH = "synthetic_recv_mono_ns"
SORT_KEY_EXCHANGE = "exchange_fields_v1"
SORT_KEY_SNAPSHOT = "tick_time_v1"


@dataclass(frozen=True)
class StockJob:
    trading_day: str
    code: str
    stock_dir: Path
    out_dir: Path
    synth_dir: Path | None = None  # data_with_synthetic_recv_mono_ns/.../<code> if it exists


@dataclass(frozen=True)
class OutputSpec:
    source_name: str
    bin_name: str


OUTPUT_SPECS = (
    OutputSpec("逐笔委托.csv", "orders.bin"),
    OutputSpec("逐笔成交.csv", "deals.bin"),
    OutputSpec("行情.csv", "snapshots.bin"),
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--dates", nargs="*", help="optional trading days, e.g. 20260512")
    p.add_argument("--codes", nargs="*", help="optional stock codes, e.g. 000811.SZ")
    p.add_argument("--workers", type=int, default=max(1, min(8, os.cpu_count() or 1)))
    p.add_argument("--synth-root", type=Path)
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--snapshots-only", action="store_true",
                   help="仅产 snapshots.bin(读 行情.csv,跳过 orders/deals)；情绪代表池实时炸板率用")
    return p.parse_args()


def clean_str(value: str | None) -> str:
    if value is None:
        return ""
    return value.strip()


def parse_int(value: str | None, default: int = 0) -> int:
    text = clean_str(value)
    if not text:
        return default
    try:
        return int(text)
    except ValueError:
        # Wind CSVs are not format-stable across dates: integer-valued fields such as
        # 委托价格/成交价格 can appear as "66600.00". Treat integral decimal text as the
        # same integer, but keep rejecting true fractional IDs/timestamps.
        try:
            dec = Decimal(text)
        except InvalidOperation:
            raise
        integral = dec.to_integral_value()
        if dec != integral:
            raise ValueError(f"expected integer-valued field, got {text!r}")
        return int(integral)


def parse_float(value: str | None, default: float = 0.0) -> float:
    text = clean_str(value)
    if not text:
        return default
    return float(text)


def price_10000_to_100(value: str | None) -> int:
    raw = parse_int(value, 0)
    return int(round(raw / 100.0))


def infer_channel(code: str) -> int:
    return DEFAULT_CHANNEL_SH if code.endswith(".SH") else DEFAULT_CHANNEL_SZ


def map_order_type(raw_type: str, raw_side: str) -> int:
    base_by_type = {
        "1": 1,
        "0": 2,
        "2": 2,
        "3": 3,
        "U": 3,
        "u": 3,
    }
    if raw_type not in base_by_type:
        raise ValueError(f"unknown 委托类型: {raw_type!r}")
    base = base_by_type[raw_type]
    if raw_side == "S":
        return base + 10
    if raw_side == "B":
        return base
    raise ValueError(f"unknown 委托代码: {raw_side!r}")


def map_deal_side(raw_exec_type: str, raw_bs_flag: str, sell_no: int, buy_no: int) -> int:
    exec_type = clean_str(raw_exec_type)
    bs_flag = clean_str(raw_bs_flag)
    if exec_type == "C":
        if sell_no > 0 and buy_no <= 0:
            return -11
        if buy_no > 0 and sell_no <= 0:
            return -1
        return -1
    if exec_type != "0":
        raise ValueError(f"unknown 成交代码: {raw_exec_type!r}")
    if bs_flag == "B":
        return 0
    if bs_flag == "S":
        return 1
    return 0


def read_csv_rows(path: Path, encoding: str = "gb18030") -> list[dict[str, str]]:
    with path.open("r", encoding=encoding, newline="") as f:
        return list(csv.DictReader(f))


def _tick_source(job: StockJob, name: str) -> tuple[Path, str, bool]:
    """Prefer the synthetic CSV (UTF-8, carries synthetic_recv_mono_ns); else raw (gb18030)."""
    if job.synth_dir is not None:
        synth_path = job.synth_dir / name
        if synth_path.exists():
            return synth_path, "utf-8", True
    return job.stock_dir / name, "gb18030", False


def build_orders(job: StockJob) -> np.ndarray:
    path, encoding, has_synth = _tick_source(job, "逐笔委托.csv")
    rows = read_csv_rows(path, encoding)
    arr = np.empty(len(rows), dtype=ORDER_DTYPE)
    channel = infer_channel(job.code)
    secu_code = int(job.code[:6])
    trading_day = int(job.trading_day)

    n = 0
    skipped = 0
    for row in rows:
        # 个别行 委托类型/委托代码 为空白(脏数据,2025 数据中偶现 1/十几万)。跳过而非整只票转换失败。
        try:
            otype = map_order_type(clean_str(row.get("委托类型")), clean_str(row.get("委托代码")))
        except ValueError:
            skipped += 1
            continue
        arr[n] = (
            parse_int(row.get("交易所委托号")),
            channel,
            parse_int(row.get("委托编号"), DEFAULT_DB_ORDER_ID),
            DEFAULT_LAST_PRICE,
            parse_int(row.get("交易所委托号")),
            parse_int(row.get("时间")),
            otype,
            price_10000_to_100(row.get("委托价格")),
            secu_code,
            trading_day,
            parse_float(row.get("委托数量")),
            parse_int(row.get("synthetic_recv_mono_ns")) if has_synth else 0,
        )
        n += 1
    arr = arr[:n]
    if skipped:
        print(f"  build_orders {job.trading_day}/{job.code}: skipped {skipped} malformed order rows", flush=True)

    if len(arr):
        order = np.argsort(
            np.rec.fromarrays(
                [
                    arr["OrderTime"],
                    arr["Channel"],
                    arr["BizIndex"],
                    arr["OrderID"],
                ]
            ),
            kind="mergesort",
        )
        arr = arr[order]
    return arr


def build_deals(job: StockJob) -> np.ndarray:
    path, encoding, has_synth = _tick_source(job, "逐笔成交.csv")
    rows = read_csv_rows(path, encoding)
    arr = np.empty(len(rows), dtype=DEAL_DTYPE)
    channel = infer_channel(job.code)
    secu_code = int(job.code[:6])
    trading_day = int(job.trading_day)

    n = 0
    skipped = 0
    for row in rows:
        sell_no = parse_int(row.get("叫卖序号"))
        buy_no = parse_int(row.get("叫买序号"))
        try:
            side = map_deal_side(row.get("成交代码"), row.get("BS标志"), sell_no, buy_no)
        except ValueError:
            skipped += 1
            continue
        arr[n] = (
            parse_int(row.get("成交编号")),
            buy_no,
            channel,
            parse_int(row.get("成交编号")),
            parse_int(row.get("时间")),
            price_10000_to_100(row.get("成交价格")),
            secu_code,
            sell_no,
            side,
            trading_day,
            parse_float(row.get("成交数量")),
            parse_int(row.get("synthetic_recv_mono_ns")) if has_synth else 0,
        )
        n += 1
    arr = arr[:n]
    if skipped:
        print(f"  build_deals {job.trading_day}/{job.code}: skipped {skipped} malformed deal rows", flush=True)

    if len(arr):
        order = np.argsort(
            np.rec.fromarrays(
                [
                    arr["DealTime"],
                    arr["Channel"],
                    arr["BizIndex"],
                    arr["DealID"],
                ]
            ),
            kind="mergesort",
        )
        arr = arr[order]
    return arr


def validate_strict_replay_sequence(orders: np.ndarray, deals: np.ndarray) -> None:
    """Validate the exact two-stream order seen by replay without allocating a merged array."""
    order_pos = 0
    deal_pos = 0
    last_recv = 0
    last_biz_by_channel: dict[int, int] = {}

    while order_pos < len(orders) or deal_pos < len(deals):
        take_order = deal_pos >= len(deals)
        if order_pos < len(orders) and deal_pos < len(deals):
            take_order = int(orders["SyntheticRecvMonoNs"][order_pos]) < int(
                deals["SyntheticRecvMonoNs"][deal_pos]
            )

        if take_order:
            row = orders[order_pos]
            order_pos += 1
        else:
            row = deals[deal_pos]
            deal_pos += 1

        recv = int(row["SyntheticRecvMonoNs"])
        channel = int(row["Channel"])
        biz_index = int(row["BizIndex"])
        if recv <= 0:
            raise ValueError(f"non-positive SyntheticRecvMonoNs: {recv}")
        if recv <= last_recv:
            raise ValueError(f"SyntheticRecvMonoNs regression: current={recv} previous={last_recv}")
        previous_biz = last_biz_by_channel.get(channel)
        if biz_index <= 0:
            raise ValueError(f"non-positive BizIndex: channel={channel} biz_index={biz_index}")
        if previous_biz is not None and biz_index <= previous_biz:
            raise ValueError(
                "BizIndex regression: "
                f"channel={channel} current={biz_index} previous={previous_biz} recv={recv}"
            )
        last_recv = recv
        last_biz_by_channel[channel] = biz_index


def snapshot_price(row: dict[str, str], name: str) -> int:
    return price_10000_to_100(row.get(name))


def snapshot_volume(row: dict[str, str], name: str) -> float:
    return parse_float(row.get(name))


def success_marker_path(bin_path: Path) -> Path:
    return bin_path.with_name(bin_path.name + ".success")


def _legacy_bin_has_synth_timestamp(bin_path: Path, dtype: np.dtype) -> bool:
    if "SyntheticRecvMonoNs" not in (dtype.names or ()):
        return False
    row_count = bin_path.stat().st_size // dtype.itemsize
    if row_count == 0:
        return True
    rows = np.memmap(bin_path, dtype=dtype, mode="r", shape=(row_count,))
    try:
        return int(rows["SyntheticRecvMonoNs"][0]) > 0 and int(rows["SyntheticRecvMonoNs"][-1]) > 0
    finally:
        del rows


def is_output_done(
    bin_path: Path,
    itemsize: int = 0,
    *,
    source_path: Path | None = None,
    source_kind: str | None = None,
    timestamp_policy: str | None = None,
    sort_key: str | None = None,
    dtype: np.dtype | None = None,
) -> bool:
    """Return whether a bin matches both its record layout and selected source."""
    if not (bin_path.exists() and success_marker_path(bin_path).exists()):
        return False
    marker_text = success_marker_path(bin_path).read_text(encoding="utf-8").strip()
    if marker_text.startswith("{"):
        try:
            marker = json.loads(marker_text)
        except (json.JSONDecodeError, TypeError):
            return False
        if not isinstance(marker, dict):
            return False
        if marker.get("schema") != FORMAT_VERSION:
            return False
        if itemsize and marker.get("record_size") != itemsize:
            return False
        try:
            record_size = int(marker.get("record_size", 0))
            row_count = int(marker.get("row_count", -1))
        except (TypeError, ValueError):
            return False
        if record_size <= 0 or row_count < 0 or bin_path.stat().st_size != record_size * row_count:
            return False
        if source_path is not None:
            if not source_path.exists():
                return False
            source_stat = source_path.stat()
            if marker.get("source_size") != source_stat.st_size:
                return False
            if marker.get("source_mtime_ns") != source_stat.st_mtime_ns:
                return False
        if source_kind is not None and marker.get("source_kind") != source_kind:
            return False
        if timestamp_policy is not None and marker.get("timestamp_policy") != timestamp_policy:
            return False
        if sort_key is not None and marker.get("sort_key") != sort_key:
            return False
        return True

    return False


def write_success_marker(
    bin_path: Path,
    *,
    record_size: int,
    row_count: int,
    source_path: Path,
    source_kind: str,
    timestamp_policy: str,
    sort_key: str,
) -> None:
    source_stat = source_path.stat()
    marker = {
        "schema": FORMAT_VERSION,
        "record_size": record_size,
        "row_count": row_count,
        "source_kind": source_kind,
        "source_size": source_stat.st_size,
        "source_mtime_ns": source_stat.st_mtime_ns,
        "timestamp_policy": timestamp_policy,
        "sort_key": sort_key,
    }
    marker_path = success_marker_path(bin_path)
    tmp_path = marker_path.with_name(marker_path.name + ".tmp")
    if tmp_path.exists():
        tmp_path.unlink()
    tmp_path.write_text(json.dumps(marker, ensure_ascii=True, sort_keys=True) + "\n", encoding="utf-8")
    tmp_path.replace(marker_path)


def write_array_atomically(
    arr: np.ndarray,
    bin_path: Path,
    *,
    source_path: Path,
    source_kind: str,
    timestamp_policy: str,
    sort_key: str,
) -> None:
    tmp_path = bin_path.with_name(bin_path.name + ".tmp")
    if tmp_path.exists():
        tmp_path.unlink()
    arr.tofile(tmp_path)
    tmp_path.replace(bin_path)
    write_success_marker(
        bin_path,
        record_size=arr.dtype.itemsize,
        row_count=len(arr),
        source_path=source_path,
        source_kind=source_kind,
        timestamp_policy=timestamp_policy,
        sort_key=sort_key,
    )


def build_snapshots(job: StockJob) -> np.ndarray:
    rows = read_csv_rows(job.stock_dir / "行情.csv")
    rows = [row for row in rows if parse_int(row.get("时间")) >= SNAPSHOT_START_TIME]
    arr = np.zeros(len(rows), dtype=SNAP_DTYPE)
    secu_code = int(job.code[:6])
    trading_day = int(job.trading_day)

    prev_ts = 0
    prev_total_deal_num = 0.0
    prev_total_turnover = 0.0
    prev_total_volume = 0.0

    for i, row in enumerate(rows):
        tick_time = parse_int(row.get("时间"))
        total_deal_num = parse_float(row.get("成交笔数"))
        total_turnover = parse_float(row.get("当日成交额"))
        total_volume = parse_float(row.get("当日累计成交量"))

        delta_deal_num = total_deal_num if i == 0 else max(0.0, total_deal_num - prev_total_deal_num)
        delta_turnover = total_turnover if i == 0 else max(0.0, total_turnover - prev_total_turnover)
        delta_volume = total_volume if i == 0 else max(0.0, total_volume - prev_total_volume)

        arr["Price"][i] = snapshot_price(row, "成交价")
        arr["SecuCode"][i] = secu_code
        arr["TickTime"][i] = tick_time
        arr["TickTimeDiff"][i] = 0 if i == 0 else max(0, tick_time - prev_ts)
        arr["DealNum"][i] = delta_deal_num
        arr["TotalDealNum"][i] = total_deal_num
        arr["TotalTurnover"][i] = total_turnover
        arr["TotalVolume"][i] = total_volume
        arr["TradingDay"][i] = trading_day
        arr["Turnover"][i] = delta_turnover
        arr["Volume"][i] = delta_volume
        arr["WeightAskPrice"][i] = snapshot_price(row, "加权平均叫卖价")
        arr["WeightBidPrice"][i] = snapshot_price(row, "加权平均叫买价")
        arr["TotalAskVolume"][i] = parse_float(row.get("叫卖总量"))
        arr["TotalBidVolume"][i] = parse_float(row.get("叫买总量"))

        for level in range(1, 11):
            arr[f"AskPrice{level}"][i] = snapshot_price(row, f"申卖价{level}")
            arr[f"AskVolume{level}"][i] = snapshot_volume(row, f"申卖量{level}")
            arr[f"BidPrice{level}"][i] = snapshot_price(row, f"申买价{level}")
            arr[f"BidVolume{level}"][i] = snapshot_volume(row, f"申买量{level}")

        prev_ts = tick_time
        prev_total_deal_num = total_deal_num
        prev_total_turnover = total_turnover
        prev_total_volume = total_volume

    return arr


def convert_one(job: StockJob, overwrite: bool, snapshots_only: bool = False) -> str:
    # 情绪代表池只需 snapshots.bin(实时炸板率),无需 orders/deals,也不要求逐笔 CSV 齐全。
    if snapshots_only:
        snap_csv = job.stock_dir / "行情.csv"
        if not snap_csv.exists():
            return f"skip {job.trading_day}/{job.code}: missing {snap_csv}"
        job.out_dir.mkdir(parents=True, exist_ok=True)
        snapshot_path = job.out_dir / "snapshots.bin"
        if not overwrite and is_output_done(
            snapshot_path,
            SNAP_DTYPE.itemsize,
            source_path=snap_csv,
            source_kind="raw",
            timestamp_policy=TIMESTAMP_POLICY_NONE,
            sort_key=SORT_KEY_SNAPSHOT,
            dtype=SNAP_DTYPE,
        ):
            return f"skip {job.trading_day}/{job.code}: exists (snapshots-only)"
        write_array_atomically(
            build_snapshots(job),
            snapshot_path,
            source_path=snap_csv,
            source_kind="raw",
            timestamp_policy=TIMESTAMP_POLICY_NONE,
            sort_key=SORT_KEY_SNAPSHOT,
        )
        return f"ok {job.trading_day}/{job.code} write=snapshots.bin (snapshots-only)"

    # 必需文件按【实际会被读的源】算,不是一律按 raw 算:逐笔优先取 synth
    # (拼接轴/FIFO 的产物,见 _tick_source),那时 raw 的逐笔 CSV 一行都不会被读。
    # 按 raw 要求会把"Wind 只给了快照"的日子(20260831..0909)整天判成缺数据,
    # 而它们的逐笔在买来的 tape 里是齐的。行情.csv 只有 raw 一个来源,照旧必需。
    required = [
        _tick_source(job, "逐笔委托.csv")[0],
        _tick_source(job, "逐笔成交.csv")[0],
        job.stock_dir / "行情.csv",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        return f"skip {job.trading_day}/{job.code}: missing {', '.join(missing)}"

    job.out_dir.mkdir(parents=True, exist_ok=True)
    order_path = job.out_dir / "orders.bin"
    deal_path = job.out_dir / "deals.bin"
    snapshot_path = job.out_dir / "snapshots.bin"
    order_source, _, order_has_synth = _tick_source(job, "逐笔委托.csv")
    deal_source, _, deal_has_synth = _tick_source(job, "逐笔成交.csv")
    snapshot_source = job.stock_dir / "行情.csv"
    order_source_kind = "synth" if order_has_synth else "raw"
    deal_source_kind = "synth" if deal_has_synth else "raw"
    order_timestamp_policy = TIMESTAMP_POLICY_SYNTH if order_has_synth else TIMESTAMP_POLICY_NONE
    deal_timestamp_policy = TIMESTAMP_POLICY_SYNTH if deal_has_synth else TIMESTAMP_POLICY_NONE
    order_done = is_output_done(
        order_path,
        ORDER_DTYPE.itemsize,
        source_path=order_source,
        source_kind=order_source_kind,
        timestamp_policy=order_timestamp_policy,
        sort_key=SORT_KEY_EXCHANGE,
        dtype=ORDER_DTYPE,
    )
    deal_done = is_output_done(
        deal_path,
        DEAL_DTYPE.itemsize,
        source_path=deal_source,
        source_kind=deal_source_kind,
        timestamp_policy=deal_timestamp_policy,
        sort_key=SORT_KEY_EXCHANGE,
        dtype=DEAL_DTYPE,
    )
    snapshot_done = is_output_done(
        snapshot_path,
        SNAP_DTYPE.itemsize,
        source_path=snapshot_source,
        source_kind="raw",
        timestamp_policy=TIMESTAMP_POLICY_NONE,
        sort_key=SORT_KEY_SNAPSHOT,
        dtype=SNAP_DTYPE,
    )
    if (
        not overwrite
        and order_done
        and deal_done
        and snapshot_done
    ):
        return f"skip {job.trading_day}/{job.code}: exists"

    written: list[str] = []
    skipped: list[str] = []

    built_orders: np.ndarray | None = None
    built_deals: np.ndarray | None = None
    if (
        order_has_synth
        and deal_has_synth
        and (overwrite or not order_done or not deal_done)
    ):
        built_orders = build_orders(job)
        built_deals = build_deals(job)
        validate_strict_replay_sequence(built_orders, built_deals)

    if overwrite or not order_done:
        write_array_atomically(
            built_orders if built_orders is not None else build_orders(job),
            order_path,
            source_path=order_source,
            source_kind=order_source_kind,
            timestamp_policy=order_timestamp_policy,
            sort_key=SORT_KEY_EXCHANGE,
        )
        written.append(order_path.name)
    else:
        skipped.append(order_path.name)

    if overwrite or not deal_done:
        write_array_atomically(
            built_deals if built_deals is not None else build_deals(job),
            deal_path,
            source_path=deal_source,
            source_kind=deal_source_kind,
            timestamp_policy=deal_timestamp_policy,
            sort_key=SORT_KEY_EXCHANGE,
        )
        written.append(deal_path.name)
    else:
        skipped.append(deal_path.name)

    if overwrite or not snapshot_done:
        write_array_atomically(
            build_snapshots(job),
            snapshot_path,
            source_path=snapshot_source,
            source_kind="raw",
            timestamp_policy=TIMESTAMP_POLICY_NONE,
            sort_key=SORT_KEY_SNAPSHOT,
        )
        written.append(snapshot_path.name)
    else:
        skipped.append(snapshot_path.name)

    status = [f"ok {job.trading_day}/{job.code}"]
    if written:
        status.append("write=" + ",".join(written))
    if skipped:
        status.append("skip=" + ",".join(skipped))
    return " ".join(status)


def _emit_day(
    day_dir: Path, output_root: Path, codes: set[str], synth_root: Path
) -> Iterable[StockJob]:
    trading_day = day_dir.name
    if not day_dir.is_dir() or len(trading_day) != 8 or not trading_day.isdigit():
        return
    for stock_dir in sorted(day_dir.iterdir()):
        if not stock_dir.is_dir():
            continue
        code = stock_dir.name
        if codes and code not in codes:
            continue
        synth_dir = synth_root / trading_day[:4] / trading_day[:6] / trading_day / code
        yield StockJob(
            trading_day=trading_day,
            code=code,
            stock_dir=stock_dir,
            out_dir=output_root / trading_day / code,
            synth_dir=synth_dir if synth_dir.is_dir() else None,
        )


def iter_jobs(
    input_root: Path,
    output_root: Path,
    dates: set[str],
    codes: set[str],
    synth_root: Path = SYNTH_ROOT,
) -> Iterable[StockJob]:
    """新布局: <input_root>/<YYYY>/<YYYYMM>/<YYYYMMDD>/<code>.SZ/。
    若旧布局 <input_root>/<YYYYMMDD>/<code>.SZ/ 也存在(兼容),也会遍历。"""
    if dates:
        for date in sorted(dates):
            if len(date) != 8 or not date.isdigit():
                continue
            # 新布局
            day_dir = input_root / date[:4] / date[:6] / date
            if day_dir.is_dir():
                yield from _emit_day(day_dir, output_root, codes, synth_root)
                continue
            # 旧布局兜底
            day_dir = input_root / date
            if day_dir.is_dir():
                yield from _emit_day(day_dir, output_root, codes, synth_root)
        return
    # 不指定 dates → 全量遍历(优先新布局,旧的作兜底)
    for top in sorted(input_root.iterdir()):
        if not top.is_dir():
            continue
        name = top.name
        if len(name) == 4 and name.isdigit():  # YYYY
            for mon_dir in sorted(top.iterdir()):
                if not mon_dir.is_dir() or len(mon_dir.name) != 6 or not mon_dir.name.isdigit():
                    continue
                for day_dir in sorted(mon_dir.iterdir()):
                    yield from _emit_day(day_dir, output_root, codes, synth_root)
        elif len(name) == 8 and name.isdigit():  # 旧布局 YYYYMMDD
            yield from _emit_day(top, output_root, codes, synth_root)


def main() -> int:
    args = parse_args()
    input_root = RAW_ROOT
    output_root = BIN_ROOT
    dates = {d.strip() for d in (args.dates or []) if d.strip()}
    codes = {c.strip() for c in (args.codes or []) if c.strip()}

    if not input_root.exists():
        print(f"missing input root: {input_root}", flush=True)
        return 1

    jobs = list(
        iter_jobs(
            input_root,
            output_root,
            dates,
            codes,
            synth_root=args.synth_root or SYNTH_ROOT,
        )
    )
    if not jobs:
        print("no jobs found", flush=True)
        return 1

    print(f"input_root={input_root}", flush=True)
    print(f"output_root={output_root}", flush=True)
    print(f"jobs={len(jobs)} workers={args.workers}", flush=True)
    ok = 0
    skipped = 0
    failed = 0

    if args.workers <= 1:
        for job in jobs:
            try:
                msg = convert_one(job, args.overwrite, args.snapshots_only)
                print(msg, flush=True)
                if msg.startswith("ok "):
                    ok += 1
                else:
                    skipped += 1
            except Exception as exc:
                failed += 1
                print(f"fail {job.trading_day}/{job.code}: {exc}", flush=True)
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(convert_one, job, args.overwrite, args.snapshots_only): job for job in jobs}
            for future in as_completed(futures):
                job = futures[future]
                try:
                    msg = future.result()
                    print(msg, flush=True)
                    if msg.startswith("ok "):
                        ok += 1
                    else:
                        skipped += 1
                except Exception as exc:
                    failed += 1
                    print(f"fail {job.trading_day}/{job.code}: {exc}", flush=True)

    print(f"done ok={ok} skipped={skipped} failed={failed}", flush=True)
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
