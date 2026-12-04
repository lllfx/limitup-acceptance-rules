from pathlib import Path
import gzip,hashlib,json,shutil

base=Path('/workspace/public/paper3/limitup_pilot')
out=base/'loop_A_001';pre=base/'loop_A_001_preflight'
repo=Path('/tmp/recap_freeze_events_21f359a')
a=json.loads((out/'audit_summary.json').read_text());s=json.loads((out/'summary.json').read_text());e=json.loads((pre/'execution.json').read_text())
calls='\n'.join(f"| {c['round']} | {c['input_tokens']:,} | {c['output_tokens']:,} | {c['usd_list_price']:.6f} | {c['raw_proposals']} | {c['parsed_returned']} | {c['stop_reason']} |" for c in a['calls'])
timing='\n'.join(f"| {p['round']} | {p['index']} | {p['name'].replace('|','/')} | {p.get('fit_group_seconds',0):.3f} | {p.get('losses_seconds',0):.3f} | {p['rejection'] or ('缓存命中' if p['cache_hit'] else '有效')} |" for p in a['proposal_timing'])
f=a['proposal_fit_group_seconds']
report=f'''# 阶段 A：R1 语言模型成本试验

阶段 A 成功完成，退出码 0。没有启动阶段 B/C，没有晋级窗模型评估、验收判定或封存期读取。

## 直接读数

- 模型：claude-opus-5-5，Anthropic 官方 Messages API，经用户指定代理连接；先以不生成内容的官方模型查询验证权限。密钥未记录。
- 3 轮 × 每轮请求 8 个提议，实际共返回 {a['returned']} 个，有效 {a['valid']} 个。
- 无效（不含重复）{a['invalid_nonduplicate']} 个，占 {a['invalid_nonduplicate_rate']:.2%}；重复 {a['duplicate']} 个，占 {a['duplicate_rate']:.2%}。拒绝原因按冻结代码分类，未人工重判，未补提议或追加调用。
- {len(a['calls'])} 次生成调用，累计输入 {a['budget']['in']:,}、输出 {a['budget']['out']:,} token，按当日官方标准价累计 **${a['budget']['usd']:.6f}**；共享预算文件保持此累计值，上限 $200。
- 总运行 {e['seconds']:.3f} 秒。有效且需要新拟合的提议，五种子拟合组平均耗时 {f['mean']:.3f} 秒，中位数 {f['median']:.3f} 秒，范围 {f['min']:.3f}–{f['max']:.3f} 秒。
- 含根模型，共 {a['fit_groups_total']} 个新拟合组；按冻结的每组 5 个种子计算，共 {a['model_fits_inferred_from_five_seeds_each']} 次模型拟合。组内并行，拟合线程限制为 1；n_jobs=32。

## 用量和费用（逐次调用）

| 轮 | 输入 token | 输出 token | 标准价美元 | 原响应提议数 | 解析后提议数 | stop_reason |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
{calls}

单价取自 [Anthropic 官方定价页](https://claude.com/pricing)，北京时间 2026-11-16 获取（UTC 2026-11-15 16:20:52）：Opus 5.5 输入 $4/百万 token，输出 $20/百万 token。未请求批处理、提示缓存或 fast mode；返回的缓存读写 token 均为 0。此费用是返回用量乘官方价的估计，不是独立核验的账单。原网页快照、哈希和摘录随证据归档。

## 提议拟合耗时

“拟合组秒数”是 Joblib 执行该提议的五种子训练和预测的墙钟时间，包含调度开销，不是五个种子的 CPU 时间之和。“评估秒数”另含表达式/矩阵准备和缓存 I/O。拒绝的提议未拟合，记 0；根模型不计入上面的逐提议平均数。原始计时见 runtime_timings.jsonl。

| 轮 | 索引（从 0） | 提议名 | 拟合组秒数 | 评估秒数 | 状态/拒绝原因 |
| --- | ---: | --- | ---: | ---: | --- |
{timing}

## 复现与检查

- 源提交 `{e['source_commit']}`，冻结源代码未修改。独立工作树执行；外部包装只加入计时、API 响应留存、代理设置和“仅许评估 2023”的断言。
- R1 / llm / run-id 0 / rounds 3 / per-round 8 / --no-promotion / n-jobs 32，单价参数 4 和 20，预算 200；完整参数、依赖版本和源文件哈希见 execution.json。
- 冻结表 SHA256：`{e['table_sha256']}`，运行后不变。
- 所有 losses 调用都只请求 2023；缓存文件均为 2023，每个数组 8,764 条逐事件平均对数损失。输出没有 promo/accept/deployed，sigma0 为 null。
- 代码的 Bench 构造函数会物理加载整张 2020–2025 表、数值列及标签，并建立所有年份的划分元数据；表达式求值也会覆盖整张表。--no-promotion 保证的是不拟合/评分/统计晋级窗，**不是文件读取层面的隔离**。本次没有改变冻结实现。如果阶段 B 需要更强的隔离，必须在冻结前单独设计，不能把本次描述成“晋级期标签从未载入内存”。
- 原始 API 用量、预算累计和 summary.json 费用逐项一致；所有审计检查通过。没有读取 2026 年行情。

阶段 A 只测成本、有效率与耗时，不对第 3 关给结论。阶段 B 的规模尚未冻结，本次没有按便宜单价扩大规模，也未开始新运行。

## 路径

- 本容器：`{out}`；实验容器：`/data/paper3/limitup_pilot/loop_A_001`（若挂载 /paper3，去掉 /data）。
- 共享预算：`/data/paper3/limitup_pilot/loop_budget.json`，勿清零。
- 共享缓存：`/data/paper3/limitup_pilot/loop_cache/`。
- 完整终端输出：TERMINAL.md；原始汇总：summary.json；逐提议和响应：ledger.jsonl、api_response_*.json；计时与详细审计：runtime_timings.jsonl、audit_summary.json。

## 原始 summary.json

```json
{json.dumps(s,indent=2,ensure_ascii=False)}
```
'''
(out/'REPORT.md').write_text(report)
(repo/'docs/limitup/LOOP_A_001_REPORT_20261116.md').write_text(report)
(pre/'REPORT.md').write_text('# 阶段 A 已完成\n\n完整报告：../loop_A_001/REPORT.md。首次模型查询、官方定价证据和运行过程记录保存在本目录。\n')
for name in ['runtime_timings.jsonl','run_plan.json','official_api_proxy_probe_001.json']:
    shutil.copy2(pre/name,out/name)
