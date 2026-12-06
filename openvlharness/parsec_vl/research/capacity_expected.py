"""Expected-objective deadline-conflict hierarchy X0-X6 (Additional Phase 2).

Notation.  R(D) is the fixed-query relaxation of capacity_windows.query at a
deadline vector D (floors, least acquisition budget, W-level windows and the
complete energetic separator).  Every original feasible policy with completion
vector T satisfies R(T) (Phase 1 start-transfer theorem and the Phase 2 window
proofs), and R is upward closed: D <= D' and R(D) imply R(D')
(EXPECTED_RELAXATION_PROOF.md, Lemma X-M).  Hence every *infeasible* vector U
yields the valid strict disjunctive cut  OR_w  T_w > U_w.

Levels (all lower bounds on J = sum_w p_w T_w + lambda sum_w p_w c(P_w)):
  X0  Phase 1 normalized expected bound (lower_bounds 'normal').
  X1  ordinary per-world capacity floors (lower_bounds 'combined').
  X2  canonical robust lift: max_w T_w >= t*, t* = exact scalar root of R along
      D = t * 1; the delay is charged to the cheapest world.
  X3  subset lifts: max_{w in C} T_w >= t*_C, t*_C the exact root along
      D = (t on C, +inf off C); best single subset.
  X4  multiple conflicts: exact minimum of sum p_w T_w over T >= f subject to
      all subset conflicts simultaneously (disjunctive covering B&B).
  X5  direct deadline relaxation: inf { sum p_w D_w : D in closure(F) } by cut
      generation with coordinate-lifted infeasible vectors; exact (closure)
      when the master solution is relaxation-feasible after an epsilon test,
      otherwise the last master value is reported as a valid bound.
  X6  expected-plus-charge: forced least-acquisition charge per threshold cell
      (charge(D) is a step function of the incidence thresholds), cell B&B.

Strictness: cuts are strict (T_w > U_w); optimizing their closure gives an
infimum that is a valid lower bound but may not be attained (Section 68).

Additional Phase 3 corrections (docs/icaps2027/capacity_phase3/PHASE2_CORRECTIONS.md):
  C-5  X5 no longer reports EXACT_CLOSURE from an epsilon nudge.  When the
       master point T is infeasible, the exact Theorem-P root t* of R along
       T + t*1 is computed; T + t*1 is an attained feasible point, so
       OPT_F <= L + t* (normalized masses), and the valid non-strict cut
       OR_w T'_w >= T_w + t* is added.  Final statuses: EXACT_ATTAINED,
       CERTIFIED_RATIONAL_BRACKET (exact rational L < U, U attained),
       STALLED_WITH_VALID_LOWER_BOUND, and ITERATION/TIME limits that keep
       the valid lower bound.
  C-6  coordinate_lift set a coordinate to +inf after testing only the finite
       horizon although the vector with that coordinate at +inf was feasible.
       The finite horizon value (itself verified infeasible) is used instead.
  C-7  X6 'EXACT_CELLS' is replaced by CELLS_ENUMERATED plus an explicit
       X6_exact flag that is true only when every inner X5 call attained.
  C-10 charge_cells: when the inner X5 call exhausts its evaluation budget the
       cell's status was read from the PREVIOUS cell (or was unbound).  A stale
       INFEASIBLE_RELAXATION skipped the cell and could overstate X6; the cell
       now falls back to its valid relaxed bound and X6_exact becomes false.
"""

from fractions import Fraction as Q
from itertools import combinations
from math import inf
from time import perf_counter

from .capacity_objective import common_robust, validate
from .capacity_parametric import solve
from .capacity_windows import query


class Budget(Exception):
    pass


LIFT_LOG = []  # Phase 3 diagnostics of the repaired infinity branch (C-6)
CELL_LOG = []  # Phase 3 diagnostics of repair C-10 (inner budget exhaustion in charge_cells)


def floors_of(prep, extra=None):
    f = [max(a, b) for a, b in zip(prep.tree.floors, prep.analytic_floors)]
    if extra is not None:
        f = [max(a, b) for a, b in zip(f, extra)]
    return tuple(x if x == inf else Q(x) for x in f)


def feasible(prep, D, level, counter=None):
    if counter is not None:
        counter[0] += 1
    return query(prep, D, level)["status"] == "RELAXATION_FEASIBLE"


def subset_root(prep, C, level, floors):
    m = len(prep.problem.model.worlds)
    a = tuple(0 if w in C else inf for w in range(m))
    b = (1,) * m
    out = solve(prep, None, level, offset=a, slope=b, extra_floors=floors, record=False)
    return out.get("scalar")


def lift_value(p, f, C, t):
    return min(p[w] * max(Q(0), t - f[w]) for w in C)


