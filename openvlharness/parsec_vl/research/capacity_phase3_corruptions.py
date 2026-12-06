"""Semantic adversarial corruption suite (task Sections 23 and 146).

Every corruption changes the MEANING of an artifact (and, where the artifact
carries a fingerprint, is re-hashed so a checksum alone cannot catch it) and
is submitted to the independent checker of its scope.  A corruption counts as
detected only if the checker rejects it; every genuine artifact must be
accepted (controls).
"""

import copy
from dataclasses import asdict, replace
from fractions import Fraction as Q
from itertools import product
from math import inf

from .gated_tail_budget_certificate import fingerprint


# ------------------------------------------------------- independent checks
def verify_master_claim(problem, floors, conflicts, implications, claim, *, objective="expected", limit=10**6):
    """Exhaustive (no pruning) recomputation of the joint master optimum.

    Charges are a SET per world: an identity forced by several implications is
    paid once.  Raises ValueError on any inconsistency.
    """
    from .capacity_joint_master import conflict_ok, premise
    from .progressive_model import fits

    g = problem.model
    m = len(g.worlds)
    p = g.mass()
    lam = g.penalty if objective == "expected" else 0
    if lam < 0 or any(x < 0 for x in p):
        raise ValueError("negative objective weights are unsupported")
    cand = []
    for w in range(m):
        xs = {(floors[w], False)}
        for c in conflicts:
            xs |= {(t, bool(c["strict"])) for v, t in zip(c["core"], c["theta"]) if v == w and t != inf}
        for i in implications:
            xs |= {(t, not i["strict"]) for v, t in zip(i["core"], i["theta"]) if v == w and t != inf}
        cand.append(sorted(x for x in xs if x >= (floors[w], False)))
    total = 1
    for c in cand:
        total *= len(c)
    if total > limit:
        raise ValueError("claim too large for exhaustive verification")
    best = None

    def value(T):
        z = [set(g.worlds[w].required) for w in range(m)]
        for i in implications:
            if premise(T, i):
                z[i["world"]].add(i["identity"])
        if not all(fits(g.charge(z[w]), g.budget) for w in range(m)):
            return None, None
        if objective == "robust":
            return max(t for t, _ in T), z
        v = sum(p[w] * T[w][0] for w in range(m))
        v += lam * sum(p[w] * sum(g.operations[o].costs[0] for o in z[w]) for w in range(m))
        return v, z

    for T in product(*cand):
        if all(conflict_ok(T, c) for c in conflicts):
            v, _ = value(T)
            if v is not None and (best is None or v < best):
                best = v
    if best is None:
        raise ValueError("master infeasible but an optimum was claimed")
    T = tuple(tuple(x) for x in claim["point"])
    if not all(conflict_ok(T, c) for c in conflicts):
        raise ValueError("claimed master point violates a conflict")
    v, z = value(T)
    if v != claim["value"]:
        raise ValueError(f"claimed master value {claim['value']} differs from the point's objective {v}")
    if claim.get("z") is not None and [set(x) for x in claim["z"]] != z:
        raise ValueError("claimed acquisition vector is not the least vector implied at the point")
    if v != best:
        raise ValueError(f"claimed master optimum {v} is not the exhaustive optimum {best}")
    return "EXPECTED_RELAXATION_OPTIMUM_VERIFIED"