for p in pre.glob('api_response_*.json'):shutil.copy2(p,out/p.name)
dest=repo/'docs/limitup/data_audit/loop_A_001_20261116';dest.mkdir()
for name in ['REPORT.md','summary.json','ledger.jsonl','execution.json','TERMINAL.md','audit_summary.json','runtime_timings.jsonl','run_plan.json','official_api_proxy_probe_001.json']:
    shutil.copy2(out/name,dest/name)
for p in sorted(pre.glob('api_response_*.json')):shutil.copy2(p,dest/p.name)
for name in ['run_loop_A_001.py','loop_A_runtime_001.py','probe_loop_A_proxy_001.py','audit_loop_A_001.py','report_loop_A_001.py']:
    shutil.copy2(Path('/tmp')/name,dest/name)
shutil.copy2(pre/'official_docs.json',dest/'official_docs.json')
(dest/'official_pricing_public.html.gz').write_bytes(gzip.compress((pre/'official_pricing_public.html').read_bytes(),mtime=0))
shutil.copy2(base/'loop_budget.json',dest/'budget_snapshot.json')
(dest/'README.md').write_text('# 阶段 A 成本试验证据\n\n报告见 ../../LOOP_A_001_REPORT_20261116.md。缓存仍在共享磁盘，文件名与哈希见 audit_summary.json。密钥、凭据文件及请求认证头均未归档。\n')
manifest={str(p.relative_to(dest)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(dest.rglob('*')) if p.is_file()}
(dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Stage A report and evidence written:',dest,flush=True)
