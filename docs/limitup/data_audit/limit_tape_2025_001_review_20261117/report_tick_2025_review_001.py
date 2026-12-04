from pathlib import Path
import gzip,hashlib,json,shutil
import pandas as pd
BASE=Path('/workspace/public/paper3/limitup_pilot'); ROOT=BASE/'tick_tape_2025_001'; OUT=BASE/'tick_tape_2025_001_review_001b'
REPO=Path('/tmp/recap_freeze_events_21f359a')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda n:json.loads((OUT/n).read_text())
pre=read('preflight.json'); a=read('audit_summary.json'); m=read('metadata_audit.json'); e=read('execution.json'); f=read('source_footer_audit.json')
assert a['mechanical_passed'] and not m['issues'] and all(f['checks'].values())
assert a['source_duplicate_metadata_complete']
assert all(e[k] for k in ['sources_unchanged','metadata_unchanged','tape_file_stats_unchanged','delivered_validation_unchanged'])
attr=pd.read_csv(OUT/'attrition_by_date.csv',dtype={'trade_date':str})
attrrows='\n'.join(f"| {r.trade_date} | {r.requested} | {r.source_unusable} | {r.produced} | {r.excluded} | {r.eligible} |" for r in attr.itertuples() if r.source_unusable or r.excluded)
rates='\n'.join(f"| {ms} | {v['n']:,} | {v['filled']:,} | {v['unfilled']:,} | {v['undetermined']} | {v['undetermined_rate']:.4%} | {v['lower']:.4%} | {v['upper']:.4%} |" for ms,v in a['fill_rates'].items())
final={'accepted_r4_delivery':True,'independent_validation_byte_identical':True,'eligible_failures':a['failed_checks_eligible'],'requested':pre['requested'],'produced':pre['produced'],'source_unusable':pre['source_unusable'],'excluded':pre['excluded'],'eligible':pre['eligible'],'source_footer_audit_pass':True,'metadata_complete':True,'source_truncated_stock_days_already_isolated':68,'cpp_executed':False,'models_fitted':False,'market_data_2026_read':False,'original_files_modified':False,'fresh_output_after_preflight_path_error':True}
(OUT/'final_review.json').write_text(json.dumps(final,indent=2,ensure_ascii=False)+'\n')
report=f"""# 2025 年涨停队列带交付独立复核

结论：冻结 r4 校验器独立重跑通过，保留集校验失败为 0；checks.json 和 fills.csv 与交付版本逐字节一致。2024 年已完成独立复核，2025 年带子交付也可收口，不需要重跑 C++。

本次仅进行 Python 校验、元数据核对和 2025 年源文件 footer 审计，未运行 C++、决策实验、模型拟合或付费闭环。所有结果写新目录，交付文件未改动。

## 数量与损耗

| 项目 | 2023 | 2024 | 2025 |
| --- | ---: | ---: | ---: |
| 请求股票日 | 6,059 | 12,102 | 9,889 |
| 产出股票日 | 6,059 | 11,322 | 9,843 |
| 源不可用、未产出 | 0 | 780 | 46 |
| 产出后隔离 | 172 | 903 | 644 |
| 保留股票日 | 5,887 | 10,419 | 9,199 |
| 总体未保留 / 请求 | {172/6059:.4%} | {1683/12102:.4%} | {pre['total_attrition_requested']:.4%} |

请求和产出逐笔匹配，9,843 个股票日均有一对带子与摘要；缺失的 46 个全部来自 2025-03-07，与 manifest 一致，无其他缺失。qc=bad 为 643 个；另有 1 个 qc=ok 股票日因前瞻修簿而隔离，合计 644。隔离名单精确符合既有 `qc != ok OR ghost_dropped_orders > 0 OR ghost_new_dropped > 0`，没有因本次复核改动名单。

| 日期 | 请求 | 源不可用未产出 | 产出 | 产出后隔离 | 保留 |
| --- | ---: | ---: | ---: | ---: | ---: |
{attrrows}

2025 年总损耗为 690/9,889 = {690/9889:.4%}，隔离分布在 20 个有产出的交易日。论文须并列报告三年的损耗和按日分布，适用范围仍是可完整重建的子集；不能假设缺失随机。

## 独立 r4 重跑

- 校验源提交 `{e['source_commit']}`；limit_tape.py SHA256：`d79b841c0b097daf501aecb5ece86a7f4a3e63e97bda87b276d45a39587d3693`。
- 已知答案测试通过；只传 --root、--out、--exclude，沿用默认 r4、100 股及 10/50/200/1000 ms。
- 耗时 {e['seconds']:.3f} 秒。全集失败 {a['failed_checks_raw']}，保留集失败 {a['failed_checks_eligible']}。
- checks.json SHA256：`{a['output_sha256']['checks.json']}`。
- fills.csv SHA256：`{a['output_sha256']['fills.csv']}`。
- 两份输出与交付文件逐字节一致；全部 {pre['input_files']:,} 个 day/tape 文件前后 SHA256 一致，合计 {pre['input_bytes']:,} 字节。输入元数据、冻结校验器与原校验输出均未变化。
- 保留集中 {a['qualifying_stock_days']:,} 个股票日满足非开盘即涨停且有连续竞价首封，生成 {a['fills_rows']:,} 行成交结果；键、延迟和成交状态均已核对。
- 保留集非缺失样本的 ±1 秒买卖一对账率均值 {a['qc_ok_mean_snap_match_tol1s']:.4%}，涨停价队列均值 {a['qc_ok_mean_limit_queue_match_tol1s']:.6%}。

## 成交率诊断

| 延迟 ms | 订单数 | 确定成交 | 确定未成交 | 未定 | 未定比例 | 成交率下界 | 成交率上界 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{rates}

50 ms 各状态明细：`{a['fill_rates']['50']['kind']}`。所有延迟未定占比均低于 1%，按已有规则无需因此追加订单注入。上下界只针对成交率。

诊断股票日的 reason 分布：`{a['eligible_diagnostic_by_reason']}`。这仍是带子诊断集合，尚未与决策层模型事件匹配，不能由成交率判定选择价值；本次未运行 2024 或 2025 决策实验。

## 源数据与元数据完整性

独立读取 243 个 2025 年日期的 Parquet footer，重新取得逐笔成交、逐笔委托、行情的全文件最大时间，截断集合及时间值与 manifest 完全一致。2025-03-07 成交编号的 NULL 计数等于总行数，确认 46 个请求未产出的原因。仅读 footer，没有读取原始逐笔行。

- 2025-08-27：成交截至 14:56:59.990，没有收盘集合竞价成交；委托至 14:59:59.990，快照至 15:00。
- 2025-09-30：成交截至 13:29:03.810，委托至 13:29:53.140，快照至 13:30。
- 这两个日期的 35 + 33 = 68 个产出股票日已全部标为 `day_truncated` 并进入既有隔离名单；本次没有补充剔除。

截断检查来自 C++ 仓库已有提交 `{f['cpp_commit']}` 的导出器，属于源完整性检查，不能靠快照对账率替代。记录其事后增加的来源，未将其称为最初冻结协议中的检查。该检查的输入是全日文件级最大时间，不能证明每只保留股票的所有逐笔均完整。

全部 9,843 个单日摘要与 days_2025.csv 的原摘要字段一致，请求中的价格和 reason 一致，QC 原因与已提交导出器实现一致。四项 src_dup_* 计数均有值，不存在 2024 年那种续跑丢失计数的缺口。冲突重复涉及 {len(m['source_duplicate_conflict_stock_days'])} 个股票日，已在 qc=bad 内；未独立重算全年原始去重，因此计数一致性核对不等于重新去重验证。

两个 qc=ok 的 record 股票日没有连续竞价首封；稀疏带子上未发现满足首封条件的行，详情保存在 metadata_audit.json。此处只验证现有首封定义，不推断未记录时刻的完整盘口。

## 可复现范围与运行记录

当前观察到的 C++ 仓库提交为 `{f['cpp_commit']}`；未运行其二进制。manifest 的 ran=46、elapsed_s=1.7 是最后一轮续跑信息，不能当作全年运行耗时或所有文件的二进制出处。原有 200 条独立撮合验证的覆盖范围不变，本次未扩展特殊分支验证。

首轮预检由复核脚本机械替换年份误改请求目录，报 FileNotFoundError，在任何 r4 校验及成交结果生成前退出。原失败目录和日志保留；修正审计输入路径后使用全新 review_001b。冻结校验器、标签及判定规则均未改。补充元数据审计识别交付已采用的 day_truncated 原因，不改原名单。

- 本容器输出：`{OUT}`。
- 用户容器：`/data/paper3/limitup_pilot/tick_tape_2025_001_review_001b/`；挂载 /paper3 时去掉 /data。
- REPORT.md、final_review.json：结论；TERMINAL.md：校验终端全文；validation/：重算结果。
- attrition_by_date.csv：逐日损耗；source_footer_audit.json：源时间覆盖和空序号证据；input_tapes_sha256.json.gz：逐文件哈希。

2024 与 2025 带子交付均已独立复核通过。后续决策实验沿用登记稿，闭环阶段 B 仍须先冻结规模；本报告不启动它们。
"""
(OUT/'REPORT.md').write_text(report)
(REPO/'docs/limitup/LIMIT_TAPE_2025_001_REVIEW_20261117.md').write_text(report)
dest=REPO/'docs/limitup/data_audit/limit_tape_2025_001_review_20261117';dest.mkdir(exist_ok=False)
for p in sorted(OUT.iterdir()):
 if p.is_file():shutil.copy2(p,dest/p.name)
