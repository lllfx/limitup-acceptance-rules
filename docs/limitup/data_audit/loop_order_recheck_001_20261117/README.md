# B/C 列顺序重核证据归档

执行源码提交：`8512bffabc3f2f04c8beeacc7606fe9ba079198c`。重核规则见 [事先说明](../../LOOP_CACHE_ORDER_20261117.md)，判读见 [重核报告](../../LOOP_BC_ORDER_RECHECK_001_20261117.md)。

归档保留原始文件字节：

- `loop_order_recheck_001/`：原始综合 Markdown、机器可读汇总与判读、预检、精确命令、进程记录、Python 环境、输入前后 SHA256、执行与报告脚本、逐轮部署头补充检查、执行源码副本。
- `loop_B_001_recheck/`、`loop_C_001_recheck/`：原始 stdout/stderr、退出码、重核 JSON 与 Markdown。
- 根目录 `manifest.json`：本次仓库归档文件的 SHA256 与大小。

新缓存数组未提交到 Git。它们完整保存在共享盘 `/workspace/public/paper3/limitup_pilot/loop_B_001_recheck/cache/` 和 `loop_C_001_recheck/cache/`；每个数组的 SHA256 和大小列在原始 `loop_order_recheck_001/manifest.json` 中。原缓存、账本与冻结表不动，运行前后 5,165 个原输入文件哈希一致；补充只读检查后再次验证未变。

这里的 `/workspace/public/paper3/` 对应实验容器的 `/data/paper3/`，其他容器可能挂载为 `/paper3/`。

## 结论与边界

B 的接受结论、采纳与部署路径不变，主规则仍为语言模型 8/10、随机 6/10。C 的主规则仍为两者 0/10，但有 12 个其他规则的逐提议结论变化，`loop_R2_llm_3` 第 3 轮采纳从索引 0 变为 5；`loop_R2_llm_6` 的 sign 部署路径在中间轮次改变，最终汇合。

按事先规则未触发整体重跑。C 的原数与重核数需要并列报告；采纳改变后的提议仍由原反馈生成，不能把这次敏感性重核表述为修复后的完整闭环重跑。C 是描述性实验，不套用 B 的通过门槛。

补充检查只从已有新旧缓存读取损失，核对逐轮部署头变化，不增加拟合、提议或选择。执行期间没有调用语言模型，没有 API 费用，没有读取 2026 年行情；晋级窗重读仅用于登记的核对。
