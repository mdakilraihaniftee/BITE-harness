"""Track A: certified and achievable headroom of protected fixed-obligation policies.

Every quantity is expressed in the matched abstract objective
J = evidence-ready ms + cost_weight * global charged units, in the adopted,
supported-guard, world-invariant event class used by the publication study.

Lower bounds (all valid for the adopted nonanticipative optimum V*):

* ``analytic``: per world, max(critical path, pool workload / capacity,
  total workload / workers) over that world's required operations, plus the
  unavoidable union charge. Implemented independently of the rollout bounds.
* ``clairvoyant``: per world, an exact deterministic solve of the broader
  private-dependency class with the world known in advance; the analytic
  bound replaces any world whose solve reaches its limit.
* ``root_shared``: every nonanticipative policy chooses one root batch for all
  worlds. Minimising, over every root batch of the broader class, the weighted
  per-world clairvoyant (or analytic) continuation after that batch is a
  partial-information relaxation that is at least as tight as ``clairvoyant``
  up to solver limits.
* ``exact_private``: the private-dependency nonanticipative optimum, when
  solved, bounds the adopted optimum from below because the adopted class is
  a restriction with the same worlds and objective.

Upper bounds come from verified feasible nonanticipative policies of the
adopted class: recorded online policies, the evaluated fixed-list reference,
a generously bounded one-step rollout and a two-step rollout whose base is
that one-step rollout. A solved adopted optimum is both bounds.
"""

from __future__ import annotations

import copy
from dataclasses import replace
from fractions import Fraction
from time import perf_counter

from ..conditional_rollout import BatchSpace, Planning, select
from .matched_reference import MatchedReference
from .reference import Reference, State

ZERO = Fraction(0)


def adopted_ref(instance):
    return MatchedReference(instance, invariant=True, supported_guards=True, adopted=True)


def private_ref(instance):
    return MatchedReference(instance, invariant=True, supported_guards=True)


def relaxed_ref(instance):
    """Broadest class used by the archived clairvoyant relaxation."""
    return MatchedReference(instance, invariant=True)


def rooted(ref, state):
    """Return a solver copy whose search root is ``state``."""
    clone = copy.copy(ref)
    clone.initial = lambda support=None, _s=state: _s if support is None else replace(_s, support=support)
    return clone


def objective(ref, metrics):
    return None if metrics is None else metrics.objective(ref.instance)


# ---------------------------------------------------------------- analytic


def analytic_world(ref: Reference, state: State, world: int) -> Fraction:
    """Lower bound on the completion objective of one known world from ``state``.

    Required operations of ``world`` that are not yet observed must finish.
    A running operation finishes at start + duration. An unstarted one cannot
    start before ``state.time`` or before every prerequisite finishes, and
    occupies one worker and one slot of its pool for its whole duration. The
    charge is the union of paid and required identities, counted once.
    """
    inst = ref.instance
    durations = inst.scenarios[world].durations
    required = set(ref.required[world])
    finish = {}
    pending = []
    for i in range(len(ref.ops)):
        if i not in required:
            continue
        if state.observed[i] is not None:
            finish[i] = state.time
            continue
        if state.start[i] is not None:
            finish[i] = state.start[i] + durations[i]
            pending.append((i, state.start[i] + durations[i] - state.time))
            continue
        ready = max([state.time, *(finish.get(d, state.time) for d in ref.ops[i].dependencies)])
        finish[i] = ready + durations[i]
        pending.append((i, durations[i]))
    critical = max([state.time, *finish.values()])
    work = sum(Fraction(rest) for _, rest in pending)
    by_pool = {}
    for i, rest in pending:
        by_pool[ref.ops[i].pool] = by_pool.get(ref.ops[i].pool, 0) + rest
    resource = max([Fraction(state.time) + work / inst.workers,
                    *(Fraction(state.time) + Fraction(w, inst.capacities[p]) for p, w in by_pool.items())])
    paid = set(ref.dispatched(state))
    charge = ref.vector(tuple(paid | required))[0]
    return max(Fraction(critical), resource) + inst.cost_weight * charge


def weighted(ref, support, values):
    total = ref.weight(support)
    return sum((Fraction(ref.instance.scenarios[w].weight, total) * values[w] for w in support), ZERO)


def analytic_bound(instance):
    ref = relaxed_ref(instance)
    root = ref.initial()
    return weighted(ref, root.support, {w: analytic_world(ref, root, w) for w in root.support})


# ------------------------------------------------------------- clairvoyant


def world_solve(ref, state, world, limits):
    """Exact per-world deterministic optimum from ``state`` (or None at a limit)."""
    solver = rooted(ref, replace(state, support=(world,)))
    result = solver.solve(**limits)
    if result.status != "EXACT":
        return None, result
    return objective(ref, result.metrics), result


def clairvoyant_bound(instance, limits):
    ref = relaxed_ref(instance)
    root = ref.initial()
    worlds = {}
    values = {}
    for w in root.support:
        began = perf_counter()
        exact, result = world_solve(ref, root, w, limits)
        fallback = analytic_world(ref, root, w)
        values[w] = exact if exact is not None else fallback
        if exact is not None and exact < fallback:
            raise AssertionError(f"Analytic bound exceeds exact world optimum on {instance.name} world {w}")
        worlds[str(w)] = {"status": "EXACT" if exact is not None else "LIMIT", "analytic": str(fallback),
                          "exact": None if exact is None else str(exact), "states": result.states,
                          "seconds": perf_counter() - began}
    return weighted(ref, root.support, values), worlds


