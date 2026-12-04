#!/bin/bash
# Known-truth part 2: ten runs of the planted proposal stream for one root and one strength (hundredths; 0 = all null).
#   bash run_planted.sh <R1|R2> <strength> <events.parquet> <out root>
set -euo pipefail
ROOT=$1; PP=$2; TABLE=$3; OUT=$4
cd "$(dirname "$0")"
for i in 0 1 2 3 4 5 6 7 8 9; do
  python run_loop.py --table "$TABLE" --cache "$OUT/cache" --out "$OUT/loop_${ROOT}_planted$(printf %02d "$PP")_$i" \
    --root "$ROOT" --proposer planted --strength "$PP" --run-id "$i" --n-jobs "${N_JOBS:-16}"
done
