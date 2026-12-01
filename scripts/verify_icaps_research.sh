#!/usr/bin/env bash
# CPU-only checks. An optional run path adds provenance and raw-checkpoint verification.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
python_bin="${PARSEC_PYTHON:-$root/.venv/bin/python}"
"$python_bin" -m pytest -q tests/parsec_vl/test_exact_research.py \
  tests/parsec_vl/test_speculation.py tests/parsec_vl/test_scheduler.py tests/parsec_vl/test_budget.py
"$python_bin" -m ruff check --select E9,F63,F7,F82 openvlharness/parsec_vl/research tests/parsec_vl/test_exact_research.py
if (( $# )); then
  "$python_bin" - "$1" <<'PY'
from pathlib import Path
from sys import argv
from openvlharness.parsec_vl.research.reporting import load_verified
data = load_verified(Path(argv[1]))
print(f"Verified {len(data['results'])} records and their provenance.")
PY
fi