def verify_group_claim(problem, claim, *, seconds=30):
    from .capacity_joint_master import gauss  # noqa: F401  (exact arithmetic helper kept for parity)
    from .capacity_joint_reference import restrict, search

    g = problem.model
    m = len(g.worlds)
    mass = g.mass()
    if g.penalty < 0:
        raise ValueError("negative acquisition weight is unsupported")
    vals = {}
    for C, L in claim["values"].items():
        r = search(restrict(problem, C), "expected", seconds=seconds)
        if r["status"] != "OPTIMAL":
            raise ValueError("group reference not exact")
        true = sum(mass[w] for w in C) * r["value"]
        if L != true:
            raise ValueError(f"group value for {C} uses the wrong probability mass or optimum")
        vals[C] = true
    for C, a in claim["weights"].items():
        if a < 0:
            raise ValueError("negative packing weight")
    for w in range(m):
        if sum(a for C, a in claim["weights"].items() if w in C) > 1:
            raise ValueError("packing constraint violated")
    singles = {w: vals[(w,)] for w in range(m)}
    bound = sum(singles.values()) + sum(a * (vals[C] - sum(singles[w] for w in C)) for C, a in claim["weights"].items())
    if bound != claim["bound"]:
        raise ValueError("aggregated group bound differs from the recomputation")
    return "EXPECTED_RELAXATION_LOWER_BOUND_VERIFIED"


def verify_bracket(problem, claim, level="W3"):
    from .capacity_windows import prepare, query

    p = problem.model.mass()
    if claim["upper"] - claim["value"] != claim["width"]:
        raise ValueError("bracket width differs from upper - lower")
    if claim["width"] < 0:
        raise ValueError("negative bracket width")
    pt = tuple(claim["upper_point"])
    if sum(pw * x for pw, x in zip(p, pt)) != claim["upper"]:
        raise ValueError("upper endpoint is not the value of its point")
    if query(prepare(problem), pt, level)["status"] != "RELAXATION_FEASIBLE":
        raise ValueError("upper point is not relaxation-feasible")
    return "CERTIFIED_RATIONAL_BRACKET"


# ------------------------------------------------------------ helpers
def _try(fn):
    try:
        return "ACCEPTED", fn()
    except (ValueError, KeyError, TypeError, AssertionError, IndexError) as e:
        return "REJECTED", f"{type(e).__name__}: {e}"


def _rehash(cert, problem):
    c = copy.deepcopy(cert)
    c["model"] = fingerprint(asdict(problem))
    return c


def _step(cert, pred):
    return next(i for i, s in enumerate(cert["steps"]) if pred(s))


