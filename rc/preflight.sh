#!/usr/bin/env bash
# Report dependency resolution for each target and imports on the current host.
set -euo pipefail
local_uv=${UV:-${RC_UV:-uv}}
local_project_env=${UV_PROJECT_ENVIRONMENT:-}
local_cache=${RC_UV_CACHE:-${UV_CACHE_DIR:-}}
local_python_preference=${UV_PYTHON_PREFERENCE:-}
source "$(dirname "$0")/common.sh"
unset UV_PROJECT_ENVIRONMENT UV_CACHE_DIR UV_PYTHON_PREFERENCE
if [[ -n "$local_project_env" ]]; then export UV_PROJECT_ENVIRONMENT="$local_project_env"; fi
if [[ -n "$local_cache" ]]; then export UV_CACHE_DIR="$local_cache"; fi
if [[ -n "$local_python_preference" ]]; then export UV_PYTHON_PREFERENCE="$local_python_preference"; fi
cd "$PROJECT_ROOT"

case "${1:-}" in ""|--smoke) ;; *) rc_die "usage: rc/preflight.sh [--smoke]" ;; esac
for path in rc/*.sh rc/job.slurm rc/project.env; do bash -n "$path"; done
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
fail=0
if ! "$local_uv" lock --check; then
  rc_info "uv lock verification failed"
  fail=1
fi
echo "Declared targets: ${SUPPORTED_TARGETS:-none}"
for target in sporc tigris; do
  case "$target" in
    sporc) platform="$PLATFORM_SPORC" ;;
    tigris) platform="$PLATFORM_TIGRIS" ;;
  esac
  if ! rc_supported "$target"; then
    echo "$target dependency readiness: outside declared targets"
    continue
  fi
  binary=(--no-build)
  resolution="locked binary resolution"
  if [[ " $PREFLIGHT_ALLOW_SDIST " == *" $target "* ]]; then
    binary=()
    resolution="locked candidate resolution including source archives"
  fi
  if UV_PROJECT_ENVIRONMENT="$scratch/$target" "$local_uv" sync --locked --dry-run "${binary[@]}" \
       --no-install-local --python-platform "$platform" > "$scratch/$target.log" 2>&1; then
    echo "$target dependency readiness: $resolution passed ($platform)"
  else
    echo "$target dependency readiness: blocked or unavailable ($platform)"
    cat "$scratch/$target.log"
    fail=1
  fi
done

echo "Local runtime import readiness ($(uname -m))"
rc_sanitize
if [[ -n "${RC_PREFLIGHT_PYTHON:-}" ]]; then
  if ! rc_imports "$RC_PREFLIGHT_PYTHON"; then fail=1; fi
elif ! "$local_uv" run --locked --no-sync bash -c \
    'set -euo pipefail; source rc/common.sh; rc_imports python'; then
  fail=1
fi

if [[ "${1:-}" == --smoke ]]; then
  if [[ -z "$SMOKE_CMD" ]]; then
    rc_info "SMOKE_CMD is empty"
    fail=1
  elif ! "$local_uv" run --locked bash -e -o pipefail -c "$SMOKE_CMD"; then
    rc_info "SMOKE_CMD failed"
    fail=1
  fi
fi
echo "Actual cluster validation: see rc/status.sh for each cluster's completed check and smoke jobs"
git status --short --untracked-files=no
if ((fail)); then rc_die "PREFLIGHT FAILED"; fi
echo "PREFLIGHT PASSED"
