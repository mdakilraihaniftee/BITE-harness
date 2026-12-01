#!/usr/bin/env python3
"""Audit all safe reachable states on small cases and larger policy histories."""

import argparse
import json
import sys
import tracemalloc
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.conditional_rollout import BatchSpace, Planning, select
from openvlharness.parsec_vl.research.experiments import save
from openvlharness.parsec_vl.research.instances import decode
from openvlharness.parsec_vl.research.matched_reference import MatchedReference


def load(root, tier):
    return decode(json.loads((root / tier / "manifest.json").read_bytes())["instances"])


def audit(root, out):
    verified_cases = []
    for instance in load(root, "analytical")[:3]:
        ref = MatchedReference(instance, invariant=True, adopted=True, supported_guards=True)
        todo = [ref.initial()]
        visited = set()
        epochs, waits = 0, 0
        while todo:
            state = todo.pop()
            if state in visited:
                continue
            visited.add(state)
            if ref.complete(state):
                continue
            expected = {action for action in ref.batches(state) if ref.viable_budget(state, action)}
            assert expected == set(BatchSpace(ref, state).structured())
            a = select(ref, state, Planning(seconds=6))
            b = select(ref, state, Planning(seconds=6, bound="resource_union", order="bound", world_order="mass",
                                            post_decision=True, anytime=True))
            assert a.status != "deadline" and b.status != "deadline"
            assert a.batch == b.batch
            if a.predicted_selected is None or b.predicted_selected is None:
                assert len(expected) == 1
            else:
                assert a.predicted_selected == b.predicted_selected
            epochs += 1
            waits += int(() in expected)
            for action in expected:
                todo.extend(next_state for _, next_state in ref.advance(state, action))
        verified_cases.append({"case": instance.name, "states": len(visited), "epochs": epochs, "wait_epochs": waits})
    large = []
    for case in load(root, "larger"):
        ref = MatchedReference(case, invariant=True, supported_guards=True, adopted=True)
        state = ref.initial()
        # Peak used by streaming generation at the root. No result caching.
        tracemalloc.start()
        candidates = sum(1 for _ in BatchSpace(ref, state).structured())
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        states = set()
        to_visit = [state]
        while to_visit:
            state = to_visit.pop()
            if state in states or ref.complete(state):
                continue
            states.add(state)
            snapshot = BatchSpace(ref, state)
            pause = Planning(seconds=0, base="posterior")
            decision = select(ref, state, replace(pause, evaluate=False))
            assert snapshot.allows(decision.batch)
            assert ref.viable_budget(state, decision.batch)
            to_visit.extend(next_state for _, next_state in ref.advance(state, decision.batch))
        large.append({"case": case.name, "root_legal_batches": candidates,
                      "root_streaming_peak_bytes": peak, "base_policy_reachable": len(states)})
    save(out, {"complete_safe_graphs": verified_cases, "larger_policy_reachable": large,
               "scope": "every safe reachable state on three small graphs; only protected-base paths on larger graphs"})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    audit(args.root, args.out)
