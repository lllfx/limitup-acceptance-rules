"""Archive completed stage-1 outputs and render Markdown without refitting."""
from pathlib import Path
import hashlib,json,shutil

base=Path('/workspace/public/paper3/limitup_pilot');root=base/'stage1_v2_szmain_001'
repo=Path('/tmp/recap_stage1_ac9cf36');rel=Path('docs/limitup/data_audit/stage1_v2_szmain_001_20261115');ev=repo/rel
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan=read(root/'run_plan.json');state=read(root/'queue_status.json');audit=read(root/'audit_summary.json')
assert audit['structural_checks_passed'] and state['status'] in ['completed','stopped_for_registered_reassessment']
ev.mkdir(parents=True,exist_ok=False)
for name in ['run_plan.json','queue_status.json','raw_input_sha256.json.gz','all_market_hold_gate.json','audit_summary.json','STATUS.md']:
    shutil.copy2(root/name,ev/name)
for name in ['runtime_diagnostics.json','threadpool_configuration.json','threshold_consistency_diagnostic.json']:
    if (root/name).exists():shutil.copy2(root/name,ev/name)
for src,name in [('/tmp/run_stage1_v2_szmain_001.py','run_registered_queue.py'),('/tmp/audit_stage1_v2_szmain_001.py','audit_outputs.py'),('/tmp/build_stage1_v2_szmain_report.py','build_report.py'),('/tmp/diagnose_stage1_runtime.py','diagnose_runtime.py')]:shutil.copy2(src,ev/name)
data={}
for job in plan['jobs']:
    name=job['name']
    if name not in state['completed']:continue
    data[name]=read(base/name/job['output'])
    (ev/name).mkdir()
    for src,dst in [(base/name/job['output'],job['output']),(root/(name+'.execution.json'),'execution.json'),(root/(name+'.terminal.log'),'terminal.log'),(root/(name+'.terminal.md'),'TERMINAL.md')]:shutil.copy2(src,ev/name/dst)

L=[]
def add(s=''):L.append(s)
def pct(v):return f'{100*v:.4f}%'
def zs(rs,get):return ' / '.join(f'{get(r):+.4f}' for r in sorted(rs,key=lambda r:r['year']))
def link(path,label):return f'[{label}](data_audit/stage1_v2_szmain_001_20261115/{path})'
add('# 第 1 关：合同 v2 更正性重跑与深市主板子集结果')
add();add('日期：2026-11-15。全部数值来自冻结脚本首次真实运行；未调参、未重跑、未读取 2026 年市场内容。')
add()
hold=audit['forecasts']['pilot_c2_001']['hold']
if audit['queue_status']=='completed':
    sub=audit['forecasts']['pilot_szmain_001']['hold']
    add(f"**六项运行均完成。** 全样本持有任务预测层：**{hold['verdict']}**（(a)(b)(c) {'全部满足' if hold['passed'] else '未全部满足'}）；深市主板持有任务预测层：**{sub['verdict']}**（(a)(b)(c) {'全部满足' if sub['passed'] else '未全部满足'}）。")
    add();add('全样本门槛通过后才启动子集，符合已约定顺序。'+('持有预测层的前置门槛通过，可据此准备深市主板预测层闭环方案；决策层另按下文一致性核验处理，提议模型与预算仍需另行确定。' if sub['passed'] else '深市主板预测门槛未通过，按范围方案不在该子集启动闭环，不改变门槛。'))
else:
    add(f"**已完成三个全样本更正性重跑；三个深市主板运行未启动。** 全样本持有任务预测层判定：**{hold['verdict']}**，未全部满足 (a)(b)(c)。按[合同 v2](LABEL_CONTRACT_V2_20261114.md)第 5 节停下重新评估，不调整门槛，也不继续启动子集或闭环。")
add();add('这是预测与特征增益能否被统计确认的检查，不是策略盈利验收。带子实验的选择价值水平 z≥2 与本关的特征增益 z≥3 属于不同判据，不能互相替代。')
if not audit['threshold_consistency_all_passed']:
    add();add('**一致性检查未通过，整体输出核验不标为通过。** 按比例脚本的阈值列与原决策脚本存在差异，详见下表。预测小试的 (a)(b)(c) 结果独立保留；存在差异的按比例决策结果仅报告冻结脚本的读数，暂不作为正式验收结论。不修改输出、不重跑、不把差异当作浮点容差放过。')
