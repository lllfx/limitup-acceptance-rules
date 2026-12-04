# 阶段 C 列顺序重核原始输出

源提交：`8512bffabc3f2f04c8beeacc7606fe9ba079198c`。退出码：0。沿原账本路径重核，不生成新的提议。

## stdout

```text
{
 "root": "R2",
 "feature_sets": 788,
 "aliased_feature_sets": 8,
 "refit_all": false,
 "totals": {
  "proposals": 830,
  "touched": 105,
  "verdict_changes": {
   "F": 0,
   "naive": 3,
   "ttest": 2,
   "sign": 7
  },
  "adoption_changes": 1
 },
 "rule_F_runs_moved_llm": {
  "stored": 0,
  "corrected": 0,
  "runs": 10
 },
 "rule_F_runs_moved_random": {
  "stored": 0,
  "corrected": 0,
  "runs": 10
 }
}
loop_R2_llm_2 {"touched": 10, "verdict_changes": [{"round": 2, "index": 5, "rule": "ttest", "stored": false, "stored_lower95": -0.00021085251131684044, "corrected_lower95": 6.228446716628278e-05}], "adoption_changes": []} {}
loop_R2_llm_3 {"touched": 19, "verdict_changes": [{"round": 4, "index": 2, "rule": "sign", "stored": false, "stored_lower95": 9.505327451904964e-05, "corrected_lower95": 0.0001227425845563427}, {"round": 4, "index": 5, "rule": "sign", "stored": false, "stored_lower95": -0.000898109804326325, "corrected_lower95": -0.0009498462658624114}, {"round": 4, "index": 6, "rule": "sign", "stored": false, "stored_lower95": -0.0003401962003450472, "corrected_lower95": -0.00037938685102518305}], "adoption_changes": [{"round": 3, "stored": 0, "corrected": 5}]} {}
loop_R2_llm_6 {"touched": 18, "verdict_changes": [{"round": 2, "index": 2, "rule": "sign", "stored": false, "stored_lower95": -0.00021085251131684044, "corrected_lower95": -0.0005414931288584181}, {"round": 3, "index": 2, "rule": "sign", "stored": true, "stored_lower95": -0.001714444124570094, "corrected_lower95": -0.0012291006068172604}, {"round": 3, "index": 7, "rule": "sign", "stored": true, "stored_lower95": -0.0005698141867469063, "corrected_lower95": -0.000877940809603952}], "adoption_changes": []} {}
loop_R2_llm_8 {"touched": 9, "verdict_changes": [{"round": 2, "index": 1, "rule": "sign", "stored": false, "stored_lower95": -0.003235669916501304, "corrected_lower95": -0.0017881122502739816}, {"round": 2, "index": 3, "rule": "naive", "stored": false, "stored_lower95": -0.0011443717282448404, "corrected_lower95": -6.854701530680212e-06}, {"round": 2, "index": 5, "rule": "naive", "stored": false, "stored_lower95": -0.0005786165658953465, "corrected_lower95": -0.000532678208803782}, {"round": 2, "index": 6, "rule": "naive", "stored": false, "stored_lower95": -0.0012624643893124625, "corrected_lower95": -0.0007619728285182916}, {"round": 2, "index": 7, "rule": "ttest", "stored": false, "stored_lower95": -0.00017839026717007865, "corrected_lower95": -8.598784273381539e-05}], "adoption_changes": []} {}

```

## stderr

```text

```
