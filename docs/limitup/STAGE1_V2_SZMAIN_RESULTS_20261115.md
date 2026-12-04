# 第 1 关：合同 v2 更正性重跑与深市主板子集结果

日期：2026-11-15。全部数值来自冻结脚本首次真实运行；未调参、未重跑、未读取 2026 年市场内容。

**六项运行均完成。** 全样本持有任务预测层：**继续**（(a)(b)(c) 全部满足）；深市主板持有任务预测层：**讨论**（(a)(b)(c) 未全部满足）。

全样本门槛通过后才启动子集，符合已约定顺序。深市主板预测门槛未通过，按范围方案不在该子集启动闭环，不改变门槛。

这是预测与特征增益能否被统计确认的检查，不是策略盈利验收。带子实验的选择价值水平 z≥2 与本关的特征增益 z≥3 属于不同判据，不能互相替代。

**一致性检查未通过，整体输出核验不标为通过。** 按比例脚本的阈值列与原决策脚本存在差异，详见下表。预测小试的 (a)(b)(c) 结果独立保留；存在差异的按比例决策结果仅报告冻结脚本的读数，暂不作为正式验收结论。不修改输出、不重跑、不把差异当作浮点容差放过。

| 持有任务验收项 | 沪深全样本 | 深市主板 10% |
|---|---|---|
| 预测层 (a)(b)(c) | 继续 | 讨论 |
| 原阈值决策 | 介于两者之间 | 介于两者之间 |
| 按比例持有 | 数值：可确认；阈值复现**未通过，暂不验收** | 数值：可确认；阈值复现通过 |

## 执行情况

| 运行 | 范围 | 内容 | 状态 | 耗时 |
|---|---|---|---|---:|
| `pilot_c2_001` | 沪深非 ST | 预测层 | 完成，退出码 0 | 1007.476 秒 |
| `decision_c2_001` | 沪深非 ST | 阈值决策与三档成交 | 完成，退出码 0 | 1157.394 秒 |
| `decision_c2_002` | 沪深非 ST | 持有按比例规则 | 完成，退出码 0 | 370.54 秒 |
| `pilot_szmain_001` | 深市主板 10% | 预测层 | 完成，退出码 0 | 657.152 秒 |
| `decision_szmain_001` | 深市主板 10% | 阈值决策与三档成交 | 完成，退出码 0 | 697.881 秒 |
| `decision_szmain_002` | 深市主板 10% | 持有按比例规则 | 完成，退出码 0 | 291.735 秒 |

默认测试年 2023–2025、五个种子 0–4、Alpha158、训练窗口、成本、模型及统计量全部保持不变；子集仅增加登记要求的 `--market szmain`。三个全样本结束后核验持有二分类门槛。

用户本次明确授权执行前一轮说明的六项运行；深市主板文档仍标记草案，本次执行仅覆盖既有 S0 日线子集与已接受的 10% 价格范围，不将草案其余步骤视为冻结或授权。

## 预测层：逐项门槛

仅二分类标签用于门槛；连续标签完整报告但不参与判定。(a) 强模型胜简单基线至少两年 z≥3；(b) 至少两组特征各有至少两年 z≥3；(c) 重训 MDE80 不超过最大单组增益的一半，至少两年满足。以下计算用 JSON 完整精度。

### pilot_c2_001

全期事件 120,289；范围 `20200102` 至 `20251231`；模型实际训练/测试事件数见逐项表。

**seal：讨论**。 (a) 通过，年份 [2023, 2025]；(b) 未通过，特征组 ['seal_time']；(c) 通过，年份 [2023, 2024, 2025]。

| 年 | 训练 / 测试事件 | 基线 / 强模型损失 | 提升 z | 重训 MDE80 | 最大增益特征 | 最大增益的一半 | (c) |
|---|---:|---:|---:|---:|---|---:|---|
| 2023 | 58689 / 12124 | 0.59076100 / 0.57997174 | +3.914807 | 0.001629451 | alpha158 | 0.001649028 | 满足 |
| 2024 | 70797 / 24136 | 0.58746103 / 0.57768419 | +2.505146 | 0.002297838 | alpha158 | 0.002985025 | 满足 |
| 2025 | 94938 / 21054 | 0.58694574 / 0.57420956 | +7.469476 | 0.000755849 | seal_time | 0.001729518 | 满足 |

| 特征组 | 2023 增益 / z | 2024 增益 / z | 2025 增益 / z | z≥3 年数 |
|---|---:|---:|---:|---:|
| alpha158 | +0.00329806 / +2.810601 | +0.00597005 / +2.439753 | +0.00261449 / +3.334577 | 1 |
| market | -0.00099399 / -1.036376 | +0.00091100 / +0.998474 | +0.00010041 / +0.386604 | 0 |
| price_history | +0.00060615 / +0.764516 | +0.00328091 / +1.996819 | +0.00140882 / +4.496217 | 1 |
| seal_time | +0.00287861 / +4.140225 | +0.00548246 / +1.876074 | +0.00345904 / +6.133581 | 2 |
| size | +0.00236222 / +4.669223 | -0.00107183 / -0.873762 | +0.00116525 / +2.498199 | 1 |
| streak | +0.00009140 / +0.301644 | +0.00042538 / +0.666290 | +0.00006758 / +0.692455 | 0 |

**hold：继续**。 (a) 通过，年份 [2023, 2025]；(b) 通过，特征组 ['alpha158', 'seal_quality', 'streak']；(c) 通过，年份 [2023, 2024, 2025]。

| 年 | 训练 / 测试事件 | 基线 / 强模型损失 | 提升 z | 重训 MDE80 | 最大增益特征 | 最大增益的一半 | (c) |
|---|---:|---:|---:|---:|---|---:|---|
| 2023 | 43575 / 8764 | 0.49185485 / 0.43999293 | +12.819628 | 0.001849015 | seal_quality | 0.003154553 | 满足 |
| 2024 | 52322 / 17503 | 0.54677557 / 0.51929312 | +1.764470 | 0.002726375 | alpha158 | 0.002843582 | 满足 |
| 2025 | 69841 / 15272 | 0.51743896 / 0.47342392 | +18.962259 | 0.001160710 | seal_quality | 0.005161220 | 满足 |

| 特征组 | 2023 增益 / z | 2024 增益 / z | 2025 增益 / z | z≥3 年数 |
|---|---:|---:|---:|---:|
| alpha158 | +0.00148444 / +1.637652 | +0.00568716 / +3.448024 | +0.00450337 / +5.089604 | 2 |
| market | +0.00028243 / +0.973563 | -0.00028625 / -0.196378 | +0.00051164 / +1.012068 | 0 |
| price_history | +0.00025065 / +0.998290 | -0.00052245 / -0.915941 | -0.00011555 / -0.622327 | 0 |
| seal_quality | +0.00630911 / +3.826647 | +0.00375580 / +0.490391 | +0.01032244 / +9.454510 | 2 |
| size | +0.00256006 / +5.913425 | -0.00035636 / -0.550578 | -0.00028393 / -0.730892 | 1 |
| streak | +0.00107973 / +3.553772 | -0.00083471 / -0.584562 | +0.00136501 / +4.369456 | 2 |

连续标签（描述性，不参与门槛）：

| 任务 / 年 | 强模型胜基线 z | top 20% 超额收益 | 重训 MDE80 |
|---|---:|---:|---:|
| seal / 2023 | +4.371582 | 1.5233% | 0.004608813 |
| seal / 2024 | +1.247006 | 1.0752% | 0.012070916 |
| seal / 2025 | +7.312172 | 1.7360% | 0.002318190 |
| hold / 2023 | +11.762797 | 3.8414% | 0.003999541 |
| hold / 2024 | +5.121721 | 4.0237% | 0.010343789 |
| hold / 2025 | +12.732676 | 3.5871% | 0.003172588 |

### pilot_szmain_001

全期事件 54,142；范围 `20200102` 至 `20251231`；模型实际训练/测试事件数见逐项表。

深市主板范围过滤：{'name': 'szmain', 'kept': 54142, 'dropped_other_board': 66014, 'dropped_not_10pct_limit': 133}。`dropped_not_10pct_limit = 133`，与运行前核对一致。

**seal：讨论**。 (a) 通过，年份 [2023, 2025]；(b) 未通过，特征组 []；(c) 通过，年份 [2023, 2024]。

| 年 | 训练 / 测试事件 | 基线 / 强模型损失 | 提升 z | 重训 MDE80 | 最大增益特征 | 最大增益的一半 | (c) |
|---|---:|---:|---:|---:|---|---:|---|
| 2023 | 27092 / 5595 | 0.58231029 / 0.56983164 | +4.518279 | 0.002106378 | alpha158 | 0.002381267 | 满足 |
| 2024 | 32695 / 10488 | 0.59696859 / 0.58911255 | +1.803305 | 0.002863581 | alpha158 | 0.003710750 | 满足 |
| 2025 | 43182 / 9369 | 0.57764459 / 0.56748720 | +4.240086 | 0.001557286 | alpha158 | 0.001217104 | 不满足 |

| 特征组 | 2023 增益 / z | 2024 增益 / z | 2025 增益 / z | z≥3 年数 |
|---|---:|---:|---:|---:|
| alpha158 | +0.00476253 / +3.062921 | +0.00742150 / +2.038276 | +0.00243421 / +2.001018 | 1 |
| market | -0.00037367 / -0.412501 | +0.00024551 / +0.471635 | -0.00028303 / -0.735000 | 0 |
| price_history | +0.00038232 / +0.448730 | +0.00143384 / +2.299609 | +0.00098845 / +2.459303 | 0 |
| seal_time | +0.00134419 / +2.117355 | +0.00239838 / +3.338285 | +0.00158063 / +2.274592 | 1 |
| size | +0.00139763 / +2.557796 | +0.00111762 / +1.266970 | +0.00051023 / +0.922607 | 0 |
| streak | +0.00034985 / +1.340406 | -0.00003275 / -0.155878 | -0.00027579 / -1.580530 | 0 |

**hold：讨论**。 (a) 通过，年份 [2023, 2025]；(b) 未通过，特征组 []；(c) 未通过，年份 [2025]。

| 年 | 训练 / 测试事件 | 基线 / 强模型损失 | 提升 z | 重训 MDE80 | 最大增益特征 | 最大增益的一半 | (c) |
|---|---:|---:|---:|---:|---|---:|---|
| 2023 | 20262 / 4094 | 0.50177875 / 0.46235289 | +7.021695 | 0.002508063 | size | 0.001522046 | 不满足 |
| 2024 | 24359 / 7515 | 0.55509934 / 0.52868877 | +2.328605 | 0.003881870 | seal_quality | 0.002871150 | 不满足 |
| 2025 | 31879 / 6886 | 0.53451145 / 0.49412396 | +11.078202 | 0.001647904 | seal_quality | 0.004349101 | 满足 |

