from pathlib import Path
import datetime,hashlib,json,shutil

base=Path('/workspace/public/paper3/limitup_pilot')
root=base/'events_freeze_compare_001'
repo=Path('/tmp/recap_freeze_events_21f359a')
compare=json.loads((root/'comparison.json').read_text())
audit=json.loads((root/'readback_audit.json').read_text())
cpu=json.loads((root/'busy_cpu_samples.json').read_text())
entries=compare['comparisons']
same_metadata=all(x['metadata_json_equal_first'] for x in entries)
same_parquet=len({x['parquet_sha256'] for x in entries})==1
same_readback=all(not x['readback_hash_mismatches_first'] for x in audit['runs'])
matched=all([same_metadata,same_parquet,same_readback])
samples=cpu['samples']; first,last=samples[0],samples[-1]
seconds=(datetime.datetime.fromisoformat(last['at_utc'])-datetime.datetime.fromisoformat(first['at_utc'])).total_seconds()
util=[]
for key,a in first['selected_cpu_ticks'].items():
    b=last['selected_cpu_ticks'][key]
    total=sum(b[:8])-sum(a[:8]); idle=b[3]+b[4]-a[3]-a[4]
    util.append(100*(total-idle)/total)
common=set(first['workers'])&set(last['workers'])
worker_cpu=sum((last['workers'][p]['utime_ticks']+last['workers'][p]['stime_ticks']-first['workers'][p]['utime_ticks']-first['workers'][p]['stime_ticks'])/cpu['clock_ticks_per_second'] for p in common)
busy={'samples':len(samples),'measurement_seconds':seconds,'shared_cpus':cpu['cpus'],
      'min_workers_observed':min(len(x['workers']) for x in samples),'max_workers_observed':max(len(x['workers']) for x in samples),
      'mean_selected_cpu_utilization_percent':sum(util)/len(util),'cpu_utilization_percent':util,
      'background_worker_cpu_seconds':worker_cpu,'background_worker_average_cores':worker_cpu/seconds}
