# 2025 年持有模型复现诊断：determinism_001

2026-11-15。按提交 `4a68b13` 的默认配置完成一次诊断，共 30 次拟合；没有修改任何冻结实验输出，没有额外拟合。

**结论：本次没有复现原差异，原问题仍未解决。** 默认线程和单线程下，五个种子各重复三次都逐位一致；默认与单线程之间也逐位一致。所有最大绝对差、差异事件数和阈值翻转数均为 0。

因此没有触发“默认线程有差异、单线程无差异”的已定分支，也没有触发“单线程仍有差异”的分支。不能将多线程浮点求和确认为根因，不能把本次结果写成“单线程已经修复”。全样本按比例规则的正式验收仍待定；持有预测层已通过的 (a)(b)(c) 结果保留，本诊断不用于重新判定。

## 覆盖范围与结果

训练 69,964 个事件，测试 15,310 个事件，177 个特征；预测目标为 `next_intraday`。同一个进程、同一次 `build_events`，先默认线程，再单线程；各模式 5 个种子 × 3 次重复。默认 OpenMP 128、OpenBLAS 64 线程，单线程上下文内每次拟合的各线程池均核实为 1。

| 模式 | 种子 | 三次预测哈希前 16 位 | 最大绝对差 | 差异事件 | 翻转次数（对第一次） |
|---|---:|---|---:|---:|---|
| default | 0 | 6dc25f208465a31b / 6dc25f208465a31b / 6dc25f208465a31b | 0.0 | 0 | [0, 0, 0] |
| default | 1 | b2424a6abfd44be2 / b2424a6abfd44be2 / b2424a6abfd44be2 | 0.0 | 0 | [0, 0, 0] |
| default | 2 | a216936016355cc5 / a216936016355cc5 / a216936016355cc5 | 0.0 | 0 | [0, 0, 0] |
| default | 3 | 2491cfe05c5696db / 2491cfe05c5696db / 2491cfe05c5696db | 0.0 | 0 | [0, 0, 0] |
| default | 4 | 6c09d63608115afa / 6c09d63608115afa / 6c09d63608115afa | 0.0 | 0 | [0, 0, 0] |
| 1 | 0 | 6dc25f208465a31b / 6dc25f208465a31b / 6dc25f208465a31b | 0.0 | 0 | [0, 0, 0] |
| 1 | 1 | b2424a6abfd44be2 / b2424a6abfd44be2 / b2424a6abfd44be2 | 0.0 | 0 | [0, 0, 0] |
| 1 | 2 | a216936016355cc5 / a216936016355cc5 / a216936016355cc5 | 0.0 | 0 | [0, 0, 0] |
| 1 | 3 | 2491cfe05c5696db / 2491cfe05c5696db / 2491cfe05c5696db | 0.0 | 0 | [0, 0, 0] |
| 1 | 4 | 6c09d63608115afa / 6c09d63608115afa / 6c09d63608115afa | 0.0 | 0 | [0, 0, 0] |

各模式间同种子的逐事件预测也完全相同，核验见完整 `audit_summary.json`。只比较同种子重复结果，不要求不同种子的预测相同。

## 与原 2025 年两份汇总的只读对照

从保存的默认线程预测、测试事件收益和原统计函数重建完整模型阈值汇总，仅作取证。包括没有事件的最后一个交易日；交易日历来自 2025 年日线文件名，未额外读取行情内容。

| 原始记录 | 持有次数净差（五种子合计） | sel 均值差 | sel SE 差 | sel z 差 | 水平及持有比例吻合 |
|---|---:|---:|---:|---:|---|
| `decision_c2_001` | -4 | -0.00204050989633 | -0.000380612996585 | +0.0457285620715 | 否 |
| `decision_c2_002` | 0 | +0 | +0 | +0 | 是 |

本次重建与 `decision_c2_002` 的完整模型阈值水平及持有比例精确吻合；与 `decision_c2_001` 的原差异仍在。这不证明其中一份必然正确，也不重建六个去组模型的比较结果。净差 4 次不等于只改变了 4 个事件，原始逐事件预测没有保存，无法逐笔定位。

## 证据边界与冻结前待办

- 本次比较的是单进程内的重复拟合及线程模式，不覆盖独立进程或两个原始脚本的完整前序调用链。
- 原始输入的 4,437 个 SHA256 与第 1 关完全一致；30 次拟合前的训练和测试输入指纹一致。模型、特征、读取源码哈希未变，六份冻结输出的哈希仍与正式运行记录相符。
- 下一步应在新的诊断设计中保存两个原始调用路径的事件键、特征/标签矩阵指纹、逐种子预测及模型状态，比较独立进程和调用顺序。此处仅记录待办，本次没有自动增加真实拟合或重跑正式实验。
- 单线程可以作为未来的执行约束，但本次不足以据此关闭复现问题；闭环冻结前仍需明确处理，付费代理与 20 个提议的成本试验本次均未启动。

## 耗时