| 特征组 | 2023 增益 / z | 2024 增益 / z | 2025 增益 / z | z≥3 年数 |
|---|---:|---:|---:|---:|
| alpha158 | -0.00014795 / -0.122741 | +0.00231079 / +1.515581 | +0.00333806 / +2.983638 | 0 |
| market | +0.00028276 / +0.553572 | +0.00041181 / +0.470896 | -0.00007769 / -0.168817 | 0 |
| price_history | -0.00051081 / -1.565586 | +0.00066348 / +1.891888 | +0.00013238 / +0.526613 | 0 |
| seal_quality | +0.00171889 / +1.014846 | +0.00574230 / +1.350221 | +0.00869820 / +6.095234 | 1 |
| size | +0.00304409 / +3.044533 | +0.00049405 / +0.406576 | +0.00115266 / +2.106566 | 1 |
| streak | -0.00006987 / -0.152996 | +0.00108292 / +1.253822 | +0.00113226 / +3.908713 | 1 |

连续标签（描述性，不参与门槛）：

| 任务 / 年 | 强模型胜基线 z | top 20% 超额收益 | 重训 MDE80 |
|---|---:|---:|---:|
| seal / 2023 | +4.630394 | 1.5809% | 0.006466041 |
| seal / 2024 | +2.801058 | 1.2132% | 0.017009066 |
| seal / 2025 | +5.987638 | 1.5768% | 0.003845939 |
| hold / 2023 | +8.964351 | 3.4771% | 0.006451277 |
| hold / 2024 | +4.596948 | 3.8863% | 0.010305567 |
| hold / 2025 | +9.979852 | 3.1920% | 0.004096037 |

## 决策层：阈值与按比例规则

本节判定依据特征组编辑的 z，完整模型自身的选择价值水平 z 仅作报告。持有任务可确认要求至少同一组特征在至少两年 z≥3；不可确认指任意组任意年都没有 z≥2，其余为介于两者之间。按比例规则不因本次结果继续修改或更换。

### decision_c2_001

**hold：介于两者之间**；合格组：[]。

**seal：介于两者之间**；合格组：[]。

seal 使用预测收益主分数；符合条件的同一年须三档增益均为正，且至少两档 z≥3，至少两个测试年满足。三档分别为假设，不能据此声称逐单真实收益。

| 任务 / 分数 / 年 / 情景 | 选择价值均值 / z | P&L 均值 / z | 重训 MDE80 |
|---|---:|---:|---:|
| seal / payoff / 2023 / optimistic | +0.13870024 / +5.980498 | +0.13004998 / +5.028516 | 0.017446766 |
| seal / payoff / 2023 / neutral | +0.02079070 / +1.614354 | -0.01716199 / -1.147014 | 0.014588991 |
| seal / payoff / 2023 / pessimistic | -0.00093630 / -0.064135 | -0.08088294 / -4.707105 | 0.011463428 |
| seal / p_seal / 2023 / optimistic | +0.07427893 / +4.310231 | +0.06809030 / +3.553268 | 0.013983470 |
| seal / p_seal / 2023 / neutral | +0.00696899 / +0.861752 | -0.02018341 / -2.137190 | 0.011492696 |
| seal / p_seal / 2023 / pessimistic | +0.00701577 / +0.725701 | -0.05018024 / -4.318589 | 0.010397107 |
| seal / payoff / 2024 / optimistic | +0.30135831 / +1.700211 | +0.38519776 / +2.466636 | 0.104468940 |
| seal / payoff / 2024 / neutral | +0.09332945 / +0.534627 | -0.05665638 / -0.483966 | 0.101876747 |
| seal / payoff / 2024 / pessimistic | +0.02723180 / +0.170023 | -0.45087736 / -3.997765 | 0.090317428 |
| seal / p_seal / 2024 / optimistic | +0.30752050 / +4.015715 | +0.37598843 / +3.302544 | 0.045181143 |
| seal / p_seal / 2024 / neutral | +0.11775823 / +1.879895 | -0.00472848 / -0.069222 | 0.042053198 |
| seal / p_seal / 2024 / pessimistic | +0.06666012 / +0.999724 | -0.32379025 / -8.507235 | 0.038525805 |
| seal / payoff / 2025 / optimistic | +0.26238098 / +9.130351 | +0.24693212 / +7.915209 | 0.011587856 |
| seal / payoff / 2025 / neutral | +0.04345726 / +3.164652 | -0.01888658 / -1.492371 | 0.009656444 |
| seal / payoff / 2025 / pessimistic | +0.00125198 / +0.119522 | -0.12986688 / -12.966534 | 0.008571233 |
| seal / p_seal / 2025 / optimistic | +0.15670809 / +6.362334 | +0.14381090 / +5.558635 | 0.018455494 |
| seal / p_seal / 2025 / neutral | +0.02253251 / +1.731691 | -0.02951406 / -2.388722 | 0.013578366 |
| seal / p_seal / 2025 / pessimistic | +0.01271886 / +1.359117 | -0.09674323 / -9.478681 | 0.011203267 |
| hold / next_intraday / 2023 / gain_over_open | +0.12168259 / +14.118910 | +0.07808640 / +5.341023 | 0.015441437 |
| hold / next_intraday / 2024 / gain_over_open | +0.25587533 / +3.728775 | +0.09125579 / +0.688361 | 0.038761876 |
| hold / next_intraday / 2025 / gain_over_open | +0.15517169 / +7.727837 | +0.09659752 / +3.531190 | 0.019555236 |

hold 阈值规则各组编辑 z：

| 组 | 2023 z | 2024 z | 2025 z |
|---|---:|---:|---:|
| alpha158 | -0.612640 | +3.124572 | +1.931598 |
| market | +1.608571 | -0.180778 | -0.884580 |
| price_history | -0.042414 | +1.464706 | -0.347131 |
| seal_quality | +6.192128 | +1.879684 | +2.942405 |
| size | +0.695726 | +0.820280 | -0.860715 |
| streak | +1.347688 | +0.825357 | -1.874595 |

### decision_szmain_001

**hold：介于两者之间**；合格组：[]。

**seal：介于两者之间**；合格组：[]。

seal 使用预测收益主分数；符合条件的同一年须三档增益均为正，且至少两档 z≥3，至少两个测试年满足。三档分别为假设，不能据此声称逐单真实收益。

| 任务 / 分数 / 年 / 情景 | 选择价值均值 / z | P&L 均值 / z | 重训 MDE80 |
|---|---:|---:|---:|
| seal / payoff / 2023 / optimistic | +0.06478937 / +5.347665 | +0.06005620 / +4.447964 | 0.008645393 |
| seal / payoff / 2023 / neutral | +0.01344499 / +2.290097 | -0.00390164 / -0.598585 | 0.007599798 |
| seal / payoff / 2023 / pessimistic | +0.00274424 / +0.530011 | -0.03266437 / -5.411256 | 0.007354348 |
| seal / p_seal / 2023 / optimistic | +0.03784303 / +4.402527 | +0.03461566 / +3.632540 | 0.009025035 |
| seal / p_seal / 2023 / neutral | +0.01017853 / +3.293473 | -0.00164949 / -0.498613 | 0.006634381 |
| seal / p_seal / 2023 / pessimistic | +0.00822239 / +2.596012 | -0.01592141 / -4.934588 | 0.005979321 |
| seal / payoff / 2024 / optimistic | +0.14328108 / +3.527297 | +0.15572602 / +2.773312 | 0.046093591 |
| seal / payoff / 2024 / neutral | +0.05055560 / +1.500146 | -0.02777457 / -0.802270 | 0.045912200 |
| seal / payoff / 2024 / pessimistic | +0.02636203 / +0.877274 | -0.17835356 / -5.371683 | 0.043001672 |
| seal / p_seal / 2024 / optimistic | +0.12047330 / +3.225793 | +0.13294786 / +2.908359 | 0.024480442 |
| seal / p_seal / 2024 / neutral | +0.04182489 / +1.296612 | -0.03669176 / -1.334004 | 0.021868036 |
| seal / p_seal / 2024 / pessimistic | +0.03130535 / +0.904775 | -0.17389760 / -7.135019 | 0.020742538 |
| seal / payoff / 2025 / optimistic | +0.12081113 / +8.037311 | +0.11360044 / +7.092425 | 0.010520750 |
| seal / payoff / 2025 / neutral | +0.02495970 / +3.035717 | -0.00827613 / -1.069503 | 0.009261136 |
| seal / payoff / 2025 / pessimistic | +0.00527440 / +0.764086 | -0.06438663 / -8.423149 | 0.008203863 |
| seal / p_seal / 2025 / optimistic | +0.06792260 / +5.552961 | +0.06266686 / +4.953229 | 0.012858045 |
| seal / p_seal / 2025 / neutral | +0.01473296 / +2.414979 | -0.00949204 / -1.695291 | 0.008903440 |
| seal / p_seal / 2025 / pessimistic | +0.01205751 / +2.280118 | -0.03871716 / -6.305550 | 0.007974377 |
| hold / next_intraday / 2023 / gain_over_open | +0.05195457 / +8.883332 | +0.01861253 / +2.880329 | 0.009888654 |
| hold / next_intraday / 2024 / gain_over_open | +0.13249171 / +3.897136 | +0.05951622 / +0.975973 | 0.018251852 |
| hold / next_intraday / 2025 / gain_over_open | +0.06198644 / +6.850998 | +0.02101177 / +1.645611 | 0.012551803 |

hold 阈值规则各组编辑 z：

| 组 | 2023 z | 2024 z | 2025 z |
|---|---:|---:|---:|
| alpha158 | -1.040640 | +2.874101 | +2.649801 |
| market | -1.691076 | -0.739467 | -1.186883 |
| price_history | +0.057515 | +0.953093 | +0.299804 |
| seal_quality | +2.695838 | +1.404043 | +1.405992 |
| size | -2.650589 | +0.196962 | -1.121586 |
| streak | -1.427495 | -0.173388 | +0.271006 |

### decision_c2_002

**按比例规则的冻结门槛读数：可确认**；合格组：['seal_quality']。但一致性检查未通过，暂不作为正式验收结论。

阈值列与 `decision_c2_001` 的水平、各组编辑和重训噪声逐值比较：未通过，最大绝对差 0.734283456041。

差异年份：[2025]；两次运行源代码哈希、默认参数与环境记录一致，输入文件大小 / mtime 核验未变；事件数一致。现有输出未保存逐事件预测，不能仅由汇总统计确定差异来自训练、特征数值还是其他数值非确定性。未做第二次真实拟合来追查，根因尚未证实。旧口径的两份原始输出阈值列逐值一致，不能据此忽略当前新差异。

进一步只读核查：2023、2024 年完全一致；2025 年原脚本持有比例 0.30741998693664274、按比例脚本阈值列 0.30736773350751145，五种子合计持有次数净少 4 次（不代表仅 4 次决策改变）；完整模型选择价值日均差 −0.0020405098963328927。由水平减编辑均值恢复的六个去组模型均值差均不超过 2.78e−17。差异集中在完整模型的汇总，已经不只是统计 z 的显示舍入，但还无法定位到事件或训练种子。详见 `threshold_consistency_diagnostic.json`。

