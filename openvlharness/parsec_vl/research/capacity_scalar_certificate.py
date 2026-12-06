"""Global scalar relaxation certificates and their independent verifier.

A certificate claims: for the ray D(t) = a + b t (b > 0), the earliest
relaxation-feasible scalar of R at level W is t*, and (weighted objectives)
the scalar relaxation optimum is J*.  It contains

* ``coverage``: items whose union is [-inf, t*), each proving R(D(t)) is
  infeasible on its piece:
    FLOOR               t < floor scalar (recomputed by the verifier);
    BUDGET              least paid set unaffordable (checked at the piece start
                        and at every independently recomputed threshold inside);
    MONOTONE_EXCLUSION  fixed-query infeasibility certificate at the right end
                        y; upward closure of R gives the whole [x, y];
    WINDOW_EMPTY        some forced window [e, q(t)] is empty for t < y;
    PIECE               symbolic interval [A(t), B(t)) with strictly positive
                        energetic excess on [x, y) (checked at every breakpoint);
    DEMAND_EXCEEDS_CAPACITY / INFEASIBLE_WINDOW  constant obstruction.
* ``root``: t* with R(D(t*)) feasible, verified with the complete arrangement
  reference on independently rebuilt windows.
* ``objective``: candidate points {t*} U {thresholds > t*} with their charges.

Additional Phase 3 correction (PHASE2_CORRECTIONS.md, record C-1/C-2).  The
Phase 2 verifier accepted a forged root 13/3 for param-063 (true 88/21): an
INFEASIBLE_WINDOW item was "checked" at its left end and midpoint only, but
relaxation feasibility can change inside a forcing regime (energetic zero
crossings).  Sampled exclusion rules are removed.  Every coverage item is now
accepted only through a sufficient argument:

* FLOOR, BUDGET (piecewise-constant paid sets, every independent threshold
  checked) and DEMAND_EXCEEDS_CAPACITY (job present on a threshold-free piece);
* RIGHT_END_MONOTONE: an item [x, y) with y < t* is excluded when R(D(y)) is
  independently infeasible (fixed-query certificate or exact decision); upward
  closure of R then excludes [x, y];
* LEFT_NEIGHBOURHOOD of the root: the last item [x, t*) is excluded by the
  independent full-scan exact scalar reference (Approach C).  This part of the
  check re-solves the scalar problem; it is reported as such and is not a fast
  verification.

Certificates (schema capacity-scalar-certificate-v2) bind the original model,
normalized model, external query, objective mode, affine coefficients, world
masses, budgets, capacities, demands, dispatch semantics, relaxation level and
ray identity.  A scalar certificate never certifies an expected or mean query;
expected optimization uses the separately typed INTERNAL_SCALAR_RAY object.

The verifier never calls the parametric solver, its region list, its envelope
code or the production separator.  It rebuilds windows with
``capacity_windows.independent_rows`` and thresholds with the independent
incidence path, so a defect shared with the solver must also be present in
those separately coded routines.
"""

from fractions import Fraction as Q
from itertools import combinations
from math import inf

from .capacity_energy import check_no_violation, precheck
from .capacity_objective import scalar_value, validate
from .capacity_windows import independent_rows, resource_jobs

KIND = "GLOBAL_SCALAR_RELAXATION_OPTIMUM"
INTERNAL = "INTERNAL_SCALAR_RAY"
SCHEMA = "capacity-scalar-certificate-v2"


def bindings(problem, objective, level, a, b):
    """Every model and query field the claim depends on (Phase 3 repair C-2)."""
    from dataclasses import asdict

    from .gated_tail_budget_certificate import fingerprint
    from .normalform_model import normalize

    g = problem.model
    try:
        normalized = fingerprint(asdict(normalize(g, relax_capacity=True).residual))
    except ValueError as error:  # unsupported normalization: bind the reason
        normalized = "UNNORMALIZABLE:" + str(error)
    return {
        "original_model": fingerprint(asdict(problem)),
        "normalized_model": normalized,
        "query": None if objective is None else objective.identity(),
        "objective_mode": None if objective is None else objective.mode,
        "offset": tuple(a),
        "slope": tuple(b),
        "masses": tuple(g.mass()),
        "budget": g.budget,
        "capacities": tuple(problem.capacities),
        "demands": tuple(map(tuple, problem.demands)),
        "dispatch": problem.dispatch,
        "level": level,
        "ray": fingerprint({"offset": tuple(a), "slope": tuple(b)}),
        "schema": SCHEMA,
    }


def ray(a, b, t):
    return tuple(inf if x == inf else x + y * t for x, y in zip(a, b))