def run_all():
    from . import capacity_conditioned_check as K
    from .capacity_conditioned import certificate, implications
    from .capacity_phase3_cases import release_order, three_op, witnesses

    rows = []

    def add(cls, artifact, fn, expect="REJECTED"):
        outcome, detail = _try(fn)
        rows.append({"class": cls, "artifact": artifact, "expected": expect, "outcome": outcome,
                     "detected": outcome == expect, "detail": str(detail)[:300]})

    W = {w["id"]: w["problem"] for w in witnesses()}
    p1 = three_op()
    imp = next(i for i in implications(p1, (3, 4), level="E", certify=True)["implications"]
               if (i["world"], i["identity"]) == (1, 2))
    cimp = imp["certificate"]
    p5 = W["W05-global-budget"]
    cconf = implications(p5, (3, 4), level="D", certify=True)["conflict"]["certificate"]
    p6 = W["W06-actor-budget"]
    c6 = implications(p6, (3, 4), level="D", certify=True)["conflict"]["certificate"]
    p7 = W["W07-multiple-observations"]
    csep = certificate(p7, (3, 3), "SEP", (0, 1), level="C")
    p12 = W["W12-simultaneous"]
    cforce = certificate(p12, (Q(5, 2), 2), "PRESENT", (1, 1), level="E")
    # controls
    for name, prob, c in (("implication", p1, cimp), ("budget-conflict", p5, cconf), ("actor-conflict", p6, c6),
                          ("separation", p7, csep), ("strict-force", p12, cforce)):
        add("CONTROL_GENUINE_ACCEPTED", name, lambda prob=prob, c=c: K.verify(prob, c), expect="ACCEPTED")
        add("CONTROL_WIRE_ROUNDTRIP", name,
            lambda prob=prob, c=c: K.verify(prob, __import__("json").loads(__import__("json").dumps(K.dump(c)))),
            expect="ACCEPTED")

    # ---- model / query binding
    add("WRONG_ORIGINAL_MODEL", "implication", lambda: K.verify(W["W04-resource-extra-acquisition"], cimp))
    bad = copy.deepcopy(cimp)
    bad["deadlines"] = (Q(4), bad["deadlines"][1])
    add("WRONG_EXTERNAL_QUERY", "implication", lambda: K.verify(p1, bad))
    pc = replace(p1, capacities=(3,))
    add("CHANGED_CAPACITY_REHASHED", "implication", lambda: K.verify(pc, _rehash(cimp, pc)))
    pd = replace(p1, demands=((1,), (1,), (1,)))
    add("CHANGED_DEMAND_REHASHED", "implication", lambda: K.verify(pd, _rehash(cimp, pd)))
    g = p1.model
    ws = list(g.worlds)
    ws[0] = replace(ws[0], durations=(Q(1), Q(3), Q(1)))
    pdur = replace(p1, model=replace(g, worlds=tuple(ws)))
    add("CHANGED_DURATION_REHASHED", "implication", lambda: K.verify(pdur, _rehash(cimp, pdur)))
    ws = list(g.worlds)
    ws[0] = replace(ws[0], required=frozenset({0, 1}))
    pman = replace(p1, model=replace(g, worlds=tuple(ws)))
    add("CHANGED_MANDATORY_SET_REHASHED", "implication", lambda: K.verify(pman, _rehash(cimp, pman)))
    # ---- separation semantics
    bad = copy.deepcopy(csep)
    k = _step(bad, lambda s: s["rule"] == "SEP_BASE")
    bad["steps"][k]["premises"] = bad["steps"][k]["premises"][:-1]
    add("MISSING_DISTINGUISHING_OBSERVATION", "separation", lambda: K.verify(p7, bad))
    bad = copy.deepcopy(cimp)
    k = _step(bad, lambda s: s["kind"] == "EARLIEST" and s["rule"] == "ORDER_EARLIEST")
    v = bad["steps"][k]["value"]
    bad["steps"][k]["value"] = [v.c + 1, v.k] if hasattr(v, "c") else [Q(v[0]) + 1, v[1]]
    add("INCORRECT_OBSERVATION_LAUNCH_BOUND", "implication", lambda: K.verify(p1, bad))
    bad = copy.deepcopy(cimp)
    k = _step(bad, lambda s: s["rule"] == "SEP_BASE")
    v = bad["steps"][k]["value"]
    bad["steps"][k]["value"] = [v.c + Q(1, 2), v.k]
    add("INCORRECT_SEPARATION_DATE", "implication", lambda: K.verify(p1, bad))
    bad = copy.deepcopy(cimp)
    k = _step(bad, lambda s: s["rule"] == "SEP_BASE")
    j = _step(bad, lambda s: s["kind"] == "EARLIEST" and s["key"][1] != 0)  # earliest of a non-distinguishing identity
    bad["steps"][k]["premises"] = (j,) if j < k else bad["steps"][k]["premises"]
    add("FALSE_COMMON_LAUNCH_ASSUMPTION", "implication", lambda: K.verify(p1, bad))
    bad = copy.deepcopy(cimp)
    k = _step(bad, lambda s: s["rule"] == "SEP_BASE")
    v = bad["steps"][k]["value"]
    bad["steps"][k]["value"] = [v.c + 1, v.k]  # max(p_A, p_B) = 2 instead of min = 1
    add("INCORRECT_SURVIVAL_SEMANTICS", "implication", lambda: K.verify(p1, bad))
    bad = copy.deepcopy(cimp)
    k = _step(bad, lambda s: s["rule"] == "SEP_BASE")
    bad["steps"][k]["strict"] = True
    add("WRONG_STRICT_INEQUALITY", "implication", lambda: K.verify(p1, bad))
    c_eq = copy.deepcopy(cforce)
    c_eq["deadlines"] = (Q(3), Q(2))  # at D_A = 3 the latest start equals the separation date
    k = _step(c_eq, lambda s: s["rule"] == "DEADLINE")
    c_eq["steps"][k]["value"] = [Q(2), Q(0)]
    add("EQUALITY_TREATED_AS_PRE_OBSERVATION", "strict-force", lambda: K.verify(p12, c_eq))
    # ---- order / presence / latest
    bad = copy.deepcopy(cimp)
    k = _step(bad, lambda s: s["rule"] == "ORDER")
    bad["steps"][k]["key"] = (0, bad["steps"][k]["key"][2], bad["steps"][k]["key"][1])
    add("INVALID_RESOURCE_ORDER", "implication", lambda: K.verify(p1, bad))
    bad = copy.deepcopy(cimp)
    k = _step(bad, lambda s: s["rule"] == "MANDATORY")
    bad["steps"][k]["key"] = (1, 2)  # K is not mandatory in world B
    add("MISSING_REQUIRED_PHYSICAL_IDENTITY", "implication", lambda: K.verify(p1, bad))
    bad = copy.deepcopy(cimp)
    bad["steps"][-1]["key"] = (0, 2)
    bad["target"] = {"kind": "PRESENT", "key": (0, 2)}
    add("INCORRECT_NEW_FORCED_ACQUISITION", "implication", lambda: K.verify(p1, bad))
    bad = copy.deepcopy(cimp)
    k = _step(bad, lambda s: s["kind"] == "LATEST")
    v = bad["steps"][k]["value"]
    bad["steps"][k]["value"] = [v.c - 1, v.k]
    add("INCORRECT_ORIGINAL_LATEST_START", "implication", lambda: K.verify(p1, bad))
    # ---- budgets / charges
    pb = replace(p6, model=replace(p6.model, budget=(5, 2)))
    add("MISSING_ACTOR_BUDGET_COORDINATE_REHASHED", "actor-conflict", lambda: K.verify(pb, _rehash(c6, pb)))
    bad = copy.deepcopy(cconf)
    k = _step(bad, lambda s: s["rule"] == "BUDGET")
    bad["steps"][k]["premises"] = tuple(p for p in bad["steps"][k]["premises"]
                                        if bad["steps"][p]["key"][1] != 2)  # drop the forced K
    add("CHARGE_WITHOUT_FORCED_PREMISE", "budget-conflict", lambda: K.verify(p5, bad))
    # ---- proof structure
    bad = copy.deepcopy(cimp)
    bad["steps"][3]["premises"] = (5,)
    add("CIRCULAR_PROOF_DEPENDENCY", "implication", lambda: K.verify(p1, bad))
    bad = copy.deepcopy(cimp)
    bad["core"] = []
    add("WRONG_CONDITIONING_WORLD_SUBSET", "implication", lambda: K.verify(p1, bad))
    bad = copy.deepcopy(cimp)
    bad["interval"] = (Q(3, 2), False)
    add("INCORRECT_CONFLICT_THRESHOLD", "implication", lambda: K.verify(p1, bad))
    bad = copy.deepcopy(cconf)
    k = _step(bad, lambda s: s["rule"] == "DEADLINE")
    dropped = bad["steps"][k]["deadline"]
    for s in bad["steps"]:
        if s.get("deadline") == dropped:
            s["deadline"] = None  # claim the conflict without that world's deadline
    bad["core"] = sorted({s["deadline"] for s in bad["steps"] if s.get("deadline") is not None})
    add("INVALID_CONFLICT_CORE_REDUCTION", "budget-conflict", lambda: K.verify(p5, bad))
    bad = copy.deepcopy(cimp)
    k = _step(bad, lambda s: s["rule"] == "ORDER_EARLIEST")
    v = bad["steps"][k]["value"]
    bad["steps"][k]["value"] = [v.c * 2, v.k]
    add("DOUBLE_COUNTED_DELAY", "implication", lambda: K.verify(p1, bad))

    # ---- master claims (exhaustive independent recomputation)
    from . import capacity_joint_master as jm
    from .capacity_bounds import lower_bounds
    from .capacity_expected import floors_of, hierarchy
    from .capacity_windows import prepare

    prep = prepare(p1)
    ph = lower_bounds(p1, cp_seconds=0)
    h = hierarchy(p1, {"objective": "expected"}, prep=prep, phase1=ph)
    fl = floors_of(prep, ph["floors"])
    conf = jm.phase2_conflicts(h, 2) + jm.x5_conflicts(h)
    imps = jm.normalized_implications(p1)
    loop = jm.cut_loop(p1, fl, conf, imps, oracle=lambda pr, so: jm.engine_cuts(pr, so, level="E", floors=fl))
    claim = {"value": loop["value"], "point": loop["point"], "z": loop["z"]}
    add("CONTROL_MASTER_ACCEPTED", "master", lambda: verify_master_claim(p1, fl, loop["conflicts"], loop["implications"],
                                                                        claim), expect="ACCEPTED")
    bad = dict(claim, value=claim["value"] + Q(1, 3))
    add("DUPLICATED_ACQUISITION_CHARGE", "master", lambda: verify_master_claim(p1, fl, loop["conflicts"],
                                                                              loop["implications"], bad))
    dup = loop["implications"] + [dict(i, source="DUPLICATE") for i in loop["implications"] if i["source"].startswith("ENGINE")]
    bad2 = dict(claim, value=claim["value"] + Q(2, 3))
    add("DOUBLE_COUNTED_EXPENDITURE", "master", lambda: verify_master_claim(p1, fl, loop["conflicts"], dup, bad2))
    bad3 = {"value": Q(20, 3), "point": ((Q(3), False), (Q(4), False)), "z": None}
    add("FALSE_EXACT_MASTER_OPTIMUM", "master", lambda: verify_master_claim(p1, fl, loop["conflicts"],
                                                                           loop["implications"], bad3))
    pneg = replace(p1, model=replace(p1.model, penalty=Q(-1)))
    add("UNSUPPORTED_NEGATIVE_OBJECTIVE_AGGREGATION", "master",
        lambda: verify_master_claim(pneg, fl, loop["conflicts"], loop["implications"], claim))
    # ---- scenario-group claims
    p23 = W["W23-group-improvement"]
    gb = jm.group_bound(p23, seconds=30)
    vals, _ = jm.group_values(p23, seconds=30)
    gclaim = {"values": vals, "weights": gb["weights"], "bound": gb["value"]}
    add("CONTROL_GROUP_ACCEPTED", "group", lambda: verify_group_claim(p23, gclaim), expect="ACCEPTED")
    raw = dict(vals)
    C0 = max(raw, key=len)
    from .capacity_joint_reference import restrict, search

    raw[C0] = search(restrict(p23, C0), "expected")["value"]  # unnormalized: mass(C) omitted
    add("WRONG_SCENARIO_GROUP_MASS", "group", lambda: verify_group_claim(p23, dict(gclaim, values=raw)))
    neg = dict(gclaim, weights={**gclaim["weights"], (0,): Q(-1, 2)})
    add("NEGATIVE_GROUP_WEIGHT", "group", lambda: verify_group_claim(p23, neg))
    # ---- X5 bracket
    h1 = hierarchy(p1, {"objective": "expected"}, prep=prep, phase1=ph)
    m1 = len(p1.model.worlds)
    upt = h1.get("X5_point") or (Q(3), Q(4))
    base = sum(pw * x for pw, x in zip(p1.model.mass(), upt))
    bclaim = {"value": base, "upper": base, "width": Q(0), "upper_point": upt}
    add("CONTROL_BRACKET_ACCEPTED", "bracket", lambda: verify_bracket(p1, bclaim), expect="ACCEPTED")
    add("INCORRECT_BRACKET_WIDTH", "bracket", lambda: verify_bracket(p1, dict(bclaim, width=Q(1, 2))))
    add("INFEASIBLE_BRACKET_UPPER_POINT", "bracket",
        lambda: verify_bracket(p1, {"value": Q(5), "upper": Q(5), "width": Q(0),
                                    "upper_point": tuple(Q(5) - Q(m1 - 1) for _ in range(m1))}))
    # ---- historical
    rows += historical_corruptions()
    # ---- original replay
    from .capacity_joint_reference import search as jsearch
    from .causal_capacity import verify_policy

    r = jsearch(p1, "expected")
    table = [list(x) for x in r["starts"]]
    add("CONTROL_REPLAY_ACCEPTED", "replay", lambda: verify_policy(p1, tuple(map(tuple, table)), mode="expected")["value"],
        expect="ACCEPTED")
    bad = copy.deepcopy(table)
    bad[0][2] = bad[0][1]  # K starts with its parent J: precedence violated
    add("INVALID_ORIGINAL_REPLAY", "replay", lambda: verify_policy(p1, tuple(map(tuple, bad)), mode="expected"))
    bad = copy.deepcopy(table)
    bad[1][1] = bad[0][1] - 1 if bad[0][1] >= 1 else bad[1][1]  # anticipative divergence before distinction
    bad[1][1] = max(bad[1][1], 0)
    add("ANTICIPATIVE_REPLAY", "replay", lambda: verify_policy(p1, tuple(map(tuple, bad)), mode="expected"))
    # ---- scalar (Section 23)
    rows += scalar_corruptions()
    return rows


