"""Progressive-observation experiment strata and policies."""

from __future__ import annotations

from dataclasses import replace
from itertools import permutations
from random import Random

from ..contingent_decision import Prospect, probe_prediction, rank_prefixes
from .policies import list_policy
from .reference import FAIL, Instance, Operation, Reference, Scenario

FAMILIES = ("independent", "correlated", "actor_tight", "reusable", "survival", "negative")
SEEDS = {"analytical": 56429, "pilot": 608477, "heldout": 324887, "stress": 145917, "frontier": 768523}


def progressive(name="progressive", family="correlated", *, durations=(1000, 2600, 2200, 2200),
                weights=(4, 1, 4, 1), spare=1, units=True, capacity=1, outcome_skew=False):
    good = "ok"
    ops = [
        Operation("early", must_succeed=False),
        Operation("late", pool=1, actor=1, must_succeed=False),
        Operation("left", pool=2, when=((0, good), (1, good)), speculative=True),
        Operation("right", pool=2, actor=1, cost=1 if units else 2,
                  when=((0, FAIL), (1, good)), speculative=True),
    ]
    if family == "actor_tight":
        ops.append(Operation("other_actor", pool=0, actor=1))
        ops.append(Operation("secondary", pool=2, actor=1, when=((1, FAIL),)))
    if family == "reusable":
        ops[2] = replace(ops[2], name="reusable_prefix", when=((1, good),))
        ops[3] = replace(ops[3], actor=0, dependencies=(2,))
        ops.append(Operation("left", pool=2, dependencies=(2,), when=((0, good), (1, good)), speculative=True))
    if family == "negative":
        ops[2] = replace(ops[2], speculative=False)
        ops[3] = replace(ops[3], speculative=False)
        ops = [*ops[:2], replace(ops[2], when=()), replace(ops[3], when=())]
    times = tuple(durations) + (950, 750)[:len(ops) - 4]
    worlds = []
    for index, (first, second) in enumerate(((good, good), (good, FAIL), (FAIL, good), (FAIL, FAIL))):
        if not weights[index]:
            continue
        actual = times
        if outcome_skew and second == FAIL:
            actual = (times[0], max(25, times[1] // 3), *times[2:])
        worlds.append(Scenario(weights[index], actual, (first, second, *(good for _ in ops[2:]))))
    costs = []
    for world in worlds:
        need = [op for op in ops if all(world.outcomes[i] == value for i, value in op.when)]
        costs.append([sum(op.cost for op in need), *(sum(op.cost for op in need if op.actor == a) for a in range(2))])
    budget, actor0, actor1 = map(max, zip(*costs))
    actor_buffer = 0 if family == "actor_tight" else spare
    return Instance(name, family, tuple(ops), tuple(worlds), (1, 1, capacity), 3,
                    budget + spare, (actor0 + actor_buffer, actor1 + actor_buffer))


def generated(tier):
    rng = Random(SEEDS[tier])
    repeats = {"analytical": 8, "pilot": 10, "heldout": 18, "stress": 6, "frontier": 4}[tier]
    families = ("independent", "correlated", "survival") if tier == "analytical" else FAMILIES
    for repeat in range(repeats):
        for family in families:
            durations = tuple(25 * k for k in (rng.randrange(12, 77), rng.randrange(65, 149),
                                               rng.randrange(37, 117), rng.randrange(37, 117)))
            if tier == "analytical":
                durations = tuple(d // 25 for d in durations)
            alpha, beta = rng.randint(2, 7), rng.randint(2, 7)
            weights = ((alpha * beta, alpha * (9 - beta), (9 - alpha) * beta, (9 - alpha) * (9 - beta))
                       if family == "independent" else tuple(rng.randint(1, 7) for _ in range(4)))
            if family in {"correlated", "actor_tight"} and repeat % 3 == 0:
                weights = (*weights[:3], 0)
            opts = dict(durations=durations, weights=weights, spare=repeat % 3,
                        units=tier == "analytical" or repeat % 2 == 0,
                        capacity=2 if repeat % 5 == 4 else 1, outcome_skew=family == "survival")
            name = f"v2-{tier}-{family}-{repeat:02d}"
            case = progressive(name, family, **opts)
            if tier == "analytical":
                case = replace(case, cost_weight=2)
            yield case


def mixed_stress(case, index):
    """Add independent and dependent mandatory work sharing the same resources."""
    count = 8 + index % 7
    offset = len(case.operations)
    background = tuple(Operation(f"background_{i}", pool=i % 3, actor=i % 2,
                                 dependencies=(offset + i - 2,) if i % 3 == 2 and i >= 2 else ())
                       for i in range(count))
    extra = tuple(100 + 90 * ((i + index) % 13) for i in range(count))
    scenarios = tuple(replace(world, durations=(*world.durations, *extra),
                              outcomes=(*world.outcomes, *("ok" for _ in background)))
                      for world in case.scenarios)
    actor_budgets = tuple(cap + sum(op.actor == actor for op in background)
                          for actor, cap in enumerate(case.actor_budgets))
    return replace(case, operations=(*case.operations, *background), scenarios=scenarios,
                   workers=2 + index % 4, budget=case.budget + count, actor_budgets=actor_budgets)


def frontier_cases():
    for case in generated("frontier"):
        if case.family not in {"actor_tight", "reusable", "correlated"}:
            continue
        ref = Reference(case)
        minimum = tuple(map(max, zip(*(ref.vector(row) for row in ref.required))))
        for slack in range(4):
            actor_slack = slack if case.family != "actor_tight" else 0
            yield replace(case, name=f"{case.name}-slack-{slack}", budget=minimum[0] + slack,
                          actor_budgets=tuple(amount + actor_slack for amount in minimum[1:]))


class RootOnly(Reference):
    """Optimize freely at launch and prohibit new speculative starts later."""

    def batches(self, state):
        for batch in super().batches(state):
            if state.time == 0 or all(self.activation(i, state) is True for i in batch):
                yield batch


def protected_priority(ref, ordering, *, protect=True):
    """Early-start priority list with a fixed eligible subset and order."""
    def dispatch(state):
        ready = ref.ready(state)
        batch = []
        for i in (*[i for i in ready if ref.activation(i, state) is True], *ordering):
            if i not in ready or i in batch or ref.activation(i, state) is False:
                continue
            proposal = (*batch, i)
            if not ref.fits(state, proposal):
                continue
            if protect and ref.activation(i, state) is None and not ref.viable_budget(state, proposal):
                continue
            batch.append(i)
        return tuple(sorted(batch))
    return dispatch


def fixed_orders(ref):
    choices = tuple(i for i, op in enumerate(ref.ops) if op.speculative)
    for count in range(len(choices) + 1):
        yield from permutations(choices, count)


def adaptive(ref, variant="lookahead", *, prior_weights=None, duration_multiplier=1.0, protect=True):
    original = tuple(w.weight for w in ref.instance.scenarios)
    prior_weights = original if prior_weights is None else prior_weights
    scenarios = ref.instance.scenarios
    all_support = ref.initial().support
    probes = set(j for operation in ref.ops for j, _ in operation.when)
    estimates = [
        duration_multiplier * sum(p * w.durations[i] for p, w in zip(prior_weights, scenarios)) / sum(prior_weights)
        for i in range(len(ref.ops))
    ]

    def dispatch(state):
        ready = ref.ready(state)
        batch = []
        for i in ready:
            if ref.activation(i, state) is True and ref.fits(state, (*batch, i)):
                batch.append(i)
        support = all_support if variant == "static" else state.support
        candidates = []
        for i in ready:
            if ref.activation(i, state) is not None or not any(i in ref.required[w] for w in state.support):
                continue
            # A deployed action binds only evidence already adopted by its actor.
            if any(ref.activation(parent, state) is not True for parent in ref.ops[i].dependencies):
                continue
            if ref.fits(state, (*batch, i)) and (not protect or ref.viable_budget(state, (*batch, i))):
                candidates.append(i)

        def remaining(i):
            elapsed = state.time - state.start[i] if state.start[i] is not None else 0
            return max(0, estimates[i] - elapsed)

        prospects = [
            Prospect(i, ref.ops[i].pool, estimates[i], ref.ops[i].cost,
                     max((remaining(probe) for probe, _ in ref.ops[i].when if state.observed[probe] is None), default=0),
                     frozenset(w for w in support if i in ref.required[w]))
            for i in candidates
        ]
        prediction = probe_prediction(tuple(i for i in (*state.running, *batch) if i in probes),
                                      support, lambda w, i: scenarios[w].outcomes[i], remaining
                                      ) if variant == "lookahead" else None
        slots = {pool: cap - sum(ref.ops[i].pool == pool for i in (*state.running, *batch))
                 for pool, cap in enumerate(ref.instance.capacities)}
        for i in rank_prefixes(prospects, support, prior_weights, ref.instance.cost_weight,
                               next_probe=prediction, slots=slots):
            proposal = (*batch, i)
            if ref.fits(state, proposal) and (not protect or ref.viable_budget(state, proposal)):
                batch.append(i)
        return tuple(sorted(batch))
    return dispatch


def baselines(ref):
    options = tuple(i for i, op in enumerate(ref.ops) if op.speculative)
    return {
        "serial": list_policy(ref, sequential=True),
        "early_start": list_policy(ref, critical=True),
        "ready_only": list_policy(ref, book="ready", speculate=options),
        "legacy_inspired": protected_priority(ref, options, protect=False),
        "joint_priority": protected_priority(ref, options),
        "scenario_selective": list_policy(ref, book="scenario", speculate=options, selective=True),
        "summed_obligations": list_policy(ref, book="summed", speculate=options),
        "static_prior": adaptive(ref, "static"),
        "posterior_greedy": adaptive(ref, "posterior"),
        "one_observation": adaptive(ref),
        "no_protection": adaptive(ref, protect=False),
    }
