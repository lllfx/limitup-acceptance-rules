# 阶段 B/C 缓存列顺序重核

源提交：`8512bffabc3f2f04c8beeacc7606fe9ba079198c`。原始阶段和缓存保留，重拟合仅写入新目录。

## 结果

| 阶段 | 重算有效提议 | 涉及重拟合的提议 | 别名特征集合 | 重拟合有序模型 | 逐提议结论变化 F / naive / ttest / sign | 采纳改变的运行 | F 语言模型前移 原→重核 | F 随机前移 原→重核 |
|---|---:|---:|---:|---:|---|---:|---|---|
| B | 842 | 6 | 2 | 4 | 0 / 0 / 0 / 0 | 0 | 8 → 8 | 6 → 6 |
| C | 830 | 105 | 8 | 17 | 0 / 3 / 2 / 7 | 1 | 0 → 0 | 0 → 0 |

“涉及重拟合的提议”包含受影响父模型与子模型的比较。C 的 105 条不等于最初发现的 30 条直接别名记录：父模型重拟合后，后续提议的增益也需要重算。

逐提议接受数（沿已记录路径，原→重核）：

| 阶段 | 提议者 | 有效提议 | F | naive | ttest | sign |
|---|---|---:|---|---|---|---|
| B | llm | 460 | 17 → 17 | 351 → 351 | 94 → 94 | 288 → 288 |
| B | random | 382 | 9 → 9 | 247 → 247 | 60 → 60 | 171 → 171 |
| C | llm | 454 | 0 → 0 | 266 → 269 | 14 → 16 | 220 → 223 |
| C | random | 376 | 0 → 0 | 238 → 238 | 39 → 39 | 140 → 140 |

## 按事先规则判读

- 阶段 B：采纳改变 0 次运行；未触发整阶段重跑。接受结论、采纳选择和最终部署头均未改变。
- 阶段 C：采纳改变 1 次运行；未触发整阶段重跑。存在变化，原数与重核数并列报告。

阶段 C 为描述性实验，不套用阶段 B 的通过门槛。此重核沿已记录路径计算；一旦采纳改变，不能视作修复后的闭环重跑，后续提议仍来自原反馈。

C 的 `loop_R2_llm_3` 第 3 轮采纳索引由 0 变为 5（索引从 0 开始，即第 1 项改为第 6 项）；其后续轮次的提议仍由原反馈产生，需要单列披露。

## 补充检查：每轮部署头

原重核脚本比较最终部署头；另做只读检查，逐轮重算部署检验与比较基准，未进行额外拟合。B 共 472 项比较，0 变化；C 共 396 项比较，记录如下。

```json
[
  {
    "run": "loop_R2_llm_6",
    "round": 2,
    "rule": "sign",
    "stored_accepted": false,
    "corrected_accepted": true,
    "stored_against": [
      "streak - dmax(streak)",
      "rank(streak)"
    ],
    "corrected_against": [
      "streak - dmax(streak)",
      "rank(streak)"
    ]
  },
  {
    "run": "loop_R2_llm_6",
    "round": 3,
    "rule": "sign",
    "stored_accepted": true,
    "corrected_accepted": true,
    "stored_against": [
      "streak - dmax(streak)",
      "rank(streak)"
    ],
    "corrected_against": [
      "streak - dmax(streak)",
      "rank(streak)",
      "log(amount * 1000 + 1) - log_amt20",
      "rank(turnover_ratio)"
    ]
  }
]
```

C 的 `loop_R2_llm_6` 在 sign 规则下第 2 轮部署检验由拒绝变为接受，第 3 轮的比较基准随之改变；第 3 轮仍接受，路径随后汇合，最终部署头未变。该变化不改变搜索采纳次数，也不触发预先规定的整阶段重跑条件。

## 具体变化

### C: loop_R2_llm_2

```json
{
  "touched": 10,
  "verdict_changes": [
    {
      "round": 2,
      "index": 5,
      "rule": "ttest",
      "stored": false,
      "stored_lower95": -0.00021085251131684044,
      "corrected_lower95": 6.228446716628278e-05
    }
  ],
  "adoption_changes": [],
  "max_abs_change_promo_mean": 0.00047273092371652925,
  "deployed_moved": {
    "F": {
      "stored": false,
      "corrected": false,
      "same_head": true
    },
    "naive": {
      "stored": true,
      "corrected": true,
      "same_head": true
    },
    "ttest": {
      "stored": false,
      "corrected": false,
      "same_head": true
    },
    "sign": {
      "stored": true,
      "corrected": true,
      "same_head": true
    }
  }
}
```

### C: loop_R2_llm_3

```json
{
  "touched": 19,
  "verdict_changes": [
    {
      "round": 4,
      "index": 2,
      "rule": "sign",
      "stored": false,
      "stored_lower95": 9.505327451904964e-05,
      "corrected_lower95": 0.0001227425845563427
    },
    {
      "round": 4,
      "index": 5,
      "rule": "sign",
      "stored": false,
      "stored_lower95": -0.000898109804326325,
      "corrected_lower95": -0.0009498462658624114
    },
    {
      "round": 4,
      "index": 6,
      "rule": "sign",
      "stored": false,
      "stored_lower95": -0.0003401962003450472,
      "corrected_lower95": -0.00037938685102518305
    }
  ],
  "adoption_changes": [
    {
      "round": 3,
      "stored": 0,
      "corrected": 5
    }
  ],
  "max_abs_change_promo_mean": 0.0001701841848683861,
  "deployed_moved": {
    "F": {
      "stored": false,
      "corrected": false,
      "same_head": true
    },
    "naive": {
      "stored": true,
      "corrected": true,
      "same_head": true
    },
    "ttest": {
      "stored": false,
      "corrected": false,
      "same_head": true
    },
    "sign": {
      "stored": true,
      "corrected": true,
      "same_head": true
    }
  }
}
```

