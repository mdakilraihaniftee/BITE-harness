"""Common decisions over actual observational support, with joint physical replay."""

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from math import inf

from .capacity_bounds import objective
from .normalform_model import available, replay
from .progressive_model import EXACT, fits


@dataclass(frozen=True)
class State:
    time: object
    support: tuple
    starts: tuple
    observed: tuple
    releases: tuple
    local_completion: bool


def choose(problem, state, *, order="critical", guidance=None):
    """This policy sees compatible support and physical observations only."""
    g = problem.model
    P = {i for i, s in enumerate(state.starts) if s != inf}
    complete = {i for i, x in enumerate(state.observed) if x is not None}
    active = P - complete
    capacities, demands = problem.physical_resources()
    load = [sum(demands[i][r] for i in active) for r in range(len(capacities))]
    worlds = tuple(g.worlds[w] for w in state.support)
    needed = frozenset().union(*(w.required for w in worlds))
    common = frozenset.intersection(*(w.required for w in worlds))
    if (
        problem.dispatch == "LOCAL_COMPLETION_EVENT"
        and state.time
        and not state.local_completion
    ):
        return ()

    def enabled(i):
        op = g.operations[i]
        if any(
            p not in complete
            or state.observed[p] == "failed"
            and g.operations[p].must_succeed
            for p in op.parents
        ):
            return False

        def guard(predicates, speculate):
            return all(
                state.observed[p] == x or speculate and state.observed[p] is None
                for p, x in predicates
            )

        return (
            guard(op.guard, op.speculative)
            and (
                g.adoption != "adopted"
                or all(guard(g.operations[j].guard, False) for j in op.parents)
            )
            and all(available(w.releases[i]) <= state.time for w in worlds)
        )

    def score(i):
        planned = (
            min((guidance[w][i] for w in state.support), default=inf)
            if guidance is not None
            else inf
        )
        duration = max(w.durations[i] for w in worlds)
        if order == "protected":
            return (i not in g.backbone, i not in common, i)
        if order == "mandatory":
            return (i not in common, i)
        if order == "critical":
            return (i not in common, -duration, i)
        if order == "latest":
            return (planned, i not in common, -duration, i)
        groups = defaultdict(set)
        if i in g.backbone:
            for w in worlds:
                groups[w.durations[i], w.outcomes[i]].update(w.required)
        reduction = len(needed) - max(map(len, groups.values()), default=len(needed))
        return (
            i not in g.backbone,
            -reduction,
            planned == inf,
            planned > state.time,
            i not in common,
            -duration,
            i,
        )

    batch = []
    for i in sorted((i for i in needed - P if enabled(i)), key=score):
        if not all(u + d <= c for u, d, c in zip(load, demands[i], capacities)):
            continue
        if not all(
            fits(g.charge(P | set(batch) | {i} | w.required), g.budget) for w in worlds
        ):
            continue
        batch.append(i)
        for r, d in enumerate(demands[i]):
            load[r] += d
    return tuple(batch)