# ------------------------------------------------------------------ issuing
def issue(prep, result, objective, level):
    """Build a certificate from a solve() result (requires record=True)."""
    from .capacity_parametric import deadlines, incidence_data, paid_charge, thresholds
    from .capacity_windows import query

    if result.get("status") != "SCALAR_RELAXATION_OPTIMUM":
        raise ValueError("Only an optimum can be certified")
    g = prep.problem.model
    a, b = result["offset"], result["slope"]
    t_star = result["scalar"]
    coverage = []
    for item in result["trace"]:
        row = dict(item)
        if row["kind"] == "FLOOR":
            row["from"] = -inf
        if row["kind"] == "MONOTONE_EXCLUSION":
            y = row["until"]
            got = query(prep, deadlines(a, b, y), level, certificate=True)
            row["at_end"] = got
        coverage.append(row)
    cert = {
        "kind": KIND if objective is not None else INTERNAL,
        "schema": SCHEMA,
        "bindings": bindings(prep.problem, objective, level, a, b),
        "level": level,
        "offset": a,
        "slope": b,
        "scalar": t_star,
        "objective": None if objective is None else objective.identity(),
        "coverage": coverage,
    }
    if objective is not None and objective.mode in ("affine_charge", "lex"):
        data = incidence_data(prep, a, b, level)
        points = [t_star] + [x for x in thresholds(data, t_star)]
        cert["candidates"] = [(t, paid_charge(prep, data, a, t)[2]) for t in points]
        cert["value"] = result["objective"]
    elif objective is not None:
        cert["value"] = result["objective"]
    return cert


# ---------------------------------------------------------------- verifying
def _floors(problem):
    from .capacity_bounds import physical_bounds
    from .tree_deadline import prepare_tree

    g = problem.model
    tree = prepare_tree(g, relax_capacity=True)
    return tuple(
        max(tree.floors[w], physical_bounds(problem, w)["deterministic_lb"])
        for w in range(len(g.worlds))
    )


def _independent_thresholds(problem, a, b, level, lo, hi):
    from .capacity_parametric import incidence_data
    from .capacity_windows import prepare

    data = incidence_data(prepare(problem), a, b, level, independent=True)
    return sorted({th for rows in data.values() for th, _, _ in rows if lo < th < hi})


def _budget_ok(g, rows):
    from .progressive_model import fits

    return all(fits(g.charge({i for i, *_ in row}), g.budget) for row in rows)


def _feasible(problem, D, level, floors):
    """Independent fixed-query R(D) decision (complete reference separator)."""
    g = problem.model
    if any(d < f for d, f in zip(D, floors)):
        return False
    rows, caps = independent_rows(problem, D, level)
    if not _budget_ok(g, rows):
        return False
    for row in rows:
        for r, c in enumerate(caps):
            jobs = resource_jobs(row, r)
            if precheck(jobs, c):
                return False
            try:
                check_no_violation(jobs, c)
            except ValueError:
                return False
    return True


def _affine_q(problem, a, b, level, x, y):
    """Windows on [x, y] as exact affine functions, checked by a midpoint test."""
    # Interior points only: q may jump at a threshold located exactly at y.
    t1, t2, t3 = x, (x + y) / 2, (x + 3 * y) / 4
    r1, _ = independent_rows(problem, ray(a, b, t1), level)
    r2, _ = independent_rows(problem, ray(a, b, t2), level)
    r3, caps = independent_rows(problem, ray(a, b, t3), level)
    out = []
    for w, (k1, k2, k3) in enumerate(zip(r1, r2, r3)):
        if not [j[0] for j in k1] == [j[0] for j in k2] == [j[0] for j in k3]:
            raise ValueError("Job set changes inside a certified piece")
        row = []
        for (i, e, q1, p, d), (_, _, q2, _, _), (_, _, q3, _, _) in zip(k1, k2, k3):
            if q1 == inf or q2 == inf or q3 == inf:
                if not q1 == q2 == q3 == inf:
                    raise ValueError("Window finiteness changes inside a piece")
                row.append((i, e, None, p, d))
                continue
            s = (q2 - q1) / (t2 - t1)
            if q3 - q1 != s * (t3 - t1):
                raise ValueError("Window is not affine on a certified piece")
            row.append((i, e, (s, q1 - s * t1), p, d))
        out.append(row)
    return out, caps


