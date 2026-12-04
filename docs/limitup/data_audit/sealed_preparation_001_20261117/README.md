# 封存构表失败的执行证据

冻结源码提交：`7ccae988bd036c0abde180866d6cc7675ca01040`。

[登记稿](../../SEALED_EVAL_PLAN_20261117.md) · [执行报告](../../SEALED_PREPARATION_001_STOP_20261117.md)

## 当前状态

- 第 1 步下载完成：daily、stk_limit、limit_list_d 各 210 个文件，stock_st 11 个月文件，范围截至 2026-11-17。
- 第 2 步首次构表退出码 1：`stk_limit: rows of a changed code disagree with the rows of its old code`。错误发生于别名合并，尚未进入开发期逐值核对。
- 第 3 步正式封存评价、第 4 步知识探测均未启动，没有封存期结果或投递判定，没有语言模型调用和代理费用。
- 第 5 步开发期晋级窗分解按登记允许的方式在下载期间完成，退出码 0，无拟合、无选择。

没有修改被冻结的代码、别名规则、原始数据或既有实验；失败后没有再次构表、没有额外读取封存数据来排查具体冲突。2026 年逐笔数据未读取。

## 归档内容

`execution/` 按原始字节保存综合报告、stdout/stderr 与 Markdown、精确命令与退出码、环境、40 次运行的预定部署头、9603 个原输入的前后 SHA256、执行与报告脚本、实际使用的源码副本。

`execution/manifest.json` 是运行时的证据清单；本目录 `manifest.json` 是此次仓库归档的 SHA256 清单。执行源码副本与冻结提交逐字节核对一致。原始报告和执行脚本中的绝对路径保留作 provenance，GitHub 导航请用上方执行报告。

原始行情、缓存、冻结表及 `raw_merged` 符号链接未提交到 Git。共享磁盘位置：

- 新下载数据：`/workspace/public/paper3/data/raw_sealed_2026_001/`。
- 失败构表目录：`/workspace/public/paper3/limitup_pilot/events_sealed_001/`（仅合并输入链接，无事件表）。
- 执行证据：`/workspace/public/paper3/limitup_pilot/sealed_execution_001/`。

实验容器将 `/workspace/public/paper3/` 挂载为 `/data/paper3/`；其他容器可能使用 `/paper3/`。本次归档与提交不启动任何后续实验。
