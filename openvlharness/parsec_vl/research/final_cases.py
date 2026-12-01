"""Seeds and workload construction for the matched rollout study."""

from dataclasses import replace
from random import Random

from .reference import FAIL, Instance, Operation, Scenario

SEEDS = {"analytical": 884409, "pilot": 331807, "heldout": 577019, "stress": 861493, "robustness": 291431}
FAMILIES = ("low_reuse", "shared_prefix", "three_observations", "negative")
SIZES = {"analytical": 16, "pilot": 40, "heldout": 96, "stress": 36, "robustness": 24}


def build(seed, index, tier):
    rng = Random(seed + index * 1009)
    family = FAMILIES[index % len(FAMILIES)]
    stress = tier == "stress"
    analytical = tier == "analytical"
    n_actors = 1 + (index // 4) % 3
    if family == "three_observations" and analytical:
        probe_count = 2
    else:
        probe_count = 3 if family == "three_observations" else 2
    n_worlds = 2 + (index // 2) % 3
    n = (12 + 8 * ((index // 3) % 3) + (2 if index % 5 == 0 else 0) if stress
         else (5 if family == "shared_prefix" else 4) if analytical
         else 4 + 2 * ((index // 4) % 4))
    n = max(n, probe_count + (3 if family == "shared_prefix" else 2))
    timing = (0.5, 1, 2)[(index // 3) % 3]
    tightness = (0.70, 0.90, 1.00)[(index // 7) % 3]
    pool_capacity = 1 if (index // 5) % 2 == 0 else 2
    weighted = index % 5 > 1
    capacities = (1, 1, pool_capacity, 2 if stress else 1)
    workers = (3 + (index // 4) % 3) if stress else (2 + (index // 4) % 3)
    if family == "negative":
        probes = [Operation(f"mandatory{i}", pool=i % 2) for i in range(probe_count)]
    else:
        probes = [Operation(f"probe{i}", pool=i if i < 2 else 3,
                            actor=i % n_actors, must_succeed=False) for i in range(probe_count)]
    outcomes = [(a, b, c)[:probe_count] for a, b, c in (
        ("ok", "ok", "ok"), (FAIL, "ok", FAIL), ("ok", FAIL, FAIL), (FAIL, FAIL, "ok"))]
    if probe_count == 2:
        if index % 2:
            rng.shuffle(outcomes)
    if family == "negative":
        outcomes = [("ok",) * probe_count]
    else:
        outcomes = outcomes[:n_worlds]
    ops = probes.copy()
    tail = n - probe_count
    for k in range(tail):
        cost = rng.choice((1, 2, 3)) if weighted else 1
        pool = 2 if k < 3 or stress else 2 + k % 2
        # Guard groups share a prefix only in the reusable stratum.
        actor = k % n_actors
        signal = "ok" if k % 2 == 0 else FAIL
        guards = ((0, signal), (probe_count - 1, "ok"))
        deps = ()
        if family == "shared_prefix":
            guards = ((probe_count - 1, "ok"),) if k == 0 else guards
            deps = (probe_count,) if k and (k <= 2 or k % 3 == 0) else ()
            if deps:
                actor = 0
        elif family == "three_observations":
            guards = ((1, signal), (probe_count - 1, "ok")) if probe_count == 3 else guards
        elif family == "negative":
            guards = ()
            deps = (probe_count + k - 1,) if k >= 2 and k % 3 == 2 else ()
        if stress and k >= tail // 2:
            guards = ()
            deps = ()
            pool = k % 4
        ops.append(Operation(f"task{k}", pool, actor, cost, deps, guards, bool(guards)))
    nominal = 2 if analytical else 600
    times = [max(1, round(nominal * timing)), nominal * 3 + rng.randint(0, nominal)]
    if probe_count == 3:
        times.append(nominal * 4)
    times.extend(rng.randint(nominal, nominal * 3) for _ in range(tail))
    if index % 3 == 0 and not analytical:
        times[0] += nominal // 3
    factor_a, factor_b = rng.randrange(2, 7), rng.randrange(2, 7)
    worlds = tuple(Scenario((factor_a if values[0] == "ok" else 9 - factor_a)
                            * (factor_b if values[1] == "ok" else 9 - factor_b)
                            if family == "low_reuse" and len(outcomes) == 4 else rng.randrange(1, 8),
                            tuple(times), (*values, *("ok" for _ in range(tail))))
                   for values in outcomes)
    required = [tuple(op for op in ops if all(world.outcomes[i] == value for i, value in op.when))
                for world in worlds]
    max_cost = max(sum(op.cost for op in row) for row in required)
    global_budget = max(max_cost, round(max_cost / tightness))
    actor_max = [max(sum(op.cost for op in row if op.actor == actor) for row in required) for actor in range(n_actors)]
    actor_budgets = tuple(x + (global_budget - max_cost if (index + actor) % 4 else 0)
                          for actor, x in enumerate(actor_max))
    return Instance(f"v3-{tier}-{index:03d}", family, tuple(ops), worlds, capacities, workers, global_budget,
                    actor_budgets, cost_weight=1 if analytical else 250)


def suite(tier):
    return (build(SEEDS[tier], index, tier) for index in range(SIZES[tier]))


def time_signal():
    """A timing-aware scheduler can distinguish histories with identical text."""
    ops = (Operation("early", must_succeed=False), Operation("late", pool=1, must_succeed=False),
           Operation("left", pool=2, speculative=True, when=((1, "ok"),)),
           Operation("right", pool=2, speculative=True, when=((1, FAIL),)))
    return Instance("timing-informative", "diagnostic", ops,
                    (Scenario(1, (2, 9, 10, 10), ("ok", "ok", "ok", "ok")),
                     Scenario(1, (3, 9, 10, 10), ("ok", FAIL, "ok", "ok"))),
                    (1, 1, 1), 3, 4, (4,), 1)


def width_case(width, tight, worlds, actors):
    """Pure root-epoch profile with controllable ready width and real overlap."""
    ops = (Operation("probe", pool=0, must_succeed=False), *(
        Operation(f"candidate{i}", pool=1 + i % 3, actor=i % actors, cost=1 + i % 3,
                  when=((0, f"w{i % worlds}"),), speculative=True)
        for i in range(width)))
    scenarios = tuple(Scenario(1 + i, (1200, *([1000] * width)), (f"w{i}", *(["ok"] * width)))
                      for i in range(worlds))
    unpaid = [[op for op in ops if all(world.outcomes[p] == v for p, v in op.when)] for world in scenarios]
    if tight:
        budget = max(sum(op.cost for op in row) for row in unpaid)
        actor_caps = tuple(max(sum(op.cost for op in row if op.actor == a) for row in unpaid) for a in range(actors))
    else:
        budget = sum(op.cost for op in ops)
        actor_caps = tuple(sum(op.cost for op in ops if op.actor == a) for a in range(actors))
    return Instance(f"width-{width}-{tight}-{worlds}-{actors}", "width", ops, scenarios, (1, 2, 2, 2),
                    5 if width >= 24 else 6,
                    budget, actor_caps)


def advertised_model(instance, variant):
    worlds = instance.scenarios
    weights = [world.weight for world in worlds]
    if variant == "reverse_prior":
        weights.reverse()
    elif variant == "flat_prior":
        weights = [1] * len(worlds)
    factor = {"short": 0.65, "long": 1.65}.get(variant, 1.0)
    return replace(instance, scenarios=tuple(
        replace(world, weight=weight, durations=tuple(max(1, round(factor * t)) for t in world.durations))
        for world, weight in zip(worlds, weights)))
