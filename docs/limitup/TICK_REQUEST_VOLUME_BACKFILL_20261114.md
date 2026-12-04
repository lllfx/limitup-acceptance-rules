# 逐笔清单昨日成交量：补值完成

日期：2026-11-14。已实际写出补值后的清单，不再只是列出问题。

## 可直接交付逐笔机器的文件

- [tick_request_ready.csv](/workspace/public/paper3/limitup_pilot/tick_request_001_backfilled/tick_request_ready.csv)
- [tick_request_ready.json](/workspace/public/paper3/limitup_pilot/tick_request_001_backfilled/tick_request_ready.json)

共 **59,142 个股票日**。昨收、涨停价、跌停价、昨日成交量四列均无空值；昨日成交量均为正数。日期仍限于 2020–2025，保留 price_only。

处理方式：36 条起点缺失取本地 2019-12-31 日线；两条老股取停牌前最后一条日线；133 条上市首日没有此前个股成交量，单独隔离在 no_prior_history_133.csv，不伪造为零。

这个隔离仅用于本次逐笔导出交付，不修改合同 v2 或日线试验样本。比值越界但符合 10% 价格取整的 58 条未据此剔除。后续新版合同仍由用户登记。

## 两条老股已补，不是等待补下载

| 股票日 | 上一条个股日线 | 补入 prev_vol_shares（股） |
|---|---|---:|
| 2020-01-03 / 002115.SZ | 2019-12-18 | 31,084,273 |
| 2020-11-09 / 000029.SZ | 2016-09-13 | 22,065,514 |

读取现有 suspend_d 确认：002115 在 2019-12-19 停牌、2020-01-03 复牌；000029 在 2016-09-14 停牌、2020-11-09 复牌。查询到的临近日期有停牌记录。中间没有日线不是应当填造的交易日。

已使用 AKShare 1.18.88 的 stock_zh_a_hist 独立查询不复权日线：002115 查询 2019-12-01 至 2020-01-03；000029 查询 2016-09-01 至 2020-11-09。接口原始返回代码和日期范围均核验，两个来源的前一交易日期一致。未调用会先下载 2026 行情再截取的全历史接口。

东财成交量以整数手显示，分别为 310,843 手和 220,655 手，与本地更精确的 310,842.73 手、220,655.14 手仅差 27 股、14 股。补值使用本地精确数值，不用整数手覆盖；没有新增需要从其他来源补写的原始日线。

“昨日成交量”在这里沿用原导出脚本 groupby.shift 的含义，即该股票上一条交易日线的成交量，不是上一市场交易日的成交量。回放前不能把这两种含义混用。

## 完整补值主表与逐笔证据

保留原 tick_request_001 不动。补值后的完整主表 [tick_request.csv](/workspace/public/paper3/limitup_pilot/tick_request_001_backfilled/tick_request.csv) 仍为 59,275 行，只改了 38 个 prev_vol_shares 单元格；其中 133 个上市首日保持空值，供审计追溯。直接导出请使用上面的 ready 文件。

- [38 条补值来源](data_audit/tick_request_volume_backfill_20261114/volume_backfill_38.csv)
- [133 条无前序历史的上市首日](data_audit/tick_request_volume_backfill_20261114/no_prior_history_133.csv)
- [AKShare 与停复牌核对](data_audit/tick_request_volume_backfill_20261114/provider_and_suspension_checks.json)
- [AKShare 002115 原始请求结果](data_audit/tick_request_volume_backfill_20261114/akshare_history_002115.json)
- [AKShare 000029 原始请求结果](data_audit/tick_request_volume_backfill_20261114/akshare_history_000029.json)
- [可用清单摘要](data_audit/tick_request_volume_backfill_20261114/tick_request_ready.json)
- [补值追溯清单](data_audit/tick_request_volume_backfill_20261114/backfill_manifest.json)

## 复现

```bash
python experiments/limitup_pilot/backfill_tick_request_volume.py \
  --raw /workspace/public/paper3/data/raw \
  --request /workspace/public/paper3/limitup_pilot/tick_request_001/tick_request.csv \
  --audit /workspace/public/paper3/limitup_pilot/tick_request_scope_audit_001c \
  --out <全新目录>
```

脚本只用已核实的本地前序日线进行确定性补值，AKShare 为独立日期/精度交叉核对。AKShare 及依赖安装在 /tmp 的独立目录，未改实验 Python 环境。

原始行情、原始清单、合同 v2、冻结模型代码及模型结果均未修改；未训练模型、未执行逐笔回放。
