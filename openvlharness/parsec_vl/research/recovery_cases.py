"""Track D workload families with alternative fulfillment (deterministic, seeded).

Families (structurally distinct generators, not reparameterisations of one template):

* ``disjoint``     probes reveal the world fully before any route choice (D1 regime).
* ``shared_prefix`` several routes in different worlds share a reusable prefix operation.
* ``early_commit`` the observation can only run after one route operation (OR
                    prerequisites), forcing a commitment before revelation (§94 family).
* ``progressive``  a first probe separates classes; a second probe that needs the
                    first refines them; route operations are partly shared within a class.
* ``multi_coord``  two actors with binding actor budgets and cross-actor alternative routes.
* ``loose``        generous budgets; every reasonable method should admit (generic-friendly control).

Budgets are set from each world's clairvoyant minimum completion cost plus a
seeded slack, so instances span viable, nonviable and tight regimes. Achieved
characteristics are recorded by ``describe``.
"""

from __future__ import annotations

from itertools import combinations
from random import Random

from .recovery import FAIL, Model, RInstance, ROp, RWorld

FAMILIES = ("disjoint", "shared_prefix", "early_commit", "progressive", "multi_coord", "loose")
SEEDS = {"analytical": 51711, "development": 77003, "heldout": 90127, "stress": 33331, "profiles": 41161}


def min_cost(instance, world):
    """Clairvoyant minimum global cost to satisfy one world (smallest budget with single-world viability)."""
    from dataclasses import replace

    from .recovery import per_world_affordable

    total = sum(op.cost for op in instance.ops)
    for budget in range(total + 1):
        trial = replace(instance, budget=budget, actor_budgets=(10**6,) * len(instance.actor_budgets))
        status, _ = per_world_affordable(trial, support=(world,), max_states=100_000, timeout=3)
        if status == "FEASIBLE":
            return budget
        if status == "LIMIT":
            raise RuntimeError(f"min_cost limit on {instance.name} world {world}")
    return None


def _min_cost_bruteforce(instance, world):
    """Independent subset enumeration of the same quantity (tests, tiny instances)."""
    m = Model(instance)
    n = m.n
    best = None
    for size in range(1, n + 1):
        for subset in combinations(range(n), size):
            cost = sum(instance.ops[i].cost for i in subset)
            if best is not None and cost >= best:
                continue
            chosen, have, grew = set(subset), set(), True
            while grew:
                grew = False
                for i in chosen - have:
                    if any(all(d in have and m.good(d, world) for d in alt) for alt in instance.ops[i].requires_any):
                        have.add(i)
                        grew = True
            if have == chosen and m.satisfied(world, have):
                best = cost
    return best


def _route_ops(rng, ops, count, actors, prefix=None):
    """Append ``count`` route chains (length 1-2) and return their op-id tuples."""
    routes = []
    for _ in range(count):
        first = len(ops)
        requires = ((prefix,),) if prefix is not None and rng.random() < 0.7 else ((),)
        ops.append(ROp(f"r{first}", actor=rng.randrange(actors), cost=rng.choice((1, 1, 2, 3)), requires_any=requires,
                       duration=rng.randrange(100, 1601, 50)))
        if rng.random() < 0.45:
            ops.append(ROp(f"r{first}b", actor=ops[first].actor, cost=rng.choice((1, 2)), requires_any=((first,),),
                           duration=rng.randrange(100, 1601, 50)))
            routes.append((first, first + 1))
        else:
            routes.append((first,))
    return routes


