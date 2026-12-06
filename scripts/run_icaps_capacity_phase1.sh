#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
python_bin="${PARSEC_PYTHON:-.venv/bin/python}"
if [[ "${1-}" == full ]]; then
    exec timeout --signal=TERM "${PARSEC_CAPACITY_WALL_LIMIT_SECONDS:-3600}" \
        "$python_bin" scripts/parsec.py research capacity "$@"
fi
exec "$python_bin" scripts/parsec.py research capacity "$@"