def cover(p, f, cuts, *, limit=200000):
    """Exact min sum p_w T_w, T >= f, each cut (U) needs some w: T_w >= U_w.

    Cuts are closures of strict disjunctions; inf entries cannot be used.
    Returns (value, T) or (None, None) when some cut has no finite entry.
    """
    order = sorted(cuts, key=lambda U: -max((u for u in U if u != inf), default=-inf))
    if any(all(u == inf for u in U) for U in order):
        return None, None
    best = [sum(pw * fw for pw, fw in zip(p, f)) + 10**18, None]
    steps = [0]

    def dfs(k, T, value):
        steps[0] += 1
        if steps[0] > limit:
            raise Budget
        if value >= best[0]:
            return
        while k < len(order) and any(T[w] >= u for w, u in enumerate(order[k])):
            k += 1
        if k == len(order):
            best[0], best[1] = value, tuple(T)
            return
        U = order[k]
        options = sorted(
            (p[w] * (u - T[w]), w) for w, u in enumerate(U) if u != inf
        )
        for extra, w in options:
            old = T[w]
            T[w] = U[w]
            dfs(k + 1, T, value + extra)
            T[w] = old

    dfs(0, list(f), sum(pw * fw for pw, fw in zip(p, f)))
    return best[0], best[1]


def coordinate_lift(prep, U, level, top, counter, *, rounds=40):
    """Raise each coordinate of an infeasible vector while it stays infeasible.

    Any infeasible vector gives a valid cut, so an inexact supremum is safe.
    A coordinate whose raise to `top` stays infeasible is set to +inf: that
    world alone can never repair the conflict.
    """
    U = list(U)
    for w in range(len(U)):
        probe = list(U)
        probe[w] = inf
        if not feasible(prep, probe, level, counter):
            U[w] = inf
            continue
        lo, hi = U[w], top
        probe[w] = hi
        if not feasible(prep, probe, level, counter):
            # Phase 3 repair C-6: R(U with U_w=+inf) is feasible, so +inf is not
            # justified; the verified infeasible finite horizon is a valid cut.
            U[w] = top
            LIFT_LOG.append("FINITE_HORIZON_INFEASIBLE_BUT_INFINITE_FEASIBLE")
            continue
        for _ in range(rounds):
            mid = (lo + hi) / 2
            probe[w] = mid
            if feasible(prep, probe, level, counter):
                hi = mid
            else:
                lo = mid
        U[w] = lo
    return tuple(U)


def horizon(prep):
    g = prep.problem.model
    rel = max(
        (r for w in g.worlds for r in w.releases if r is not None), default=0
    )
    total = sum(max(w.durations[i] for w in g.worlds) for i in range(len(g.operations)))
    return Q(rel) + Q(total) + 1


def ray_root(prep, T, level, f):
    """Exact Theorem-P root of R along T + t*1 (attained), or None."""
    m = len(T)
    out = solve(prep, None, level, offset=tuple(T), slope=(1,) * m, extra_floors=f, record=False)
    return out.get("scalar")


def direct(prep, p, f, level, cuts, *, iterations=60, eps=None, counter=None,
           deadline=None):
    """X5: cut generation on inf sum p D over the closure of F (Phase 3 statuses).

    ``eps`` is accepted for signature compatibility and ignored (repair C-5).
    """
    cuts = list(cuts)
    top = horizon(prep) + max(f)
    status = "ITERATION_LIMIT"
    upper, upper_point = None, None
    value, T = cover(p, f, cuts)
    for _ in range(iterations):
        if deadline is not None and perf_counter() > deadline:
            status = "TIME_LIMIT"
            break
        value, T = cover(p, f, cuts)
        if value is None:
            return {"status": "INFEASIBLE_RELAXATION", "cuts": len(cuts)}
        if feasible(prep, T, level, counter):
            status = "EXACT_ATTAINED"
            upper, upper_point = value, T
            break
        added = False
        t = ray_root(prep, T, level, f)
        if t is not None and t > 0:
            point = tuple(x + t for x in T)
            u = sum(pw * x for pw, x in zip(p, point))
            if upper is None or u < upper:
                upper, upper_point = u, point
            if point not in cuts:  # exact non-strict ray cut: OR_w T'_w >= T_w + t*
                cuts.append(point)
                added = True
        cut = coordinate_lift(prep, T, level, top, counter)
        if cut not in cuts:
            cuts.append(cut)
            added = True
        if not added:
            status = "STALLED_WITH_VALID_LOWER_BOUND"
            break
    if status != "EXACT_ATTAINED" and upper is not None and value is not None:
        if upper == value:
            status = "EXACT_ATTAINED"
        elif status in ("ITERATION_LIMIT", "TIME_LIMIT", "STALLED_WITH_VALID_LOWER_BOUND"):
            status = "CERTIFIED_RATIONAL_BRACKET"
    return {"status": status, "value": value, "point": T, "cuts": cuts,
            "upper": upper, "upper_point": upper_point,
            "upper_attained": upper is not None,
            "bracket_width": None if upper is None or value is None else upper - value}


