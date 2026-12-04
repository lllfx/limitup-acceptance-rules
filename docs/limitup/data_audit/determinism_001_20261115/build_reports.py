"""Archive the completed diagnostic and prepare a reviewable C++ handoff. No fits or exporter runs."""
from pathlib import Path
import hashlib,json,shutil,statistics
repo=Path('/tmp/recap_determinism_4a68b13');base=Path('/workspace/public/paper3/limitup_pilot')
out=base/'determinism_001';control=base/'determinism_001_execution';handoff=base/'tick_export_2024_2025_001'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
j=read(out/'determinism.json');x=read(out/'execution.json');audit=read(out/'audit_summary.json');calls=read(out/'fit_calls.json')
assert audit['audit_passed'] and x['fit_calls']==30
rel=Path('docs/limitup/data_audit/determinism_001_20261115');ev=repo/rel;ev.mkdir(parents=True,exist_ok=False)
for name in ['determinism.json','execution.json','fit_calls.json','predictions.npz','train_event_keys.csv.gz','test_events.csv.gz','terminal.log','TERMINAL.md','audit_summary.json']:shutil.copy2(out/name,ev/name)
for name in ['raw_input_sha256.json.gz','run_plan.json']:shutil.copy2(control/name,ev/name)
for src,name in [('/tmp/run_determinism_001.py','run_capture.py'),('/tmp/audit_determinism_001.py','audit_predictions.py'),('/tmp/build_determinism_reports.py','build_reports.py')]:shutil.copy2(src,ev/name)
L=[]
def add(s=''):L.append(s)
add('# 2025 年持有模型复现诊断：determinism_001')
add();add('2026-11-15。按提交 `4a68b13` 的默认配置完成一次诊断，共 30 次拟合；没有修改任何冻结实验输出，没有额外拟合。')
add();add('**结论：本次没有复现原差异，原问题仍未解决。** 默认线程和单线程下，五个种子各重复三次都逐位一致；默认与单线程之间也逐位一致。所有最大绝对差、差异事件数和阈值翻转数均为 0。')
add();add('因此没有触发“默认线程有差异、单线程无差异”的已定分支，也没有触发“单线程仍有差异”的分支。不能将多线程浮点求和确认为根因，不能把本次结果写成“单线程已经修复”。全样本按比例规则的正式验收仍待定；持有预测层已通过的 (a)(b)(c) 结果保留，本诊断不用于重新判定。')
add();add('## 覆盖范围与结果')
add();add(f"训练 {j['train']:,} 个事件，测试 {j['test']:,} 个事件，{j['features']} 个特征；预测目标为 `next_intraday`。同一个进程、同一次 `build_events`，先默认线程，再单线程；各模式 5 个种子 × 3 次重复。默认 OpenMP 128、OpenBLAS 64 线程，单线程上下文内每次拟合的各线程池均核实为 1。")
add();add('| 模式 | 种子 | 三次预测哈希前 16 位 | 最大绝对差 | 差异事件 | 翻转次数（对第一次） |')
add('|---|---:|---|---:|---:|---|')
for row in j['rows']:add(f"| {row['threads']} | {row['seed']} | {' / '.join(row['sha256'])} | {row['max_abs_diff']} | {row['events_with_any_diff']} | {row['decision_flips_vs_first']} |")
add();add('各模式间同种子的逐事件预测也完全相同，核验见完整 `audit_summary.json`。只比较同种子重复结果，不要求不同种子的预测相同。')
add();add('## 与原 2025 年两份汇总的只读对照')
add();add('从保存的默认线程预测、测试事件收益和原统计函数重建完整模型阈值汇总，仅作取证。包括没有事件的最后一个交易日；交易日历来自 2025 年日线文件名，未额外读取行情内容。')
add();add('| 原始记录 | 持有次数净差（五种子合计） | sel 均值差 | sel SE 差 | sel z 差 | 水平及持有比例吻合 |')
add('|---|---:|---:|---:|---:|---|')
for c in audit['historical_summary_comparison']:
    d=c['sel_level_difference'];add(f"| `{c['reference']}` | {c['net_held_seed_event_count_difference']} | {d['mean']:+.12g} | {d['se']:+.12g} | {d['z']:+.12g} | {'是' if c['matches_within_1e_12'] else '否'} |")
