#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
py="${PARSEC_PYTHON:-.venv/bin/python}"
"$py" -m pytest -q tests/parsec_vl/test_conditional_rollout.py tests/parsec_vl/test_contingent.py \
    tests/parsec_vl/test_budget.py tests/parsec_vl/test_exact_research.py tests/parsec_vl/test_montecarlo.py
"$py" -m ruff check --select E9,F63,F7,F82 openvlharness/parsec_vl openvlharness/multi_agent/budget.py \
    openvlharness/multi_agent/obligations.py tests/parsec_vl/test_conditional_rollout.py scripts/package_icaps_final.py
if (( $# )); then
    for tier in smoke analytical pilot heldout stress robustness fixtures planning; do
        if [[ -f "$1/$tier/results.json" ]]; then
            "$py" scripts/parsec.py research final verify "$1/$tier"
        fi
    done
fi