add();add('| 持有任务验收项 | 沪深全样本 | 深市主板 10% |');add('|---|---|---|')
add('| 预测层 (a)(b)(c) | '+hold['verdict']+' | '+(audit['forecasts']['pilot_szmain_001']['hold']['verdict'] if 'pilot_szmain_001' in audit['forecasts'] else '未运行')+' |')
add('| 原阈值决策 | '+audit['decisions']['decision_c2_001']['hold']['verdict']+' | '+(audit['decisions']['decision_szmain_001']['hold']['verdict'] if 'decision_szmain_001' in audit['decisions'] else '未运行')+' |')
cells=[]
for name in ['decision_c2_002','decision_szmain_002']:
    if name not in audit['proportional']:cells.append('未运行')
    else:cells.append('数值：'+audit['proportional'][name]['verdict']+'；阈值复现'+('通过' if audit['threshold_consistency'][name]['passed'] else '**未通过，暂不验收**'))
add('| 按比例持有 | '+' | '.join(cells)+' |')
add();add('## 执行情况')
add();add('| 运行 | 范围 | 内容 | 状态 | 耗时 |')
add('|---|---|---|---|---:|')
for job in plan['jobs']:
    n=job['name'];done=n in state['completed'];x=read(root/(n+'.execution.json')) if done else None
    add(f"| `{n}` | {'沪深非 ST' if job['market']=='all' else '深市主板 10%'} | { {'pilot.json':'预测层','decision.json':'阈值决策与三档成交','decision_v2.json':'持有按比例规则'}[job['output']]} | {'完成，退出码 0' if done else '依冻结门槛未启动'} | {str(round(x['elapsed_seconds'],3))+' 秒' if x else '—'} |")
add();add('默认测试年 2023–2025、五个种子 0–4、Alpha158、训练窗口、成本、模型及统计量全部保持不变；子集仅增加登记要求的 `--market szmain`。三个全样本结束后核验持有二分类门槛。')
add();add('用户本次明确授权执行前一轮说明的六项运行；深市主板文档仍标记草案，本次执行仅覆盖既有 S0 日线子集与已接受的 10% 价格范围，不将草案其余步骤视为冻结或授权。')
add()
add('## 预测层：逐项门槛')
add();add('仅二分类标签用于门槛；连续标签完整报告但不参与判定。(a) 强模型胜简单基线至少两年 z≥3；(b) 至少两组特征各有至少两年 z≥3；(c) 重训 MDE80 不超过最大单组增益的一半，至少两年满足。以下计算用 JSON 完整精度。')
for name,tasks in audit['forecasts'].items():
    add();add(f'### {name}')
    rs=data[name]['results'];summary=data[name]['summary']
    add();add(f"全期事件 {summary['events']:,}；范围 `{summary['range'][0]}` 至 `{summary['range'][1]}`；模型实际训练/测试事件数见逐项表。")
    if 'market' in summary['contract']:add();add(f"深市主板范围过滤：{summary['contract']['market']}。`dropped_not_10pct_limit = 133`，与运行前核对一致。")
    for task,gate in tasks.items():
        add();add(f"**{task}：{gate['verdict']}**。 (a) {'通过' if gate['a_passed'] else '未通过'}，年份 {gate['a_years']}；(b) {'通过' if gate['b_passed'] else '未通过'}，特征组 {gate['b_groups']}；(c) {'通过' if gate['c_passed'] else '未通过'}，年份 {gate['c_years']}。")
        br=[r for r in rs if r['task']==task and r['label']=='bin']
        add();add('| 年 | 训练 / 测试事件 | 基线 / 强模型损失 | 提升 z | 重训 MDE80 | 最大增益特征 | 最大增益的一半 | (c) |')
        add('|---|---:|---:|---:|---:|---|---:|---|')
        for r in br:
            c=next(c for c in gate['c_details'] if c['year']==r['year'])
            add(f"| {r['year']} | {r['train_events']} / {r['test_events']} | {r['base_loss']:.8f} / {r['strong_loss']:.8f} | {r['headroom']['z']:+.6f} | {c['mde80']:.9f} | {c['max_group']} | {c['half_max_gain']:.9f} | {'满足' if r['year'] in gate['c_years'] else '不满足'} |")
        add();add('| 特征组 | 2023 增益 / z | 2024 增益 / z | 2025 增益 / z | z≥3 年数 |')
        add('|---|---:|---:|---:|---:|')
        for g in sorted(br[0]['edits']):add('| '+g+' | '+' | '.join(f"{r['edits'][g]['gain']:+.8f} / {r['edits'][g]['z']:+.6f}" for r in br)+f" | {len(gate['b_group_years'][g])} |")
    add();add('连续标签（描述性，不参与门槛）：')
    add();add('| 任务 / 年 | 强模型胜基线 z | top 20% 超额收益 | 重训 MDE80 |')
    add('|---|---:|---:|---:|')
    for r in rs:
        if r['label']=='ret':add(f"| {r['task']} / {r['year']} | {r['headroom']['z']:+.6f} | {pct(r['top_fifth_excess_payoff'])} | {r['null_seed']['mde80_mean']:.9f} |")
