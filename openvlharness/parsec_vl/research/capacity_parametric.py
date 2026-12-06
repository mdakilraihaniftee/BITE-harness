"""Exact parametric optimization of the scalar information-capacity relaxation.

Deadline family D_w(t) = a_w + b_w t with rational b_w > 0 (a_w may be +inf to
leave a world unconstrained).  R(t) holds when

  * every normalized physical floor and declared deterministic capacity floor
    is met,
  * the least paid sets fit the irreversible vector budget,
  * every necessary original start window (level W0-W3) is nonempty and no
    single demand exceeds its capacity, and
  * every classical energetic inequality holds for every world and resource.

t_E = inf{t : R(t)} lower-bounds the affine bottleneck of every original policy
(capacity_windows proves R(T^pi)); weighted and lexicographic objectives follow
from the piecewise-constant least charge.  Theorems P1-P5 (monotonicity,
attainment, finite candidates, common/heterogeneous exactness, weighted
exactness) are in docs/icaps2027/capacity_phase2/PARAMETRIC_CANDIDATE_PROOF.md.

Production algorithm (``solve``): regions between forcing-incidence thresholds,
subdivided at latest-start envelope switches; monotone binary search over
region starts with the O(n^2 log n) fixed-query separator; inside the located
subregion an exact piece-following root search over affine candidate curves.

Independent reference (``reference``): a full linear scan of every subregion,
incidences rebuilt from the uncompressed separation matrix, and the exact
positive set of every arrangement-vertex excess function.  It assumes neither
monotonicity nor the relevant-interval characterization.
"""

from fractions import Fraction as Q
from itertools import combinations
from math import inf

from .capacity_energy import separate
from .capacity_objective import Objective, scalar_value

LEVELS = ("W0", "W1", "W2", "W3")


# ------------------------------------------------------------------ structure
def incidence_data(prep, a, b, level, *, independent=False):
    """Forcing incidences per (world, identity): list of (theta, line, kind).

    A line (s, k) is the latest start s*t + k; it applies while t < theta.
    kind 'residual' lines decide presence of non-mandatory residual identities.
    """
    g = prep.problem.model
    m = len(g.worlds)
    if independent:
        from .normalform_model import normalize
        from .progressive_model import separations
        from .progressive_oracle import prepare as structure

        n = normalize(g, relax_capacity=True)
        s = structure(n.residual)
        sep = lambda w, v: s.separation[w][v]  # noqa: E731
        rtail = s.tails
        index = n.residual_index
        rreq = [w.required for w in n.residual.worlds]
        tails = []
        for v, world in enumerate(g.worlds):
            t = [0] * len(g.operations)
            for i in sorted(world.required, reverse=True):
                t[i] = max(t[i], world.durations[i])
                for j in g.operations[i].parents:
                    t[j] = max(t[j], t[i] + world.durations[j])
            tails.append(t)
    else:
        n = prep.tree.normalized
        sep = n.tree.separation
        rtail = prep.tree.tails
        index = n.residual_index
        rreq = [w.required for w in n.residual.worlds]
        tails = prep.tails
    data = {}

    def add(w, i, theta, line, kind):
        data.setdefault((w, i), []).append((theta, line, kind))

    finite = [v for v in range(m) if a[v] != inf]
    for w in range(m):
        for i in g.worlds[w].required:
            if a[w] != inf and (level == "W0" or i in g.backbone or index.count(i) == 0 or level == "W1"):
                add(w, i, inf, (Q(b[w]), a[w] - tails[w][i]), "mandatory")
        if level == "W0":
            continue
        for o, actual in enumerate(index):
            for v in finite:
                if o not in rreq[v]:
                    continue
                d = sep(w, v)
                theta = inf if d == inf else (rtail[v][o] + d - a[v]) / Q(b[v])
                add(w, actual, theta, (Q(b[v]), a[v] - rtail[v][o]), "residual")
        if level == "W3":
            for j in g.backbone:
                for v in finite:
                    if v == w:
                        continue
                    d = sep(w, v)
                    theta = inf if d == inf else (tails[v][j] + d - a[v]) / Q(b[v])
                    add(w, j, theta, (Q(b[v]), a[v] - tails[v][j]), "backbone")
    return data


def thresholds(data, start):
    return sorted({theta for rows in data.values() for theta, _, _ in rows if start < theta < inf})