def historical_corruptions():
    from pathlib import Path

    from .capacity_history import tasks, verify_record
    from .progressive_study import read

    out = []
    root = Path(__file__).resolve().parents[3]
    rows = read(root / "outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3/historical-reconciliation/results.json")["rows"]
    inst = {t[0]["id"]: t[1] for t in tasks({})}
    r = next(x for x in rows if x["id"] == "pub-heldout-010")

    def add(cls, rec, expect="REJECTED"):
        try:
            status = verify_record(rec, inst[rec["id"]])
            outcome = "ACCEPTED"
        except (ValueError, KeyError, AssertionError) as e:
            status, outcome = f"{type(e).__name__}: {e}", "REJECTED"
        out.append({"class": cls, "artifact": "historical:" + rec["id"], "expected": expect, "outcome": outcome,
                    "detected": outcome == expect, "detail": str(status)[:300]})

    add("CONTROL_HISTORICAL_ACCEPTED", dict(r), expect="ACCEPTED")
    f = dict(r)
    f["verified_lower_after_reconciliation"] = f["verified_policy_upper_bound"]
    f["stored_interval_exact"] = True
    f["stored_interval_width"] = 0
    add("FALSE_EXACT_PHYSICAL_INTERVAL", f)
    k = next(x for x in rows if x.get("known_optimal_value") not in (None, ""))
    f = dict(k)
    f["known_optimal_value"] = str(Q(k["known_optimal_value"]) + 1)
    add("WRONG_HISTORICAL_KNOWN_OPTIMUM", f)
    return out


