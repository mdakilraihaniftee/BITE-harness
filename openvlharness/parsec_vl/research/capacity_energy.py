"""Complete fixed-query energetic separation with an independent exact reference.

A job is ``(key, e, q, p, d)``: earliest start ``e``, latest start ``q`` (``inf``
when unforced), positive duration ``p`` and nonnegative integer demand ``d`` on
one renewable resource of capacity ``c``.  For an interval ``[a, b)`` the minimum
compulsory occupation is the classical formula

    omega(a, b) = max(0, min(p, b - a, e + p - a, b - q)),

and the energetic excess is ``f(a, b) = sum_i d_i omega_i(a, b) - c (b - a)``.
*Complete separation* means: the exact maximum of ``f`` over all real intervals
is computed (so a strict violation is found whenever one exists).  It says
nothing about general cumulative feasibility (energetic reasoning is only a
necessary condition).

Two structurally different exact algorithms are provided.

``reference_maximum`` (independent reference, O(n^3)): ``f`` is affine on each
cell of the arrangement of the 9 kink lines of every job plus the diagonal, and
is bounded above on ``{a <= b}``; hence its maximum is attained at a pairwise
intersection of arrangement lines.  All intersections are evaluated exactly.

``separate`` (production, O(n^2 log n)): a maximizer exists with ``a`` in
O1 = {e, e+p, q} or ``b`` in O2 = {q, e+p, q+p} (proof in
docs/icaps2027/capacity_phase2/INTERVAL_COMPLETENESS_PROOF.md).  For each fixed
``a`` in O1 the exact maximum over ``b`` is found by one slope sweep, and
symmetrically for each ``b`` in O2.  This is the relevant-interval family of
Baptiste, Le Pape and Nuijten (1999); it is established prior art.
"""

from fractions import Fraction as Q
from itertools import combinations
from math import inf

EXACT = (int, Q)


def overlap(e, q, p, a, b):
    """Minimum occupation of [a, b) by a job with start in [e, q]."""
    if q == inf:
        return 0
    if p <= 0 or e > q:
        raise ValueError("Invalid job window")
    if a >= b:
        return 0
    return max(0, min(p, b - a, e + p - a, b - q))


def active(jobs):
    """Jobs that can contribute: finite window, positive demand."""
    out = []
    for key, e, q, p, d in jobs:
        if q == inf or d == 0:
            continue
        if type(e) not in EXACT or type(q) not in EXACT or type(p) not in EXACT:
            raise ValueError("Energetic data must be exact rationals")
        if p <= 0 or d < 0:
            raise ValueError("Invalid duration or demand")
        out.append((key, e, q, p, d))
    return out


def excess(jobs, c, a, b):
    return sum(d * overlap(e, q, p, a, b) for _, e, q, p, d in jobs) - c * (b - a)


def contributions(jobs, a, b):
    return tuple((key, d * overlap(e, q, p, a, b)) for key, e, q, p, d in jobs)


def precheck(jobs, c):
    """Necessary single-job conditions outside energetic reasoning proper."""
    for key, e, q, p, d in jobs:
        if q == inf:
            continue
        if e > q:
            return {"status": "INFEASIBLE_WINDOW", "job": key, "window": (e, q)}
        if d > c:
            return {"status": "DEMAND_EXCEEDS_CAPACITY", "job": key, "demand": d, "capacity": c}
    return None


# ---------------------------------------------------------------- reference
def lines(jobs):
    """Kink lines u*a + v*b = w of every omega_i, plus the diagonal b - a = 0."""
    found = {(-1, 1, 0)}
    for _, e, q, p, _ in jobs:
        found.update(
            {
                (1, 0, e),
                (1, 0, e + p),
                (1, 0, q),
                (0, 1, q),
                (0, 1, q + p),
                (0, 1, e + p),
                (-1, 1, p),
                (1, 1, e + p + q),
            }
        )
    return sorted(found)