(root/'busy_summary.json').write_text(json.dumps(busy,indent=2)+'\n')
records=[json.loads((base/x['run']/'execution.json').read_text()) for x in entries]
table='\n'.join(f"| {x['run']} | {'4 核共享背景负载' if i==2 else '正常环境'} | {r['elapsed_seconds']:.3f} | {x['rows']:,} | {len(x['column_hash_mismatches'])} | {'一致' if x['metadata_json_equal_first'] else '不一致'} |" for i,(x,r) in enumerate(zip(entries,records)))
conclusion='三次独立进程结果完全一致，跨进程比较完成。' if matched else '三次独立进程出现差异，请检查 comparison.json 和 readback_audit.json，尚不能确认一致。'
interpretation='本次三次构建未复现跨进程特征变化。按此前约定，旧 decision_c2_001 差异记为一次未能复现的运行，不再据此追查特征表；本结果没有定位旧差异的根因，也不是对所有环境的确定性证明。' if matched else '本次复现了差异，需在进入闭环前定位。未修改冻结代码、输出或判定规则。'
report=f'''# 冻结事件表三进程重复比较

{conclusion}

保留 events_frozen_001，只补跑 events_frozen_002、events_frozen_003，合计三个独立 Python 子进程。源提交均为 `21f359a127dfc1301c719d9fe844f7538a038398`；三份计算脚本 SHA256、4,437 份原始文件 SHA256、软件版本与首次相同。新运行只传 --raw、--out，未覆盖默认种子、年份、合同、特征或截止日期。

| 输出目录名 | 条件 | 运行秒数 | 事件数 | 相对首次不同列数 | 原脚本完整 JSON |
| --- | --- | ---: | ---: | ---: | --- |
{table}

首次运行在 2026-11-15 晚完成，两次补跑在 2026-11-16 凌晨完成（北京时间）。重复调用没有重用第一进程的特征表。没有拟合模型、修改旧输出、启动 C++ 或调用付费模型；未读取 2026 年行情数据。

## 比较范围与哈希

- 保存前的 381 个列哈希：{'全部一致' if same_metadata else '见 comparison.json'}；各年份持有样本键与 numeric 哈希、合同报告、行数、日历均纳入完整 JSON 比较。
- 三份 events.sha256.json 文件 SHA256：`{entries[0]['metadata_file_sha256']}`；文件字节{'完全一致' if len({x['metadata_file_sha256'] for x in entries})==1 else '不同'}。
- 三份 events.parquet 文件 SHA256：`{entries[0]['parquet_sha256']}`；文件字节{'完全一致' if same_parquet else '不同'}。
- 原脚本 `all`：`{entries[0]['all']}`。
- Parquet 读回 381 列哈希跨进程{'全部一致' if same_readback else '存在差异'}；读回表示的 all：`{audit['runs'][0]['readback_all']}`。
- 预测层测试样本 `hold_sample & next_ok`（标签 cont）在三份表中键与标签哈希一致：2023 为 8,764、2024 为 17,503、2025 为 15,272。

Parquet 读回仍有首次报告中同样的三处表示变化：industry/last_time 缺失对象变为 None，next_px_u 从 object 变为 bool。在审计副本中恢复原表示后三次的全部列均恢复保存前哈希。177 个持有特征以及 cont、hold_ret、next_intraday 的哈希不需要转换即可匹配。未修改任何原始 parquet 或 JSON。

## 繁忙条件的实际证据

第三次由 taskset 将冻结进程与 4 个独立 CPU 计算进程放在同一组 4 核：`{cpu['cpus']}`。工作进程只计算 SHA256，不读写行情；正常优先级，最长 1,800 秒，冻结进程退出后立即终止。其余 CPU 不施加人工负载。这是限定资源内的 CPU 竞争条件，不声称整台 128 核机器满载。CPU 亲和性变化仅用于这次压力条件，实验脚本参数与线程环境变量保持默认。

- 采样 {len(samples)} 次，覆盖 {seconds:.1f} 秒；观测背景进程数 {busy['min_workers_observed']}–{busy['max_workers_observed']}。
- 这 4 核的平均利用率 {busy['mean_selected_cpu_utilization_percent']:.2f}%。
- 背景进程在观测窗口消耗 {worker_cpu:.2f} CPU 秒，平均占用 {busy['background_worker_average_cores']:.2f} 核。
- 原始 CPU tick、进程 CPU 时间与亲和性见 busy_cpu_samples.json；负载曲线原始采样见 events_frozen_003.load.json。这里没有模型拟合，未测试多线程训练。

## 解释与后续输入

{interpretation}

闭环仍可固定读取首次 events_frozen_001/events.parquet。本次没有启动闭环，也没有验收此前暂缓的全样本按比例决策规则。

两项首次报告的提醒仍然成立：脚本 hold_by_year 是包含停牌结算事件的决策口径，不能替代已经通过验收的预测层口径；日期、代码排序改变了旧诊断训练行顺序，不能承诺重训与旧模型逐位一致。若为闭环建立新基线，应使用同一冻结表、同一顺序和预先登记的评估规则。

## 路径与证据

- 本容器汇总：`{root}/REPORT.md`。
- 用户实验容器汇总：`/data/paper3/limitup_pilot/events_freeze_compare_001/REPORT.md`；挂载为 /paper3 时去掉 /data。
- 三次表分别在共享目录 events_frozen_001、events_frozen_002、events_frozen_003；大体积表未纳入 Git。
- 仓库证据：`docs/limitup/data_audit/events_freeze_compare_001_20261116/`，包含逐列哈希、三次元数据、完整终端输出、读回审计、CPU 采样、运行/审计脚本及 SHA256 清单。
'''
(root/'REPORT.md').write_text(report)
(repo/'docs/limitup/FROZEN_EVENTS_REPEATS_20261116.md').write_text(report)
dest=repo/'docs/limitup/data_audit/events_freeze_compare_001_20261116'
dest.mkdir()
for p in sorted(root.iterdir()):
    if p.is_file():shutil.copy2(p,dest/p.name)
for entry in entries:
    d=dest/entry['run'];d.mkdir()
    for name in ['events.sha256.json','execution.json','TERMINAL.md']:
        shutil.copy2(base/entry['run']/name,d/name)
for name in ['run_freeze_events_repeats_001.py','monitor_freeze_events_repeats_001.py','audit_freeze_events_repeats_001.py','report_freeze_events_repeats_001.py']:
    shutil.copy2(Path('/tmp')/name,dest/name)
(dest/'README.md').write_text('# 三次独立进程事件表比较证据\n\n报告见 ../../FROZEN_EVENTS_REPEATS_20261116.md。首次运行证据另见 ../events_frozen_001_20261115/。三份 parquet 保留在共享磁盘，未提交 Git。\n')
manifest={str(p.relative_to(dest)):{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(dest.rglob('*')) if p.is_file()}
(dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Comparison report and evidence saved:',dest,flush=True)
