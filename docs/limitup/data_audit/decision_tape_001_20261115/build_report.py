"""Archive and render the completed registered experiment; no raw data reads or fits."""
from pathlib import Path
import hashlib,json,shutil

repo=Path('/tmp/recap_decision_tape_cc5644c')
out=Path('/workspace/public/paper3/limitup_pilot/decision_tape_001')
rel=Path('docs/limitup/data_audit/decision_tape_001_20261115')
ev=repo/rel
j=json.loads((out/'decision_tape.json').read_text())
x=json.loads((out/'execution.json').read_text())
a=json.loads((out/'audit_summary.json').read_text())
assert a['passed'] and x['returncode']==0
rows={r['score']:r for r in j['results']};r=rows['payoff']
for name in ['decision_tape.json','execution.json','raw_input_sha256.json.gz','terminal.log','audit_summary.json']:
    shutil.copy2(out/name,ev/name)
shutil.copy2('/tmp/run_decision_tape_001.py',ev/'run_decision_tape_001.py')

def f(n):return f'{n:+.8f}'
def pct(n):return f'{100*n:.4f}%'
lines=[]
def add(s=''):lines.append(s)
add('# 逐单成交决策实验 decision_tape_001：2023 年正式结果')
add()
add('日期：2026-11-15。状态：冻结后首次真实运行完成，未重跑、未调参。')
add()
add(f"**单年初读：{a['one_year_verdict']}。** 主分数 `payoff`、50 ms、未定算未成交的选择价值 z = **{a['z_ms50_und0']:.9f}**；未定算成交的 z = **{a['z_ms50_und1']:.9f}**，两者均 ≥ 2。判读使用 JSON 的完整精度，符合[登记稿](STAGE2B_TAPE_PLAN_20261115.md)第 4 节第一档。")
add()
add('因此可准备 2024–2025 年带子；正式导出前仍须把 C++ 的未提交改动冻结为可引用提交。本次没有启动 C++、其余年份实验或付费代理。三年中至少两年满足双情景 z ≥ 2 才能称为“可确认”；当前只有 2023 年证据。')
add()
main=r['sel']['ms50_und0']['level']
add(f"**选择价值不等于盈利。** 主情景下选择价值日均 {f(main['mean'])}，但模型所选订单的平均每笔成交净收益是 **{pct(r['net_payoff_per_fill']['ms50_und0'])}**（含固定 0.2% 成本），P&L 水平 z = {r['pnl']['ms50_und0']['level']['z']:+.6f}。正选择价值只说明优于同下单比例的随机选择，不证明净盈利，也不证明某个特征组改动已被确认。")
add()
add('## 样本与运行核验')
add()
add('| 项目 | 结果 |')
add('|---|---:|')
for label,value in [
    ('测试年 / 交易日',f"2023 / {r['test_days']}"),
    ('深市主板日线测试事件',r['events_daily_sample']),
    ('与带子首封订单相交、实际测试事件',r['events_with_tape_order']),
    ('日线事件中无带子订单、不进入本次测试',r['events_without_tape_order']),
    ('带子全部首封订单股票日',a['raw_tape_order_stock_days']),
    ('带子订单未进入日线测试样本',a['tape_order_keys_not_in_daily_test_sample']),
    ('日线全样本封板比例',pct(r['sealed_share_all'])),
    ('有带子订单样本封板比例',pct(r['sealed_share_with_order'])),
    ('无带子订单样本封板比例（由两项汇总相减推导）',pct(a['derived_sealed_share_without_tape_order'])),
    ('主分数每种子平均下单数',f"{r['orders_per_seed']:.1f}"),
    ('正式运行耗时',f"{x['elapsed_seconds']:.3f} 秒"),
    ('退出码 / 输出审计',f"{x['returncode']} / passed"),
]:add(f'| {label} | {value} |')
add()
add('训练和阈值校准仍使用日线全事件；测试只使用日线事件与带子首封订单的交集。无订单事件包括从未封板、开盘即涨停及质量隔离等情况，现有汇总没有逐类归因；不能把 696 条全部视为源数据坏记录。另有 16 个带子订单未进入日线测试样本，此处仅报告交集差异，不推定原因。')
add()
add('本次样本不是此前沪深两市样本。下文三档假设使用同一批测试事件作对照，不能直接用本次 z 与旧报告的 z 归因成交机制。10% 价格规则在全期深市主板过滤中排除 133 条；该数是全期计数，不是仅 2023 年。')
add()
add('| 延迟 | 测试样本内未定事件 | 占测试事件 |')
add('|---|---:|---:|')
for ms,n in r['undetermined'].items():add(f"| {ms} ms | {n} | {pct(n/r['events_with_tape_order'])} |")
add()
add('未定全成交 / 全不成交只是敏感性情景，并非选择价值或盈亏的严格上下界。这里的未定计数限于实验交集，因而不同于带子全样本的 102 行总数。')
add()
add('## 所有成交情景的水平结果')
add()
add('`sel` 为每天各事件 `(是否下单 − 模型在测试年的下单比例) × 成交 × 净收益` 的和，再对五个种子平均；日均值不是组合收益率。成交率、成交净收益按模型实际选择的订单计算；“全事件”列对应对测试事件全部挂单的诊断。净收益先按每笔计算，再按成交权重汇总。')
for score,rec in rows.items():
    add()
    add(f"### {'主分数：预测收益 payoff' if score=='payoff' else '次分数：预测封板概率 p_seal'}")
    add()
    add(f"每种子平均下单 {rec['orders_per_seed']:.1f} 笔。下表截尾统计、盈亏和所有非主情景均不参与冻结判定。")
    add()
    add('| 情景 | sel 日均 | sel z | 截尾 sel z | P&L 日均 | P&L z | 选中成交率 | 选中每笔净收益 | 全事件成交率 | 全事件每笔净收益 |')
    add('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for scenario in rec['sel']:
        s=rec['sel'][scenario]['level'];w=rec['sel_winsor'][scenario]['level'];p=rec['pnl'][scenario]['level']
        add(f"| `{scenario}` | {f(s['mean'])} | {s['z']:+.6f} | {w['z']:+.6f} | {f(p['mean'])} | {p['z']:+.6f} | {pct(rec['fill_rate'][scenario])} | {pct(rec['net_payoff_per_fill'][scenario])} | {pct(rec['fill_rate_all_events'][scenario])} | {pct(rec['net_payoff_per_fill_all_events'][scenario])} |")
add()
add('## 特征组编辑与重训噪声：全部登记统计')
add()
add('编辑 z 是全模型减去移除该组特征后的模型，正值表示保留该组有利。主判定检验策略选择价值水平，不使用编辑 z。MDE80 是相邻种子重训差异的平均最小可检测效应；不将它与其他实验的验收规则混用。完整 mean / se / z 与重训噪声三项均保存在原始 JSON。')
for score,rec in rows.items():
    for stat in ['sel','sel_winsor','pnl']:
        add()
        add(f'### {score} / {stat}')
        add()
        groups=list(rec[stat]['ms50_und0']['edits'])
        add('| 情景 | 水平 SE | 重训绝对差均值 | 重训 SE 均值 | 重训 MDE80 | '+' | '.join(g+' z' for g in groups)+' |')
        add('|---|'+'---:|'*(4+len(groups)))
        for scenario,s in rec[stat].items():
            n=s['null_seed']
            add('| `'+scenario+'` | '+' | '.join([f"{s['level']['se']:.8f}",f"{n['abs_gain_mean']:.8f}",f"{n['se_mean']:.8f}",f"{n['mde80_mean']:.8f}"]+[f"{s['edits'][g]['z']:+.6f}" for g in groups])+' |')
add()
add('## 可复现证据')
add()
add(f"- 冻结运行提交：`{x['commit']}`。")
add(f"- `fills.csv` SHA256：`{x['fills_sha256']}`。运行前后完全一致。")
add(f"- 原始输入清单包含 {x['raw_files']:,} 个 2020–2025 年文件的 SHA256、大小与 mtime；未读取 2026 年市场内容。运行后输入大小与 mtime 未变，脚本和登记稿哈希未变。")
add(f"- Python 3.10.13；numpy {x['environment']['packages']['numpy']}；pandas {x['environment']['packages']['pandas']}；scikit-learn {x['environment']['packages']['scikit-learn']}。线程环境变量未覆盖。")
add('- 五个默认种子 0–4、成本 0.2%、校准 80% 分位数；仅指定登记要求的 `--test-years 2023` 和输入输出路径。')
add('- 特征计算有两条 `expm1` 无效值警告，完整保留；无异常退出，登记结果的水平统计和各组编辑 mean / se / z 均通过有限性检查。没有据警告改代码或重跑。')
add()
for name,label in [('decision_tape.json','官方完整输出 JSON'),('terminal.log','完整终端原文'),('execution.json','命令、时间、环境与源码哈希'),('raw_input_sha256.json.gz','原始输入哈希清单'),('audit_summary.json','只读输出核验与完整精度判读'),('audit_decision_tape.py','输出核验脚本（无重新拟合）'),('run_decision_tape_001.py','单次运行包装脚本'),('SHA256SUMS','本次证据文件校验和')]:
    add(f'- [{label}](data_audit/decision_tape_001_20261115/{name})')
add()
add('实际命令：')
add()
add('```bash')
add(' '.join(x['command']))
add('```')
add()
add('## 局限与后续')
add()
add('只有可完整重建、且存在首封订单的深市主板股票日，质量隔离不应视为随机缺失；日线供应商首封特征与带子触发定义有差异。100 股订单不能支持容量结论。200 条独立撮合验证只覆盖已披露的主路径，未覆盖分支不能宣称都已得到验证；r4 对队列清空与到所时队列为空作未定处理，未在本批真实输出中出现的集合竞价推断不能据此宣称已验证。')
add()
add('下一步按登记准备其余年份，三年齐备后统一判定。本次不延伸到 C++ 导出，不启动第 1 关的合同 v2 / 深市主板补跑，也不替代它们；闭环还需这些前置结果及提议模型和预算的决定。')
add()
add('## 完整终端输出（含警告）')
add()
add('```text')
add((out/'terminal.log').read_text().rstrip())
add('```')
add()
report='\n'.join(lines)
target=repo/'docs/limitup/DECISION_TAPE_001_RESULTS_20261115.md'
assert not target.exists()
target.write_text(report)
local=report.replace('](data_audit/decision_tape_001_20261115/',f']({ev}/').replace('](STAGE2B_TAPE_PLAN_20261115.md)',f']({repo}/docs/limitup/STAGE2B_TAPE_PLAN_20261115.md)')
(out/'REPORT.md').write_text(local)
shutil.copy2('/tmp/build_decision_tape_report.py',ev/'build_report.py')
manifest=''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in sorted(ev.iterdir()) if p.is_file() and p.name!='SHA256SUMS')
(ev/'SHA256SUMS').write_text(manifest)
readme=repo/'docs/limitup/README.md'
readme.write_text(readme.read_text()+'- [逐单成交决策 decision_tape_001：2023 年正式结果与冻结判读](DECISION_TAPE_001_RESULTS_20261115.md)\n')
print('Markdown report and evidence archived; original result JSON unchanged.')