def dispatch_policy(problem, *, order="critical", guidance=None):
    """Generate one observation-contingent schedule over the complete support."""
    problem.validate()
    g = problem.model
    N = len(g.operations)
    root = State(0, tuple(range(len(g.worlds))), (inf,) * N, (None,) * N, (), True)
    initial = defaultdict(list)
    for w in root.support:
        release = (
            tuple(i for i, r in enumerate(g.worlds[w].releases) if r == 0)
            if g.public_releases
            else ()
        )
        initial[release].append(w)
    todo = [
        State(0, tuple(w), root.starts, root.observed, release, True)
        for release, w in initial.items()
    ]
    tables = [None] * len(g.worlds)
    log = []
    while todo:
        state = todo.pop()
        wanted = frozenset().union(*(g.worlds[w].required for w in state.support))
        if all(state.observed[i] is not None for i in wanted):
            for w in state.support:
                tables[w] = state.starts
            continue
        batch = choose(problem, state, order=order, guidance=guidance)
        starts = list(state.starts)
        for i in batch:
            starts[i] = state.time
        starts = tuple(starts)
        log.append((state.time, state.support, batch))
        active = [
            i for i, s in enumerate(starts) if s != inf and state.observed[i] is None
        ]
        # A timed policy may wait to a declared common-safe date. Under the
        # information-event contract use an invariant release opportunity.
        clocks = []
        if problem.dispatch != "LOCAL_COMPLETION_EVENT":
            for i in range(N):
                known = tuple(g.worlds[w].releases[i] for w in state.support)
                if (
                    all(r is not None for r in known)
                    and max(known) > state.time
                    and (problem.dispatch == "TIMED" or len(set(known)) == 1)
                ):
                    clocks.append(max(known))
        # The next observation opportunity is the earliest event in any
        # compatible world, so noncompletion is observed by worlds surviving it.
        date = min(
            (
                *clocks,
                *(
                    starts[i] + g.worlds[w].durations[i]
                    for w in state.support
                    for i in active
                ),
                *(
                    r
                    for w in state.support
                    for r in g.worlds[w].releases
                    if g.public_releases and r is not None and r > state.time
                ),
            ),
            default=inf,
        )
        if date == inf:
            return {
                "status": "UPPER_BOUND_UNRESOLVED",
                "reason": "NO_FURTHER_PHYSICAL_EVENT",
                "order": order,
            }
        branches = defaultdict(list)
        for w in state.support:
            world = g.worlds[w]
            complete = tuple(
                (i, world.outcomes[i])
                for i in active
                if starts[i] + world.durations[i] == date
            )
            releases = tuple(
                i
                for i, r in enumerate(world.releases)
                if g.public_releases and r == date
            )
            branches[complete, releases].append(w)
        for (done, releases), support in branches.items():
            observed = list(state.observed)
            for i, outcome in done:
                observed[i] = outcome
            todo.append(
                State(
                    date,
                    tuple(support),
                    starts,
                    tuple(observed),
                    state.releases + releases,
                    bool(done),
                )
            )
    return {
        "status": "CANDIDATE",
        "starts": tuple(tables),
        "decisions": tuple(log),
        "order": order,
    }


def verify_policy(problem, starts, *, mode="expected", offset=None, slope=None):
    """Independent schedule validator. It never calls the policy or its simulator."""
    problem.validate()
    g = problem.model
    result = replay(
        g, starts, contract=problem.dispatch, compact=problem.dispatch == "TIMED"
    )
    for w, row in enumerate(starts):
        sweep = defaultdict(lambda: [0] * len(problem.capacities))
        for i, t in enumerate(row):
            if t == inf:
                continue
            if type(t) not in EXACT or t < 0:
                raise ValueError("Invalid physical launch date")
            stop = t + g.worlds[w].durations[i]
            for j, d in enumerate(problem.demands[i]):
                sweep[t][j] += d
                sweep[stop][j] -= d
        total = [0] * len(problem.capacities)
        for t in sorted(sweep):
            for j, d in enumerate(sweep[t]):
                total[j] += d
                if not 0 <= total[j] <= problem.capacities[j]:
                    raise ValueError("ORIGINAL_CUMULATIVE_CAPACITY")
    return result | {
        "value": objective(
            problem,
            result["completion"],
            tuple(v[0] for v in result["spend"]),
            mode,
            offset,
            slope,
        ),
        "verification": "ORIGINAL_OBJECTIVE_VERIFIED",
    }


def realize_historical(instance, graph, *, guidance=None, order="critical"):
    """Use the authoritative original scheduling transition and readiness rules."""
    from .normalform_historical import original_reference, replay_original

    ref = original_reference(instance)
    starts = [[inf] * len(instance.operations) for _ in instance.scenarios]

    def policy(state):
        paid = set(ref.dispatched(state))
        common = set.intersection(*(set(ref.required[w]) for w in state.support))
        required = set.union(*(set(ref.required[w]) for w in state.support))

        def key(i):
            t = (
                min(guidance[w][i] for w in state.support)
                if guidance is not None
                else inf
            )
            d = instance.scenarios[state.support[0]].durations[i]
            return {
                "protected": (i not in graph.backbone, i not in common, i),
                "mandatory": (i not in common, i),
                "critical": (i not in common, -d, i),
                "latest": (t, i not in common, -d, i),
                "informed": (
                    i not in graph.backbone,
                    t == inf,
                    t > state.time,
                    i not in common,
                    -d,
                    i,
                ),
            }[order]

        batch = []
        for i in sorted(set(ref.ready(state)) & required - paid, key=key):
            shifted = (*batch, i)
            if ref.fits(state, shifted) and ref.viable_budget(state, shifted):
                batch.append(i)
        for w in state.support:
            for i in batch:
                starts[w][i] = state.time
        return tuple(batch)

    try:
        solved = ref.solve(policy=policy, max_states=10000, timeout=0.5)
        if solved.metrics is None or solved.metrics.completion != 1:
            return {
                "status": "UPPER_BOUND_UNRESOLVED",
                "order": order,
                "reason": solved.status,
            }
        return {
            "status": "ORIGINAL_POLICY_FEASIBILITY_VERIFIED",
            "order": order,
            "replay": replay_original(instance, graph, tuple(map(tuple, starts))),
        }
    except (ValueError, AssertionError) as error:
        return {
            "status": "UPPER_BOUND_UNRESOLVED",
            "order": order,
            "reason": str(error),
        }