def _piece_positive(problem, a, b, level, item):
    x, y = item["from"], item["until"]
    w, r = item["world"], item["resource"]
    (As, Ak), (Bs, Bk) = item["a"], item["b"]
    if y == inf:
        raise ValueError("PIECE must be bounded")
    rows, caps = _affine_q(problem, a, b, level, x, y)
    c = caps[r]
    jobs = [(e, line, p, d[r]) for i, e, line, p, d in rows[w] if line is not None and d[r]]

    def A(t):
        return As * t + Ak

    def B(t):
        return Bs * t + Bk

    def g(t):
        total = 0
        for e, (s, k), p, d in jobs:
            q = s * t + k
            total += d * max(0, min(p, B(t) - A(t), e + p - A(t), B(t) - q))
        return total - c * (B(t) - A(t))

    # Breakpoints: ties among the affine terms of every overlap and A = B.
    pts = {x}
    affine = [(Bs - As, Bk - Ak)]
    for e, (s, k), p, d in jobs:
        terms = [(0, p), (Bs - As, Bk - Ak), (-As, e + p - Ak), (Bs - s, Bk - k), (0, 0)]
        affine += terms
        for (u1, v1), (u2, v2) in combinations(terms, 2):
            if u1 != u2:
                z = Q(v2 - v1, 1) / (u1 - u2)
                if x < z < y:
                    pts.add(z)
    if not all(A(t) <= B(t) for t in (x, y)):
        raise ValueError("Certified interval curve is inverted on the piece")
    if any(g(t) <= 0 for t in pts):
        raise ValueError("Energetic excess not strictly positive on a certified piece")
    if g(y) < 0:
        raise ValueError("Energetic excess becomes negative before the piece end")
    return True


def _left_neighbourhood(problem, a, b, level, t_star):
    """Approach C: independent full-scan exact scalar root (re-solves the ray)."""
    from .capacity_parametric import reference
    from .capacity_windows import prepare

    got = reference(prepare(problem), a, b, level)
    if got.get("status") != "SCALAR_RELAXATION_OPTIMUM" or got["scalar"] != t_star:
        raise ValueError(
            f"Root left neighbourhood not excluded: independent exact root {got.get('scalar')} != {t_star}"
        )


