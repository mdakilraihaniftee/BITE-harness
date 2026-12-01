#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python_bin="${PARSEC_PYTHON:-.venv/bin/python}"
root="${1:-outputs/parsec_vl/icaps2027-continuation}"
"$python_bin" - "$root" <<'PY'
from pathlib import Path
import sys

from openvlharness.parsec_vl.research.continuation import verify

root = Path(sys.argv[1])
progressive, starvation, _, fixture = verify(root / "smoke")["results"]

def line(row, key):
    item = row["rows"][key]
    return f'{key:24s} completion={item["completion"]:.2f}  J={item["objective_ms"]}'

print("1. Irreversible charges with no slack")
for key in ("legacy_inspired", "one_observation"):
    print(line(starvation, key))
print("2. Progressive evidence and selected dispatch")
for event in progressive["rows"]["online_trace"]:
    print(event)
print("3. Exact reference, restricted references, online method")
for key in ("root_only", "best_fixed_list", "exact", "one_observation"):
    print(line(progressive, key))
print("4. Actual scheduler, tools, actors and evidence")
for arm in fixture["rows"]:
    if arm["policy"] in ("legacy", "lookahead"):
        print(arm["policy"], arm["status"], arm["observations"], arm["evidence"])
        print([(task["metadata"]["action_id"], task["status"], task["budget_used"]) for task in arm["tasks"]])
print("5. Frozen result")
heldout = verify(root / "heldout")["results"]
for key in ("legacy_inspired", "posterior_greedy", "one_observation", "best_fixed_list"):
    print(key, sum(row["rows"][key]["completion"] == 1 for row in heldout), "/", len(heldout))
PY
