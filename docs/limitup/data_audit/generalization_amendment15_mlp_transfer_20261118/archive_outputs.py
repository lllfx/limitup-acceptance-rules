"""Archive completed amendment-15 outputs without interpreting transfer results."""
from pathlib import Path
import datetime as dt
import gzip
import hashlib
import json
import shutil
import subprocess

ROOT=Path('/tmp/recap_generalization_amendment15_001')
SOURCE=Path('/workspace/public/paper3/limitup_pilot/generalization_001/checks_amendment15_001')
DEST=ROOT/'docs/limitup/data_audit/generalization_amendment15_mlp_transfer_20261118'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
state=json.loads((SOURCE/'status.json').read_text())
if state['status'] not in ['completed_descriptive_transfer_uninterpreted','stopped_no_retry']:
    raise SystemExit('Execution is still running; refusing to archive an unfinished attempt')
if DEST.exists():raise SystemExit('Archive exists; refusing to overwrite')
DEST.mkdir(parents=True)
formats=[]
for source in sorted(SOURCE.iterdir()):
    if not source.is_file():continue
    target=DEST/source.name
    raw=source.read_bytes()
    target.write_bytes(raw)
    if source.suffix=='.log':
        clean=b'\n'.join(line.rstrip(b' \t\r') for line in raw.split(b'\n'))
        if clean!=raw:
            with open(str(target)+'.gz','wb') as f:
                with gzip.GzipFile(fileobj=f,mode='wb',mtime=0) as z:z.write(raw)
            target.write_bytes(clean)
            formats.append(dict(display=target.name,raw=target.name+'.gz',source_sha256=sha(source),
                                display_change='trailing whitespace only'))
shutil.copyfile('/tmp/recap_mlp_amendment15_driver.py',DEST/'execution_driver.py')
shutil.copyfile(__file__,DEST/'archive_outputs.py')
(DEST/'archive_format.json').write_text(json.dumps(formats,indent=2)+'\n')
status=state['status']
gate_path=SOURCE/'audit_gate.json'
gate=json.loads(gate_path.read_text()) if gate_path.exists() else {}
rows=['# 神经网络转移检验：第 15 节最后一次补跑','','登记提交：`a126239`；执行完成后原样归档，不对结果方向作解读。','',
      '## 执行边界','',
      '- 只运行登记的开发期审计与最后一次描述性转移；不重跑循环，不调用语言模型。',
      '- `core.py`、`gpu_models.py`、`fit_dispatch.py`、`sealed_eval.py` 的 SHA256 与上次第 14 节 environment.json 全部一致。数值代码未修改。',
      '- Python 和七项依赖版本与第 14 节记录一致；GPU 只使用物理卡 0–4，排除 5–7。',
      '- 审计用开发期冻结表，40 份账本重放、缓存重算、抽样 6 个模型重拟合。审计退出 0、失败 0 且最大逐事件差不超过 1e-9 后，才读取 2026 年表。',
      '- 转移唯一改动为 `--n-jobs 5`，外层 1 个顺序作业、内层 5 个种子进程；使用新空缓存，不复用前两次缓存。',
      '- 没有重试；出现任何运行错误即停止。前两次失败目录原样保留。','',
      '## 过程状态','',
      '| 项目 | 记录 |','|---|---|',
      '| 最终状态 | `'+status+'` |',
      '| 开发期审计失败数 | '+str(gate.get('failures','not completed'))+' |',
      '| 审计逐事件最大差 | '+str(gate.get('max_per_event_difference','not completed'))+' |',
      '| 审计重算提议数 | '+str(gate.get('evaluated_proposals','not completed'))+' |',
      '| 是否通过读 2026 年表的条件 | '+str(gate.get('passed',False))+' |',
      '| 自动重试数 | 0 |','',
      '## 文件','',
      '- `status.json`：两条实际命令、开始结束时间、退出码、进程号和终止状态。',
      '- `environment.json`、`source_hashes_after.json`：运行环境和前后代码哈希；参考上次环境文件的 SHA256。',
      '- `audit_hold_mlp.log` / `.stderr.log`、`audit_gate.json`：开发期三层审计和事先规定的放行条件。',
      '- `transfer_preflight.json`：只在审计通过后创建，记录封存表哈希、新缓存为空、并行配置和数值文件哈希。',
      '- `transfer_hold_mlp.log` / `.stderr.log`：唯一一次补跑的终端 stdout 和 stderr。',
      '- `transfer_hold_mlp.json`：若成功，为 40 次运行及全部规则的描述性转移输出；失败时不存在，不补造零值。',
      '- `input_ledger_sha256_before.json`、`input_preservation.json`：原账本和汇总的身份及前后保留检查。',
      '- `transfer_cache_sha256.json`：新生成的损失缓存文件 SHA256。二进制缓存留在实验机器的新目录，未覆盖旧文件。',
      '- `execution_driver.py`、`archive_outputs.py`：命令调度与归档记录；不改变实验实现。','',
      '原始输出：`'+str(SOURCE)+'`。新损失缓存：`'+str(SOURCE/'transfer_cache/hold_mlp')+'`。','',
      '若日志含行尾空白，`.gz` 保留原始字节，文本展示副本仅去掉行尾空白，映射见 archive_format.json。所有归档文件的 SHA256 见 manifest.sha256.json。','',
      '本补跑仍为事后登记的描述性转移，不是原主终点的重跑；没有修改容差、阈值、超参数、种子、数据口径或模型选择。成功也不单独证明嵌套线程就是前两次错误的根因。正文、表 8、审计拆分表和偏离时间线留给作者更新。']
(DEST/'README.md').write_text('\n'.join(rows)+'\n')
manifest={str(p.relative_to(DEST)):sha(p) for p in sorted(DEST.rglob('*')) if p.is_file()}
(DEST/'manifest.sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(DEST)
print(json.dumps(dict(files=len(manifest),status=status),ensure_ascii=False))