| 年 / 字段 | 原决策脚本 | 按比例脚本阈值列 | 绝对差 |
|---|---:|---:|---:|
| 2025 / level.mean | +0.155171691289 | +0.153131181393 | 0.00204050989633 |
| 2025 / level.se | +0.0200795763464 | +0.0196989633498 | 0.000380612996585 |
| 2025 / level.z | +7.72783691311 | +7.77356547518 | 0.0457285620715 |
| 2025 / edits.alpha158.mean | +0.0189567410082 | +0.0169162311119 | 0.00204050989633 |
| 2025 / edits.alpha158.se | +0.00981401787221 | +0.0100196735457 | 0.000205655673521 |
| 2025 / edits.alpha158.z | +1.93159837847 | +1.68830162327 | 0.243296755199 |
| 2025 / edits.size.mean | -0.00243916878249 | -0.00447967867882 | 0.00204050989633 |
| 2025 / edits.size.se | +0.00283388528504 | +0.00281983777222 | 1.40475128193e-05 |
| 2025 / edits.size.z | -0.860715426756 | -1.58862992863 | 0.727914501871 |
| 2025 / edits.price_history.mean | -0.000899527585626 | -0.00294003748196 | 0.00204050989633 |
| 2025 / edits.price_history.se | +0.00259131745631 | +0.00271869536455 | 0.000127377908231 |
| 2025 / edits.price_history.z | -0.347131372667 | -1.08141482871 | 0.734283456041 |
| 2025 / edits.streak.mean | -0.00431824239947 | -0.0063587522958 | 0.00204050989633 |
| 2025 / edits.streak.se | +0.00230356063217 | +0.00266553650868 | 0.000361975876513 |
| 2025 / edits.streak.z | -1.8745946337 | -2.38554312616 | 0.510948492455 |
| 2025 / edits.market.mean | -0.00769943131245 | -0.00973994120879 | 0.00204050989633 |
| 2025 / edits.market.se | +0.00870405383683 | +0.00877977580486 | 7.57219680295e-05 |
| 2025 / edits.market.z | -0.884579927559 | -1.10936103897 | 0.224781111409 |
| 2025 / edits.seal_quality.mean | +0.0283066043084 | +0.0262660944121 | 0.00204050989633 |
| 2025 / edits.seal_quality.se | +0.00962022741141 | +0.00907890395019 | 0.000541323461221 |
| 2025 / edits.seal_quality.z | +2.94240490353 | +2.8930909013 | 0.0493140022292 |
| 2025 / null_seed.se_mean | +0.00785350853013 | +0.00800215858721 | 0.000148650057086 |
| 2025 / null_seed.mde80_mean | +0.01955523624 | +0.0199253748822 | 0.000370138642144 |

| 年 / 层 | 水平均值 / z | 重训 MDE80 |
|---|---:|---:|
| 2023 / forecast | -35.24305677 / -15.439840 | 0.198123576 |
| 2023 / threshold | +0.12168259 / +14.118910 | 0.015441437 |
| 2023 / proportional | +0.02898384 / +12.621679 | 0.002424059 |
| 2023 / proportional_winsor | +0.02717038 / +12.903936 | 0.002330549 |
| 2024 / forecast | -71.34136817 / -7.325537 | 1.597458211 |
| 2024 / threshold | +0.25587533 / +3.728775 | 0.038761876 |
| 2024 / proportional | +0.06424157 / +3.623331 | 0.017839590 |
| 2024 / proportional_winsor | +0.06006024 / +3.460364 | 0.018049861 |
| 2025 / forecast | -61.86211499 / -35.320639 | 0.231278155 |
| 2025 / threshold | +0.15313118 / +7.773565 | 0.019925375 |
| 2025 / proportional | +0.04386066 / +9.733567 | 0.003196401 |
| 2025 / proportional_winsor | +0.04125497 / +9.661056 | 0.003062294 |

按比例主规则的各组编辑 z：

| 组 | 2023 z | 2024 z | 2025 z |
|---|---:|---:|---:|
| alpha158 | -2.061825 | +2.387598 | +3.214802 |
| market | -0.431240 | +1.194978 | +1.822735 |
| price_history | +2.055461 | +1.807913 | +2.512343 |
| seal_quality | +8.352194 | +2.435243 | +7.160556 |
| size | +1.062439 | +0.904974 | +1.267350 |
| streak | +1.252329 | +1.865277 | -0.755575 |

`forecast` 列预测的是次日开盘到收盘收益；预测小试的 hold 连续标签是次日开盘溢价，两者不应直接逐值比较。按比例规则具有近似线性结构，其确认性不能解释成一般决策问题已解决。

### decision_szmain_002

**按比例规则的冻结门槛读数：可确认**；合格组：['seal_quality']。一致性检查通过。

阈值列与 `decision_szmain_001` 的水平、各组编辑和重训噪声逐值比较：通过，最大绝对差 0。

| 年 / 层 | 水平均值 / z | 重训 MDE80 |
|---|---:|---:|
| 2023 / forecast | -16.37869073 / -14.248254 | 0.107731937 |
| 2023 / threshold | +0.05195457 / +8.883332 | 0.009888654 |
| 2023 / proportional | +0.01204487 / +8.392577 | 0.001225255 |
| 2023 / proportional_winsor | +0.01160179 / +8.483921 | 0.001139459 |
| 2024 / forecast | -29.91123553 / -7.260074 | 0.318823726 |
| 2024 / threshold | +0.13249171 / +3.897136 | 0.018251852 |
| 2024 / proportional | +0.03047116 / +3.744106 | 0.004889723 |
| 2024 / proportional_winsor | +0.02938917 / +3.681222 | 0.004791394 |
| 2025 / forecast | -28.00743551 / -24.353580 | 0.146161290 |
| 2025 / threshold | +0.06198644 / +6.850998 | 0.012551803 |
| 2025 / proportional | +0.01672322 / +8.887017 | 0.001828070 |
| 2025 / proportional_winsor | +0.01573839 / +8.966309 | 0.001724907 |

按比例主规则的各组编辑 z：

| 组 | 2023 z | 2024 z | 2025 z |
|---|---:|---:|---:|
| alpha158 | -1.805689 | +1.382128 | +2.105688 |
| market | -0.369374 | +1.334029 | +1.295239 |
| price_history | -0.941533 | -1.501512 | +1.599573 |
| seal_quality | +4.403204 | +1.686331 | +4.454147 |
| size | -2.802194 | -0.860736 | -2.362091 |
| streak | +1.834336 | -1.981242 | +2.483174 |

`forecast` 列预测的是次日开盘到收盘收益；预测小试的 hold 连续标签是次日开盘溢价，两者不应直接逐值比较。按比例规则具有近似线性结构，其确认性不能解释成一般决策问题已解决。

## 与旧口径并列对照

旧结果保留，不被本次结果替换。新旧标签和样本都可能变化，以下仅作更正性敏感性对照，不将差异解释为模型改进。

| 任务 / 年 | 旧口径测试数 → v2 | 强模型胜基线 z：旧 → v2 | 重训 MDE80：旧 → v2 |
|---|---:|---:|---:|
| seal / 2023 | 12156 → 12124 | +4.348308 → +3.914807 | 0.001916284 → 0.001629451 |
| seal / 2024 | 24716 → 24136 | +1.965043 → +2.505146 | 0.001943196 → 0.002297838 |
| seal / 2025 | 21386 → 21054 | +7.428175 → +7.469476 | 0.000802687 → 0.000755849 |
| hold / 2023 | 8740 → 8764 | +12.042860 → +12.819628 | 0.001470858 → 0.001849015 |
| hold / 2024 | 17742 → 17503 | +1.897874 → +1.764470 | 0.002753846 → 0.002726375 |
| hold / 2025 | 15428 → 15272 | +18.617850 → +18.962259 | 0.000966847 → 0.001160710 |

持有 threshold 各组编辑 z（2023 / 2024 / 2025），旧 → v2：

| 组 | 旧口径三年 z | 合同 v2 三年 z |
|---|---:|---:|
| alpha158 | -0.8454 / +1.6769 / +1.4489 | -0.6126 / +3.1246 / +1.9316 |
| market | +1.9773 / -0.5301 / -0.4960 | +1.6086 / -0.1808 / -0.8846 |
| price_history | +0.5108 / +1.6132 / +0.8772 | -0.0424 / +1.4647 / -0.3471 |
| seal_quality | +5.1202 / +1.3601 / +2.8172 | +6.1921 / +1.8797 / +2.9424 |
| size | +0.0340 / -1.1563 / -0.4549 | +0.6957 / +0.8203 / -0.8607 |
| streak | +1.1264 / +0.1206 / +0.5469 | +1.3477 / +0.8254 / -1.8746 |

持有 proportional 各组编辑 z（2023 / 2024 / 2025），旧 → v2：

| 组 | 旧口径三年 z | 合同 v2 三年 z |
|---|---:|---:|
| alpha158 | -2.7552 / +2.2795 / +1.8414 | -2.0618 / +2.3876 / +3.2148 |
| market | +0.1454 / +1.0674 / +3.1754 | -0.4312 / +1.1950 / +1.8227 |
| price_history | +0.4710 / +1.7058 / +1.4801 | +2.0555 / +1.8079 / +2.5123 |
| seal_quality | +7.1565 / +2.5893 / +6.1134 | +8.3522 / +2.4352 / +7.1606 |
| size | +0.2922 / +2.3763 / +1.5314 | +1.0624 / +0.9050 / +1.2674 |
| streak | +0.3258 / +2.5042 / +0.7040 | +1.2523 / +1.8653 / -0.7556 |

## 完整证据与运行纪律

- 运行源码提交：`ac9cf3651660e911b4473b38abb62d44077ed997`。相对合同 v2 冻结提交 `13b3cf2`，模型脚本只增加了此前接受的市场范围筛选；模型、特征与统计核心无变更。
- 原始输入只读 2020–2025：4,437 个文件。清单保存 SHA256、大小与 mtime；每次运行前后核对大小与 mtime，源码与登记稿哈希也未变。
- 环境：Python 3.10.13、numpy 1.23.5、pandas 1.5.3、scikit-learn 1.4.1.post1；未覆盖线程环境变量。
- 性能核查：同环境线程池默认 OpenMP 128、OpenBLAS 64 线程；第二项进程采样有 206 个线程，3.003 秒墙钟内消耗 86.8 CPU 秒，无交换内存、CPU 限流或当时的系统 CPU / 内存压力。第一项实际 1007.476 秒完成。此证据排除该时段进程静止，但不是性能剖析，不能据此量化线程开销或预言加速比。正式队列保持原配置，没有为性能重跑。
- `expm1` 特征计算警告完整保留；无异常退出。输出审计检查登记年份、默认种子、合同、所有组、统计量有限性与阈值复现。未据结果修改读取、标签、模型或判据。
- 不调用 C++、代理或外部付费 API；第 1 关通过也不自动授权闭环和代理预算。

