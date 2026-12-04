#!/bin/bash
# Generalization runs for one setting and root: ten random-proposer runs, then ten language-model runs (sequential).
#   bash run_setting.sh <hold|seal> <hgb|logit|lgbm|mlp|lgbm_cpu> <R1|R2> <events.parquet> <out root> <price-in> <price-out> <budget cap USD>
# Runs go to <out root>/<task>_<fit>/loop_<root>_<proposer>_<i>; the cache and the budget file are per setting and root.
set -euo pipefail
TASK=$1; FIT=$2; ROOT=$3; TABLE=$4; OUT=$5/${1}_${2}; PIN=$6; POUT=$7; CAP=$8
cd "$(dirname "$0")"
mkdir -p "$OUT"
python root_gate.py "$TABLE" "$OUT/cache" "$TASK" "$FIT" "$ROOT" --check-only
for P in random llm; do
  for i in 0 1 2 3 4 5 6 7 8 9; do
    python run_loop.py --table "$TABLE" --cache "$OUT/cache" --out "$OUT/loop_${ROOT}_${P}_$i" --task "$TASK" --fit "$FIT" \
      --root "$ROOT" --proposer "$P" --run-id "$i" --n-jobs "${N_JOBS:-16}" \
      --model claude-opus-5-5 --price-in "$PIN" --price-out "$POUT" --budget "$CAP" --budget-file "$OUT/budget_${ROOT}.json"
  done
done