add();add('本次重建与 `decision_c2_002` 的完整模型阈值水平及持有比例精确吻合；与 `decision_c2_001` 的原差异仍在。这不证明其中一份必然正确，也不重建六个去组模型的比较结果。净差 4 次不等于只改变了 4 个事件，原始逐事件预测没有保存，无法逐笔定位。')
add();add('## 证据边界与冻结前待办')
add();add('- 本次比较的是单进程内的重复拟合及线程模式，不覆盖独立进程或两个原始脚本的完整前序调用链。')
add('- 原始输入的 4,437 个 SHA256 与第 1 关完全一致；30 次拟合前的训练和测试输入指纹一致。模型、特征、读取源码哈希未变，六份冻结输出的哈希仍与正式运行记录相符。')
add('- 下一步应在新的诊断设计中保存两个原始调用路径的事件键、特征/标签矩阵指纹、逐种子预测及模型状态，比较独立进程和调用顺序。此处仅记录待办，本次没有自动增加真实拟合或重跑正式实验。')
add('- 单线程可以作为未来的执行约束，但本次不足以据此关闭复现问题；闭环冻结前仍需明确处理，付费代理与 20 个提议的成本试验本次均未启动。')
add();add('## 耗时')
add();add(f"全程 {x['elapsed_seconds']:.3f} 秒（含数据构建、指纹计算和预测保存）。下表仅计原拟合函数的耗时；两模式按固定先后顺序执行，不解释成普遍加速保证。")
add();add('| 模式 | 拟合数 | 总拟合秒数 | 单次均值秒数 |');add('|---|---:|---:|---:|')
for mode in ['default','single']:
    ts=[c['fit_elapsed_seconds'] for c in calls if c['mode']==mode];add(f'| {mode} | {len(ts)} | {sum(ts):.3f} | {statistics.mean(ts):.3f} |')
add();add('## 复现与文件')
add();add(f"运行提交 `{x['commit']}`。原脚本保持原样；一个转发包装器记录原 `fit_predict` 的返回数组、事件键、输入指纹和时间，未改变参数或增加拟合。默认种子 0–4、2025 年、三次重复，原始数据截止 2025-12-31；不读 2026 年市场内容。")
add();add('`predictions.npz` 含 30 个数组，键为 `default_seed0_repeat0` 等；每个数组按 `test_events.csv.gz` 行序对齐。`train_event_keys.csv.gz` 保存训练行序。完整 SHA256、实际线程池和调用顺序保存在 `fit_calls.json`。')
add()
for name,label in [('determinism.json','原诊断输出'),('audit_summary.json','逐事件复核与历史对照'),('predictions.npz','30 次完整预测'),('test_events.csv.gz','测试事件键和 next_intraday'),('train_event_keys.csv.gz','训练事件键'),('execution.json','命令、环境与源码哈希'),('fit_calls.json','每次拟合线程、耗时及输入指纹'),('raw_input_sha256.json.gz','原始文件哈希'),('run_capture.py','只捕获已有拟合的包装器'),('audit_predictions.py','无重拟合的输出核验'),('SHA256SUMS','证据文件校验和')]:add(f'- [{label}](data_audit/determinism_001_20261115/{name})')
add();add('## 完整终端输出');add();add('```text');add((out/'terminal.log').read_text().rstrip());add('```');add()
report='\n'.join(L);target=repo/'docs/limitup/DETERMINISM_001_RESULTS_20261115.md';assert not target.exists();target.write_text(report)
(out/'REPORT.md').write_text(report.replace('](data_audit/determinism_001_20261115/',f']({ev}/'))
(ev/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(ev.iterdir()) if p.is_file() and p.name!='SHA256SUMS'))

