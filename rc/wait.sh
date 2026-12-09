#!/usr/bin/env bash
# Wait for the queue and a bounded accounting delay, then return job status.
set -euo pipefail
source "$(dirname "$0")/common.sh"
cd "$PROJECT_ROOT"

job_id="${1:-$(cat "logs/last_${CLUSTER}.jobid" 2>/dev/null || true)}"
[[ "$job_id" =~ ^[0-9]+$ ]] || rc_die "supply a numeric job ID or submit a job on $CLUSTER"
grace=${RC_ACCOUNTING_WAIT:-60}
[[ "$grace" =~ ^(0|[1-9][0-9]*)$ ]] || rc_die "RC_ACCOUNTING_WAIT must be a nonnegative integer"
rc_info "waiting for job $job_id (Ctrl+C stops waiting)"
deadline=$((SECONDS + grace))
while :; do
  if state=$(rc_queue "$job_id" 2>/dev/null) && [[ -n "$state" ]]; then
    printf '\rrc: %-10s %s ' "$state" "$(date +%H:%M:%S)" >&2
    deadline=$((SECONDS + grace))
  else
    if accounting=$(rc_accounting "$job_id" 2>/dev/null) && rc_terminal "${accounting%%|*}"; then break; fi
    if ((SECONDS >= deadline)); then break; fi
  fi
  sleep "${RC_POLL:-5}"
done
echo >&2
exec bash "$PROJECT_ROOT/rc/status.sh" "$job_id"