vd=dest/'validation';vd.mkdir()
shutil.copy2(OUT/'validation/checks.json',vd/'checks.json')
(vd/'fills.csv.gz').write_bytes(gzip.compress((OUT/'validation/fills.csv').read_bytes(),mtime=0))
for n in ['days_2025.csv','excluded_stock_days_2025.csv']:(dest/(n+'.gz')).write_bytes(gzip.compress((ROOT/n).read_bytes(),mtime=0))
shutil.copy2(ROOT/'manifest_2025.json',dest/'manifest_2025.json')
for n in ['preflight_tick_2025_review_001.py','run_tick_2025_review_001.py','audit_tick_2025_metadata_001.py','audit_tick_2025_results_001.py','audit_tick_2025_source_001.py','report_tick_2025_review_001.py','review_tick_2025_001.py']:shutil.copy2(Path('/tmp')/n,dest/n)
for n in ['tick_tape_2025_review_driver_001.md','tick_tape_2025_review_driver_001b.md']:shutil.copy2(BASE/n,dest/n)
(dest/'README.md').write_text('# 2025 年队列带复核证据\n\n报告见 ../../LIMIT_TAPE_2025_001_REVIEW_20261117.md。原始行情和带子未入 Git，路径与哈希随报告保留。首次预检路径错误及新目录重跑均记录在日志中。\n')
manifest={str(p.relative_to(dest)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(dest.rglob('*')) if p.is_file()}
(dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Report and evidence written.')
