from pathlib import Path
import hashlib
import json
import shutil

BASE = Path('/workspace/public/paper3/limitup_pilot')
OUT = BASE / 'sealed_execution_003'
REPO = Path('/tmp/recap_sealed_2830147')
prep = json.loads((OUT / 'preparation.json').read_text())
diag = json.loads((OUT / 'diagnostic_decision.json').read_text())
guard = json.loads((OUT / 'development_guard_diagnosis.json').read_text())
build = json.loads((BASE / 'events_sealed_002/events_sealed.json').read_text())
cutoff = json.loads((OUT / 'CUTOFF_AMENDMENT.json').read_text())
train = guard['registered_training_identity']
assert not (BASE / 'sealed_eval_001').exists()
assert prep['original_inputs_unchanged'] and not prep['ready_for_one_shot_evaluation']
assert train['keys_identical'] and not train['numeric_mismatches']
assert not build['development_identical_to_frozen']
problems = '\n'.join(build['problems'])
date_rows = '\n'.join(f'| {d} | {n} |' for d,n in guard['extra_by_date'].items())
report = f'''# 截止日修订后执行记录与开发期核对诊断

冻结源提交：`{prep['source_commit']}`。代码别名处理沿用登记修订 1；用户随后明确将结束日期改为 `20261116`。窗口修订在本次诊断和任何正式评价之前记录，原始文件未覆盖。

**当前状态：诊断通过；构表返回失败；正式评价和知识探测尚未启动。** 当前存在的 `events_sealed_002/events_sealed.parquet` 未获核对器放行，不能用于正式评价。

## 截止日与数据读取

- 原始下载目录保留：`/workspace/public/paper3/data/raw_sealed_2026_001/`。
- 新输入视图：`/workspace/public/paper3/data/raw_sealed_2026_to_20261116_001/`，仅为符号链接。daily、stk_limit、limit_list_d 各 209 个日文件，stock_st 11 个月文件；月内 ST 日期由原构表脚本按 `--end` 过滤。
- 排除 11 月 17 日的三个日文件，原 48 字节的空 `limit_list_d/20261117.csv.gz` 不改、不补、不删除。该空文件此前使原始诊断中止，记录保留在 `sealed_execution_002`。
- 11 月 16 日用来提供次日标签，14、15 日为周末，因此可评价事件截至 **2026-11-13**。全窗改为 2026-02 至 2026-11-13，严格子窗仍从 7 月 1 日开始；模型、特征、种子、主要终点和判定阈值不变。

[用户截止日修订记录](CUTOFF_AMENDMENT.json)

## 诊断输出

诊断退出码 0。共 {diag['conflicting_pairs']} 对冲突、{diag['printed_rows']} 行，全部为 `stk_limit` 中 `300114.SZ` / `302132.SZ` 之间的冲突；没有其他代码，没有同一原代码同日重复。daily、limit_list_d、stock_st 扫描均完成，满足登记修订 1 的继续条件。

[完整诊断打印](step1_diagnose.md) · [逐行冲突与继续条件核验](diagnostic_decision.json)

## 构表输出

命令使用 `--end 20261116 --alias-conflict current`，输出到新目录 `events_sealed_002`；32 条旧代码冲突行按登记规则丢弃。退出码 1，原始错误为：

```text
{problems}
```

构表计数：共 {build['rows']} 行，匹配原冻结表 {build['development_rows']} 行，新增开发期历史行 {build['development_rows_new_on_last_days']} 行，2026 年事件 {build['rows_2026']} 行、{build['days_2026']} 个事件日；原始日线截至 {build['last_day']}。`development_identical_to_frozen` 为 **false**。

[完整构表打印及警告](step3_build.md) · [精确命令、退出码与完整性](preparation.json)

## 开发期只读排查

仅从新表中读取 `trade_date <= 20251231` 的开发期行，没有计算任何封存期结果，没有拟合。

77 条新行按事件日期分布：

| 事件日 | 行数 |
|---|---:|
{date_rows}

**77 条的次日日期全部晚于 2025-12-31，按登记训练条件全部排除。** 其中 74 条在原冻结表末日之后；另外 3 条在 12 月 29/30 日，所以原脚本按最早事件日检查时把全部 77 条一起报告为错误。补入未来日线后，历史末行获得了次日日期；原表当时因没有后继行情而未保留这些行。

原表此前已记录 Parquet 的缺失对象表示变化：`industry`、`last_time` 的 NaN 读回为 None，见 `events_frozen_001/REPORT.md` 的“Parquet 读回核对”。本次新表和旧表均读回后，两列逐行相同，非缺失值也相同。原构表核对器把内存表和旧 Parquet 表分别转为字符串比较，因 `nan` / `None` 的表示不同而报错。

另外复核了实际登记训练集：

- 原冻结表与新表均为 **{train['frozen_rows']:,} 条训练行**，日期、股票代码和行顺序完全一致。
- 所有 **{train['numeric_columns_checked']} 个数值列**（含特征与标签）逐值一致，缺失值位置一致，没有使用误差容忍阈值。
- 77 条额外历史行中，符合训练条件的行数为 **0**。

[开发期排查明细（含额外行键与标签日期）](development_guard_diagnosis.json)

## 最小修正草案（尚未应用）

补丁只修核对器两处：

1. 新增历史行只有在次日日期存在且严格晚于 2025-12-31 时才允许；有开发期标签或缺失标签日期则继续报错。
2. 文本列仅统一双方都缺失的表示；非缺失文本仍逐值比较，数值列仍保持原来的精确比较。

[可审阅补丁](proposed_guard_fix/guard_fix.patch) · [修正后文件草案](proposed_guard_fix/freeze_events_sealed.py) · [10 项已知答案检查](proposed_guard_fix/known_answer_checks.json)

检查覆盖数值微小变化被拒绝、文本实际变化被拒绝、缺失值与字符串 `nan` 区分、带开发期或缺失标签日期的新增行被拒绝。补丁尚未应用到冻结源码，尚未按新补丁重新构表。

依据用户“要看到 `development_identical_to_frozen: true` 和空的 `problems`，才能继续”的要求，当前不启动一次性正式评价。若登记核对器修订后继续，应使用新的构表目录，保留当前失败表及日志。

## 完整性与费用

- 本次 {prep['input_files']} 个输入文件前后 SHA256 一致，包括既有开发期表、旧缓存账本和本次输入原文件；冻结源码没有修改。
- 原始下载、第一次失败目录与本次失败输出全部保留。
- 正式输出目录 `sealed_eval_001` 不存在；没有正式评价、没有知识探测、没有语言模型费用。
- 2026 年逐笔数据未读。
- 本次诊断与构表耗时 {prep['seconds']:.1f} 秒。此前完成的晋级窗分解不重复运行，结果仍在 `sealed_execution_001/step5_promo.md`。
'''
(OUT / 'REPORT.md').write_text(report)
for source, target in (
    ('/tmp/recap_sealed_cutoff_prepare_003.py', 'cutoff_preparation_driver.py'),
    ('/tmp/recap_sealed_prepare_driver_003.py', 'preparation_driver.py'),
    ('/tmp/recap_sealed_development_guard_diagnosis_003.py', 'development_guard_diagnosis.py'),
    ('/tmp/recap_prepare_guard_fix_003.py', 'prepare_guard_fix.py'),
    ('/tmp/recap_sealed_guard_stop_report_003.py', 'report_builder.py')):
    shutil.copy2(source, OUT / target)
source_dir = OUT / 'source'
source_dir.mkdir(exist_ok=False)
for rel in ('docs/limitup/SEALED_EVAL_PLAN_20261117.md',
            'experiments/limitup_pilot/diagnose_code_conflict.py',
            'experiments/limitup_pilot/freeze_events_sealed.py',
            'experiments/limitup_pilot/limitup_pilot.py', 'experiments/limitup_pilot/alpha158.py'):
    target = source_dir / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / rel, target)
files = sorted(p for p in OUT.rglob('*') if p.is_file() and p.name != 'manifest.json')
manifest = {'source_commit': prep['source_commit'], 'formal_evaluation_started': False,
            'proposed_fix_applied': False, 'files': {str(p.relative_to(OUT)):
            {'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'bytes': p.stat().st_size} for p in files}}
(OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('Guard-failure report and unapplied fix evidence saved to Markdown')
