# events_frozen_001 首次冻结报告

首次运行成功，退出码 0，耗时 227.094 秒。原脚本和默认参数未修改；未运行模型拟合、C++ 或付费调用。

## 输出与哈希

- 本容器目录：`/workspace/public/paper3/limitup_pilot/events_frozen_001`。
- 实验/C++ 容器对应共享目录：`/data/paper3/limitup_pilot/events_frozen_001`（挂载为 `/paper3` 时去掉 `/data`）。
- 源提交：`21f359a127dfc1301c719d9fe844f7538a038398`。
- `events.parquet`：120,488 行、381 列、178,962,661 字节；事件日期 2020-01-02 至 2025-12-30；输入日历截止 2025-12-31。日期与股票代码组合唯一，按日期、代码排序。
- 原脚本 `events.sha256.json` 中的 `all`：`c379a86989464795910e87bfe55436729614a6504f731ee67276c3e6a0444d2d`。
- `events.parquet` 文件 SHA256：`3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf`。
- `events.sha256.json` 文件 SHA256：`5d1d78262e289bac941861242c355504d1e7aff3eadc3d17a4759ef0d133e5a7`。

```bash
python experiments/limitup_pilot/freeze_events.py \
  --raw /workspace/public/paper3/data/raw \
  --out /workspace/public/paper3/limitup_pilot/events_frozen_001
```

使用既有 mamba_qlib_26 环境；缺少 Parquet 引擎，单独向 `/tmp/recap_freeze_events_deps` 安装 pyarrow 18.1.0（`--no-deps`），通过 PYTHONPATH 引入，未更换 NumPy/pandas/sklearn。完整命令、软件版本、源文件哈希和原始数据清单见附带 execution.json、run_plan.json、raw_input_sha256.json.gz。所选 4,437 个原始文件限定为 2020–2025，运行前后大小和 mtime 未变，源脚本哈希未变；未读取 2026 年行情内容。

## 样本口径

脚本的 `hold_by_year` 是 `hold_sample & next_intraday.notna()`，包括停牌后结算事件，属于持有决策口径。已通过预测层小试的口径是 `hold_sample & next_ok`，二元标签为 `cont`。闭环若承接预测层验收，应显式使用后者，不可直接使用前者。

| 测试年 | 脚本持有决策样本 | 原预测层训练样本 | 原预测层测试样本 |
| --- | ---: | ---: | ---: |
| 2023 | 8,777 | 43,575 | 8,764 |
| 2024 | 17,522 | 52,322 | 17,503 |
| 2025 | 15,310 | 69,841 | 15,272 |

预测层计数与先前 pilot_c2_001 已知计数全部一致。训练计数沿用原小试 2020-03-01 起点、测试年前训练、标签不得跨入测试年的约束；这只是核对原小试，不是替闭环制定新窗口。逐年键与标签哈希见 prediction_sample.sha256.json。完整特征 177 个，其中 Alpha158 158 个。

## Parquet 读回核对

原脚本在保存前的内存表上计算哈希。直接读回后有 3 列哈希不同：

- `industry`、`last_time` 的缺失对象变成 None；只在审计副本中将其替回 np.nan，原哈希完全恢复。
- `next_px_u` 从 object 布尔列变成 bool；只在审计副本中转回 object，原哈希完全恢复。其 dtype 变化也会使脚本的 numeric 列选择多一列，造成年度 numeric 哈希不同。

恢复上述表示后，381 列哈希和全部年度哈希均与原 JSON 一致。177 个持有特征以及 `cont`、`hold_ret`、`next_intraday` 的哈希直接读回即一致。原 parquet 和 JSON 均未修改；`all` 应理解为保存前表示的哈希。直接读回表示的 all 为 `dca1b666babd1bad8423d249b1fc95c31477baf56baf37ee371f6ab42df5435d`，准确值以 audit_summary.json 的 `readback_all` 为准。

冻结表按日期、代码排序，2025 年决策训练集的键集合与 determinism_001 完全相同，但训练行顺序不同；测试行顺序相同。训练顺序变化可能改变模型拟合，不能承诺冻结表重训能逐位复现旧基线。测试 next_intraday 与既有 CSV 读回差异最大约 9.97e-17，不能用 CSV 末位差异推断原标签不同。以上均未重训验证。

## 状态与证据

这是首次冻结；尚未完成三个独立进程（其中一次机器繁忙时）的哈希比较，因此不能排除跨进程特征计算差异。未启动闭环或修改冻结判定。

本地完整日志见 TERMINAL.md；本目录 REPORT.md 与仓库报告相同。仓库证据目录 `docs/limitup/data_audit/events_frozen_001_20261115/` 保存脚本、元数据、原日志和各列/样本哈希。大体积 parquet 留在共享磁盘，未提交到 Git。
