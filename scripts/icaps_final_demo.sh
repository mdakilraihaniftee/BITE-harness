#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
"${PARSEC_PYTHON:-.venv/bin/python}" - "${1:-outputs/parsec_vl/icaps2027-last-stand}" <<'PY'
from pathlib import Path
from sys import argv
import json

from openvlharness.parsec_vl.research.final_study import verify

root = Path(argv[1])
starvation, conditional, fixture = verify(root / "smoke")["results"]
print("Irreversible charges")
for name in ("legacy_cap", "ready_only", "rollout"):
    print(name, starvation["rows"][name]["completion"], starvation["rows"][name]["objective_ms"])
print("Matched reference and exact-expectation rollout")
for name in ("clairvoyant", "private", "adopted", "root_only", "protected_base", "rollout"):
    row = conditional["rows"][name]
    print(name, row["status"], row.get("objective_ms"), row.get("initial"))
print("Observable rollout decisions and continuation effort")
for row in conditional["rows"]["runtime_policy_trace"]["trace"]:
    print(row["public"]["time"], row["public"]["support"], row["batch"], row["worlds_evaluated"])
print("Actual scheduler, actor evidence, and observed charges")
for row in fixture["rows"]:
    print(row["policy"], row["status"], row["evidence"], row["budget"]["global"]["tool_calls"]["used"])
summary = json.loads((root / "publication" / "summary.json").read_text())
print("Budget-feasible batch generation")
for row in summary["profiles"][-2:]:
    print(row)
print("Confirmatory paired comparisons")
for row in summary["pairs"][:6]:
    print(row)
PY
