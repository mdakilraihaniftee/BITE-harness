#!/usr/bin/env bash
# Additional Phase 2 launcher: smoke | development | heldout | supporting | full | verify
# CPU only. No GPU, network, paid service or live tool execution.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
python_bin="${PARSEC_PYTHON:-.venv/bin/python}"
out="${PARSEC_CAPACITY2_OUT:-outputs/parsec_vl/icaps2027-capacity/additional-phase2-reproduction}"
export PYTHONPATH="${PARSEC_ORTOOLS_PATH:-/tmp/parsec-budgeted-ortools}${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
mode="${1:-smoke}"
shift || true
case "$mode" in
    smoke)
        exec "$python_bin" scripts/parsec.py research capacity phase2 smoke \
            --out "${PARSEC_CAPACITY2_SMOKE:-$out-smoke}" "$@" ;;
    development|heldout|supporting)
        exec "$python_bin" scripts/parsec.py research capacity phase2 "$mode" --out "$out" "$@" ;;
    full)
        exec timeout --signal=TERM "${PARSEC_CAPACITY2_WALL_LIMIT_SECONDS:-14400}" \
            "$python_bin" scripts/parsec.py research capacity phase2 full --out "$out" "$@" ;;
    verify)
        exec "$python_bin" scripts/parsec.py research capacity phase2 verify --out "$out" "$@" ;;
    *)
        echo "usage: $0 {smoke|development|heldout|supporting|full|verify}" >&2
        exit 2 ;;
esac