def region_jobs(prep, data, level, t, a, b):
    """Jobs present at scalar t with their candidate latest-start lines.

    Returns {(w, i): (e, p, demands, kind, lines)} where kind is 'min' or 'max'
    and lines the affine lines whose envelope is the latest start.
    """
    g = prep.problem.model
    m = len(g.worlds)
    early = prep.strengthened if level == "W3" else prep.earliest
    jobs = {}
    finite = [v for v in range(m) if a[v] != inf]
    for (w, i), rows in data.items():
        alive = [(line, kind) for theta, line, kind in rows if t < theta]
        if not alive:
            continue
        world = g.worlds[w]
        mand = [line for line, kind in alive if kind == "mandatory"]
        resid = [line for line, kind in alive if kind == "residual"]
        back = [line for line, kind in alive if kind == "backbone"]
        if level == "W1" and i not in world.required:
            if not resid:
                continue
            lines, kind = [(Q(b[v]), a[v] - world.durations[i]) for v in finite], "max"
        elif level in ("W2", "W3") and i not in g.backbone and i not in world.required:
            lines, kind = resid, "min"
        elif level in ("W2", "W3") and i not in g.backbone:
            lines, kind = resid + mand, "min"
        else:
            lines, kind = mand + (back if level == "W3" else []), "min"
        if not lines:
            continue
        jobs[w, i] = [early[w][i], world.durations[i], prep.demands[i], kind, sorted(set(lines))]
    if level == "W3":
        for w in range(m):
            ids = sorted((i for (v, i) in jobs if v == w), reverse=True)
            for c in ids:
                for j in g.operations[c].parents:
                    if (w, j) in jobs:
                        shift = g.worlds[w].durations[j]
                        jobs[w, j][4] = sorted(
                            set(jobs[w, j][4]) | {(s, k - shift) for s, k in jobs[w, c][4]}
                        )
    return jobs


def envelope_value(kind, lines, t):
    values = [s * t + k for s, k in lines]
    return min(values) if kind == "min" else max(values)


def envelope_breaks(kind, lines, lo, hi):
    """Exact points in (lo, hi) where the active envelope line can change."""
    out = set()
    for (s1, k1), (s2, k2) in combinations(lines, 2):
        if s1 != s2:
            x = (k2 - k1) / (s1 - s2)
            if lo < x < hi:
                out.add(x)
    return out


def active_line(kind, lines, lo, hi):
    """The single envelope line on [lo, hi) (no breaks inside), right-limit at lo."""
    probe = lo + 1 if hi == inf else (lo + hi) / 2
    pick = min if kind == "min" else max
    return pick(lines, key=lambda line: line[0] * probe + line[1])


def deadlines(a, b, t):
    return tuple(inf if x == inf else x + y * t for x, y in zip(a, b))


def paid_charge(prep, data, a, t):
    """Least paid sets, vector spend and expected first-coordinate charge at t."""
    g = prep.problem.model
    paid = []
    for w, world in enumerate(g.worlds):
        P = set(g.backbone) | set(world.required)
        for (v, i), rows in data.items():
            if v == w and any(kind == "residual" and t < theta for theta, _, kind in rows):
                P.add(i)
        paid.append(frozenset(P))
    spend = tuple(g.charge(P) for P in paid)
    return paid, spend, sum(p * c[0] for p, c in zip(g.mass(), spend))


def affordable(prep, spend):
    from .progressive_model import fits

    return all(fits(c, prep.problem.model.budget) for c in spend)


def floor_scalar(prep, a, b, extra=None):
    """Smallest t meeting tree floors, analytic capacity floors and extras."""
    best = -inf
    rows = [prep.tree.floors, prep.analytic_floors] + ([extra] if extra is not None else [])
    for floors in rows:
        for f, x, y in zip(floors, a, b):
            if x != inf:
                best = max(best, (f - x) / Q(y))
    return best


# -------------------------------------------------------------- evaluation
def fixed_rows(jobs, t):
    """Numeric windows grouped by world at scalar t."""
    rows = {}
    for (w, i), (e, p, d, kind, lines) in jobs.items():
        rows.setdefault(w, []).append((i, e, envelope_value(kind, lines, t), p, d))
    return {w: sorted(r) for w, r in rows.items()}


