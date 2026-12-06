"""Joint deadline-charge expected master relaxation (Additional Phase 3).

Master variables: completion T_w (continuous) and acquisition indicators
z_{w,o} (binary, one per physical identity and world: an identity's charge is
counted once per world however many certificates force it).

Constraints (each is valid for every original feasible policy pi mapped to
T_w = T_w(pi), z_{w,o} = [o in P_w(pi)]):
  floors          T_w >= f_w                       (Phase 1/2 capacity floors)
  mandatory       z_{w,o} = 1 for o in M_w
  conflicts       OR_{w in C} T_w >= theta_w  (> when strict)
                  (Phase 2 subset roots; Phase 3 engine infeasibility cores)
  implications    AND_{w in C} T_w < theta_w (<= when not strict) => z_{v,o} = 1
                  (normalized forcing; Phase 3 conditioned forcing)
  budgets         c(z_v) <= B for every world (pathwise vector caps)
Objective  sum_w p_w T_w + lambda sum_w p_w sum_o c_1(o) z_{w,o}   (or max_w T_w).

Every constraint compares a single T_w with a constant, so an optimal (or
infimal) T_w lies in the finite candidate set {f_w} U {thresholds of w},
each with an 'open' flag (T_w > theta).  The master is solved EXACTLY by
branch and bound over these candidates; z is the least vector satisfying the
implications.  The value is an infimum; 'attained' is false when an optimal
coordinate sits at an open endpoint.  A master value is a valid original
lower bound because every policy maps to a feasible master point of equal
objective (proof: docs/icaps2027/capacity_phase3/EXPECTED_COUPLING_RELAXATION.md).
"""

from fractions import Fraction as Q
from itertools import combinations
from math import inf
from time import perf_counter

from .progressive_model import fits


class MasterLimit(Exception):
    pass


# ---------------------------------------------------------- comparisons
def lt(c, th):
    return c[0] < th


def le(c, th):
    return c[0] < th if c[1] else c[0] <= th


def ge(c, th):
    return c[0] >= th


def gt(c, th):
    return c[0] >= th if c[1] else c[0] > th


def conflict_ok(T, cut):
    for w, th in zip(cut["core"], cut["theta"]):
        if (gt if cut["strict"] else ge)(T[w], th):
            return True
    return False


def premise(T, imp):
    return all((lt if imp["strict"] else le)(T[w], th) for w, th in zip(imp["core"], imp["theta"]))


