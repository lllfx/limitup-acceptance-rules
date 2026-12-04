# 给 C++ 侧执行：tick_tape_004 的 200 股票日订单注入对照

2026-11-14。Python 侧已完成 r3 首次真实数据校验；后续 C++ 编译和执行全部由你在 C++ 机器完成。**无需重导全年带子，也不启动其他年份、日线实验或代理闭环。**

当前门槛已满足：raw 6,059 个股票日，隔离 172 个，保留 5,887 个；`failed_checks_raw=11`、`failed_checks_eligible=0`。模拟输出为 4,922 个股票日 × 4 延迟；四档未定占比均低于 1%，本次只要求固定的 200 股票日独立对照。

## 1. 取文件并编译

拉取 `limitup-rsi` 的本次报告提交。从 Recap 仓库取：

```text
docs/limitup/data_audit/limit_tape_004_validation_20261114/injection_requests_200.csv
docs/limitup/data_audit/limit_tape_004_validation_20261114/injection_sample_registration.json
```

第一份 CSV 已包含 200 条确切请求，不要重新抽样，也不要因回放失败替换股票。列有日期、带后缀股票代码、首封 seq/time、50 ms 延迟、100 股、到所时间、涨跌停价、昨收、昨日成交量，以及 Python 前方量和成交预期。`up_limit/down_limit/pre_close` 是元，C++ `price_raw` 应用十进制转换为 ×10000 整数；数量是股。

用 C++ 机器本机工具链重新编译/运行 `backtest_v2`。当前实验容器里的旧二进制依赖较新 GLIBC，动态链接即失败，不能直接在该容器执行；其失败没有产生任何有效对照结果。

## 2. 先实现或选用严格的到所排序

现有 `conservative` 场景不能直接使用：它只保证排在同价新增委托之后；现有 `build_path` 还会把原始 10 ms 时间戳分配成桶内潜在时刻。这与 Python r3 的固定规则不同。

请在独立验证入口实现显式模式 **`raw_after_timestamp`**（这是待实现的模式名，不是当前已存在的 CLI 参数）：

1. 只读取请求 CSV 中的 2023 年股票日，每只股票独立回放、独立账户。使用与 tick_tape_004 相同的原始源和精确重复去重规则；不对隔离股票日回放，不作前瞻修簿。
2. 首封为请求给定的 `first_seal_seq/first_seal_time`，不要用旧首封或重新选择其他入场点。可以断言该时点涨停买量为正、卖一量为零；不满足就报错。
3. 到所时刻严格等于 CSV 的 `arrival_time`，即原始首封时间加 50 ms，午休按 r3 顺延。不要额外叠加默认行情下行、计算耗时或随机抖动；不要把“看到首封”的时间换成桶内潜在时刻。
4. 先按原始市场事件顺序处理完 **时间戳不晚于 arrival_time 的全部委托、成交、撤单**，再插入自己的 100 股涨停价买单；同时间戳事件全部排在自己前面。下一条未处理市场事件若存在，其时间必须严格大于 arrival_time。
5. 到所前方量只计自己的买单进入前，涨停价已存在的真实买量，不包含自己的 100 股。保留到所时刻卖一价格和数量作为独立证据。
6. 买单当日不主动撤；持续回放到收盘，保留每笔成交和任何部分成交。累计成交满 100 股才对应 `filled=1`。不能只看最终订单状态，也不能拿 Python 的 filled 值决定 C++ 成交。

不要为了对齐数字调整延迟、修改封板时刻或改变隔离名单。先对 CSV 第一条进行预检，确认时间、事件游标和价格单位正确后，再把同一套设置应用到全部 200 条；失败样本照样回传 error。

## 3. 运行全部 200 条并回传结果

建议新建独立输出目录，例如 `tick_tape_injection_004_001/`；保留配置、请求文件、引擎版本/源码提交、二进制 SHA256 和完整日志。输入源和请求 CSV 也应记录哈希。

