#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
py="${PARSEC_PYTHON:-.venv/bin/python}"
mode="${1:---smoke}"
out="${2:-outputs/parsec_vl/icaps2027-publication/reproduction}"
dev="${3:-${out}-development}"
study() { "$py" scripts/parsec.py research publication "$@"; }
tiers=(smoke historical analytical development heldout larger generation timing robustness sensitivity production monte_carlo)
case "$mode" in
    --smoke) study run "$out" --tier smoke; study verify "$out" --tier smoke ;;
    --pilot) study run "$dev" --tier development; study verify "$dev" --tier development ;;
    --verify)
        for tier in "${tiers[@]}"; do study verify "$out" --tier "$tier"; done
        (cd "$out" && sha256sum -c preregistration.sha256)
        test -s "$out/publication/claims.json"
        test -s "$out/real-tools/preflight.json"
        test -s "$out/production-structure-supplement.json"
        "$py" scripts/icaps_publication_support.py "$out" --verify-claims
        "$py" scripts/audit_icaps_publication.py "$out"
        ;;
    --full)
        if [[ ! -e "$out/preregistration.json" ]]; then
            study run "$dev" --tier development
            study freeze "$out" --development "$dev"
            cp "$dev/development-selection.json" "$out/development-selection.json"
        fi
        for tier in "${tiers[@]}"; do study run "$out" --tier "$tier"; study verify "$out" --tier "$tier"; done
        if [[ ! -e "$out/real-tools/preflight.json" ]]; then
            "$py" scripts/icaps_real_visual.py validate docs/icaps2027/REAL_VISUAL_CONTINUATION.json \
                --image-root outputs/parsec_vl/icaps2027-continuation/fixtures/fixture-images \
                --max-calls 72 --policies legacy protected rollout --publication-selection "$out/preregistration.json" \
                --out "$out/real-tools/preflight.json"
        fi
        if [[ ! -e "$out/real-tools/support-controls.json" ]]; then
            "$py" scripts/icaps_publication_support.py "$out/real-tools"
        fi
        "$py" scripts/icaps_publication_support.py "$out/real-tools" --artifact "$out/real-tools/preflight.json"
        if [[ ! -e "$out/production-structure-supplement.json" ]]; then
            "$py" scripts/icaps_publication_support.py "$out" --structures
        fi
        "$py" scripts/icaps_publication_support.py "$out" --ordinary-scheduling
        study report "$out"
        "$py" scripts/audit_icaps_publication.py "$out"
        "$py" scripts/icaps_publication_support.py "$out" --verify-claims
        ;;
    *) echo "Usage: $0 --smoke|--pilot|--full|--verify [out] [development]" >&2; exit 2 ;;
esac
