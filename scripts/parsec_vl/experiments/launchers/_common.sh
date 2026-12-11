#!/usr/bin/env bash
# Shared logic of the four PARSEC-VL master wrappers (sourced, never executed directly).
#
#   run_main_small.sh          SMALL (PILOT)  main-paper campaign   (mode minor, --split development)
#   run_main_full.sh           FULL_PLANNED   main-paper campaign   (mode full, confirmatory test split)
#   run_supplementary_small.sh SMALL (PILOT)  supplementary         (mode minor, --split development)
#   run_supplementary_full.sh  FULL_PLANNED   supplementary         (mode full)
#   ... --full-dataset         FULL_DATASET  every prepared official item (E13b path; full wrappers only)
#
# Default is a PREVIEW (plan only). Execution needs --execute and a confirmation (type the run id,
# or pass --yes). Stages of an executing campaign:
#   1. environment: repository root, .venv, .env (scripts/env.sh), PYTHONPATH, OR-Tools path;
#   2. GPU / deployment: services.yaml deployment for --gpus (authorized GPUs only);
#   3. services: health of every replica of the deployment (model, router, SAM3, OCR, depth);
#   4. E0 profile: --profile, else the newest FULL comparable profile of this architecture,
#      else a full E0 profiling stage (run <run-id>-e00) before anything else;
#   5. calibration + stage-1 (protocol) freeze: <run-id>-calibration and <run-id>-freeze (or --freeze);
#   6. main wrappers, when E01F is selected: E1P-F agent-plan generation (development split for SMALL,
#      test split for FULL; candidate cap from the scale config), frozen in
#      _agent_plans/<run-id>-<split>/FROZEN.json, then the stage-2 freeze <run-id>-freeze-plans that
#      pins the plan files before any scheduling method is compared;
#   7. the campaign (Python master runner), then reports, tables, figures and the strict audit.
# SMALL campaigns use development identities only and every report is labelled PILOT; they are never
# pooled with the confirmatory (FULL, test split) analysis.
set -o pipefail

LAUNCHER_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$LAUNCHER_DIR/../../../.." && pwd)"
OUT_ROOT="$REPO_ROOT/outputs/parsec_vl/icaps2027-agentic-experiments"

die() { echo "ERROR: $*" >&2; exit 2; }
note() { echo "[$(date +%H:%M:%S)] $*"; }

usage() {
    cat <<EOF
Usage: $(basename "$0") [options]

  --run-id ID            run directory name (default: ${KIND}-${SCALE_TAG}-<timestamp>; never reused)
  --resume               continue an interrupted run (same --run-id; completed rollouts are kept)
  --plan-only            preview the workload (default when --execute is absent)
  --execute              execute the campaign (asks for confirmation unless --yes)
  --yes                  skip the interactive confirmation (non-interactive launches)
  --gpus LIST            GPUs of the deployment, e.g. 0,1,2,3 (four_gpu_replicated) or 2,3 (two_gpu_shared)
  --replicas LIST        restrict the deployment to these replicas, e.g. A
  --profile PATH         frozen E0 duration_estimates.json (default: newest full comparable profile)
  --freeze PATH          existing EXPERIMENT_FREEZE.json to verify and use (default: generated per run)
  --priority P0|P1|P2|all
  --experiments LIST     run only these experiments (prospectively declared)
  --skip-experiments LIST
  --max-wall-seconds N   stop scheduling new rollouts after N seconds (resume continues)
  --max-workers N        CPU worker cap for offline experiments
  --include-optional     include optional experiments (still need their own authorization)
  --allow-external-search  permit authorized paid search (supplementary E10b only; off by default)
  --agent-plans DIR      (main) use this existing frozen E1P-F plan manifest instead of generating one
  --prepare-shards N     prepare an approved full TIGRIS campaign for N independent workers
EOF
    [[ "$KIND" == supplementary ]] && echo "  --main-run ID           main-paper run to reuse (default: newest main-${SCALE_TAG}-* run)"
    [[ "$KIND" == supplementary ]] && echo "  --essential            essential supplementary profile (ablations, deadlines, capacity, robustness, E13L, E06);
                         E10 / E09 stay selectable with --experiments"
    [[ "$SCALE" == full ]] && echo "  --full-dataset         FULL_DATASET: every prepared official item (prints counts first)"
    echo
    echo "Monitor from another terminal: python -m openvlharness.parsec_vl.agentic.monitor <run-id> (or cat <run>/CAMPAIGN_PROGRESS.md)"
}