- [运行前计划与源码哈希](data_audit/stage1_v2_szmain_001_20261115/run_plan.json)
- [六项队列最终状态](data_audit/stage1_v2_szmain_001_20261115/queue_status.json)
- [原始输入哈希](data_audit/stage1_v2_szmain_001_20261115/raw_input_sha256.json.gz)
- [完整精度门槛判读与输出核验](data_audit/stage1_v2_szmain_001_20261115/audit_summary.json)
- [无重拟合的输出核验脚本](data_audit/stage1_v2_szmain_001_20261115/audit_outputs.py)
- [单次顺序执行脚本](data_audit/stage1_v2_szmain_001_20261115/run_registered_queue.py)
- [证据 SHA256 清单](data_audit/stage1_v2_szmain_001_20261115/SHA256SUMS)
- [pilot_c2_001 完整 JSON](data_audit/stage1_v2_szmain_001_20261115/pilot_c2_001/pilot.json)；[命令与执行记录](data_audit/stage1_v2_szmain_001_20261115/pilot_c2_001/execution.json)；[终端原文 Markdown](data_audit/stage1_v2_szmain_001_20261115/pilot_c2_001/TERMINAL.md)
- [decision_c2_001 完整 JSON](data_audit/stage1_v2_szmain_001_20261115/decision_c2_001/decision.json)；[命令与执行记录](data_audit/stage1_v2_szmain_001_20261115/decision_c2_001/execution.json)；[终端原文 Markdown](data_audit/stage1_v2_szmain_001_20261115/decision_c2_001/TERMINAL.md)
- [decision_c2_002 完整 JSON](data_audit/stage1_v2_szmain_001_20261115/decision_c2_002/decision_v2.json)；[命令与执行记录](data_audit/stage1_v2_szmain_001_20261115/decision_c2_002/execution.json)；[终端原文 Markdown](data_audit/stage1_v2_szmain_001_20261115/decision_c2_002/TERMINAL.md)
- [pilot_szmain_001 完整 JSON](data_audit/stage1_v2_szmain_001_20261115/pilot_szmain_001/pilot.json)；[命令与执行记录](data_audit/stage1_v2_szmain_001_20261115/pilot_szmain_001/execution.json)；[终端原文 Markdown](data_audit/stage1_v2_szmain_001_20261115/pilot_szmain_001/TERMINAL.md)
- [decision_szmain_001 完整 JSON](data_audit/stage1_v2_szmain_001_20261115/decision_szmain_001/decision.json)；[命令与执行记录](data_audit/stage1_v2_szmain_001_20261115/decision_szmain_001/execution.json)；[终端原文 Markdown](data_audit/stage1_v2_szmain_001_20261115/decision_szmain_001/TERMINAL.md)
- [decision_szmain_002 完整 JSON](data_audit/stage1_v2_szmain_001_20261115/decision_szmain_002/decision_v2.json)；[命令与执行记录](data_audit/stage1_v2_szmain_001_20261115/decision_szmain_002/execution.json)；[终端原文 Markdown](data_audit/stage1_v2_szmain_001_20261115/decision_szmain_002/TERMINAL.md)

## 完整终端输出

### pilot_c2_001

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
{"events": 120289, "days": 1455, "range": ["20200102", "20251231"], "by_year": {"2020": {"touched": 21377, "sealed": 16075}, "2021": {"touched": 20359, "sealed": 15423}, "2022": {"touched": 21239, "sealed": 15440}, "2023": {"touched": 12124, "sealed": 8764}, "2024": {"touched": 24136, "sealed": 17503}, "2025": {"touched": 21054, "sealed": 15272}}, "seeds": [0, 1, 2, 3, 4], "alpha158": true, "legacy": false, "contract": {"contract": "v2", "alias_rows_merged": {"daily": 1228, "stk_limit": 1238, "limit_list_d": 0}, "excluded": {"not_sh_sz": 876, "st_on_the_day": 41, "name_marked_st_or_delisting": 149}, "label_changes_by_year": {"2020": {"events": 21377, "raw_Z_closed_at_limit": 226, "raw_U_closed_below_limit": 0, "cont_changed": 45}, "2021": {"events": 20359, "raw_Z_closed_at_limit": 196, "raw_U_closed_below_limit": 0, "cont_changed": 43}, "2022": {"events": 21239, "raw_Z_closed_at_limit": 109, "raw_U_closed_below_limit": 0, "cont_changed": 27}, "2023": {"events": 12124, "raw_Z_closed_at_limit": 49, "raw_U_closed_below_limit": 0, "cont_changed": 11}, "2024": {"events": 24136, "raw_Z_closed_at_limit": 241, "raw_U_closed_below_limit": 0, "cont_changed": 72}, "2025": {"events": 21054, "raw_Z_closed_at_limit": 96, "raw_U_closed_below_limit": 0, "cont_changed": 28}}, "price_only_by_year": {"2020": {"closed_at_limit": 168, "closed_below_limit": 1851, "mean_close_vs_limit_when_below": -0.03645621202824109, "mean_return_limit_price_to_next_open_when_below": -0.04401371368234122}, "2021": {"closed_at_limit": 238, "closed_below_limit": 1530, "mean_close_vs_limit_when_below": -0.04216143173995786, "mean_return_limit_price_to_next_open_when_below": -0.05218574339495092}, "2022": {"closed_at_limit": 13, "closed_below_limit": 1528, "mean_close_vs_limit_when_below": -0.048498315454969944, "mean_return_limit_price_to_next_open_when_below": -0.05990196719561999}, "2023": {"closed_at_limit": 9, "closed_below_limit": 908, "mean_close_vs_limit_when_below": -0.04638248783050199, "mean_return_limit_price_to_next_open_when_below": -0.056662762165292944}, "2024": {"closed_at_limit": 193, "closed_below_limit": 3266, "mean_close_vs_limit_when_below": -0.04294936362427146, "mean_return_limit_price_to_next_open_when_below": -0.047075664688215196}, "2025": {"closed_at_limit": 16, "closed_below_limit": 983, "mean_close_vs_limit_when_below": -0.05183981112994943, "mean_return_limit_price_to_next_open_when_below": -0.06552417894095154}}}}

task label year  events  mean   base    strong  headroom   z    | null MDE80 | AUC base/strong or top-fifth
seal bin  2023   12124  +0.723  0.5908  0.5800  +0.0108   +3.9 | 0.0016     | 0.517 / 0.591
seal ret  2023   12124  +0.000  1.0060  0.9566  +0.0494   +4.4 | 0.0046     | +0.0152
seal bin  2024   24136  +0.725  0.5875  0.5777  +0.0098   +2.5 | 0.0023     | 0.534 / 0.599
seal ret  2024   24136  +0.004  1.0116  0.9851  +0.0265   +1.2 | 0.0121     | +0.0108
seal bin  2025   21054  +0.725  0.5869  0.5742  +0.0127   +7.5 | 0.0008     | 0.529 / 0.604
seal ret  2025   21054  +0.000  1.0021  0.9495  +0.0526   +7.3 | 0.0023     | +0.0174
hold bin  2023    8764  +0.213  0.4919  0.4400  +0.0519  +12.8 | 0.0018     | 0.683 / 0.759
hold ret  2023    8764  +0.023  0.9125  0.6654  +0.2471  +11.8 | 0.0040     | +0.0384
hold bin  2024   17503  +0.255  0.5468  0.5193  +0.0275   +1.8 | 0.0027     | 0.630 / 0.690
hold ret  2024   17503  +0.030  0.9614  0.7507  +0.2107   +5.1 | 0.0103     | +0.0402
hold bin  2025   15272  +0.230  0.5174  0.4734  +0.0440  +19.0 | 0.0012     | 0.650 / 0.730
hold ret  2025   15272  +0.023  0.9441  0.7222  +0.2219  +12.7 | 0.0032     | +0.0359

