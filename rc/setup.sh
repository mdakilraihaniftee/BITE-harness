#!/usr/bin/env bash
# Build or refresh this checkout's locked environment on the current cluster.
set -euo pipefail
umask 0007

rc_setup() (
  set -euo pipefail
  rc_require_target
  local wanted backup="" finished=0 owner="$VENV.rc-owner"
  wanted=$(rc_lock_sha) || rc_die "could not read environment fingerprint inputs"

  mkdir -p data logs results checkpoints "$(dirname "$VENV")" \
           "$UV_CACHE_DIR" "$HF_HUB_CACHE" "$HF_DATASETS_CACHE" "$TORCH_HOME" "$RC_NATIVE_CACHE"
  exec {env_fd}>"$VENV.rc-mutex"
  flock -n "$env_fd" || rc_die "another rc operation is using $VENV"
  if [[ -f "$owner" && "$(cat "$owner")" != "$PROJECT_ROOT" ]]; then
    rc_die "$VENV belongs to another checkout; use a separate RC_ENV_ROOT"
  fi
  if rc_env_current; then
    rc_info "environment for $CLUSTER is up to date"
    exit 0
  fi

  rc_sanitize
  rc_ensure_uv
  rc_info "$("$UV" --version) | cluster=$CLUSTER | env=$VENV"
  printf '%s\n' "$PROJECT_ROOT" > "$owner"
  if [[ -d .git/info ]]; then
    for d in data/ cache/ logs/ results/ checkpoints/; do
      grep -qxF "$d" .git/info/exclude 2>/dev/null || echo "$d" >> .git/info/exclude
    done
  fi

  # uv can replace incompatible interpreters and hooks can modify native tools.
  # Keep a recovery copy at the same filesystem, with fast reflinks where supported.
  if [[ -d "$VENV" && -x "$VENV/bin/python" && -f "$VENV/.rc_lock_sha" ]]; then
    backup=$(mktemp -d "$VENV.rc-backup.XXXXXX")
    cp -a --reflink=auto "$VENV/." "$backup/"
  fi
  trap '
    if (( ! finished )) && [[ -n "$backup" ]]; then
      failed=$(mktemp -d "$VENV.rc-failed.XXXXXX")
      mv -T -- "$VENV" "$failed" 2>/dev/null || [[ ! -e "$VENV" ]] || exit 1
      mv -T -- "$backup" "$VENV"
      rc_info "restored the previous environment; failed setup files: $failed"
    fi
  ' EXIT
  rm -f -- "$VENV/.rc_lock_sha"
  "$UV" sync --locked
  export VIRTUAL_ENV="$VENV"
  export PATH="$VENV/bin:$PATH"
  extra_setup
  rc_imports "$VENV/bin/python"
  [[ "$(rc_lock_sha)" == "$wanted" ]] || rc_die "setup inputs changed during synchronization"
  printf '%s\n' "$wanted" > "$VENV/.rc_lock_sha.tmp"
  mv -- "$VENV/.rc_lock_sha.tmp" "$VENV/.rc_lock_sha"
  finished=1
  if [[ -n "$backup" ]]; then rm -rf -- "$backup" || rc_info "retained backup $backup"; fi
  rc_info "env ready on $CLUSTER. Next: rc/submit.sh check"
)

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  source "$(dirname "$0")/common.sh"
  cd "$PROJECT_ROOT"
  rc_require_target
  rc_checkout_lock
  rc_guard_jobs
  rc_setup
fi