### C: loop_R2_llm_6

```json
{
  "touched": 18,
  "verdict_changes": [
    {
      "round": 2,
      "index": 2,
      "rule": "sign",
      "stored": false,
      "stored_lower95": -0.00021085251131684044,
      "corrected_lower95": -0.0005414931288584181
    },
    {
      "round": 3,
      "index": 2,
      "rule": "sign",
      "stored": true,
      "stored_lower95": -0.001714444124570094,
      "corrected_lower95": -0.0012291006068172604
    },
    {
      "round": 3,
      "index": 7,
      "rule": "sign",
      "stored": true,
      "stored_lower95": -0.0005698141867469063,
      "corrected_lower95": -0.000877940809603952
    }
  ],
  "adoption_changes": [],
  "max_abs_change_promo_mean": 0.00047273092371652925,
  "deployed_moved": {
    "F": {
      "stored": false,
      "corrected": false,
      "same_head": true
    },
    "naive": {
      "stored": true,
      "corrected": true,
      "same_head": true
    },
    "ttest": {
      "stored": false,
      "corrected": false,
      "same_head": true
    },
    "sign": {
      "stored": true,
      "corrected": true,
      "same_head": true
    }
  }
}
```

### C: loop_R2_llm_8

```json
{
  "touched": 9,
  "verdict_changes": [
    {
      "round": 2,
      "index": 1,
      "rule": "sign",
      "stored": false,
      "stored_lower95": -0.003235669916501304,
      "corrected_lower95": -0.0017881122502739816
    },
    {
      "round": 2,
      "index": 3,
      "rule": "naive",
      "stored": false,
      "stored_lower95": -0.0011443717282448404,
      "corrected_lower95": -6.854701530680212e-06
    },
    {
      "round": 2,
      "index": 5,
      "rule": "naive",
      "stored": false,
      "stored_lower95": -0.0005786165658953465,
      "corrected_lower95": -0.000532678208803782
    },
    {
      "round": 2,
      "index": 6,
      "rule": "naive",
      "stored": false,
      "stored_lower95": -0.0012624643893124625,
      "corrected_lower95": -0.0007619728285182916
    },
    {
      "round": 2,
      "index": 7,
      "rule": "ttest",
      "stored": false,
      "stored_lower95": -0.00017839026717007865,
      "corrected_lower95": -8.598784273381539e-05
    }
  ],
  "adoption_changes": [],
  "max_abs_change_promo_mean": 0.0007127106321574103,
  "deployed_moved": {
    "F": {
      "stored": false,
      "corrected": false,
      "same_head": true
    },
    "naive": {
      "stored": true,
      "corrected": true,
      "same_head": true
    },
    "ttest": {
      "stored": false,
      "corrected": false,
      "same_head": true
    },
    "sign": {
      "stored": true,
      "corrected": true,
      "same_head": true
    }
  }
}
```


## 执行与完整性

- 两阶段并发运行原版 `recheck_order.py`，未加 `--all`，未覆盖默认种子或统计规则；默认 `n_jobs=32`，每次模型拟合为单线程。
- 合成 `test_loop.py` 通过；所需原缓存预检全部存在。
- 阶段 B 重拟合 4 个有序模型，阶段 C 重拟合 17 个；每模型 3 年 × 5 种子，共 315 次拟合。
- 原输入 5165 个文件的运行前后 SHA256 一致；未改原缓存、账本、汇总或冻结表。
- 冻结表 SHA256：`3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf`。
- 重读晋级窗用途：事先登记的核对/敏感性分析；没有新提议、没有语言模型调用、API 费用为 0，没有读取 2026 年行情数据。
- 开始 UTC：2026-11-17T08:37:21.045538+00:00；结束 UTC：2026-11-17T08:44:44.141373+00:00；总耗时 443.1 秒（含预检和输入哈希）。

## 文件

- [阶段 B 原始输出](data_audit/loop_order_recheck_001_20261117/loop_B_001_recheck/REPORT.md)；[机器可读结果](data_audit/loop_order_recheck_001_20261117/loop_B_001_recheck/recheck.json)。
- [阶段 C 原始输出](data_audit/loop_order_recheck_001_20261117/loop_C_001_recheck/REPORT.md)；[机器可读结果](data_audit/loop_order_recheck_001_20261117/loop_C_001_recheck/recheck.json)。
- 证据目录 `loop_order_recheck_001/` 内的 `summary.json`、`interpretation.json`、`preflight_B.json`、`preflight_C.json`、`command_B.json`、`command_C.json` 和前后输入哈希保留执行证据。
- `head_transition_check.json` 和 `head_transition_check.py` 保留逐轮部署头补充检查的结果与代码。

这里的 `/workspace/public/paper3/` 对应实验容器的 `/data/paper3/`（另一容器可能挂载为 `/paper3/`）。

归档入口：[证据说明与完整性清单](data_audit/loop_order_recheck_001_20261117/README.md)。原始报告逐字保存在证据目录；本页仅调整仓库内的文件链接与目录说明。