def evaluate(prep, jobs, t, separator=separate):
    """Fixed-query energetic status at t inside a region (budget/floor handled outside)."""
    from .capacity_energy import precheck

    worst = None
    for w, row in fixed_rows(jobs, t).items():
        for r, c in enumerate(prep.caps):
            js = [(i, e, q, p, d[r]) for i, e, q, p, d in row]
            blocked = precheck(js, c)
            if blocked:
                return {"status": blocked["status"], "world": w, "resource": r, "detail": blocked}
            found = separator(js, c)
            if found["status"] == "OVERLOAD" and (worst is None or found["maximum"] > worst["maximum"]):
                worst = found | {"world": w, "resource": r}
    if worst is None:
        return {"status": "FEASIBLE"}
    return {"status": "OVERLOAD", **worst}


# ------------------------------------------------- symbolic candidate curves
def window_forms(jobs, lo, hi):
    """Affine (slope, intercept) latest start of each job on a break-free piece."""
    return {key: active_line(kind, lines, lo, hi) for key, (e, p, d, kind, lines) in jobs.items()}


def left_symbols(e, p, q):
    s, k = q
    return [("est", (0, e)), ("ect", (0, e + p)), ("lst", (s, k))]


def right_symbols(e, p, q):
    s, k = q
    return [("lst", (s, k)), ("ect", (0, e + p)), ("lct", (s, k + p))]


def terms(e, p, q, A, B):
    """The five overlap terms as affine functions of t (pairs (slope, const))."""
    s, k = q
    (sa, ka), (sb, kb) = A, B
    return [
        (0, Q(0)),
        (0, Q(p)),
        (sb - sa, kb - ka),
        (-sa, e + p - ka),
        (sb - s, kb - k),
    ]


def piece(jobs_w, forms, demands_r, c, A, B, lo, hi):
    """Linear excess of curve (A,B) valid on [lo, rho): (slope, value_at_lo, rho)."""
    rho = hi
    slope, value = Q(-c) * (B[0] - A[0]), Q(-c) * ((B[0] - A[0]) * lo + B[1] - A[1])
    # Curve validity a(t) <= b(t)
    gap_s, gap_k = B[0] - A[0], B[1] - A[1]
    gap = gap_s * lo + gap_k
    if gap < 0 or (gap == 0 and gap_s <= 0):
        return None  # a(t) <= b(t) fails on [lo, lo + eps)
    if gap_s < 0:
        rho = min(rho, -gap_k / gap_s)
    for key, (e, p, d, kind, lines) in jobs_w.items():
        dr = demands_r[key]
        if dr == 0:
            continue
        ts = terms(e, p, forms[key], A, B)
        vals = [(s * lo + k, s, idx) for idx, (s, k) in enumerate(ts)]
        # min of terms 1..4 with right-limit tie-breaking (smaller slope wins)
        best = min(vals[1:], key=lambda x: (x[0], x[1]))
        if best[0] < 0 or (best[0] == 0 and best[1] <= 0):
            chosen = vals[0]  # clipped at zero on [lo, lo+eps)
        else:
            chosen = best
        _, cs, ci = chosen
        ck = ts[ci][1]
        slope += dr * cs
        value += dr * (cs * lo + ck)
        # next change: any other term (including 0) crossing the chosen one
        for idx, (s, k) in enumerate(ts):
            if idx == ci or s == cs:
                continue
            x = (k - ck) / (cs - s)
            if x > lo:
                rho = min(rho, x)
    return slope, value, rho


def candidates_at(jobs_w, forms, t):
    """All left/right relevant-interval curves of one world at a scalar point."""
    lefts, rights = [], []
    for key, (e, p, d, kind, lines) in jobs_w.items():
        q = forms[key]
        lefts += [(name, key, f) for name, f in left_symbols(e, p, q)]
        rights += [(name, key, f) for name, f in right_symbols(e, p, q)]
    curves = []
    for _, key, A in lefts:
        for _, k2, B in rights:
            curves.append((A, B))
        for k2, (e, p, d, kind, lines) in jobs_w.items():
            s, k = forms[k2]
            curves.append((A, (s - A[0], e + p + k - A[1])))
    for _, key, B in rights:
        for k2, (e, p, d, kind, lines) in jobs_w.items():
            s, k = forms[k2]
            curves.append(((s - B[0], e + p + k - B[1]), B))
    return curves