全程 564.147 秒（含数据构建、指纹计算和预测保存）。下表仅计原拟合函数的耗时；两模式按固定先后顺序执行，不解释成普遍加速保证。

| 模式 | 拟合数 | 总拟合秒数 | 单次均值秒数 |
|---|---:|---:|---:|
| default | 15 | 182.002 | 12.133 |
| single | 15 | 146.566 | 9.771 |

## 复现与文件

运行提交 `4a68b1339b1ea793581a7862b0bf80b3cd4ea902`。原脚本保持原样；一个转发包装器记录原 `fit_predict` 的返回数组、事件键、输入指纹和时间，未改变参数或增加拟合。默认种子 0–4、2025 年、三次重复，原始数据截止 2025-12-31；不读 2026 年市场内容。

`predictions.npz` 含 30 个数组，键为 `default_seed0_repeat0` 等；每个数组按 `test_events.csv.gz` 行序对齐。`train_event_keys.csv.gz` 保存训练行序。完整 SHA256、实际线程池和调用顺序保存在 `fit_calls.json`。

- [原诊断输出](data_audit/determinism_001_20261115/determinism.json)
- [逐事件复核与历史对照](data_audit/determinism_001_20261115/audit_summary.json)
- [30 次完整预测](data_audit/determinism_001_20261115/predictions.npz)
- [测试事件键和 next_intraday](data_audit/determinism_001_20261115/test_events.csv.gz)
- [训练事件键](data_audit/determinism_001_20261115/train_event_keys.csv.gz)
- [命令、环境与源码哈希](data_audit/determinism_001_20261115/execution.json)
- [每次拟合线程、耗时及输入指纹](data_audit/determinism_001_20261115/fit_calls.json)
- [原始文件哈希](data_audit/determinism_001_20261115/raw_input_sha256.json.gz)
- [只捕获已有拟合的包装器](data_audit/determinism_001_20261115/run_capture.py)
- [无重拟合的输出核验](data_audit/determinism_001_20261115/audit_predictions.py)
- [证据文件校验和](data_audit/determinism_001_20261115/SHA256SUMS)

## 完整终端输出

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
{'threads': 'default', 'seed': 0, 'sha256': ['6dc25f208465a31b', '6dc25f208465a31b', '6dc25f208465a31b'], 'max_abs_diff': 0.0, 'events_with_any_diff': 0, 'decision_flips_vs_first': [0, 0, 0]}
{'threads': 'default', 'seed': 1, 'sha256': ['b2424a6abfd44be2', 'b2424a6abfd44be2', 'b2424a6abfd44be2'], 'max_abs_diff': 0.0, 'events_with_any_diff': 0, 'decision_flips_vs_first': [0, 0, 0]}
{'threads': 'default', 'seed': 2, 'sha256': ['a216936016355cc5', 'a216936016355cc5', 'a216936016355cc5'], 'max_abs_diff': 0.0, 'events_with_any_diff': 0, 'decision_flips_vs_first': [0, 0, 0]}
{'threads': 'default', 'seed': 3, 'sha256': ['2491cfe05c5696db', '2491cfe05c5696db', '2491cfe05c5696db'], 'max_abs_diff': 0.0, 'events_with_any_diff': 0, 'decision_flips_vs_first': [0, 0, 0]}
{'threads': 'default', 'seed': 4, 'sha256': ['6c09d63608115afa', '6c09d63608115afa', '6c09d63608115afa'], 'max_abs_diff': 0.0, 'events_with_any_diff': 0, 'decision_flips_vs_first': [0, 0, 0]}
{'threads': 1, 'seed': 0, 'sha256': ['6dc25f208465a31b', '6dc25f208465a31b', '6dc25f208465a31b'], 'max_abs_diff': 0.0, 'events_with_any_diff': 0, 'decision_flips_vs_first': [0, 0, 0]}
{'threads': 1, 'seed': 1, 'sha256': ['b2424a6abfd44be2', 'b2424a6abfd44be2', 'b2424a6abfd44be2'], 'max_abs_diff': 0.0, 'events_with_any_diff': 0, 'decision_flips_vs_first': [0, 0, 0]}
{'threads': 1, 'seed': 2, 'sha256': ['a216936016355cc5', 'a216936016355cc5', 'a216936016355cc5'], 'max_abs_diff': 0.0, 'events_with_any_diff': 0, 'decision_flips_vs_first': [0, 0, 0]}
{'threads': 1, 'seed': 3, 'sha256': ['2491cfe05c5696db', '2491cfe05c5696db', '2491cfe05c5696db'], 'max_abs_diff': 0.0, 'events_with_any_diff': 0, 'decision_flips_vs_first': [0, 0, 0]}
{'threads': 1, 'seed': 4, 'sha256': ['6c09d63608115afa', '6c09d63608115afa', '6c09d63608115afa'], 'max_abs_diff': 0.0, 'events_with_any_diff': 0, 'decision_flips_vs_first': [0, 0, 0]}
```
