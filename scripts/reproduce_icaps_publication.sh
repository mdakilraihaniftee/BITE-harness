#!/usr/bin/env bash
set -euo pipefail
py="${PARSEC_PYTHON:-$PWD/.venv/bin/python}"
source_zip="$(realpath "$1")"
evidence="$(realpath "$2")"
scratch="$(mktemp -d /tmp/parsec-publication-isolated-XXXXXX)"
unzip -q "$source_zip" -d "$scratch"
PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1 "$py" -m pip install --no-deps --no-build-isolation \
    --target "$scratch/installed" "$scratch/parsec-vl"
cat > "$scratch/import_check.py" <<'PY'
import multiprocessing
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

def identity():
    from openvlharness.parsec_vl import conditional_rollout
    return Path(conditional_rollout.__file__)

if __name__ == "__main__":
    root = Path(os.environ["PYTHONPATH"])
    assert identity().is_relative_to(root)
    with ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn")) as p:
        path = p.submit(identity).result()
    assert path.is_relative_to(root)
    print("isolated parent and spawned import", path)
PY
(
    cd "$scratch"
    PYTHONPATH="$scratch/installed" "$py" "$scratch/import_check.py"
)
cd "$scratch/parsec-vl"
PARSEC_PYTHON="$py" bash scripts/run_icaps_publication.sh --smoke "$scratch/fresh-smoke"
"$py" -m pytest -q tests/parsec_vl/test_publication_rollout.py \
    tests/parsec_vl/test_publication_runtime_races.py tests/parsec_vl/test_conditional_rollout.py \
    tests/parsec_vl/test_exact_research.py
mkdir -p "$scratch/evidence"
cp -a "$evidence"/{smoke,historical,analytical,development,heldout,larger,generation,timing,robustness,sensitivity,production,monte_carlo} \
    "$evidence"/{real-tools,preregistration.json,preregistration.sha256,ordinary-scheduling.json,development-selection.json,production-structure-supplement.json} \
    "$scratch/evidence/"
MPLCONFIGDIR="/tmp/parsec-publication-isolated-mpl" "$py" scripts/parsec.py research publication report "$scratch/evidence"
"$py" scripts/render_icaps_publication_tables.py "$scratch/evidence"
"$py" scripts/icaps_publication_demo.py "$scratch/evidence"
"$py" scripts/icaps_publication_support.py "$scratch/evidence" --verify-claims
"$py" scripts/audit_icaps_publication.py "$scratch/evidence"
sha256sum "$source_zip"