def vertices(jobs):
    """All pairwise intersections (a, b) with a <= b, exact."""
    out = set()
    for (u1, v1, w1), (u2, v2, w2) in combinations(lines(jobs), 2):
        det = u1 * v2 - u2 * v1
        if det == 0:
            continue
        a = Q(w1 * v2 - w2 * v1, det)
        b = Q(u1 * w2 - u2 * w1, det)
        if a <= b:
            out.add((a, b))
    return out


def reference_maximum(jobs, c):
    """Exact maximum energetic excess by full arrangement vertex enumeration."""
    jobs = active(jobs)
    blocked = precheck(jobs, c)
    if blocked:
        return blocked
    best, witness = Q(0), None
    tested = 0
    for a, b in sorted(vertices(jobs)):
        tested += 1
        value = excess(jobs, c, a, b)
        if value > best:
            best, witness = value, (a, b)
    return {"status": "OVERLOAD" if best > 0 else "NO_VIOLATION", "maximum": best,
            "interval": witness, "vertices": tested}


# --------------------------------------------------------------- production
def _sweep_right(jobs, c, a):
    """Exact max over b >= a of f(a, b), one sorted slope sweep."""
    events = []
    for _, e, q, p, d in jobs:
        length = min(p, e + p - a)
        if length <= 0:
            continue
        start = max(a, q)
        events.append((start, d))
        events.append((start + length, -d))
    events.sort()
    best, where = Q(0), None
    value, slope, position = Q(0), -c, a
    for t, change in events:
        value += slope * (t - position)
        position = t
        slope += change
        if value > best:
            best, where = value, t
    return best, where


def _sweep_left(jobs, c, b):
    """Exact max over a <= b of f(a, b), sweeping a downwards from b."""
    events = []
    for _, e, q, p, d in jobs:
        length = min(p, b - q)
        if length <= 0:
            continue
        top = min(b, e + p)
        events.append((top, d))
        events.append((top - length, -d))
    events.sort(reverse=True)
    best, where = Q(0), None
    value, slope, position = Q(0), -c, b  # slope of f as a decreases
    for t, change in events:
        value += slope * (position - t)
        position = t
        slope += change
        if value > best:
            best, where = value, t
    return best, where


def separate(jobs, c):
    """Exact maximum energetic excess over the O1/O2 relevant-interval families."""
    jobs = active(jobs)
    blocked = precheck(jobs, c)
    if blocked:
        return blocked
    best, witness = Q(0), None
    left = sorted({x for _, e, q, p, _ in jobs for x in (e, e + p, q)})
    right = sorted({x for _, e, q, p, _ in jobs for x in (q, e + p, q + p)})
    for a in left:
        value, b = _sweep_right(jobs, c, a)
        if value > best:
            best, witness = value, (a, b)
    for b in right:
        value, a = _sweep_left(jobs, c, b)
        if value > best:
            best, witness = value, (a, b)
    if witness is not None and excess(jobs, c, *witness) != best:
        raise AssertionError("Sweep value differs from direct overlap arithmetic")
    return {"status": "OVERLOAD" if best > 0 else "NO_VIOLATION", "maximum": best,
            "interval": witness, "anchors": len(left) + len(right)}


# ------------------------------------------------- Phase 1 comparison methods
def phase1_dates(jobs, horizon):
    finite = [(e, q, p) for _, e, q, p, _ in jobs]
    return sorted({0, horizon, *(v for e, q, p in finite for v in (e, e + p, q, q + p))})


def endpoint_pairs(jobs, c, horizon):
    """Phase 1 exhaustive endpoint-pair method (E3)."""
    jobs = active(jobs)
    best, witness = Q(0), None
    for a, b in combinations(phase1_dates(jobs, horizon), 2):
        value = excess(jobs, c, a, b)
        if value > best:
            best, witness = value, (a, b)
    return {"status": "OVERLOAD" if best > 0 else "NO_VIOLATION", "maximum": best, "interval": witness}


