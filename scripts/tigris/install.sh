#!/usr/bin/env bash
set -euo pipefail
uv="${1:?uv executable required}"
venv="${2:?main environment path required}"
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../sporc" && pwd)"
[[ $(uname -m) == aarch64 ]] || { echo 'TIGRIS setup requires AArch64' >&2; exit 1; }

if [[ -z "${RC_TIGRIS_COLMAP_WHEEL:-}" ]]; then
    [[ -z "${RC_TIGRIS_COLMAP_SHA256:-}" ]] || { echo 'Set both PyCOLMAP artifact variables together' >&2; exit 1; }
    solver="$venv/parsec-services/ortools"
    "$uv" venv --python "$venv/bin/python" --allow-existing "$solver"
    "$uv" pip sync --strict --python "$solver/bin/python" "$root/ortools.lock.txt"
    "$uv" pip check --python "$solver/bin/python"
    exit 0
fi

bash "${BASH_SOURCE[0]%/*}/verify_wheel.sh" "$RC_TIGRIS_COLMAP_WHEEL" "${RC_TIGRIS_COLMAP_SHA256:-}"
bash "$root/setup_services.sh" "$uv" "$venv" "$RC_TIGRIS_COLMAP_WHEEL" "$RC_TIGRIS_COLMAP_SHA256"
