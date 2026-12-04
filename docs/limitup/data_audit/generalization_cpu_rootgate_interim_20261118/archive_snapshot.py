import argparse,datetime,hashlib,json,shutil,statistics,sys
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--experiment',required=True);ap.add_argument('--source',required=True);ap.add_argument('--runtime',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
r=Path(a.experiment);src=Path(a.source);dest=Path(a.output)
sys.path.insert(0,str(src/'experiments/limitup_loop'))
import root_gate
settings=['hold_logit','seal_hgb','hold_mlp','hold_lgbm_cpu']
# Verify authoritative receipts before reading any eligible result.
root_gate.verify_ledger_paths([str(p) for s in settings for p in (r/s).glob('loop_*_random_*/ledger.jsonl')])
if dest.exists():raise SystemExit('Refuse to overwrite snapshot')
dest.mkdir(parents=True)
def write(path,value):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def copy(p,q):
 q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
rows=[]
for s in settings:
 for root in ['R1','R2']:
  runs=[]
  for f in sorted((r/s).glob('loop_'+root+'_random_*/summary.json')):
   data=json.loads(f.read_text());runs.append(data)
   for name in ['summary.json','ledger.jsonl']:
    copy(f.parent/name,dest/'completed_runs'/s/f.parent.name/name)
  receipt=r/s/('root_gate_'+root+'.json');copy(receipt,dest/'root_gates'/s/receipt.name)
  row={'setting':s,'root':root,'completed_runs':len(runs),'planned_runs':10,'rules':{}}
  for rule in ['F','ttest','naive','sign']:
   values=[q['deployed'][rule]['promo_gain_over_root'] for q in runs]
   moved=[q['deployed'][rule]['promo_gain_over_root'] for q in runs if q['deployed'][rule]['features']]
   row['rules'][rule]={'runs_moved':len(moved),'mean_promo_gain_all_completed':statistics.mean(values) if values else None,'promo_gain_range_moved':[min(moved),max(moved)] if moved else None,'per_proposal':{'valid':0,'accepted':0}}
  for f in sorted((dest/'completed_runs'/s).glob('loop_'+root+'_random_*/ledger.jsonl')):
   for line in f.read_text().splitlines():
    rec=json.loads(line)
    if rec['type']=='proposal' and rec.get('accept'):
     for rule,accepted in rec['accept'].items():
      row['rules'][rule]['per_proposal']['valid']+=1
      row['rules'][rule]['per_proposal']['accepted']+=int(accepted)
  rows.append(row)
for name in ['root_gates_status.json','root_gate_migration.json','root_gate_replay_checks.json','gated_random_controller.json','gated_progress.json']:
 copy(r/name,dest/'execution'/name)
copy(r/'hold_lgbm/VOIDED.json',dest/'execution/CUDA_G3_VOIDED.json')
for p in sorted(r.glob('gate_*.json')):copy(p,dest/'root_gates'/p.name)
for name in ['migrate_root_gate_controller.py','run_root_gates.py','run_gated_random.py']:
 copy(Path(a.runtime)/name,dest/'runtime_scripts'/name)
copy(Path(__file__),dest/'archive_snapshot.py')
at=datetime.datetime.now(datetime.timezone.utc).isoformat()
total=sum(row['completed_runs'] for row in rows)
meta={'snapshot_utc':at,'status':'INTERIM_NOT_FINAL_AUDIT','source_commit':'c9ea23e','gate_receipts_verified':True,'random_completed':total,'random_planned':80,'llm_status':'paused at original first-call validity gate; no new LLM calls','voided':'All hold_lgbm CUDA G3 outputs excluded; originals preserved','definitions':{'F':'registered main rule','gain':'reduction in event log loss on promotion years 2024-2025; positive is better','mean':'mean over all completed runs, including zero for heads that did not move','denominator':'completed runs only; incomplete ledgers excluded'},'rows':rows}
write(dest/'interim_results.json',meta)
lines=['# 泛化实验中间结果：CPU LightGBM 与根模型门槛','',f'快照时间：{at}。代码版本：`c9ea23e`。','',f'**未完成、未做最终审计。随机提议者完成 {total}/80 次；本归档不包含未完成运行的结果。** 各设置最终计划均为 R1、R2 各 10 次，每次 6 轮 × 8 个提议。','', '语言模型队列仍停在首次调用有效率门槛，未恢复调用。这份表只描述随机提议者，不能用于比较语言模型和随机搜索。R1 以 Alpha158 为起点，R2 以完整人工特征为起点。','', '## 已完成运行的部署头前移次数','', '| 设置 | 起点 | 完成/计划 | 主规则 F | t 检验 | 朴素规则 | 符号检验 |','|---|---|---:|---:|---:|---:|---:|']
for row in rows:
 d=row['rules'];n=row['completed_runs'];lines.append(f"| {row['setting']} | {row['root']} | {n}/10 | {d['F']['runs_moved']}/{n} | {d['ttest']['runs_moved']}/{n} | {d['naive']['runs_moved']}/{n} | {d['sign']['runs_moved']}/{n} |")
