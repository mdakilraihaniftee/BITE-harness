#!/usr/bin/env bash
# One CPU allocation for verified offline setup and scientific asset readiness.
set -euo pipefail
umask 0007
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
expected_commit=${1:?reviewed checkout SHA required}
[[ "$expected_commit" =~ ^[0-9a-f]{40}$ && "$(git rev-parse HEAD)" == "$expected_commit" ]]
[[ -z "$(git status --porcelain --untracked-files=no)" ]]
[[ "${SLURM_JOB_ID:-}" =~ ^[0-9]+$ && -z "${SLURM_JOB_GPUS:-}${SLURM_STEP_GPUS:-}" ]]
[[ "${SLURM_GPUS_ON_NODE:-0}" == 0 ]]
export RC_CLUSTER=tigris CUDA_VISIBLE_DEVICES=""
export BITE_TIGRIS_BASE BITE_TIGRIS_DELTA BITE_TIGRIS_DELTA_SHA256
: "${BITE_TIGRIS_BASE:?original verified recovery directory required}"
: "${BITE_TIGRIS_DELTA:?delta recovery directory required}"
: "${BITE_TIGRIS_DELTA_SHA256:?expected delta manifest SHA-256 required}"
[[ "$BITE_TIGRIS_BASE" == /* && "$BITE_TIGRIS_DELTA" == /* ]]
[[ "$BITE_TIGRIS_DELTA_SHA256" =~ ^[0-9a-f]{64}$ ]]

source rc/common.sh
source rc/setup.sh
rc_require_target
test -x "$UV"
rc_checkout_lock
rc_guard_jobs

scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
export BITE_TIGRIS_WHEELHOUSE="$scratch/wheels"
export BITE_TIGRIS_RECEIPT_DIR="$PROJECT_ROOT/logs/tigris/recovery/$SLURM_JOB_ID-${SLURM_RESTART_COUNT:-0}"
mkdir -p -- "$(dirname -- "$BITE_TIGRIS_RECEIPT_DIR")"
mkdir -- "$BITE_TIGRIS_RECEIPT_DIR"
python=$("$UV" python find --offline --managed-python 3.11.18)
"$python" scripts/tigris/bundle.py verify "$BITE_TIGRIS_BASE" "$BITE_TIGRIS_DELTA" \
    "$BITE_TIGRIS_DELTA_SHA256" "$BITE_TIGRIS_WHEELHOUSE" > "$BITE_TIGRIS_RECEIPT_DIR/bundle.json"
tags_wheel=("$BITE_TIGRIS_WHEELHOUSE"/packaging-*-py3-none-any.whl)
[[ ${#tags_wheel[@]} == 1 && -f "${tags_wheel[0]}" ]]
PYTHONPATH="${tags_wheel[0]}" "$python" scripts/tigris/platform_probe.py --check-cpu \
    > "$BITE_TIGRIS_RECEIPT_DIR/platform.json"
git rev-parse HEAD > "$BITE_TIGRIS_RECEIPT_DIR/checkout.txt"

if rc_env_current; then
    # Recheck the native environment and shared assets even on an idempotent retry.
    exec {recheck_fd}>"$VENV.rc-mutex"
    flock -n "$recheck_fd" || rc_die "another rc operation is using $VENV"
    rc_activate
    bash scripts/tigris/install.sh "$UV" "$VENV" --check
    rc_imports "$VENV/bin/python"
else
    rc_setup
fi
rc_require_env
cat "$VENV/.rc_lock_sha" | tee "$BITE_TIGRIS_RECEIPT_DIR/ready-fingerprint.txt"