add();add('## 决策层：阈值与按比例规则')
add();add('本节判定依据特征组编辑的 z，完整模型自身的选择价值水平 z 仅作报告。持有任务可确认要求至少同一组特征在至少两年 z≥3；不可确认指任意组任意年都没有 z≥2，其余为介于两者之间。按比例规则不因本次结果继续修改或更换。')
for name,d in audit['decisions'].items():
    add();add(f'### {name}')
    for task,v in d.items():add();add(f"**{task}：{v['verdict']}**；合格组：{v['qualifying_groups']}。")
    add();add('seal 使用预测收益主分数；符合条件的同一年须三档增益均为正，且至少两档 z≥3，至少两个测试年满足。三档分别为假设，不能据此声称逐单真实收益。')
    add();add('| 任务 / 分数 / 年 / 情景 | 选择价值均值 / z | P&L 均值 / z | 重训 MDE80 |')
    add('|---|---:|---:|---:|')
    for r in data[name]['results']:
        for scenario,s in r['sel'].items():
            p=r['pnl'][scenario]['level'];v=s['level']
            add(f"| {r['task']} / {r['score']} / {r['year']} / {scenario} | {v['mean']:+.8f} / {v['z']:+.6f} | {p['mean']:+.8f} / {p['z']:+.6f} | {s['null_seed']['mde80_mean']:.9f} |")
    add();add('hold 阈值规则各组编辑 z：')
    hrs=[r for r in data[name]['results'] if r['task']=='hold']
    add();add('| 组 | 2023 z | 2024 z | 2025 z |');add('|---|---:|---:|---:|')
    for g in sorted(hrs[0]['sel']['gain_over_open']['edits']):add('| '+g+' | '+' | '.join(f"{r['sel']['gain_over_open']['edits'][g]['z']:+.6f}" for r in hrs)+' |')
