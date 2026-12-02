#!/usr/bin/env bash
# Live comparison against the original runtime (nothing pre-recorded).
# Runs one example now with the chosen methodology AND with the original (Raw, OFF), one after the other,
# on the same inputs and worker count, and shows both live in the Advisor View.
#   bash scripts/demos/live_compare.sh --dataset CountQA --example 211 --method e5-further --workers 2
#   bash scripts/demos/live_compare.sh --dataset SparBench_tiny --example 974 --method parallel --trials 3
#   bash scripts/demos/live_compare.sh --list-datasets | --list-methods | --sessions | --help
set -euo pipefail
repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
python_bin="${PARSEC_PYTHON:-$repo/.venv/bin/python}"
[[ -x "$python_bin" ]] || { echo "Python environment missing: $python_bin (run scripts/setup.sh)" >&2; exit 2; }
cd -- "$repo"
if [[ -f .env ]]; then set -a; eval "$("$python_bin" - <<'PY'
import re, shlex
from dotenv import dotenv_values
for name, value in dotenv_values('.env').items():
    if value is not None and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', name):
        print(f'{name}={shlex.quote(value)}')
PY
)"; set +a; fi
exec "$python_bin" scripts/live_compare.py "$@"
