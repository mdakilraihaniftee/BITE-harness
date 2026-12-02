#!/usr/bin/env bash
set -euo pipefail
repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo"
exec "${PARSEC_PYTHON:-$repo/.venv/bin/python}" scripts/parsec.py research closeout "$@"
