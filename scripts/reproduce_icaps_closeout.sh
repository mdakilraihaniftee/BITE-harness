#!/usr/bin/env bash
set -euo pipefail
repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
python_bin="${PARSEC_PYTHON:-$repo/.venv/bin/python}"
python_bin="$(realpath "$(dirname "$python_bin")")/$(basename "$python_bin")"
delivery="$(realpath "${1:?Supply the delivery directory}")"
target="$(mktemp -d /tmp/parsec-closeout-reproduction.XXXXXXXX)"
(
  cd "$delivery"
  sha256sum -c SHA256SUMS
)
cd "$target"
"$python_bin" -m zipfile -e "$delivery/source.zip" .
tar -xzf "$delivery/research-evidence.tar.gz"
export PYTHONPATH="$target"
export MPLCONFIGDIR="$target/.matplotlib"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
run="outputs/parsec_vl/icaps2027-closeout/run-20261202"
"$python_bin" -c 'import openvlharness.parsec_vl.research.closeout as m; from pathlib import Path; assert Path(m.__file__).is_relative_to(Path.cwd()); print("Isolated import passed")'
"$python_bin" -c 'from concurrent.futures import ProcessPoolExecutor; from multiprocessing import get_context; from importlib.util import find_spec; from pathlib import Path; import sys; pool=ProcessPoolExecutor(1, mp_context=get_context("spawn")); path=pool.submit(find_spec,"openvlharness.parsec_vl.research.closeout").result().origin; pool.shutdown(); assert Path(path).is_relative_to(Path.cwd()); print("Isolated worker import passed")'
"$python_bin" scripts/parsec.py research closeout verify "$run"
"$python_bin" -c 'from hashlib import sha256; from pathlib import Path; import json,sys; root=Path(sys.argv[1]); freeze=json.loads((root/"NUMBERS_FREEZE.json").read_text()); files={p:h for p,h in freeze["results_and_figures"].items() if p.startswith("tables/") or p.endswith(".png") or p in {"study_summary.json", "independent-audit.json"}}; assert files and all(sha256((root/p).read_bytes()).hexdigest()==h for p,h in files.items()); print(f"Exact match for {len(files)} regenerated tables, plots and numerical summaries")' "$run"
"$python_bin" scripts/verify_icaps_closeout_claims.py "$run"
"$python_bin" scripts/icaps_closeout_demo.py "$run"
"$python_bin" -m zipfile -e "$delivery/review-evidence.zip" "$target/anonymous"
"$python_bin" "$target/anonymous/verify.py"
printf 'Isolated reproduction directory %s\n' "$target"
