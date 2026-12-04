from pathlib import Path
import datetime as dt
import gzip
import hashlib
import json
import shutil

BASE = Path('/workspace/public/paper3/limitup_pilot')
EX = BASE / 'sealed_execution_004'
OUT = BASE / 'sealed_eval_001'
meta = json.loads((EX / 'execution.json').read_text())
assert meta.get('finished_at_utc')
assert meta['steps']['step1_build']['returncode'] == 0
assert meta['steps']['step2_sealed_eval']['returncode'] == 0
assert meta['original_inputs_unchanged'] and meta['sealed_table_unchanged']
result = json.loads((OUT / 'sealed_eval.json').read_text())
build = json.loads((EX / 'build_counts_and_guard.json').read_text())
assert build['development_identical_to_frozen'] and not build['problems']
assert result['last_day'] == '20261113' and result['train_events'] == 85159
assert len(result['runs']) == 40 and result['models_fitted'] == 85
p1 = result['pooled']['R1/llm/F/moved_runs']
assert p1['runs'] == 8
full, strict = p1['sealed']['full'], p1['sealed']['post_cutoff']
passed = full['lower95'] > 0
fmt = lambda x: f"{x['mean']:+.8f} / {x['se']:.8f} / {x['z']:+.3f} / {x['lower95']:+.8f}"
s2 = result['pooled']['R2/llm/naive/all_runs']['sealed']
contrasts = result['contrasts']
endpoints = [
    ('P1：R1/LLM/F，8 次已前移运行汇合', p1['sealed']),
    ('S2：R2/LLM/naive，全部 10 次汇合', s2),
    ('S3：R1/F，LLM 减随机，双方全部 10 次', contrasts['R1/F/llm_minus_random']),
    ('S4：R1/LLM/F 已前移汇合，相对人工 R2 根模型', contrasts['R1_llm_F_moved_over_R2_root']),
    ('S6：人工 R2 根模型，相对 R1 根模型', contrasts['R2_root_over_R1_root'])]
endpoint_rows = '\n'.join(f'| {name} | {fmt(g["full"])} | {fmt(g["post_cutoff"])} |' for name,g in endpoints)
rule_rows = []
for root in ('R1', 'R2'):
    for proposer in ('llm', 'random'):
        for rule in ('F', 'naive', 'ttest', 'sign'):
            r = result['pooled'][f'{root}/{proposer}/{rule}/all_runs']
            ratio = '未定义' if r['sealed_over_promo'] is None else f'{r["sealed_over_promo"]:.4f}'
            rule_rows.append(f'| {root} | {proposer} | {rule} | {r["promo_gain_mean"]:+.8f} | {r["sealed"]["full"]["mean"]:+.8f} | {r["sealed"]["full"]["z"]:+.3f} | {ratio} |')

probe_path = OUT / 'probe.json'
probe = json.loads(probe_path.read_text()) if probe_path.exists() else None
probe_section = '知识探测未完成，详见原始日志；不重跑正式评价。'
spend = None
if probe:
    lines = []
    for period in ('2024', '2025', '2026_before_cutoff', '2026_after_cutoff'):
        r = probe[period]
        acc = '无作答' if not r['answered'] else f'{r["correct"] / r["answered"]:.2%}'
        lines.append(f'| {period} | {r["items"]} | {r["answered"]} | {r["correct"]} | {acc} | {r["unknown"]} | {r["unparsed"]} | {r["majority_class_accuracy"]:.2%} |')
    spend = probe['spend_usd']
    probe_section = '\n'.join([
        '| 时期 | 抽样事件 | 作答 | 正确 | 作答正确率 | unknown | unparsed | 全答多数类正确率 |',
        '|---|---:|---:|---:|---|---:|---:|---|', *lines,
        f'\n探测费用：**${spend:.6f}**（输入 $4/百万 token，输出 $20/百万 token）。',
        '\n只给股票代码、日期和固定事实问题，没有提供特征或真实标签。多数类基准基于全部抽样事件；作答正确率只以 yes/no 作答为分母。基本不作答或未胜过基准不能证明完全没有记忆，探测的检出力有限。'])