for name,v in audit['proportional'].items():
    add();add(f'### {name}')
    check=audit['threshold_consistency'][name]
    add();add(f"**按比例规则的冻结门槛读数：{v['verdict']}**；合格组：{v['qualifying_groups']}。"+('一致性检查通过。' if check['passed'] else '但一致性检查未通过，暂不作为正式验收结论。'))
    add();add(f"阈值列与 `{check['compared_to']}` 的水平、各组编辑和重训噪声逐值比较：{'通过' if check['passed'] else '未通过'}，最大绝对差 {check['max_absolute_difference']:.12g}。")
    if not check['passed']:
        add();add(f"差异年份：{check['failed_years']}；两次运行源代码哈希、默认参数与环境记录一致，输入文件大小 / mtime 核验未变；事件数一致。现有输出未保存逐事件预测，不能仅由汇总统计确定差异来自训练、特征数值还是其他数值非确定性。未做第二次真实拟合来追查，根因尚未证实。旧口径的两份原始输出阈值列逐值一致，不能据此忽略当前新差异。")
        if name=='decision_c2_002':
            add();add('进一步只读核查：2023、2024 年完全一致；2025 年原脚本持有比例 0.30741998693664274、按比例脚本阈值列 0.30736773350751145，五种子合计持有次数净少 4 次（不代表仅 4 次决策改变）；完整模型选择价值日均差 −0.0020405098963328927。由水平减编辑均值恢复的六个去组模型均值差均不超过 2.78e−17。差异集中在完整模型的汇总，已经不只是统计 z 的显示舍入，但还无法定位到事件或训练种子。详见 `threshold_consistency_diagnostic.json`。')
        add();add('| 年 / 字段 | 原决策脚本 | 按比例脚本阈值列 | 绝对差 |');add('|---|---:|---:|---:|')
        for d in check['differences']:
            add(f"| {d['year']} / {d['field']} | {d['reference']:+.12g} | {d['observed']:+.12g} | {d['absolute_difference']:.12g} |")
    add();add('| 年 / 层 | 水平均值 / z | 重训 MDE80 |');add('|---|---:|---:|')
    for r in data[name]['results']:
        for label in ['forecast','threshold','proportional','proportional_winsor']:
            s=r[label];add(f"| {r['year']} / {label} | {s['level']['mean']:+.8f} / {s['level']['z']:+.6f} | {s['null_seed']['mde80_mean']:.9f} |")
    add();add('按比例主规则的各组编辑 z：')
    add();add('| 组 | 2023 z | 2024 z | 2025 z |');add('|---|---:|---:|---:|')
    for g in sorted(data[name]['results'][0]['proportional']['edits']):add('| '+g+' | '+' | '.join(f"{r['proportional']['edits'][g]['z']:+.6f}" for r in data[name]['results'])+' |')
    add();add('`forecast` 列预测的是次日开盘到收盘收益；预测小试的 hold 连续标签是次日开盘溢价，两者不应直接逐值比较。按比例规则具有近似线性结构，其确认性不能解释成一般决策问题已解决。')
add();add('## 与旧口径并列对照')
add();add('旧结果保留，不被本次结果替换。新旧标签和样本都可能变化，以下仅作更正性敏感性对照，不将差异解释为模型改进。')
old=read(base/'pilot_001_fixed/pilot.json')
shutil.copy2(base/'pilot_001_fixed/pilot.json',ev/'previous_pilot_001_fixed.json')
add();add('| 任务 / 年 | 旧口径测试数 → v2 | 强模型胜基线 z：旧 → v2 | 重训 MDE80：旧 → v2 |')
add('|---|---:|---:|---:|')
for r in data['pilot_c2_001']['results']:
    if r['label']!='bin':continue
    o=next(q for q in old['results'] if (q['task'],q['label'],q['year'])==(r['task'],r['label'],r['year']))
    add(f"| {r['task']} / {r['year']} | {o['test_events']} → {r['test_events']} | {o['headroom']['z']:+.6f} → {r['headroom']['z']:+.6f} | {o['null_seed']['mde80_mean']:.9f} → {r['null_seed']['mde80_mean']:.9f} |")
for n,filename,newname,key in [('decision_001','decision.json','decision_c2_001','threshold'),('decision_002','decision_v2.json','decision_c2_002','proportional')]:
    old=read(base/n/filename);shutil.copy2(base/n/filename,ev/('previous_'+n+'.json'))
    add();add(f'持有 {key} 各组编辑 z（2023 / 2024 / 2025），旧 → v2：')
    ors=[r for r in old['results'] if r.get('task','hold')=='hold'];nrs=[r for r in data[newname]['results'] if r.get('task','hold')=='hold']
    getter=(lambda r:r['sel']['gain_over_open']['edits']) if key=='threshold' else (lambda r:r['proportional']['edits'])
    add();add('| 组 | 旧口径三年 z | 合同 v2 三年 z |');add('|---|---:|---:|')
    for g in sorted(getter(ors[0])):add('| '+g+' | '+zs(ors,lambda r:getter(r)[g]['z'])+' | '+zs(nrs,lambda r:getter(r)[g]['z'])+' |')
