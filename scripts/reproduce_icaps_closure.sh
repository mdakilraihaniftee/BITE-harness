#!/usr/bin/env bash
set -euo pipefail
repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
python_bin="${PARSEC_PYTHON:-$repo/.venv/bin/python}"
python_bin="$(realpath "$(dirname "$python_bin")")/$(basename "$python_bin")"
delivery="$(realpath "${1:?Provide the closure delivery directory}")"
verify_space="$(mktemp -d /tmp/gated-tail-extract.XXXXXXXX)"
(
  cd "$delivery"
  sha256sum -c SHA256SUMS
)
cd "$verify_space"
"$python_bin" -m zipfile -e "$delivery/source.zip" .
tar -xzf "$delivery/research-evidence.tar.gz"
export PYTHONPATH="$verify_space"
export MPLCONFIGDIR="$verify_space/.matplotlib"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
run="$(cat "$delivery/run-path.txt")"
"$python_bin" -c 'from hashlib import sha256; from pathlib import Path; import json,sys; files=json.loads((Path(sys.argv[1])/"source_identity.json").read_bytes()); assert all(sha256(Path(p).read_bytes()).hexdigest()==digest for p,digest in files.items()); print(f"Verified {len(files)} extracted source identities")' "$run"
"$python_bin" -c 'from pathlib import Path; from importlib.util import find_spec; from concurrent.futures import ProcessPoolExecutor; from multiprocessing import get_context; key="openvlharness.parsec_vl.research.gated_tail_closure"; assert Path(find_spec(key).origin).is_relative_to(Path.cwd()); pool=ProcessPoolExecutor(1,mp_context=get_context("spawn")); assert Path(pool.submit(find_spec,key).result().origin).is_relative_to(Path.cwd()); pool.shutdown(); print("Extracted parent and spawn worker source paths verified")'
"$python_bin" -m pytest -q tests/parsec_vl/test_gated_tail_closure.py
"$python_bin" scripts/parsec.py research closure verify "$run"
PYTHONPATH="$verify_space/scripts:$PYTHONPATH" "$python_bin" -c 'import sys; from pathlib import Path; import json; from hashlib import sha256; from gated_tail_exhibits import make_tables,figures; from gated_tail_verify import STAGES,read; root=Path(sys.argv[1]); rows={name:read(root/name/"results.json")["rows"] for name in STAGES}; audit=read(root/"independent_audit.json"); summary,timing=make_tables(root,rows,audit); figures(root,rows,summary,timing); files=json.loads(Path(sys.argv[2]).read_bytes()); assert all(sha256((root/f).read_bytes()).hexdigest()==v for f,v in files.items()); print(f"Regenerated science digests verified for {len(files)} records")' "$run" "$delivery/science-sha256.json"
"$python_bin" -m zipfile -e "$delivery/review-evidence.zip" "$verify_space/anonymous"
(
  cd "$verify_space/anonymous"
  PYTHONPATH="$PWD" "$python_bin" verify.py --count 5000 --event 200
)
printf 'Final isolated verification passed in %s\n' "$verify_space"
