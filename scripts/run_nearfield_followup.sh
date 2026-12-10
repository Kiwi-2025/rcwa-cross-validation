#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p .runs/nearfield-followup
for case_id in B01 B05 C01 C05; do
    (
        set +e
        .venv/bin/python -u -m rcwa_cv.validation.nearfield_followup --case "$case_id" > ".runs/nearfield-followup/$case_id.log" 2>&1
        echo "$?" > ".runs/nearfield-followup/$case_id.exit"
    ) &
done
wait