def witness_curve(jobs, forms, prep, w, r, interval, t):
    """Identify a symbolic curve through the numeric witness interval at t."""
    jobs_w = {k: v for k, v in jobs.items() if k[0] == w}
    demands = {k: v[2][r] for k, v in jobs_w.items()}
    c = prep.caps[r]
    best = None
    for A, B in candidates_at(jobs_w, forms, t):
        if A[0] * t + A[1] != interval[0] or B[0] * t + B[1] != interval[1]:
            continue
        found = piece(jobs_w, forms, demands, c, A, B, t, inf)
        if found is None:
            continue
        slope, value, rho = found
        key = (value, slope, rho)
        if best is None or key > best[0]:
            best = (key, (A, B), found)
    return best


# ------------------------------------------------------------------- solver
def subregions(jobs, lo, hi):
    cuts = {lo}
    for e, p, d, kind, lines in jobs.values():
        cuts |= envelope_breaks(kind, lines, lo, hi)
    cuts = sorted(cuts)
    return list(zip(cuts, cuts[1:] + [hi]))


def window_root(jobs, forms, lo, hi):
    """Smallest t in [lo, hi) with every window nonempty (inf if none)."""
    need = lo
    for key, (e, p, d, kind, lines) in jobs.items():
        s, k = forms[key]
        if s * lo + k >= e:
            continue
        if s <= 0:
            return inf
        need = max(need, (e - k) / s)
    return need if need < hi else inf


def follow(prep, jobs, lo, hi, separator, trace):
    """Exact smallest feasible t in break-free piece [lo, hi), or inf."""
    forms = window_forms(jobs, lo, hi)
    start = window_root(jobs, forms, lo, hi)
    if start == inf:
        trace.append({"kind": "WINDOW_EMPTY", "from": lo, "until": hi})
        return inf
    if start > lo:
        trace.append({"kind": "WINDOW_EMPTY", "from": lo, "until": start})
    lo = start
    for _ in range(100000):
        status = evaluate(prep, jobs, lo, separator)
        if status["status"] == "FEASIBLE":
            return lo
        if status["status"] != "OVERLOAD":
            # A per-region constant obstruction (demand) excludes the piece.
            trace.append({"kind": status["status"], "from": lo, "until": hi})
            return inf
        w, r = status["world"], status["resource"]
        found = witness_curve(jobs, forms, prep, w, r, status["interval"], lo)
        if found is None:
            raise AssertionError("Witness interval has no symbolic relevant curve")
        _, (A, B), (slope, value, rho) = found
        if value <= 0:
            raise AssertionError("Witness curve is not positive at its anchor")
        rho = min(rho, hi)
        z = inf if slope >= 0 else lo + value / (-slope)
        item = {"kind": "PIECE", "from": lo, "world": w, "resource": r, "a": A, "b": B,
                "slope": slope, "value": value}
        if z < rho:
            trace.append(item | {"until": z})
            lo = z
            continue
        trace.append(item | {"until": rho})
        if rho >= hi:
            return inf
        lo = rho
    raise AssertionError("Piece following did not terminate")