def root_shared_bound(instance, limits, *, seconds):
    """Partial-information relaxation sharing only the root batch across worlds."""
    ref = relaxed_ref(instance)
    root = ref.initial()
    began = perf_counter()
    batches = list(ref.batches(root))
    best, best_batch, solved, limited = None, None, 0, 0
    complete = True
    for batch in batches:
        if perf_counter() - began > seconds:
            complete = False
            break
        values = {}
        for w in root.support:
            successors = ref.advance(replace(root, support=(w,)), batch)
            (_, successor), = successors
            if ref.complete(successor):
                values[w] = objective(ref, ref.terminal(successor, True))
                continue
            exact, _ = world_solve(ref, successor, w, limits)
            if exact is None:
                limited += 1
                values[w] = analytic_world(ref, successor, w)
            else:
                solved += 1
                values[w] = exact
        value = weighted(ref, root.support, values)
        if best is None or value < best:
            best, best_batch = value, batch
    return {"value": None if not complete else str(best), "batch": best_batch, "batches": len(batches),
            "world_solves": solved, "world_limits": limited, "complete": complete,
            "seconds": perf_counter() - began}


# ---------------------------------------------------------- offline policies


def exact_row(ref, limits):
    began = perf_counter()
    result = ref.solve(**limits)
    value = objective(ref, result.metrics) if result.status == "EXACT" else None
    return {"status": result.status, "objective": None if value is None else str(value),
            "states": result.states, "seconds": perf_counter() - began}


def evaluate_policy(ref, decide, limits):
    """Exact expected objective of a nonanticipative policy (None at a limit)."""
    result = ref.solve(policy=decide, **limits)
    metrics = result.metrics
    if result.status != "EVALUATED" or metrics is None or metrics.completion != 1:
        return None, result
    return objective(ref, metrics), result


GENEROUS = Planning(seconds=30.0, bound="resource_union", post_decision=True, anytime=False, gate=False)


class OneStep:
    """Memoised generously bounded one-step rollout (complete unless a cap is hit)."""

    def __init__(self, ref, config=GENEROUS):
        self.ref, self.config, self.memo = ref, config, {}
        self.deadlines = 0
        self.seconds = 0.0

    def __call__(self, state):
        if state not in self.memo:
            began = perf_counter()
            decision = select(self.ref, state, self.config)
            self.seconds += perf_counter() - began
            self.deadlines += decision.status in {"deadline", "deadline_retained"}
            self.memo[state] = decision.batch
        return self.memo[state]


class TwoStep:
    """Nonanticipative two-step rollout: one-step rollout as the base policy.

    At an observable state each structurally legal, scenario-affordable batch
    (including the base batch of the one-step policy and legal waiting) is
    applied once and followed by the one-step rollout on every supported
    successor. The decision depends only on the observable state.
    """

    def __init__(self, ref, inner: OneStep, limits, *, seconds):
        self.ref, self.inner, self.limits, self.seconds = ref, inner, limits, seconds
        self.memo, self.values = {}, {}
        self.incomplete = 0
        self.evaluations = 0

    def value(self, state):
        if state not in self.values:
            if self.ref.complete(state):
                self.values[state] = objective(self.ref, self.ref.terminal(state, True))
            else:
                value, _ = evaluate_policy(rooted(self.ref, state), self.inner, self.limits)
                self.values[state] = value
        return self.values[state]

    def __call__(self, state):
        if state in self.memo:
            return self.memo[state]
        began = perf_counter()
        incumbent = self.inner(state)
        space = BatchSpace(self.ref, state)
        candidates = [incumbent, *(b for b in space.batches("structured") if b != incumbent)]
        if state.running and () not in candidates:
            candidates.append(())
        best, best_value = incumbent, None
        for batch in candidates:
            if perf_counter() - began > self.seconds:
                self.incomplete += 1
                break
            total = ZERO
            for probability, successor in self.ref.advance(state, batch):
                value = self.value(successor)
                if value is None:
                    total = None
                    break
                total += probability * value
            self.evaluations += 1
            if total is not None and (best_value is None or total < best_value):
                best, best_value = batch, total
        self.memo[state] = best
        return best


def offline_policies(instance, limits, *, two_step=True, decision_seconds=30.0):
    ref = adopted_ref(instance)
    rows = {}
    one = OneStep(ref, replace(GENEROUS, seconds=decision_seconds))
    began = perf_counter()
    value, result = evaluate_policy(ref, one, limits)
    rows["one_step_generous"] = {"objective": None if value is None else str(value), "status": result.status,
                                 "deadlines": one.deadlines, "decision_seconds": one.seconds,
                                 "decisions": len(one.memo), "seconds": perf_counter() - began}
    if two_step and value is not None:
        two = TwoStep(ref, one, limits, seconds=decision_seconds)
        began = perf_counter()
        value2, result2 = evaluate_policy(ref, two, limits)
        rows["two_step"] = {"objective": None if value2 is None else str(value2), "status": result2.status,
                            "incomplete_decisions": two.incomplete, "inner_deadlines": one.deadlines,
                            "decisions": len(two.memo), "continuations": len(two.values),
                            "evaluations": two.evaluations, "seconds": perf_counter() - began}
    return rows


def describe(instance):
    from .final_study import _design

    return _design(instance)


__all__ = [name for name in globals() if not name.startswith("_")]
