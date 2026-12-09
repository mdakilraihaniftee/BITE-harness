#!/bin/bash -l
# Submitted through rc/submit.sh.
set -euo pipefail
umask 0007
cd "${SLURM_SUBMIT_DIR:?missing Slurm submission directory}"
source rc/common.sh
mode="${1:?submit through rc/submit.sh}"
export RC_EXPECTED_GPUS="${2:?missing requested GPU count}"
reservation="${3:?missing submission reservation}"
[[ "$RC_EXPECTED_GPUS" =~ ^(0|[1-9][0-9]*)$ &&
   ( -f "$RUNDIR/$reservation" || -f "$RUNDIR/${CLUSTER}_${SLURM_JOB_ID:?}" ) ]] ||
  rc_die "missing tracked submission or invalid GPU count"
expected_gpus=$RC_EXPECTED_GPUS
allocation_mask=${CUDA_VISIBLE_DEVICES-}
has_allocation_mask=${CUDA_VISIBLE_DEVICES+x}
rc_activate

if [[ "$NEEDS_SECRETS" == 1 ]]; then
  secrets="$HOME/.config/rit-secrets/${REPO}.env"
  [[ -f "$secrets" ]] || rc_die "NEEDS_SECRETS=1 but $secrets does not exist"
  set -a
  source "$secrets"
  set +a
fi
export RC_EXPECTED_GPUS="$expected_gpus"
if ((RC_EXPECTED_GPUS == 0)) || [[ -n "$has_allocation_mask" ]]; then
  export CUDA_VISIBLE_DEVICES="$allocation_mask"
  if ((RC_EXPECTED_GPUS == 0)); then export CUDA_VISIBLE_DEVICES=""; fi
else
  unset CUDA_VISIBLE_DEVICES
fi

echo "Job $SLURM_JOB_ID ${SLURM_JOB_NAME:-} | $(hostname) | $CLUSTER / $(uname -m)"
echo "Commit $(git rev-parse HEAD) | env $VENV | $(date -Is)"
if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then echo 'Tracked files are modified'; fi
echo "Requested GPUs: $RC_EXPECTED_GPUS"
if ((RC_EXPECTED_GPUS)) && command -v nvidia-smi >/dev/null; then
  nvidia-smi --query-gpu=name,uuid,memory.total,driver_version --format=csv,noheader ||
    rc_info "nvidia-smi failed; readiness will test the application-visible allocation"
fi

case "$mode" in
  check)
    rc_imports python
    if ((RC_EXPECTED_GPUS)); then
      if [[ -v CUDA_VISIBLE_DEVICES ]]; then
        case "${CUDA_VISIBLE_DEVICES,,}" in
          ""|none|nodevfiles|-1) rc_die "requested GPUs but Slurm exposed no CUDA devices" ;;
        esac
        IFS=, read -ra visible <<< "$CUDA_VISIBLE_DEVICES"
        ((${#visible[@]} == RC_EXPECTED_GPUS)) || rc_die "Slurm CUDA mask does not match requested GPU count"
      elif [[ -n "${SLURM_STEP_GPUS:-${SLURM_JOB_GPUS:-}}" ]]; then
        IFS=, read -ra allocated <<< "${SLURM_STEP_GPUS:-$SLURM_JOB_GPUS}"
        ((${#allocated[@]} == RC_EXPECTED_GPUS)) || rc_die "Slurm GRES count does not match requested GPU count"
      elif [[ "${SLURM_GPUS_ON_NODE:-0}" != "$RC_EXPECTED_GPUS" ]]; then
        rc_die "requested GPUs but Slurm provided no matching allocation metadata"
      fi
      if [[ "$GPU_CHECK" == custom && -z "$CHECK_CMD" ]]; then
        rc_die "GPU_CHECK=custom requires CHECK_CMD"
      fi
      rc_gpu_check "$RC_EXPECTED_GPUS"
    fi
    if [[ -n "$CHECK_CMD" ]]; then bash -e -o pipefail -c "$CHECK_CMD"; fi
    echo "CHECK PASSED"
    exit 0 ;;
  prep)  cmd="$PREP_CMD" ;;
  smoke) cmd="$SMOKE_CMD" ;;
  full)  cmd="$FULL_CMD" ;;
  *)     cmd="$mode" ;;
esac
echo "+ $cmd"
if bash -c "$cmd"; then code=0; else code=$?; fi
echo "Finished $(date -Is) exit=$code"
exit "$code"
