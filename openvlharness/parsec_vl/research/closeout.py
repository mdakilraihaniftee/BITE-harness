"""Exact rational endpoints and executable evidence for the ICAPS closeout."""

from __future__ import annotations


from fractions import Fraction
from time import perf_counter

from .headroom import adopted_ref, analytic_world, weighted
from .reference import FAIL, State


def price_bounds(na_lower, na_upper, pi_lower, pi_upper):
    """Bounds for the difference between two nested minimization classes."""
    if not (na_lower <= na_upper and pi_lower <= pi_upper and pi_lower <= na_upper):
        raise ValueError("Inconsistent nonanticipative and perfect-information intervals")
    return max(Fraction(), na_lower - pi_upper), na_upper - pi_lower


def replay(instance, policy, *, support=None):
    """Replay the finite support independently of Reference transitions.

    A policy receives the same observable state for worlds with identical
    dispatch and event histories. Each decision is cached once, then replayed
    against every independently simulated world.
    """
    ops, worlds = instance.operations, instance.scenarios
    support = tuple(range(len(worlds))) if support is None else support
    required = [set(instance.required(w)) for w in worlds]
    choices = {}
    values = {}

    def active(i, state):
        outcomes = state.observed
        if any(outcomes[j] is not None and outcomes[j] != value for j, value in ops[i].when):
            return False
        if all(outcomes[j] == value for j, value in ops[i].when):
            return True
        return None if any(i in required[w] for w in state.support) else False

    def event(state, start, running, w):
        scenario = worlds[w]
        finish = {i: start[i] + scenario.durations[i] for i in running}
        end = min(finish.values())
        outcome = tuple(scenario.outcomes[i] if finish.get(i) == end else value
                        for i, value in enumerate(state.observed))
        return end, outcome

    for world in support:
        empty = (None,) * len(ops)
        state = State(0, empty, empty, support)
        visited = []
        while True:
            if all(active(i, state) is False or (active(i, state) is True
                       and state.observed[i] is not None and (state.observed[i] != FAIL or not op.must_succeed))
                   for i, op in enumerate(ops)):
                charge = sum(ops[i].cost for i, start in enumerate(state.start) if start is not None)
                values[world] = {"weight": worlds[world].weight, "ready_ms": state.time, "charge": charge,
                                 "objective": state.time + charge * instance.cost_weight, "events": visited}
                break
            if state not in choices:
                choices[state] = tuple(policy(state))
            batch = choices[state]
            if batch != tuple(sorted(set(batch))) or any(type(i) is not int or not 0 <= i < len(ops) for i in batch):
                raise ValueError("Invalid dispatch identities")
            for i in batch:
                op = ops[i]
                activation = active(i, state)
                if (state.start[i] is not None or activation is False or (activation is None and not op.speculative)
                        or any(state.observed[d] is None or (state.observed[d] == FAIL and ops[d].must_succeed)
                               or active(d, state) is not True for d in op.dependencies)):
                    raise ValueError("Illegal adopted-class action")
            running = tuple(i for i, start in enumerate(state.start)
                            if start is not None and state.observed[i] is None) + batch
            if not running:
                return None, values
            if len(running) > instance.workers or any(sum(ops[i].pool == p for i in running) > cap
                                                      for p, cap in enumerate(instance.capacities)):
                raise ValueError("Renewable capacity exceeded")
            start = tuple(state.time if i in batch else t for i, t in enumerate(state.start))
            charges = [sum(op.cost for op, t in zip(ops, start) if t is not None and op.actor == a)
                       for a in range(len(instance.actor_budgets))]
            if sum(charges) > instance.budget or any(x > b for x, b in zip(charges, instance.actor_budgets)):
                raise ValueError("Nonrenewable capacity exceeded")
            end, outcome = event(state, start, running, world)
            visited.append({"time": state.time, "batch": batch, "support": state.support,
                            "observed": state.observed, "next_time": end})
            compatible = tuple(w for w in state.support if event(state, start, running, w) == (end, outcome))
            state = State(end, start, outcome, compatible)
    total = sum(worlds[w].weight for w in support)
    score = sum(Fraction(values[w]["weight"] * values[w]["objective"], total) for w in support)
    return score, values


