from pathlib import Path
import collections,csv,gzip,hashlib,json,shutil
repo=Path('/tmp/recap_limit_tape_r4_07dfb63');e=repo/'docs/limitup/data_audit/limit_tape_r4_001_20261115'
base=Path('/workspace/public/paper3/limitup_pilot');out=base/'tick_tape_validation_004_r4_001'
s=json.loads((out/'audit_summary.json').read_text());assert s['passed'], 'STOP: mismatch must be investigated'
j=json.loads((out/'checks.json').read_text());ex=json.loads((out/'execution.json').read_text())
with (out/'fills.csv').open() as f:rows=list(csv.DictReader(f))
by_kind=collections.Counter((r['latency_ms'],r['fill_kind']) for r in rows)
for name in ['checks.json','execution.json','terminal.log','known_answer_tests.log','audit_summary.json','changed_rows.csv']:shutil.copy2(out/name,e/name)
shutil.copy2('/tmp/run_limit_tape_r4_001.py',e/'run_limit_tape_r4_001.py')
shutil.copy2('/tmp/limit_tape_r4_001_audit.log',e/'audit.log')
external={'r4_fills':{'path':str(out/'fills.csv'),'bytes':(out/'fills.csv').stat().st_size,'sha256':hashlib.sha256((out/'fills.csv').read_bytes()).hexdigest()},'r3_directory':str(base/'tick_tape_validation_004'),'cpp_reused_results':str(base/'tick_tape_injection_004_001/injection_results_200.csv'),'scope':'2023 only; no C++ or model execution'}
(e/'external_artifacts.json').write_text(json.dumps(external,indent=2)+'\n')
table='\n'.join('| %s | %s | %s | %s | %.4f%% | %.4f%% | %.4f%% |' % (k,by_kind[(k,'undetermined')],by_kind[(k,'undetermined_after_queue_empty')],v['undetermined'],100*v['undetermined']/v['n'],100*v['lower'],100*v['upper']) for k,v in j['fill_rate_by_latency'].items())
report=repo/'docs/limitup/LIMIT_TAPE_R4_001_RESULTS_20261115.md'
text="""# tick_tape_004：默认 r4 首次真实数据运行

2026-11-15。**结果与机械预览逐项一致，未发现需要停下来调查的差异。** 全集结构失败 11，冻结保留子集失败 0；未定总计 102 行。50 ms 的成交率包络为 **70.2560%—70.8655%**。

## 运行版本与范围

使用正式提交 `07dfb63979c6c35355df6c59d4482953abbb86bf` 的独立干净检出；原工作区尚未提交的三个文件未动。输入仍为 `tick_tape_004`，仅 2023 年 6,059 个股票日；冻结隔离名单 172 条，保留 5,887 条。

6,059 个 day 摘要哈希与 r3 归档完全相同，QC 与修簿条件得到的隔离键集合与名单完全一致。已知答案测试返回 0：`limit_tape: fill rules and checks OK`。运行未传 `--rules`、延迟或其他默认值覆盖参数，使用默认 r4：

```bash
/root/mambaforge/envs/mamba_qlib_26/bin/python \
  /tmp/recap_limit_tape_r4_07dfb63/experiments/limitup_tick/limit_tape.py \
  --root /workspace/public/paper3/limitup_pilot/tick_tape_004 \
  --out /workspace/public/paper3/limitup_pilot/tick_tape_validation_004_r4_001 \
  --exclude /tmp/recap_limit_tape_r4_07dfb63/docs/limitup/data_audit/limit_tape_003_review_20261114/excluded_stock_days.csv
```

耗时 ELAPSED 秒，退出码 0。标准输出和错误写入日志；结果写本 Markdown。原带子、r3 输出与判定源码未改，r3 的 checks/fills 运行前后哈希相同。没有重跑 C++，没有模型拟合、决策层实验、其他年份导出或代理调用。

## 四档结果

每档均为 4,922 个股票日；全部共 19,688 行。上下界以该档全部 4,922 行为分母。

| 延迟 ms | 到所时未定 | 队列清空后未定 | 未定合计 | 未定占比 | 成交率下界 | 成交率上界 |
|---|---:|---:|---:|---:|---:|---:|
TABLE

各档均未超过既定 1% 门槛，没有触发额外订单注入要求。两类未定分别为 80 行和 22 行；`behind_filled` 仍为 13,806 行，确定未满手成交的空类别仍为 5,780 行。没有 board_opened 或 emptied_without_ask 类别，也没有 call_below_limit 输出。

全集 11 个失败的股票日和问题列表与 r3 完全一致，均在冻结隔离名单内；隔离股票日没有成交输出。原始全集失败数仍保留为 11，不改写为 0。

## 与 r3 和机械预览的逐行对账

- 19,688 个 `(trade_date, ts_code, latency_ms)` 键完全一致，没有重复、增删或样本替换。
- **19,666 行完全不变；恰好 22 行改变。** 改变的列只有 filled 和 fill_kind：`0 / emptied_without_ask` → `-1 / undetermined_after_queue_empty`。
- 到所时间、前方量、关系、fill_time 等其余字段不变；全部原确定成交及其时间不变。
- 每档未定数量、分母和上下界均与此前机械预览一致；下界不变，上界只按新增未定扩大。
- 复用此前已经交付的独立 C++ 结果，与新 r4 输出核对：200 条满手成交/未成交、到所时间和前方量仍一致，144 条首笔成交时间仍一致。复用文件的哈希与上次归档相同，**没有再次启动 C++**。

[22 条改变记录](data_audit/limit_tape_r4_001_20261115/changed_rows.csv)；[完整审计摘要](data_audit/limit_tape_r4_001_20261115/audit_summary.json)。本次没有额外执行 `--rules r3` 的全年重跑；r3 兼容分支经过本提交的已知答案测试，真实对照用保留的原 r3 文件。

## 验证结论的边界

本次完成了 2023 年 r4 的真实带子运行及与预览的核对，不能把成交率解释为收益或选择价值。排队主路径在固定 200 条样本上经独立撮合实现核对；其他分支的覆盖范围沿用此前报告。

两类未定目前都进入上下界，但不宜笼统写成“所有未验证分支均已按未定处理”：代码仍保留集合竞价 X 的 call_below_limit 推断，只是本次真实输出为 0；部分成交也没有在 200 条中覆盖。论文应明确列出哪些情况进入未定、哪些分支仍未验证。

下一步等待决策层登记稿冻结后，才连接成交表与 2023 年收益/模型分数。未定行全成交、全未成交可作为两种共同敏感性情景；**成交率的上下界不自动成为收益或选择价值的严格上下界**，因为单笔收益和模型差异的系数可正可负。登记稿应区分情景分析和严格边界，且各模型必须共用相同成交情景。

其余年份暂不导出。未来导出之前还须将 C++ 已归档的未提交变更整理成可引用的冻结版本。合同 v2 三个重跑和深市主板子集本次未运行，其已有待完成状态不因本报告关闭。

## 原始终端摘要与证据

```json
SUMMARY
```

- 本机稳定目录：`/workspace/public/paper3/limitup_pilot/tick_tape_validation_004_r4_001/`，含 REPORT.md、fills.csv、checks.json、执行记录及测试/终端日志。
- [运行记录及源码/隔离名单哈希](data_audit/limit_tape_r4_001_20261115/execution.json)、[终端原文](data_audit/limit_tape_r4_001_20261115/terminal.log)、[测试日志](data_audit/limit_tape_r4_001_20261115/known_answer_tests.log)。
- [外置 fills.csv 哈希](data_audit/limit_tape_r4_001_20261115/external_artifacts.json)、[对账脚本](data_audit/limit_tape_r4_001_20261115/audit_r4.py)、[归档校验和](data_audit/limit_tape_r4_001_20261115/SHA256SUMS.json)。
"""
text=text.replace('ELAPSED','%.3f'%ex['elapsed_seconds']).replace('TABLE',table).replace('SUMMARY',json.dumps({k:v for k,v in j.items() if k!='problems'},indent=1))
report.write_text(text)
readme=repo/'docs/limitup/README.md';readme.write_text(readme.read_text()+'- [tick_tape_004：默认 r4 真实结果与机械预览核对](LIMIT_TAPE_R4_001_RESULTS_20261115.md)\n')
manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(e.iterdir()) if p.is_file() and p.name!='SHA256SUMS.json'}
(e/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2)+'\n')
shutil.copytree(e,out/'evidence')
(out/'REPORT.md').write_text(text.replace('](data_audit/limit_tape_r4_001_20261115/','](evidence/'))
print('R4 report generated:',out/'REPORT.md')