必须交付 `injection_results_200.csv`，每条请求恰好一行。表头：

```csv
trade_date,ts_code,first_seal_seq,first_seal_time,latency_ms,qty_shares,side,price_raw,arrival_time,prev_market_seq,prev_market_time,next_market_seq,next_market_time,front_qty,ask1_px,ask1_qty,filled_qty,first_fill_time,engine_mode,status,error
```

字段约定：

| 字段 | 要求 |
|---|---|
| trade_date / ts_code | 原始 YYYYMMDD / 六位代码加 .SZ；保留前导零 |
| first_seal_seq / first_seal_time | 实际采用的首封，必须与请求一致 |
| latency_ms / qty_shares | 50 / 100 |
| side / price_raw | buy / 请求涨停价 ×10000 |
| arrival_time | 实际生效的到所时间，HHMMSSmmm，与请求一致 |
| prev_market_seq / prev_market_time | 插入前最后一条已处理市场事件的 seq/time，包含全部事件类型 |
| next_market_seq / next_market_time | 插入时下一条未处理市场事件；若已经全天结束，两者填 0 |
| front_qty | 插入前涨停价买方量，不含自己的 100 股 |
| ask1_px / ask1_qty | 插入前卖一，价格 ×10000、数量股；无卖单填 0 |
| filled_qty | 当日累计实际模拟成交量，允许 0—100，部分成交不能隐藏 |
| first_fill_time | 首笔成交时间；无成交填 0 |
| engine_mode | raw_after_timestamp |
| status / error | 成功填 ok 和空字符串；失败填 error 和具体原因，不跳过该行 |

此外回传逐笔成交明细（日期、代码、订单 ID、事件 seq/time、成交价、成交量和主动/被动）与异常请求的到所附近事件轨迹。请用 JSON/Markdown 说明编译版本、时间模型、运行时长和失败数，不只给“通过”字样。

我收到后会先核对时间、游标和前方量，再逐条比成交与否。预期在相同协议下 200 条都一致；任何差异都保留原样，不自动换样本或重定义成交规则。

## 4. 单独核查砸板分支

tick_tape_004 四档输出里 `board_opened=0`，随机 200 条的 Python 预期也只有 144 条 behind_filled、56 条未成交。因此随机样本通过也不能验证“队列被砸空且卖一还有至少 100 股”的分支。

请在 C++ 侧另交一份 `board_opened_check.md`，明确：

- 输入一个主动卖单砸空涨停买队列后仍剩至少 100 股的已知答案用例；记录买卖双方余量更新、卖单剩余挂簿以及 F 行写出的先后顺序。
- 确认写出队列清空的 F 行时，`ask1_px/ask1_qty` 是否已包含该主动卖单的剩余量。给出对应源代码位置与实际日志；不能仅声明其“处理完后”含义。
- 如果 F 写在卖单余量挂簿之前，请直报不满足，不要只为这次对账改成成交；我们再独立登记格式/判定修订。

这是一项定向实现检查，不要求新增全年真实样本或修改冻结的 200 条。

## 5. 可以执行的 Python 对账命令

这段在回传文件生成后执行，只读 CSV，不会启动 C++：

```bash
python experiments/limitup_tick/compare_injection.py \
  --requests docs/limitup/data_audit/limit_tape_004_validation_20261114/injection_requests_200.csv \
  --actual <C++输出目录>/injection_results_200.csv \
  --out <全新目录>/injection_compare_004_001
```

它写 `REPORT.md` 与 `comparison.json`，退出码 0 表示字段对账通过，1 表示有差异；不会把结果表打印到控制台。脚本会拒绝缺行、重复键、非 raw_after_timestamp 模式、前方量/成交差异和未处理的同时间戳事件。它不能代替 C++ 轨迹审查，不能证明填入模式名就实际执行了该模式。

**回传三类内容即可：`injection_results_200.csv`、逐笔/异常轨迹与运行版本日志、`board_opened_check.md`。** 其余工作我接着做。