parse_args() {
    RUN_ID=""; RESUME=0; EXECUTE=0; YES=0; GPUS=""; REPLICAS=""; PROFILE=""; FREEZE=""; MAIN_RUN=""
    PRIORITY=""; EXPERIMENTS=""; SKIP=""; MAX_WALL=""; MAX_WORKERS=""; FULL_DATASET=0; OPTIONAL=0; SEARCH=0
    AGENT_PLANS=""; ESSENTIAL=0; SHARDS=""; COMPARABILITY=""
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --run-id) RUN_ID="$2"; shift 2;;
            --resume) RESUME=1; shift;;
            --plan-only) EXECUTE=0; shift;;
            --execute) EXECUTE=1; shift;;
            --yes) YES=1; shift;;
            --gpus) GPUS="$2"; shift 2;;
            --replicas) REPLICAS="$2"; shift 2;;
            --profile) PROFILE="$2"; shift 2;;
            --freeze) FREEZE="$2"; shift 2;;
            --main-run) [[ "$KIND" == supplementary ]] || die "--main-run applies to the supplementary wrappers"
                        MAIN_RUN="$2"; shift 2;;
            --priority) PRIORITY="$2"; shift 2;;
            --experiments) EXPERIMENTS="$2"; shift 2;;
            --skip-experiments) SKIP="$2"; shift 2;;
            --max-wall-seconds) MAX_WALL="$2"; shift 2;;
            --max-workers) MAX_WORKERS="$2"; shift 2;;
            --full-dataset) [[ "$SCALE" == full ]] || die "--full-dataset applies to the full wrappers only"
                            FULL_DATASET=1; shift;;
            --include-optional) OPTIONAL=1; shift;;
            --allow-external-search) SEARCH=1; shift;;
            --essential) [[ "$KIND" == supplementary ]] || die "--essential applies to the supplementary wrappers"
                         ESSENTIAL=1; shift;;
            --agent-plans) [[ "$KIND" == main ]] || die "--agent-plans applies to the main wrappers"
                           AGENT_PLANS="$2"; shift 2;;
            --prepare-shards) SHARDS="$2"; shift 2;;
            --comparability) COMPARABILITY="$2"; shift 2;;
            -h|--help) usage; exit 0;;
            *) usage >&2; die "unknown option $1";;
        esac
    done
    [[ $RESUME -eq 1 && -z "$RUN_ID" ]] && die "--resume needs --run-id of the interrupted run"
    [[ -z "$RUN_ID" ]] && RUN_ID="${KIND}-${SCALE_TAG}-$(date +%Y%m%d-%H%M%S)"
    [[ "$RUN_ID" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]*$ ]] || die "invalid --run-id $RUN_ID"
    if [[ -n "$SHARDS" ]]; then
        [[ "${CLUSTER:-}" == tigris && "$SCALE" == full && $EXECUTE -eq 1 && $FULL_DATASET -eq 0 &&
           $OPTIONAL -eq 0 && $SEARCH -eq 0 && "$SHARDS" =~ ^[1-9][0-9]*$ ]] \
            || die "--prepare-shards requires an executing full TIGRIS run and a positive shard count"
    fi
    return 0
}

setup_environment() {
    cd "$REPO_ROOT" || die "repository root $REPO_ROOT not found"
    # shellcheck disable=SC1091
    source scripts/env.sh >/dev/null || die "scripts/env.sh failed"
    export PYTHONPATH="$REPO_ROOT${PYTHONPATH:+:$PYTHONPATH}"
    local ort
    if ort="$(python -m openvlharness.parsec_vl.agentic.launch ortools-path)"; then
        export PARSEC_ORTOOLS_PATH="$ort"
        export PYTHONPATH="$PYTHONPATH:$ort"
    else
        die "OR-Tools unavailable (exact references, E05b). Recovery (manual, once): python -m pip install --target ~/.cache/parsec-vl/ortools-9.14.6206 ortools==9.14.6206"
    fi
    read -r DEPLOYMENT DEP_REPLICAS < <(python -m openvlharness.parsec_vl.agentic.launch deployment ${GPUS:+--gpus "$GPUS"}) \
        || die "no deployment for GPUs '$GPUS' (configs/parsec_vl/experiments/services.yaml)"
    [[ -n "$REPLICAS" ]] && DEP_REPLICAS="$REPLICAS"
    note "repository $REPO_ROOT | python $(command -v python) | OR-Tools $PARSEC_ORTOOLS_PATH"
    note "scale ${SCALE_LABEL} | deployment $DEPLOYMENT | replicas $DEP_REPLICAS | run $RUN_ID"
}

