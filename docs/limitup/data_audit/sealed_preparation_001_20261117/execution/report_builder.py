from pathlib import Path
import hashlib
import json
import shutil

BASE = Path('/workspace/public/paper3')
PILOT = BASE / 'limitup_pilot'
OUT = PILOT / 'sealed_execution_001'
REPO = Path('/tmp/recap_sealed_7ccae98')
meta = json.loads((OUT / 'preparation.json').read_text())
counts = json.loads((OUT / 'download_file_counts.json').read_text())
promo = json.loads((OUT / 'step5_promo.stdout.txt').read_text())
assert meta['steps']['step2_build']['returncode'] == 1
assert not meta['stage3_started'] and not meta['ready_for_one_shot_evaluation']
assert not (PILOT / 'sealed_eval_001').exists()
assert not (PILOT / 'events_sealed_001/events_sealed.parquet').exists()
assert meta['original_inputs_unchanged']
error = (OUT / 'step2_build.stderr.txt').read_text().strip()

tables = '\n'.join(f"| {y} | {r['events']} | {r['mean']:+.8f} | {r['se']:.8f} | {r['z']:+.3f} |"
                   for y, r in promo.items())
report = f'''# 封存期执行记录：第 2 步报错后停止

冻结源提交：`{meta['source_commit']}`；登记稿：[SEALED_EVAL_PLAN_20261117.md]({REPO}/docs/limitup/SEALED_EVAL_PLAN_20261117.md)。

**正式封存期评价尚未启动，没有封存期增益或投递判定。** 第 2 步在代码别名合并时退出，尚未到达开发期逐值一致性检查；按登记要求停止，不修改冻结代码、不改数据、不重跑。

## 1. 下载完成

原开发期下载脚本保持不变，范围 2026-01-01 至 2026-11-17，日历返回 {counts['trade_dates']} 个交易日（{counts['first_day']} 至 {counts['last_day']}），退出码 0，0 个任务错误。

| 类别 | 文件数 |
|---|---:|
| daily | {counts['kinds']['daily']} |
| stk_limit | {counts['kinds']['stk_limit']} |
| limit_list_d | {counts['kinds']['limit_list_d']} |
| stock_st（月文件） | {counts['kinds']['stock_st']} |

独立目录：`{meta['raw_2026']}`（实验容器对应 `/data/paper3/data/raw_sealed_2026_001`）。下载后仅检查文件名和数量；2026 文件内容第一次读取发生在获授权的第 2 步。原下载脚本自动产出的 static/index_weight 辅助文件没有被构表脚本使用。

[下载完整输出](step1_download.md) · [文件名与计数](download_file_counts.json)

## 2. 构表报错，退出码 1

完整错误：

```text
{error}
```

这是 `limitup_pilot.py` 的 `unify_codes()` 在 `stk_limit` 上触发的冲突保护：新旧代码映射到相同股票日后，记录不完全一致。未额外打开封存原始文件查具体股票、日期或价格差异，未自行改映射、删行或改价。

只创建了新目录 `events_sealed_001/raw_merged/` 中的输入符号链接；没有生成 `events_sealed.parquet` 或 `events_sealed.json`。失败目录与原始日志保留。

[第 2 步完整输出](step2_build.md) · [执行命令与状态](preparation.json)

## 3. 正式评价与 4. 知识探测

**均未启动。** `sealed_eval_001/` 不存在，未拟合封存模型，没有语言模型调用，没有新增代理费用。一次性正式评价没有执行。

## 5. 晋级窗分解诊断已完成

登记稿允许此步骤随时运行，本次在下载期间执行一次；仅使用开发期冻结表和阶段 C 既有缓存，退出码 0，不拟合、不选择，不读取封存期数据。

人工完整特征根模型相对 Alpha158 根模型，逐事件对数损失增益（正为人工特征更好）：

| 年份 | 事件数 | 平均增益 | 标准误 | z |
|---|---:|---:|---:|---:|
{tables}

[完整打印结果（含季度、极端交易日与损失分位数）](step5_promo.md) · [执行记录](step5_promo.json)

## 完整性

- 前后 {meta['original_input_files']} 个原输入文件 SHA256 一致，冻结表、开发期原始文件、阶段 B/C 原缓存和账本均未改。
- 使用原冻结表相同的科学 Python 环境，源特征构造与原冻结版本哈希一致。
- 未读取 2026 年逐笔数据。
- 第 1、2 步开始 UTC：{meta['started_at_utc']}；结束 UTC：{meta['finished_at_utc']}；合计 {meta['seconds']:.1f} 秒。
- `development_inputs_before.sha256.json.gz` 与 `development_inputs_after_preparation.sha256.json.gz` 保留输入核验；`environment.json`、原始 stdout/stderr、Markdown 与命令记录保留。

后续需要先处理并登记这次构表冲突，再决定新的构表运行；本次没有继续到第 3 步。
'''
(OUT / 'REPORT.md').write_text(report)
source = OUT / 'source'
source.mkdir(exist_ok=False)
for rel in ('docs/limitup/SEALED_EVAL_PLAN_20261117.md',
            'experiments/exp0_timersi_ashare/scripts/download_tushare.py',
            'experiments/limitup_pilot/freeze_events_sealed.py', 'experiments/limitup_pilot/limitup_pilot.py',
            'experiments/limitup_pilot/alpha158.py', 'experiments/limitup_loop/promo_decomp.py',
            'experiments/limitup_loop/core.py'):
    p = source / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / rel, p)
shutil.copy2('/tmp/recap_sealed_prepare_001.py', OUT / 'preparation_driver.py')
shutil.copy2('/tmp/recap_sealed_stop_report_001.py', OUT / 'report_builder.py')
files = sorted(p for p in OUT.rglob('*') if p.is_file() and p.name != 'manifest.json')
manifest = {'source_commit': meta['source_commit'], 'step3_started': False, 'step4_started': False,
            'files': {str(p.relative_to(OUT)): {'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'bytes': p.stat().st_size} for p in files}}
(OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('Stopped-run Markdown report and evidence manifest written')