edits (remove one feature group): gain of keeping it, z; one test year each
seal bin 2023  seal_time +0.0029 (z +4.1)  streak +0.0001 (z +0.3)  size +0.0024 (z +4.7)  price_history +0.0006 (z +0.8)  market -0.0010 (z -1.0)  alpha158 +0.0033 (z +2.8)
seal ret 2023  seal_time +0.0023 (z +1.3)  streak +0.0000 (z +0.1)  size +0.0009 (z +0.8)  price_history -0.0014 (z -0.9)  market -0.0002 (z -0.1)  alpha158 +0.0051 (z +1.8)
seal bin 2024  seal_time +0.0055 (z +1.9)  streak +0.0004 (z +0.7)  size -0.0011 (z -0.9)  price_history +0.0033 (z +2.0)  market +0.0009 (z +1.0)  alpha158 +0.0060 (z +2.4)
seal ret 2024  seal_time -0.0044 (z -0.8)  streak -0.0027 (z -1.3)  size +0.0027 (z +1.3)  price_history +0.0040 (z +1.6)  market -0.0103 (z -0.6)  alpha158 +0.0063 (z +1.1)
seal bin 2025  seal_time +0.0035 (z +6.1)  streak +0.0001 (z +0.7)  size +0.0012 (z +2.5)  price_history +0.0014 (z +4.5)  market +0.0001 (z +0.4)  alpha158 +0.0026 (z +3.3)
seal ret 2025  seal_time +0.0035 (z +3.7)  streak +0.0001 (z +0.3)  size +0.0008 (z +1.3)  price_history +0.0029 (z +2.9)  market +0.0018 (z +1.3)  alpha158 +0.0065 (z +3.5)
hold bin 2023  seal_quality +0.0063 (z +3.8)  streak +0.0011 (z +3.6)  size +0.0026 (z +5.9)  price_history +0.0003 (z +1.0)  market +0.0003 (z +1.0)  alpha158 +0.0015 (z +1.6)
hold ret 2023  seal_quality +0.0818 (z +7.4)  streak -0.0002 (z -0.5)  size +0.0078 (z +4.0)  price_history -0.0011 (z -2.2)  market +0.0016 (z +0.9)  alpha158 +0.0120 (z +5.7)
hold bin 2024  seal_quality +0.0038 (z +0.5)  streak -0.0008 (z -0.6)  size -0.0004 (z -0.6)  price_history -0.0005 (z -0.9)  market -0.0003 (z -0.2)  alpha158 +0.0057 (z +3.4)
hold ret 2024  seal_quality +0.0334 (z +0.8)  streak -0.0006 (z -0.6)  size +0.0055 (z +3.2)  price_history -0.0007 (z -0.8)  market +0.0336 (z +1.6)  alpha158 +0.0087 (z +1.5)
hold bin 2025  seal_quality +0.0103 (z +9.5)  streak +0.0014 (z +4.4)  size -0.0003 (z -0.7)  price_history -0.0001 (z -0.6)  market +0.0005 (z +1.0)  alpha158 +0.0045 (z +5.1)
hold ret 2025  seal_quality +0.0587 (z +10.8)  streak +0.0010 (z +2.1)  size +0.0018 (z +1.3)  price_history +0.0007 (z +2.2)  market +0.0131 (z +2.5)  alpha158 -0.0006 (z -0.4)
```

### decision_c2_001

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
{"events": 120488, "settled_after_suspension": 199, "seeds": [0, 1, 2, 3, 4], "cost": 0.002, "quantile": 0.8, "contract": {"contract": "v2", "alias_rows_merged": {"daily": 1228, "stk_limit": 1238, "limit_list_d": 0}, "excluded": {"not_sh_sz": 879, "st_on_the_day": 42, "name_marked_st_or_delisting": 149}, "label_changes_by_year": {"2020": {"events": 21415, "raw_Z_closed_at_limit": 226, "raw_U_closed_below_limit": 0, "cont_changed": 46}, "2021": {"events": 20398, "raw_Z_closed_at_limit": 196, "raw_U_closed_below_limit": 0, "cont_changed": 43}, "2022": {"events": 21273, "raw_Z_closed_at_limit": 109, "raw_U_closed_below_limit": 0, "cont_changed": 27}, "2023": {"events": 12138, "raw_Z_closed_at_limit": 49, "raw_U_closed_below_limit": 0, "cont_changed": 11}, "2024": {"events": 24163, "raw_Z_closed_at_limit": 241, "raw_U_closed_below_limit": 0, "cont_changed": 72}, "2025": {"events": 21101, "raw_Z_closed_at_limit": 96, "raw_U_closed_below_limit": 0, "cont_changed": 30}}, "price_only_by_year": {"2020": {"closed_at_limit": 168, "closed_below_limit": 1851, "mean_close_vs_limit_when_below": -0.03645621202824109, "mean_return_limit_price_to_next_open_when_below": -0.04401371368234122}, "2021": {"closed_at_limit": 238, "closed_below_limit": 1530, "mean_close_vs_limit_when_below": -0.04216143173995786, "mean_return_limit_price_to_next_open_when_below": -0.05218574339495092}, "2022": {"closed_at_limit": 13, "closed_below_limit": 1528, "mean_close_vs_limit_when_below": -0.048498315454969944, "mean_return_limit_price_to_next_open_when_below": -0.05990196719561999}, "2023": {"closed_at_limit": 9, "closed_below_limit": 908, "mean_close_vs_limit_when_below": -0.04638248783050199, "mean_return_limit_price_to_next_open_when_below": -0.056662762165292944}, "2024": {"closed_at_limit": 193, "closed_below_limit": 3266, "mean_close_vs_limit_when_below": -0.04294936362427146, "mean_return_limit_price_to_next_open_when_below": -0.047075664688215196}, "2025": {"closed_at_limit": 16, "closed_below_limit": 983, "mean_close_vs_limit_when_below": -0.05183981112994943, "mean_return_limit_price_to_next_open_when_below": -0.06552417894095154}}}}

full model: mean daily selection value (z), mean daily P&L (z), orders per seed, fill rate, net payoff per fill
seal payoff  2023 optimistic   sel +0.1387 (z  +6.0)  P&L +0.1300 (z  +5.0)  orders   1401  fill 1.00  per fill +0.0225  | sel null MDE80 0.0174
seal payoff  2023 neutral      sel +0.0208 (z  +1.6)  P&L -0.0172 (z  -1.1)  orders   1401  fill 0.66  per fill -0.0045  | sel null MDE80 0.0146
seal payoff  2023 pessimistic  sel -0.0009 (z  -0.1)  P&L -0.0809 (z  -4.7)  orders   1401  fill 0.44  per fill -0.0319  | sel null MDE80 0.0115
seal p_seal  2023 optimistic   sel +0.0743 (z  +4.3)  P&L +0.0681 (z  +3.6)  orders   1003  fill 1.00  per fill +0.0164  | sel null MDE80 0.0140
seal p_seal  2023 neutral      sel +0.0070 (z  +0.9)  P&L -0.0202 (z  -2.1)  orders   1003  fill 0.71  per fill -0.0069  | sel null MDE80 0.0115
seal p_seal  2023 pessimistic  sel +0.0070 (z  +0.7)  P&L -0.0502 (z  -4.3)  orders   1003  fill 0.41  per fill -0.0297  | sel null MDE80 0.0104
seal payoff  2024 optimistic   sel +0.3014 (z  +1.7)  P&L +0.3852 (z  +2.5)  orders   9659  fill 1.00  per fill +0.0097  | sel null MDE80 0.1045
seal payoff  2024 neutral      sel +0.0933 (z  +0.5)  P&L -0.0567 (z  -0.5)  orders   9659  fill 0.83  per fill -0.0017  | sel null MDE80 0.1019
seal payoff  2024 pessimistic  sel +0.0272 (z  +0.2)  P&L -0.4509 (z  -4.0)  orders   9659  fill 0.58  per fill -0.0195  | sel null MDE80 0.0903
seal p_seal  2024 optimistic   sel +0.3075 (z  +4.0)  P&L +0.3760 (z  +3.3)  orders   7888  fill 1.00  per fill +0.0115  | sel null MDE80 0.0452
seal p_seal  2024 neutral      sel +0.1178 (z  +1.9)  P&L -0.0047 (z  -0.1)  orders   7888  fill 0.81  per fill -0.0002  | sel null MDE80 0.0421
seal p_seal  2024 pessimistic  sel +0.0667 (z  +1.0)  P&L -0.3238 (z  -8.5)  orders   7888  fill 0.50  per fill -0.0201  | sel null MDE80 0.0385
seal payoff  2025 optimistic   sel +0.2624 (z  +9.1)  P&L +0.2469 (z  +7.9)  orders   2337  fill 1.00  per fill +0.0257  | sel null MDE80 0.0116
seal payoff  2025 neutral      sel +0.0435 (z  +3.2)  P&L -0.0189 (z  -1.5)  orders   2337  fill 0.63  per fill -0.0031  | sel null MDE80 0.0097
seal payoff  2025 pessimistic  sel +0.0013 (z  +0.1)  P&L -0.1299 (z -13.0)  orders   2337  fill 0.41  per fill -0.0326  | sel null MDE80 0.0086
seal p_seal  2025 optimistic   sel +0.1567 (z  +6.4)  P&L +0.1438 (z  +5.6)  orders   1951  fill 1.00  per fill +0.0179  | sel null MDE80 0.0185
seal p_seal  2025 neutral      sel +0.0225 (z  +1.7)  P&L -0.0295 (z  -2.4)  orders   1951  fill 0.69  per fill -0.0053  | sel null MDE80 0.0136
seal p_seal  2025 pessimistic  sel +0.0127 (z  +1.4)  P&L -0.0967 (z  -9.5)  orders   1951  fill 0.38  per fill -0.0321  | sel null MDE80 0.0112
hold intraday 2023              sel +0.1217 (z +14.1)  gain over open +0.0781 (z  +5.3)  kept 0.39  intraday all -0.0031 kept +0.0056 | sel null MDE80 0.0154
hold intraday 2024              sel +0.2559 (z  +3.7)  gain over open +0.0913 (z  +0.7)  kept 0.44  intraday all -0.0052 kept +0.0029 | sel null MDE80 0.0388
hold intraday 2025              sel +0.1552 (z  +7.7)  gain over open +0.0966 (z  +3.5)  kept 0.31  intraday all -0.0030 kept +0.0050 | sel null MDE80 0.0196

edits (sel): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +1.8  streak -0.5  size -0.3  price_history -1.0  market -0.5  alpha158 -2.7
seal payoff        2023 neutral        seal_time +1.2  streak -0.4  size +0.2  price_history -0.9  market -0.0  alpha158 -2.0
seal payoff        2023 pessimistic    seal_time +1.7  streak -0.4  size +0.7  price_history -0.5  market +0.7  alpha158 -1.4
seal p_seal        2023 optimistic     seal_time -0.1  streak -1.5  size -2.2  price_history -1.2  market -3.7  alpha158 -2.1
seal p_seal        2023 neutral        seal_time -1.3  streak -1.3  size -1.5  price_history -0.5  market -1.7  alpha158 -1.3
seal p_seal        2023 pessimistic    seal_time -0.2  streak -1.0  size -0.7  price_history -0.5  market -0.6  alpha158 -0.8
seal payoff        2024 optimistic     seal_time -0.1  streak -0.2  size -0.0  price_history +1.3  market +0.3  alpha158 +0.5
seal payoff        2024 neutral        seal_time -1.5  streak +0.0  size +0.0  price_history +1.3  market +1.0  alpha158 +0.6
seal payoff        2024 pessimistic    seal_time -4.0  streak +0.0  size +0.4  price_history +1.5  market +0.7  alpha158 +0.7
seal p_seal        2024 optimistic     seal_time +1.6  streak +0.9  size -1.0  price_history +1.7  market +2.1  alpha158 +0.7
seal p_seal        2024 neutral        seal_time +1.1  streak +0.8  size -0.8  price_history +1.6  market +2.0  alpha158 +1.6
seal p_seal        2024 pessimistic    seal_time +1.9  streak +0.7  size -0.8  price_history +1.4  market +1.3  alpha158 +1.3
seal payoff        2025 optimistic     seal_time +1.5  streak -0.2  size -1.1  price_history +1.7  market -2.7  alpha158 +1.2
seal payoff        2025 neutral        seal_time -0.4  streak +0.7  size -0.1  price_history +2.4  market -4.9  alpha158 +2.0
seal payoff        2025 pessimistic    seal_time +0.3  streak +0.9  size +0.7  price_history +2.4  market -3.7  alpha158 +2.1
seal p_seal        2025 optimistic     seal_time +3.2  streak +0.4  size -4.6  price_history +0.5  market +0.7  alpha158 -0.9
seal p_seal        2025 neutral        seal_time +0.5  streak -0.3  size -4.6  price_history -0.4  market +0.5  alpha158 -0.2
seal p_seal        2025 pessimistic    seal_time +1.8  streak +0.3  size -3.4  price_history -0.9  market +0.4  alpha158 +1.2
hold next_intraday 2023 gain_over_open seal_quality +6.2  streak +1.3  size +0.7  price_history -0.0  market +1.6  alpha158 -0.6
hold next_intraday 2024 gain_over_open seal_quality +1.9  streak +0.8  size +0.8  price_history +1.5  market -0.2  alpha158 +3.1
hold next_intraday 2025 gain_over_open seal_quality +2.9  streak -1.9  size -0.9  price_history -0.3  market -0.9  alpha158 +1.9

edits (sel_winsor): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +1.9  streak -0.4  size -0.2  price_history -1.0  market -0.5  alpha158 -2.9
seal payoff        2023 neutral        seal_time +1.4  streak -0.1  size +0.4  price_history -0.8  market +0.0  alpha158 -2.1
seal payoff        2023 pessimistic    seal_time +1.9  streak +0.1  size +1.1  price_history -0.3  market +0.8  alpha158 -1.6
seal p_seal        2023 optimistic     seal_time -0.2  streak -1.7  size -2.1  price_history -1.0  market -3.4  alpha158 -2.2
seal p_seal        2023 neutral        seal_time -1.4  streak -1.5  size -1.6  price_history -0.5  market -1.5  alpha158 -1.5
seal p_seal        2023 pessimistic    seal_time -0.2  streak -1.2  size -0.8  price_history -0.6  market -0.6  alpha158 -1.0
seal payoff        2024 optimistic     seal_time +0.2  streak -0.3  size -0.3  price_history +1.5  market +0.3  alpha158 +0.2
seal payoff        2024 neutral        seal_time -1.0  streak -0.0  size -0.2  price_history +1.4  market +1.0  alpha158 +0.4
seal payoff        2024 pessimistic    seal_time -2.9  streak -0.0  size +0.3  price_history +1.6  market +0.7  alpha158 +0.4
seal p_seal        2024 optimistic     seal_time +1.7  streak +1.0  size -1.0  price_history +1.9  market +2.3  alpha158 +0.9
seal p_seal        2024 neutral        seal_time +1.2  streak +0.8  size -0.9  price_history +1.7  market +2.2  alpha158 +1.7
seal p_seal        2024 pessimistic    seal_time +2.2  streak +0.6  size -0.8  price_history +1.4  market +1.4  alpha158 +1.3
seal payoff        2025 optimistic     seal_time +1.8  streak -0.3  size -1.5  price_history +1.6  market -2.7  alpha158 +0.9
seal payoff        2025 neutral        seal_time -0.1  streak +0.7  size -0.4  price_history +2.3  market -4.7  alpha158 +1.7
seal payoff        2025 pessimistic    seal_time +0.7  streak +0.9  size +0.5  price_history +2.4  market -3.5  alpha158 +1.8
seal p_seal        2025 optimistic     seal_time +3.0  streak +0.2  size -4.3  price_history +0.8  market +1.3  alpha158 -1.2
seal p_seal        2025 neutral        seal_time +0.3  streak -0.5  size -4.3  price_history -0.3  market +1.0  alpha158 -0.5
seal p_seal        2025 pessimistic    seal_time +1.7  streak +0.1  size -3.2  price_history -0.8  market +0.5  alpha158 +0.9
hold next_intraday 2023 gain_over_open seal_quality +6.1  streak +1.2  size +0.6  price_history -0.0  market +1.6  alpha158 -0.5
hold next_intraday 2024 gain_over_open seal_quality +1.8  streak +0.8  size +0.9  price_history +1.4  market -0.1  alpha158 +3.3
hold next_intraday 2025 gain_over_open seal_quality +3.1  streak -1.8  size -0.8  price_history -0.1  market -0.8  alpha158 +1.9

edits (pnl): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +1.8  streak -0.6  size -0.3  price_history -1.0  market -0.3  alpha158 -2.7
seal payoff        2023 neutral        seal_time +1.4  streak -0.7  size +0.1  price_history -0.9  market +0.9  alpha158 -1.6
seal payoff        2023 pessimistic    seal_time +2.1  streak -1.3  size +0.7  price_history -0.7  market +3.1  alpha158 -0.7
seal p_seal        2023 optimistic     seal_time -0.2  streak -1.5  size -1.9  price_history -1.2  market -3.3  alpha158 -2.0
seal p_seal        2023 neutral        seal_time -1.7  streak -1.1  size -0.2  price_history -0.3  market +0.6  alpha158 -1.2
seal p_seal        2023 pessimistic    seal_time -1.1  streak -0.4  size +2.6  price_history +0.1  market +3.5  alpha158 -0.6
seal payoff        2024 optimistic     seal_time -0.5  streak -0.3  size +0.1  price_history +1.4  market +0.8  alpha158 +0.4
seal payoff        2024 neutral        seal_time -0.7  streak +0.3  size -0.1  price_history +1.4  market +0.2  alpha158 +0.6
seal payoff        2024 pessimistic    seal_time +0.6  streak +1.3  size -0.4  price_history +1.7  market -2.4  alpha158 +1.1
seal p_seal        2024 optimistic     seal_time +1.6  streak +0.9  size -1.0  price_history +1.8  market +1.6  alpha158 +0.5
seal p_seal        2024 neutral        seal_time +1.2  streak +0.9  size -2.0  price_history +1.8  market +0.3  alpha158 +1.9
seal p_seal        2024 pessimistic    seal_time +2.7  streak +0.9  size -3.7  price_history +1.9  market -2.7  alpha158 +2.4
seal payoff        2025 optimistic     seal_time +1.6  streak -0.1  size -0.8  price_history +1.7  market -1.4  alpha158 +1.1
seal payoff        2025 neutral        seal_time -0.2  streak +0.9  size +1.2  price_history +2.3  market -0.5  alpha158 +1.3
seal payoff        2025 pessimistic    seal_time +0.5  streak +1.3  size +3.4  price_history +2.2  market +5.2  alpha158 +0.3
seal p_seal        2025 optimistic     seal_time +3.0  streak +0.3  size -3.8  price_history +0.3  market +0.7  alpha158 -0.9
seal p_seal        2025 neutral        seal_time -0.9  streak -0.9  size -1.4  price_history -1.6  market +0.5  alpha158 -0.2
seal p_seal        2025 pessimistic    seal_time -2.0  streak -1.1  size +4.2  price_history -4.3  market +0.3  alpha158 +1.2
hold next_intraday 2023 gain_over_open seal_quality +6.2  streak +1.3  size +1.1  price_history +0.0  market +0.5  alpha158 -0.7
hold next_intraday 2024 gain_over_open seal_quality +2.7  streak +0.8  size +1.0  price_history +1.4  market -0.1  alpha158 +2.8
hold next_intraday 2025 gain_over_open seal_quality +2.4  streak -1.9  size -0.3  price_history -0.1  market -0.8  alpha158 +1.4
```