def thresholds(prep, level):
    """Per source world v: sorted residual incidence thresholds ell_v(o) + delta(w, v).

    Residual identity o is forced (paid) in world w iff some v with o in M_v
    has D_v < ell_v(o) + delta(w, v); hence every world's least charge is a
    step function of D whose steps lie on these per-coordinate values.
    """
    g = prep.problem.model
    m = len(g.worlds)
    n = prep.tree.normalized
    sep = n.tree.separation
    rtail = prep.tree.tails
    rreq = [w.required for w in n.residual.worlds]
    found = [set() for _ in range(m)]
    for w in range(m):
        for o in range(len(n.residual_index)):
            for v in range(m):
                if o in rreq[v] and sep(w, v) != inf:
                    found[v].add(Q(rtail[v][o]) + sep(w, v))
    return [sorted(x) for x in found]


def forced_charge(prep, D, level):
    from .capacity_windows import windows

    out = windows(prep, D, level)
    if out["status"] == "INFEASIBLE_BUDGET":
        return None
    if out["status"] != "WINDOWS":
        return None
    return out["spend"]


def hierarchy(problem, query_spec, *, level="W3", prep=None, phase1=None, seconds=30,
              subsets_upto=6, cell_limit=256):
    """All levels X0-X6 for an expected or mean objective, with timings."""
    from .capacity_windows import prepare

    g = problem.model
    contract = validate(query_spec, g)
    if contract.scalar:
        raise ValueError("Expected hierarchy requires an expected or mean objective")
    lam = g.penalty if contract.mode == "expected" else 0
    began = perf_counter()
    deadline = began + seconds
    prep = prep or prepare(problem)
    m = len(g.worlds)
    p = tuple(g.mass())
    out = {"mode": contract.mode, "level": level, "worlds": m}
    phase1_floors = None
    if phase1 is not None and phase1.get("status") == "LOWER_BOUND_VERIFIED":
        out["X0"] = phase1["normal"]
        out["X1"] = phase1["combined"]
        phase1_floors = phase1["floors"]
    f = floors_of(prep, phase1_floors)
    if any(x == inf for x in f):
        out["status"] = "RELAXATION_INFEASIBLE_FLOOR"
        return out
    mandatory = tuple(g.charge(w.required)[0] for w in g.worlds)
    base_charge = lam * sum(pw * c for pw, c in zip(p, mandatory))
    base = sum(pw * fw for pw, fw in zip(p, f))
    counter = [0]
    t = perf_counter()
    root = subset_root(prep, frozenset(range(m)), level, f)
    if root is None:
        out["status"] = "RELAXATION_INFEASIBLE"
        return out
    out["robust_root"] = root
    out["X2"] = base + lift_value(p, f, range(m), root) + base_charge
    out["time_X2"] = perf_counter() - t
    # X3 / X4: subset conflicts
    t = perf_counter()
    if m <= subsets_upto:
        family = [frozenset(C) for k in range(1, m + 1) for C in combinations(range(m), k)]
    else:
        family = [frozenset({w}) for w in range(m)]
        family += [frozenset(C) for C in combinations(range(m), 2)]
        family.append(frozenset(range(m)))
    conflicts = []
    best3, core = out["X2"] - base_charge, frozenset(range(m))
    for C in family:
        if perf_counter() > deadline:
            out["X3_truncated"] = True
            break
        tc = subset_root(prep, C, level, f)
        if tc is None:
            continue
        if tc > max(f[w] for w in C):
            conflicts.append((C, tc))
            v = base + lift_value(p, f, C, tc)
            if v > best3:
                best3, core = v, C
    out["X3"] = best3 + base_charge
    out["X3_core"] = sorted(core)
    out["conflicts"] = [(sorted(C), tc) for C, tc in conflicts]
    out["time_X3"] = perf_counter() - t
    t = perf_counter()
    cuts = [tuple(tc if w in C else inf for w in range(m)) for C, tc in conflicts]
    # A conflict "max_{C} T >= tc" is the closure of OR_{w in C} T_w >= tc.
    try:
        v4, _ = cover(p, f, cuts)
        out["X4"] = (v4 if v4 is not None else base) + base_charge
    except Budget:
        out["X4"] = out["X3"]
        out["X4_status"] = "COVER_LIMIT_FALLBACK_X3"
    out["time_X4"] = perf_counter() - t
    # X5: direct relaxation
    t = perf_counter()
    try:
        d = direct(prep, p, f, level, cuts, counter=counter, deadline=deadline)
    except Budget:
        d = {"status": "COVER_LIMIT", "value": None}
    out["X5_status"] = d["status"]
    out["X5"] = (max(d["value"], out["X4"] - base_charge) if d.get("value") is not None
                 else out["X4"] - base_charge) + base_charge
    out["X5_point"] = d.get("point")
    out["X5_upper"] = d.get("upper")
    out["X5_bracket_width"] = d.get("bracket_width")
    out["X5_cuts"] = len(d.get("cuts", ()))
    out["X5_cut_vectors"] = list(d.get("cuts", ()))  # Phase 3: valid closure cuts OR_w T_w >= U_w
    out["time_X5"] = perf_counter() - t
    # X6: charge cells
    t = perf_counter()
    out.update(charge_cells(prep, p, f, level, lam, d.get("cuts", cuts), out["X5"] - base_charge,
                            deadline, cell_limit, counter))
    out["X6"] = max(out["X6"], out["X5"]) if out.get("X6") is not None else out["X5"]
    out["time_X6"] = perf_counter() - t
    chain = [out.get("X0", -inf), out.get("X1", -inf)]
    for k in ("X2", "X3", "X4", "X5", "X6"):
        out[k + "_own"] = out[k]
        out[k] = max(out[k], *chain)
        chain.append(out[k])
    out["relaxation_queries"] = counter[0]
    out["seconds"] = perf_counter() - began
    out["status"] = "LOWER_BOUNDS_VERIFIED_BY_CONSTRUCTION"
    return out