def selected_intervals(jobs, c, horizon):
    """Phase 1 bounded interval subset (E2), copied from capacity_bounds."""
    from itertools import pairwise

    jobs = active(jobs)
    finite = [(e, q, p) for _, e, q, p, _ in jobs]
    dates = phase1_dates(jobs, horizon)
    chosen = sorted(
        {
            *pairwise(dates),
            *((0, b) for b in dates if b > 0),
            *((min(e, q), max(e + p, q + p)) for e, q, p in finite if e <= q),
            *((q, e + p) for e, q, p in finite if q < e + p),
        }
    )
    best, witness = Q(0), None
    for a, b in chosen:
        if a < b:
            value = excess(jobs, c, a, b)
            if value > best:
                best, witness = value, (a, b)
    return {"status": "OVERLOAD" if best > 0 else "NO_VIOLATION", "maximum": best, "interval": witness}


def workload(jobs, c, horizon):
    """E0: total mandatory energy inside [min e, horizon)."""
    jobs = active(jobs)
    if not jobs:
        return {"status": "NO_VIOLATION", "maximum": Q(0), "interval": None}
    a = min(e for _, e, _, _, _ in jobs)
    value = sum(d * p for _, _, _, p, d in jobs) - c * (horizon - a)
    return {"status": "OVERLOAD" if value > 0 else "NO_VIOLATION", "maximum": max(value, Q(0)),
            "interval": (a, horizon) if value > 0 else None}


def timetable(jobs, c):
    """E1: compulsory-part (timetable) profile check."""
    jobs = active(jobs)
    events = {}
    for _, e, q, p, d in jobs:
        if q < e + p:
            events[q] = events.get(q, 0) + d
            events[e + p] = events.get(e + p, 0) - d
    load, worst, where = 0, 0, None
    for t in sorted(events):
        load += events[t]
        if load - c > worst:
            worst, where = load - c, t
    return {"status": "OVERLOAD" if worst > 0 else "NO_VIOLATION", "maximum": Q(worst), "time": where}


def certificate(jobs, c, interval, *, resource, world, context):
    a, b = interval
    jobs = active(jobs)
    parts = contributions(jobs, a, b)
    total = sum(x for _, x in parts)
    return {
        "kind": "FIXED_QUERY_ENERGETIC_OVERLOAD",
        "world": world,
        "resource": resource,
        "capacity": c,
        "interval": (a, b),
        "jobs": tuple(jobs),
        "contributions": parts,
        "required_energy": total,
        "available_energy": c * (b - a),
        "overload": total - c * (b - a),
        **context,
    }


def check_overload(cert, jobs, c):
    """Recompute a positive energetic certificate from independently rebuilt windows."""
    a, b = cert["interval"]
    if type(a) not in EXACT or type(b) not in EXACT or not a < b:
        raise ValueError("Invalid certificate interval")
    jobs = active(jobs)
    if tuple(jobs) != tuple(cert["jobs"]) or c != cert["capacity"]:
        raise ValueError("Certificate windows or capacity differ from reconstruction")
    parts = []
    for key, e, q, p, d in jobs:
        # Unimodal start-overlap: its minimum is at an endpoint of [e, q].
        direct = min(max(0, min(b, s + p) - max(a, s)) for s in (e, q))
        parts.append((key, d * direct))
    total = sum(x for _, x in parts)
    if tuple(parts) != tuple(cert["contributions"]) or total != cert["required_energy"]:
        raise ValueError("Incorrect compulsory contributions")
    if c * (b - a) != cert["available_energy"] or total - c * (b - a) != cert["overload"]:
        raise ValueError("Incorrect capacity arithmetic")
    if not cert["overload"] > 0:
        raise ValueError("Certificate has no strict overload")
    return "FIXED_QUERY_ENERGETIC_INFEASIBILITY_VERIFIED"


def check_no_violation(jobs, c):
    """A no-violation claim is verified by the independent complete reference."""
    r = reference_maximum(jobs, c)
    if r["status"] != "NO_VIOLATION":
        raise ValueError("Claimed no-violation but the complete reference finds " + r["status"])
    return "FIXED_QUERY_NO_ENERGETIC_VIOLATION_VERIFIED"


FIVE_JOB = (
    ("A", 1, 2, 5, 3),
    ("B", 1, 4, 3, 1),
    ("C", 7, 11, 2, 3),
    ("D", 6, 6, 6, 2),
    ("E", 7, 9, 6, 2),
)
FIVE_JOB_CAPACITY = 4
