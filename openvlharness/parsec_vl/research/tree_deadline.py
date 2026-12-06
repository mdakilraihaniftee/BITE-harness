"""Exact physical floors and greatest starts over compact information trees."""

from dataclasses import dataclass
from math import inf

from .information_tree import outside_max
from .normalform_model import normalize, replay, restore
from .progressive_model import EXACT, fits


@dataclass(frozen=True)
class TreePreparation:
    normalized: object
    tails: tuple
    floors: tuple


def physical_tails(model):
    tails = []
    for world in model.worlds:
        tail = [None] * len(model.operations)
        for i in sorted(world.required, reverse=True):
            op = model.operations[i]
            tail[i] = max(op.duration, tail[i] or 0)
            for p in op.parents:
                duration = model.operations[p].duration + tail[i]
                tail[p] = max(tail[p] or 0, duration)
        tails.append(tuple(tail))
    return tuple(tails)


def floor_recurrences(n):
    """Compute release maxima and inherited clipped sibling releases by operation."""
    tree, model = n.tree, n.residual
    for i in range(len(model.operations)):
        leaf = [-inf] * len(tree.split)
        for w, node in enumerate(tree.terminal):
            leaf[node] = max(leaf[node], model.release(w, i))
        yield outside_max(tree, leaf, min)


def prepare_tree(original, *, relax_capacity=False):
    return prepare_normalized(
        normalize(original, compact=True, relax_capacity=relax_capacity)
    )


def prepare_normalized(n):
    if n.tree is None:
        raise ValueError("Provide a normalized compact information tree")
    tails = physical_tails(n.residual)
    floors = list(n.residual.backbone_floors)
    for i, (inside, outside) in enumerate(floor_recurrences(n)):
        for w, node in enumerate(n.tree.terminal):
            if tails[w][i] is not None:
                floors[w] = max(
                    floors[w], tails[w][i] + max(inside[node], outside[node])
                )
    return TreePreparation(n, tails, tuple(floors))


def forcing_recurrences(data, deadlines):
    n = data.normalized
    tree = n.tree
    k = len(n.residual.operations)
    accum = [[inf] * k for _ in tree.split]
    for w, world in enumerate(n.residual.worlds):
        for i in world.required:
            latest = deadlines[w] - data.tails[w][i]
            block = tree.active(w, latest)
            accum[block][i] = min(accum[block][i], latest)
    inherited = [tuple(accum[0])]
    for node in range(1, len(accum)):
        inherited.append(tuple(map(min, inherited[tree.parent[node]], accum[node])))
    return tuple(map(tuple, accum)), tuple(inherited)


def deadline(data, deadlines, *, proof=False):
    n = data.normalized
    model = n.residual
    if len(deadlines) != len(model.worlds) or any(
        type(t) not in EXACT for t in deadlines
    ):
        return {"status": "INVALID_INPUT", "reason": "DEADLINE_VECTOR"}
    if any(t < f for t, f in zip(deadlines, data.floors)):
        return {"status": "INFEASIBLE_PHYSICAL", "floors": data.floors}
    accum, inherited = forcing_recurrences(data, deadlines)
    starts = tuple(inherited[node] for node in n.tree.terminal)
    original = restore(n, starts)
    actual = replay(
        n.original,
        original,
        check_capacity=not n.relaxation,
        check_budget=False,
        compact=True,
    )
    if any(t > D for t, D in zip(actual["completion"], deadlines)):
        raise AssertionError("Greatest table violates a deadline")
    sufficient = tuple(map(max, zip(*actual["spend"])))
    result = {
        "status": "FEASIBLE"
        if fits(sufficient, n.original.budget)
        else "INFEASIBLE_BUDGET",
        "floors": data.floors,
        "starts": starts,
        "original_starts": original,
        "actual": actual,
        "minimum_total_budget": sufficient,
        "paid": tuple(
            tuple(i for i, t in enumerate(row) if t != inf) for row in starts
        ),
    }
    if proof:
        result |= {"forcing": accum, "inherited": inherited}
    return result