def build(family, seed, index, *, pool_size=None, worlds=None, requirements=None):
    rng = Random(seed * 7919 + index * 104729 + FAMILIES.index(family))
    worlds_n = worlds or rng.choice((2, 3, 4))
    actors = 2 if family == "multi_coord" else rng.choice((1, 1, 2))
    ops: list[ROp] = []
    labels = [f"w{w}" for w in range(worlds_n)]
    # Observation structure
    if family == "progressive":
        ops.append(ROp("q1", actor=0, cost=1))
        coarse = [f"c{w % 2}" for w in range(worlds_n)]
    elif family == "early_commit":
        pass
    else:
        ops.append(ROp("q", actor=0, cost=1))
    prefix = None
    if family == "shared_prefix":
        prefix = len(ops)
        ops.append(ROp("prefix", actor=0, cost=rng.choice((1, 2))))
    pool = _route_ops(rng, ops, pool_size or (rng.randrange(4, 7) if family != "loose" else 4), actors, prefix)
    if family == "early_commit":
        starters = tuple((r[0],) for r in pool[:3])
        q = len(ops)
        ops.append(ROp("q", actor=0, cost=1, requires_any=starters))
    if family == "progressive":
        q2 = len(ops)
        ops.append(ROp("q2", actor=0, cost=1, requires_any=((0,),)))
    n = len(ops)
    world_rows = []
    for w in range(worlds_n):
        outcomes = ["ok"] * n
        if family == "progressive":
            outcomes[0] = coarse[w]
            outcomes[q2] = labels[w]
        elif family == "early_commit":
            outcomes[q] = labels[w]
        else:
            outcomes[0] = labels[w]
        for i in range(n):
            if ops[i].name.startswith("r") and rng.random() < 0.12:
                outcomes[i] = FAIL
        reqs = []
        for _ in range(requirements or rng.choice((1, 1, 2))):
            options = rng.sample(pool, k=min(len(pool), rng.choice((2, 2, 3))))
            reqs.append(tuple(tuple(r) for r in options))
        # Evidence requires the identifying observation in every family except "loose".
        if family != "loose":
            reveal = q2 if family == "progressive" else (q if family == "early_commit" else 0)
            reqs.append(((reveal,),))
        world_rows.append(RWorld(rng.randrange(1, 10), tuple(outcomes), tuple(reqs)))
    draft = RInstance(f"{family}-{seed}-{index:03d}", tuple(ops), tuple(world_rows), 10**6, (10**6,) * actors, family)
    try:
        costs = [min_cost(draft, w) for w in range(worlds_n)]
        basis = "exact"
    except RuntimeError:
        # Exact single-world search hit its limit: use a valid upper bound on the minimum
        # (cheapest route per requirement with prerequisite closure) instead of resampling.
        from .recovery_admission import fixed_route_sets

        sets = fixed_route_sets(Model(draft), tuple(range(worlds_n)))
        costs = [sum(draft.ops[i].cost for i in sets[w]) for w in range(worlds_n)]
        basis = "greedy_upper"
    if any(c is None for c in costs):
        # Make every world individually satisfiable by adding a direct fallback route.
        return build(family, seed, index + 1000, pool_size=pool_size, worlds=worlds, requirements=requirements)
    slack = 6 if family == "loose" else rng.choice((0, 0, 1, 1, 2, 3))
    budget = max(costs) + slack
    if family == "multi_coord":
        actor_cap = max(sum(o.cost for o in ops if o.actor == a) for a in range(actors))
        actor_budgets = tuple(max(1, min(budget, actor_cap) - rng.choice((1, 2, 3))) for _ in range(actors))
    else:
        actor_budgets = (budget,) * actors
    name = draft.name if basis == "exact" else f"{draft.name}-ub"
    return RInstance(name, draft.ops, draft.worlds, budget, actor_budgets, family)


def population(tier, count):
    seed = SEEDS[tier]
    return [build(FAMILIES[i % len(FAMILIES)], seed, i) for i in range(count)]


def describe(instance):
    m = Model(instance)
    routes = [len(req) for w in instance.worlds for req in w.requirements]
    used = [set(i for req in w.requirements for r in req for i in r) for w in instance.worlds]
    overlap = [len(a & b) / len(a | b) for i, a in enumerate(used) for b in used[i + 1:] if a | b]
    or_prereqs = sum(len(op.requires_any) > 1 for op in instance.ops)
    return {"family": instance.family, "operations": m.n, "worlds": len(instance.worlds),
            "actors": len(instance.actor_budgets), "requirements": sum(len(w.requirements) for w in instance.worlds),
            "mean_routes": sum(routes) / len(routes), "route_overlap": sum(overlap) / len(overlap) if overlap else 0.0,
            "or_prerequisites": or_prereqs, "budget": instance.budget, "actor_budgets": list(instance.actor_budgets),
            "failed_outcomes": sum(o == FAIL for w in instance.worlds for o in w.outcomes)}
