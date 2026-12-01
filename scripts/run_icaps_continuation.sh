#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python_bin="${PARSEC_PYTHON:-.venv/bin/python}"
tier="${1:---smoke}"
out="${2:-outputs/parsec_vl/icaps2027-continuation-reproduction}"
case "$tier" in
    --smoke) groups=(smoke) ;;
    --pilot) groups=(smoke analytical pilot) ;;
    --full) groups=(smoke analytical pilot heldout frontier stress fixtures) ;;
    *) echo "Usage: $0 --smoke|--pilot|--full [output directory]" >&2; exit 2 ;;
esac
for group in "${groups[@]}"; do
    if [[ $group == heldout ]]; then
        "$python_bin" scripts/parsec.py research continuation freeze --tier "$group" --out "$out/$group"
    fi
    "$python_bin" scripts/parsec.py research continuation run --tier "$group" --out "$out/$group"
    "$python_bin" scripts/parsec.py research continuation verify "$out/$group"
done
if [[ $tier == --full ]]; then
    "$python_bin" scripts/parsec.py research continuation report "$out"
fi
