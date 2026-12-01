"""Preregistered populations for the publication study."""

from dataclasses import replace
from itertools import product
from random import Random

from .final_cases import build, width_case
from .reference import FAIL, Instance, Operation, Reference, Scenario

SEEDS = {"development": 600719, "heldout": 914887, "analytical": 395147, "larger": 201653,
         "timing": 704129, "sensitivity": 808247, "robustness": 999329, "monte_carlo": 750113}
COUNTS = {"development": 60, "heldout": 240, "analytical": 20, "larger": 60,
          "timing": 24, "sensitivity": 48, "robustness": 48, "generation": 48}


def _limits(ops, worlds, slack, actor_count, loose_actors):
    caps = []
    for world in worlds:
        actor_costs = [0] * actor_count
        for op in ops:
            if all(world.outcomes[j] == value for j, value in op.when):
                actor_costs[op.actor] += op.cost
        caps.append((sum(actor_costs), *actor_costs))
    global_min, *actors = map(max, zip(*caps))
    return global_min + slack, tuple(cap + (slack if loose_actors or a % 2 == 0 else 0)
                                    for a, cap in enumerate(actors))


def factorial(tier, index):
    seed = SEEDS[tier]
    rng = Random(seed + index * 503)
    # Cross family with slack, width, overlap, and support without expanding
    # every factor into a Cartesian product. Measure achieved slack and overlap.
    family, slack, cycle = index % 4, (index // 4) % 3, index // 12
    support_count = 2 + (cycle + family) % 3
    if tier == "larger":
        case = build(seed, index + cycle * 7, "stress")
    elif tier == "analytical":
        case = build(seed, index, "analytical")
    else:
        case = build(seed, family + 4 * ((cycle + slack) % 5), "heldout")
    scenarios = case.scenarios[:support_count]
    if len(scenarios) < support_count and case.family != "negative":
        have = set(s.outcomes for s in scenarios)
        probes = [i for i, op in enumerate(case.operations) if not op.must_succeed]
        for values in product(("ok", FAIL), repeat=len(probes)):
            outcome = tuple(values[probes.index(i)] if i in probes else "ok" for i in range(len(case.operations)))
            if outcome not in have:
                scenarios += (Scenario(rng.randint(1, 9), scenarios[0].durations, outcome),)
                if len(scenarios) == support_count:
                    break
    durations = tuple(max(1, duration + (rng.randint(-1, 1) if tier == "analytical" else rng.randint(-120, 120)))
                      for duration in scenarios[0].durations)
    scenarios = tuple(replace(s, weight=rng.randint(1, 9), durations=durations) for s in scenarios)
    caps = (case.capacities[0], case.capacities[1], 1 + (cycle + family + slack) % 2, case.capacities[3])
    budget, actors = _limits(case.operations, scenarios, slack, len(case.actor_budgets), cycle % 2 == 0)
    return replace(case, name=f"pub-{tier}-{index:03d}", scenarios=scenarios, capacities=caps,
                   budget=budget, actor_budgets=actors)


def timing_case(index):
    family = ("duration_signal", "order_signal", "survival_signal", "uninformative", "explicit_duplicate", "late_signal")[index % 6]
    rng = Random(SEEDS["timing"] + index)
    a = rng.randrange(2, 5)
    ops = (Operation("early", must_succeed=False), Operation("other", pool=1, must_succeed=False),
           Operation("verification", pool=2, must_succeed=False),
           Operation("left", pool=3, when=((2, "ok"),), speculative=True),
           Operation("right", pool=3, when=((2, FAIL),), speculative=True))
    first = (a, a + 2, a + 8, a + 6, a + 6)
    changed = list(first)
    if family in {"duration_signal", "explicit_duplicate"}:
        changed[0] += 1
    elif family == "order_signal":
        changed[0], changed[1] = changed[1], changed[0]
    elif family == "survival_signal":
        changed[1] += 3
    elif family == "late_signal":
        changed[2] += 2
    early = FAIL if family == "explicit_duplicate" else "ok"
    return Instance(f"pub-timing-{index:03d}", family, ops, (
        Scenario(1 + index % 4, first, ("ok", "ok", "ok", "ok", "ok")),
        Scenario(1 + index % 3, tuple(changed), (early, "ok", FAIL, "ok", "ok")),
    ), (1, 1, 1, 1), 4, 5, (5,), 1)


def population(tier):
    if tier == "generation":
        for width, mode, worlds, actors in product((8, 16, 24, 30), (0, 1, 2), (2, 4), (1, 3)):
            case = width_case(width, mode == 0, worlds, actors)
            if mode == 1:
                ref = Reference(case)
                minimum = tuple(map(max, zip(*(ref.vector(row) for row in ref.required))))
                case = replace(case, budget=minimum[0] + 2, actor_budgets=tuple(v + 2 for v in minimum[1:]))
            yield replace(case, name=f"pub-width-{width}-{mode}-{worlds}-{actors}",
                          workers=min(case.workers, 5 if width >= 16 else case.workers))
    elif tier == "timing":
        yield from (timing_case(i) for i in range(COUNTS[tier]))
    else:
        yield from (factorial(tier, i) for i in range(COUNTS[tier]))


def misestimate(instance, variant):
    weights = [s.weight for s in instance.scenarios]
    factor = {"half": 0.5, "double": 2, "short": 0.65, "long": 1.65, "joint": 0.65}.get(variant, 1)
    if variant == "flat":
        weights = [1] * len(weights)
    elif variant in {"reverse", "joint"}:
        weights.reverse()
    elif variant in {"mild", "moderate"}:
        weights = [max(1, 4 * w + (1 if variant == "mild" else 3) * (-1)**i * (i + 1))
                   for i, w in enumerate(weights)]
    elif variant == "independent":
        probes = [i for i, op in enumerate(instance.operations) if not op.must_succeed]
        marginals = {(i, tag): 1 + sum(w.weight for w in instance.scenarios if w.outcomes[i] == tag)
                     for i in probes for tag in ("ok", FAIL)}
        from math import prod

        weights = [prod(marginals[i, w.outcomes[i]] for i in probes) for w in instance.scenarios]
    return replace(instance, scenarios=tuple(replace(world, weight=w,
        durations=tuple(max(1, round(factor * duration)) for duration in world.durations))
        for world, w in zip(instance.scenarios, weights)))
