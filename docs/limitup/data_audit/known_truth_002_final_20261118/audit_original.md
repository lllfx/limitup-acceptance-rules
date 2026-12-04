# audit_original

```text
run                     ret valid   USD  deployed head moved (F naive ttest sign)
loop_R1_planted00_0      48    48  0.00  no no no yes
loop_R1_planted00_1      48    48  0.00  no yes no no
loop_R1_planted00_2      48    48  0.00  no no no no
loop_R1_planted00_3      48    48  0.00  no no no yes
loop_R1_planted00_4      48    48  0.00  no yes no no
loop_R1_planted00_5      48    48  0.00  no no no no
loop_R1_planted00_6      48    48  0.00  no no no no
loop_R1_planted00_7      48    48  0.00  no yes no no
loop_R1_planted00_8      48    48  0.00  no no no no
loop_R1_planted00_9      48    48  0.00  no yes no no
loop_R1_planted10_0      48    48  0.00  no yes yes yes
loop_R1_planted10_1      48    48  0.00  yes yes yes yes
loop_R1_planted10_2      48    48  0.00  yes yes yes yes
loop_R1_planted10_3      48    48  0.00  no yes yes yes
loop_R1_planted10_4      48    48  0.00  yes yes yes yes
loop_R1_planted10_5      48    48  0.00  yes yes yes yes
loop_R1_planted10_6      48    48  0.00  no yes yes yes
loop_R1_planted10_7      48    48  0.00  yes yes yes yes
loop_R1_planted10_8      48    48  0.00  yes yes yes yes
loop_R1_planted10_9      48    48  0.00  no yes yes yes
loop_R1_planted20_0      48    48  0.00  yes yes yes yes
loop_R1_planted20_1      48    48  0.00  yes yes yes yes
loop_R1_planted20_2      48    48  0.00  yes yes yes yes
loop_R1_planted20_3      48    48  0.00  yes yes yes yes
loop_R1_planted20_4      48    48  0.00  yes yes yes yes
loop_R1_planted20_5      48    48  0.00  yes yes yes yes
loop_R1_planted20_6      48    48  0.00  yes yes yes yes
loop_R1_planted20_7      48    48  0.00  yes yes yes yes
loop_R1_planted20_8      48    48  0.00  yes yes yes yes
loop_R1_planted20_9      48    48  0.00  yes yes yes yes
loop_R2_planted00_0      48    48  0.00  no yes no no
loop_R2_planted00_1      48    48  0.00  no yes no no
loop_R2_planted00_2      48    48  0.00  no yes no no
loop_R2_planted00_3      48    48  0.00  no yes no no
loop_R2_planted00_4      48    48  0.00  no yes no no
loop_R2_planted00_5      48    48  0.00  no yes no no
loop_R2_planted00_6      48    48  0.00  no yes no no
loop_R2_planted00_7      48    48  0.00  no yes no no
loop_R2_planted00_8      48    48  0.00  no yes no no
loop_R2_planted00_9      48    48  0.00  no yes no no
loop_R2_planted10_0      48    48  0.00  no yes yes yes
loop_R2_planted10_1      48    48  0.00  yes yes yes yes
loop_R2_planted10_2      48    48  0.00  no yes yes yes
loop_R2_planted10_3      48    48  0.00  no yes yes yes
loop_R2_planted10_4      48    48  0.00  no yes yes yes
loop_R2_planted10_5      48    48  0.00  yes yes yes yes
loop_R2_planted10_6      48    48  0.00  no yes yes yes
loop_R2_planted10_7      48    48  0.00  no yes yes yes
loop_R2_planted10_8      48    48  0.00  no yes yes yes
loop_R2_planted10_9      48    48  0.00  no yes yes yes
loop_R2_planted20_0      48    48  0.00  yes yes yes yes
loop_R2_planted20_1      48    48  0.00  yes yes yes yes
loop_R2_planted20_2      48    48  0.00  yes yes yes yes
loop_R2_planted20_3      48    48  0.00  yes yes yes yes
loop_R2_planted20_4      48    48  0.00  yes yes yes yes
loop_R2_planted20_5      48    48  0.00  yes yes yes yes
loop_R2_planted20_6      48    48  0.00  yes yes yes yes
loop_R2_planted20_7      48    48  0.00  yes yes yes yes
loop_R2_planted20_8      48    48  0.00  yes yes yes yes
loop_R2_planted20_9      48    48  0.00  yes yes yes yes
Traceback (most recent call last):
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/audit_loop.py", line 376, in <module>
    main()
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/audit_loop.py", line 366, in main
    level2(runs, args.table, args.cache, args.refit, args.seed)
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/audit_loop.py", line 240, in level2
    par, ch = load(b, p["parent"], years), load(b, p["parent"] + exprs, years)
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/audit_loop.py", line 198, in load
    mid, out = bench.model_id(exprs, seeds), {}
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/core.py", line 179, in model_id
    keys = [self.expr_column(e)[0] for e in exprs]      # column order matters: the model subsamples features by index
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/core.py", line 179, in <listcomp>
    keys = [self.expr_column(e)[0] for e in exprs]      # column order matters: the model subsamples features by index
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/core.py", line 142, in expr_column
    tree = dsl.parse(expr, self.allowed)
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/dsl.py", line 65, in parse
    check(tree, 0)
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/dsl.py", line 39, in check
    return check(node.body, depth)
  File "/tmp/recap_known_truth_c3c8526/experiments/limitup_loop/dsl.py", line 46, in check
    raise ExprError("unknown or forbidden column: %s" % node.id)
dsl.ExprError: unknown or forbidden column: zn_100

```

Exit code: 1
