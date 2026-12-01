#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
py="${PARSEC_PYTHON:-.venv/bin/python}"
mode="${1:---smoke}"
out="${2:-outputs/parsec_vl/icaps2027-final-reproduction}"
prior="${PARSEC_PRIOR:-outputs/parsec_vl/icaps2027-continuation/heldout}"
study() { "$py" scripts/parsec.py research final "$@"; }
run() {
    local tier="$1"
    shift
    study run --tier "$tier" --out "$out/$tier" "$@"
    study verify "$out/$tier"
}
case "$mode" in
    --smoke) run smoke ;;
    --pilot) run analytical; run pilot ;;
    --full)
        run smoke
        run analytical
        run pilot
        selection=(--selection "$out/pilot/selection.json")
        study freeze --tier heldout --out "$out/heldout" "${selection[@]}"
        for tier in heldout stress robustness fixtures planning; do run "$tier" "${selection[@]}"; done
        if [[ ! -e "$out/historical-conformance.json" ]]; then
            study historical "$prior" "$out/historical-conformance.json"
        fi
        if [[ ! -e "$out/monte-carlo.json" ]]; then
            study monte-carlo "$out/monte-carlo.json"
        fi
        if [[ ! -e "$out/real-visual-preflight.json" ]]; then
            "$py" scripts/icaps_real_visual.py validate docs/icaps2027/REAL_VISUAL_CONTINUATION.json \
                --image-root "$(dirname "$prior")/fixtures/fixture-images" --max-calls 72 \
                --out "$out/real-visual-preflight.json"
        fi
        if [[ ! -e "$out/category-a.json" ]]; then
            "$py" scripts/icaps_final_e5.py "$out/category-a.json" "${selection[@]}"
        fi
        study report "$out"
        ;;
    *) echo "Usage: $0 --smoke|--pilot|--full [output directory]" >&2; exit 2 ;;
esac
