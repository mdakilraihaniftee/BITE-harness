#!/usr/bin/env bash
# Source this file from Bash to activate the harness and load project settings.
OPENVLHARNESS_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd -- "$OPENVLHARNESS_ROOT" || return 1
export PARSEC_MAIN_ENV="${PARSEC_MAIN_ENV:-$OPENVLHARNESS_ROOT/.venv}"
export PARSEC_SERVICE_ENVS="${PARSEC_SERVICE_ENVS:-$OPENVLHARNESS_ROOT/.venvs}"
if [[ ! -x "$PARSEC_MAIN_ENV/bin/python" ]]; then
    echo "Missing harness interpreter: $PARSEC_MAIN_ENV/bin/python" >&2
    return 1
fi
if [[ "${VIRTUAL_ENV:-}" != "$PARSEC_MAIN_ENV" ]]; then
    source "$PARSEC_MAIN_ENV/bin/activate" || return 1
fi
# SPORC passes its own cache paths and local-only endpoints through the job environment.
if [[ "${PARSEC_SPORC:-}" != 1 && -f "$OPENVLHARNESS_ROOT/.env" ]]; then
    # Parse .env as data: a malformed credential line must never be executed
    # as a shell command or echoed in a command-not-found error.
    eval "$(python - <<'PY'
import re
import shlex
from dotenv import dotenv_values
for name, value in dotenv_values('.env').items():
    if value is not None and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', name):
        print(f'export {name}={shlex.quote(value)}')
PY
)"
fi
# Optional replica overrides (PARSEC-VL multi-replica deployment): a variables-only file
# (no credentials) loaded *after* .env, so a second service replica gets its own GPUs,
# ports and endpoints instead of being redirected to the .env values. Unset = unchanged.
if [[ "${PARSEC_SPORC:-}" != 1 && -n "${PARSEC_ENV_OVERRIDE:-}" ]]; then
    if [[ ! -f "$PARSEC_ENV_OVERRIDE" ]]; then
        echo "PARSEC_ENV_OVERRIDE=$PARSEC_ENV_OVERRIDE not found" >&2
        return 1 2>/dev/null || exit 1
    fi
    eval "$(PARSEC_ENV_OVERRIDE="$PARSEC_ENV_OVERRIDE" python - <<'PY'
import os
import re
import shlex
from dotenv import dotenv_values
for name, value in dotenv_values(os.environ['PARSEC_ENV_OVERRIDE']).items():
    if value is not None and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', name):
        print(f'export {name}={shlex.quote(value)}')
PY
)"
fi
mkdir -p "${LMUData:-data}" "${MPLCONFIGDIR:-.cache/matplotlib}" outputs/setup outputs/services
