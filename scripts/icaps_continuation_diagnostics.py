#!/usr/bin/env python3
"""Reproduce hand-sized mechanism checks and actor-count sensitivity."""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.research.continuation import verify
from openvlharness.parsec_vl.research.continuation_cases import adaptive, baselines, generated, mixed_stress, progressive
from openvlharness.parsec_vl.research.experiments import digest, save
from openvlharness.parsec_vl.research.independent import exhaustive
from openvlharness.parsec_vl.research.reference import FAIL, Instance, Operation, Reference, Scenario


def third_observation():
    operations = (Operation("early_hint", pool=0, must_succeed=False),
                  Operation("region_hint", pool=1, must_succeed=False),
                  Operation("verify", pool=2, must_succeed=False),
                  Operation("left", pool=3, when=((1, "ok"), (2, "ok")), speculative=True),
                  Operation("right", pool=3, when=((1, FAIL), (2, "ok")), speculative=True))
    scenarios = tuple(Scenario(weight, (4, 7, 18, 25, 25), (early, region, verify, "ok", "ok"))
                      for weight, early, region, verify in (
                          (3, "ok", "ok", "ok"), (3, "ok", FAIL, "ok"), (2, "ok", FAIL, FAIL),
                          (1, FAIL, "ok", "ok"), (4, FAIL, FAIL, "ok"), (2, FAIL, "ok", FAIL)))
    instance = Instance("three-observations", "sequential-guards", operations, scenarios,
                        (1, 1, 1, 1), 4, 5, (5,), cost_weight=4)
    ref = Reference(instance)
    result = ref.solve(retain_policy=True)
    objective = result.metrics.objective(instance)
    assert exhaustive(instance) == objective
    policy = adaptive(ref)
    trace = []
    for world in range(len(scenarios)):
        state = ref.initial()
        events = []
        while not ref.complete(state):
            batch = policy(state)
            events.append({"at": state.time, "support": state.support, "new": [operations[i].name for i in batch]})
            state = next(next_state for _, next_state in ref.advance(state, batch) if world in next_state.support)
        trace.append({"world": world, "events": events, "answer": state.time})
    return {"exact": str(objective), "online": str(ref.solve(policy=policy).metrics.objective(instance)), "trace": trace}


def actor_sensitivity():
    records = []
    for count in (2, 3, 4):
        for i, original in enumerate(generated("stress")):
            instance = mixed_stress(original, i)
            if count > 2:
                new_ops = []
                limits = [*instance.actor_budgets, *([0] * (count - 2))]
                for index, op in enumerate(instance.operations):
                    if op.name.startswith("background_"):
                        actor = 2 + index % (count - 2)
                        limits[op.actor] -= op.cost
                        limits[actor] += op.cost
                        op = replace(op, actor=actor)
                    new_ops.append(op)
                instance = replace(instance, actor_budgets=tuple(limits), operations=tuple(new_ops))
            ref = Reference(instance)
            record = {"instance": instance.name, "actors": count}
            for key in ("legacy_inspired", "one_observation"):
                metric = ref.solve(policy=baselines(ref)[key]).metrics
                record[key] = {"completion": float(metric.completion), "cost": float(metric.cost),
                               "starvation": float(metric.budget_dead_end)}
            records.append(record)
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a new output to preserve prior evidence")
    smoke = verify(args.source / "smoke")["results"]
    heldout = verify(args.source / "heldout")["results"]
    reuse = Reference(progressive("summation-witness", "reusable", spare=0))
    proposed = (0, 1, 2)
    reuse_budget, summed_budget = (reuse.viable_budget(reuse.initial(), proposed, summed=flag)
                                   for flag in (False, True))
    assert reuse.fits(reuse.initial(), proposed) and reuse_budget and not summed_budget
    actor = Reference(replace(progressive("actor-witness", "actor_tight", spare=1), budget=20))
    proposal = (0, 1, 3)
    assert actor.fits(actor.initial(), proposal) and not actor.viable_budget(actor.initial(), proposal)
    penalty = 500
    progressive_row, tight = (case["rows"] for case in smoke[:2])
    actor_examples = actor_sensitivity()
    save(args.out, {
        "script_sha256": digest(Path(__file__).read_bytes()),
        "observations": third_observation(),
        "summed_reservation": {"proposal": [reuse.ops[i].name for i in proposed],
                               "support_wise": reuse_budget, "summed": summed_budget},
        "actor_reservation": {"global_limit": actor.instance.budget, "actor_limits": actor.instance.actor_budgets,
                              "hard_cap_admissible": True, "support_wise_admissible": False},
        "irreversible_charge": {"with_protection": tight["one_observation"]["completion"],
                                "without_protection": tight["legacy_inspired"]["completion"]},
        "overhead_threshold": {"static_objective": progressive_row["best_fixed_list"]["objective_ms"],
                               "adaptive_objective": progressive_row["one_observation"]["objective_ms"],
                               "illustrative_extra_blocking_ms": penalty,
                               "adjusted_adaptive_objective": progressive_row["one_observation"]["objective_ms"] + penalty},
        "negative_control_ties": sum(case["family"] == "negative"
                                     and case["rows"]["exact"]["objective_ms"] == case["rows"]["one_observation"]["objective_ms"]
                                     for case in heldout),
        "third_party_actor_distribution": actor_examples,
        "actor_completion_means": {count: {key: mean(row[key]["completion"] for row in actor_examples if row["actors"] == count)
                                           for key in ("legacy_inspired", "one_observation")}
                                   for count in (2, 3, 4)},
    })
    print(args.out)


if __name__ == "__main__":
    main()
