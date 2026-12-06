"""Independent compact proof checker for scalar scheduling and complete frontiers."""

from collections import defaultdict
from fractions import Fraction as Q
from itertools import accumulate
from math import inf

from .normalform_bottleneck import affine_coefficients, model_binding
from .normalform_model import normalize, replay, restore
from .progressive_model import fits
from .tree_deadline import floor_recurrences, prepare_tree
from .tree_thresholds import solve

VERSION = "information-tree-scalar-v3"


def pack(value):
    if type(value) is Q:
        return {"rational": str(value)}
    if type(value) is float and abs(value) == inf:
        return {"infinity": 1 if value > 0 else -1}
    if isinstance(value, dict):
        return {k: pack(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [pack(v) for v in value]
    return value


def unpack(value):
    if isinstance(value, dict):
        if set(value) == {"rational"}:
            return Q(value["rational"])
        if (
            set(value) == {"infinity"}
            and type(value["infinity"]) is int
            and abs(value["infinity"]) == 1
        ):
            return inf * value["infinity"]
        return {k: unpack(v) for k, v in value.items()}
    if isinstance(value, list):
        return tuple(map(unpack, value))
    return value


def _active_before(tree, world, t):
    node = tree.terminal[world]
    for jump in reversed(tree.jumps):
        if tree.split[jump[node]] >= t:
            node = jump[node]
    return node


def verify_history(tree, traces):
    """Check split blocks against event batches and implicit silent child counts."""
    emitted = {}
    checked = set()
    for w, trace in enumerate(traces):
        grouped = defaultdict(list)
        for date, *event in trace:
            grouped[date].append(tuple(event))
        for t, batch in grouped.items():
            node = _active_before(tree, w, t)
            child = tree.active(w, t)
            groups = emitted.setdefault((node, t), {})
            key = tuple(sorted(batch))
            prior, count = groups.get(child, (key, 0))
            if prior != key:
                raise ValueError("Different event batches in one declared child")
            groups[child] = (key, count + 1)
    for (node, t), groups in emitted.items():
        children = tree.children[node] if tree.split[node] == t else (node,)
        allowed = set(children)
        if len(children) - len(groups) > 1 or len(
            {sig for sig, _ in groups.values()}
        ) != len(groups):
            raise ValueError("Spurious split or incorrect implicit survival group")
        for child, (_, number) in groups.items():
            begin, end = tree.interval[child]
            if child not in allowed or number != end - begin:
                raise ValueError("Split fails to account for actual observed batch")
        if children != (node,):
            checked.add(node)
    if checked != {i for i, c in enumerate(tree.children) if c}:
        raise ValueError("Unjustified history split")


def _verify_floors(n, proof):
    """Independent successor tails and prefix/suffix release recurrences."""
    tree, g = n.tree, n.residual
    count = len(g.operations)
    succ = [[] for _ in g.operations]
    for i, op in enumerate(g.operations):
        for parent in op.parents:
            succ[parent].append(i)
    tails = []
    for world in g.worlds:
        row = [None] * count
        for i in reversed(range(count)):
            if i in world.required:
                row[i] = g.operations[i].duration + max(
                    (row[j] for j in succ[i] if row[j] is not None), default=0
                )
        tails.append(tuple(row))
    if tuple(tails) != proof["tails"]:
        raise ValueError("Incorrect physical path tails")
    floors = list(g.backbone_floors)
    if len(proof["release_recurrences"]) != count:
        raise ValueError("Incomplete release recurrences")
    for i, (inside, outside) in enumerate(proof["release_recurrences"]):
        if not len(inside) == len(outside) == len(tree.split) or outside[0] != -inf:
            raise ValueError("Invalid release proof dimensions")
        for node, kids in enumerate(tree.children):
            if kids:
                values = [inside[c] for c in kids]
                if inside[node] != max(values):
                    raise ValueError("Incorrect subtree release maximum")
                left = (-inf, *accumulate(values, max))
                right = (*reversed(tuple(accumulate(reversed(values), max))), -inf)
                for j, child in enumerate(kids):
                    want = max(
                        outside[node], min(tree.split[node], max(left[j], right[j + 1]))
                    )
                    if outside[child] != want:
                        raise ValueError("Incorrect inherited release bound")
            elif inside[node] != max(g.release(w, i) for w in tree.members[node]):
                raise ValueError("Incorrect leaf release")
        for w, leaf in enumerate(tree.terminal):
            if tails[w][i] is not None:
                floors[w] = max(
                    floors[w], tails[w][i] + max(inside[leaf], outside[leaf])
                )
    return tuple(tails), tuple(floors)


def _queries(tree):
    """Assign sibling range queries to independent dyadic intervals."""
    size = 1 << (len(tree.order) - 1).bit_length()
    requests = defaultdict(list)
    for node in range(1, len(tree.split)):
        parent = tree.parent[node]
        a, d = tree.interval[parent]
        b, c = tree.interval[node]
        for low, high in ((a, b), (c, d)):
            left, right = low + size, high + size
            while left < right:
                if left % 2:
                    requests[left].append((node, tree.split[parent]))
                    left += 1
                if right % 2:
                    right -= 1
                    requests[right].append((node, tree.split[parent]))
                left, right = left // 2, right // 2
    spans = {1: (0, size)}
    for i in range(1, size):
        lo, hi = spans[i]
        mid = (lo + hi) // 2
        spans[2 * i], spans[2 * i + 1] = (lo, mid), (mid, hi)
    return tuple((spans[i], r) for i, r in requests.items())


def _discrete_envelope(times, lines):
    """Independent discrete Li Chao evaluation at known exact query dates."""
    slots = {}
    for new in lines:
        node, lo, hi = 1, 0, len(times) - 1
        while node in slots:
            middle = (lo + hi) // 2
            old = slots[node]

            def value(line, j):
                return line[0] * times[j] + line[1]

            early = value(new, lo) > value(old, lo)
            center = value(new, middle) > value(old, middle)
            if center:
                slots[node], new = new, old
            if lo == hi:
                break
            if early != center:
                node, hi = 2 * node, middle
            else:
                node, lo = 2 * node + 1, middle + 1
        else:
            slots[node] = new
    for j, t in enumerate(times):
        node, lo, hi = 1, 0, len(times) - 1
        score = -inf
        while node in slots:
            m, c = slots[node]
            score = max(score, m * t + c)
            mid = (lo + hi) // 2
            if lo == hi:
                break
            if j <= mid:
                node, hi = 2 * node, mid
            else:
                node, lo = 2 * node + 1, mid + 1
        yield score


def _thresholds(n, tails, a, b, first):
    tree = n.tree
    same_slope = len(set(b)) == 1
    requests = () if same_slope else _queries(tree)
    groups = defaultdict(list)
    permanent = []
    for i in range(len(n.residual.operations)):
        contribution = [-inf] * len(tree.split)
        if same_slope:
            sub = [-inf] * len(tree.split)
            for w, node in enumerate(tree.terminal):
                if tails[w][i] is not None:
                    sub[node] = max(sub[node], tails[w][i] - a[w])
            for p in reversed(range(len(sub))):
                if tree.children[p]:
                    sub[p] = max(sub[j] for j in tree.children[p])
            for p, kids in enumerate(tree.children):
                left = (-inf, *accumulate((sub[j] for j in kids), max))
                right = (
                    *reversed(tuple(accumulate((sub[j] for j in reversed(kids)), max))),
                    -inf,
                )
                for j, child in enumerate(kids):
                    contribution[child] = (
                        max(left[j], right[j + 1]) + tree.split[p]
                    ) / Q(b[0])
        else:
            entries = [
                None
                if tails[w][i] is None
                else (1 / Q(b[w]), (tails[w][i] - a[w]) / Q(b[w]))
                for w in tree.order
            ]
            for (lo, hi), queries in requests:
                times = sorted({t for _, t in queries})
                values = dict(
                    zip(
                        times,
                        _discrete_envelope(
                            times, (x for x in entries[lo:hi] if x is not None)
                        ),
                    )
                )
                for node, t in queries:
                    contribution[node] = max(contribution[node], values[t])
        for node in range(1, len(contribution)):
            contribution[node] = max(
                contribution[node], contribution[tree.parent[node]]
            )
        for w, node in enumerate(tree.terminal):
            if i in n.residual.essential(w):
                permanent.append((w, i))
            elif contribution[node] > first:
                groups[contribution[node]].append((w, i))
    return tuple(sorted(permanent)), tuple(
        (t, tuple(sorted(cells))) for t, cells in sorted(groups.items())
    )


class SpendSummary:
    """Vector segment maxima for exact verification of the expenditure sweep."""

    def __init__(self, spend):
        self.size = 1 << (len(spend) - 1).bit_length()
        zero = (0,) * len(spend[0])
        self.values = [zero] * (2 * self.size)
        self.values[self.size : self.size + len(spend)] = spend
        for j in reversed(range(1, self.size)):
            self.refresh(j)

    def refresh(self, j):
        self.values[j] = tuple(map(max, self.values[2 * j], self.values[2 * j + 1]))

    def update(self, w, value):
        j = self.size + w
        self.values[j] = value
        while j > 1:
            j //= 2
            self.refresh(j)


def _check_frontier(n, row, permanent, groups, first):
    initial = [set() for _ in n.original.worlds]
    for w, i in (*permanent, *(key for _, group in groups for key in group)):
        initial[w].add(i)
    if row["initial_paid"] != tuple(tuple(sorted(x)) for x in initial):
        raise ValueError("Incorrect initial paid set")
    model = n.residual
    if row["permanent_extra"] != tuple(
        tuple(sorted(model.essential(w) - v.required))
        for w, v in enumerate(model.worlds)
    ):
        raise ValueError("Incorrect permanent paid set")
    cost = [
        tuple(x + y for x, y in zip(n.backbone_charge, model.charge(group)))
        for group in initial
    ]
    index = SpendSummary(cost)
    strict = n.original.budget
    mass = model.mass()
    spend = sum(p * c[0] for p, c in zip(mass, cost))

    def violates(row):
        return 0 if strict is None else sum(x > b for x, b in zip(row, strict))

    bad = sum(map(violates, cost))
    if rowsize(row) != (len(groups), sum(len(g) for _, g in groups), 1 + len(groups)):
        raise ValueError("Incomplete or duplicate threshold events")
    choices = []
    for declared, (t, group) in zip(row["frontier"], ((first, ()), *groups)):
        for w, i in group:
            previous = cost[w]
            costs = model.operations[i].costs
            cost[w] = tuple(v - c for v, c in zip(previous, costs))
            spend -= mass[w] * costs[0]
            bad += violates(cost[w]) - violates(previous)
            index.update(w, cost[w])
        if declared != {
            "scalar": t,
            "removed": group,
            "charge": spend,
            "minimum_total_budget": index.values[1],
            "violated_cap_cells": bad,
            "affordable": bad == 0,
        }:
            raise ValueError(
                "Incorrect threshold, expenditure, cap or frontier coordinates"
            )
        if not bad:
            choices.append(
                (_score(row["objective_type"], t, spend, n.original.penalty), t)
            )
    return min(choices, default=None)


def rowsize(row):
    return row["breakpoints"], row["removed_acquisitions"], len(row["frontier"])


def _score(mode, t, spent, penalty):
    if mode == "robust":
        return t
    if mode == "affine_charge":
        return t + penalty * spent
    if mode == "lex":
        return t, spent
    raise ValueError("Unknown objective contract")


def _verify_selected(n, tails, row, choice, a, b):
    objective, scalar = choice
    if (row["objective"], row["scalar"]) != (objective, scalar):
        raise ValueError("Selected scalar is not a certified minimum")
    tree = n.tree
    selected = row["selected"]
    if selected["floors"] != row["floors"]:
        raise ValueError("Inconsistent selected and global physical floors")
    operations = n.residual.operations
    D = tuple(a0 + scalar * b0 for a0, b0 in zip(a, b))
    force = [[inf] * len(operations) for _ in tree.split]
    for w, world in enumerate(n.residual.worlds):
        for i in world.required:
            t = D[w] - tails[w][i]
            node = tree.active(w, t)
            force[node][i] = min(t, force[node][i])
    if tuple(map(tuple, force)) != selected["forcing"] or len(
        selected["inherited"]
    ) != len(force):
        raise ValueError("Incorrect greatest-table accumulator")
    inherited = selected["inherited"]
    for i, local in enumerate(force):
        want = tuple(
            local
            if not i
            else (min(x, y) for x, y in zip(local, inherited[tree.parent[i]]))
        )
        if inherited[i] != want:
            raise ValueError("Incorrect inherited greatest bound")
    table = tuple(inherited[node] for node in tree.terminal)
    original_starts = restore(n, table)
    if (table, original_starts) != (selected["starts"], selected["original_starts"]):
        raise ValueError("Invalid original start-table wrapper")
    actual = replay(
        n.original, original_starts, compact=True, check_capacity=not n.relaxation
    )
    peak = tuple(map(max, zip(*actual["spend"])))
    residual_paid = tuple(tuple(i for i, t in enumerate(r) if t != inf) for r in table)
    if (
        selected["actual"],
        selected["minimum_total_budget"],
        selected["paid"],
        selected["status"],
    ) != (actual, peak, residual_paid, "FEASIBLE"):
        raise ValueError("Incorrect original replay accounting")
    if any(t > d for t, d in zip(actual["completion"], D)) or not fits(
        peak, n.original.budget
    ):
        raise ValueError("Selected schedule violates deadline or budget")
    latency = max((t - x) / Q(y) for t, x, y in zip(actual["completion"], a, b))
    if (
        _score(
            row["objective_type"],
            latency,
            actual["expected_charge"],
            n.original.penalty,
        )
        != objective
    ):
        raise ValueError(
            "Original operational value differs from certified lower bound"
        )


def issue(prepared, *, result=None, objective="robust", offset=None, slope=None):
    n = prepared.normalized
    a, b = affine_coefficients(len(n.original.worlds), offset, slope)
    row = (
        solve(prepared, objective=objective, offset=a, slope=b, proof=True)
        if result is None
        else result
    )
    return {
        "version": VERSION,
        "binding": model_binding(n),
        "relax_capacity": n.relaxation,
        "backbone_starts": n.backbone_starts,
        "backbone_finishes": n.backbone_finish,
        "backbone_floors": n.residual.backbone_floors,
        "observations": n.observations,
        "tree": n.tree.topology(),
        "tails": prepared.tails,
        "release_recurrences": tuple(
            (tuple(x), tuple(y)) for x, y in floor_recurrences(n)
        ),
        "objective_contract": {"mode": objective, "offset": a, "slope": b},
        "result": {
            k: tuple(v) if k == "frontier" else v
            for k, v in row.items()
            if k != "timings"
        },
    }


def verify(original, proof, *, require_original_capacity=False):
    if proof["version"] != VERSION or type(proof["relax_capacity"]) is not bool:
        raise ValueError("Invalid certificate scope or version")
    n = normalize(original, compact=True, relax_capacity=proof["relax_capacity"])
    if n.relaxation and require_original_capacity:
        raise ValueError(
            "A normalized lower bound is not an original capacity certificate"
        )
    if (
        proof["binding"],
        proof["backbone_starts"],
        proof["backbone_finishes"],
        proof["backbone_floors"],
        proof["observations"],
        proof["tree"],
    ) != (
        model_binding(n),
        n.backbone_starts,
        n.backbone_finish,
        n.residual.backbone_floors,
        n.observations,
        n.tree.topology(),
    ):
        raise ValueError("Model, physical backbone history or information tree differs")
    verify_history(n.tree, n.observations)
    tails, floors = _verify_floors(n, proof)
    row = proof["result"]
    contract = proof["objective_contract"]
    a, b = affine_coefficients(
        len(n.original.worlds), contract["offset"], contract["slope"]
    )
    _score(contract["mode"], 0, 0, n.original.penalty)
    if row["floors"] != floors:
        raise ValueError("Incorrect physical floor")
    if inf in floors:
        if row["status"] != "INFEASIBLE_PHYSICAL":
            raise ValueError("Invalid physical infeasibility claim")
        return {
            "disposition": "INFEASIBILITY_VERIFIED",
            "scope": proof["binding"]["capacity"],
        }
    if row["status"] not in ("OPTIMAL", "INFEASIBLE_BUDGET"):
        raise ValueError("Invalid scalar proof status")
    if (
        row["objective_type"],
        row["offset"],
        row["slope"],
        row["model_binding"],
        row["contract"],
    ) != (contract["mode"], a, b, proof["binding"], proof["binding"]["dispatch"]):
        raise ValueError("Corrupted objective or replay scope")
    first = max((f - x) / Q(y) for f, x, y in zip(floors, a, b))
    if first != row["floor"]:
        raise ValueError("Incorrect scalar floor")
    permanent, groups = _thresholds(n, tails, a, b, first)
    answer = _check_frontier(n, row, permanent, groups, first)
    if answer is None:
        if row["status"] != "INFEASIBLE_BUDGET":
            raise ValueError("No affordable breakpoint")
        return {
            "disposition": "INFEASIBILITY_VERIFIED",
            "scope": proof["binding"]["capacity"],
        }
    if row["status"] != "OPTIMAL":
        raise ValueError("A feasible verified candidate exists")
    _verify_selected(n, tails, row, answer, a, b)
    return {
        "disposition": "OPTIMALITY_PROVED",
        "scope": proof["binding"]["capacity"],
        "objective": answer[0],
        "scalar": answer[1],
        "verified_frontier_rows": len(row["frontier"]),
        "removal_groups": len(groups),
    }


def certify(g, *, objective="robust", offset=None, slope=None, relax_capacity=False):
    return issue(
        prepare_tree(g, relax_capacity=relax_capacity),
        objective=objective,
        offset=offset,
        slope=slope,
    )
