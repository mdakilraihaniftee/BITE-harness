"""Independent physical-event replay and exhaustive static permissions."""

from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations
from math import lcm
from time import perf_counter

from .matched_reference import MatchedReference
from .reference import Instance, Operation, Scenario


@dataclass(frozen=True)
class WorldReplay:
    time: Q
    starts: tuple[tuple[int, Q], ...]
    paid: tuple[int, ...]
    expenditure: tuple[Q, ...]


def replay(graph, permissions, variant, *, world_index, known=False, check_budget=True):
    """Execute selected permissions by events without using tails or network calculations."""
    ops = graph.operations
    required = graph.worlds[world_index].required
    possible = set(required) if known else set().union(*(w.required for w in graph.worlds))
    allowed = set(permissions) & possible
    completed, running, starts = set(), {}, {}
    time = Q()
    costs = [Q()] * (len(graph.budgets) if graph.budgets else max(op.actor for op in ops)+2)
    while not required <= completed:
        seen_probe = 0 in completed
        candidates = required if seen_probe else {j for j in possible if not ops[j].gated} | allowed
        for i in sorted(candidates - starts.keys()):
            op = ops[i]
            if not (set(op.parents) <= completed and (not op.gated or seen_probe or (i in allowed and op.early))):
                continue
            if not seen_probe and variant == "adopted" and any(ops[j].gated for j in op.parents):
                continue
            starts[i] = time
            running[i] = time + op.duration
            costs[0] += op.charge
            costs[op.actor+1] += op.charge
            if check_budget and graph.budgets and any(a>b for a,b in zip(costs,graph.budgets)):
                return None
        if not running:
            raise AssertionError("No next event in independently simulated DAG")
        time = min(running.values())
        for i in [i for i,t in running.items() if t == time]:
            completed.add(i)
            del running[i]
    return WorldReplay(time, tuple(sorted(starts.items())), tuple(sorted(starts)), tuple(costs))


def expected(graph, permissions, variant, *, known=False):
    traces = tuple(replay(graph,permissions,variant,world_index=w,known=known) for w in range(len(graph.worlds)))
    if any(t is None for t in traces):
        return None, traces
    value = sum(p * (t.time + graph.charge_weight * t.expenditure[0]) for p,t in zip(graph.probabilities(),traces))
    return value, traces


def all_subsets(graph):
    ids = [i for i,op in enumerate(graph.operations) if op.early]
    for k in range(len(ids)+1):
        yield from combinations(ids,k)


def subset_optimum(graph, variant):
    best = None
    visited = 0
    optima = []
    for selection in all_subsets(graph):
        visited += 1
        value, traces = expected(graph,selection,variant)
        if value is None:
            continue
        if best is None or value < best:
            best = value
            optima = []
        if value == best:
            # Keep actual charged early operations. Late unused permissions
            # do not distinguish otherwise identical static policies.
            optima.append(frozenset(i for i,t in traces[0].starts if graph.operations[i].gated and t < graph.tau))
    canonical = frozenset.intersection(*optima) if optima else frozenset()
    return best, canonical, visited


class GatedEventReference(MatchedReference):
    """General event-policy search with a membership-based physical guard."""

    def __init__(self, graph, variant, allow_early):
        self.graph = graph
        self.scale = lcm(*(Q(op.duration).denominator for op in graph.operations))
        mass_scale = lcm(*(Q(w.weight).denominator for w in graph.worlds))
        ops = tuple(Operation(op.name,pool=op.pool,actor=op.actor,cost=op.charge,dependencies=op.parents,
                              speculative=op.early and allow_early) for op in graph.operations)
        durations = tuple(int(o.duration * self.scale) for o in graph.operations)
        outcomes = tuple(Scenario(int(w.weight * mass_scale),durations,(str(i),*("ok" for _ in ops[1:])))
                         for i,w in enumerate(graph.worlds))
        limit = graph.budgets or graph.charge(range(len(ops)))
        pools = graph.capacities or tuple(len(ops) for _ in range(max(o.pool for o in ops)+1))
        super().__init__(Instance(graph.name,"gated-tail",ops,outcomes,pools,graph.workers or len(ops),
                                  limit[0],tuple(limit[1:]),graph.charge_weight*self.scale),
                         invariant=True, adopted=variant=="adopted")
        self.required = tuple(tuple(sorted(w.required)) for w in graph.worlds)

    def activation(self, i, state):
        if not self.graph.operations[i].gated:
            return True
        if state.observed[0] is None:
            return None if any(i in self.required[w] for w in state.support) else False
        return i in self.required[int(state.observed[0])]


def event_values(graph, variant, limits):
    values, statuses, work = {}, {}, {}
    for allowed in (False,True):
        model = GatedEventReference(graph,variant,allowed)
        suffix = str(int(allowed))
        began = perf_counter()
        result = model.solve(**limits)
        v = result.metrics.objective(model.instance) / model.scale if result.metrics else None
        values[f"v{suffix}"] = v
        statuses[f"v{suffix}"] = result.status
        work[f"v{suffix}"] = {"states":result.states,"seconds":perf_counter()-began}
        began = perf_counter()
        worlds = [model.solve(support=(w,),**limits) for w in range(len(graph.worlds))]
        complete = all(result.status=="EXACT" for result in worlds)
        values[f"w{suffix}"] = (sum(p*r.metrics.objective(model.instance)/model.scale for p,r in
                                    zip(graph.probabilities(),worlds)) if complete else None)
        statuses[f"w{suffix}"] = "EXACT" if complete else "LIMIT" if any(r.status=="LIMIT" for r in worlds) else "INFEASIBLE"
        work[f"w{suffix}"] = {"states":sum(r.states for r in worlds),"seconds":perf_counter()-began}
    return values,statuses,work