def scalar_corruptions():
    from pathlib import Path

    from .capacity_bounds import read_problem
    from .capacity_objective import validate
    from .capacity_parametric import solve
    from .capacity_scalar_certificate import bindings, issue, verify
    from .capacity_windows import prepare
    from .progressive_study import read

    root = Path(__file__).resolve().parents[3]
    rows = read(root / "outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3/populations/parametric.json")
    out = []

    def add(cls, art, prob, q, cert, expect="REJECTED"):
        try:
            res = verify(prob, q, cert, "W3")
            outcome = "ACCEPTED"
        except (ValueError, KeyError, TypeError, AssertionError, IndexError) as e:
            res, outcome = f"{type(e).__name__}: {e}", "REJECTED"
        out.append({"class": cls, "artifact": art, "expected": expect, "outcome": outcome,
                    "detected": outcome == expect, "detail": str(res)[:300]})

    picked = 0
    for row in rows:
        if picked >= 4 and row["id"] != "param-063":
            continue
        prob = read_problem(row["problem"])
        q = {k: tuple(Q(i) for i in v) if k in ("offset", "slope") else v for k, v in row["query"].items()}
        o = validate(q, prob.model)
        prep = prepare(prob)
        s = solve(prep, o, "W3")
        if s["status"] != "SCALAR_RELAXATION_OPTIMUM" or len(s.get("trace", ())) < 3:
            continue
        picked += 1
        c = issue(prep, s, o, "W3")
        art = f"scalar:{row['id']}"
        cov = c["coverage"]
        t = c["scalar"]
        add("CONTROL_SCALAR_ACCEPTED", art, prob, q, c, expect="ACCEPTED")
        if row["id"] == "param-063":
            y = Q(13, 3)
            add("PREVIOUS_FALSE_SCALAR_ROOT_param063", art, prob, q,
                c | {"scalar": y, "value": y,
                     "coverage": cov[:-1] + [{"kind": "INFEASIBLE_WINDOW", "from": Q(4), "until": y}]})
        last = cov[-1]
        ext = dict(last, until=t + 1)
        add("VALID_LEFT_ENDPOINT_INVALID_EXTENSION", art, prob, q, c | {"scalar": t + 1, "coverage": cov[:-1] + [ext]})
        eps = Q(1, 10**6)
        nb = [dict(x) for x in cov]
        nb[-1]["from"] = nb[-1]["from"] + eps
        add("ZERO_CROSSING_NEAR_REGION_BOUNDARY", art, prob, q, c | {"coverage": nb})
        add("THRESHOLD_AT_EXCLUDED_RIGHT_ENDPOINT", art, prob, q,
            c | {"coverage": cov[:-1] + [dict(last, kind="MONOTONE_EXCLUSION", until=t)]})
        if len(cov) >= 3:
            add("MISSING_ENVELOPE_TRANSITION", art, prob, q, c | {"coverage": cov[:1] + cov[2:]})
        ov = [dict(x) for x in cov]
        ov[-1]["from"] = ov[-2]["from"]
        add("OVERLAPPING_COVERAGE", art, prob, q, c | {"coverage": ov})
        gap = [dict(x) for x in cov]
        gap[-1]["from"] = gap[-1]["from"] + (gap[-1]["until"] - gap[-1]["from"]) / 2
        add("UNCOVERED_SCALAR_INTERVAL", art, prob, q, c | {"coverage": gap})
        wrong = [dict(x) for x in cov]
        wrong[-1]["kind"] = "FLOOR"
        add("INCORRECT_INFEASIBILITY_REASON", art, prob, q, c | {"coverage": wrong})
        mid = [dict(x) for x in cov]
        mid[-1]["until"] = t + 2
        add("FEASIBLE_MIDPOINT_INFEASIBLE_ENDPOINTS", art, prob, q, c | {"scalar": t + 2, "coverage": mid})
        bogus = [dict(x) for x in cov]
        bogus[-1]["kind"] = "DEMAND_EXCEEDS_CAPACITY"
        add("CORRECT_ROOT_FALSE_EXCLUSION_PROOF", art, prob, q, c | {"coverage": bogus})
        reh = c | {"scalar": t + Q(1, 3), "coverage": cov[:-1] + [dict(last, until=t + Q(1, 3))]}
        reh["bindings"] = bindings(prob, o, "W3", c["offset"], c["slope"])
        add("FALSE_ROOT_REHASHED_METADATA", art, prob, q, reh)
        add("NON_SCALAR_QUERY_SCOPE", art, prob, {"objective": "expected"}, c)
    return out
