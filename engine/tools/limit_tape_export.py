#!/usr/bin/env python3
"""涨停价买方队列带批量导出：parquet → bin(仓库标准布局) → limit_tape_dump → <tape_root>/<YYYYMMDD>/。

股票清单 : tick_request.csv（trade_date, ts_code, code6, reason）
涨停价/昨收: tick_request_ready.csv（按 trade_date+ts_code 连接；缺价格的行跳过并记入 manifest）
逐笔输入 : <parquet_root>/<YYYYMMDD>/{逐笔委托,逐笔成交,行情}.parquet

bin 转换与 tools/raw_csv_to_bin.py 同口径（同 dtype、同 委托类型/成交代码 映射、价格 ×10000→×100），
但直接从 parquet 向量化生成，不经 GBK CSV。C++ 输出时再 ×100 还原成 Wind 原始编码。

用法:
  python tools/limit_tape_export.py --year 2023 --tape-root /data/paper3/limitup_pilot/tick_tape_001
  python tools/limit_tape_export.py --dates 20230103 --codes 000032   # 调试
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from raw_csv_to_bin import DEAL_DTYPE, ORDER_DTYPE, SNAP_DTYPE, DEFAULT_CHANNEL_SZ  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
DUMP_BIN = REPO / "build" / "limit_tape_dump"
DEF_REQUEST = Path("/data/paper3/limitup_pilot/tick_request_001/tick_request.csv")
DEF_READY = Path("/data/paper3/limitup_pilot/tick_request_001_backfilled/tick_request_ready.csv")
DEF_PARQUET = REPO / "data" / "wind_data" / "parquet_data"
DUP_KEYS = ["src_dup_order_exact", "src_dup_order_conflict", "src_dup_deal_exact", "src_dup_deal_conflict"]


def wind_px(yuan: str) -> int:
    """'5.6' → 56000（Wind ×10000）；用十进制避免浮点误差。"""
    from decimal import Decimal
    return int((Decimal(yuan) * 10000).to_integral_value())


def load_jobs(request: Path, ready: Path, year: str | None, dates, codes):
    px = {}
    with ready.open() as f:
        for r in csv.DictReader(f):
            px[(r["trade_date"], r["ts_code"])] = r
    jobs, no_price = [], []
    with request.open() as f:
        for r in csv.DictReader(f):
            d = r["trade_date"]
            if year and not d.startswith(year):
                continue
            if dates and d not in dates:
                continue
            if codes and r["code6"] not in codes:
                continue
            p = px.get((d, r["ts_code"]))
            if p is None or not p["up_limit"] or not p["pre_close"]:
                no_price.append({"trade_date": d, "ts_code": r["ts_code"], "reason": r["reason"]})
                continue
            jobs.append({"date": d, "ts_code": r["ts_code"], "code6": r["code6"], "reason": r["reason"],
                         "up_limit": wind_px(p["up_limit"]), "pre_close": wind_px(p["pre_close"])})
    return jobs, no_price


# ---------------------------------------------------------------- parquet → bin
ORDER_TYPE = {"1": 1, "0": 2, "2": 2, "3": 3, "U": 3, "u": 3}


def _read(path: Path, codes: list[str], cols: list[str]):
    t = pq.read_table(path, columns=cols, filters=[("万得代码", "in", codes)])
    return t


def _px100(a: np.ndarray, what: str, bad: dict) -> np.ndarray:
    a = a.astype(np.int64)
    nz = a % 100 != 0
    if nz.any():
        bad[what] = bad.get(what, 0) + int(nz.sum())
    return np.rint(a / 100.0).astype(np.int64)


def _dedupe(ix: np.ndarray, col: dict, seq_name: str, names: list[str]):
    """同一交易所序号出现多次：内容完全相同 → 删除重复（Wind 重发）；内容不同 → 保留首条并计为冲突。
    返回 (保留的行下标, 完全重复条数, 冲突条数)。"""
    seq = col[seq_name][ix].astype(np.int64)
    order = np.argsort(seq, kind="stable")
    s_sorted = seq[order]
    dup_pos = np.flatnonzero(s_sorted[1:] == s_sorted[:-1]) + 1
    if len(dup_pos) == 0:
        return ix, 0, 0
    drop = np.zeros(len(ix), dtype=bool)
    exact = conflict = 0
    for p in dup_pos:
        sv = s_sorted[p]
        q = p - 1
        while q > 0 and s_sorted[q - 1] == sv:
            q -= 1
        a, b = ix[order[q]], ix[order[p]]
        same = all(col[n][a] == col[n][b] for n in names)
        exact += same
        conflict += not same
        drop[order[p]] = True
    return ix[~drop], int(exact), int(conflict)


def _write(arr: np.ndarray, path: Path):
    tmp = path.with_suffix(path.suffix + ".tmp")
    arr.tofile(tmp)
    os.replace(tmp, path)


def convert_day(args) -> dict:
    """一天一次读表，按 code 切分写 bin。返回 {code6: {...stats}}。"""
    date, codes6, parquet_root, bin_root = args
    pdir = Path(parquet_root) / date
    full = [f"{c}.SZ" for c in codes6]
    out = {c: {"orders": 0, "deals": 0, "snaps": 0} for c in codes6}
    for t in ("逐笔委托", "逐笔成交", "行情"):
        if not (pdir / f"{t}.parquet").exists():
            return {"_error": f"missing {t}.parquet", **out}
    bad: dict = {}
    day = int(date)

    o = _read(pdir / "逐笔委托.parquet", full,
              ["万得代码", "时间", "委托编号", "交易所委托号", "委托类型", "委托代码", "委托价格", "委托数量"])
    t = _read(pdir / "逐笔成交.parquet", full,
              ["万得代码", "时间", "成交编号", "成交代码", "BS标志", "成交价格", "成交数量", "叫卖序号", "叫买序号"])
    snap_cols = ["万得代码", "时间", "成交价", "成交笔数", "当日成交额", "当日累计成交量", "加权平均叫卖价",
                 "加权平均叫买价", "叫卖总量", "叫买总量"]
    for lv in range(1, 11):
        snap_cols += [f"申卖价{lv}", f"申卖量{lv}", f"申买价{lv}", f"申买量{lv}"]
    s = _read(pdir / "行情.parquet", full, snap_cols)

    # 序号列有空值（如 Wind 成交编号整列 NULL，见 back_test_config.json bad_trade_id_dates）→ 按序号归并不可能，
    # 整天判为源数据不可用、不输出带子；不猜测、不拿时间代替序号。
    nulls = {f"逐笔成交.{c}": t.column(c).null_count for c in ("成交编号", "叫买序号", "叫卖序号")}
    nulls["逐笔委托.交易所委托号"] = o.column("交易所委托号").null_count
    nulls = {k: v for k, v in nulls.items() if v}
    if nulls:
        return {"_error": "source_unusable: null sequence column " + ", ".join(
            f"{k} {v}/{(t if k.startswith('逐笔成交') else o).num_rows}" for k, v in nulls.items()), **out}

    def by_code(tbl):
        codes = tbl.column("万得代码").to_numpy(zero_copy_only=False)
        groups = defaultdict(list)
        for i, c in enumerate(codes):
            groups[c].append(i)
        return {c: np.asarray(ix) for c, ix in groups.items()}

    og, tg, sg = by_code(o), by_code(t), by_code(s)
    ocol = {k: o.column(k).to_numpy(zero_copy_only=False) for k in o.column_names}
    tcol = {k: t.column(k).to_numpy(zero_copy_only=False) for k in t.column_names}
    scol = {k: s.column(k).to_numpy(zero_copy_only=False) for k in s.column_names}

    for c6 in codes6:
        cf = f"{c6}.SZ"
        if cf not in og or cf not in tg or cf not in sg:
            out[c6]["missing"] = [n for n, g in (("orders", og), ("deals", tg), ("snaps", sg)) if cf not in g]
            continue
        d = Path(bin_root) / date / cf
        d.mkdir(parents=True, exist_ok=True)
        secu = int(c6)

        # ---- orders（与 raw_csv_to_bin.build_orders 同口径）
        ix = og[cf]
        typ = np.char.strip(ocol["委托类型"][ix].astype(str))
        sid = np.char.strip(ocol["委托代码"][ix].astype(str))
        base = np.array([ORDER_TYPE.get(x, -1) for x in typ], dtype=np.int64)
        ok = (base > 0) & np.isin(sid, ["B", "S"])
        out[c6]["orders_skipped"] = int((~ok).sum())
        ix, base, sid = ix[ok], base[ok], sid[ok]
        keep, ex_o, cf_o = _dedupe(ix, ocol, "交易所委托号", list(ocol))
        m = np.isin(ix, keep)
        ix, base, sid = ix[m], base[m], sid[m]
        out[c6]["src_dup_order_exact"], out[c6]["src_dup_order_conflict"] = ex_o, cf_o
        arr = np.zeros(len(ix), dtype=ORDER_DTYPE)
        seq = ocol["交易所委托号"][ix].astype(np.int64)
        arr["BizIndex"] = seq
        arr["Channel"] = DEFAULT_CHANNEL_SZ
        arr["DBOrderID"] = ocol["委托编号"][ix].astype(np.int64)
        arr["OrderID"] = seq
        arr["OrderTime"] = ocol["时间"][ix].astype(np.int64)
        arr["OrderType"] = base + np.where(sid == "S", 10, 0)
        arr["Price"] = _px100(ocol["委托价格"][ix], "order_px", bad)
        arr["SecuCode"] = secu
        arr["TradingDay"] = day
        arr["Volume"] = ocol["委托数量"][ix].astype(np.float64)
        arr = arr[np.lexsort((arr["OrderID"], arr["BizIndex"], arr["Channel"], arr["OrderTime"]))]
        _write(arr, d / "orders.bin")
        out[c6]["orders"] = len(arr)

        # ---- deals（与 raw_csv_to_bin.map_deal_side 同口径）
        ix = tg[cf]
        ex = np.char.strip(tcol["成交代码"][ix].astype(str))
        bs = np.char.strip(tcol["BS标志"][ix].astype(str))
        sell = tcol["叫卖序号"][ix].astype(np.int64)
        buy = tcol["叫买序号"][ix].astype(np.int64)
        okd = np.isin(ex, ["C", "0"])
        keep, ex_d, cf_d = _dedupe(ix[okd], tcol, "成交编号", list(tcol))
        okd &= np.isin(ix, keep)
        out[c6]["src_dup_deal_exact"], out[c6]["src_dup_deal_conflict"] = ex_d, cf_d
        out[c6]["deals_skipped"] = int((~okd).sum())
        side = np.where(bs == "S", 1, 0)
        side = np.where(ex == "C", np.where((sell > 0) & (buy <= 0), -11, -1), side)
        ix, side, sell, buy = ix[okd], side[okd], sell[okd], buy[okd]
        vol = tcol["成交数量"][ix].astype(np.int64)
        if (vol >= (1 << 24)).any():
            bad["deal_vol_f32_inexact"] = int((vol >= (1 << 24)).sum())
        arr = np.zeros(len(ix), dtype=DEAL_DTYPE)
        dseq = tcol["成交编号"][ix].astype(np.int64)
        arr["BizIndex"] = dseq
        arr["BuyID"] = buy
        arr["Channel"] = DEFAULT_CHANNEL_SZ
        arr["DealID"] = dseq
        arr["DealTime"] = tcol["时间"][ix].astype(np.int64)
        arr["Price"] = _px100(tcol["成交价格"][ix], "deal_px", bad)
        arr["SecuCode"] = secu
        arr["SellID"] = sell
        arr["Side"] = side
        arr["TradingDay"] = day
        arr["Volume"] = vol.astype(np.float32)
        arr = arr[np.lexsort((arr["DealID"], arr["BizIndex"], arr["Channel"], arr["DealTime"]))]
        _write(arr, d / "deals.bin")
        out[c6]["deals"] = len(arr)

        # ---- snapshots（与 raw_csv_to_bin.build_snapshots 同口径，只保留 >=09:15）
        ix = sg[cf]
        tt = scol["时间"][ix].astype(np.int64)
        ix = ix[tt >= 91500000]
        ix = ix[np.argsort(scol["时间"][ix], kind="stable")]
        arr = np.zeros(len(ix), dtype=SNAP_DTYPE)
        tt = scol["时间"][ix].astype(np.int64)
        arr["TickTime"] = tt
        arr["TickTimeDiff"] = np.concatenate(([0], np.maximum(0, np.diff(tt)))) if len(tt) else []
        arr["Price"] = _px100(scol["成交价"][ix], "snap_px", bad)
        arr["SecuCode"] = secu
        arr["TradingDay"] = day
        for src, dst in (("成交笔数", "TotalDealNum"), ("当日成交额", "TotalTurnover"), ("当日累计成交量", "TotalVolume")):
            v = scol[src][ix].astype(np.float64)
            arr[dst] = v
            delta = np.concatenate((v[:1], np.maximum(0.0, np.diff(v)))) if len(v) else v
            arr[{"TotalDealNum": "DealNum", "TotalTurnover": "Turnover", "TotalVolume": "Volume"}[dst]] = delta
        arr["WeightAskPrice"] = np.rint(scol["加权平均叫卖价"][ix] / 100.0)
        arr["WeightBidPrice"] = np.rint(scol["加权平均叫买价"][ix] / 100.0)
        arr["TotalAskVolume"] = scol["叫卖总量"][ix]
        arr["TotalBidVolume"] = scol["叫买总量"][ix]
        for lv in range(1, 11):
            arr[f"AskPrice{lv}"] = _px100(scol[f"申卖价{lv}"][ix], "snap_px", bad)
            arr[f"BidPrice{lv}"] = _px100(scol[f"申买价{lv}"][ix], "snap_px", bad)
            arr[f"AskVolume{lv}"] = scol[f"申卖量{lv}"][ix]
            arr[f"BidVolume{lv}"] = scol[f"申买量{lv}"][ix]
        _write(arr, d / "snapshots.bin")
        out[c6]["snaps"] = len(arr)
    if bad:
        out["_bad"] = bad
    return out


# ---------------------------------------------------------------- C++ dump
def run_dump(job, bin_root: Path, tape_root: Path) -> dict:
    r = subprocess.run(
        [str(DUMP_BIN), "--data-root", str(bin_root), "--date", job["date"], "--code", job["code6"],
         "--ts-code", job["ts_code"],
         "--upper-wind", str(job["up_limit"]), "--pre-close-wind", str(job["pre_close"]),
         "--out-dir", str(tape_root / job["date"])],
        capture_output=True, text=True, timeout=900)
    return {"rc": r.returncode, "stderr": r.stderr.strip()[-500:]}


def day_time_coverage(parquet_root: Path, date: str) -> dict:
    """当天文件（请求股票全集）中各表的最大时间戳（取自 parquet 元数据统计）。"""
    out = {}
    for t in ("逐笔成交", "逐笔委托", "行情"):
        f = Path(parquet_root) / date / f"{t}.parquet"
        if not f.exists():
            continue
        md = pq.ParquetFile(f).metadata
        names = [md.schema.column(i).name for i in range(md.num_columns)]
        j = names.index("时间")
        vals = [md.row_group(g).column(j).statistics.max for g in range(md.num_row_groups)
                if md.row_group(g).column(j).statistics is not None]
        out[t] = int(max(vals)) if vals else 0
    return out


def day_truncated(cov: dict) -> bool:
    """整天截断：全文件没有任何一笔 15:00 收盘撮合成交，或快照不到 15:00（如 20250930 截止 13:30、
    20250827 无收盘撮合）。快照与逐笔同步截断时对账率看不出来，必须单独查。"""
    return cov.get("逐笔成交", 0) < 150000000 or cov.get("行情", 0) < 150000000


def process_day(task) -> tuple[dict, dict]:
    """一个工作进程处理一整天：转 bin → 并发跑本天全部股票的 dump → 删本天 bin。"""
    d, jobs_d, parquet_root, bin_root, tape_root, dump_threads, keep_bin = task
    bin_root, tape_root = Path(bin_root), Path(tape_root)
    st = convert_day((d, sorted({j["code6"] for j in jobs_d}), parquet_root, str(bin_root)))
    (tape_root / d).mkdir(parents=True, exist_ok=True)
    with (tape_root / d / "_convert_stats.json").open("w") as f:
        json.dump(st, f, ensure_ascii=False)
    res = {}
    if "_error" in st:
        for j in jobs_d:
            res[j["code6"]] = {"rc": None, "stderr": st["_error"]}  # 源数据不可用：未运行，不计为程序失败
    else:
        with ThreadPoolExecutor(max_workers=dump_threads) as ex:
            for j, r in zip(jobs_d, ex.map(lambda j: run_dump(j, bin_root, tape_root), jobs_d)):
                res[j["code6"]] = r
    if not keep_bin:
        shutil.rmtree(bin_root / d, ignore_errors=True)
    return st, res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--year")
    ap.add_argument("--dates", nargs="*")
    ap.add_argument("--codes", nargs="*")
    ap.add_argument("--request", type=Path, default=DEF_REQUEST)
    ap.add_argument("--ready", type=Path, default=DEF_READY)
    ap.add_argument("--parquet-root", type=Path, default=DEF_PARQUET)
    ap.add_argument("--tape-root", type=Path, required=True)
    ap.add_argument("--bin-root", type=Path, help="中间 bin 目录（默认 <tape-root>/_bin，结束后删除）")
    ap.add_argument("--keep-bin", action="store_true")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--day-workers", type=int, default=24, help="同时处理的天数（进程）")
    ap.add_argument("--dump-threads", type=int, default=4, help="每天内并发的 limit_tape_dump 子进程数")
    a = ap.parse_args()
    assert DUMP_BIN.exists(), f"缺 {DUMP_BIN}，先 make limit_tape_dump"

    tape_root: Path = a.tape_root
    bin_root: Path = a.bin_root or tape_root / "_bin"
    tape_root.mkdir(parents=True, exist_ok=True)
    jobs, no_price = load_jobs(a.request, a.ready, a.year, set(a.dates or []), set(a.codes or []))

    def done(j):
        d = tape_root / j["date"]
        return (d / f"{j['code6']}.tape.csv.gz").exists() and (d / f"{j['code6']}.day.csv").exists()

    todo = jobs if a.overwrite else [j for j in jobs if not done(j)]
    byday = defaultdict(list)
    for j in todo:
        byday[j["date"]].append(j)
    print(f"jobs={len(jobs)} todo={len(todo)} days={len(byday)} no_price={len(no_price)} → {tape_root}", flush=True)

    t0 = time.time()
    conv_stats, results, unusable = {}, {}, {}
    days = sorted(byday)
    # 流水线：每个工作进程负责一整天（转 bin → 本天全部股票跑 dump → 删 bin），多天同时在跑。
    # 旧实现按批"先全转、再全 dump"，两阶段之间 CPU 空转。
    tasks = [(d, byday[d], str(a.parquet_root), str(bin_root), str(tape_root), a.dump_threads, a.keep_bin)
             for d in days]
    with ProcessPoolExecutor(max_workers=a.day_workers) as ex:
        futs = {ex.submit(process_day, t): t[0] for t in tasks}
        for i, fu in enumerate(as_completed(futs), 1):
            d = futs[fu]
            st, res = fu.result()
            conv_stats[d] = st
            if "_error" in st:
                unusable[d] = st["_error"]
            for code6, r in res.items():
                results[(d, code6)] = r
            nf = sum(1 for r in results.values() if r["rc"] not in (0, None))
            if i % 10 == 0 or i == len(futs) or "_error" in st:
                print(f"  [{i}/{len(futs)}] {d} done={len(results)} fail={nf} unusable_days={len(unusable)} "
                      f"{time.time() - t0:.0f}s" + (f"  <- {st['_error']}" if "_error" in st else ""), flush=True)
    if not a.keep_bin and bin_root.exists() and not any(bin_root.iterdir()):
        bin_root.rmdir()

    # 汇总：所有 day.csv 合并成一个索引表（附 reason/qc 及源数据去重计数）
    conv_all = {}
    for d in sorted({j["date"] for j in jobs}):
        f = tape_root / d / "_convert_stats.json"
        if f.exists():
            conv_all[d] = json.loads(f.read_text())
    unusable = {d: st["_error"] for d, st in conv_all.items() if "_error" in st}
    coverage = {d: day_time_coverage(a.parquet_root, d) for d in sorted({j["date"] for j in jobs})}
    truncated = {d: c for d, c in coverage.items() if c and day_truncated(c)}
    rows, header = [], None
    for j in jobs:
        p = tape_root / j["date"] / f"{j['code6']}.day.csv"
        if not p.exists():
            continue
        with p.open() as f:
            rd = csv.reader(f)
            h = next(rd)
            header = header or h
            for r in rd:
                rec = dict(zip(h, r))
                st = conv_all.get(j["date"], {}).get(j["code6"], {})
                dups = [st.get(k, "") for k in DUP_KEYS]
                # 数据质量：引用缺失委托、或 ±1s 快照对账率 < 95%（仅当有可比快照）→ 不建议直接使用
                tol = rec.get("snap_match_rate_tol1s", "")
                reasons = []
                if j["date"] in truncated:
                    reasons.append("day_truncated")
                if int(rec.get("unknown_ref", 0)) > 0:
                    reasons.append("unknown_ref")
                if int(rec.get("crossed_unrepaired", 0)) > 0:
                    reasons.append("crossed_unrepaired")
                if any(isinstance(v, int) and v > 0 for v in dups[1::2]):
                    reasons.append("src_dup_conflict")
                if tol not in ("", "nan") and float(tol) < 0.95:
                    reasons.append("snap_tol1s<0.95")
                rows.append([j["reason"], "bad" if reasons else "ok", "|".join(reasons)] + r + dups)
    tag = a.year or "subset"
    if header:
        with (tape_root / f"days_{tag}.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["reason", "qc", "qc_reasons"] + header + DUP_KEYS)
            w.writerows(rows)
    failures = [{"date": d, "code6": c, **r} for (d, c), r in results.items() if r["rc"] not in (0, None)]
    unusable_jobs = sum(1 for j in jobs if j["date"] in unusable)
    manifest = {
        "year": a.year, "request": str(a.request), "ready": str(a.ready), "parquet_root": str(a.parquet_root),
        "dump_bin": str(DUMP_BIN), "jobs": len(jobs), "ran": len(results), "failed": len(failures),
        "day_rows": len(rows), "no_price_skipped": no_price, "failures": failures,
        "source_unusable_days": unusable, "source_unusable_jobs": unusable_jobs,
        "day_truncated": truncated,
        "convert_anomalies": {d: {k: v for k, v in st.items() if k.startswith("_") or
                                  (isinstance(v, dict) and (v.get("missing") or v.get("orders_skipped")
                                                            or v.get("deals_skipped")))}
                              for d, st in conv_all.items()},
        "elapsed_s": round(time.time() - t0, 1),
    }
    manifest["convert_anomalies"] = {d: v for d, v in manifest["convert_anomalies"].items() if v}
    with (tape_root / f"manifest_{tag}.json").open("w") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print(f"TOTAL ran={len(results)} failed={len(failures)} unusable_days={len(unusable)} "
          f"truncated_days={sorted(truncated)} "
          f"unusable_jobs={unusable_jobs} day_rows={len(rows)} "
          f"no_price={len(no_price)} {time.time() - t0:.0f}s", flush=True)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
