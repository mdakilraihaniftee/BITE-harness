#!/usr/bin/env bash
# Fast-forward the shared checkout and synchronize the current cluster if needed.
set -euo pipefail
umask 0007
source "$(dirname "$0")/common.sh"
cd "$PROJECT_ROOT"

rc_checkout_lock
rc_guard_jobs
[[ -z "$(git status --porcelain --untracked-files=no)" ]] || rc_die "tracked edits in this checkout; inspect git status"
git pull --ff-only
rc_info "checkout at $(git rev-parse --short HEAD)"

# Reload after pulling, using the checkout lock already held by this shell.
source "$PROJECT_ROOT/rc/common.sh"
source "$PROJECT_ROOT/rc/setup.sh"
rc_setup