def solve(prep, objective, level="W3", *, separator=separate, extra_floors=None,
          offset=None, slope=None, record=True):
    """Exact earliest relaxation-feasible scalar and scalar objective optimum."""
    g = prep.problem.model
    m = len(g.worlds)
    if objective is not None:
        a, b = objective.offset, objective.slope
    else:
        a, b = tuple(offset), tuple(slope)
    if any(y <= 0 for x, y in zip(a, b) if x != inf):
        raise ValueError("Positive slopes required")
    data = incidence_data(prep, a, b, level)
    t0 = floor_scalar(prep, a, b, extra_floors)
    if t0 == inf:
        return {"status": "INFEASIBLE_PHYSICAL"}
    cuts = [t0] + thresholds(data, t0)
    regions = list(zip(cuts, cuts[1:] + [inf]))
    # Budget: least charge is constant per region and nonincreasing in t.
    charges = []
    for lo, hi in regions:
        _, spend, charge = paid_charge(prep, data, a, lo)
        charges.append((affordable(prep, spend), charge, spend))
    first = next((k for k, (ok, _, _) in enumerate(charges) if ok), None)
    trace = [{"kind": "FLOOR", "until": t0}]
    if first is None:
        return {"status": "INFEASIBLE_BUDGET", "regions": len(regions), "trace": trace}
    if first:
        trace.append({"kind": "BUDGET", "from": t0, "until": regions[first][0]})

    def feasible_at(k, t):
        jobs = region_jobs(prep, data, level, t, a, b)
        forms = window_forms(jobs, t, regions[k][1])
        if window_root(jobs, forms, t, regions[k][1]) != t:
            return False
        return evaluate(prep, jobs, t, separator)["status"] == "FEASIBLE"

    # Monotone binary search over region starts (Theorem P1).
    lo_k, hi_k = first, len(regions)  # invariant: regions before lo_k infeasible at start
    evaluations = 0
    while lo_k < hi_k:
        mid = (lo_k + hi_k) // 2
        evaluations += 1
        if feasible_at(mid, regions[mid][0]):
            hi_k = mid
        else:
            lo_k = mid + 1
    # Root lies in region lo_k - 1 (if it exists and is >= first) or at region lo_k start.
    tau = None
    search = lo_k - 1 if lo_k - 1 >= first else None
    if search is not None:
        if search > first:
            trace.append({"kind": "MONOTONE_EXCLUSION", "from": regions[first][0],
                          "until": regions[search][0], "witness_region": search})
        lo, hi = regions[search]
        jobs = region_jobs(prep, data, level, lo, a, b)
        for s_lo, s_hi in subregions(jobs, lo, hi):
            got = follow(prep, jobs, s_lo, s_hi, separator, trace)
            if got != inf:
                tau = got
                break
    if tau is None:
        if lo_k >= len(regions):
            return {"status": "UNRESOLVED_NO_FEASIBLE_REGION", "trace": trace}
        tau = regions[lo_k][0]
    k_tau = max(k for k, (lo, hi) in enumerate(regions) if lo <= tau)
    result = {
        "status": "SCALAR_RELAXATION_OPTIMUM",
        "level": level,
        "scalar": tau,
        "floor": t0,
        "regions": len(regions),
        "region_evaluations": evaluations,
        "trace": trace if record else None,
        "offset": a,
        "slope": b,
    }
    if objective is not None:
        best = None
        for k in range(k_tau, len(regions)):
            ok, charge, _ = charges[k]
            point = max(tau, regions[k][0])
            if not ok:
                continue
            value = scalar_value(objective, g, point, charge)
            if best is None or value < best[0]:
                best = (value, point, charge)
            if objective.mode in ("robust", "lex"):
                break
        result |= {"objective": best[0], "objective_scalar": best[1], "charge": best[2]}
    return result


# ---------------------------------------------------------------- reference
def vertex_curves(jobs_w, forms):
    """All pairwise intersections of the t-dependent arrangement lines."""
    L = {(-1, 1, 0, 0)}
    for key, (e, p, d, kind, lines) in jobs_w.items():
        s, k = forms[key]
        L |= {(1, 0, 0, e), (1, 0, 0, e + p), (1, 0, s, k), (0, 1, s, k), (0, 1, s, k + p),
              (0, 1, 0, e + p), (-1, 1, 0, p), (1, 1, s, e + p + k)}
    out = set()
    for (u1, v1, s1, k1), (u2, v2, s2, k2) in combinations(sorted(L), 2):
        det = u1 * v2 - u2 * v1
        if det == 0:
            continue
        A = (Q(s1 * v2 - s2 * v1, det), Q(k1 * v2 - k2 * v1, det))
        B = (Q(u1 * s2 - u2 * s1, det), Q(u1 * k2 - u2 * k1, det))
        out.add((A, B))
    return out


def positive_set(jobs_w, forms, demands_r, c, A, B, lo, hi):
    """Exact union of subintervals of [lo, hi) where the vertex excess is > 0."""
    out = []
    t = lo
    for _ in range(10000):
        if t >= hi:
            break
        found = piece(jobs_w, forms, demands_r, c, A, B, t, hi)
        if found is None:
            # invalid (a > b) at t: advance to where the curve becomes valid
            gs, gk = B[0] - A[0], B[1] - A[1]
            if gs <= 0 or -gk / gs <= t:
                break
            t = -gk / gs
            continue
        slope, value, rho = found
        rho = min(rho, hi)
        # positive part of value + slope (x - t) on [t, rho)
        if value > 0:
            end = rho if slope >= 0 else min(rho, t + value / (-slope))
            out.append((t, end))
        elif slope > 0:
            begin = t + (-value) / slope
            if begin < rho:
                out.append((begin, rho))
        if rho <= t:
            raise AssertionError("Reference piece did not advance")
        t = rho
    return out


