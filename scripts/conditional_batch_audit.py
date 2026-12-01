#!/usr/bin/env python3
"""Check completed decision equivalence along all modeled rollout histories."""

from __future__ import annotations

import argparse
import json
import sys
import tracemalloc
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.conditional_rollout import BatchSpace, Planning, select
from openvlharness.parsec_vl.research.experiments import digest, save
from openvlharness.parsec_vl.research.final_cases import width_case
from openvlharness.parsec_vl.research.final_study import verify
from openvlharness.parsec_vl.research.instances import decode
from openvlharness.parsec_vl.research.matched_reference import MatchedReference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frozen", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Use a fresh supplemental result path")
    frozen = verify(args.frozen)
    settings = json.loads((args.frozen / "settings.json").read_bytes())
    declared = decode(json.loads((args.frozen / "manifest.json").read_bytes())["instances"])
    config = replace(Planning(**settings["selection"]["planning"]), seconds=5)
    baseline = replace(config, generator="conventional", bounds=False)
    rows = []
    for case in declared:
        ref = MatchedReference(case, invariant=True, supported_guards=True, adopted=True)
        open_states, seen = [ref.initial()], set()
        states = 0
        while open_states:
            state = open_states.pop()
            if state in seen or ref.complete(state):
                continue
            seen.add(state)
            candidates = set(BatchSpace(ref, state).structured())
            independently_filtered = {batch for batch in ref.batches(state) if ref.viable_budget(state, batch)}
            if candidates != independently_filtered:
                raise AssertionError(f"Batch coverage disagreement on {case.name}")
            a, b = select(ref, state, config), select(ref, state, baseline)
            if "deadline" in (a.status, b.status):
                raise TimeoutError(f"Equivalence study deadline on {case.name}")
            if a.batch != b.batch or a.predicted_selected != b.predicted_selected:
                raise AssertionError(f"Completed rollout choice disagreement on {case.name}")
            states += 1
            open_states.extend(item for _, item in ref.advance(state, a.batch))
        rows.append({"instance": case.name, "states": states})
    memory = []
    for width in (8, 16, 24):
        for tight in (False, True):
            case = width_case(width, tight, 4, 3)
            ref = MatchedReference(case, invariant=True, adopted=True, supported_guards=True)
            for mode in ("conventional", "structured"):
                tracemalloc.start()
                try:
                    space = BatchSpace(ref, ref.initial())
                    count = sum(1 for _ in getattr(space, mode)())
                    _, peak = tracemalloc.get_traced_memory()
                finally:
                    tracemalloc.stop()
                memory.append({"instance": case.name, "mode": mode, "yielded": count, "peak_python_bytes": peak})
    save(args.out, {"heldout_identity": frozen["identity"], "script_sha256": digest(Path(__file__).read_bytes()),
                    "instances": len(rows), "states": sum(row["states"] for row in rows),
                    "equal_completed_decisions": True, "rows": rows, "streaming_memory": memory})
    print(args.out)


if __name__ == "__main__":
    main()
