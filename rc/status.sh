#!/usr/bin/env bash
# Queue state, accounting, and logs. Pending/running = 3, unverified = 2, failed = 1.
set -euo pipefail
umask 0007
source "$(dirname "$0")/common.sh"
cd "$PROJECT_ROOT"

job_id="${1:-$(cat "logs/last_${CLUSTER}.jobid" 2>/dev/null || true)}"
[[ "$job_id" =~ ^[0-9]+$ ]] || rc_die "supply a numeric job ID or submit a job on $CLUSTER"
echo "### $REPO | cluster=$CLUSTER | checkout=$(git rev-parse --short HEAD) | job=$job_id"
code=2
if queue=$(rc_queue "$job_id" 2>/dev/null); then
  if [[ -n "$queue" ]]; then
    echo "Queue state: $queue"
    code=3
  elif accounting=$(rc_accounting "$job_id") && [[ -n "$accounting" ]]; then
    state=${accounting%%|*}
    exit_code=${accounting#*|}
    echo "Accounting state: $state, exit $exit_code"
    if rc_terminal "$state"; then
      code=1
      if [[ "$state" == COMPLETED && "$exit_code" == 0:0 ]]; then code=0; fi
      # Release only an originating-cluster marker with confirmed terminal state.
      if [[ -f "$RUNDIR/${CLUSTER}_$job_id" && -O "$RUNDIR/${CLUSTER}_$job_id" ]]; then
        (
          exec {fd}>"$RUNDIR/.lock"
          if flock -n "$fd" && live=$(rc_queue "$job_id" 2>/dev/null) && [[ -z "$live" ]] &&
             latest=$(rc_accounting "$job_id" 2>/dev/null) && rc_terminal "${latest%%|*}"; then
            rm -f -- "$RUNDIR/${CLUSTER}_$job_id"
          fi
        )
      fi
    fi
  fi
fi
if ((code == 2)); then echo "Accounting status unavailable or not yet terminal. Recheck this job on $CLUSTER."; fi

shopt -s nullglob
files=(logs/"$CLUSTER"/*_"$job_id".out logs/"$CLUSTER"/*_"$job_id".err)
if ((${#files[@]} == 0)); then
  files=(logs/*_"$job_id".out logs/*_"$job_id".err)
fi
for file in "${files[@]}"; do
  echo "--- tail $file ---"
  tail -n "${TAIL:-30}" "$file"
done
echo "--- results ($RESULT_GLOB) ---"
for file in $RESULT_GLOB; do
  [[ -f "$file" ]] || continue
  case "$file" in
    *.jsonl|*.csv|*.tsv|*.txt) printf '%9d lines  %s\n' "$(wc -l < "$file")" "$file" ;;
    *) ls -lh "$file" ;;
  esac
done
exit "$code"