def reference(prep, offset, slope, level="W3", extra_floors=None, horizon=None):
    """Independent exact scalar optimum by full scan (no monotone search)."""
    a, b = tuple(offset), tuple(slope)
    data = incidence_data(prep, a, b, level, independent=True)
    t0 = floor_scalar(prep, a, b, extra_floors)
    cuts = [t0] + thresholds(data, t0)
    regions = list(zip(cuts, cuts[1:] + [inf]))
    feasible = []  # list of (from, until, closed_left)
    for lo, hi in regions:
        _, spend, _ = paid_charge(prep, data, a, lo)
        if not affordable(prep, spend):
            continue
        jobs = region_jobs(prep, data, level, lo, a, b)
        for s_lo, s_hi in subregions(jobs, lo, hi):
            forms = window_forms(jobs, s_lo, s_hi)
            start = window_root(jobs, forms, s_lo, s_hi)
            if start == inf:
                continue
            bad = []
            blocked = False
            worlds = sorted({w for w, _ in jobs})
            for w in worlds:
                jobs_w = {k: v for k, v in jobs.items() if k[0] == w}
                for r, c in enumerate(prep.caps):
                    demands = {k: v[2][r] for k, v in jobs_w.items()}
                    if any(d > c for d in demands.values()):
                        blocked = True
                        break
                    for A, B in vertex_curves(jobs_w, forms):
                        bad += positive_set(jobs_w, forms, demands, c, A, B, start, s_hi)
                if blocked:
                    break
            if blocked:
                continue
            bad.sort()
            t = start
            for x, y in bad:
                if x > t:
                    feasible.append((t, x))
                    break
                t = max(t, y)
            else:
                if t < s_hi:
                    feasible.append((t, s_hi))
            if feasible and horizon is None:
                break
        if feasible and horizon is None:
            break
    if not feasible:
        return {"status": "NO_FEASIBLE_SCALAR_FOUND", "regions": len(regions)}
    return {"status": "SCALAR_RELAXATION_OPTIMUM", "scalar": feasible[0][0],
            "regions": len(regions), "first_feasible_piece": feasible[0]}


def bracket(prep, offset, slope, level="W3", *, iterations=40, upper=None, separator=separate):
    """S1: certified rational bracket by monotone bisection on fixed queries."""
    from .capacity_windows import query

    a, b = tuple(offset), tuple(slope)
    lo = floor_scalar(prep, a, b)
    feasible = lambda t: query(prep, deadlines(a, b, t), level, separator=separator)["status"] == "RELAXATION_FEASIBLE"  # noqa: E731
    if feasible(lo):
        return {"status": "BRACKET", "infeasible": None, "feasible": lo, "exact_at_floor": True}
    hi = upper if upper is not None else lo + 1
    step = 0
    while not feasible(hi):
        lo, hi = hi, hi + (hi - lo) * 2 + 1
        step += 1
        if step > 200:
            return {"status": "UNRESOLVED_SEARCH_HORIZON", "infeasible": lo}
    for _ in range(iterations):
        mid = (lo + hi) / 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid
    return {"status": "BRACKET", "infeasible": lo, "feasible": hi, "width": hi - lo}


def previous_candidates(prep, offset, slope, level="W3"):
    """Ablation: earliest feasible point among floors, paid-set and incidence thresholds only."""
    from .capacity_windows import query

    a, b = tuple(offset), tuple(slope)
    data = incidence_data(prep, a, b, level)
    t0 = floor_scalar(prep, a, b)
    out = {}
    paid_cuts, all_cuts = [t0], [t0]
    previous = paid_charge(prep, data, a, t0)[0]
    for theta in thresholds(data, t0):
        all_cuts.append(theta)
        now = paid_charge(prep, data, a, theta)[0]
        if now != previous:
            paid_cuts.append(theta)
        previous = now
    for name, cuts in (("paid_set_thresholds", paid_cuts), ("incidence_thresholds", all_cuts)):
        out[name] = next(
            (t for t in cuts if query(prep, deadlines(a, b, t), level)["status"] == "RELAXATION_FEASIBLE"),
            None,
        )
    return out


def canonical(objective_or_none, m):
    return objective_or_none or Objective("robust", (0,) * m, (1,) * m)
