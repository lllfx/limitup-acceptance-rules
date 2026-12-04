#!/bin/bash
# One lane of language-model runs, for running several lanes side by side. Each lane has its own budget file,
# so the cap is enforced per lane (give each lane a share of the total).
#   bash run_llm_lane.sh <R1|R2> <events.parquet> <out root> <price-in> <price-out> <lane budget USD> <run ids...>
set -euo pipefail
ROOT=$1; TABLE=$2; OUT=$3; PIN=$4; POUT=$5; CAP=$6; shift 6
cd "$(dirname "$0")"
for i in "$@"; do
  python run_loop.py --table "$TABLE" --cache "$OUT/loop_cache" --out "$OUT/loop_${ROOT}_llm_$i" \
    --root "$ROOT" --proposer llm --run-id "$i" --n-jobs "${N_JOBS:-24}" \
    --model claude-opus-5-5 --price-in "$PIN" --price-out "$POUT" --budget "$CAP" --budget-file "$OUT/loop_budget_lane_$1.json"
done
