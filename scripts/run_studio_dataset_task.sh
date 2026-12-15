#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd -- "$REPO_ROOT"
source scripts/env.sh
export TRANSFORMERS_NO_ADVISORY_WARNINGS="${TRANSFORMERS_NO_ADVISORY_WARNINGS:-1}"

DATASET="${1:-FSC147_val}"
ROW="${2:-0}"
if (( $# >= 2 )); then shift 2; elif (( $# )); then shift; fi
RUN_ID="${DATASET,,}_row_${ROW}_$(date -u +%Y%m%d_%H%M%S)_$$"
if (( $# )) && [[ "$1" != --* ]]; then RUN_ID="$1"; shift; fi
if [[ ! "$RUN_ID" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$ ]]; then
    echo 'Invalid run identifier' >&2
    exit 2
fi

flag() {
    case "$2" in
        on|true|1) printf -- "--%s" "$1" ;;
        off|false|0) printf -- "--no-%s" "$1" ;;
        *) echo "Invalid value for $1 (use on or off)" >&2; exit 2 ;;
    esac
}

OUTPUT="${STUDIO_RUNS_DIR:-outputs/multi_agent}"
# The campaign adapter enters the isolated native source tree in its child process.
case "${1:-}" in
    --bicas-vl|--autonomous-method)
        METHOD=B9
        if [[ "$1" == "--autonomous-method" ]]; then
            METHOD="${2:?Provide a method after --autonomous-method}"
            shift
        fi
        shift
        native=(python scripts/run_studio_bicas_task.py "$DATASET" "$ROW" "$RUN_ID" --runs-dir "$OUTPUT")
        native+=("$@" --method "$METHOD")
        case "$METHOD" in
            B3|B7|B8|B9|B9-EarlyCommit) ;;
            *) exec "${native[@]}" ;;
        esac
        for arg in "$@"; do
            case "$arg" in
                --inspect-only|--help|-h) exec "${native[@]}" ;;
            esac
        done
        exec python scripts/run_with_live_studio.py --run-id "$RUN_ID" --runs-dir "$OUTPUT" -- "${native[@]}"
        ;;
esac
options=(
    --dataset "$DATASET" --row "$ROW" --num-agents "${STUDIO_NUM_AGENTS:-2}"
    --mode "${STUDIO_EXECUTION_MODE:-concurrent}"
    "$(flag worker-memory "${STUDIO_WORKER_MEMORY:-on}")"
    "$(flag peer-communication "${STUDIO_PEER_COMMUNICATION:-on}")"
    "$(flag estimate-updates "${STUDIO_ESTIMATE_UPDATES:-on}")"
    --follow-up-rounds "${STUDIO_FOLLOW_UP_ROUNDS:-0}"
)
if [[ -n "${STUDIO_TOOL_SCHEDULER:-}" ]]; then options+=(--tool-scheduler "$STUDIO_TOOL_SCHEDULER"); fi
if [[ -n "${STUDIO_PERFORMANCE_PROFILE:-}" ]]; then options+=(--performance-profile "$STUDIO_PERFORMANCE_PROFILE"); fi
# scripts/env.sh re-exports AGENT_CONFIG from .env, so a per-run tool profile uses its own variable.
if [[ -n "${STUDIO_AGENT_CONFIG:-}" ]]; then options+=(--agent-config "$STUDIO_AGENT_CONFIG"); fi
for arg in "$@"; do
    case "$arg" in
        --inspect-only|--help|-h) exec python scripts/run_studio_dataset_task.py "${options[@]}" "$@" ;;
    esac
done
exec python scripts/run_with_live_studio.py --run-id "$RUN_ID" --runs-dir "$OUTPUT" \
    -- python scripts/run_studio_dataset_task.py "${options[@]}" "$@" --output-dir "$OUTPUT" --run-id "$RUN_ID"
