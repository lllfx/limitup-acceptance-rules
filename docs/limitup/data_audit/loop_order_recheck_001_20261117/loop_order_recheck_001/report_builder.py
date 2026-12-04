import json
from pathlib import Path

BASE = Path('/workspace/public/paper3/limitup_pilot')
OUT = BASE / 'loop_order_recheck_001'
meta = json.loads((OUT / 'summary.json').read_text())
head_check = json.loads((OUT / 'head_transition_check.json').read_text())
assert meta.get('finished_at_utc') and meta['original_inputs_unchanged']
rows, changes, decisions = [], [], {}
acceptance_rows = []
for stage in ('B', 'C'):
    target = BASE / f'loop_{stage}_001_recheck'
    result = json.loads((target / 'recheck.json').read_text())
    assert meta['stages'][stage]['returncode'] == 0
    runs = result['runs']
    adoption_runs = [name for name, info in runs.items() if info['adoption_changes']]
    changed_heads = {r: [name for name, info in runs.items() if not info['deployed_moved'][r]['same_head']]
                     for r in ('F', 'naive', 'ttest', 'sign')}
    moved = {prop: {r: {'stored': sum(v['deployed_moved'][r]['stored'] for name, v in runs.items() if f'_{prop}_' in name),
                             'corrected': sum(v['deployed_moved'][r]['corrected'] for name, v in runs.items() if f'_{prop}_' in name)}
                    for r in ('F', 'naive', 'ttest', 'sign')} for prop in ('llm', 'random')}
    gate_crossed = False
    if stage == 'B':
        category = lambda n: 'pass' if n >= 6 else ('stop' if n <= 2 else 'discussion')
        gate_crossed = category(moved['llm']['F']['stored']) != category(moved['llm']['F']['corrected'])
    rerun = len(adoption_runs) >= 3 or gate_crossed
    any_change = any(result['totals']['verdict_changes'].values()) or bool(adoption_runs) or any(changed_heads.values()) or bool(head_check[stage]['changes'])
    decisions[stage] = {'adoption_changed_runs': adoption_runs, 'changed_final_heads': changed_heads,
                        'all_rule_run_counts': moved, 'B_gate_category_crossed': gate_crossed,
                        'whole_stage_rerun_triggered': rerun, 'any_change': any_change,
                        'head_transition_check': head_check[stage]}
    vc = result['totals']['verdict_changes']
    rows.append(f"| {stage} | {result['totals']['proposals']} | {result['totals']['touched']} | {result['aliased_feature_sets']} | "
                f"{meta['stages'][stage]['ordered_models_to_refit']} | {vc['F']} / {vc['naive']} / {vc['ttest']} / {vc['sign']} | "
                f"{len(adoption_runs)} | {moved['llm']['F']['stored']} → {moved['llm']['F']['corrected']} | "
                f"{moved['random']['F']['stored']} → {moved['random']['F']['corrected']} |")
    for name, info in runs.items():
        if info['verdict_changes'] or info['adoption_changes'] or any(not x['same_head'] for x in info['deployed_moved'].values()):
            changes.append(f"### {stage}: {name}\n\n```json\n{json.dumps(info, indent=2, ensure_ascii=False)}\n```\n")
    for prop in ('llm', 'random'):
        records = [json.loads(x) for ledger in sorted((BASE / f'loop_{stage}_001').glob(f'*_{prop}_*/ledger.jsonl'))
                   for x in ledger.read_text().splitlines()]
        proposals = [r for r in records if r['type'] == 'proposal' and r['reject'] is None]
        values = []
        for rule in ('F', 'naive', 'ttest', 'sign'):
            old_count = sum(p['accept'][rule] for p in proposals)
            delta = sum(-1 if c['stored'] else 1 for name, info in runs.items() if f'_{prop}_' in name
                        for c in info['verdict_changes'] if c['rule'] == rule)
            values.append(f'{old_count} → {old_count + delta}')
        acceptance_rows.append(f'| {stage} | {prop} | {len(proposals)} | ' + ' | '.join(values) + ' |')
    (target / 'REPORT.md').write_text(f"# 阶段 {stage} 列顺序重核原始输出\n\n"
        f"源提交：`{meta['source_commit']}`。退出码：0。沿原账本路径重核，不生成新的提议。\n\n"
        f"## stdout\n\n```text\n{(target / 'stdout.txt').read_text()}\n```\n\n"
        f"## stderr\n\n```text\n{(target / 'stderr.txt').read_text()}\n```\n")

