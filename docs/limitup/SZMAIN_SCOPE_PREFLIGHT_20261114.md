# 深市主板 10% 范围定义：运行前核查

日期：2026-11-14。核查提交 `1290b8115dbe6665234e344b611285f951426d30`。只读构建样本并调用当前 restrict_market；没有训练模型、没有读取 2026 年行情，未修改合同 v2、模型脚本或原始数据。

## 1. 实际事件表的排除数量

使用 build_events 的合同 v2。为避免无关的特征计算，审计不计算 Alpha158；这一点不改变样本筛选逻辑，也不属于一次修改模型默认配置的试验。先保留停牌结算事件构建一次事件表，再分别核对预测脚本的 next_ok 样本和决策脚本的保留停牌样本。

| 样本路径 | 深市主板保留数 | dropped_not_10pct_limit | 非已知上市首日的额外排除 |
|---|---:|---:|---:|
| prediction | 54,142 | 133 | 0 |
| decision | 54,222 | 133 | 0 |

逐年排除：

| 年份 | prediction | decision |
|---|---:|---:|
| 2020 | 54 | 54 |
| 2021 | 33 | 33 |
| 2022 | 38 | 38 |
| 2023 | 8 | 8 |
| 2024 | 0 | 0 |
| 2025 | 0 | 0 |

**筛选预检通过。**

这里的通过只表示范围筛选与已核实身份名单一致，不是预测或决策层的统计验收结果。

## 2. 逐笔身份与低价股核对

另对原 tick_request_001 的 59,275 行直接调用本次提交的 restrict_market：排除 133 行，键集合与已核实的 133 条上市首日完全相同，保留 59,142 行。此前比值越界但符合按分取整的 58 行全部保留。这个核对包含 price_only，故保留数不应和模型的供应商条件样本直接相等。

## 3. 证据

- [结构化摘要](data_audit/szmain_scope_preflight_20261114/summary.json)
- [预测路径完整排除名单](data_audit/szmain_scope_preflight_20261114/prediction_dropped_not_10pct.csv)
- [决策路径完整排除名单](data_audit/szmain_scope_preflight_20261114/decision_dropped_not_10pct.csv)
- [预测路径额外排除](data_audit/szmain_scope_preflight_20261114/prediction_unexpected_drops.csv)
- [决策路径额外排除](data_audit/szmain_scope_preflight_20261114/decision_unexpected_drops.csv)
- [逐笔清单与 58 条取整记录核对](data_audit/szmain_scope_preflight_20261114/tick_request_crosscheck.json)
- [证据 SHA256](data_audit/szmain_scope_preflight_20261114/manifest.json)

只读脚本：experiments/limitup_pilot/audit_szmain_scope.py。运行目录为 /workspace/public/paper3/limitup_pilot/szmain_scope_preflight_001；原始日志在 /tmp/szmain_scope_preflight_001.log。

```bash
/root/mambaforge/envs/mamba_qlib_26/bin/python experiments/limitup_pilot/audit_szmain_scope.py \
  --raw /workspace/public/paper3/data/raw \
  --expected-listing-days docs/limitup/data_audit/tick_request_volume_backfill_20261114/no_prior_history_133.csv \
  --out <全新目录>
```

后续模型运行沿用既定顺序：先完成合同 v2 的全市场更正性重跑与门槛核验，再运行深市主板子集；本次没有越过该顺序启动拟合。
