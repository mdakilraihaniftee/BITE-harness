#!/usr/bin/env bash
# Run the offline structural scheduling study from this checkout.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
exec "${PARSEC_PYTHON:-.venv/bin/python}" scripts/parsec.py research closure-budgeted "$@"