# ---------------------------------------------------------- master solve
def solve(problem, floors, conflicts, implications, *, objective="expected", node_limit=3_000_000,
          budget=None, seconds=None):
    """Exact master over the candidate thresholds.  ``budget``/``seconds``: cooperative
    monotonic budget checked at every branch-and-bound node (Phase 4, C-11); on a
    limit the root bound (floors + mandatory charges) is returned, still valid."""
    from .capacity_budget import BudgetExceeded, ensure
    from .capacity_semantics import require_positive_durations

    require_positive_durations(problem)  # A7 defense in depth
    bud = ensure(budget, seconds)
    g = problem.model
    m, N = len(g.worlds), len(g.operations)
    p = g.mass()
    lam = g.penalty if objective == "expected" else 0
    c1 = [op.costs[0] for op in g.operations]
    mand = [frozenset(w.required) for w in g.worlds]
    cand = []
    for w in range(m):
        xs = {(floors[w], False)}
        for cut in conflicts:
            for v, th in zip(cut["core"], cut["theta"]):
                if v == w and th != inf:
                    xs.add((th, bool(cut["strict"])))
        for imp in implications:
            for v, th in zip(imp["core"], imp["theta"]):
                if v == w and th != inf:
                    xs.add((th, not imp["strict"]))
        xs = sorted(x for x in xs if (x[0], x[1]) >= (floors[w], False))
        cand.append(xs)
    by_last = {}
    for cut in conflicts:
        k = max(cut["core"]) if cut["core"] else -1
        by_last.setdefault(k, []).append(cut)
    if -1 in by_last:
        return {"status": "MASTER_INFEASIBLE", "reason": "EMPTY_CONFLICT"}
    base_charge = sum(p[w] * sum(c1[o] for o in mand[w]) for w in range(m))
    best = {"value": None, "T": None, "z": None}
    nodes = [0]

    def evaluate(T):
        z = [set(mand[w]) for w in range(m)]
        for imp in implications:
            if premise(T, imp):
                z[imp["world"]].add(imp["identity"])
        if not all(fits(g.charge(z[w]), g.budget) for w in range(m)):
            return None, None
        if objective == "robust":
            return max(T[w][0] for w in range(m)), z
        val = sum(p[w] * T[w][0] for w in range(m))
        if lam:
            val += lam * sum(p[w] * sum(c1[o] for o in z[w]) for w in range(m))
        return val, z

    def lower(T, k):
        if objective == "robust":
            return max([T[w][0] for w in range(k)] + [floors[w] for w in range(k, m)])
        v = sum(p[w] * T[w][0] for w in range(k)) + sum(p[w] * floors[w] for w in range(k, m))
        return v + lam * base_charge

    def key(val, T):
        return (val, any(T[w][1] for w in range(m)))

    def dfs(k, T):
        nodes[0] += 1
        if nodes[0] > node_limit:
            raise MasterLimit
        bud.charge(1)
        if best["value"] is not None and lower(T, k) > best["value"]:
            return
        if k == m:
            val, z = evaluate(T)
            if val is None:
                return
            if best["value"] is None or key(val, T) < key(best["value"], best["T"]):
                best.update(value=val, T=tuple(T), z=z)
            return
        for c in cand[k]:
            T.append(c)
            if all(conflict_ok(T, cut) for cut in by_last.get(k, ())):
                dfs(k + 1, T)
            T.pop()

    began = perf_counter()
    try:
        dfs(0, [])
    except MasterLimit:
        root = lower([], 0)
        return {"status": "MASTER_NODE_LIMIT", "value": root, "attained": False, "nodes": nodes[0],
                "disposition": "WORK_LIMIT",
                "note": "value is the root bound (floors and mandatory charges), still valid"}
    except BudgetExceeded as e:
        root = lower([], 0)
        return {"status": "MASTER_NODE_LIMIT", "value": root, "attained": False, "nodes": nodes[0],
                "disposition": e.status,
                "note": "value is the root bound (floors and mandatory charges), still valid"}
    if best["value"] is None:
        return {"status": "MASTER_INFEASIBLE", "nodes": nodes[0]}
    return {"status": "MASTER_OPTIMUM", "value": best["value"], "point": best["T"],
            "attained": not any(c[1] for c in best["T"]),
            "z": tuple(frozenset(x) for x in best["z"]), "nodes": nodes[0],
            "seconds": perf_counter() - began,
            "candidates": tuple(len(c) for c in cand)}


# ------------------------------------------------- constraint generators
def phase2_conflicts(hier, m):
    """Phase 2 subset-root conflicts: max_{w in C} T_w >= t_C (non-strict closure)."""
    out = []
    for C, tc in hier.get("conflicts", ()):
        C = tuple(sorted(C))
        out.append({"core": C, "theta": (tc,) * len(C), "strict": False, "source": "PHASE2_SUBSET_ROOT"})
    return out


