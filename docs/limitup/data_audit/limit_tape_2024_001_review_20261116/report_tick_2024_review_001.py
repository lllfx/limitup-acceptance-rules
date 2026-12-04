from pathlib import Path
import gzip,hashlib,json,shutil,subprocess
import pandas as pd

BASE=Path('/workspace/public/paper3/limitup_pilot');ROOT=BASE/'tick_tape_2024_001';OUT=BASE/'tick_tape_2024_001_review_001'
REPO=Path('/tmp/recap_freeze_events_21f359a')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pre=json.loads((OUT/'preflight.json').read_text());audit=json.loads((OUT/'audit_summary.json').read_text())
meta=json.loads((OUT/'metadata_audit.json').read_text());rec=json.loads((OUT/'raw_recovery.json').read_text());execution=json.loads((OUT/'execution.json').read_text())
old=pd.read_csv(ROOT/'days_2024.csv',dtype=str,keep_default_na=False)
new=pd.read_csv(OUT/'days_2024_reconciled.csv',dtype=str,keep_default_na=False)
diff=old.ne(new)
changed_columns=diff.columns[diff.any()].tolist()
expected_cols=['src_dup_order_exact','src_dup_order_conflict','src_dup_deal_exact','src_dup_deal_conflict']
assert set(changed_columns)==set(expected_cols)
assert int(diff.any(axis=1).sum())==243 and int(diff.sum().sum())==972
assert old[['trade_date','ts_code','qc','qc_reasons']].equals(new[['trade_date','ts_code','qc','qc_reasons']])
ex=pd.read_csv(ROOT/'excluded_stock_days_2024.csv',dtype=str)
old_keys=set(zip(ex.trade_date,ex.ts_code))
mask=(new.qc!='ok')|(new.ghost_dropped_orders.astype(int)>0)|(new.ghost_new_dropped.astype(int)>0)|new[['src_dup_order_conflict','src_dup_deal_conflict']].astype(int).gt(0).any(axis=1)
assert set(zip(new.loc[mask,'trade_date'],new.loc[mask,'ts_code']))==old_keys
footer=json.loads((OUT/'source_unusable_footer_audit.json').read_text())
final={'accepted_r4_reproduction':audit['mechanical_passed'],'metadata_recovered':True,
       'all_243_gaps_closed':rec['missing_counters_recovered']==243,'691_existing_counters_match':rec['existing_691_recount_matches'],
       'recovered_conflicts':rec['recovered_missing_conflict_stock_days'],'original_isolation_keys_unchanged':True,
       'source_unusable_footer_checks_all_pass':all(r['all_null'] for r in footer),
       'metadata_changed_rows_in_separate_copy':243,'metadata_changed_cells':972,'metadata_changed_columns':changed_columns,
       'raw_tick_columns_read_dates':['20241008'],'raw_footer_read_dates':[r['trade_date'] for r in footer],
       'cpp_executed':False,'models_fitted':False,'market_data_2026_read':False,
       'original_files_modified':False,'reconciled_days_sha256':sha(OUT/'days_2024_reconciled.csv'),
       'review_status':'r4 delivery validated; resume-lost counters recovered separately; no C++ rerun needed'}
