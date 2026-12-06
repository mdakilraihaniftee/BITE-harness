#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
case "${1-}" in
  mandatory|full)
    exec timeout --signal=TERM "${PARSEC_NORMALFORM_WALL_LIMIT_SECONDS:-3600}" \
      "${PARSEC_PYTHON:-.venv/bin/python}" scripts/parsec.py research normalform "$@"
    ;;
esac
exec "${PARSEC_PYTHON:-.venv/bin/python}" scripts/parsec.py research normalform "$@"