### decision_c2_002

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
full model: selection value of each rule (z); share of w at 0 or 1; mean w
2023  threshold +0.1217 (z +14.1)  proportional +0.0290 (z +12.6)  winsor (z +12.9)  | at bounds 0.00  mean w 0.48
2024  threshold +0.2559 (z  +3.7)  proportional +0.0642 (z  +3.6)  winsor (z  +3.5)  | at bounds 0.00  mean w 0.48
2025  threshold +0.1531 (z  +7.8)  proportional +0.0439 (z  +9.7)  winsor (z  +9.7)  | at bounds 0.00  mean w 0.45

edits: z of the daily gain from keeping a feature group, by layer
2023 forecast            seal_quality +6.3  streak -1.0  size +1.7  price_history -0.1  market -0.9  alpha158 -1.6
2023 threshold           seal_quality +6.2  streak +1.3  size +0.7  price_history -0.0  market +1.6  alpha158 -0.6
2023 proportional        seal_quality +8.4  streak +1.3  size +1.1  price_history +2.1  market -0.4  alpha158 -2.1
2023 proportional_winsor seal_quality +8.2  streak +1.0  size +0.8  price_history +2.0  market -0.6  alpha158 -1.9
2024 forecast            seal_quality +1.8  streak -1.0  size -0.6  price_history -1.9  market -1.8  alpha158 +3.1
2024 threshold           seal_quality +1.9  streak +0.8  size +0.8  price_history +1.5  market -0.2  alpha158 +3.1
2024 proportional        seal_quality +2.4  streak +1.9  size +0.9  price_history +1.8  market +1.2  alpha158 +2.4
2024 proportional_winsor seal_quality +2.3  streak +1.8  size +0.8  price_history +1.7  market +1.2  alpha158 +2.5
2025 forecast            seal_quality +3.3  streak +1.5  size -0.4  price_history +1.0  market -0.6  alpha158 +3.1
2025 threshold           seal_quality +2.9  streak -2.4  size -1.6  price_history -1.1  market -1.1  alpha158 +1.7
2025 proportional        seal_quality +7.2  streak -0.8  size +1.3  price_history +2.5  market +1.8  alpha158 +3.2
2025 proportional_winsor seal_quality +7.1  streak -0.6  size +1.4  price_history +2.8  market +1.9  alpha158 +3.1
```

### pilot_szmain_001

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
{"events": 54142, "days": 1455, "range": ["20200102", "20251231"], "by_year": {"2020": {"touched": 7871, "sealed": 5907}, "2021": {"touched": 9167, "sealed": 6983}, "2022": {"touched": 11652, "sealed": 8637}, "2023": {"touched": 5595, "sealed": 4094}, "2024": {"touched": 10488, "sealed": 7515}, "2025": {"touched": 9369, "sealed": 6886}}, "seeds": [0, 1, 2, 3, 4], "alpha158": true, "legacy": false, "contract": {"contract": "v2", "alias_rows_merged": {"daily": 1228, "stk_limit": 1238, "limit_list_d": 0}, "excluded": {"not_sh_sz": 876, "st_on_the_day": 41, "name_marked_st_or_delisting": 149}, "label_changes_by_year": {"2020": {"events": 21377, "raw_Z_closed_at_limit": 226, "raw_U_closed_below_limit": 0, "cont_changed": 45}, "2021": {"events": 20359, "raw_Z_closed_at_limit": 196, "raw_U_closed_below_limit": 0, "cont_changed": 43}, "2022": {"events": 21239, "raw_Z_closed_at_limit": 109, "raw_U_closed_below_limit": 0, "cont_changed": 27}, "2023": {"events": 12124, "raw_Z_closed_at_limit": 49, "raw_U_closed_below_limit": 0, "cont_changed": 11}, "2024": {"events": 24136, "raw_Z_closed_at_limit": 241, "raw_U_closed_below_limit": 0, "cont_changed": 72}, "2025": {"events": 21054, "raw_Z_closed_at_limit": 96, "raw_U_closed_below_limit": 0, "cont_changed": 28}}, "price_only_by_year": {"2020": {"closed_at_limit": 168, "closed_below_limit": 1851, "mean_close_vs_limit_when_below": -0.03645621202824109, "mean_return_limit_price_to_next_open_when_below": -0.04401371368234122}, "2021": {"closed_at_limit": 238, "closed_below_limit": 1530, "mean_close_vs_limit_when_below": -0.04216143173995786, "mean_return_limit_price_to_next_open_when_below": -0.05218574339495092}, "2022": {"closed_at_limit": 13, "closed_below_limit": 1528, "mean_close_vs_limit_when_below": -0.048498315454969944, "mean_return_limit_price_to_next_open_when_below": -0.05990196719561999}, "2023": {"closed_at_limit": 9, "closed_below_limit": 908, "mean_close_vs_limit_when_below": -0.04638248783050199, "mean_return_limit_price_to_next_open_when_below": -0.056662762165292944}, "2024": {"closed_at_limit": 193, "closed_below_limit": 3266, "mean_close_vs_limit_when_below": -0.04294936362427146, "mean_return_limit_price_to_next_open_when_below": -0.047075664688215196}, "2025": {"closed_at_limit": 16, "closed_below_limit": 983, "mean_close_vs_limit_when_below": -0.05183981112994943, "mean_return_limit_price_to_next_open_when_below": -0.06552417894095154}}, "market": {"name": "szmain", "kept": 54142, "dropped_other_board": 66014, "dropped_not_10pct_limit": 133}}}

task label year  events  mean   base    strong  headroom   z    | null MDE80 | AUC base/strong or top-fifth
seal bin  2023    5595  +0.732  0.5823  0.5698  +0.0125   +4.5 | 0.0021     | 0.504 / 0.600
seal ret  2023    5595  +0.000  0.9998  0.9540  +0.0457   +4.6 | 0.0065     | +0.0158
seal bin  2024   10488  +0.717  0.5970  0.5891  +0.0079   +1.8 | 0.0029     | 0.537 / 0.596
seal ret  2024   10488  +0.003  1.0112  0.9794  +0.0319   +2.8 | 0.0170     | +0.0121
seal bin  2025    9369  +0.735  0.5776  0.5675  +0.0102   +4.2 | 0.0016     | 0.522 / 0.596
seal ret  2025    9369  +0.001  0.9997  0.9561  +0.0436   +6.0 | 0.0038     | +0.0158
hold bin  2023    4094  +0.216  0.5018  0.4624  +0.0394   +7.0 | 0.0025     | 0.675 / 0.733
hold ret  2023    4094  +0.021  0.9223  0.7004  +0.2219   +9.0 | 0.0065     | +0.0348
hold bin  2024    7515  +0.263  0.5551  0.5287  +0.0264   +2.3 | 0.0039     | 0.629 / 0.684
hold ret  2024    7515  +0.028  0.9375  0.7153  +0.2222   +4.6 | 0.0103     | +0.0389
hold bin  2025    6886  +0.245  0.5345  0.4941  +0.0404  +11.1 | 0.0016     | 0.659 / 0.718
hold ret  2025    6886  +0.022  0.9393  0.7559  +0.1834  +10.0 | 0.0041     | +0.0319

edits (remove one feature group): gain of keeping it, z; one test year each
seal bin 2023  seal_time +0.0013 (z +2.1)  streak +0.0003 (z +1.3)  size +0.0014 (z +2.6)  price_history +0.0004 (z +0.4)  market -0.0004 (z -0.4)  alpha158 +0.0048 (z +3.1)
seal ret 2023  seal_time +0.0012 (z +0.8)  streak +0.0003 (z +0.4)  size +0.0017 (z +1.4)  price_history +0.0001 (z +0.1)  market +0.0021 (z +1.3)  alpha158 +0.0075 (z +2.4)
seal bin 2024  seal_time +0.0024 (z +3.3)  streak -0.0000 (z -0.2)  size +0.0011 (z +1.3)  price_history +0.0014 (z +2.3)  market +0.0002 (z +0.5)  alpha158 +0.0074 (z +2.0)
seal ret 2024  seal_time -0.0028 (z -0.5)  streak -0.0018 (z -0.9)  size +0.0001 (z +0.1)  price_history +0.0033 (z +1.2)  market +0.0081 (z +1.6)  alpha158 +0.0207 (z +1.0)
seal bin 2025  seal_time +0.0016 (z +2.3)  streak -0.0003 (z -1.6)  size +0.0005 (z +0.9)  price_history +0.0010 (z +2.5)  market -0.0003 (z -0.7)  alpha158 +0.0024 (z +2.0)
seal ret 2025  seal_time +0.0027 (z +1.7)  streak +0.0002 (z +0.4)  size +0.0017 (z +2.2)  price_history +0.0008 (z +0.7)  market -0.0015 (z -0.8)  alpha158 +0.0036 (z +1.5)
hold bin 2023  seal_quality +0.0017 (z +1.0)  streak -0.0001 (z -0.2)  size +0.0030 (z +3.0)  price_history -0.0005 (z -1.6)  market +0.0003 (z +0.6)  alpha158 -0.0001 (z -0.1)
hold ret 2023  seal_quality +0.0620 (z +5.9)  streak +0.0013 (z +1.9)  size +0.0102 (z +4.8)  price_history -0.0002 (z -0.2)  market +0.0066 (z +3.1)  alpha158 -0.0004 (z -0.1)
hold bin 2024  seal_quality +0.0057 (z +1.4)  streak +0.0011 (z +1.3)  size +0.0005 (z +0.4)  price_history +0.0007 (z +1.9)  market +0.0004 (z +0.5)  alpha158 +0.0023 (z +1.5)
hold ret 2024  seal_quality +0.0373 (z +0.8)  streak -0.0007 (z -0.4)  size +0.0084 (z +3.3)  price_history +0.0010 (z +0.9)  market +0.0482 (z +1.8)  alpha158 +0.0039 (z +1.5)
hold bin 2025  seal_quality +0.0087 (z +6.1)  streak +0.0011 (z +3.9)  size +0.0012 (z +2.1)  price_history +0.0001 (z +0.5)  market -0.0001 (z -0.2)  alpha158 +0.0033 (z +3.0)
hold ret 2025  seal_quality +0.0547 (z +6.9)  streak +0.0012 (z +2.2)  size +0.0057 (z +2.6)  price_history +0.0004 (z +0.7)  market +0.0072 (z +1.8)  alpha158 -0.0005 (z -0.2)
```

