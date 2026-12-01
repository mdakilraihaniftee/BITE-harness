#!/usr/bin/env python3
"""Replay a finite example and show verified frozen and runtime evidence."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.conditional_rollout import Planning, select
from openvlharness.parsec_vl.research.continuation_cases import progressive
from openvlharness.parsec_vl.research.matched_reference import MatchedReference
from openvlharness.parsec_vl.research.publication_study import projected_admission, verified

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("root", type=Path)
args = parser.parse_args()
ref = MatchedReference(progressive(spare=0), adopted=True, invariant=True, supported_guards=True)
for mode in ("hard", "expected", "robust"):
    solved = ref.solve(policy=projected_admission(ref, mode))
    print("admission", mode, "completion", solved.metrics.completion)
for bound in ("critical_paid", "critical_union", "resource_generic"):
    choice = select(ref, ref.initial(), Planning(seconds=1, bound=bound))
    print("policy", bound, "batch", choice.batch, "score", choice.predicted_selected, "paths", choice.worlds_evaluated)
print("frozen smoke rows", len(verified(args.root, "smoke")))
summary = json.loads((args.root / "publication/summary.json").read_bytes())
print("confirmatory bound contrasts", summary["primary"])
print("production", [(row["policy"], row["completed"], row["ready_ms"]) for row in summary["production"]])