def normalized_implications(problem):
    """Normalized information forcing as single-world implications.

    o in M_w, w != v, o not in M_v:  T_w < delta0(w, v) + tail_w(o)  =>  z_{v,o}
    (delta0: separation from precedence-earliest observation starts).
    """
    from .capacity_conditioned import Engine

    g = problem.model
    m = len(g.worlds)
    eng = Engine(problem, (inf,) * m, level="A").run()
    out = []
    for w, world in enumerate(g.worlds):
        tail = [0] * len(g.operations)
        for i in sorted(world.required, reverse=True):
            tail[i] = max(tail[i], world.durations[i])
            for j in g.operations[i].parents:
                tail[j] = max(tail[j], tail[i] + world.durations[j])
        for v in range(m):
            if v == w:
                continue
            sep = eng.get("SEP0", min(w, v), max(w, v))
            d = sep["value"].c
            for o in sorted(world.required - g.worlds[v].required):
                if d == inf:
                    out.append({"world": v, "identity": o, "core": (), "theta": (), "strict": True,
                                "source": "NORMALIZED_PERMANENT"})
                else:
                    out.append({"world": v, "identity": o, "core": (w,), "theta": (d + tail[o],),
                                "strict": not sep["strict"], "source": "NORMALIZED_FORCING"})
    return out


#: Phase 4 repair (C-14): the only certificate targets with a proved conversion
#: into a master constraint, each with the checker scope it must carry and the
#: interface it may enter.  EARLIEST/LATEST/ORDER/SEP/SEP0 facts are timing or
#: separation facts conditional on execution; they never imply z_{w,o} = 1.
CONVERSIONS = {
    "PRESENT": ("CONDITIONED_ACQUISITION_NECESSITY_VERIFIED", "IMPLICATION"),
    "INFEASIBLE": ("JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED", "CONFLICT"),
}
INTERFACES = ("IMPLICATION", "CONFLICT")


def from_certificate(problem, cert, *, world=None, identity=None, source="", interface=None, query=None):
    """Build a master cut ONLY from an independently verified certificate whose
    target type has a proved conversion (PRESENT -> acquisition implication,
    INFEASIBLE -> deadline/charge conflict).  Everything else is rejected.

    The certificate proves its conclusion for every original policy meeting
    D + t d (all deadline coordinates it reads) for t in its interval I.
    Conflict (INFEASIBLE):  OR_{w in core} T_w >= D_w + hi d_w   (> when I closed)
    Implication (PRESENT):  AND_{w in core} T_w < D_w + hi d_w   (<= when I closed)
                            => z_{world, identity} = 1
    (coordinates with d_w = 0 use the same flag, which only weakens the cut.)

    interface: 'IMPLICATION' or 'CONFLICT' when the caller requests one kind;
    query: optional (deadlines, direction) the caller conditioned on; the
    certificate must carry exactly that query.
    """
    from .capacity_conditioned_check import load, verify

    if isinstance(cert.get("interval"), list) or any(isinstance(x, str) for x in cert.get("deadlines", ())):
        cert = load(cert)
    tgt = cert.get("target") or {}
    kind = tgt.get("kind")
    if kind not in CONVERSIONS:
        raise ValueError(f"CONVERSION_UNSUPPORTED_TARGET:{kind}")
    scope, iface = CONVERSIONS[kind]
    if interface is not None and interface != iface:
        raise ValueError(f"CONVERSION_INTERFACE_MISMATCH:{kind}->{interface}")
    if cert.get("claim") != scope:
        raise ValueError("CONVERSION_SCOPE_MISMATCH")
    got = verify(problem, cert)  # raises ValueError when not independently verified
    if got != scope:
        raise ValueError("CONVERSION_SCOPE_MISMATCH")
    m = len(problem.model.worlds)
    hi, closed = cert["interval"]
    core = tuple(cert["core"])
    D, d = tuple(cert["deadlines"]), tuple(cert["direction"])
    if query is not None:
        qD, qd = query
        if tuple(qD) != D or tuple(qd) != d:
            raise ValueError("CONVERSION_QUERY_MISMATCH")
    if len(set(core)) != len(core) or any(not (isinstance(w, int) and 0 <= w < m) for w in core):
        raise ValueError("CONVERSION_BAD_CORE")
    if any(D[w] == inf for w in core):
        raise ValueError("CONVERSION_BAD_CORE")
    theta = tuple(D[w] + (hi * d[w] if d[w] else 0) if not (hi == inf and d[w]) else inf for w in core)
    if kind == "INFEASIBLE":
        if world is not None or identity is not None:
            raise ValueError("CONVERSION_INTERFACE_MISMATCH:INFEASIBLE->IMPLICATION")
        if not core:
            return {"core": (), "theta": (), "strict": True, "source": source, "certificate": "VERIFIED",
                    "scope": scope}
        return {"core": core, "theta": theta, "strict": bool(closed), "source": source,
                "certificate": "VERIFIED", "scope": scope}
    w, o = tgt["key"]
    if not (isinstance(w, int) and 0 <= w < m and isinstance(o, int) and 0 <= o < len(problem.model.operations)):
        raise ValueError("CONVERSION_BAD_TARGET")
    if (world, identity) != (None, None) and (w, o) != (world, identity):
        raise ValueError("certificate target differs from the claimed implication")
    keep = tuple((v, t) for v, t in zip(core, theta) if t != inf)
    if len(keep) < len(core):  # T_v < inf is always true: drop the coordinate
        core, theta = tuple(v for v, _ in keep), tuple(t for _, t in keep)
    return {"world": w, "identity": o, "core": core, "theta": theta, "strict": not closed,
            "source": source, "certificate": "VERIFIED", "scope": scope}


