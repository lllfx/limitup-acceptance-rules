# tick_tape_004：200 条独立订单注入复核

2026-11-15。**200 条冻结请求全部对账通过：144 条满 100 股成交、56 条未成交、0 条部分成交；144 条首笔成交时间也与 Python 一致。砸板定向用例不满足现有规则，单独登记，不能由随机样本通过替代。**

目前不需要再次运行 C++。本轮只读现有产物、运行 Python 对账和证据归档，没有启动 C++，没有读其他年份或 Wind 原始 parquet。

## 共享路径

C++ 交付目录 `/data/paper3/limitup_pilot/tick_tape_injection_004_001` 在本容器对应 `/workspace/public/paper3/limitup_pilot/tick_tape_injection_004_001`，是同一共享磁盘，直接读取即可。无需跨容器再复制 480 MB 产物；后续路径按各容器挂载前缀映射。

独立复核输出目录：`/workspace/public/paper3/limitup_pilot/tick_tape_injection_004_review_001`。报告与证据均写文件。

## 实际做过的复核

使用 Recap 提交 `599bc28` 的 `compare_injection.py` 重新对账，退出码 0，问题记录 0。没有重抽或替换请求；请求 CSV 的 SHA256 与 C++ manifest 完全一致。

| 项目 | 独立核查结果 |
|---|---:|
| 请求与回传键集合完全相等 | 200 / 200 |
| 价格、100 股、50 ms 原始时间戳、前方量、满手成交判定相等 | 200 / 200 |
| 配置中三段到所前延迟为 0，模式为 raw_after_timestamp | 200 / 200 |
| timer 触发点为请求 arrival_time，首封断言 seq 与请求一致 | 200 / 200 |
| 原始首封输出：涨停价正买量、无卖单 | 200 / 200 |
| 原始到所游标与汇总一致，全部同时间戳事件已处理 | 200 / 200 |
| 未发撤单：cancel_decision_ns / cancel_arrival_ns 均为 -1 | 200 / 200 |
| 每次运行的成交明细与 own_fills_all 完全对应 | 144 / 144 |
| 首笔成交时间与 Python 50 ms fill_time 相等 | 144 / 144 |

逐条读取每次运行的 config、plan、command、own_orders、seal_checks、own_fills，未仅依赖 status=ok。144 条全部是单笔 100 股被动成交。56 条未成交订单的 fact_status=cancelled 对应日终过期，且没有撤单请求，不能解释成策略主动撤单。

C++ manifest 记录耗时 90.8 秒（24 并发）。完整交付 2,410 个文件、494,060,217 字节；已对所有文件生成哈希，包括全天轨迹，没有把全部轨迹复制进 Git。

## 时间模型的解释范围

确认的是 **原始 10 ms 时间戳及其保守事件顺序**。生产端 `RawAfterTimestamp` 将到所桶内全部事件置于自有订单之前，汇总用原始时间标签表示到所时间。

原始 own_orders 中，188 条模型到所时刻比该原始标签晚 9,999,999 ns，12 条晚 1 ns；全部仍位于同一 10 ms 桶内。它们与请求的原始时间标签和前后事件游标一致，因此不否定本次顺序对照。但不能将其写成物理世界精确到纳秒的 50 ms 延迟已验证；桶内实际时刻不可恢复。

## 通过范围

本次关闭的是固定样本上已实际覆盖的首封断言、到所排序、前方量、满手成交判定和首笔成交时间对照。样本中的 200 个股票日均 qc=ok，精确重复、冲突重复、幽灵修簿、未解决交叉簿计数全为 0。

因此本次不验证源数据去重/修簿效果，也不验证部分成交、到所时板已打开、集合竞价低价撮合或砸板余量分支；更不能外推为全年的每种成交路径均正确。其他年份和代理闭环仍未启动。

## 砸板用例：复核为不满足

读取已有已知答案输出和调试日志，且检查生产源码后，确认顺序为：

1. 涨停价先有两笔买单，300 + 200 = 500 股。
2. 新卖单 1,000 股，先成交 300，再成交 200。
3. 清空队列的 F 行（seq=5）已写出，limit_bid_qty=0，但 ask1=0/0。
4. 其后 finalize_pending 才把卖单剩余 500 股按 11.00 元挂簿；这一步没有带子行。

F 行不是已完成卖方剩余挂簿的盘口。不能将该行 ask1=0 解读为没有卖量，也不能据此直接判未成交。原始证据见 [生产端用例报告](data_audit/limit_tape_injection_004_review_20261115/board_opened_check.md)，完整小用例和日志已归档。

这解释了 r3 真实带子里 board_opened=0，却不证明这类真实砸板不存在。现有 22 条 `emptied_without_ask` 是信息不足的输出，不应继续作为确定未成交。

## 后续处理

**不要求再跑 C++，不要求再次导出全年带子。** 最小保守修订是在 Python r4 中将无法从带子确定的队列清空结果记为未定，保留 r3 全部原结果和原 200 条对照；不伪造卖一，不借后续挂簿状态回填过去。

具体规则与机械影响预览已另行登记：[r4 保守修订草案](LIMIT_TAPE_R4_CONSERVATIVE_REVISION_20261115.md)。草案尚未修改冻结代码或执行真实改判，不将预览表当作正式 r4 运行结果。

只有以后要把这类结果还原成确定成交、而不接受未定包络时，才需另设计 C++ 的卖单剩余/完整成交状态输出，并做对应已知答案和定向订单注入测试；不必重跑已经一致的随机 200 条来验证未覆盖分支。

## 未提交源码的证据保全

C++ manifest 指向基础 HEAD `d9566cb` 加未提交变更。当前 binary SHA256 与 manifest 一致；当前 tracked diff 按生产端的 strip 口径计算，其 SHA256 也与 manifest 一致。基础 HEAD 本身不能代表本次运行源码。

已归档 tracked patch、所有相关变更/未跟踪源码的完整快照和逐文件哈希，包括新注入入口、时钟模式、生产者及用例。没有替用户提交 C++ 仓库改动，也没有覆盖主工作区尚未提交的三个 Recap 文件。上述代码应在下一次正式运行前形成可引用的冻结版本。

证据：

- [独立审计摘要](data_audit/limit_tape_injection_004_review_20261115/audit_summary.json)、[比较器报告](data_audit/limit_tape_injection_004_review_20261115/comparator_report.md)。
- [200 条回传](data_audit/limit_tape_injection_004_review_20261115/injection_results_200.csv)、[144 笔成交](data_audit/limit_tape_injection_004_review_20261115/own_fills_all.csv)、[生产端运行版本](data_audit/limit_tape_injection_004_review_20261115/run_manifest.json)。
- [200 次原始配置、订单及用例证据](data_audit/limit_tape_injection_004_review_20261115/per_run_proofs.tar.gz)、[全交付文件哈希](data_audit/limit_tape_injection_004_review_20261115/delivery_hashes.json.gz)。
- [未提交 C++ 源码完整快照](data_audit/limit_tape_injection_004_review_20261115/cpp_changed_sources.tar.gz)、[tracked 差分](data_audit/limit_tape_injection_004_review_20261115/cpp_tracked_worktree.patch.gz)。
- [审计脚本](data_audit/limit_tape_injection_004_review_20261115/audit_delivery.py)、[归档校验和](data_audit/limit_tape_injection_004_review_20261115/SHA256SUMS.json)。归档的纯文本 CSV 仅统一换行为 LF，原始交付文件及其哈希不变。