(OUT/'final_review.json').write_text(json.dumps(final,indent=2,ensure_ascii=False)+'\n')
rates='\n'.join(f"| {ms} | {r['n']:,} | {r['filled']:,} | {r['unfilled']:,} | {r['undetermined']} | {r['undetermined_rate']:.4%} | {r['lower']:.4%} | {r['upper']:.4%} |" for ms,r in audit['fill_rates'].items())
attr=pd.read_csv(OUT/'attrition_by_date.csv',dtype={'trade_date':str})
attrition='\n'.join(f"| {r.trade_date} | {r.requested} | {r.source_unusable} | {r.produced} | {r.excluded} | {r.eligible} |" for r in attr.itertuples() if r.source_unusable or r.excluded)
noseal='\n'.join(f"| {r['trade_date']} | {r['ts_code']} | {r['continuous_rows']} | {r['min_ask_qty_on_continuous_tape_rows'] if r['min_ask_qty_on_continuous_tape_rows'] is not None else '无连续竞价带子行'} |" for r in meta['no_continuous_seal_record_days'])
report=f'''# 2024 年涨停队列带交付独立复核

结论：冻结 r4 校验器独立重跑通过，保留集失败数为 0；checks.json 和 fills.csv 与交付版本逐字节一致。续跑丢失的 243 份源去重计数已从原始 Parquet 恢复，隔离名单不变。2024 带子这一步可收口，不需要重跑 C++。

未启动决策层、模型拟合、闭环阶段 B 或 C++ 程序。原交付目录及校验文件未修改，补齐的元数据另存一份。

## 数量与隔离口径

| 项目 | 2023 | 2024 |
| --- | ---: | ---: |
| 请求股票日 | 6,059 | 12,102 |
| 产出股票日 | 6,059 | 11,322 |
| 源序号不可用、未产出 | 0 | 780 |
| 产出后按原规则隔离 | 172 | 903 |
| 保留股票日 | 5,887 | 10,419 |
| 总体未保留 / 请求 | {172/6059:.4%} | {pre['total_attrition_requested']:.4%} |
| 产出后隔离 / 产出 | {172/6059:.4%} | {pre['isolation_rate_produced']:.4%} |

12,102 个请求均逐笔对齐：780 个未产出正好来自 manifest 的 6 个源数据不可用日，其他请求全部有成对 day/tape 文件。903 个隔离精确符合既定规则 `qc != ok OR ghost_dropped_orders > 0 OR ghost_new_dropped > 0`；本年 qc=ok 10,419、bad 903，没有仅因前瞻修簿而新增的 qc=ok 隔离。

| 日期 | 请求 | 源不可用未产出 | 产出 | 产出后隔离 | 保留 |
| --- | ---: | ---: | ---: | ---: | ---: |
{attrition}

本年剔除合计 1,683/12,102 = 13.9068%，明显高于 2023 年。尤其 2024-10-08 隔离 661/934 = {661/934:.4%}，涉及集中放量行情。论文应明确适用范围是可完整重建的子集，不能将这些天的缺失当作随机抽样；不得把 780 个未产出混入“903 个产出后隔离”这一分母。

## 独立 r4 运行

- 校验源提交 `{execution['source_commit']}`；limit_tape.py SHA256 `d79b841c0b097daf501aecb5ece86a7f4a3e63e97bda87b276d45a39587d3693`。
- 使用原默认 r4、100 股、10/50/200/1000 ms；只传 --root、--out、--exclude。已知答案测试通过。
- 耗时 {execution['seconds']:.3f} 秒；11,322 个股票日均经过检查，原始失败 643，保留集失败 0。
- 重新生成的 checks.json SHA256：`{audit['output_sha256']['checks.json']}`。
- 重新生成的 fills.csv SHA256：`{audit['output_sha256']['fills.csv']}`。
- 全部 22,644 个 day/tape 文件在前后分别计算 SHA256，未变化；合计 {pre['input_bytes']:,} 字节。原交付元数据、原校验输出、校验器源文件也均未变化。
- 10,419 个保留股票日中，8,063 个满足非开盘即涨停且有连续竞价首封，生成 32,252 行成交结果。股票日键、四档延迟、排除名单、成交状态取值均核对通过。
- 保留集非缺失样本的 ±1 秒买卖一对账率均值为 {audit['qc_ok_mean_snap_match_tol1s']:.4%}，涨停价队列对账率均值为 {audit['qc_ok_mean_limit_queue_match_tol1s']:.6%}；与交付报告的四舍五入数字一致。

## 成交率诊断

| 延迟 ms | 订单数 | 确定成交 | 确定未成交 | 未定 | 未定比例 | 成交率下界 | 成交率上界 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{rates}

50 ms 为 5,879 确定成交、2,147 未成交、37 未定；未定分为到所时队列已空 28、取得满手证据前队列清空 9。四档未定占比均低于 1%，按现规则无需为此追加逐笔注入。此处上下界只针对成交率。

这 8,063 个股票日包括 record_U 5,630、record_Z 2,421、price_only 12。它是带子质量和成交模拟的诊断集合，尚不是决策层模型匹配后的正式统计样本，也不能据此判定打板选择价值。

## 续跑的 243 份元数据缺口及恢复

初审发现：2024-10-08 的 `_convert_stats.json` 只保留续跑的 691 个代码。之前已完成的 243 个股票日，汇总表四项 src_dup_* 为空，其中 qc=ok 170、bad 73。空值不能当作 0，也不能据此确认“无冲突重复”。

定位到导出器续跑行为：process_day 以本次待跑股票生成统计后直接覆盖当日 `_convert_stats.json`，而汇总阶段又遍历全部既有 day.csv，导致续跑前那些代码的统计丢失。

本次只读 2024-10-08 的原始委托/成交 Parquet，按 e5f6192 导出器原有过滤条件和原 `_dedupe` 函数重算全部 934 只股票，未调用 convert_day、未生成 bin、未运行 C++。两份原始 Parquet 的前后哈希一致，记录见 raw_recovery.json。

- 既有 691 个代码的四项去重计数及委托/成交数、跳过数逐项一致。
- 全部 934 个代码：完全重复和冲突重复计数均为 0；缺失的 243 份计数因此有原始数据证据支持为 0。
- 补齐后按原规则重算，仍是同一 903 个隔离键，没有新增或移除股票日；原成交结果仍适用。
- 补齐版本 `days_2024_reconciled.csv`：只改变这 243 行的 4 个空计数，共 972 个单元格；原 qc/qc_reasons、价格、首封、特征和其他数值全部不变。原交付文件未动。
- 补齐版本 SHA256：`{final['reconciled_days_sha256']}`。

后续续跑应合并旧、新转换统计，或在跳过既有带子时保留对应旧统计；不能再次用待跑代码的统计覆盖全日索引。源代码优化本身不因此需要重新导出 2024 带子。

## 源数据与未封板情况

独立读取 6 个坏日期的 Parquet footer：成交编号均为整列 NULL，且日期集合与仓库既有坏日期清单中的 2024 子集一致。原始 780 个请求缺失的归因因此得到独立核对。

独立读取 2024-10-08 原始成交：934 只请求股票中，657 只没有 09:25:00–09:25:59 内正数量、成交代码 0 的成交记录，与交付描述一致。其余三个日期的具体委托缺失秒段没有逐笔重新定位，不应将此报告当作这些秒段的独立验证。

10 个 qc=ok 的 record 日，带子中均无满足 r3 连续竞价首封条件的行，收盘价均等于涨停价。描述需修正：其中一个没有连续竞价带子行，其他九个在带子行上的卖一量最小值为 8,454 股，而不是都至少 17.6 万股；不能由稀疏队列带证明所有时刻的完整卖方状态。这不改变它们不生成首封订单的处理。

| 日期 | 股票 | 连续竞价带子行数 | 带子行最小卖一量（股） |
| --- | --- | ---: | ---: |
{noseal}

## C++ 版本与复核范围

观察到 C++ 仓库提交 `{pre['cpp_current_commit']}`，已提交三项改动；保存相对 c640b14 的差异及当前二进制哈希，未启动二进制。交付是中断、改码后续跑所得，manifest 的 ran=1,471、elapsed_s=120.0 是最后一次续跑信息，不能当作全年全量执行时间或逐文件二进制出处；全年约 5 分钟沿用交付者的运行说明。

“2023 年 149 个股票日逐字节一致”目前只有交付者描述与提交说明，本复核没有独立重放该测试，不能把它写成复核方完成的验证。现有 200 条订单注入验证的覆盖范围保持原说明，没有新增交叉验证。

## 输出位置

- 本容器：`{OUT}`；用户容器：`/data/paper3/limitup_pilot/tick_tape_2024_001_review_001`（挂载 /paper3 时去掉 /data）。
- 完整结果：REPORT.md、final_review.json；重算成交与校验：validation/fills.csv、validation/checks.json。
- 补齐元数据：days_2024_reconciled.csv、recovered_source_duplicate_counters_243.csv；缺失前清单也予保留。
- 按日损耗：attrition_by_date.csv；逐笔去向：source_unusable_stock_days.csv；源空值证据：source_unusable_footer_audit.json。
- 完整终端：TERMINAL.md；运行计划、源文件/输入/输出哈希和审计脚本随证据归档。

此报告完成的是 2024 年带子交付复核；没有改动登记的决策层验收门槛，也没有给 2024 年打板决策作结论。
'''
(OUT/'REPORT.md').write_text(report)
(REPO/'docs/limitup/LIMIT_TAPE_2024_001_REVIEW_20261116.md').write_text(report)
dest=REPO/'docs/limitup/data_audit/limit_tape_2024_001_review_20261116';dest.mkdir()
for p in sorted(OUT.iterdir()):
    if p.is_file() and p.name not in ['days_2024_reconciled.csv','cpp_export_changes_e5f6192.patch']:shutil.copy2(p,dest/p.name)
