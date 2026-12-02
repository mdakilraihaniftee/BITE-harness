"""Exact rational charge-weight frontier from an ordinary closure oracle."""

from fractions import Fraction as Q

from .gated_tail_closure import solve, thresholds, waste_weights


def frontier(graph, variant):
    levels = thresholds(graph,variant)
    positive = [w for w in waste_weights(graph) if w]
    first = solve(graph,variant,penalty=0,precomputed=levels)
    ceiling = first.R / min(positive) + 1 if positive else Q(1)
    last = solve(graph,variant,penalty=ceiling,precomputed=levels)
    calls = 2
    points = {}
    pending = [(first,last)]

    def line(sol):
        return sol.frontier_benefit,sol.expected_waste

    while pending:
        a,b = pending.pop()
        if line(a) == line(b):
            continue
        x = (a.frontier_benefit-b.frontier_benefit)/(a.expected_waste-b.expected_waste)
        mid = solve(graph,variant,penalty=x,precomputed=levels)
        calls += 1
        baseline = a.frontier_benefit-x*a.expected_waste
        if mid.phi == baseline:
            points[x] = b.operations
        else:
            if mid.phi < baseline:
                raise AssertionError("Oracle below a feasible affine line")
            pending.extend(((a,mid),(mid,b)))
    return {"breakpoints":tuple(sorted(points.items())),"initial":first.operations,
            "last":last.operations,"certified_ceiling":ceiling,"oracle_calls":calls}