def planned_list(problem, plan):
    """Delay a fixed admissible timed plan in a recognizable dedicated subclass."""
    g = problem.model
    if (
        problem.dispatch != "TIMED"
        or not problem.dedicated()
        or any(o.guard for o in g.operations)
    ):
        return {
            "status": "UNSUPPORTED",
            "reason": "Requires timed monotone eligibility and a dedicated backbone",
        }
    planned = replay(g, plan, check_capacity=False, compact=True)
    capacities, demands = problem.physical_resources()
    n = len(g.operations)
    table = []
    guarantees = []
    for w, world in enumerate(g.worlds):
        starts = [inf] * n
        jobs = set(planned["paid"][w])
        time = Q(0)
        remaining = set(jobs)
        initial = plan[w]
        while remaining:
            current = [
                i for i in jobs - remaining if starts[i] + world.durations[i] > time
            ]
            ready = sorted(
                i
                for i in remaining
                if initial[i] <= time
                and all(
                    starts[p] + world.durations[p] <= time
                    for p in g.operations[i].parents
                )
            )
            for i in ready:
                if all(
                    sum(demands[j][r] for j in current) + demands[i][r] <= cap
                    for r, cap in enumerate(capacities)
                ):
                    starts[i] = time
                    current.append(i)
                    remaining.remove(i)
            if remaining:
                time = min(
                    (
                        v
                        for v in (
                            *[initial[i] for i in remaining],
                            *[starts[i] + world.durations[i] for i in current],
                        )
                        if v > time
                    ),
                    default=inf,
                )
                if time == inf:
                    return {
                        "status": "UPPER_BOUND_UNRESOLVED",
                        "reason": "Impossible planned demand",
                    }
        end = [s + p for s, p in zip(starts, world.durations)]
        waiting = [Q()] * len(capacities)
        thresholds = [
            min(
                (cap - demands[i][r] + 1 for i in jobs if demands[i][r]),
                default=cap,
            )
            for r, cap in enumerate(capacities)
        ]
        resource = [
            sum(demands[i][r] * world.durations[i] for i in jobs)
            for r in range(len(capacities))
        ]
        chain = []
        i = max(world.required, key=lambda j: end[j], default=None)
        if i is not None:
            while True:
                chain.append(i)
                j = max(g.operations[i].parents, key=lambda x: end[x], default=None)
                if j is None or end[j] <= initial[i]:
                    break
                i = j
        for i in chain:
            for r, d in enumerate(demands[i]):
                waiting[r] += d * world.durations[i]
        bound = planned["completion"][w] + sum(
            (a - b) / Q(h) for a, b, h in zip(resource, waiting, thresholds)
        )
        if max((end[i] for i in world.required), default=0) > bound:
            raise AssertionError("Defined critical chain violates the bound")
        table.append(tuple(starts))
        guarantees.append(
            {
                "planned": planned["completion"][w],
                "cap_bound": bound,
                "chain": tuple(chain),
                "work": tuple(resource),
                "chain_work": tuple(waiting),
                "blocking_threshold": tuple(thresholds),
            }
        )
    # The plan is executed by observable clocks. A launch at physical t requires
    # a local prescribed start at s<=t, equal over the active original histories
    # at s. Dedicated backbone ensures those histories are already available.
    actual = verify_policy(problem, tuple(table))
    return {
        "status": "PROVED_RESTRICTED_SCOPE",
        "starts": tuple(table),
        "verification": actual,
        "bounds": tuple(guarantees),
    }
