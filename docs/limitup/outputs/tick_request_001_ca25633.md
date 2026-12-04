# 深市主板逐笔导出清单：tick_request_001

后续核查：171 条缺失中，36 条已有本地 2019-12-31 日线可补；其余为 133 条上市首日和 2 条老股窗口内首次交易记录，并非全是新股。比值区间外的 191 条还包含 58 条与 10% 按分取整公式一致的记录。详见[只读核查与逐笔证据](../TICK_REQUEST_SCOPE_AUDIT_20261114.md)。原清单及本次运行结果不改写。

源提交：`ca25633e99d204cccc82a1d34ae9737f265b12a2`。脚本首次在现有真实数据上运行，退出码 0；仅传入 raw/out，保留默认 price_only 核对项。未训练模型、未运行逐笔回放，未读取 2026 年行情文件。

## 命令

```bash
cd experiments/limitup_pilot
/root/mambaforge/envs/mamba_qlib_26/bin/python export_tick_request.py \
  --raw /workspace/public/paper3/data/raw \
  --out /workspace/public/paper3/limitup_pilot/tick_request_001
```

## 原始 JSON 摘要

```json
{
 "rows": 59275,
 "days": 1455,
 "stocks": 1554,
 "range": [
  "20200102",
  "20251231"
 ],
 "excluded_st": 16780,
 "by_year": {
  "2020": {
   "price_only": 752,
   "record_U": 5873,
   "record_Z": 2061
  },
  "2021": {
   "price_only": 728,
   "record_U": 6959,
   "record_Z": 2263
  },
  "2022": {
   "price_only": 844,
   "record_U": 8658,
   "record_Z": 3079
  },
  "2023": {
   "price_only": 441,
   "record_U": 4108,
   "record_Z": 1518
  },
  "2024": {
   "price_only": 1594,
   "record_U": 7419,
   "record_Z": 3089
  },
  "2025": {
   "price_only": 460,
   "record_U": 6898,
   "record_Z": 2531
  }
 },
 "sha256": "bfb57398d6e9a8f4269e35b9059df9ec0066cc1a985033ca199674461f3d0c46"
}
```

## 清单校验

- CSV 的 SHA256 与 JSON 一致；逐年分类计数、日期数、股票数及日期范围一致。
- 股票日主键唯一且已排序；全部代码属于深市主板 000/001/002/003，日期均不晚于 2025-12-31。
- 以下为空字段和非正数计数；非正的昨日成交量不自动等同于输入错误，需结合停牌等原始记录核实。

| 字段 | 空值行数 | 非空且 ≤ 0 行数 |
|---|---:|---:|
| pre_close | 0 | 0 |
| up_limit | 0 | 0 |
| down_limit | 0 | 0 |
| prev_vol_shares | 171 | 0 |

本次按脚本原样生成清单，没有修改读取或判定逻辑。日线起始边界之前的成交量未额外补取；昨日成交量字段若缺失，逐笔回放前必须处理，不能默认为零。


昨日成交量缺失的分类统计：

```json
{
  "missing_prev_vol_by_year": {
    "2020": 92,
    "2021": 33,
    "2022": 38,
    "2023": 8
  },
  "missing_prev_vol_by_reason": {
    "price_only": 3,
    "record_U": 155,
    "record_Z": 13
  },
  "missing_on_first_date": 36,
  "rows_by_reason": {
    "price_only": 4819,
    "record_U": 39915,
    "record_Z": 14541
  }
}
```

## 文件

- [tick_request.csv](/workspace/public/paper3/limitup_pilot/tick_request_001/tick_request.csv)
- [tick_request.json](/workspace/public/paper3/limitup_pilot/tick_request_001/tick_request.json)
- [校验和源代码哈希](tick_request_001_validation.json)
- [终端日志](/tmp/tick_request_001_ca25633_terminal.log)

待查看每年的清单规模后决定逐笔导出量。本次没有执行草案中的 S0/S1 或选择 parquet/btv2 的转换方案。
