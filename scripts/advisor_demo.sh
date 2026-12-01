#!/usr/bin/env bash
# Advisor demonstrations.
#   bash scripts/advisor_demo.sh --presentation            recorded demonstrations in the Advisor View (no GPU)
#   bash scripts/advisor_demo.sh --presentation --technical   the same Studio in the full Technical View
#   bash scripts/advisor_demo.sh --example 1 --compare raw,e5-further
#   bash scripts/advisor_demo.sh --example 3 --live --method e5-further
# Without arguments this runs the original controlled demonstration (no GPU, downloads, or model calls).
set -euo pipefail
repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
python_bin="${PARSEC_PYTHON:-$repo/.venv/bin/python}"
[[ -x "$python_bin" ]] || { echo "Python environment missing: $python_bin (run scripts/setup.sh)" >&2; exit 2; }
cd -- "$repo"
for arg in "$@"; do
    case "$arg" in
        --presentation|--example|--method|--compare|--kind|--live|--replay|--workers|--list|--check|--freeze|--section|--no-browser|--port|--technical|--play|--pace)
            if [[ -f .env ]]; then set -a; eval "$("$python_bin" - <<'PY'
import re, shlex
from dotenv import dotenv_values
for name, value in dotenv_values('.env').items():
    if value is not None and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', name):
        print(f'{name}={shlex.quote(value)}')
PY
)"; set +a; fi
            exec "$python_bin" scripts/advisor_demo.py "$@" ;;
    esac
done
exec "$python_bin" scripts/parsec_audit.py demo "$@"
