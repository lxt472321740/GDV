#!/usr/bin/env bash
set -euo pipefail

BENCHMARK=${1:-mobileworld}
CONFIG=${2:-configs/gdv_default.yaml}

echo "[GDV] Running evaluation on ${BENCHMARK} using ${CONFIG}..."
python -m gdv.pipeline --config "${CONFIG}" --benchmark "${BENCHMARK}"