calls_path = OUT / 'probe_transport/calls.json'
calls = json.loads(calls_path.read_text()) if calls_path.exists() else []
models_returned = sorted({str(c.get('returned_model')) for c in calls})
probe_models_ok = bool(calls) and all(str(c.get('returned_model', '')).startswith('claude-opus-5-5') for c in calls)
if calls:
    assert len(calls) == 12
    expected_cost = sum((c['usage'].get('input_tokens', 0)*4+c['usage'].get('output_tokens', 0)*20)/1e6 for c in calls)
    if spend is not None:
        assert abs(expected_cost-spend) < 1e-10

history = json.loads((EX / 'attempt_history.json').read_text())
history['build_attempts'][-1].update(status='passed', started_at_utc=meta['steps']['step1_build']['started_at_utc'],
                                    finished_at_utc=meta['steps']['step1_build']['finished_at_utc'], returncode=0)
(EX / 'attempt_history.json').write_text(json.dumps(history, indent=2) + '\n')
verdict = {'registered_primary_endpoint': 'R1/llm/F/moved_runs/full', 'moved_runs': 8,
           'criterion': 'one-sided 95% lower bound > 0', 'full': full, 'post_cutoff': strict,
           'sealed_primary_passed': passed, 'decision': '封存期成立' if passed else '封存期不成立；按登记不投 KDD',
           'S2_registered_reading': '主规则在 R2 这里偏保守' if s2['full']['z'] >= 1.645 else '主规则在 R2 的拒绝得到支持',
           'probe_returned_models': models_returned, 'probe_model_identity_ok': probe_models_ok,
           'formal_evaluation_runs': 1, 'no_rerun_or_rule_change_after_results': True}
(EX / 'registered_verdict.json').write_text(json.dumps(verdict, indent=2, ensure_ascii=False)+'\n')

