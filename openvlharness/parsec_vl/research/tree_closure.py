"""Expected-objective closure with shared subtree implication gates."""

from fractions import Fraction as Q
from math import inf, lcm
from time import perf_counter

from .gated_tail_closure import flow_min_cut
from .information_tree import extrema
from .tree_deadline import deadline


def _population(n):
    tree, g = n.tree, n.residual
    counts = []
    for i in range(len(g.operations)):
        missing = [0] * len(tree.split)
        for w, leaf in enumerate(tree.terminal):
            missing[leaf] += i not in g.essential(w)
        for node in reversed(range(len(missing))):
            if tree.children[node]:
                missing[node] = sum(missing[c] for c in tree.children[node])
        counts.append(missing)
    return counts


def _baseline(n, counts):
    tree, g = n.tree, n.residual
    table = [[inf] * len(g.operations) for _ in g.worlds]
    for i, op in enumerate(g.operations):
        ready = tuple(
            max(
                g.release(w, i),
                max((row[p] + g.operations[p].duration for p in op.parents), default=0),
            )
            for w, row in enumerate(table)
        )
        _, max_ready = extrema(tree, ready)
        applied = [inf] * len(tree.split)
        for node in range(len(tree.split)):
            start = max(0, tree.entry[node], max_ready[node])
            here = start if not counts[i][node] and start < tree.split[node] else inf
            prev = applied[tree.parent[node]] if node else inf
            applied[node] = min(prev, here)
        for w, node in enumerate(tree.terminal):
            table[w][i] = applied[node]
    return tuple(
        max(
            g.evidence_floor(w),
            max((row[i] + g.operations[i].duration for i in world.required), default=0),
        )
        for w, (world, row) in enumerate(zip(g.worlds, table))
    )


def _levels(data, counts, baseline):
    n, tree = data.normalized, data.normalized.tree
    for w, world in enumerate(n.residual.worlds):
        times = {baseline[w], data.floors[w]}
        for i in world.required:
            child = tree.terminal[w]
            while child:
                parent = tree.parent[child]
                time = data.tails[w][i] + tree.split[parent]
                if (
                    counts[i][parent] > counts[i][child]
                    and data.floors[w] <= time <= baseline[w]
                ):
                    times.add(time)
                child = parent
        descending = sorted(times, reverse=True)
        recent = {i: 0 for i in world.required}
        levels, gates = [descending[0]], [()]
        for t in descending[1:]:
            added = []
            for i in sorted(world.required):
                node = tree.active(w, t - data.tails[w][i])
                if counts[i][node] > recent[i]:
                    added.append((i, node))
                recent[i] = counts[i][node]
            if not added and len(levels) > 1:
                levels[-1] = t
            else:
                levels.append(t)
                gates.append(tuple(added))
        yield tuple(levels), tuple(gates)


def solve(data):
    """Exact loose closure or a certified lower bound if original caps bind."""
    begin = perf_counter()
    n = data.normalized
    tree, model = n.tree, n.residual
    if inf in data.floors:
        return {"status": "INFEASIBLE_PHYSICAL"}
    counts = _population(n)
    baseline = _baseline(n, counts)
    if inf in baseline:
        raise AssertionError("Finite physical floors require a finite baseline")
    plans = tuple(_levels(data, counts, baseline))
    mass = n.original.mass()
    terminal_mass = [Q()] * len(tree.split)
    for w, node in enumerate(tree.terminal):
        terminal_mass[node] += mass[w]
    count = 2
    finite, arcs, benefits = [], [], {}
    gates = {}
    pending = []

    def get_gate(key):
        nonlocal count
        if key not in gates:
            gates[key] = count
            count += 1
            pending.append(key)
        return gates[key]

    gain = Q()
    level_arcs = 0
    for w, (levels, introductions) in enumerate(plans):
        old = None
        for k, added in enumerate(introductions[1:], 1):
            node = count
            count += 1
            benefits[w, k] = node
            benefit = mass[w] * (levels[k - 1] - levels[k])
            gain += benefit
            finite.append((0, node, benefit))
            if old is not None:
                arcs.append((node, old))
            for key in added:
                arcs.append((node, get_gate(key)))
                level_arcs += 1
            old = node
    while pending:
        i, node = pending.pop()
        start = gates[i, node]
        if tree.children[node]:
            for child in tree.children[node]:
                if counts[i][child]:
                    arcs.append((start, get_gate((i, child))))
        else:
            charge = (
                model.operations[i].costs[0] * n.original.penalty * terminal_mass[node]
            )
            if charge:
                finite.append((start, 1, charge))
    scale = lcm(*(Q(c).denominator for _, _, c in finite))
    arcs_value = int(gain * scale) + 1
    edges = tuple((u, v, int(c * scale)) for u, v, c in finite) + tuple(
        (u, v, arcs_value) for u, v in arcs
    )
    built = perf_counter()
    cut, side, _ = flow_min_cut(count, edges)
    selected = [0] * len(plans)
    for (w, k), node in benefits.items():
        if node in side:
            selected[w] = k
    fixed = sum(
        p
        * (
            t
            + n.original.penalty
            * n.original.charge(
                n.original.backbone | {n.residual_index[i] for i in model.essential(w)}
            )[0]
        )
        for w, (p, t) in enumerate(zip(mass, baseline))
    )
    lower = fixed - gain + Q(cut, scale)
    D = tuple(plans[w][0][k] for w, k in enumerate(selected))
    r = deadline(data, D)
    if r["actual"]["objective"] != lower:
        raise AssertionError("Tree closure and physical reconstruction disagree")
    return {
        "status": "OPTIMAL" if r["status"] == "FEASIBLE" else "VALID_LOOSE_LOWER_BOUND",
        "lower": lower,
        "deadlines": D,
        "actual": r["actual"],
        "nodes": count,
        "arcs": len(edges),
        "hierarchy_nodes": len(gates),
        "benefit_arcs": level_arcs,
        "construction_s": built - begin,
        "end_to_end_s": perf_counter() - begin,
    }