check_gpus_and_services() {
    # Placement/authorization: services.py preflight refuses GPUs outside authorized_gpus and GPUs
    # holding another user's process; health: every endpoint of every replica of the deployment.
    local r ok=1
    for r in ${DEP_REPLICAS//,/ }; do
        if python -m openvlharness.parsec_vl.agentic.replicas health --replica "$r" >/tmp/parsec-health-$$.json 2>&1; then
            note "replica $r healthy"
        else
            ok=0; echo "replica $r NOT healthy:"; sed 's/^/    /' /tmp/parsec-health-$$.json | head -20
        fi
    done
    rm -f /tmp/parsec-health-$$.json
    if [[ $ok -eq 0 ]]; then
        if [[ $EXECUTE -eq 1 ]]; then
            die "services missing. Start them: python scripts/parsec_vl/experiments/services.py start --replica <R>; or restrict --replicas to healthy ones"
        fi
        echo "WARNING: preview continues; an executing run would stop here."
    fi
}

resolve_profile() {
    if [[ $RESUME -eq 1 && "${PARSEC_SPORC:-}" == 1 && -z "$PROFILE" ]]; then
        die "SPORC resume requires the original --profile"
    fi
    if [[ -n "$PROFILE" ]]; then
        [[ -f "$PROFILE" ]] || die "--profile $PROFILE not found"
        python -m openvlharness.parsec_vl.agentic.launch validate-profile "$PROFILE" --deployment "$DEPLOYMENT" \
            || die "invalid E0 profile $PROFILE (see above)"
        PROFILE="$(readlink -f "$PROFILE")"
        note "E0 profile (given): $PROFILE"
        return
    fi
    if PROFILE="$(python -m openvlharness.parsec_vl.agentic.launch resolve-profile --deployment "$DEPLOYMENT")"; then
        note "E0 profile (newest full comparable, architecture of $DEPLOYMENT): $PROFILE"
        return
    fi
    PROFILE=""
    E0_RUN="${RUN_ID}-e00"
    local cand="$OUT_ROOT/$E0_RUN/main/E00_system_profile/duration_estimates.json"
    if [[ -f "$cand" ]] && python -m openvlharness.parsec_vl.agentic.launch validate-profile "$cand" --deployment "$DEPLOYMENT" 2>/dev/null; then
        PROFILE="$cand"; note "E0 profile (this campaign's E0 stage): $PROFILE"; return
    fi
    note "no full E0 profile for $DEPLOYMENT: an executing run first profiles in $E0_RUN"
    local e0=(python scripts/parsec_vl/experiments/run_all_main_paper.py --mode full --campaign-profile mixed
              --experiments E00 --run-id "$E0_RUN" --deployment "$DEPLOYMENT" --replicas "$DEP_REPLICAS")
    [[ -d "$OUT_ROOT/$E0_RUN" ]] && e0+=(--resume)
    if [[ $EXECUTE -eq 0 ]]; then
        "${e0[@]}" --plan-only | grep -E "^E00|^New rollouts" || true
        return
    fi
    note "E0 stage: ${e0[*]} --execute"
    "${e0[@]}" --execute || die "E0 profiling failed; inspect $OUT_ROOT/$E0_RUN (resume with the same command)"
    [[ -f "$cand" ]] || die "E0 stage produced no profile ($cand)"
    python -m openvlharness.parsec_vl.agentic.launch validate-profile "$cand" --deployment "$DEPLOYMENT" \
        || die "E0 profile $cand is not usable (replica disagreement or pilot); see its REPORT.md"
    PROFILE="$cand"
}

freeze_protocol() {
    [[ -z "$PROFILE" ]] && { note "freeze: generated after the E0 stage (execute)"; return; }
    if [[ -n "$FREEZE" ]]; then
        python -m openvlharness.parsec_vl.agentic.freeze --verify "$FREEZE" >/dev/null \
            || die "source/configuration differ from freeze $FREEZE; create a new versioned freeze (see FINAL_COPY_PASTE_COMMANDS.md, Section B)"
        note "freeze verified: $FREEZE"; return
    fi
    local cal="$OUT_ROOT/calibration/${RUN_ID}-calibration/calibration.json"
    FREEZE="$OUT_ROOT/freeze/${RUN_ID}-freeze/EXPERIMENT_FREEZE.json"
    if [[ $EXECUTE -eq 0 ]]; then
        note "freeze: an executing run writes $FREEZE (after calibration $cal)"; FREEZE=""; return
    fi
    if [[ ! -f "$cal" ]]; then
        python -m openvlharness.parsec_vl.agentic.calibration --estimates-profile "$PROFILE" \
            --calibration-id "${RUN_ID}-calibration" || die "calibration failed"
    fi
    if [[ -f "$FREEZE" ]]; then
        python -m openvlharness.parsec_vl.agentic.freeze --verify "$FREEZE" >/dev/null \
            || die "this run's freeze $FREEZE no longer matches the source/configuration (resume refused)"
        note "freeze verified: $FREEZE"
    else
        python -m openvlharness.parsec_vl.agentic.freeze --freeze-id "${RUN_ID}-freeze" --estimates-profile "$PROFILE" \
            --calibration "$cal" --deployment "$DEPLOYMENT" || die "freeze generation failed"
    fi
}

needs_agent_plans() {
    [[ "$KIND" == main ]] || return 1
    [[ ",${SKIP}," == *",E01F,"* ]] && return 1
    [[ -z "$EXPERIMENTS" || ",${EXPERIMENTS}," == *",E01F,"* ]]
}

agent_plan_stage() {
    # E1P-F: the planner (Qwen, frozen prompt, temperature 0, one attempt) writes one plan per
    # candidate; eligibility is classified without executing any scheduler; the manifest is frozen.
    needs_agent_plans || { AGENT_PLANS=""; return 0; }
    if [[ -n "$AGENT_PLANS" ]]; then
        [[ -f "$AGENT_PLANS/FROZEN.json" ]] || die "--agent-plans $AGENT_PLANS has no FROZEN.json"
        AGENT_PLANS="$(readlink -f "$AGENT_PLANS")"; note "E1P-F plans (given): $AGENT_PLANS"; return 0
    fi
    local split cap
    if [[ "$SCALE" == small ]]; then split=development; else split=test; fi
    cap="$(python -c "import yaml;print(yaml.safe_load(open('configs/parsec_vl/experiments/${MODE}.yaml'))['samples']['E01F']['candidates_per_family'])")" \
        || die "cannot read samples.E01F.candidates_per_family from configs/parsec_vl/experiments/${MODE}.yaml"
    AGENT_PLANS="$OUT_ROOT/_agent_plans/${RUN_ID}-${split}"
    if [[ -f "$AGENT_PLANS/FROZEN.json" ]]; then note "E1P-F plans already frozen: $AGENT_PLANS"; return 0; fi
    local gen=(python scripts/parsec_vl/experiments/exp01f_generate_plans.py --split "$split" --cap-per-family "$cap"
               --output-dir "$AGENT_PLANS")
    [[ -n "$PROFILE" ]] && gen+=(--estimates-profile "$PROFILE")
    if [[ $EXECUTE -eq 0 ]]; then
        note "E1P-F plan generation (an executing run): ${gen[*]}"
        note "  preview: E01F jobs below show MISSING_DEPENDENCY until the manifest is frozen"
        AGENT_PLANS=""; return 0
    fi
    note "E1P-F plan generation: ${gen[*]}"
    "${gen[@]}" || die "E1P-F plan generation failed; rerun the same wrapper command (stored generations are resumed, never regenerated)"
    [[ -f "$AGENT_PLANS/FROZEN.json" ]] || die "E1P-F plan generation wrote no FROZEN.json ($AGENT_PLANS)"
}

freeze_plans() {
    # Stage-2 freeze: pins the frozen plan files (sha256 per file) on top of the verified stage-1 freeze.
    [[ -n "$AGENT_PLANS" && -n "$FREEZE" && $EXECUTE -eq 1 ]] || return 0
    local f2="$OUT_ROOT/freeze/${RUN_ID}-freeze-plans/EXPERIMENT_FREEZE.json"
    if [[ -f "$f2" ]]; then
        python -m openvlharness.parsec_vl.agentic.freeze --verify "$f2" >/dev/null \
            || die "stage-2 freeze $f2 no longer matches (source, configuration or plan files changed)"
        note "stage-2 freeze verified: $f2"
    else
        python -m openvlharness.parsec_vl.agentic.freeze --freeze-id "${RUN_ID}-freeze-plans" --estimates-profile "$PROFILE" \
            --calibration "$OUT_ROOT/calibration/${RUN_ID}-calibration/calibration.json" --deployment "$DEPLOYMENT" \
            --stage1 "$FREEZE" --agent-plans "$AGENT_PLANS" || die "stage-2 freeze failed"
    fi
    FREEZE="$f2"
}

confirm() {
    [[ $EXECUTE -eq 1 && $YES -eq 0 ]] || return 0
    [[ -t 0 ]] || die "non-interactive execution needs --yes (explicit confirmation)"
    echo
    read -r -p "Execute ${SCALE_LABEL} ${KIND} campaign '$RUN_ID'? Type the run id to confirm: " answer
    [[ "$answer" == "$RUN_ID" ]] || die "not confirmed"
}

campaign_args() {
    ARGS=(--mode "$MODE" --run-id "$RUN_ID" --deployment "$DEPLOYMENT" --replicas "$DEP_REPLICAS" --concurrent-offline)
    # SMALL = PILOT on development identities (disjoint from every confirmatory identity).
    [[ "$SCALE" == small ]] && ARGS+=(--split development)
    [[ -n "$AGENT_PLANS" ]] && ARGS+=(--agent-plans "$AGENT_PLANS")
    [[ -n "$PROFILE" ]] && ARGS+=(--estimates-profile "$PROFILE")
    [[ $RESUME -eq 1 ]] && ARGS+=(--resume)
    [[ -n "$PRIORITY" ]] && ARGS+=(--priority "$PRIORITY")
    [[ -n "$EXPERIMENTS" && $ESSENTIAL -eq 1 ]] && die "--essential and --experiments are exclusive"
    [[ -n "$EXPERIMENTS" ]] && ARGS+=(--campaign-profile mixed --experiments "$EXPERIMENTS")
    [[ $ESSENTIAL -eq 1 ]] && ARGS+=(--campaign-profile supplementary_essential)
    # E0 is the frozen profile stage (above); it is not re-profiled inside the campaign.
    local skip="E00${SKIP:+,$SKIP}"
    if [[ -n "$PROFILE" ]]; then ARGS+=(--skip-experiments "$skip")
    elif [[ -n "$SKIP" ]]; then ARGS+=(--skip-experiments "$SKIP"); fi
    [[ -n "$MAX_WALL" ]] && ARGS+=(--max-wall-seconds "$MAX_WALL")
    [[ -n "$MAX_WORKERS" ]] && ARGS+=(--max-workers "$MAX_WORKERS")
    [[ $OPTIONAL -eq 1 ]] && ARGS+=(--include-optional)
    [[ $SEARCH -eq 1 ]] && ARGS+=(--allow-external-search)
    if [[ $EXECUTE -eq 1 ]]; then ARGS+=(--execute); else ARGS+=(--plan-only); fi
    return 0
}

record_campaign() {
    mkdir -p "$OUT_ROOT/$RUN_ID"
    python - "$OUT_ROOT/$RUN_ID/campaign_launch.json" <<PY
import json, sys, datetime
doc = {"wrapper": "$(basename "$0")", "scale": "$SCALE_LABEL", "kind": "$KIND", "mode": "$MODE",
       "run_id": "$RUN_ID", "deployment": "$DEPLOYMENT", "replicas": "$DEP_REPLICAS",
       "profile": "$PROFILE" or None, "freeze": "$FREEZE" or None, "main_run": "$MAIN_RUN" or None,
       "e0_run": "${E0_RUN:-}" or None, "full_dataset": bool($FULL_DATASET),
       "agent_plans": "$AGENT_PLANS" or None, "split": "development" if "$SCALE" == "small" else "test",
       "launched": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
       "args": sys.argv[1:]}
path = sys.argv[1]
try:
    prior = json.load(open(path))
except Exception:
    prior = {"launches": []}
prior.setdefault("launches", []).append(doc)
json.dump(prior, open(path, "w"), indent=2)
PY
}

full_dataset_stage() {
    [[ $FULL_DATASET -eq 1 ]] || return 0
    local datasets methods
    if [[ "$KIND" == main ]]; then
        datasets="CountQA,FREAK_MCQ,VStarBench,RealWorldQA,SparBench_tiny,MMSIBench_wo_circular"; methods="B1,B2,B3,B6,B7"
    else
        datasets=""; methods="B1,B3,B7"
    fi
    echo
    python -m openvlharness.parsec_vl.agentic.launch full-dataset-counts ${datasets:+--datasets "$datasets"} --methods "$methods"
    echo "  expected computation: rollouts x measured seconds per rollout (see the FULL_PLANNED run's"
    echo "  CAMPAIGN_PROGRESS.md 'recent rollouts/min'); not stated before that throughput is measured."
    local fd=(python scripts/parsec_vl/experiments/exp13b_full_dataset.py --mode full --run-id "${RUN_ID}-fulldataset"
              --methods "$methods" ${datasets:+--datasets "$datasets"} --deployment "$DEPLOYMENT" --replicas "$DEP_REPLICAS")
    [[ -n "$PROFILE" ]] && fd+=(--estimates-profile "$PROFILE")
    [[ -d "$OUT_ROOT/${RUN_ID}-fulldataset" ]] && fd+=(--resume)
    if [[ $EXECUTE -eq 0 ]]; then
        "${fd[@]}" --plan-only | grep -E "^E13b|^New rollouts" || true
        return 0
    fi
    if [[ $YES -eq 0 ]]; then
        [[ -t 0 ]] || die "FULL_DATASET execution needs --yes"
        read -r -p "FULL_DATASET is far larger than FULL_PLANNED. Type FULL_DATASET to execute: " a
        [[ "$a" == FULL_DATASET ]] || die "FULL_DATASET not confirmed"
    fi
    "${fd[@]}" --execute
}

run_campaign() {
    local runner="$1"
    parse_args "${@:2}"
    setup_environment
    check_gpus_and_services
    resolve_profile
    freeze_protocol
    confirm
    agent_plan_stage
    freeze_plans
    if [[ "$KIND" == supplementary ]]; then
        if [[ -z "$MAIN_RUN" ]]; then
            MAIN_RUN="$(python -m openvlharness.parsec_vl.agentic.launch resolve-main-run --scale "$SCALE")" || MAIN_RUN=""
        fi
        if [[ -n "$MAIN_RUN" ]]; then
            [[ -d "$OUT_ROOT/$MAIN_RUN" ]] || die "--main-run $MAIN_RUN not found under $OUT_ROOT"
            note "reusing main-paper run $MAIN_RUN (identical configurations are reused, never re-executed)"
        else
            note "no main-${SCALE_TAG} run found: supplementary runs without main-run reuse"
        fi
    fi
    campaign_args
    [[ -n "$MAIN_RUN" ]] && ARGS+=(--main-run "$MAIN_RUN")
    [[ $EXECUTE -eq 1 ]] && record_campaign
    if [[ -n "$SHARDS" ]]; then
        local dispatch=(--dispatch prepare --shard-count "$SHARDS" --protocol-freeze "$FREEZE")
        [[ -z "$COMPARABILITY" ]] || dispatch+=(--comparability "$COMPARABILITY")
        python "$runner" "${ARGS[@]}" "${dispatch[@]}"
        return $?
    fi
    note "campaign: python $runner ${ARGS[*]}"
    python "$runner" "${ARGS[@]}"
    local rc=$?
    full_dataset_stage
    if [[ $EXECUTE -eq 1 ]]; then
        note "strict audit: python scripts/parsec_vl/experiments/audit_results.py --run-dir $OUT_ROOT/$RUN_ID --strict"
        python scripts/parsec_vl/experiments/audit_results.py --run-dir "$OUT_ROOT/$RUN_ID" --strict || rc=$((rc ? rc : 1))
        note "results: $OUT_ROOT/$RUN_ID/${KIND^^}_${SCALE^^}_RESULTS.md (index: PAPER_RESULTS_INDEX.md)"
    fi
    return $rc
}
