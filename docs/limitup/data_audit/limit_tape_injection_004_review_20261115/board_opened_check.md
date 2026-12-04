# 砸板分支核查：F 行的卖一是否已包含主动卖单剩余量

2026-11-14。对象：生成 tick_tape_004 的 `limit_tape_dump`（`/data/paper3/new_stock_c/src/backtest_core/limit_tape_dump_main.cpp`）。

## 结论：**不满足**

主动卖单砸空涨停价买队列、自身仍有剩余时，**清空队列的那条 F 行写出时，该卖单剩余量尚未挂簿**，
`ask1_px/ask1_qty` 不含它（已知答案用例中为 `0/0`，期望 `110000/500`）。卖单剩余在其主动阶段结束时才入簿，
而那时不写任何带子行；之后第一条带子行才会反映它。

因此 Python 的 `board_opened` 规则（队列清空的那一行 `ask1_qty >= 100`）在这类砸板上**不会触发**；
tick_tape_004 四档输出 `board_opened=0` 与此一致。没有为本次对账修改任何代码或判定，
格式/判定的修订需另行登记。

## 已知答案用例

用例生成：`board_opened_case/limit_tape_board_open_case.py`（仓库同名文件 `tools/limit_tape_board_open_case.py`），
涨停价 11.00，连续竞价同一时间戳 10:00:00.000：

| seq | 事件 |
|---|---|
| 1 | 买 限价 11.00 300 股 |
| 2 | 买 限价 11.00 200 股（队列 500） |
| 3 | 卖 限价 11.00 1000 股（主动） |
| 4 | 成交 11.00 300 股 买1/卖3，BS=S |
| 5 | 成交 11.00 200 股 买2/卖3，BS=S → 队列清空，卖单剩 500 股 |
| 6 | 买 限价 10.50 100 股（无关事件，不写带子行） |

实际带子（`board_opened_case/out/999999.tape.csv.gz`）：

```
seq,time,kind,order_seq,qty,aggr,order_rest,limit_bid_qty,ask1_px,ask1_qty
1,100000000,A,1,300,,300,300,0,0
2,100000000,A,2,200,,200,500,0,0
4,100000000,F,1,300,S,0,200,0,0
5,100000000,F,2,200,S,0,0,0,0          <- 队列清空；期望 ask1 = 110000 / 500，实际 0 / 0
```

实际执行日志（`LIMIT_TAPE_DEBUG=1`，`board_opened_case/debug.log`）给出先后顺序：

```
[tape-row] 1,100000000,A,1,300,,300,300,0,0
[tape-row] 2,100000000,A,2,200,,200,500,0,0
[tape-row] 4,100000000,F,1,300,S,0,200,0,0
[tape-row] 5,100000000,F,2,200,S,0,0,0,0
[finalize] aggressive id=3 side=S rest=500 px=1100 -> rests now (before seq>5)
```

即：买方余量更新（seq 4、5 的 F 行内 order_rest 0）→ F 行写出 → 卖单剩余 500 股挂簿（finalize，处理 seq 6 之前）。

## 源代码位置（行号以当前工作区文件为准）

- `limit_tape_dump_main.cpp:345` 起：连续竞价中与对手价交叉的委托标记为主动阶段（`pend = true`），**不入簿**。
- `limit_tape_dump_main.cpp:388–403`：成交分支先 `book.reduce` 买卖双方，再 `write_row(..., 'F', ...)`；
  此时主动卖单仍在主动阶段、不在价位表里。
- `limit_tape_dump_main.cpp:168`（`write_row`）：`ask1_px/ask1_qty` 取 `book.best_ask()/ask1_qty()` 的当下值，
  所以不含未入簿的卖单剩余。
- `limit_tape_dump_main.cpp:256–270`（`finalize_pending`）：主动阶段在下一条不属于它的事件到来前结束，
  剩余量此时才 `rest_in_book`；这一步不写带子行。

## 对 200 条对照的影响

冻结的 200 条请求里没有砸板样本（144 behind_filled、56 未成交），backtest_v2 回放结果与之逐条一致，
这一缺陷不影响该对照，但该对照也不能验证砸板分支。
