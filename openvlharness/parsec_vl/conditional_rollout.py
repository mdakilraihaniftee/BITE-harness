"""Observable-state shielded rollout shared by the host controller and experiments."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations, islice
from math import isfinite
from random import Random
from time import perf_counter

from .contingent_decision import Prospect, probe_prediction, rank_prefixes
from .research.reference import Dispatch, Reference, State


@dataclass
class Generation:
    examined: int = 0
    resource_rejected: int = 0
    budget_rejected: int = 0
    yielded: int = 0


class BatchSpace:
    """One immutable budget and resource projection with local search telemetry."""

    def __init__(self, ref: Reference, state: State, *, exclude=(), shield=True, simplify=True):
        self.ref = ref
        self.state = state
        self.ready = tuple(i for i in ref.ready(state) if i not in exclude)
        self.pool = tuple(op.pool for op in ref.ops)
        self.free_workers = ref.instance.workers - len(state.running)
        occupied = Counter(self.pool[i] for i in state.running)
        self.free_pools = tuple(cap - occupied[i] for i, cap in enumerate(ref.instance.capacities))
        paid = set(ref.dispatched(state))
        worlds = [frozenset(ref.required[w]) for w in state.support]
        if not shield:
            worlds = [frozenset()]
        # Collapse equivalent obligations. Globally or locally slack dimensions
        # that cannot bind on this ready set add no constraints to the search.
        unique = dict.fromkeys(worlds) if simplify else worlds
        constraints = {}
        for required in unique:
            used = ref.vector(tuple(paid | required))
            for coord, cap in enumerate(ref.budgets):
                mask = tuple(i for i in self.ready if i not in required and ref.ops[i].cost
                             and (coord == 0 or coord == 1 + ref.ops[i].actor))
                limit = cap - used[coord]
                if not simplify or limit < sum(ref.ops[i].cost for i in mask):
                    key = (mask, len(constraints)) if not simplify else (mask, 0)
                    constraints[key] = min(limit, constraints.get(key, limit))
        self.initial_slack = tuple(constraints.values())
        self.contributions = {i: tuple(k for k, (mask, _) in enumerate(constraints) if i in mask) for i in self.ready}
        self.stats = Generation()

    def _resource_ok(self, batch):
        counts = Counter(self.pool[i] for i in batch)
        return len(batch) <= self.free_workers and all(count <= self.free_pools[pool] for pool, count in counts.items())

    def _budget_ok(self, batch):
        slack = list(self.initial_slack)
        for i in batch:
            for k in self.contributions[i]:
                slack[k] -= self.ref.ops[i].cost
                if slack[k] < 0:
                    return False
        return all(value >= 0 for value in slack)

    def allows(self, batch: Dispatch) -> bool:
        return (len(batch) == len(set(batch)) and all(i in self.contributions for i in batch)
                and (bool(batch) or bool(self.state.running))
                and self._resource_ok(batch) and self._budget_ok(batch))

    def conventional(self, checkpoint=lambda: None):
        if any(k < 0 for k in self.initial_slack):
            return
        # Enumerate only lists that can fit the worker count. Resource and
        # budget tests are applied before any continuation simulation.
        for count in range(1, min(self.free_workers, len(self.ready)) + 1):
            for batch in combinations(self.ready, count):
                self.stats.examined += 1
                if self.stats.examined % 64 == 0:
                    checkpoint()
                if not self._resource_ok(batch):
                    self.stats.resource_rejected += 1
                elif not self._budget_ok(batch):
                    self.stats.budget_rejected += 1
                else:
                    self.stats.yielded += 1
                    yield batch
        if self.state.running:
            self.stats.yielded += 1
            yield ()

    def structured(self, checkpoint=lambda: None, *, resource_only=False):
        slack = list(self.initial_slack)
        if any(k < 0 for k in slack):
            return
        pools = list(self.free_pools)

        def extend(start, batch):
            if len(batch) == self.free_workers:
                return
            for position in range(start, len(self.ready)):
                i = self.ready[position]
                self.stats.examined += 1
                if self.stats.examined % 64 == 0:
                    checkpoint()
                pool = self.pool[i]
                if pools[pool] <= 0:
                    self.stats.resource_rejected += 1
                    continue
                debits, amount = self.contributions[i], self.ref.ops[i].cost
                if not resource_only and any(amount > slack[k] for k in debits):
                    self.stats.budget_rejected += 1
                    continue
                proposed = (*batch, i)
                if resource_only and not self._budget_ok(proposed):
                    self.stats.budget_rejected += 1
                else:
                    self.stats.yielded += 1
                    yield proposed
                pools[pool] -= 1
                for k in debits:
                    slack[k] -= amount
                yield from extend(position + 1, proposed)
                for k in debits:
                    slack[k] += amount
                pools[pool] += 1

        yield from extend(0, ())
        if self.state.running:
            self.stats.yielded += 1
            yield ()

    def batches(self, generator, checkpoint=lambda: None):
        if generator == "conventional":
            return self.conventional(checkpoint)
        return self.structured(checkpoint, resource_only=generator == "resource")


@dataclass(frozen=True)
class Planning:
    generator: str = "structured"
    bounds: bool = False
    samples: int = 0
    seed: int = 13
    seconds: float = 0.025
    base: str = "posterior"
    mandatory: str = "critical"
    evaluate: bool = True
    bound: str | None = None
    pruning: str = "both"
    order: str = "canonical"
    world_order: str = "declared"
    cache: bool = True
    post_decision: bool = False
    anytime: bool = False
    gate: bool = False

    def __post_init__(self):
        if self.generator not in {"conventional", "resource", "generic", "structured"} or self.base not in {"wait", "posterior", "lookahead"}:
            raise ValueError("Unknown conditional planning mode")
        if not isfinite(self.seconds) or not self.seconds >= 0 or type(self.samples) is not int or self.samples < 0 or self.mandatory not in {"critical", "id"}:
            raise ValueError("Invalid conditional planning parameters")
        if self.bound not in {None, "none", "paid", "union", "critical_paid", "critical_union",
                              "resource_paid", "resource_union", "resource_generic"}:
            raise ValueError("Unknown continuation lower bound")
        if self.pruning not in {"both", "candidate", "partial"} or self.order not in {"canonical", "bound"}:
            raise ValueError("Unknown pruning or ordering mode")
        if self.world_order not in {"declared", "mass"}:
            raise ValueError("Unknown world ordering")


@dataclass
class Decision:
    batch: Dispatch
    base: Dispatch
    status: str
    generation: Generation
    candidates: int = 0
    evaluated: int = 0
    eliminated: int = 0
    worlds_evaluated: int = 0
    predicted_base: float | None = None
    predicted_selected: float | None = None
    generation_seconds: float = 0
    evaluation_seconds: float = 0
    candidate_eliminated: int = 0
    partial_eliminated: int = 0
    bounds_computed: int = 0
    bound_seconds: float = 0
    transitions: int = 0
    cache_hits: int = 0
    recoverable_ms: float | None = None
    deadline_overrun_seconds: float = 0
    eligible: int = 0


def _estimates(ref):
    scenarios = ref.instance.scenarios
    total = sum(world.weight for world in scenarios)
    durations = [sum(world.weight * world.durations[i] for world in scenarios) / total for i in range(len(ref.ops))]
    bottom = durations.copy()
    for i in reversed(range(len(ref.ops))):
        bottom[i] += max((bottom[j] for j, op in enumerate(ref.ops) if i in op.dependencies), default=0)
    return durations, bottom


def base_action(ref: Reference, state: State, config: Planning, space: BatchSpace | None = None) -> Dispatch:
    space = BatchSpace(ref, state) if space is None else space
    durations, bottom = _estimates(ref)
    ready = [i for i in space.ready if ref.activation(i, state) is True]
    if config.mandatory == "critical":
        ready.sort(key=lambda i: (-bottom[i], i))
    batch = ()
    for i in ready:
        if space.allows((*batch, i)):
            batch = (*batch, i)
    if config.base == "wait":
        return tuple(sorted(batch))

    def remaining(i):
        elapsed = state.time - state.start[i] if state.start[i] is not None else 0
        return max(0.0, durations[i] - elapsed)

    options = [
        Prospect(i, ref.ops[i].pool, durations[i], ref.ops[i].cost,
                 max((remaining(j) for j, _ in ref.ops[i].when if state.observed[j] is None), default=0),
                 frozenset(w for w in state.support if i in ref.required[w]))
        for i in space.ready if ref.activation(i, state) is None and space.allows((*batch, i))
    ]
    weights = tuple(world.weight for world in ref.instance.scenarios)
    probes = {j for operation in ref.ops for j, _ in operation.when}
    prediction = (probe_prediction([i for i in (*state.running, *batch) if i in probes], state.support,
                                   lambda w, i: ref.instance.scenarios[w].outcomes[i], remaining)
                  if config.base == "lookahead" else None)
    occupied = Counter(ref.ops[i].pool for i in batch)
    slots = {pool: free - occupied[pool] for pool, free in enumerate(space.free_pools)}
    for i in rank_prefixes(options, state.support, weights, ref.instance.cost_weight,
                           next_probe=prediction, slots=slots):
        if space.allows((*batch, i)):
            batch = (*batch, i)
    return tuple(sorted(batch))


class _Deadline(Exception):
    pass


class _Continuation:
    def __init__(self, ref, config, deadline):
        self.ref = ref
        self.config = config
        self.deadline = deadline
        self.cache = {}
        self.base_cache = {}
        self.successors = {}
        self.transitions = 0
        self.cache_hits = 0

    def world_value(self, state, candidate, world):
        ref = self.ref
        local = []
        while not ref.complete(state):
            if perf_counter() > self.deadline:
                raise _Deadline
            key = (state, candidate, world)
            if self.config.cache and key in self.cache:
                self.cache_hits += 1
                value = self.cache[key]
                break
            local.append(key)
            if not candidate and not state.running:
                value = None
                break
            arc = (state, candidate)
            next_by_world = self.successors.get(arc)
            if next_by_world is None:
                next_by_world = {w: item for _, item in ref.advance(state, candidate) for w in item.support}
                self.transitions += 1
                if self.config.post_decision:
                    self.successors[arc] = next_by_world
            else:
                self.cache_hits += 1
            state = next_by_world[world]
            # The realized schedule determines the successor, then the base
            # sees only the observation state and its compatible worlds.
            if state not in self.base_cache:
                self.base_cache[state] = base_action(ref, state, self.config)
            candidate = self.base_cache[state]
        else:
            value = state.time + ref.instance.cost_weight * ref.vector(ref.dispatched(state))[0]
        if self.config.cache:
            for key in local:
                self.cache[key] = value
        return value


def optimistic_value(ref, state, batch, world, bound="critical_union", *, elapsed=None):
    """Lower bound on absolute operational cost of any valid continuation."""
    scenario = ref.instance.scenarios[world]
    mandatory = set(ref.required[world])
    paid = set(ref.dispatched(state)).union(batch)
    weight = ref.instance.cost_weight
    amount = sum(ref.ops[i].cost for i in paid)
    if bound.endswith("union"):
        amount = sum(ref.ops[i].cost for i in mandatory | paid)
    if bound == "resource_generic":
        amount += sum(ref.ops[i].cost for i in mandatory if i not in paid)
    if bound in ("paid", "union"):
        return state.time + weight * amount
    return (elapsed if elapsed is not None else _time_bound(ref, state, world, bound.startswith("resource"))
            ) + weight * amount


def _time_bound(ref, state, world, resource=False):
    scenario = ref.instance.scenarios[world]
    mandatory = ref.required[world]
    finish = {}
    work = Counter()
    for i in mandatory:
        start = state.start[i]
        residual = scenario.durations[i] if start is None else max(0, start + scenario.durations[i] - state.time)
        if state.observed[i] is not None:
            finish[i] = 0
        elif start is not None:
            finish[i] = residual
            work[ref.ops[i].pool] += residual
        else:
            finish[i] = residual + max((finish[d] for d in ref.ops[i].dependencies), default=0)
            work[ref.ops[i].pool] += residual
    span = max(finish.values(), default=0)
    if resource:
        span = max(span, (sum(work.values()) + ref.instance.workers - 1) // ref.instance.workers,
                   *[(w + ref.instance.capacities[p] - 1) // ref.instance.capacities[p] for p, w in work.items()])
    return state.time + span


def world_weights(ref, state, config):
    weights = tuple(ref.instance.scenarios[i].weight for i in state.support)
    if not config.samples:
        return tuple(zip(state.support, weights))
    # Use the same draw sequence for every candidate, including in workers.
    samples = Counter(Random(config.seed).choices(state.support, weights=weights, k=config.samples))
    return tuple((world, samples[world]) for world in state.support if samples[world])


def continuation_job(job):
    """Evaluate one candidate in an existing Monte Carlo worker process."""
    ref, state, batch, config, frequencies, deadline = job
    evaluator = _Continuation(ref, config, deadline)
    score = 0
    for world, weight in frequencies:
        value = evaluator.world_value(state, batch, world)
        if value is None:
            return None
        score += weight * value
    return score


def select(ref: Reference, state: State, config: Planning, *, space=None, evaluator=None) -> Decision:
    """Select from observable state and retain only fully evaluated incumbents."""
    started = perf_counter()
    deadline = started + config.seconds
    space = BatchSpace(ref, state, simplify=config.generator != "generic") if space is None else space
    base = base_action(ref, state, config, space)
    decision = Decision(base, base, "base", space.stats, eligible=len(space.ready))
    if not config.evaluate or not config.seconds:
        decision.status = "disabled" if not config.evaluate else "deadline"
        return decision
    if not space.allows(base):
        decision.status = "no_action"
        return decision
    if len(space.ready) <= int(not state.running):
        decision.status = "single_action"
        return decision

    def expired():
        if perf_counter() > deadline:
            raise _Deadline

    mode = config.bound or ("critical_union" if config.bounds else "none")
    generator = space.batches(config.generator, expired)
    scores = _Continuation(ref, config, deadline)
    frequencies = world_weights(ref, state, config)
    if config.world_order == "mass":
        frequencies = tuple(sorted(frequencies, key=lambda entry: (-entry[1], entry[0])))
    total = sum(weight for _, weight in frequencies)
    incumbent = None
    evaluation_started = perf_counter()
    cost_weight = ref.instance.cost_weight
    requirements = {w: frozenset(ref.required[w]) for w, _ in frequencies}
    paid = frozenset(ref.dispatched(state))
    elapsed = {}
    unavoidable = {}

    def bound_for(batch):
        if mode == "none":
            return ()
        began = perf_counter()
        batch_cost = sum(ref.ops[i].cost for i in batch)
        values = []
        for world, weight in frequencies:
            if world not in elapsed:
                elapsed[world] = (state.time if mode in {"paid", "union"}
                                  else _time_bound(ref, state, world, mode.startswith("resource")))
                unavoidable[world] = sum(ref.ops[i].cost for i in paid | requirements[world])
            if mode.endswith("union"):
                amount = unavoidable[world] + sum(ref.ops[i].cost for i in batch if i not in requirements[world])
            else:
                amount = paid_cost + batch_cost
                if mode == "resource_generic":
                    amount += sum(ref.ops[i].cost for i in requirements[world] if i not in paid and i not in batch)
            values.append(weight * (elapsed[world] + cost_weight * amount))
        decision.bounds_computed += len(values)
        decision.bound_seconds += perf_counter() - began
        return tuple(values)

    paid_cost = sum(ref.ops[i].cost for i in paid)

    def priority(batch):
        return batch != base, batch

    def cannot_win(batch, lower):
        return incumbent is not None and (lower, priority(batch)) >= (incumbent, priority(decision.batch))

    def consider(batch, lower=()):
        nonlocal incumbent
        expired()
        remaining = sum(lower)
        if lower and config.pruning != "partial" and cannot_win(batch, remaining):
            decision.candidate_eliminated += 1
            return
        score = 0
        decision.evaluated += 1
        for j, (world, weight) in enumerate(frequencies):
            decision.worlds_evaluated += 1
            value = scores.world_value(state, batch, world)
            if value is None:
                return
            score += weight * value
            if lower and config.pruning != "candidate":
                remaining -= lower[j]
                if j + 1 < len(frequencies) and cannot_win(batch, score + remaining):
                    decision.partial_eliminated += 1
                    return
        if batch == base:
            decision.predicted_base = score / total
        if not cannot_win(batch, score):
            incumbent, decision.batch = score, batch

    try:
        if config.anytime and evaluator is None:
            # Evaluate the base before traversing the action space. A timeout
            # during enumeration or scoring keeps the last complete incumbent.
            consider(base)
            if config.gate:
                prefix = list(islice(generator, 4))
            else:
                prefix = []
            if config.gate and len(prefix) < 4:
                candidates = [batch for batch in prefix if batch != base]
                lowers = [(batch, bound_for(batch)) for batch in candidates]
                if mode != "none" and incumbent is not None:
                    floor = min((sum(lower) for _, lower in lowers), default=incumbent)
                    decision.recoverable_ms = max(0, incumbent - floor) / total
                decision.candidates = len(prefix)
                if decision.recoverable_ms == 0 and config.pruning != "partial":
                    decision.status = "certified"
                    decision.candidate_eliminated += len(candidates)
                elif decision.recoverable_ms is not None and decision.recoverable_ms <= max(
                    0.10, (perf_counter() - started) * 1000
                ):
                    decision.status = "gated"
                else:
                    for batch, lower in lowers:
                        consider(batch, lower)
            else:
                from itertools import chain

                for batch in chain(prefix, generator):
                    decision.candidates += 1
                    if batch != base:
                        consider(batch, bound_for(batch))
        else:
            candidates = []
            for batch in generator:
                expired()
                candidates.append(batch)
            decision.generation_seconds = perf_counter() - started
            decision.candidates = len(candidates)
            if len(candidates) <= 1:
                decision.status = "single_action"
                return decision
            evaluation_started = perf_counter()
            others = sorted(batch for batch in candidates if batch != base)
            if evaluator is not None:
                if mode != "none":
                    raise ValueError("Parallel rollout requires unpruned candidate evaluation")
                order = [base, *others]
                jobs = ((ref, state, batch, config, frequencies, deadline) for batch in order)
                try:
                    values = evaluator.evaluate_jobs(continuation_job, jobs, deadline)
                except _Deadline:
                    values = None
                if values is None:
                    raise _Deadline
                decision.evaluated = len(values)
                decision.worlds_evaluated = len(values) * len(frequencies)
                if values[0] is not None:
                    decision.predicted_base = values[0] / total
                for batch, value in zip(order, values):
                    if value is not None and not cannot_win(batch, value):
                        incumbent, decision.batch = value, batch
            else:
                consider(base)
                if config.order == "bound" or config.gate:
                    ordered = [(batch, bound_for(batch)) for batch in others]
                    if mode != "none" and incumbent is not None:
                        floor = min((sum(lower) for _, lower in ordered), default=incumbent)
                        decision.recoverable_ms = max(0, incumbent - floor) / total
                    if config.order == "bound":
                        ordered.sort(key=lambda pair: (sum(pair[1]), pair[0]))
                    for batch, lower in ordered:
                        consider(batch, lower)
                else:
                    for batch in others:
                        consider(batch, bound_for(batch))
        if decision.status == "base":
            decision.status = "sampled" if config.samples else "exact_expectation"
    except _Deadline:
        retained = config.anytime and incumbent is not None and decision.batch != base
        decision.status = "deadline_retained" if retained else "deadline"
        if not retained:
            decision.batch = base
            incumbent = None
    finally:
        decision.predicted_selected = incumbent / total if incumbent is not None else None
        decision.eliminated = decision.candidate_eliminated + decision.partial_eliminated
        decision.transitions = scores.transitions
        decision.cache_hits = scores.cache_hits
        decision.evaluation_seconds = perf_counter() - evaluation_started
        decision.deadline_overrun_seconds = max(0, perf_counter() - deadline)
    return decision