CERT_LOG = {"verified": 0, "rejected": 0, "reasons": {}}


def engine_cuts(problem, sol, *, level, floors):
    """Run the conditioned engine at the master point; return new VERIFIED cuts."""
    from .capacity_conditioned import implications

    T = sol["point"]
    m = len(T)
    D = tuple(x for x, _ in T)
    plus = frozenset(w for w in range(m) if T[w][1])
    out = implications(problem, D, level=level, floors=floors, plus=plus, certify=True)
    cuts, imps = [], []

    def build(cert, **kw):
        try:
            cut = from_certificate(problem, cert, **kw)
            CERT_LOG["verified"] += 1
            return cut
        except ValueError as e:
            CERT_LOG["rejected"] += 1
            CERT_LOG["reasons"][str(e)] = CERT_LOG["reasons"].get(str(e), 0) + 1
            return None

    c = out["conflict"]
    if c is not None:
        cut = build(c["certificate"], source=f"ENGINE_{level}:{c['rule']}")
        if cut is not None and cut["core"]:
            cut["rules"] = c["rules"]
            if not conflict_ok(T, cut):
                cuts.append(cut)
    for i in out["implications"]:
        imp = build(i["certificate"], world=i["world"], identity=i["identity"], source=f"ENGINE_{level}")
        if imp is None:
            continue
        imp["rules"] = i["rules"]
        if premise(T, imp) and i["identity"] not in sol["z"][i["world"]]:
            imps.append(imp)
    return cuts, imps, out


def x5_conflicts(hier):
    """Phase 2 X5 closure cuts (vectors U): OR_w T_w >= U_w (non-strict, inf entries unusable)."""
    out = []
    for U in hier.get("X5_cut_vectors", ()) or ():
        core = tuple(w for w, u in enumerate(U) if u != inf)
        out.append({"core": core, "theta": tuple(U[w] for w in core), "strict": False, "source": "PHASE2_X5_CUT"})
    return out


