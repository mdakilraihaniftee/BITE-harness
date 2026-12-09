#!/usr/bin/env bash
# Invoked by rc-kit while it owns the native environment mutex.
set -euo pipefail
uv=${1:?existing ARM64 uv required}
venv=${2:?main environment path required}
wheelhouse=${BITE_TIGRIS_WHEELHOUSE:?start setup through scripts/tigris/recover.sh}
delta=${BITE_TIGRIS_DELTA:?recovery delta required}
receipt=${BITE_TIGRIS_RECEIPT_DIR:?recovery receipt directory required}
mode=${3:-}
[[ -z "$mode" || "$mode" == --check ]]

"$uv" sync --locked --offline --check
for component in vllm sam3 da3 ortools; do
    target="$venv/parsec-services/$component"
    flags=()
    if [[ "$mode" == --check ]]; then
        flags=(--check)
    else
        "$uv" venv --offline --python "$venv/bin/python" --allow-existing "$target"
    fi
    echo "TIGRIS $component offline dependency readiness"
    "$target/bin/python" scripts/tigris/bundle.py sync-installed "$uv" "$wheelhouse" \
        "$delta/locks/$component.txt" "$receipt/$component-pip-check.json" "${flags[@]}"
done

HF_MODULES_CACHE="${wheelhouse%/*}/hf-modules" "$venv/bin/python" - "$receipt" <<'PY'
import sys
from pathlib import Path

from scripts.sporc.run import check_cpu

check_cpu(Path(sys.argv[1]), checksums=True)
PY
