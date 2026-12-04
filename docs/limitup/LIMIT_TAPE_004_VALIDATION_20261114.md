# tick_tape_004：r3 首次真实带子校验与订单注入交付

2026-11-14。使用正式提交 `327b163` 的 r3，在独立干净检出目录运行。**保留子集结构校验通过：5,887 个股票日，失败 0；原始全集仍有 11 个失败，全部在冻结隔离名单中。** 这不表示订单注入对照已经通过。

## 范围与执行

输入实际位置为 `/workspace/public/paper3/limitup_pilot/tick_tape_004`（`/data/paper3/limitup_pilot/tick_tape_004` 指向同一位置；用户写的 `/paper3/...` 在本机不存在）。仅有 2023 年数据，242 个日期，20230103—20231229；6,059 对 day/tape 文件与 ready 清单完整对应，身份和昨收/涨停价逐项一致。

文件合计 **1,415,330,724 字节**（不含根目录汇总文件）；C++ manifest 报告 210.4 秒。Python 运行耗时 **259.730 秒**，退出码 0。运行前先执行该提交的已知答案测试，输出 `limit_tape: fill rules and checks OK`。没有读取 2026 年行情，没有启动其余年份或代理闭环。

原工作区有未提交的三个 r2 文件，所以未执行覆盖它们的 pull；在 `/tmp/recap_limit_tape_r3_327b163` 干净检出 `327b163` 后运行。正式校验命令仅传入 root、全新 out 和此前冻结的 exclude，延迟等参数全部使用 r3 默认值：

```bash
/root/mambaforge/envs/mamba_qlib_26/bin/python \
  /tmp/recap_limit_tape_r3_327b163/experiments/limitup_tick/limit_tape.py \
  --root /workspace/public/paper3/limitup_pilot/tick_tape_004 \
  --out /workspace/public/paper3/limitup_pilot/tick_tape_validation_004 \
  --exclude /tmp/recap_limit_tape_r3_327b163/docs/limitup/data_audit/limit_tape_003_review_20261114/excluded_stock_days.csv
```

标准输出和错误均写日志，本报告转录结果；原带子、校验器和冻结名单未改。

## 全集与保留子集

| 项目 | 股票日数 |
|---|---:|
| 原始全集 | 6,059 |
| 冻结隔离 | 172 |
| 其中源 qc=bad | 161 |
| 额外隔离的前瞻修簿 qc=ok | 11 |
| 保留子集 | 5,887 |
| 全集结构失败 | 11 |
| 保留子集结构失败 | **0** |

原始 11 个失败与前版同为缺 A、负余量和队列总量不一致，均保留原始证据；没有将全集数字改成零。新汇总的 QC/修簿条件所定义的隔离键集合，与此前 172 条名单完全相等。成交输出没有隔离股票日。

| 日期 | 隔离股票日数 |
|---|---:|
| 20230530 | 21 |
| 20230913 | 20 |
| 20230914 | 19 |
| 20230925 | 20 |
| 20231009 | 28 |
| 20231117 | 34 |
| 20231221 | 30 |

隔离占全集约 2.839%。这是事后引入的质量规则，结论范围仍是可完整重建的子集；其他年份尚未导出，本次不对跨年隔离率作推断。

## r3 成交输出

保留子集里 5,461 个股票日有 r3 首封记录、426 个无首封；567 个开盘即涨停（与无首封类别可重叠）。按脚本剔除无首封及开盘即涨停后，实际模拟 **4,922 个股票日 × 4 延迟 = 19,688 行**。

| 延迟 ms | 行数 | 未定行数 | 未定占比 | 成交率下界 | 成交率上界 |
|---|---:|---:|---:|---:|---:|
| 10 | 4,922 | 7 | 0.1422% | 72.1252% | 72.2674% |
| 50 | 4,922 | 24 | 0.4876% | 70.2560% | 70.7436% |
| 200 | 4,922 | 24 | 0.4876% | 69.7887% | 70.2763% |
| 1000 | 4,922 | 25 | 0.5079% | 68.3259% | 68.8338% |

各延迟的未定占比均未超过预设 1%，因此**没有触发对全部未定股票日的额外订单注入要求**。未定合计 80 行，涉及 52 个不同股票日，均保留 `filled=-1`，不填成成交或未成交。

| fill_kind | 行数 |
|---|---:|
| behind_filled | 13,806 |
| 空（未记录成交） | 5,780 |
| undetermined | 80 |
| emptied_without_ask | 22 |

不再出现旧 `marketable` 分类。这些上下界是 **r3 模拟器在现有规则下** 对未定项的包络，并非经独立撮合验证的真实成交率上下界；排队与砸板规则仍待订单注入对照。

## 200 股票日对照：请求已冻结，实际执行未完成

抽样池是上述 4,922 个有成交模拟输出的股票日。对 `namespace|trade_date|ts_code` 计算 SHA256 并按值取前 200 个，namespace 为 `limit-tape-r3-order-injection-20261114`。这是可复核的伪随机顺序；选择时未使用 Python 成交/收益结果。固定 50 ms、100 股、涨停价限价、当日不撤。