def reference_pair_cuts(problem, sol, *, seconds=20):
    """Deadline-only pairwise coupling (B4): exact restricted-support slack."""
    from .capacity_joint_reference import restrict, search

    T = sol["point"]
    m = len(T)
    cuts, calls, limits = [], 0, 0
    groups = [(w,) for w in range(m)] + list(combinations(range(m), 2))
    for C in groups:
        sub = restrict(problem, C)
        D = tuple(T[w][0] for w in C)
        r = search(sub, "slack", deadlines=D, seconds=seconds)
        calls += 1
        if r["status"] == "LIMIT":
            limits += 1
            continue
        if r["status"] != "OPTIMAL":
            continue
        s = r["value"]
        if s > 0:
            cut = {"core": C, "theta": tuple(T[w][0] + s for w in C), "strict": False,
                   "source": "PAIR_REFERENCE_SLACK" if len(C) == 2 else "SINGLE_REFERENCE_SLACK"}
            if not conflict_ok(T, cut):
                cuts.append(cut)
    return cuts, {"calls": calls, "limits": limits}


def cut_loop(problem, floors, conflicts, implications, *, oracle, objective="expected",
             max_iter=40, seconds=60, node_limit=3_000_000, budget=None, hard_seconds=None):
    """Bounded cut generation; every iterate's value is a valid lower bound.

    ``seconds`` keeps its Phase 3 meaning (checked between iterations, after a
    master solve).  Phase 4 (C-11): each master solve additionally receives the
    REMAINING part of an optional cooperative budget (``budget`` or
    ``hard_seconds``), so one master solve can no longer run unboundedly; the
    oracle is an external call and is only checked before and after.
    """
    from .capacity_budget import ensure

    bud = ensure(budget, hard_seconds) if (budget is not None or hard_seconds is not None) else None
    conflicts, implications = list(conflicts), list(implications)
    began = perf_counter()
    history = []
    status = "ITERATION_LIMIT"
    sol = None
    for it in range(max_iter):
        sol = solve(problem, floors, conflicts, implications, objective=objective, node_limit=node_limit,
                    budget=bud)
        if sol["status"] != "MASTER_OPTIMUM":
            status = sol["status"]
            if history and sol.get("disposition") in ("TIME_LIMIT", "WORK_LIMIT"):
                # keep the last attained iterate: it is a valid bound and >= the root bound
                sol = dict(sol, value=history[-1], point=None, z=None, attained=False)
            break
        history.append(sol["value"])
        if perf_counter() - began > seconds or (bud is not None and bud.remaining() == 0):
            status = "TIME_LIMIT"
            break
        new_c, new_i, info = oracle(problem, sol)
        new_c = [c for c in new_c if c not in conflicts]
        new_i = [i for i in new_i if i not in implications]
        if not new_c and not new_i:
            status = "NO_VIOLATED_CUT"
            break
        conflicts += new_c
        implications += new_i
    return {"status": status, "value": None if sol is None else sol.get("value"),
            "attained": None if sol is None else sol.get("attained"),
            "point": None if sol is None else sol.get("point"),
            "z": None if sol is None else sol.get("z"),
            "iterations": len(history), "history": history,
            "conflicts": conflicts, "implications": implications,
            "seconds": perf_counter() - began}


# ------------------------------------------------- scenario-group bounds
def group_values(problem, *, objective="expected", max_size=None, seconds=60, proper=True, budget=None,
                 log=None):
    """L_C = mass(C) * OPT(restricted support C) for every group (exact reference).

    ``seconds`` is the per-group reference budget; ``budget`` (optional) is the
    caller's overall cooperative budget whose REMAINING time bounds every group
    call (Phase 4, C-11).  Groups completed before a limit are kept (each L_C
    is individually valid); ``log`` (a list) receives one disposition per group.
    """
    from .capacity_budget import BudgetExceeded
    from .capacity_joint_reference import restrict, search

    g = problem.model
    m = len(g.worlds)
    mass = g.mass()
    top = (m - 1 if proper else m) if max_size is None else min(max_size, m - 1 if proper else m)
    out, limits = {}, 0
    for k in range(1, top + 1):
        for C in combinations(range(m), k):
            try:
                if budget is not None:
                    budget.check_time()
                r = search(restrict(problem, C), objective, seconds=seconds,
                           budget=None if budget is None else budget.child(seconds))
            except BudgetExceeded as e:
                r = {"status": "LIMIT", "disposition": e.status}
            if log is not None:
                log.append({"group": C, "status": r["status"], "disposition": r.get("disposition")})
            if r["status"] != "OPTIMAL":
                limits += 1
                continue
            out[C] = sum(mass[w] for w in C) * r["value"]
    return out, limits