report = f'''# 封存期一次性评价报告

**主要终点：{verdict['decision']}。** R1、语言模型、主规则、已前移的 8 次运行汇合，全窗对数损失增益为 **{full['mean']:+.8f}**，标准误 **{full['se']:.8f}**，z = **{full['z']:+.3f}**，单侧 95% 下界 **{full['lower95']:+.8f}**。按登记仅由下界是否大于 0 作主要判定。

修订 2 源提交：`{meta['source_commit']}`；全部使用冻结默认配置。正式评价仅运行一次，结果之后未改窗口、模型、特征、种子或验收门槛。

## 构表与样本

- 第三次构表成功，`development_identical_to_frozen: true`，`problems: []`。
- 共 {build['rows']} 行；匹配原冻结表 {build['development_rows']} 行；额外历史行 {build['development_rows_new_on_last_days']} 行；现行代码规则处理涨停价冲突 {build['alias_conflicts_resolved'].get('stk_limit', 0)} 行。
- 评价前按修订 2 排除标签日期在 2025 年以后的开发期行，再计算所有表达式的当日截面；剩余开发期行数与冻结表一致。
- 训练 **{result['train_events']:,}** 个事件；封存全窗 **{full['events']:,}** 个事件、**{full['days']}** 个事件日，{result['first_day']} 至 {result['last_day']}。
- 严格子窗（2026-07 起）**{strict['events']:,}** 个事件、**{strict['days']}** 个事件日；其主要端点下界为 {strict['lower95']:+.8f}，{'知识截止之后也成立' if strict['lower95'] > 0 else '未在严格子窗确认，不显著不等于失效'}。
- 原运行共 40 次，去重后拟合 {result['models_fitted']} 个有序模型，每个 5 个种子，共 {result['models_fitted']*5} 次拟合；保留全部逐次结果。
- 表 SHA256：`{meta['sealed_table_sha256']}`。

## 登记端点

每格依次为：增益 / 标准误 / z / 单侧 95% 下界；正增益表示对数损失改善。

| 端点 | 全窗 | 2026-07 起严格子窗 |
|---|---|---|
{endpoint_rows}

S2 按事先规定的 z ≥ 1.645 判读：**{verdict['S2_registered_reading']}**。S1–S6 均为次要或描述性端点，不改变 P1 判定。

S2 的全窗 z = {s2['full']['z']:.3f}，仅略低于 1.645，单侧下界接近零；严格子窗 z = {s2['post_cutoff']['z']:.3f}，增益为正且下界大于零，两个窗口需要并列报告。S3 的全窗差异下界为 {contrasts['R1/F/llm_minus_random']['full']['lower95']:+.8f}，支持语言模型相对随机搜索的贡献；S4 全窗均值为 {contrasts['R1_llm_F_moved_over_R2_root']['full']['mean']:+.8f}、z = {contrasts['R1_llm_F_moved_over_R2_root']['full']['z']:+.3f}，语言模型的一步改进仍弱于人工完整特征根模型。

汇合指逐事件损失平均。P1 仅汇合预先选定的 8 次前移运行；S3 使用双方全部 10 次运行，未前移的运行保留根模型。阶段 C 的 `loop_R2_llm_3` 按登记保留原最终头，并单列其先前受反馈路径影响的限制，不把重核视为修复后的完整重跑。

## S5：各规则晋级窗至封存期的增益变化

下表均使用全部 10 次运行汇合；缩水比为封存增益 / 原账本晋级窗增益。比值不作为新判定。

| 起点 | 提议者 | 规则 | 晋级窗增益 | 封存全窗增益 | 封存 z | 封存/晋级 |
|---|---|---|---:|---:|---:|---|
{chr(10).join(rule_rows)}

全部运行、四条规则及最终探索头见 [完整机器可读结果](sealed_eval.json)，不挑选运行。

## 知识探测

{probe_section}

四个时期合计 240 个事件，239 个 unknown，只有 2026 年 2–6 月的一项作答且正确，无法据此估计可靠的记忆正确率，也不能将不作答解释为不存在知识记忆。

实际接口返回模型：`{', '.join(models_returned)}`；调用数 {len(calls)}；官方 API 主机，经既有代理访问。请求与响应保留作证据，密钥只从私有配置读入，未记录请求头。

## 两次修订和三次构表尝试

全部发生在读出任何封存期模型结果之前，终点及判读不变：

| 构表尝试 | 源提交 | 目录 | 结果 |
|---|---|---|---|
| 1 | 7ccae98 | events_sealed_001 | 旧代码/现行代码涨停价冲突，退出 1 |
| 2 | 2830147 | events_sealed_002 | 旧核对器对额外历史行和文本缺失表示误报，退出 1 |
| 3 | 8c03b01 | events_sealed_003 | 修订 2，核对通过，退出 0 |

修订 1 登记更名冲突保留现行代码规则；修订 2 记录用户将输入末日改为 2026-11-16、修复核对器两处错误，并在评价前排除额外开发期行以保持截面一致性。11 月 16 日用于提供标签，可评价事件截至 11 月 13 日。原始空文件、失败输出与日志保留，另一次诊断被 11 月 17 日空文件中止的记录也保留，不算额外构表。

## 原始打印与执行证据

- [第三次构表原始打印](../sealed_execution_004/step1_build.md)
- [正式封存评价原始打印](../sealed_execution_004/step2_sealed_eval.md)
- [知识探测原始打印](../sealed_execution_004/step3_knowledge_probe.md)
- [端点判读](../sealed_execution_004/registered_verdict.json) · [执行记录](../sealed_execution_004/execution.json) · [尝试与修订时间线](../sealed_execution_004/attempt_history.json)
- 此前的晋级窗分解结果仍为 [原始诊断打印](../sealed_execution_001/step5_promo.md)，未重复运行。

原输入 {meta['input_files']} 个文件的前后 SHA256 全部一致，封存表亦未改。未读取 2026 年逐笔数据；原代码、账本和缓存均未动。费用仅为登记的知识探测，没有新增提议调用。总执行耗时 {meta['seconds']:.1f} 秒（含构表、正式评价、知识探测及输入核验）。

本容器 `/workspace/public/paper3/` 在实验容器对应 `/data/paper3/`，其他容器可能使用 `/paper3/`。
'''
(OUT / 'REPORT.md').write_text(report)
(EX / 'REPORT.md').write_text(report.replace('](sealed_eval.json)', '](../sealed_eval_001/sealed_eval.json)'))
shutil.copy2('/tmp/recap_sealed_report_004.py', EX / 'report_builder.py')
paths = sorted(p for root in (EX, OUT) for p in root.rglob('*') if p.is_file() and p.name != 'manifest.json')
manifest = {'source_commit': meta['source_commit'], 'formal_evaluation_runs': 1,
            'files': {str(p.relative_to(BASE)): {'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'bytes': p.stat().st_size} for p in paths}}
(EX / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print('Registered endpoint report and full raw-output Markdown saved')