add();add('## 完整证据与运行纪律')
add();add(f"- 运行源码提交：`{plan['commit']}`。相对合同 v2 冻结提交 `13b3cf2`，模型脚本只增加了此前接受的市场范围筛选；模型、特征与统计核心无变更。")
add(f"- 原始输入只读 2020–2025：{plan['raw_files']:,} 个文件。清单保存 SHA256、大小与 mtime；每次运行前后核对大小与 mtime，源码与登记稿哈希也未变。")
add('- 环境：Python 3.10.13、numpy 1.23.5、pandas 1.5.3、scikit-learn 1.4.1.post1；未覆盖线程环境变量。')
add('- 性能核查：同环境线程池默认 OpenMP 128、OpenBLAS 64 线程；第二项进程采样有 206 个线程，3.003 秒墙钟内消耗 86.8 CPU 秒，无交换内存、CPU 限流或当时的系统 CPU / 内存压力。第一项实际 1007.476 秒完成。此证据排除该时段进程静止，但不是性能剖析，不能据此量化线程开销或预言加速比。正式队列保持原配置，没有为性能重跑。')
add('- `expm1` 特征计算警告完整保留；无异常退出。输出审计检查登记年份、默认种子、合同、所有组、统计量有限性与阈值复现。未据结果修改读取、标签、模型或判据。')
add('- 不调用 C++、代理或外部付费 API；第 1 关通过也不自动授权闭环和代理预算。')
add()
for path,label in [('run_plan.json','运行前计划与源码哈希'),('queue_status.json','六项队列最终状态'),('raw_input_sha256.json.gz','原始输入哈希'),('audit_summary.json','完整精度门槛判读与输出核验'),('audit_outputs.py','无重拟合的输出核验脚本'),('run_registered_queue.py','单次顺序执行脚本'),('SHA256SUMS','证据 SHA256 清单')]:add('- '+link(path,label))
for job in plan['jobs']:
    n=job['name']
    if n in state['completed']:add('- '+link(n+'/'+job['output'],n+' 完整 JSON')+'；'+link(n+'/execution.json','命令与执行记录')+'；'+link(n+'/TERMINAL.md','终端原文 Markdown'))
add();add('## 完整终端输出')
for name in state['completed']:
    add();add('### '+name);add();add('```text');add((root/(name+'.terminal.log')).read_text().rstrip());add('```')
add()
report='\n'.join(L)
target=repo/'docs/limitup/STAGE1_V2_SZMAIN_RESULTS_20261115.md';assert not target.exists();target.write_text(report)
local=report.replace('](data_audit/stage1_v2_szmain_001_20261115/',f']({ev}/').replace('](LABEL_CONTRACT_V2_20261114.md)',f']({repo}/docs/limitup/LABEL_CONTRACT_V2_20261114.md)')
(root/'REPORT.md').write_text(local)
(ev/'SHA256SUMS').write_text(''.join(sha(p)+'  '+str(p.relative_to(ev))+'\n' for p in sorted(ev.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
index=repo/'docs/limitup/README.md'
intro='**闭环前置问题未关闭：先阅读[价格与明细口径审计](PRICE_ALIGNMENT_AUDIT_20261114.md)。** 此前结果使用 raw limit_list_d 的样本和 U/Z 标签，尚未完成统一标签契约。'
updated='**当前口径与门槛以[标签与样本合同 v2](LABEL_CONTRACT_V2_20261114.md)和[第 1 关结果](STAGE1_V2_SZMAIN_RESULTS_20261115.md)为准。** 原始差异证据见[价格与明细口径审计](PRICE_ALIGNMENT_AUDIT_20261114.md)；旧口径结果保留，不替代更正性验证。'
index.write_text(index.read_text().replace(intro,updated)+'- [第 1 关：合同 v2 更正性重跑与深市主板子集正式结果](STAGE1_V2_SZMAIN_RESULTS_20261115.md)\n')
print('Stage-1 report and evidence archived; official experiment outputs unchanged.')
