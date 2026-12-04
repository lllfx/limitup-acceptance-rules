#!/bin/bash
# Stage B or C: 10 language-model runs (sequential, shared budget file) and 10 random-proposer runs for one root.
#   bash run_stage.sh <R1|R2> <events.parquet> <out root> <price-in> <price-out>
# ANTHROPIC_API_KEY must be set in the environment. Existing run directories are never overwritten.
set -euo pipefail
ROOT=$1; TABLE=$2; OUT=$3; PIN=$4; POUT=$5
cd "$(dirname "$0")"
python test_loop.py
for i in 0 1 2 3 4 5 6 7 8 9; do
  python run_loop.py --table "$TABLE" --cache "$OUT/loop_cache" --out "$OUT/loop_${ROOT}_random_$i" \
    --root "$ROOT" --proposer random --run-id "$i" --n-jobs "${N_JOBS:-32}"
done
for i in 0 1 2 3 4 5 6 7 8 9; do
  python run_loop.py --table "$TABLE" --cache "$OUT/loop_cache" --out "$OUT/loop_${ROOT}_llm_$i" \
    --root "$ROOT" --proposer llm --run-id "$i" --n-jobs "${N_JOBS:-32}" \
    --model claude-opus-5-5 --price-in "$PIN" --price-out "$POUT" --budget 200 --budget-file "$OUT/loop_budget.json"
done