### decision_szmain_001

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
{"events": 54222, "settled_after_suspension": 80, "seeds": [0, 1, 2, 3, 4], "cost": 0.002, "quantile": 0.8, "contract": {"contract": "v2", "alias_rows_merged": {"daily": 1228, "stk_limit": 1238, "limit_list_d": 0}, "excluded": {"not_sh_sz": 879, "st_on_the_day": 42, "name_marked_st_or_delisting": 149}, "label_changes_by_year": {"2020": {"events": 21415, "raw_Z_closed_at_limit": 226, "raw_U_closed_below_limit": 0, "cont_changed": 46}, "2021": {"events": 20398, "raw_Z_closed_at_limit": 196, "raw_U_closed_below_limit": 0, "cont_changed": 43}, "2022": {"events": 21273, "raw_Z_closed_at_limit": 109, "raw_U_closed_below_limit": 0, "cont_changed": 27}, "2023": {"events": 12138, "raw_Z_closed_at_limit": 49, "raw_U_closed_below_limit": 0, "cont_changed": 11}, "2024": {"events": 24163, "raw_Z_closed_at_limit": 241, "raw_U_closed_below_limit": 0, "cont_changed": 72}, "2025": {"events": 21101, "raw_Z_closed_at_limit": 96, "raw_U_closed_below_limit": 0, "cont_changed": 30}}, "price_only_by_year": {"2020": {"closed_at_limit": 168, "closed_below_limit": 1851, "mean_close_vs_limit_when_below": -0.03645621202824109, "mean_return_limit_price_to_next_open_when_below": -0.04401371368234122}, "2021": {"closed_at_limit": 238, "closed_below_limit": 1530, "mean_close_vs_limit_when_below": -0.04216143173995786, "mean_return_limit_price_to_next_open_when_below": -0.05218574339495092}, "2022": {"closed_at_limit": 13, "closed_below_limit": 1528, "mean_close_vs_limit_when_below": -0.048498315454969944, "mean_return_limit_price_to_next_open_when_below": -0.05990196719561999}, "2023": {"closed_at_limit": 9, "closed_below_limit": 908, "mean_close_vs_limit_when_below": -0.04638248783050199, "mean_return_limit_price_to_next_open_when_below": -0.056662762165292944}, "2024": {"closed_at_limit": 193, "closed_below_limit": 3266, "mean_close_vs_limit_when_below": -0.04294936362427146, "mean_return_limit_price_to_next_open_when_below": -0.047075664688215196}, "2025": {"closed_at_limit": 16, "closed_below_limit": 983, "mean_close_vs_limit_when_below": -0.05183981112994943, "mean_return_limit_price_to_next_open_when_below": -0.06552417894095154}}, "market": {"name": "szmain", "kept": 54222, "dropped_other_board": 66133, "dropped_not_10pct_limit": 133}}}

full model: mean daily selection value (z), mean daily P&L (z), orders per seed, fill rate, net payoff per fill
seal payoff  2023 optimistic   sel +0.0648 (z  +5.3)  P&L +0.0601 (z  +4.4)  orders    619  fill 1.00  per fill +0.0235  | sel null MDE80 0.0086
seal payoff  2023 neutral      sel +0.0134 (z  +2.3)  P&L -0.0039 (z  -0.6)  orders    619  fill 0.65  per fill -0.0024  | sel null MDE80 0.0076
seal payoff  2023 pessimistic  sel +0.0027 (z  +0.5)  P&L -0.0327 (z  -5.4)  orders    619  fill 0.40  per fill -0.0316  | sel null MDE80 0.0074
seal p_seal  2023 optimistic   sel +0.0378 (z  +4.4)  P&L +0.0346 (z  +3.6)  orders    422  fill 1.00  per fill +0.0199  | sel null MDE80 0.0090
seal p_seal  2023 neutral      sel +0.0102 (z  +3.3)  P&L -0.0016 (z  -0.5)  orders    422  fill 0.68  per fill -0.0014  | sel null MDE80 0.0066
seal p_seal  2023 pessimistic  sel +0.0082 (z  +2.6)  P&L -0.0159 (z  -4.9)  orders    422  fill 0.37  per fill -0.0249  | sel null MDE80 0.0060
seal payoff  2024 optimistic   sel +0.1433 (z  +3.5)  P&L +0.1557 (z  +2.8)  orders   3780  fill 1.00  per fill +0.0100  | sel null MDE80 0.0461
seal payoff  2024 neutral      sel +0.0506 (z  +1.5)  P&L -0.0278 (z  -0.8)  orders   3780  fill 0.81  per fill -0.0022  | sel null MDE80 0.0459
seal payoff  2024 pessimistic  sel +0.0264 (z  +0.9)  P&L -0.1784 (z  -5.4)  orders   3780  fill 0.55  per fill -0.0206  | sel null MDE80 0.0430
seal p_seal  2024 optimistic   sel +0.1205 (z  +3.2)  P&L +0.1329 (z  +2.9)  orders   3789  fill 1.00  per fill +0.0085  | sel null MDE80 0.0245
seal p_seal  2024 neutral      sel +0.0418 (z  +1.3)  P&L -0.0367 (z  -1.3)  orders   3789  fill 0.81  per fill -0.0029  | sel null MDE80 0.0219
seal p_seal  2024 pessimistic  sel +0.0313 (z  +0.9)  P&L -0.1739 (z  -7.1)  orders   3789  fill 0.50  per fill -0.0224  | sel null MDE80 0.0207
seal payoff  2025 optimistic   sel +0.1208 (z  +8.0)  P&L +0.1136 (z  +7.1)  orders   1288  fill 1.00  per fill +0.0214  | sel null MDE80 0.0105
seal payoff  2025 neutral      sel +0.0250 (z  +3.0)  P&L -0.0083 (z  -1.1)  orders   1288  fill 0.66  per fill -0.0024  | sel null MDE80 0.0093
seal payoff  2025 pessimistic  sel +0.0053 (z  +0.8)  P&L -0.0644 (z  -8.4)  orders   1288  fill 0.42  per fill -0.0292  | sel null MDE80 0.0082
seal p_seal  2025 optimistic   sel +0.0679 (z  +5.6)  P&L +0.0627 (z  +5.0)  orders    939  fill 1.00  per fill +0.0162  | sel null MDE80 0.0129
seal p_seal  2025 neutral      sel +0.0147 (z  +2.4)  P&L -0.0095 (z  -1.7)  orders    939  fill 0.70  per fill -0.0035  | sel null MDE80 0.0089
seal p_seal  2025 pessimistic  sel +0.0121 (z  +2.3)  P&L -0.0387 (z  -6.3)  orders    939  fill 0.39  per fill -0.0258  | sel null MDE80 0.0080
hold intraday 2023              sel +0.0520 (z  +8.9)  gain over open +0.0186 (z  +2.9)  kept 0.40  intraday all -0.0049 kept +0.0027 | sel null MDE80 0.0099
hold intraday 2024              sel +0.1325 (z  +3.9)  gain over open +0.0595 (z  +1.0)  kept 0.45  intraday all -0.0053 kept +0.0043 | sel null MDE80 0.0183
hold intraday 2025              sel +0.0620 (z  +6.9)  gain over open +0.0210 (z  +1.6)  kept 0.31  intraday all -0.0046 kept +0.0024 | sel null MDE80 0.0126

