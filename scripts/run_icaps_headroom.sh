#!/usr/bin/env bash
# Track A headroom study launcher.
#   bash scripts/run_icaps_headroom.sh --smoke  [RUN]   quick check on two development cases
#   bash scripts/run_icaps_headroom.sh --full   [RUN]   every frozen Track A CPU tier, then analysis
#   bash scripts/run_icaps_headroom.sh --verify [RUN]   verify checkpoints and rerun the analysis
# The protocol is frozen from docs/icaps2027/headroom_recovery/headroom_analysis_protocol.json.
# All tiers are CPU-only. Runtime repeatability is a separate timing command (see HEADROOM_REPRODUCIBILITY.md).
set -euo pipefail
cd "$(dirname "$0")/.."
py="${PARSEC_PYTHON:-.venv/bin/python}"
mode="${1:---smoke}"
run="${2:-outputs/parsec_vl/icaps2027-headroom/reproduction}"
workers="${HEADROOM_WORKERS:-24}"
study() { "$py" scripts/parsec.py research headroom "$@"; }
protocol=docs/icaps2027/headroom_recovery/headroom_analysis_protocol.json
tiers=(admission_development bounds_heldout offline_heldout admission_heldout model_error bounds_larger offline_larger admission_larger)
case "$mode" in
    --smoke)
        study freeze "$run" --protocol "$protocol"
        study run "$run" --tier admission_development --workers 2 --case pub-development-000 --case pub-development-004
        "$py" -m pytest -q tests/parsec_vl/test_headroom.py tests/parsec_vl/test_information_closure.py
        ;;
    --full)
        study freeze "$run" --protocol "$protocol"
        for tier in "${tiers[@]}"; do study run "$run" --tier "$tier" --workers "$workers"; study verify "$run" --tier "$tier"; done
        "$py" scripts/icaps_headroom_analysis.py "$run"
        ;;
    --verify)
        (cd "$run" && sha256sum -c analysis_protocol.sha256)
        for tier in "${tiers[@]}"; do study verify "$run" --tier "$tier"; done
        "$py" scripts/icaps_headroom_analysis.py "$run"
        ;;
    *) echo "Usage: $0 --smoke|--full|--verify [RUN]" >&2; exit 2 ;;
esac