(OUT / 'interpretation.json').write_text(json.dumps(decisions, indent=2, ensure_ascii=False) + '\n')
report = f"""# 阶段 B/C 缓存列顺序重核

源提交：`{meta['source_commit']}`。原始阶段和缓存保留，重拟合仅写入新目录。

## 结果

| 阶段 | 重算有效提议 | 涉及重拟合的提议 | 别名特征集合 | 重拟合有序模型 | 逐提议结论变化 F / naive / ttest / sign | 采纳改变的运行 | F 语言模型前移 原→重核 | F 随机前移 原→重核 |
|---|---:|---:|---:|---:|---|---:|---|---|
{chr(10).join(rows)}

“涉及重拟合的提议”包含受影响父模型与子模型的比较。C 的 105 条不等于最初发现的 30 条直接别名记录：父模型重拟合后，后续提议的增益也需要重算。

逐提议接受数（沿已记录路径，原→重核）：

| 阶段 | 提议者 | 有效提议 | F | naive | ttest | sign |
|---|---|---:|---|---|---|---|
{chr(10).join(acceptance_rows)}

## 按事先规则判读

{chr(10).join(f"- 阶段 {s}：采纳改变 {len(d['adoption_changed_runs'])} 次运行；" + ('触发整阶段重跑。' if d['whole_stage_rerun_triggered'] else '未触发整阶段重跑。') + ('存在变化，原数与重核数并列报告。' if d['any_change'] else '接受结论、采纳选择和最终部署头均未改变。') for s,d in decisions.items())}

阶段 C 为描述性实验，不套用阶段 B 的通过门槛。此重核沿已记录路径计算；一旦采纳改变，不能视作修复后的闭环重跑，后续提议仍来自原反馈。

C 的 `loop_R2_llm_3` 第 3 轮采纳索引由 0 变为 5（索引从 0 开始，即第 1 项改为第 6 项）；其后续轮次的提议仍由原反馈产生，需要单列披露。

## 补充检查：每轮部署头

原重核脚本比较最终部署头；另做只读检查，逐轮重算部署检验与比较基准，未进行额外拟合。B 共 {head_check['B']['head_test_rule_comparisons']} 项比较，0 变化；C 共 {head_check['C']['head_test_rule_comparisons']} 项比较，记录如下。

```json
{json.dumps(head_check['C']['changes'], indent=2, ensure_ascii=False)}
```

C 的 `loop_R2_llm_6` 在 sign 规则下第 2 轮部署检验由拒绝变为接受，第 3 轮的比较基准随之改变；第 3 轮仍接受，路径随后汇合，最终部署头未变。该变化不改变搜索采纳次数，也不触发预先规定的整阶段重跑条件。

## 具体变化

{chr(10).join(changes) if changes else '未发现变化。'}

## 执行与完整性

- 两阶段并发运行原版 `recheck_order.py`，未加 `--all`，未覆盖默认种子或统计规则；默认 `n_jobs=32`，每次模型拟合为单线程。
- 合成 `test_loop.py` 通过；所需原缓存预检全部存在。
- 阶段 B 重拟合 {meta['stages']['B']['ordered_models_to_refit']} 个有序模型，阶段 C 重拟合 {meta['stages']['C']['ordered_models_to_refit']} 个；每模型 3 年 × 5 种子，共 {(meta['stages']['B']['ordered_models_to_refit'] + meta['stages']['C']['ordered_models_to_refit']) * 15} 次拟合。
- 原输入 {meta['original_input_files']} 个文件的运行前后 SHA256 一致；未改原缓存、账本、汇总或冻结表。
- 冻结表 SHA256：`3736119bd5574aafca6f2cac3fe0c3ad7b4237700096d8d1995130497ad97bdf`。
- 重读晋级窗用途：事先登记的核对/敏感性分析；没有新提议、没有语言模型调用、API 费用为 0，没有读取 2026 年行情数据。
- 开始 UTC：{meta['started_at_utc']}；结束 UTC：{meta['finished_at_utc']}；总耗时 {meta['seconds']:.1f} 秒（含预检和输入哈希）。

## 文件

- [阶段 B 原始输出](../loop_B_001_recheck/REPORT.md)；[机器可读结果](../loop_B_001_recheck/recheck.json)。
- [阶段 C 原始输出](../loop_C_001_recheck/REPORT.md)；[机器可读结果](../loop_C_001_recheck/recheck.json)。
- 本目录 `summary.json`、`interpretation.json`、`preflight_B.json`、`preflight_C.json`、`command_B.json`、`command_C.json` 和前后输入哈希保留执行证据。
- `head_transition_check.json` 和 `head_transition_check.py` 保留逐轮部署头补充检查的结果与代码。

这里的 `/workspace/public/paper3/` 对应实验容器的 `/data/paper3/`（另一容器可能挂载为 `/paper3/`）。
"""
(OUT / 'REPORT.md').write_text(report)
print('Markdown report written: ' + str(OUT / 'REPORT.md'))
