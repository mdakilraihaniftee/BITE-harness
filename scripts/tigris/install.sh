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
        if [[ "$component" == da3 ]]; then flags=(--reinstall-package depth-anything-3); fi
    fi
    echo "TIGRIS $component offline dependency readiness"
    "$uv" pip sync --strict --require-hashes --no-config --offline --no-index \
        "${flags[@]}" --find-links "$wheelhouse" --python "$target/bin/python" "$delta/locks/$component.txt"
    "$uv" pip check --no-config --offline --python "$target/bin/python"
done

HF_MODULES_CACHE="${wheelhouse%/*}/hf-modules" "$venv/bin/python" - "$receipt" <<'PY'
import sys
from pathlib import Path

from scripts.sporc.run import check_cpu

check_cpu(Path(sys.argv[1]), checksums=True)
PY
