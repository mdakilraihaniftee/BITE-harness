#!/usr/bin/env bash
# rc/submit.sh MODE [extra sbatch options]. MODE is check, prep, smoke, full, or a quoted command.
set -euo pipefail
umask 0007
source "$(dirname "$0")/common.sh"
cd "$PROJECT_ROOT"

MODE="${1:?usage: rc/submit.sh MODE [sbatch options]}"
shift
rc_require_target
rc_checkout_lock
rc_require_env

case "$MODE" in
  check) NAME=check; TIME=$TIME_CHECK ;;
  prep)  NAME=prep; TIME=$TIME_PREP; GPUS=0; [[ -n "$PREP_CMD" ]] || rc_die "PREP_CMD is empty" ;;
  smoke) NAME=smoke; TIME=$TIME_SMOKE; [[ -n "$SMOKE_CMD" ]] || rc_die "SMOKE_CMD is empty" ;;
  full)  NAME=full; TIME=$TIME_FULL; [[ -n "$FULL_CMD" ]] || rc_die "FULL_CMD is empty" ;;
  *)     NAME=custom; TIME=$TIME_SMOKE ;;
esac

# Keep the allocation and record location under kit control. These options
# augment the scheduled job without changing the script, GPU count or ownership.
extra=()
while (($#)); do
  case "$1" in
    --account=*|--partition=*|--time=*|--mem=*|--cpus-per-task=*|--constraint=*|--qos=*|--reservation=*|--dependency=*|--begin=*|--signal=*|--comment=*|--mail-type=*|--mail-user=*|--nodelist=*|--exclude=*|--nice=*|--licenses=*|--exclusive|--hold|--no-requeue)
      extra+=("$1"); shift ;;
    --account|--partition|--time|--mem|--cpus-per-task|--constraint|--qos|--reservation|--dependency|--begin|--signal|--comment|--mail-type|--mail-user|--nodelist|--exclude|--nice|--licenses|-A|-p|-t|-c|-C|-q|-w|-x)
      [[ $# -ge 2 && "$2" != -* ]] || rc_die "$1 requires a value"
      extra+=("$1" "$2"); shift 2 ;;
    -A?*|-p?*|-t?*|-c?*|-C?*|-q?*|-w?*|-x?*) extra+=("$1"); shift ;;
    *) rc_die "unsupported sbatch option $1; use RC_GPUS/RC_GPU_TYPE for GPUs" ;;
  esac
done
# Environment-form sbatch options can change identity, placement or output.
# Resource options supplied by this script and explicit flags take precedence.
while IFS= read -r key; do
  case "$key" in
    SBATCH_QOS|SBATCH_RESERVATION|SBATCH_CONSTRAINT|SBATCH_MAIL_TYPE|SBATCH_MAIL_USER) ;;
    *) unset "$key" ;;
  esac
done < <(compgen -A variable SBATCH_ || true)
unset SLURM_CLUSTERS

logdir="logs/$CLUSTER"
mkdir -p "$logdir"
job_name="${REPO}-${NAME}"
args=(--parsable --account="$RC_ACCOUNT" --job-name="$job_name"
      --nodes=1 --ntasks=1 --cpus-per-task="$CPUS" --mem="$MEM" --time="${RC_TIME:-$TIME}"
      --output="$logdir/%x_%j.out" --error="$logdir/%x_%j.err" --export=ALL)
if ((GPUS)); then
  args+=(--partition="$PARTITION" --gres="gpu:${GPU_TYPE:+$GPU_TYPE:}$GPUS")
else
  args+=(--partition="$CPU_PARTITION")
fi
if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then
  rc_info "WARNING: tracked files are modified; this run differs from its Git commit"
fi

# Record the reservation first. A lost sbatch response leaves a reservation
# that the operator can reconcile with Slurm before changing the checkout.
reservation=$(mktemp "$RUNDIR/${CLUSTER}_submit.XXXXXX")
printf '%s %s %s %s\n' "$(date -Is)" "$(id -un)" "$job_name" "$(git rev-parse HEAD)" > "$reservation"
job_id=$(sbatch "${args[@]}" "${extra[@]}" rc/job.slurm "$MODE" "$GPUS" "${reservation##*/}") ||
  rc_die "sbatch failed; verify whether Slurm accepted the job before clearing $reservation"
job_id=${job_id%%;*}
[[ "$job_id" =~ ^[0-9]+$ ]] || rc_die "invalid sbatch job ID; reconcile $reservation with Slurm"
mv -- "$reservation" "$RUNDIR/${CLUSTER}_$job_id"
for pointer in "logs/last_${CLUSTER}.jobid" "logs/last_${NAME}_${CLUSTER}.jobid"; do
  tmp=$(mktemp "${pointer}.XXXXXX")
  printf '%s\n' "$job_id" > "$tmp"
  mv -- "$tmp" "$pointer"
done

rc_info "submitted $job_name as job $job_id on $CLUSTER at $(git rev-parse --short HEAD)"
rc_info "wait: rc/wait.sh $job_id"
rc_info "follow: tail -f $logdir/${job_name}_${job_id}.out"
