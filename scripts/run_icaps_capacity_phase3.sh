#!/usr/bin/env bash
# Additional Phase 3 launcher: smoke | development | full | verify  [--out DIR] [extra args]
# CPU only. No GPU, network, paid service, model execution or live tool execution.
# The default output is a NEW directory (never an existing scientific run): pass --out to choose.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
python_bin="${PARSEC_PYTHON:-.venv/bin/python}"
export PYTHONPATH="${PARSEC_ORTOOLS_PATH:-/tmp/parsec-budgeted-ortools}${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
mode="${1:-smoke}"
shift || true
out=""
if [[ "${1:-}" == "--out" ]]; then
    out="$2"
    shift 2
fi
if [[ -z "$out" ]]; then
    out="outputs/parsec_vl/icaps2027-capacity/additional-phase3-reproduction-$(date +%Y%m%d-%H%M%S)-$mode"
fi
case "$mode" in
    smoke)
        exec "$python_bin" scripts/parsec.py research capacity phase3 smoke --out "$out" "$@" ;;
    development)
        exec "$python_bin" scripts/parsec.py research capacity phase3 development --out "$out" "$@" ;;
    full)
        exec timeout --signal=TERM "${PARSEC_CAPACITY3_WALL_LIMIT_SECONDS:-21600}" \
            "$python_bin" scripts/parsec.py research capacity phase3 full --out "$out" "$@" ;;
    verify)
        if [[ ! -d "$out" ]]; then echo "verify needs --out of an existing run" >&2; exit 2; fi
        exec "$python_bin" scripts/parsec.py research capacity phase3 verify --out "$out" "$@" ;;
    *)
        echo "usage: $0 {smoke|development|full|verify} [--out DIR]" >&2
        exit 2 ;;
esac