- [冻结的 200 条样本键及首封](data_audit/limit_tape_004_validation_20261114/injection_sample_200_frozen.csv)。
- [可交付 C++ 的完整请求表](data_audit/limit_tape_004_validation_20261114/injection_requests_200.csv)：另带到所时间、涨跌停价、昨收、昨日量和 Python 预期前方量/成交类别。
- [抽样方法与冻结哈希](data_audit/limit_tape_004_validation_20261114/injection_sample_registration.json)。
- [80 条未定请求](data_audit/limit_tape_004_validation_20261114/undetermined_requests.csv) 单独列出，当前仅作诊断交付，不要求突破 1% 规则追加全量回放。

该 200 条请求的 **Python 预期** 为 144 条 behind_filled、56 条未成交；没有未定项。这不是 C++ 实测结果。

已尝试以样本表第一条运行 `backtest_v2 --mode order-injection` 预检。**进程在动态链接阶段退出，尚未读取逐笔或执行撮合**：现有 `build/backtest_v2` 依赖 GLIBC_2.32/2.33/2.34/2.35/2.36/2.38，本机无法满足。配置、命令、二进制哈希、返回码和原始报错已归档；没有把这次启动失败算成一条有效对照，也没有替换样本补齐成功数。

另有独立于运行环境的时间语义差异，需要生产端对齐：

1. Python 使用原始时间戳，假想订单排在 `time <= arrival_time` 的**全部事件**之后。
2. 当前 `clock_model.cpp::build_path` 将一个 10 ms 桶里的事件分布在桶内部；`place` 的 conservative 场景只保证排在同价新增委托之后，并不保证排在同时间戳全部成交/撤单之后。`injection_replay.cpp` 又用 `placed_ns` 作为实际到所时间。因此仅把 order_uplink 改成 50 ms、scenario 改成 conservative，不能宣称与 Python 是相同协议。
3. 下一次 C++ 对照须固定原始首封时间 + 50 ms（午休按 r3 顺延规则），不叠加行情下行/计算延迟；处理完到所时间戳上的全部市场事件后插入，记录实际到所时刻、到所前最后市场事件 seq、涨停价前方量、卖一价量、逐笔成交及最终成交量。不要为匹配结果事后调整延迟或桶内位置。
4. 每股票日独立订单/账户，100 股限价等于请求涨停价，无撤单；成交与否按累计成交满 100 股判定，同时保留任何部分成交。先验证到所时点和市场事件游标，再比较前方量与成交，差异逐条留证。

所以本次停止在 **Python r3 结构校验与请求交付**；需要在兼容机器重建/运行引擎，并按上述原始时间戳排序设置对照后，才能关闭 200 条验证。没有用新实现抄写 Python 规则来冒充独立验证。

## 砸板规则仍未覆盖

本次四档延迟输出中 `board_opened` 为 **0 行**，因此真实带子结果没有覆盖“队列被砸空且卖一仍有至少 100 股”的成交分支。即使日后 200 条随机样本全部一致，也须在报告中说明该分支是否实际命中；未命中就不能据此确认引擎更新卖单余量与写成交行的先后顺序。需源代码执行顺序检查或另列有明确触发条件的定向用例，不能把随机样本的通过外推到未覆盖分支。

## 文件与复核边界

- 稳定本机输出目录：`/workspace/public/paper3/limitup_pilot/tick_tape_validation_004/`，包含 `REPORT.md`、`fills.csv`、`checks.json`、运行记录和终端日志。
- [原始终端摘要](data_audit/limit_tape_004_validation_20261114/terminal.log)、[完整 checks](data_audit/limit_tape_004_validation_20261114/checks.json)、[运行版本和哈希](data_audit/limit_tape_004_validation_20261114/execution.json)。
- [请求覆盖和文件大小核查](data_audit/limit_tape_004_validation_20261114/inventory.json)、[输出与名单交叉核对](data_audit/limit_tape_004_validation_20261114/output_audit.json)。
- [注入预检报错](data_audit/limit_tape_004_validation_20261114/injection_smoke_terminal.log)、[预检命令](data_audit/limit_tape_004_validation_20261114/injection_smoke_command.json)。
- 证据目录包括 C++ 生产者/注入时钟代码快照及每个 day 文件哈希；外置 fills 和注入二进制哈希见 [external_artifacts.json](data_audit/limit_tape_004_validation_20261114/external_artifacts.json)，其余归档文件由 [SHA256SUMS.json](data_audit/limit_tape_004_validation_20261114/SHA256SUMS.json) 覆盖。

本次验证了 r3 已实现的队列/首封序号约束与输出隔离，没有重读原始 parquet 独立核算全部首封前特征，也没有完成订单注入成交验证。合同 v2 重跑、深市主板日线子集、其他年份和代理闭环均未启动。

用户已明确后续 C++ 由其执行；具体交接见 [C++ 执行清单](LIMIT_TAPE_004_CPP_INJECTION_HANDOFF_20261114.md)。已提供只读 CSV 的 `experiments/limitup_tick/compare_injection.py`，通过 10 项合成检查；这不是实际 C++ 对照结果。后续本侧不再启动 C++。
