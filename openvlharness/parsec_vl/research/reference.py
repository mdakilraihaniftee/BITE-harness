"""Exact, event-driven scheduling over a finite joint scenario distribution.

Times are integer milliseconds. A scheduler observes time, dispatch history and
the entire simultaneous completion batch. A compatible scenario retains its
original relative weight. Duration, outcome and survival correlations are
therefore included without exposing the sampled scenario to a policy.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from time import perf_counter

FAIL = "failed"
Dispatch = tuple[int, ...]


@dataclass(frozen=True)
class Operation:
    name: str
    pool: int = 0
    actor: int = 0
    cost: int = 1
    dependencies: tuple[int, ...] = ()
    when: tuple[tuple[int, str], ...] = ()
    speculative: bool = False
    must_succeed: bool = True


@dataclass(frozen=True)
class Scenario:
    weight: int
    durations: tuple[int, ...]
    outcomes: tuple[str, ...]


@dataclass(frozen=True)
class Instance:
    name: str
    family: str
    operations: tuple[Operation, ...]
    scenarios: tuple[Scenario, ...]
    capacities: tuple[int, ...]
    workers: int
    budget: int
    actor_budgets: tuple[int, ...]
    cost_weight: int = 250  # milliseconds per charge, i.e. J = T + 0.25 C in seconds

    def __post_init__(self):
        size = len(self.operations)
        if not size or not self.scenarios or len({op.name for op in self.operations}) != size:
            raise ValueError("Nonempty graph, unique operations and scenario support required")
        if self.workers <= 0 or any(c <= 0 for c in self.capacities):
            raise ValueError("Resource capacities must be positive")
        if min(self.budget, self.cost_weight, *self.actor_budgets) < 0:
            raise ValueError("Budgets and cost weight must be nonnegative")
        for index, op in enumerate(self.operations):
            if not (0 <= op.pool < len(self.capacities) and 0 <= op.actor < len(self.actor_budgets)):
                raise ValueError("Operation specifies an unknown resource or actor")
            if op.cost < 0 or any(dep < 0 or dep >= index for dep in op.dependencies):
                raise ValueError("Costs must be nonnegative and dependencies must be in topological order")
            if any(not 0 <= source < index or self.operations[source].when for source, _ in op.when):
                raise ValueError("Guards must refer to earlier unconditional observations")
        for scenario in self.scenarios:
            if (scenario.weight <= 0 or len(scenario.durations) != size or len(scenario.outcomes) != size
                    or any(type(d) is not int or d <= 0 for d in scenario.durations)
                    or any(not isinstance(v, str) or not v for v in scenario.outcomes)):
                raise ValueError("Each scenario needs positive weight, positive integer times and explicit outcomes")
            required = set(self.required(scenario))
            if any(dep not in required for index in required for dep in self.operations[index].dependencies):
                raise ValueError("Every required operation must also require its prerequisites")

    def required(self, scenario: Scenario) -> Dispatch:
        return tuple(i for i, op in enumerate(self.operations)
                     if all(scenario.outcomes[j] == value for j, value in op.when))


@dataclass(frozen=True)
class State:
    time: int
    start: tuple[int | None, ...]
    observed: tuple[str | None, ...]
    support: tuple[int, ...]

    @property
    def running(self) -> Dispatch:
        return tuple(i for i, start in enumerate(self.start) if start is not None and self.observed[i] is None)


@dataclass(frozen=True)
class Metrics:
    completion: Fraction
    elapsed_ms: Fraction  # time to answer or dead end
    cost: Fraction
    drain_ms: Fraction
    waste: Fraction
    budget_dead_end: Fraction

    def objective(self, instance: Instance) -> Fraction | None:
        if self.completion != 1:
            return None
        return self.elapsed_ms + instance.cost_weight * self.cost


@dataclass
class Solution:
    status: str
    metrics: Metrics | None
    initial: Dispatch | None
    states: int
    cache_hits: int
    wall_seconds: float
    policy: dict[State, Dispatch]
    actions: int = 0


class SearchLimit(Exception):
    """A bounded search did not establish an optimum."""


class Reference:
    """Enumerate feasible dispatch batches, including waiting for the next event."""

    def __init__(self, instance: Instance):
        self.instance = instance
        self.ops = instance.operations
        self.required = tuple(instance.required(w) for w in instance.scenarios)
        self.budgets = (instance.budget, *instance.actor_budgets)

    def initial(self, support: tuple[int, ...] | None = None) -> State:
        blank = (None,) * len(self.ops)
        return State(0, blank, blank, support if support is not None else tuple(range(len(self.required))))

    def vector(self, ops: tuple[int, ...]) -> tuple[int, ...]:
        actors = [0] * len(self.instance.actor_budgets)
        for i in ops:
            op = self.ops[i]
            actors[op.actor] += op.cost
        return (sum(actors), *actors)

    def dispatched(self, state: State) -> Dispatch:
        return tuple(i for i, start in enumerate(state.start) if start is not None)

    def activation(self, i: int, state: State) -> bool | None:
        checks = [(state.observed[j], result) for j, result in self.ops[i].when]
        if any(observed is not None and observed != outcome for observed, outcome in checks):
            return False
        return None if any(observed is None for observed, _ in checks) else True

    def ready(self, state: State) -> Dispatch:
        return tuple(i for i, op in enumerate(self.ops) if state.start[i] is None
                     and all(state.observed[j] not in (None, FAIL) for j in op.dependencies)
                     and (self.activation(i, state) is True
                          or (op.speculative and self.activation(i, state) is None)))

    def fits(self, state: State, batch: Dispatch) -> bool:
        running = (*state.running, *batch)
        if len(running) > self.instance.workers:
            return False
        pools = [0] * len(self.instance.capacities)
        for i in running:
            pools[self.ops[i].pool] += 1
        if any(used > limit for used, limit in zip(pools, self.instance.capacities)):
            return False
        spent = self.vector((*self.dispatched(state), *batch))
        return all(cost <= cap for cost, cap in zip(spent, self.budgets))

    def batches(self, state: State):
        ready = self.ready(state)
        for size in range(min(len(ready), self.instance.workers - len(state.running)), 0, -1):
            for batch in combinations(ready, size):
                if self.fits(state, batch):
                    yield batch
        if state.running:
            yield ()

    def viable_budget(self, state: State, batch: Dispatch, *, summed: bool = False) -> bool:
        # Every dispatch is already paid. Count each necessary operation once
        # for each still-possible continuation, including other actors' work.
        paid = set(self.dispatched(state)).union(batch)
        obligations = [paid.union(self.required[i]) for i in state.support]
        if summed:
            obligations = [set.union(*obligations)]
        return all(all(cost <= cap for cost, cap in zip(self.vector(tuple(ops)), self.budgets))
                   for ops in obligations)

    def complete(self, state: State) -> bool:
        return all(self.activation(i, state) is False or (
            self.activation(i, state) is True and state.observed[i] is not None
            and (state.observed[i] != FAIL or not op.must_succeed)
        ) for i, op in enumerate(self.ops))

    def weight(self, support: tuple[int, ...]) -> int:
        return sum(self.instance.scenarios[i].weight for i in support)

    def advance(self, state: State, batch: Dispatch):
        start = list(state.start)
        for i in batch:
            start[i] = state.time
        running = (*state.running, *batch)
        groups = defaultdict(list)
        for i in state.support:
            scenario = self.instance.scenarios[i]
            finishes = {op: start[op] + scenario.durations[op] for op in running}
            time = min(finishes.values())
            observed = list(state.observed)
            for op in running:
                if finishes[op] == time:
                    observed[op] = scenario.outcomes[op]
            groups[time, tuple(observed)].append(i)
        total = self.weight(state.support)
        return [(Fraction(self.weight(tuple(support)), total), State(time, tuple(start), outcome, tuple(support)))
                for (time, outcome), support in groups.items()]

    def terminal(self, state: State, complete: bool) -> Metrics:
        paid = set(self.dispatched(state))
        total = self.weight(state.support)
        waste, drain, starvation = 0, 0, 0
        for world in state.support:
            scenario = self.instance.scenarios[world]
            required = set(self.required[world])
            waste += scenario.weight * self.vector(tuple(paid - required))[0]
            drain += scenario.weight * max([state.time, *(
                state.start[i] + scenario.durations[i] for i in state.running)])
            if not complete and any(cost > cap for cost, cap in zip(
                self.vector(tuple(paid | required)), self.budgets
            )):
                starvation += scenario.weight
        return Metrics(Fraction(complete), Fraction(state.time), Fraction(self.vector(tuple(paid))[0]),
                       Fraction(drain, total), Fraction(waste, total), Fraction(starvation, total))

    def solve(self, *, policy: Callable[[State], Dispatch] | None = None,
              support: tuple[int, ...] | None = None, max_states: int = 100_000,
              timeout: float = 10.0, retain_policy: bool = False) -> Solution:
        began = perf_counter()
        memo, choices = {}, {}
        states = hits = evaluated = 0

        def visit(state: State) -> Metrics | None:
            nonlocal states, hits, evaluated
            if state in memo:
                hits += 1
                return memo[state]
            if states >= max_states or perf_counter() - began >= timeout:
                raise SearchLimit
            states += 1
            if self.complete(state):
                value = self.terminal(state, True)
            else:
                actions = self.batches(state)
                if policy is not None:
                    batch = policy(state)
                    if type(self).batches is Reference.batches:
                        legal = ((bool(batch) or bool(state.running)) and tuple(sorted(set(batch))) == batch
                                 and all(i in self.ready(state) for i in batch) and self.fits(state, batch))
                    else:
                        legal = batch in tuple(actions)
                    if not legal:
                        if batch:
                            raise ValueError(f"Illegal policy dispatch {batch} at {state}")
                        actions = ()
                    else:
                        actions = (batch,)
                value, best = None, None
                for batch in actions:
                    evaluated += 1
                    branches = []
                    for probability, successor in self.advance(state, batch):
                        outcome = visit(successor)
                        if outcome is None:
                            break
                        branches.append((probability, outcome))
                    else:
                        candidate = average(branches)
                        score = candidate.objective(self.instance)
                        if policy is not None or (score is not None and (value is None or score < value.objective(self.instance))):
                            value, best = candidate, batch
                if best is not None and (retain_policy or state == root):
                    choices[state] = best
                if value is None and policy is not None:
                    value = self.terminal(state, False)
            memo[state] = value
            return value

        root = self.initial(support)
        try:
            result = visit(root)
        except SearchLimit:
            return Solution("LIMIT", None, None, states, hits, perf_counter() - began, {}, evaluated)
        status = "INFEASIBLE" if result is None else "EXACT" if policy is None else "EVALUATED"
        return Solution(status, result, choices.get(root), states, hits, perf_counter() - began, choices, evaluated)

    def clairvoyant(self, **limits) -> Metrics | None:
        branches = []
        for i, scenario in enumerate(self.instance.scenarios):
            solution = self.solve(support=(i,), **limits)
            if solution.status != "EXACT":
                return None
            branches.append((Fraction(scenario.weight, self.weight(self.initial().support)), solution.metrics))
        return average(branches)


def average(branches: list[tuple[Fraction, Metrics]]) -> Metrics:
    return Metrics(*(sum((p * getattr(v, key) for p, v in branches), Fraction())
                     for key in Metrics.__dataclass_fields__))