def perfect_world(ref, world, lower, *, max_states, timeout):
    """Search a matched deterministic event graph using an admissible lower bound.

    Keep exact feasible paths on limit. A deterministic state need only be
    visited once, since paid charge and absolute time are included in it.
    """
    from ..conditional_rollout import Planning, select

    start = perf_counter()
    root = ref.initial((world,))
    cache = {root: lower}
    seen = set()
    incumbent = None
    path = None
    frozen = {}

    def greedy(state):
        return select(ref, state, Planning(evaluate=False)).batch

    try:
        incumbent, replayed = replay(ref.instance, greedy, support=(world,))
    except ValueError:
        replayed = {}
    if incumbent is not None:
        path = replayed[world]["events"]
    stack = [(root, None)]
    # Store predecessors to reconstruct any incumbent without copying traces.
    while stack and (incumbent is None or incumbent > lower):
        if len(seen) >= max_states or perf_counter() - start >= timeout:
            break
        state, predecessor = stack.pop()
        if state in seen:
            continue
        seen.add(state)
        frozen[state] = predecessor
        bound = cache.pop(state)
        if incumbent is not None and bound >= incumbent:
            continue
        if ref.complete(state):
            value = ref.terminal(state, True).objective(ref.instance)
            if incumbent is None or value < incumbent:
                incumbent = value
                decisions = {}
                cursor = state
                while frozen[cursor] is not None:
                    parent, batch = frozen[cursor]
                    decisions[parent] = batch
                    cursor = parent
                value_check, replayed = replay(ref.instance, decisions.__getitem__, support=(world,))
                if value != value_check:
                    raise AssertionError("Independent event replay differs from solver")
                path = replayed[world]["events"]
            continue
        children = []
        for batch in ref.batches(state):
            (_, child), = ref.advance(state, batch)
            if child in seen:
                continue
            child_bound = cache.get(child)
            if child_bound is None:
                if ref.complete(child):
                    child_bound = ref.terminal(child, True).objective(ref.instance)
                else:
                    child_bound = analytic_world(ref, child, world)
                cache[child] = child_bound
            if incumbent is None or child_bound < incumbent:
                children.append((child_bound, child, batch))
        children.sort(key=lambda item: item[0], reverse=True)
        stack.extend((child, (state, batch)) for _, child, batch in children)
    exact = incumbent is not None and (not stack or incumbent == lower)
    return {"status": "EXACT" if exact else ("LIMIT" if stack else "INFEASIBLE"),
            "lower": str(incumbent if exact else lower), "upper": str(incumbent) if incumbent is not None else None,
            "states": len(seen), "seconds": perf_counter() - start, "events": path}


def perfect_information(instance, prior_worlds, *, max_states, timeout):
    ref = adopted_ref(instance)
    root = ref.initial()
    results = {}
    for world in root.support:
        prior = prior_worlds.get(str(world), {})
        lower = analytic_world(ref, root, world)
        if prior.get("analytic") is not None and Fraction(prior["analytic"]) != lower:
            raise ValueError("Historical analytical per-world bound differs")
        if prior.get("status") == "EXACT":
            lower = max(lower, Fraction(prior["exact"]))
        results[world] = perfect_world(ref, world, lower, max_states=max_states, timeout=timeout)
    lower = weighted(ref, root.support, {w: Fraction(v["lower"]) for w, v in results.items()})
    upper = (weighted(ref, root.support, {w: Fraction(v["upper"]) for w, v in results.items()})
             if all(v["upper"] is not None for v in results.values()) else None)
    return lower, upper, results
