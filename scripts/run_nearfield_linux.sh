#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
PYTHON="${RCWA_PYTHON:-.venv/bin/python}"
"$PYTHON" -m pytest tests/test_nearfield.py -q
"$PYTHON" -u -m rcwa_cv.validation.nearfield --output results/nearfield "$@"
"$PYTHON" -u -m rcwa_cv.validation.nearfield_cross --folder results/nearfield