edits (sel): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +0.5  streak +0.9  size +0.4  price_history +0.9  market -0.4  alpha158 +0.4
seal payoff        2023 neutral        seal_time +0.2  streak +1.2  size +1.4  price_history +0.5  market +0.6  alpha158 +0.8
seal payoff        2023 pessimistic    seal_time +0.9  streak +1.1  size +1.9  price_history +0.3  market +1.3  alpha158 +0.7
seal p_seal        2023 optimistic     seal_time +0.3  streak -3.6  size +0.0  price_history -0.1  market -4.2  alpha158 +1.0
seal p_seal        2023 neutral        seal_time -0.2  streak -1.4  size +0.8  price_history +0.1  market -1.9  alpha158 +0.7
seal p_seal        2023 pessimistic    seal_time +0.4  streak -1.1  size +1.5  price_history -0.2  market -0.9  alpha158 +1.1
seal payoff        2024 optimistic     seal_time +0.4  streak -1.9  size +0.3  price_history +0.1  market +2.3  alpha158 +1.0
seal payoff        2024 neutral        seal_time -0.5  streak -2.7  size -0.0  price_history -0.1  market +2.9  alpha158 +1.0
seal payoff        2024 pessimistic    seal_time -1.1  streak -2.1  size +0.5  price_history -0.5  market +2.7  alpha158 +1.1
seal p_seal        2024 optimistic     seal_time +2.9  streak +1.2  size -0.9  price_history +2.3  market +0.3  alpha158 +2.0
seal p_seal        2024 neutral        seal_time +1.8  streak +0.0  size -0.9  price_history +2.0  market -0.2  alpha158 +2.4
seal p_seal        2024 pessimistic    seal_time +1.0  streak +0.4  size -0.6  price_history +1.7  market -0.5  alpha158 +2.0
seal payoff        2025 optimistic     seal_time +0.3  streak +2.1  size +0.5  price_history +2.0  market -0.7  alpha158 +1.7
seal payoff        2025 neutral        seal_time -0.5  streak +2.5  size +0.7  price_history +2.7  market -1.5  alpha158 +3.0
seal payoff        2025 pessimistic    seal_time -0.2  streak +1.9  size +0.0  price_history +1.8  market -1.1  alpha158 +2.3
seal p_seal        2025 optimistic     seal_time +2.6  streak +0.8  size -4.5  price_history +3.2  market +2.4  alpha158 -0.3
seal p_seal        2025 neutral        seal_time +0.3  streak +1.1  size -2.6  price_history +2.5  market +1.5  alpha158 +0.1
seal p_seal        2025 pessimistic    seal_time +0.7  streak +1.9  size -1.4  price_history +2.6  market +1.4  alpha158 +1.5
hold next_intraday 2023 gain_over_open seal_quality +2.7  streak -1.4  size -2.7  price_history +0.1  market -1.7  alpha158 -1.0
hold next_intraday 2024 gain_over_open seal_quality +1.4  streak -0.2  size +0.2  price_history +1.0  market -0.7  alpha158 +2.9
hold next_intraday 2025 gain_over_open seal_quality +1.4  streak +0.3  size -1.1  price_history +0.3  market -1.2  alpha158 +2.6

edits (sel_winsor): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +0.5  streak +0.9  size +0.2  price_history +0.8  market -0.4  alpha158 +0.2
seal payoff        2023 neutral        seal_time +0.2  streak +1.1  size +1.2  price_history +0.3  market +0.6  alpha158 +0.7
seal payoff        2023 pessimistic    seal_time +1.0  streak +1.0  size +1.8  price_history +0.2  market +1.3  alpha158 +0.6
seal p_seal        2023 optimistic     seal_time +0.3  streak -3.7  size -0.0  price_history -0.1  market -4.2  alpha158 +0.9
seal p_seal        2023 neutral        seal_time -0.2  streak -1.5  size +0.8  price_history +0.0  market -2.0  alpha158 +0.5
seal p_seal        2023 pessimistic    seal_time +0.4  streak -1.2  size +1.5  price_history -0.2  market -1.0  alpha158 +0.9
seal payoff        2024 optimistic     seal_time +0.5  streak -1.8  size +0.3  price_history +0.1  market +2.2  alpha158 +0.9
seal payoff        2024 neutral        seal_time -0.5  streak -2.7  size -0.1  price_history -0.1  market +2.8  alpha158 +0.9
seal payoff        2024 pessimistic    seal_time -1.0  streak -2.0  size +0.4  price_history -0.5  market +2.6  alpha158 +1.0
seal p_seal        2024 optimistic     seal_time +2.9  streak +1.3  size -0.7  price_history +2.4  market +0.4  alpha158 +2.0
seal p_seal        2024 neutral        seal_time +1.8  streak +0.2  size -0.7  price_history +2.1  market -0.2  alpha158 +2.4
seal p_seal        2024 pessimistic    seal_time +1.1  streak +0.5  size -0.4  price_history +1.8  market -0.4  alpha158 +2.0
seal payoff        2025 optimistic     seal_time +0.4  streak +2.0  size +0.5  price_history +2.0  market -0.6  alpha158 +1.6
seal payoff        2025 neutral        seal_time -0.4  streak +2.5  size +0.7  price_history +2.8  market -1.4  alpha158 +2.9
seal payoff        2025 pessimistic    seal_time -0.0  streak +1.8  size +0.0  price_history +1.8  market -0.9  alpha158 +2.1
seal p_seal        2025 optimistic     seal_time +2.6  streak +0.8  size -4.5  price_history +3.2  market +2.5  alpha158 -0.5
seal p_seal        2025 neutral        seal_time +0.3  streak +1.1  size -2.6  price_history +2.6  market +1.6  alpha158 -0.2
seal p_seal        2025 pessimistic    seal_time +0.8  streak +1.9  size -1.3  price_history +2.7  market +1.6  alpha158 +1.2
hold next_intraday 2023 gain_over_open seal_quality +2.6  streak -1.4  size -2.6  price_history -0.0  market -1.6  alpha158 -1.0
hold next_intraday 2024 gain_over_open seal_quality +1.3  streak -0.2  size +0.1  price_history +0.8  market -0.8  alpha158 +2.9
hold next_intraday 2025 gain_over_open seal_quality +1.3  streak +0.3  size -1.1  price_history +0.5  market -1.2  alpha158 +2.6

edits (pnl): z of the daily gain from keeping a feature group
seal payoff        2023 optimistic     seal_time +0.5  streak +0.6  size +0.4  price_history +0.9  market -0.4  alpha158 +0.3
seal payoff        2023 neutral        seal_time +0.3  streak +0.1  size +1.1  price_history +0.5  market +0.7  alpha158 +0.6
seal payoff        2023 pessimistic    seal_time +1.1  streak -1.0  size +1.4  price_history +0.4  market +1.4  alpha158 +0.3
seal p_seal        2023 optimistic     seal_time +0.2  streak -3.1  size +0.1  price_history -0.1  market -3.5  alpha158 +1.2
seal p_seal        2023 neutral        seal_time -0.7  streak +0.6  size +1.3  price_history +0.1  market +0.8  alpha158 +1.3
seal p_seal        2023 pessimistic    seal_time -0.7  streak +3.2  size +2.9  price_history -0.1  market +4.8  alpha158 +2.4
seal payoff        2024 optimistic     seal_time +0.3  streak -1.5  size +0.2  price_history +0.0  market +1.7  alpha158 +0.9
seal payoff        2024 neutral        seal_time -0.1  streak -1.0  size +0.8  price_history +0.3  market +1.4  alpha158 +1.6
seal payoff        2024 pessimistic    seal_time +0.0  streak +0.7  size +2.9  price_history +1.3  market -0.4  alpha158 +2.3
seal p_seal        2024 optimistic     seal_time +3.3  streak +1.1  size -1.0  price_history +2.4  market +0.5  alpha158 +2.0
seal p_seal        2024 neutral        seal_time +2.7  streak +0.8  size -1.8  price_history +2.8  market -1.1  alpha158 +2.1
seal p_seal        2024 pessimistic    seal_time +2.8  streak +2.7  size -2.5  price_history +4.0  market -2.5  alpha158 +1.4
seal payoff        2025 optimistic     seal_time +0.3  streak +1.8  size +0.3  price_history +1.9  market -0.7  alpha158 +1.5
seal payoff        2025 neutral        seal_time -0.5  streak +1.0  size -0.2  price_history +2.0  market -1.4  alpha158 +1.5
seal payoff        2025 pessimistic    seal_time -0.2  streak -1.6  size -2.0  price_history -0.3  market -0.7  alpha158 -1.1
seal p_seal        2025 optimistic     seal_time +2.3  streak +0.6  size -4.0  price_history +3.0  market +2.3  alpha158 -0.4
seal p_seal        2025 neutral        seal_time -1.3  streak -0.1  size -0.5  price_history +1.3  market +0.9  alpha158 -0.2
seal p_seal        2025 pessimistic    seal_time -3.4  streak -1.1  size +3.7  price_history -0.8  market -0.2  alpha158 +0.7
hold next_intraday 2023 gain_over_open seal_quality +2.8  streak -1.3  size -1.9  price_history +0.1  market -2.4  alpha158 -1.6
hold next_intraday 2024 gain_over_open seal_quality +1.4  streak +0.3  size +0.1  price_history +1.2  market -1.2  alpha158 +3.2
hold next_intraday 2025 gain_over_open seal_quality +0.6  streak +0.3  size -0.3  price_history +0.8  market -1.6  alpha158 +1.8
```

### decision_szmain_002

```text
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
/root/mambaforge/envs/mamba_qlib_26/lib/python3.10/site-packages/pandas/core/arraylike.py:402: RuntimeWarning: invalid value encountered in expm1
  result = getattr(ufunc, method)(*inputs, **kwargs)
full model: selection value of each rule (z); share of w at 0 or 1; mean w
2023  threshold +0.0520 (z  +8.9)  proportional +0.0120 (z  +8.4)  winsor (z  +8.5)  | at bounds 0.00  mean w 0.47
2024  threshold +0.1325 (z  +3.9)  proportional +0.0305 (z  +3.7)  winsor (z  +3.7)  | at bounds 0.00  mean w 0.48
2025  threshold +0.0620 (z  +6.9)  proportional +0.0167 (z  +8.9)  winsor (z  +9.0)  | at bounds 0.00  mean w 0.45

edits: z of the daily gain from keeping a feature group, by layer
2023 forecast            seal_quality +3.8  streak +0.9  size -1.6  price_history +0.2  market -1.9  alpha158 -0.4
2023 threshold           seal_quality +2.7  streak -1.4  size -2.7  price_history +0.1  market -1.7  alpha158 -1.0
2023 proportional        seal_quality +4.4  streak +1.8  size -2.8  price_history -0.9  market -0.4  alpha158 -1.8
2023 proportional_winsor seal_quality +4.4  streak +1.8  size -3.2  price_history -0.9  market -0.4  alpha158 -1.7
2024 forecast            seal_quality +1.5  streak -1.0  size -0.4  price_history +0.6  market -0.1  alpha158 +2.6
2024 threshold           seal_quality +1.4  streak -0.2  size +0.2  price_history +1.0  market -0.7  alpha158 +2.9
2024 proportional        seal_quality +1.7  streak -2.0  size -0.9  price_history -1.5  market +1.3  alpha158 +1.4
2024 proportional_winsor seal_quality +1.6  streak -1.9  size -1.0  price_history -1.6  market +1.3  alpha158 +1.3
2025 forecast            seal_quality +0.6  streak -0.5  size -0.5  price_history -1.1  market -1.1  alpha158 +2.7
2025 threshold           seal_quality +1.4  streak +0.3  size -1.1  price_history +0.3  market -1.2  alpha158 +2.6
2025 proportional        seal_quality +4.5  streak +2.5  size -2.4  price_history +1.6  market +1.3  alpha158 +2.1
2025 proportional_winsor seal_quality +4.3  streak +2.3  size -2.8  price_history +1.5  market +1.2  alpha158 +2.1
```
