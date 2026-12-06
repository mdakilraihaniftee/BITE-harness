"""Common-slope and exact range-envelope threshold construction."""

from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as Q
from heapq import merge
from math import inf
from time import perf_counter

from .information_tree import outside_max
from .normalform_bottleneck import affine_coefficients, sweep_groups
from .tree_deadline import deadline


def _hull(lines):
    """Upper envelope of ordered lines as (slope, intercept) with exact crossings."""
    hull, damping = [], []
    for slope, offset in lines:
        if hull and hull[-1][0] == slope:
            if hull[-1][1] >= offset:
                continue
            hull.pop()
            damping.pop()
        cut = -inf
        while hull:
            m, c = hull[-1]
            cut = (c - offset) / (slope - m)
            if cut > damping[-1]:
                break
            hull.pop()
            damping.pop()
        hull.append((slope, offset))
        damping.append(cut if len(hull) > 1 else -inf)
    return tuple(hull), tuple(damping)


class RangeEnvelope:
    """Segment decomposition and exact convex envelopes over a DFS world interval."""

    def __init__(self, lines):
        self.size = 1 << (len(lines) - 1).bit_length()
        self.nodes = [((), ()) for _ in range(2 * self.size)]
        for i, line in enumerate(lines, self.size):
            if line is not None:
                self.nodes[i] = ((line,), (-inf,))
        for i in reversed(range(1, self.size)):
            self.nodes[i] = _hull(merge(self.nodes[2 * i][0], self.nodes[2 * i + 1][0]))

    def query(self, left, right, date):
        left, right = left + self.size, right + self.size
        best = -inf
        while left < right:
            if left & 1:
                best = max(best, self._eval(left, date))
                left += 1
            if right & 1:
                right -= 1
                best = max(best, self._eval(right, date))
            left, right = left // 2, right // 2
        return best

    def _eval(self, node, date):
        lines, breaks = self.nodes[node]
        if not lines:
            return -inf
        m, c = lines[bisect_right(breaks, date) - 1]
        return m * date + c


def aggregate_thresholds(data, offset, slope):
    tree = data.normalized.tree
    m = len(tree.order)
    for i in range(len(data.normalized.residual.operations)):
        if len(set(slope)) == 1:
            leaves = [-inf] * len(tree.split)
            for w, node in enumerate(tree.terminal):
                tail = data.tails[w][i]
                if tail is not None:
                    leaves[node] = max(leaves[node], tail - offset[w])
            inside, outside = outside_max(tree, leaves, lambda value, t: value + t)
            yield tuple(
                inf if inside[node] != -inf else outside[node] / Q(slope[w])
                for w, node in enumerate(tree.terminal)
            )
        else:
            lines = [None] * m
            for place, w in enumerate(tree.order):
                tail = data.tails[w][i]
                if tail is not None:
                    lines[place] = (1 / Q(slope[w]), (tail - offset[w]) / Q(slope[w]))
            ranges = RangeEnvelope(lines)
            outside = [-inf] * len(tree.split)
            for node in range(1, len(outside)):
                p = tree.parent[node]
                a, d = tree.interval[p]
                b, c = tree.interval[node]
                t = tree.split[p]
                outside[node] = max(
                    outside[p], ranges.query(a, b, t), ranges.query(c, d, t)
                )
            yield tuple(
                inf if i in data.normalized.residual.essential(w) else outside[node]
                for w, node in enumerate(tree.terminal)
            )


def grouped_thresholds(data, a, b):
    first = max((f - x) / Q(y) for f, x, y in zip(data.floors, a, b))
    if first == inf:
        return first, ()
    removed = defaultdict(list)
    for i, column in enumerate(aggregate_thresholds(data, a, b)):
        for w, t in enumerate(column):
            if first < t < inf:
                removed[t].append((w, i))
    return first, tuple((t, tuple(sorted(keys))) for t, keys in sorted(removed.items()))


def solve(
    data, *, offset=None, slope=None, objective="robust", frontier=True, proof=False
):
    started = perf_counter()
    n = data.normalized
    if objective not in ("robust", "affine_charge", "lex"):
        return {"status": "INVALID_INPUT", "reason": "UNKNOWN_OBJECTIVE"}
    try:
        a, b = affine_coefficients(len(n.original.worlds), offset, slope)
    except ValueError as error:
        return {"status": "INVALID_INPUT", "reason": str(error)}
    first, groups = grouped_thresholds(data, a, b)
    if first == inf:
        return {"status": "INFEASIBLE_PHYSICAL", "floors": data.floors}
    return sweep_groups(
        n,
        data.floors,
        first,
        groups,
        a,
        b,
        objective,
        frontier,
        lambda d: deadline(data, d, proof=proof),
        {"threshold_s": perf_counter() - started},
        started,
    )