# Independently usable shared-disk handoff; never execute run_exports.py here.
rel2=Path('docs/limitup/data_audit/tick_export_2024_2025_20261115');ev2=repo/rel2;ev2.mkdir(parents=True,exist_ok=False)
for name in ['manifest.json','request_2024.csv','request_2025.csv','run_exports.py']:shutil.copy2(handoff/name,ev2/name)
shutil.copy2('/tmp/prepare_tick_export_2024_2025.py',ev2/'prepare_requests.py')
m=read(handoff/'manifest.json')
doc='''# 给 C++ 容器：2024、2025 年队列带导出

2026-11-15。Python 侧只准备清单和启动器，没有执行 C++。C++ 修改已经提交并推送为 `c640b14b6e6f6d61b668c37362f98d53b55abfb4`（`limit-tape-r3`），受 Git 管理的文件干净；无需再创建重复提交。未跟踪的 `data/` 保留，不纳入提交。

范围沿用 2023 年：深市主板、非 ST、10% 涨停价，所有 `record_U`、`record_Z`、`price_only` 类别保留。只导出 2024、2025；2026 年逐笔和日线内容均不读取。源输入是原来 59,142 行的 `tick_request_ready.csv`，没有按模型结果重选样本。

| 年 | 股票日 | 交易日 | record_U | record_Z | price_only |
|---|---:|---:|---:|---:|---:|
'''
for y,v in m['years'].items():doc+=f"| {y} | {v['rows']} | {v['days']} | {v['reason_counts']['record_U']} | {v['reason_counts']['record_Z']} | {v['reason_counts']['price_only']} |\n"
doc+='''
在之前成功导出 2023 年、已安装 pyarrow 的 **C++ 容器**执行下列命令。`PAPER3_ROOT` 填该容器的共享盘挂载根；如果是 `/paper3`，只替换第一行。下面的 `/data/paper3` 对应 Python 容器的 `/workspace/public/paper3`。

```bash
PAPER3_ROOT=/data/paper3
nohup python "$PAPER3_ROOT/limitup_pilot/tick_export_2024_2025_001/run_exports.py" \
  --paper3-root "$PAPER3_ROOT" \
  > "$PAPER3_ROOT/limitup_pilot/tick_export_2024_2025_001/launcher.log" 2>&1 &
```

启动器先核对 C++ 提交、工作树、清单与 SHA256、新目录，再构建 `limit_tape_dump`，依次导出两个年份。导出器保持原来的默认并行度，不使用 `--overwrite`，不重导 2023，不运行订单注入或模型。构建并行度 `-j8` 仅用于编译。

输出：

- `<PAPER3_ROOT>/limitup_pilot/tick_tape_2024_001/`
- `<PAPER3_ROOT>/limitup_pilot/tick_tape_2025_001/`
- `<PAPER3_ROOT>/limitup_pilot/cpp_export_2024_2025_001/execution.json`：状态、提交、二进制 / CMake 配置 / 脚本哈希、命令与耗时。
- 同一执行目录的 `build.log`、`export_2024.log`、`export_2025.log`；启动错误另在 `launcher.log`。

预期 manifest 的 jobs/day_rows 分别为 12,102 / 9,889，failed 为 0；不符合就停下并保存日志，不自行更改生产规则或补造行。源数据质量坏记录照常输出和计数，不能为了导出成功率剔掉。

导出完成后回传 `execution.json`。Python 侧再按既有 `qc=bad` 和全天前瞻修簿规则生成各年的隔离名单，按日期报告分布、在模型打分前冻结，随后验证 r4 保留子集失败数。此步骤不在本启动器执行；也不自动启动 2024/2025 决策模型或深市主板闭环。

生产端格式仍是已验证的首封与队列定义；r4 是消费端成交判定规则。不能再用砸板 F 行的卖一推断成交。

共享盘文件：`tick_export_2024_2025_001/manifest.json`、`request_2024.csv`、`request_2025.csv`、`run_exports.py`。仓库归档见下面链接。启动器只做过 Python 语法和 `--help` 检查，尚未在真实 C++ 容器执行。

'''
for name in ['manifest.json','request_2024.csv','request_2025.csv','run_exports.py','SHA256SUMS']:doc+=f'- [{name}](data_audit/tick_export_2024_2025_20261115/{name})\n'
target2=repo/'docs/limitup/TICK_EXPORT_2024_2025_HANDOFF_20261115.md';assert not target2.exists();target2.write_text(doc)
(handoff/'HANDOFF.md').write_text(doc.replace('](data_audit/tick_export_2024_2025_20261115/',f']({ev2}/'))
(ev2/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(ev2.iterdir()) if p.is_file() and p.name!='SHA256SUMS'))
index=repo/'docs/limitup/README.md';index.write_text(index.read_text()+'- [2025 年复现诊断：两种线程模式均未复现，问题仍未解释](DETERMINISM_001_RESULTS_20261115.md)\n- [给 C++ 容器：2024、2025 年导出清单与后台执行命令](TICK_EXPORT_2024_2025_HANDOFF_20261115.md)\n')
print('Diagnostic report, prediction evidence and C++ handoff prepared; no extra models or C++ executed.')