def verify_detail(problem, query_spec, cert, level=None, *, internal=False):
    """Repaired independent verification; returns (status, per-item modes)."""
    from .capacity_windows import verify_query_certificate

    problem.validate()
    g = problem.model
    if cert.get("schema") != SCHEMA or "bindings" not in cert:
        raise ValueError("UNBOUND_LEGACY_CERTIFICATE: schema v2 bindings required")
    if internal:
        if cert.get("kind") != INTERNAL:
            raise ValueError("Not an internal scalar-ray proof object")
        contract = None
        a, b = tuple(cert["offset"]), tuple(cert["slope"])
    else:
        contract = validate(query_spec, g)
        if not contract.scalar:
            raise ValueError("INCOMPATIBLE_QUERY: a scalar certificate cannot certify an expected or mean objective")
        if cert.get("kind") != KIND:
            raise ValueError("Not a global scalar certificate")
        a, b = contract.offset, contract.slope
        if tuple(cert["offset"]) != tuple(a) or tuple(cert["slope"]) != tuple(b):
            raise ValueError("Certificate ray differs from the objective contract")
        if cert["objective"] != contract.identity():
            raise ValueError("Certificate is bound to a different objective")
    if level is not None and cert.get("level") != level:
        raise ValueError("Certificate is bound to a different relaxation level")
    level = cert["level"]
    if any(x <= 0 for x in b):
        raise ValueError("Ray slopes must be positive")
    expected = bindings(problem, contract, level, a, b)
    if cert["bindings"] != expected:
        bad = sorted(k for k in expected if cert["bindings"].get(k) != expected[k])
        raise ValueError(f"Certificate bindings differ from the model or query: {bad}")
    t_star = cert["scalar"]
    floors = _floors(problem)
    modes = []
    if not _feasible(problem, ray(a, b, t_star), level, floors):
        raise ValueError("R(D(t*)) is not feasible under independent reconstruction")
    finite = [(f - x) / Q(y) for f, x, y in zip(floors, a, b) if x != inf]
    floor_scalar = max(finite) if finite else -inf
    cursor = -inf
    for item in cert["coverage"]:
        x, y = item["from"], item["until"]
        if x != cursor:
            raise ValueError("Coverage has a gap or overlap at " + str(cursor))
        if not (x < y) or y > t_star:
            raise ValueError("Coverage item is empty, inverted or extends beyond the root")
        kind = item["kind"]
        if kind == "FLOOR":
            if y > floor_scalar:
                raise ValueError("FLOOR item exceeds the recomputed floor scalar")
            modes.append("FLOOR")
        elif kind == "BUDGET":
            for t in [x] + _independent_thresholds(problem, a, b, level, x, y):
                rows, _ = independent_rows(problem, ray(a, b, t), level)
                if _budget_ok(g, rows):
                    raise ValueError("Budget affordable inside a BUDGET item")
            modes.append("BUDGET_PIECEWISE_CONSTANT")
        elif kind == "MONOTONE_EXCLUSION":
            if y >= t_star:
                raise ValueError("Monotone exclusion cannot end at the feasible root")
            end = item["at_end"]
            D = ray(a, b, y)
            if end["status"] == "ENERGETIC_OVERLOAD":
                verify_query_certificate(problem, D, level, end["certificate"])
            elif _feasible(problem, D, level, floors):
                raise ValueError("Claimed infeasible right end is feasible")
            modes.append("RIGHT_END_MONOTONE")
        else:
            if kind not in ("DEMAND_EXCEEDS_CAPACITY", "INFEASIBLE_WINDOW", "WINDOW_EMPTY", "PIECE"):
                raise ValueError("Unknown coverage item " + kind)
            local = False
            # Phase 3 repair C-9: a stated exclusion reason must itself hold (checked
            # independently at the item's left end, where presence is largest and
            # latest starts smallest); a correct root may not carry a false reason.
            rows_x, caps_x = independent_rows(problem, ray(a, b, x), level)
            if kind == "DEMAND_EXCEEDS_CAPACITY":
                holds = any(q != inf and d[r] > c
                            for row in rows_x for _, e, q, p, d in row for r, c in enumerate(caps_x))
                if not holds:
                    raise ValueError("Stated DEMAND_EXCEEDS_CAPACITY reason does not hold")
                local = not _independent_thresholds(problem, a, b, level, x, y)
            elif kind in ("INFEASIBLE_WINDOW", "WINDOW_EMPTY"):
                if not any(q != inf and e > q for row in rows_x for _, e, q, p, d in row):
                    raise ValueError(f"Stated {kind} reason does not hold at the item's left end")
            if local:
                modes.append("DEMAND_ON_THRESHOLD_FREE_PIECE")
            elif y < t_star:
                if _feasible(problem, ray(a, b, y), level, floors):
                    raise ValueError(f"{kind} item: relaxation feasible at its right end")
                modes.append("RIGHT_END_MONOTONE")
            else:
                _left_neighbourhood(problem, a, b, level, t_star)
                modes.append("LEFT_NEIGHBOURHOOD_FULL_SCAN")
        cursor = y
    if cursor != t_star:
        raise ValueError("Coverage does not end at the claimed root")
    status = "GLOBAL_SCALAR_ROOT_VERIFIED" if not internal else "INTERNAL_SCALAR_RAY_ROOT_VERIFIED"
    if contract is not None and contract.mode in ("affine_charge", "lex"):
        points = [t_star] + _independent_thresholds(problem, a, b, level, t_star, inf)
        best = None
        for t in points:
            rows, _ = independent_rows(problem, ray(a, b, t), level)
            if not _budget_ok(g, rows):
                continue
            from .capacity_objective import expected_charge

            charge = expected_charge(g, [g.charge({i for i, *_ in row}) for row in rows])
            v = scalar_value(contract, g, t, charge)
            if best is None or v < best:
                best = v
        if best != cert["value"]:
            raise ValueError(f"Weighted optimum {cert['value']} differs from verifier {best}")
        status = "GLOBAL_SCALAR_OBJECTIVE_VERIFIED"
    elif contract is not None and cert.get("value") is not None and cert["value"] != t_star:
        raise ValueError("Robust objective must equal the root")
    return status, modes


def verify(problem, query_spec, cert, level=None):
    """Repaired independent verification; returns the verified status string."""
    return verify_detail(problem, query_spec, cert, level)[0]


def verify_internal_ray(problem, cert, level=None):
    """Separately typed proof object for subset rays used inside expected bounds."""
    return verify_detail(problem, None, cert, level, internal=True)[0]


# ----------------------------------------------------------- mutation tests
def mutations(cert):
    """Corrupted copies that a sound verifier must reject."""
    out = []
    t = cert["scalar"]
    out.append(("root_decreased", cert | {"scalar": t - Q(1, 7)}))
    out.append(("root_increased", cert | {"scalar": t + Q(1, 7)}))
    cov = cert["coverage"]
    if len(cov) > 1:
        out.append(("coverage_item_removed", cert | {"coverage": cov[:-1]}))
    if cert.get("value") is not None and not isinstance(cert["value"], tuple):
        out.append(("value_decreased", cert | {"value": cert["value"] - Q(1, 3)}))
    out.append(("level_changed", cert | {"level": "W0" if cert["level"] != "W0" else "W3"}))
    out.append(("offset_changed", cert | {"offset": tuple(x + 1 if x != inf else x for x in cert["offset"])}))
    for k, item in enumerate(cov):
        if item["kind"] == "PIECE":
            bad = dict(item)
            bad["until"] = item["until"] + 1
            out.append(("piece_extended", cert | {"coverage": cov[:k] + [bad] + cov[k + 1:]}))
            break
    return out
