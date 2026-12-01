"""Deterministic collections of compact conditional scheduling workloads."""

from __future__ import annotations

from dataclasses import asdict, replace
from random import Random

from .reference import FAIL, Instance, Operation, Scenario

FAMILIES = ("independent", "chain", "fork_join", "fallback", "exclusive", "contention",
            "shared_budget", "reuse", "misestimated", "unfavorable")


def diagnostic(scale=1000):
    ops = (Operation("probe"), Operation("A1", when=((0, "A"),), speculative=True),
           Operation("A2", dependencies=(1,), when=((0, "A"),), speculative=True),
           Operation("B1", when=((0, "B"),), speculative=True),
           Operation("B2", dependencies=(3,), when=((0, "B"),), speculative=True),
           Operation("B3", dependencies=(4,), when=((0, "B"),), speculative=True))
    return Instance("diagnostic", "exclusive", ops, (
        Scenario(1, (scale,) * 6, ("A", *("ok",) * 5)),
        Scenario(1, (scale,) * 6, ("B", *("ok",) * 5)),
    ), (2,), 2, 4, (4,), cost_weight=max(0, scale // 4))


def generated(seed: int, repeats: int, split: str):
    rng = Random(seed)
    for repeat in range(repeats):
        for family in FAMILIES:
            name = f"{split}-{family}-{repeat:02d}"
            workers = rng.choice((2, 3, 4))
            capacity = rng.choice((2, 2, 3))
            duration = [rng.randrange(150, 1701, 50) for _ in range(8)]
            p = rng.randrange(1, 10)
            slack = repeat % 3
            sensors = (Operation("probe", must_succeed=False),)
            if family == "independent":
                ops = tuple(Operation(f"tool{i}", pool=i % 2) for i in range(3 + repeat % 3))
            elif family == "chain":
                ops = tuple(Operation(f"tool{i}", dependencies=(i - 1,) if i else ()) for i in range(3 + repeat % 3))
            elif family == "fork_join":
                ops = (Operation("root"), Operation("left", dependencies=(0,)), Operation("right", pool=1, dependencies=(0,)),
                       Operation("join", dependencies=(1, 2)))
            elif family in ("fallback", "misestimated", "unfavorable"):
                end = 3 + repeat % 3
                ops = sensors + tuple(Operation(f"fallback{i}", pool=1, dependencies=(i - 1,) if i > 1 else (),
                                                when=((0, FAIL),), speculative=True) for i in range(1, end))
                if family == "unfavorable":
                    p, duration[0] = 1, 50
            else:
                a = (Operation("A1", when=((0, "A"),), speculative=True),
                     Operation("A2", dependencies=(1,), when=((0, "A"),), speculative=True))
                b = (Operation("B1", pool=1, when=((0, "B"),), speculative=True),
                     Operation("B2", pool=1, dependencies=(3,), when=((0, "B"),), speculative=True),
                     Operation("B3", pool=1, dependencies=(4,), when=((0, "B"),), speculative=True))
                ops = sensors + a + b[:2 + (repeat % 2 or family in ("reuse", "shared_budget"))]
                if family == "contention":
                    ops = tuple(replace(op, pool=0) for op in ops)
                    capacity = 1 + repeat % 2
                if family == "shared_budget":
                    ops = (*ops, Operation("other_actor", pool=1, actor=1, dependencies=(0,)))
                elif family == "reuse":
                    duration[0] = 1800
                    duration[3], duration[4] = 250, 250
            stochastic = any(op.when for op in ops)
            fallback = family in ("fallback", "misestimated", "unfavorable")
            tags = ("ok", FAIL) if fallback else ("A", "B")
            size = len(ops)
            times = tuple(duration[:size])
            tail = ("ok",) * (size - 1)
            worlds = (Scenario(1, times, ("ok", *tail)),) if not stochastic else (
                Scenario(10 - p, times, (tags[0], *tail)),
                Scenario(p, (times[0] + (400 if repeat % 2 and not fallback else 0), *times[1:]), (tags[1], *tail)),
            )
            required = [tuple(i for i, op in enumerate(ops) if all(w.outcomes[j] == v for j, v in op.when))
                        for w in worlds]
            total = max(map(len, required))
            actors = 1 + max(op.actor for op in ops)
            if fallback:
                # Production-mapped strata use one actor, unit calls, and fixed durations.
                capacities = (capacity, capacity)
                slack = repeat % 3
            else:
                capacities = (capacity, 1 + repeat % 2)
            actor_caps = tuple(max(sum(ops[i].actor == a for i in row) for row in required) + slack
                               for a in range(actors))
            yield Instance(name, family, ops, worlds, capacities, workers, total + slack, actor_caps)


def encode(instances):
    return {"schema": 1, "instances": [asdict(instance) for instance in instances]}


def decode(manifest):
    if manifest["schema"] != 1:
        raise ValueError("Unsupported instance manifest schema")
    out = []
    for row in manifest["instances"]:
        fields = {**row}
        fields["operations"] = tuple(Operation(**{**op, "dependencies": tuple(op["dependencies"]),
                                                  "when": tuple(tuple(pair) for pair in op["when"])})
                                     for op in row["operations"])
        fields["scenarios"] = tuple(Scenario(w["weight"], tuple(w["durations"]), tuple(w["outcomes"]))
                                    for w in row["scenarios"])
        for key in ("capacities", "actor_budgets"):
            fields[key] = tuple(row[key])
        out.append(Instance(**fields))
    if len({i.name for i in out}) != len(out):
        raise ValueError("Duplicate instance identity")
    return out