lines+=['','## 晋级窗增益','', '以下是 2024–2025 晋级窗事件 log loss 的降低量，正数表示更好；均值对所有已完成运行计算，未前移的运行记 0。晋级窗已参与验收，因此这些数字不是新的独立验证。','', '| 设置 | 起点 | 主规则平均增益 | t 检验平均增益 | 朴素规则平均增益 |','|---|---|---:|---:|---:|']
for row in rows:
 d=row['rules'];lines.append(f"| {row['setting']} | {row['root']} | {d['F']['mean_promo_gain_all_completed']:+.6f} | {d['ttest']['mean_promo_gain_all_completed']:+.6f} | {d['naive']['mean_promo_gain_all_completed']:+.6f} |")
lines+=['','## 质量门槛与执行方式','', '- 四个设置 × 两个起点的八份真实根模型门槛全部通过，根模型重新拟合的逐事件损失最大差均为 0。原定四项阈值未修改；完整数值见 `root_gates/`。本次归档前重新验证了真实门槛回执与冻结表、模型配置和根缓存哈希的绑定。','- CPU LightGBM 使用实验环境原有 LightGBM 4.6.0，200 棵树、确定性 CPU 后端、单模型单线程。每个起点三条独立队列，每条最多 15 个独立拟合任务，共最多 90 个模型并行。GPU 版本的缓存不复用。','- CUDA G3 因根模型自身损失异常全部作废，原文件保留；不把异常归因到某个已证实的上游缺陷。`execution/CUDA_G3_VOIDED.json` 保存作废记录。CUDA 没有发生该设置的语言模型调用。','- 迁移前终止的两条 MLP 不完整运行已归档，缓存复用后按原路径重放；两条账本前缀逐条一致。已完成运行保留。详见 `execution/root_gate_migration.json` 与 `root_gate_replay_checks.json`。','- MLP 仅使用物理 GPU 0–4，5、6、7 禁用。本次不读取逐笔数据或 2026 年封存期数据。','- 执行代码测试已通过：root_gate 9 项、fit_dispatch 3 项以及 test_loop。真实旧 CUDA 目录的负向汇总命令被自动审批拒绝，未执行；作废拦截使用合成测试验证。','', '## 如何复核','', '`completed_runs/` 包含本快照全部已完成随机运行的原始 `summary.json` 和 `ledger.jsonl`。`interim_results.json` 保存精确计数、增益、逐提议接受数及口径；可从归档账本独立重算。本次验证了门槛回执并按账本汇总，尚未执行这批泛化结果的完整缓存重算和抽样重拟合审计。','', '`execution/` 为现场控制器状态快照，正在运行时文件间时间可能相差数秒；上表及 `interim_results.json` 的完成数以本归档实际复制的 summary 为准。`runtime_scripts/` 保存本次迁移、门槛运行和随机队列调度脚本；`archive_snapshot.py` 保存归档生成逻辑。原大缓存仍在实验磁盘，不提交模型数组。','', '运行继续在后台进行；本快照不用于调整提议、阈值、种子或最终判定规则。']
(dest/'README.md').write_text('\n'.join(lines)+'\n')
files={str(p.relative_to(dest)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.rglob('*')) if p.is_file()}
write(dest/'manifest.sha256.json',files)
print(json.dumps({'snapshot':str(dest),'completed':total,'files':len(files),'counts':[{k:x[k] for k in ['setting','root','completed_runs']} for x in rows]},ensure_ascii=False))