(dest/'cpp_export_changes_e5f6192.patch.gz').write_bytes(gzip.compress((OUT/'cpp_export_changes_e5f6192.patch').read_bytes(),mtime=0))
(dest/'days_2024_reconciled.csv.gz').write_bytes(gzip.compress((OUT/'days_2024_reconciled.csv').read_bytes(),mtime=0))
for name in ['days_2024.csv','manifest_2024.json','excluded_stock_days_2024.csv']:
    if name.endswith('.csv'):(dest/(name+'.gz')).write_bytes(gzip.compress((ROOT/name).read_bytes(),mtime=0))
    else:shutil.copy2(ROOT/name,dest/name)
vd=dest/'validation';vd.mkdir()
shutil.copy2(OUT/'validation/checks.json',vd/'checks.json')
(vd/'fills.csv.gz').write_bytes(gzip.compress((OUT/'validation/fills.csv').read_bytes(),mtime=0))
for name in ['preflight_tick_2024_review_001.py','run_tick_2024_review_001.py','audit_tick_2024_metadata_001.py','audit_tick_2024_results_001.py','recover_tick_20241008_duplicates_001.py','report_tick_2024_review_001.py']:
    shutil.copy2(Path('/tmp')/name,dest/name)
(dest/'README.md').write_text('# 2024 队列带独立复核证据\n\n报告见 ../../LIMIT_TAPE_2024_001_REVIEW_20261116.md。完整带子及原始逐笔留在共享磁盘，没有提交 Git。原始 CSV 用 gzip 保持原字节，补齐版本另存，不覆盖交付。\n\n补充结果审计第一次因字符串 nan 的数值解析失败；仅将诊断均值读取改为 errors=coerce 后重跑补充审计。冻结 r4 校验器及其成功输出没有改动或重跑。\n')
manifest={str(p.relative_to(dest)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(dest.rglob('*')) if p.is_file()}
(dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('2024 review report and evidence written:',dest,flush=True)
