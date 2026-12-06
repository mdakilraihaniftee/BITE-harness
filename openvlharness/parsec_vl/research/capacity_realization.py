"""Conflict-guided causal policy realization (Additional Phase 2, Part XV).

Static proof information (window latest starts of the relaxation at a chosen
deadline vector) is converted into a priority table that the existing causal
dispatcher consults; every online decision still depends only on the compatible
support and actual physical observations (causal_capacity.choose).  Each
candidate is a complete observation-contingent policy and is replayed by the
independent original verifier; the reported upper bound is the minimum
verified objective.  Selecting the best of a finite set of complete policies
before execution is itself a causal policy.

Mechanisms implemented
  A  deadline adjustment: latest starts of W3 at D = t* (robust root ray).
  C  conflict-aware priorities: latest starts at the X5 deadline point.
  E  bounded selection among A/C variants and dispatch orders.
Mechanisms B (observation reordering) and D (tied repair) are not implemented.

Matched comparison: the baseline set has five candidates (the five Phase 1
orders, with normalized W2 latest starts at the physical floors as guidance
for 'latest' and 'informed'); the guided set is capped at five candidates.
"""

from math import inf

from .capacity_objective import validate
from .capacity_windows import windows
from .causal_capacity import dispatch_policy, verify_policy

ORDERS = ("protected", "mandatory", "critical", "latest", "informed")


def guidance_at(prep, D, level):
    g = prep.problem.model
    out = windows(prep, tuple(D), level)
    if out["status"] != "WINDOWS":
        return None
    table = [[inf] * len(g.operations) for _ in g.worlds]
    for w, row in enumerate(out["rows"]):
        for i, e, q, p, d in row:
            table[w][i] = q
    return tuple(map(tuple, table))


def evaluate(problem, contract, order, guidance):
    got = dispatch_policy(problem, order=order, guidance=guidance)
    if got["status"] != "CANDIDATE":
        return None
    try:
        replay = verify_policy(problem, got["starts"], mode=contract.mode,
                               offset=contract.offset, slope=contract.slope)
    except ValueError:
        return None
    return replay["value"]


def realize(problem, query_spec, prep, *, root=None, x5_point=None, level="W3"):
    contract = validate(query_spec, problem.model)
    m = len(problem.model.worlds)
    floors = tuple(max(a, b) for a, b in zip(prep.tree.floors, prep.analytic_floors))
    normal = guidance_at(prep, floors, "W2")
    base = {}
    for order in ORDERS:
        base[order] = evaluate(problem, contract, order, normal if order in ("latest", "informed") else None)
    guided = {}
    points = []
    if root is not None:
        a, b = contract.offset or (0,) * m, contract.slope or (1,) * m
        if contract.mode in ("expected", "mean"):
            a, b = (0,) * m, (1,) * m
        points.append(("A_root", tuple(x + y * root for x, y in zip(a, b))))
    if x5_point is not None:
        points.append(("C_x5", tuple(x5_point)))
    for name, D in points:
        table = guidance_at(prep, D, level)
        if table is None:
            continue
        for order in ("latest", "informed"):
            if len(guided) >= 5:
                break
            guided[f"{name}_{order}"] = evaluate(problem, contract, order, table)
    if len(guided) < 5 and points:
        # one critical-order variant seeded with the first conflict table
        table = guidance_at(prep, points[0][1], level)
        if table is not None:
            guided[f"{points[0][0]}_informed_W2"] = evaluate(
                problem, contract, "informed", guidance_at(prep, points[0][1], "W2"))

    def best(d):
        vals = [v for v in d.values() if v is not None]
        return min(vals) if vals else None

    return {
        "baseline": base,
        "guided": guided,
        "best_baseline": best(base),
        "best_guided": best(guided),
        "best_any": best({**base, **guided}),
        "candidates_baseline": len(base),
        "candidates_guided": len(guided),
    }