def packing_lp(m, values, baseline=None, budget=None):
    """Exact max sum alpha_C e_C s.t. sum_{C ni w} alpha_C <= 1, alpha >= 0.

    With baseline f (per-world p_w * f_w), e_C = L_C - sum_{w in C} baseline_w and
    the bound is sum_w baseline_w + LP value (baseline-subtracted aggregation).
    Solved exactly by enumerating basic feasible solutions.
    """
    groups = sorted(values)
    base = baseline or {w: Q(0) for w in range(m)}
    e = [values[C] - sum(base[w] for w in C) for C in groups]
    k = len(groups)
    cols = [[Q(1) if w in C else Q(0) for w in range(m)] for C in groups]
    cols += [[Q(1) if r == w else Q(0) for r in range(m)] for w in range(m)]  # slacks
    obj = e + [Q(0)] * m
    best, arg = Q(0), None
    for basis in combinations(range(k + m), m):
        if budget is not None:
            budget.charge(1)  # cooperative: C(k+m, m) bases
        A = [[cols[j][r] for j in basis] for r in range(m)]
        x = gauss(A, [Q(1)] * m)
        if x is None or any(v < 0 for v in x):
            continue
        val = sum(obj[j] * v for j, v in zip(basis, x))
        if val > best:
            best, arg = val, {groups[j]: v for j, v in zip(basis, x) if j < k and v}
    return sum(base.values()) + best, arg


def gauss(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = next((r for r in range(c, n) if M[r][c] != 0), None)
        if piv is None:
            return None
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def group_bound(problem, *, objective="expected", seconds=60, max_size=None, budget=None, total_seconds=None):
    """B9: best of disjoint partitions, fractional packing and baseline-subtracted packing.

    Phase 4 (C-11): ``budget``/``total_seconds`` bound the whole computation
    cooperatively (group references and basis enumeration).  Packing over the
    groups completed before a limit is still a valid lower bound because every
    retained L_C is individually valid and the LP only weakens when groups are
    missing; if a singleton is missing the bound is not formed (REFERENCE_LIMIT).
    """
    from .capacity_budget import BudgetExceeded, ensure

    m = len(problem.model.worlds)
    if m < 3:
        return {"status": "NOT_APPLICABLE_TWO_WORLDS", "note": "a proper scenario group of a two-world model is a single world"}
    bud = ensure(budget, total_seconds) if (budget is not None or total_seconds is not None) else None
    glog = []
    vals, limits = group_values(problem, objective=objective, max_size=max_size, seconds=seconds, budget=bud,
                                log=glog)
    singles = {w: vals.get((w,)) for w in range(m)}
    if any(v is None for v in singles.values()):
        return {"status": "REFERENCE_LIMIT", "limits": limits, "group_log": glog,
                "completed_groups": {str(C): str(v) for C, v in vals.items()}}
    try:
        plain, a1 = packing_lp(m, vals, budget=bud)
        sub, a2 = packing_lp(m, vals, baseline=singles, budget=bud)
    except BudgetExceeded as e:
        return {"status": "REFERENCE_LIMIT", "disposition": e.status, "limits": limits, "group_log": glog,
                "singles_sum": sum(singles.values()),
                "note": "singletons are valid; the sum of singleton bounds is a valid (weaker) group bound"}
    best = max(plain, sub)
    return {"status": "GROUP_BOUND", "value": best, "plain_packing": plain, "baseline_subtracted": sub,
            "weights": a2 if sub >= plain else a1, "groups": len(vals), "limits": limits,
            "singles_sum": sum(singles.values())}
