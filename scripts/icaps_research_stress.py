#!/usr/bin/env python3
"""Secondary resource and budget stress release for the conditional scheduler."""

import argparse
import sys
from dataclasses import replace
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.research.experiments import metrics_row, run_policy, save
from openvlharness.parsec_vl.research.instances import encode
from openvlharness.parsec_vl.research.policies import list_policy
from openvlharness.parsec_vl.research.reference import (
    Instance,
    Operation,
    Reference,
    Scenario,
)


def collection():
    rng = Random(91027)
    for size in (12, 16, 24):
        for trial in range(6):
            split = (size + 1) // 2
            ops = (Operation("observe"), *(Operation(f"op{i}", pool=i % 2, actor=i % 2,
                                                     cost=1 + (i % 5 == 0),
                                                     when=((0, "A" if i < split else "B"),),
                                                     speculative=True)
                                            for i in range(1, size)))
            durations = tuple(rng.randrange(100, 1500, 50) for _ in ops)
            scenarios = (Scenario(3 + trial, durations, ("A", *("ok",) * (size - 1))),
                         Scenario(9 - trial, (durations[0] + 400, *durations[1:]), ("B", *("ok",) * (size - 1))))
            skeleton = Instance(f"stress-{size}-{trial}", "stress", ops, scenarios, (2, 2), 4, 100, (100, 100))
            ref = Reference(skeleton)
            cap = tuple(max(ref.vector(required)[i] for required in ref.required) + trial % 3 for i in range(3))
            yield replace(skeleton, budget=cap[0], actor_budgets=cap[1:])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=False)
    instances = list(collection())
    save(args.out / "manifest.json", encode(instances))
    rows = []
    for instance in instances:
        ref = Reference(instance)
        spec = tuple(i for i, op in enumerate(ref.ops) if op.speculative)
        exact = metrics_row(ref.solve(max_states=3000, timeout=1.0), instance)
        arms = {
            "fifo": run_policy(ref, list_policy(ref)),
            "lead_only_projection": run_policy(ref, list_policy(ref, speculate=spec, book="probe", selective=True)),
            "contingent_selective": run_policy(ref, list_policy(ref, speculate=spec, book="scenario", selective=True)),
        }
        rows.append({"name": instance.name, "size": len(instance.operations), "exact_search": exact, "policies": arms})
    save(args.out / "results.json", {"limits": {"max_states": 3000, "timeout_seconds": 1}, "instances": rows})
    print(f"{len(rows)} stress workloads, {sum(r['exact_search']['status'] == 'EXACT' for r in rows)} exact")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