def charge_cells(prep, p, f, level, lam, cuts, x5, deadline, cell_limit, counter):
    """X6: min over threshold cells of lambda*charge(cell) + relaxed time bound."""
    if lam == 0:
        return {"X6": None, "X6_status": "NO_CHARGE_TERM"}
    g = prep.problem.model
    m = len(g.worlds)
    theta = thresholds(prep, level)
    starts = []
    for w in range(m):
        cand = [f[w]] + [x for x in theta[w] if x > f[w]]
        starts.append(cand)
    total = 1
    for s in starts:
        total *= len(s)
    if total > cell_limit:
        # Safe fallback: charge at +inf deadlines (least possible), time bound X5.
        spend = forced_charge(prep, (inf,) * m, level)
        c = 0 if spend is None else sum(pw * s[0] for pw, s in zip(p, spend))
        return {"X6": x5 + lam * c, "X6_status": "CELL_LIMIT_FALLBACK", "cells": total}
    from itertools import product

    rows = []
    for lower in product(*starts):
        spend = forced_charge(prep, lower, level)
        if spend is None:
            continue  # charge at the cell's lower corner exceeds the budget in every point
        charge = sum(pw * s[0] for pw, s in zip(p, spend))
        cheap = max(x5, sum(pw * max(fw, lw) for pw, fw, lw in zip(p, f, lower)))
        rows.append((cheap + lam * charge, lower, charge))
    rows.sort()
    if not rows:
        return {"X6": None, "X6_status": "NO_AFFORDABLE_CELL"}
    best = inf
    exact = True
    evaluated = 0
    inner = {}
    prev = None
    for bound, lower, charge in rows:
        if bound >= best:
            break
        if perf_counter() > deadline:
            exact = False
            best = min(best, bound)
            break
        ff = tuple(max(a, b) for a, b in zip(f, lower))
        try:
            d = direct(prep, p, ff, level, cuts, counter=counter, deadline=deadline)
            v = d.get("value")
        except Budget:
            # Phase 3 repair C-10: the inner status must belong to THIS cell.  The
            # Phase 2 code reused the previous cell's `d`; a stale
            # INFEASIBLE_RELAXATION skipped this cell, which can overstate X6.
            CELL_LOG.append("INNER_BUDGET_AFTER_INFEASIBLE" if prev == "INFEASIBLE_RELAXATION" else "INNER_BUDGET")
            d, v = {"status": "INNER_BUDGET"}, None
        prev = d.get("status")
        evaluated += 1
        inner[d.get("status")] = inner.get(d.get("status"), 0) + 1
        if v is None:
            if d.get("status") == "INFEASIBLE_RELAXATION":
                continue
            v = bound - lam * charge
        best = min(best, max(v, bound - lam * charge) + lam * charge)
    # Charge is constant on each half-open product cell: no threshold of
    # source world v lies strictly inside [lower_v, next_v).
    attained = set(inner) <= {"EXACT_ATTAINED", "INFEASIBLE_RELAXATION"}
    return {"X6": best, "X6_status": "CELLS_ENUMERATED" if exact else "TIME_LIMIT_PARTIAL",
            "X6_exact": bool(exact and attained), "X6_inner_statuses": inner,
            "cells": total, "cells_evaluated": evaluated}
