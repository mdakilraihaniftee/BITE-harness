"""Versioned flexible mandatory-backbone model and honest physical replay."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction as Q
from math import inf

from .progressive_model import EXACT, Model, fits, separations
from .progressive_model import Operation as ResidualOperation
from .progressive_model import World as ResidualWorld
from .progressive_oracle import deadline_oracle

CONTRACTS = ("TIMED", "INFORMATION_EVENT", "LOCAL_COMPLETION_EVENT")


@dataclass(frozen=True)
class Operation:
    identity: str
    costs: tuple
    parents: tuple = ()
    guard: tuple = ()
    speculative: bool = True
    must_succeed: bool = True
    pool: int = 0


@dataclass(frozen=True)
class World:
    mass: int | Q
    required: frozenset
    durations: tuple
    outcomes: tuple
    releases: tuple


@dataclass(frozen=True)
class BackboneModel:
    identity: str
    operations: tuple
    worlds: tuple
    backbone: frozenset
    budget: tuple | None = None
    penalty: int | Q = 0
    adoption: str = "private"
    public_releases: bool = False
    declared_start_independence: bool = True
    workers: int | None = None
    capacities: tuple | None = None

    def mass(self):
        total = sum(Q(w.mass) for w in self.worlds)
        return tuple(Q(w.mass) / total for w in self.worlds)

    def charge(self, indices):
        values = [0] * len(self.operations[0].costs)
        for i in indices:
            for j, charge in enumerate(self.operations[i].costs):
                values[j] += charge
        return tuple(values)

    def errors(self):
        n, m = len(self.operations), len(self.worlds)
        if not n or not m:
            return ("EMPTY_MODEL_OR_SUPPORT",)
        d = len(self.operations[0].costs)
        failures = []
        if (
            not d
            or self.budget is not None
            and (len(self.budget) != d or any(not nonnegative(b) for b in self.budget))
        ):
            failures.append("INVALID_BUDGET")
        if not nonnegative(self.penalty):
            failures.append("INVALID_PENALTY")
        if self.adoption not in ("private", "adopted"):
            failures.append("UNSUPPORTED_ADOPTION")
        if (
            type(self.public_releases) is not bool
            or type(self.declared_start_independence) is not bool
        ):
            failures.append("INVALID_OBSERVABILITY_DECLARATION")
        if not self.declared_start_independence:
            failures.append("UNSUPPORTED_START_DEPENDENT_INFORMATION")
        if any(type(i) is not int or not 0 <= i < n for i in self.backbone):
            failures.append("INVALID_BACKBONE")
        if any(
            not isinstance(o.identity, str) or not o.identity for o in self.operations
        ):
            failures.append("INVALID_OPERATION_IDENTITY")
        elif len({o.identity for o in self.operations}) != n:
            failures.append("DUPLICATE_IDENTITY")
        if self.workers is not None and (
            type(self.workers) is not int or self.workers <= 0
        ):
            failures.append("INVALID_WORKER_CAPACITY")
        if self.capacities is not None and (
            not self.capacities
            or any(type(c) is not int or c <= 0 for c in self.capacities)
        ):
            failures.append("INVALID_POOL_CAPACITY")
        for i, o in enumerate(self.operations):
            if len(o.costs) != d or any(not nonnegative(c) for c in o.costs):
                failures.append("INVALID_COST_VECTOR")
            if len(set(o.parents)) != len(o.parents) or any(
                type(p) is not int or not 0 <= p < i for p in o.parents
            ):
                failures.append("INVALID_DAG")
            if type(o.speculative) is not bool or type(o.must_succeed) is not bool:
                failures.append("INVALID_OPERATION_FLAGS")
            if any(
                type(j) is not int or not isinstance(outcome, str)
                for j, outcome in o.guard
            ):
                failures.append("INVALID_GUARD_PREDICATE")
            elif any(j not in self.backbone for j, _ in o.guard):
                failures.append("UNSUPPORTED_DISCRETIONARY_INFORMATION")
            if i in self.backbone and (
                o.guard or any(p not in self.backbone for p in o.parents)
            ):
                failures.append("UNSUPPORTED_BACKBONE_PRECONDITION")
            if (
                type(o.pool) is not int
                or o.pool < 0
                or (self.capacities is not None and o.pool >= len(self.capacities))
            ):
                failures.append("INVALID_POOL")
        if failures:
            return tuple(dict.fromkeys(failures))
        for world in self.worlds:
            if (
                not nonnegative(world.mass)
                or not world.mass
                or not len(world.durations)
                == len(world.outcomes)
                == len(world.releases)
                == n
            ):
                failures.append("INVALID_WORLD")
                continue
            if (
                any(not nonnegative(d) or not d for d in world.durations)
                or any(r is not None and not nonnegative(r) for r in world.releases)
                or any(not isinstance(out, str) for out in world.outcomes)
                or any(type(i) is not int or not 0 <= i < n for i in world.required)
            ):
                failures.append("INVALID_WORLD_FIELDS")
                continue
            if not self.backbone <= world.required:
                failures.append("UNSUPPORTED_OPTIONAL_BACKBONE")
            for i in world.required:
                op = self.operations[i]
                if not set(op.parents) <= world.required:
                    failures.append("MANDATORY_NOT_PREDECESSOR_CLOSED")
                if any(world.outcomes[j] != target for j, target in op.guard):
                    failures.append("GUARD_INCONSISTENT_WITH_OBLIGATION")
                if world.outcomes[i] == "failed" and op.must_succeed:
                    failures.append("UNSUPPORTED_REQUIRED_SUCCESS_FAILURE")
                if any(
                    world.outcomes[p] == "failed" and self.operations[p].must_succeed
                    for p in op.parents
                ):
                    failures.append("UNSUPPORTED_REQUIRED_ARTIFACT")
        if failures:
            return tuple(dict.fromkeys(failures))
        for i in range(n):
            if i not in self.backbone and (
                len({w.durations[i] for w in self.worlds}) > 1
                or len({w.outcomes[i] for w in self.worlds}) > 1
            ):
                failures.append("UNSUPPORTED_DISCRETIONARY_INFORMATION")
            if (
                i in self.backbone
                and not self.public_releases
                and len({w.releases[i] for w in self.worlds}) > 1
            ):
                failures.append("UNSUPPORTED_HIDDEN_BACKBONE_RELEASE")
        return tuple(dict.fromkeys(failures))

    def ample(self):
        return (self.workers is None or self.workers >= len(self.operations)) and (
            self.capacities is None
            or all(
                sum(o.pool == j for o in self.operations) <= c
                for j, c in enumerate(self.capacities)
            )
        )


@dataclass(frozen=True)
class Residual(Model):
    events: tuple = ()
    backbone_floors: tuple = ()
    terminal_required: tuple = ()
    coordinates: int = 1
    compact_only: bool = False

    def errors(self):
        if self.budget is not None and len(self.budget) != self.coordinates:
            return ("INVALID_RESIDUAL_BUDGET",)
        return ()

    def calendar(self):
        if self.compact_only:
            raise ValueError(
                "Use a tree algorithm with compact normalized observations"
            )
        return self.events

    def essential(self, w):
        return self.terminal_required[w]

    def evidence_floor(self, w):
        return self.backbone_floors[w]

    def charge(self, identities):
        return (
            super().charge(identities) if self.operations else (0,) * self.coordinates
        )


@dataclass(frozen=True)
class Normalized:
    original: BackboneModel
    residual: Residual
    backbone_starts: tuple
    backbone_finish: tuple
    residual_index: tuple
    backbone_charge: tuple
    observations: tuple
    release_observable: bool
    relaxation: bool
    information: str
    tree: object = None


def nonnegative(x):
    return type(x) in EXACT and x >= 0


def available(r):
    return inf if r is None else r


def earliest_backbone(g):
    started, completed = [], []
    ordered = sorted(g.backbone)
    for world in g.worlds:
        start, finish = {}, {}
        for i in ordered:
            start[i] = max(
                available(world.releases[i]),
                max((finish[j] for j in g.operations[i].parents), default=0),
            )
            finish[i] = start[i] + world.durations[i]
        started.append(tuple(start.get(i, inf) for i in range(len(g.operations))))
        completed.append(tuple(finish.get(i, inf) for i in range(len(g.operations))))
    return tuple(started), tuple(completed)


def observable_traces(g, finished):
    actions = []
    for w, world in enumerate(g.worlds):
        trace = [
            (finished[w][i], "completion", i, world.outcomes[i])
            for i in sorted(g.backbone)
            if finished[w][i] != inf
        ]
        if g.public_releases:
            trace.extend(
                (t, "release", i, "available")
                for i, t in enumerate(world.releases)
                if t is not None
            )
        actions.append(tuple(sorted(trace)))
    return tuple(actions)


def histories(g, finished, *, information="progressive"):
    """Labels encode accumulated batches, including survival differences."""
    m = len(g.worlds)
    if information == "perfect":
        return ((0, tuple(range(m))),), ()
    actions = observable_traces(g, finished)
    instants = sorted({r[0] for trace in actions for r in trace})
    labels = []
    previous = (0,) * m
    for t in instants:
        partition = {}
        row = tuple(
            partition.setdefault(tuple(a for a in trace if a[0] <= t), len(partition))
            for trace in actions
        )
        if row != previous:
            labels.append((t, row))
            previous = row
    if information == "final" and instants:
        labels = [(instants[-1], previous)]
    return tuple(labels), tuple(actions)


def proof_time(g, w, i, finish):
    guard = g.operations[i].guard
    if any(w.outcomes[j] != outcome for j, outcome in guard):
        return inf
    return max((finish[j] for j, _ in guard), default=0)


def release_matrix(g, finishes, indices):
    result = []
    for w, finish in zip(g.worlds, finishes):
        row = []
        for i in indices:
            op = g.operations[i]
            terms = [
                available(w.releases[i]),
                *(finish[p] for p in op.parents if p in g.backbone),
            ]
            if not op.speculative:
                terms.append(proof_time(g, w, i, finish))
            if g.adoption == "adopted":
                terms.extend(proof_time(g, w, p, finish) for p in op.parents)
            t = max(terms)
            row.append(None if t == inf else t)
        result.append(tuple(row))
    return tuple(result)


def normalize(g, *, information="progressive", relax_capacity=False, compact=False):
    errors = g.errors()
    if errors:
        raise ValueError(errors)
    if information not in ("progressive", "final", "perfect"):
        raise ValueError("Unknown information view")
    if information == "final" and (
        g.public_releases or any(o.guard for o in g.operations)
    ):
        raise ValueError("UNSUPPORTED_MATCHED_WITHHOLDING_WITH_PUBLIC_LEGALITY")
    if not g.ample() and not relax_capacity:
        raise ValueError("Finite capacity needs an explicitly identified relaxation")
    S, C = earliest_backbone(g)
    if any(C[w][i] == inf for w in range(len(g.worlds)) for i in g.backbone):
        raise ValueError("INFEASIBLE_PHYSICAL_BACKBONE")
    tree = None
    if compact:
        from .information_tree import from_histories

        if information != "progressive":
            raise ValueError(
                "Compact normalization uses actual progressive information"
            )
        trace = observable_traces(g, C)
        tree = from_histories(trace)
        events = ()
    else:
        events, trace = histories(g, C, information=information)
    indices = tuple(i for i in range(len(g.operations)) if i not in g.backbone)
    pos = {actual: i for i, actual in enumerate(indices)}
    residual_ops = tuple(
        ResidualOperation(
            g.operations[i].identity,
            g.worlds[0].durations[i],
            g.operations[i].costs,
            tuple(pos[p] for p in g.operations[i].parents if p in pos),
        )
        for i in indices
    )
    releases = release_matrix(g, C, indices)
    worlds = tuple(
        ResidualWorld(w.mass, frozenset(pos[i] for i in w.required - g.backbone), r)
        for w, r in zip(g.worlds, releases)
    )
    labels = (
        tree.terminal
        if tree is not None
        else events[-1][1]
        if events
        else (0,) * len(worlds)
    )
    unions = {}
    for w, label in zip(worlds, labels):
        unions.setdefault(label, set()).update(w.required)
    unions = {label: frozenset(group) for label, group in unions.items()}
    charge = g.charge(g.backbone)
    residual = Residual(
        g.identity,
        residual_ops,
        worlds,
        budget=None
        if g.budget is None
        else tuple(b - c for b, c in zip(g.budget, charge)),
        penalty=g.penalty,
        events=events,
        backbone_floors=tuple(
            max((row[i] for i in g.backbone), default=0) for row in C
        ),
        terminal_required=tuple(unions[s] for s in labels),
        coordinates=len(charge),
        compact_only=compact,
    )
    if tree is None:
        delta = separations(residual)
        public = all(
            residual.release(w, i) == residual.release(v, i)
            or min(residual.release(w, i), residual.release(v, i)) >= delta[w][v]
            for w in range(len(worlds))
            for v in range(w)
            for i in range(len(indices))
        )
    else:
        from .information_tree import nonanticipative

        public = nonanticipative(
            tree, tuple(tuple(map(available, w.releases)) for w in worlds)
        )
    return Normalized(
        g,
        residual,
        S,
        C,
        indices,
        charge,
        trace,
        public,
        not g.ample(),
        information,
        tree,
    )


def restore(n, starts):
    rows = []
    for b, r in zip(n.backbone_starts, starts):
        row = list(b)
        for i, t in zip(n.residual_index, r):
            row[i] = t
        rows.append(tuple(row))
    return tuple(rows)


def legal_guard(g, w, i, end, t):
    op = g.operations[i]
    known = tuple((j, x) for j, x in op.guard if end[j] <= t)
    return (
        all(w.outcomes[j] == x for j, x in known)
        and all(
            w.outcomes[p] != "failed" or not g.operations[p].must_succeed
            for p in op.parents
        )
        and (op.speculative or len(known) == len(op.guard))
        and (
            g.adoption != "adopted"
            or all(
                all(
                    end[j] <= t and w.outcomes[j] == x for j, x in g.operations[p].guard
                )
                for p in op.parents
            )
        )
    )


def replay(
    g,
    starts,
    *,
    contract="TIMED",
    check_capacity=True,
    information="progressive",
    check_budget=True,
    compact=False,
):
    if contract not in CONTRACTS:
        raise ValueError("Unknown dispatch contract")
    if len(starts) != len(g.worlds) or any(
        len(row) != len(g.operations) for row in starts
    ):
        raise ValueError("Invalid original table dimensions")
    check_capacity = check_capacity and not g.ample()
    finish = tuple(
        tuple(t + d for t, d in zip(row, w.durations))
        for row, w in zip(starts, g.worlds)
    )
    real_tree = None
    if compact:
        from .information_tree import from_histories, nonanticipative, possible_until

        if contract != "TIMED" or information != "progressive":
            raise ValueError("Compact physical replay is for actual timed observations")
        real_tree = from_histories(observable_traces(g, finish))
        if not nonanticipative(real_tree, starts):
            raise ValueError("ORIGINAL_NONANTICIPATIVITY")
        possible = possible_until(real_tree, g.worlds, len(g.operations))
        events = ()
    else:
        events, _ = histories(g, finish, information=information)
    # A physical backbone controller still sees its own completions when final-only
    # information is withheld from residual decisions.
    physical_events = histories(g, finish)[0] if information == "final" else events
    prob = g.mass()
    paid, spend, latency, termination = [], [], [], []
    for w, (world, row, end) in enumerate(zip(g.worlds, starts, finish)):
        identities = frozenset(i for i, t in enumerate(row) if t != inf)
        if not world.required <= identities:
            raise ValueError("MANDATORY_NOT_EXECUTED")
        latency.append(max((end[i] for i in world.required), default=0))
        if compact:
            termination.append(max(0, *(min(a, b) for a, b in zip(end, possible[w]))))
        else:
            opportunities = sorted(
                {0, *(t for t, _ in events), *(t for t in end if t != inf)}
            )
            labels = (0,) * len(starts)
            next_event = iter(events)
            update = next(next_event, None)
            for date in opportunities:
                while update is not None and update[0] <= date:
                    _, labels = update
                    update = next(next_event, None)
                outstanding = frozenset().union(
                    *(
                        v.required
                        for j, v in enumerate(g.worlds)
                        if labels[j] == labels[w]
                    )
                )
                if all(end[i] <= date for i in outstanding):
                    termination.append(date)
                    break
            else:
                termination.append(inf)
        charged = g.charge(identities)
        if check_budget and not fits(charged, g.budget):
            raise ValueError("ORIGINAL_BUDGET")
        for i in identities:
            t = row[i]
            op = g.operations[i]
            if (
                type(t) not in EXACT
                or t < available(world.releases[i])
                or any(end[p] > t for p in op.parents)
            ):
                raise ValueError("ORIGINAL_PRECEDENCE_OR_RELEASE")
            if not legal_guard(g, world, i, end, t):
                raise ValueError("ORIGINAL_GUARD_OR_ADOPTION")
            if contract != "TIMED" and t:
                dispatch = t in end
                if contract == "INFORMATION_EVENT":
                    current = next(
                        (blocks for date, blocks in reversed(events) if date <= t),
                        (0,) * len(starts),
                    )
                    dispatch |= any(date == t for date, _ in events) or any(
                        r == t
                        and (
                            g.public_releases
                            or all(
                                other.releases[j] == r
                                for v, other in enumerate(g.worlds)
                                if current[v] == current[w]
                            )
                        )
                        for j, r in enumerate(world.releases)
                    )
                if not dispatch:
                    raise ValueError("ORIGINAL_EVENT_OPPORTUNITY")
            if check_capacity:
                active = [j for j in identities if row[j] <= t < end[j]]
                if g.workers is not None and len(active) > g.workers:
                    raise ValueError("ORIGINAL_WORKER_CAPACITY")
                if g.capacities is not None and any(
                    sum(g.operations[j].pool == k for j in active) > cap
                    for k, cap in enumerate(g.capacities)
                ):
                    raise ValueError("ORIGINAL_POOL_CAPACITY")
        for v in range(w if real_tree is None else 0):
            split = next((date for date, b in events if b[w] != b[v]), inf)
            physical_split = next(
                (date for date, b in physical_events if b[w] != b[v]), inf
            )
            if any(
                a != b and min(a, b) < (physical_split if i in g.backbone else split)
                for i, (a, b) in enumerate(zip(row, starts[v]))
            ):
                raise ValueError("ORIGINAL_NONANTICIPATIVITY")
        paid.append(tuple(sorted(identities)))
        spend.append(charged)
    expected = sum(p * t for p, t in zip(prob, latency))
    charge = sum(p * c[0] for p, c in zip(prob, spend))
    return {
        "completion": tuple(latency),
        "paid": tuple(paid),
        "spend": tuple(spend),
        "observable_terminal_completion": tuple(termination),
        "expected_time": expected,
        "expected_charge": charge,
        "objective": expected + g.penalty * charge,
        "events": events,
    }


def realize_events(n, latest):
    """Earliest realization of the same paid sets under observable releases."""
    if not n.release_observable or n.information != "progressive":
        raise ValueError(
            "Information-event realization needs observable releases and the actual information view"
        )
    m = len(latest)
    if n.tree is None:
        delta = separations(n.residual)

        def separation(w, v):
            return delta[w][v]
    else:
        separation = n.tree.separation
    table = []
    for w, row in enumerate(latest):
        realized = []
        for i, (t, op) in enumerate(zip(row, n.residual.operations)):
            if t == inf:
                realized.append(inf)
                continue
            informational = max(
                (separation(w, v) for v in range(m) if latest[v][i] == inf), default=0
            )
            earliest = max(
                informational,
                n.residual.release(w, i),
                max(
                    (
                        realized[p] + n.residual.operations[p].duration
                        for p in op.parents
                    ),
                    default=0,
                ),
            )
            if earliest == inf or earliest > t:
                raise ValueError(
                    "Selected paid set violates an information or physical release"
                )
            realized.append(earliest)
        table.append(tuple(realized))
    starts = restore(n, table)
    replay(
        n.original,
        starts,
        contract="INFORMATION_EVENT",
        check_capacity=not n.relaxation,
    )
    return starts


def oracle(n, deadlines, *, method="direct", structure=None, include_total=True):
    if n.residual.budget is not None and any(b < 0 for b in n.residual.budget):
        loose = replace(n.residual, budget=None)
        r = deadline_oracle(loose, deadlines, method=method)
    else:
        r = deadline_oracle(n.residual, deadlines, method=method, structure=structure)
    if "starts" in r:
        possible = tuple(a + b for a, b in zip(r["minimum_budget"], n.backbone_charge))
        status = (
            "FEASIBLE" if fits(possible, n.original.budget) else "INFEASIBLE_BUDGET"
        )
        if not include_total:
            return r | {"status": status, "minimum_total_budget": possible}
        orig = restore(n, r["starts"])
        actual = replay(
            n.original,
            orig,
            check_capacity=not n.relaxation,
            information=n.information,
            check_budget=False,
        )
        return r | {
            "status": status,
            "actual": actual,
            "original_starts": orig,
            "minimum_total_budget": possible,
        }
    if r["status"] == "INFEASIBLE":
        return r | {"status": "INFEASIBLE_PHYSICAL"}
    return r


def dominate(n, original_table):
    """Check the normal form on a supplied legal flexible physical schedule."""
    pi = replay(n.original, original_table, check_capacity=not n.relaxation)
    result = oracle(n, pi["completion"])
    if result["status"] != "FEASIBLE" or any(
        t > d for t, d in zip(result["actual"]["completion"], pi["completion"])
    ):
        raise AssertionError(
            "Normalized policy violates the original completion guarantee"
        )
    if not all(set(a) <= set(b) for a, b in zip(result["actual"]["paid"], pi["paid"])):
        raise AssertionError("Normalized policy adds an irreversible identity")
    return result


def record(model):
    return asdict(model)


def decode(row):
    def exact(x):
        return Q(x) if isinstance(x, str) else x

    ops = tuple(
        Operation(
            o["identity"],
            tuple(map(exact, o["costs"])),
            tuple(o.get("parents", ())),
            tuple(tuple(t) for t in o.get("guard", ())),
            o.get("speculative", True),
            o.get("must_succeed", True),
            o.get("pool", 0),
        )
        for o in row["operations"]
    )
    worlds = tuple(
        World(
            exact(w["mass"]),
            frozenset(w["required"]),
            tuple(map(exact, w["durations"])),
            tuple(w["outcomes"]),
            tuple(map(exact, w["releases"])),
        )
        for w in row["worlds"]
    )
    return BackboneModel(
        row["identity"],
        ops,
        worlds,
        frozenset(row["backbone"]),
        None if row.get("budget") is None else tuple(map(exact, row["budget"])),
        exact(row.get("penalty", 0)),
        row.get("adoption", "private"),
        row.get("public_releases", False),
        row.get("declared_start_independence", True),
        row.get("workers"),
        None if row.get("capacities") is None else tuple(row["capacities"]),
    )
