"""Additional Phase 3 study: stages, frozen populations and per-case jobs.

Stages run through capacity_runner.stage (identity-bound resumable
checkpoints; a failing case becomes an ERROR row, never a silent drop).
Populations and the method/criterion are frozen by `freeze` (writes
preregistration.json) before any evaluation stage executes.
"""

import json
from dataclasses import asdict, replace
from fractions import Fraction as Q
from hashlib import sha256
from math import inf
from pathlib import Path
from time import perf_counter

from .capacity_bounds import lower_bounds, read_problem
from .capacity_phase2_study import environment, jsonable, timed
from .capacity_phase3_cases import (GAPS_RESIDUAL, GAPS_ROBUST, GAPS_SUBSTANTIVE, PHASE2_RUN, PROTOCOL, digest,
                                    freeze as freeze_ids, populations)
from .capacity_phase3_method import LEVELS, METHOD, expected_bounds, mechanism, supported
from .capacity_runner import stage
from .progressive_study import read, write

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
P2 = ROOT / PHASE2_RUN
STAGES = ("repair_scalar", "repair_flexible", "repair_fresh", "repair_history", "witness", "lambda",
          "gaps", "flexible", "tiny", "development", "interaction", "broad", "historical", "psplib",
          "symbolic", "scaling", "corruption")
CONFIRMATORY = ("tiny", "interaction", "broad")
PHASE3_SOURCES = (
    "capacity_conditioned.py", "capacity_conditioned_check.py", "capacity_joint_master.py",
    "capacity_joint_reference.py", "capacity_phase3_method.py", "capacity_phase3_cases.py",
    "capacity_phase3_study.py", "capacity_phase3_symbolic.py", "capacity_phase3_corruptions.py",
    "capacity_scalar_certificate.py", "capacity_flexible.py", "capacity_expected.py", "capacity_history.py",
    "capacity_reference.py", "capacity_windows.py", "capacity_parametric.py", "capacity_bounds.py",
    "capacity_energy.py", "causal_capacity.py", "normalform_model.py",
)


def source_identity():
    return {n: sha256((HERE / n).read_bytes()).hexdigest() for n in PHASE3_SOURCES if (HERE / n).exists()}


def F(x):
    return None if x is None else (x if isinstance(x, (Q, int)) or x == inf else Q(x))


# ----------------------------------------------------------- reference helpers
def ref(problem, mode, p, **kw):
    from .capacity_joint_reference import search

    return search(problem, mode, seconds=p["reference_seconds"], max_states=p["reference_states"], **kw)


def timed_semantics(problem):
    """Engine statements are claimed for every TIMED original policy (LOCAL policies are a subset)."""
    return replace(problem, dispatch="TIMED")


def validate_cut(problem, cut, p):
    """Independent semantic check of one engine statement with the exact original reference."""
    m = len(problem.model.worlds)
    pt = timed_semantics(problem)
    D = tuple(inf for _ in range(m))
    th = dict(zip(cut["core"], cut["theta"]))
    refv = tuple(th.get(w, inf) for w in range(m))
    if "world" in cut:  # implication
        forbid = ((cut["world"], cut["identity"]),)
        if not cut["core"]:
            r = ref(pt, "feasible", p, deadlines=D, forbid=forbid)
            return {"SAT": "INVALID", "INFEASIBLE_PROVEN": "CONFIRMED"}.get(r["status"], "LIMIT")
        r = ref(pt, "slack", p, deadlines=refv, forbid=forbid)
        if r["status"] == "INFEASIBLE_PROVEN":
            return "CONFIRMED"
        if r["status"] != "OPTIMAL":
            return "LIMIT"
        s = r["value"]
        ok = s >= 0 if cut["strict"] else s > 0
        return "CONFIRMED" if ok else "INVALID"
    r = ref(pt, "slack", p, deadlines=refv)
    if r["status"] == "INFEASIBLE_PROVEN":
        return "CONFIRMED"
    if r["status"] != "OPTIMAL":
        return "LIMIT"
    s = r["value"]
    ok = s > 0 if cut["strict"] else s >= 0
    return "CONFIRMED" if ok else "INVALID"


# ------------------------------------------------------------ model evaluation
def hierarchy_of(problem, p, prep=None):
    from .capacity_expected import hierarchy
    from .capacity_windows import prepare

    prep = prep or prepare(problem)
    ph = lower_bounds(problem, mode="expected", cp_seconds=p["cp_seconds"])
    h = {}
    if ph.get("status") == "LOWER_BOUND_VERIFIED":
        h = hierarchy(problem, {"objective": "expected"}, prep=prep, phase1=ph, seconds=p["expected_seconds"])
    return prep, ph, h


def evaluate(problem, p, *, exact=True, robust=True, validate=True, diagnose=False, ident=None, fast=False):
    """Arms B0-B11 + mechanism metrics + semantic validation for one model."""
    from . import capacity_joint_master as jm

    g = problem.model
    m = len(g.worlds)
    began = perf_counter()
    out = {"id": ident or g.identity, "worlds": m, "operations": len(g.operations), "dispatch": problem.dispatch,
           "resources": len(problem.capacities), "budget": g.budget is not None,
           "budget_coordinates": 0 if g.budget is None else len(g.budget), "penalty": g.penalty,
           "dedicated": problem.dedicated()}
    ok, why = supported(problem)
    out["phase3_supported"] = ok
    if not ok:
        return out | {"status": "UNSUPPORTED", "reason": why}
    from .capacity_expected import CELL_LOG

    CELL_LOG.clear()
    prep, ph, h = hierarchy_of(problem, p)
    out["c10_inner_budget"], out["c10_stale_skip_cells"] = len(CELL_LOG), CELL_LOG.count("INNER_BUDGET_AFTER_INFEASIBLE")
    out["hierarchy_seconds"] = h.get("seconds")
    for k in ("X0", "X1", "X2", "X3", "X4", "X5", "X6", "X5_status", "X6_status", "X6_exact", "X5_upper",
              "X5_bracket_width", "robust_root"):
        out[k] = h.get(k)
    if not h:
        return out | {"status": "PHASE1_UNSUPPORTED", "phase1_status": ph.get("status")}
    jm.CERT_LOG.update(verified=0, rejected=0, reasons={})
    kw = dict(pair=False, levels=("A", "B", "D", "E")) if fast else {}
    eb, out["phase3_seconds"] = timed(expected_bounds, problem, prep=prep, phase1=ph, hier=h, **kw)
    out.update({k: v for k, v in eb.items() if not k.endswith("_point")})
    out["LE_point"] = eb.get("LE_point")
    out["certificate_rejection_reasons"] = dict(jm.CERT_LOG["reasons"])
    if robust:
        hr = dict(h)
        rb, out["phase3_robust_seconds"] = timed(expected_bounds, problem, prep=prep, phase1=ph, hier=hr,
                                                 objective="robust", pair=False, groups=False, levels=("A", "E"))
        out["robust_LA"], out["robust_LE"] = rb.get("LA"), rb.get("LE")
        out["robust_X11"] = max(x for x in (rb.get("LE"), h.get("robust_root")) if x is not None) \
            if (rb.get("LE") is not None or h.get("robust_root") is not None) else None
    # mechanism metrics at the X5 point and at the level-E master point
    pts = {}
    if h.get("X5_point") is not None:
        pts["X5"] = tuple(h["X5_point"])
    if eb.get("LE_point"):
        pts["LE"] = tuple(x for x, _ in eb["LE_point"])
    for name, D in pts.items():
        try:
            out[f"mechanism_{name}"] = mechanism(problem, D)
        except ValueError as e:
            out[f"mechanism_{name}"] = {"error": str(e)}
    # semantic validation of every engine cut produced by the level-D/E loops
    if validate and exact:
        tally = {"CONFIRMED": 0, "INVALID": 0, "LIMIT": 0}
        floors, conf, imps = None, None, None
        from .capacity_phase3_method import master_inputs, oracle

        floors, conf, imps = master_inputs(problem, prep, ph, h)
        seen = []
        for lv in ("D", "E"):
            r = jm.cut_loop(problem, floors, conf, imps, oracle=oracle(lv, floors), max_iter=METHOD["cut_iterations"],
                            seconds=METHOD["cut_seconds"], node_limit=METHOD["master_node_limit"])
            for c in r["conflicts"] + r["implications"]:
                if c["source"].startswith("ENGINE") and c not in seen:
                    seen.append(c)
        bad = []
        for c in seen[:40]:
            v = validate_cut(problem, c, p)
            tally[v] += 1
            if v == "INVALID":
                bad.append(jsonable({k: c[k] for k in c if k != "rules"}))
        out["cut_validation"] = tally
        out["cut_validation_invalid"] = bad
        out["cuts_validated"] = min(len(seen), 40)
        out["cuts_generated"] = len(seen)
    # exact original references (B11)
    if exact:
        e = ref(problem, "expected", p)
        out["expected_reference"] = e["status"]
        out["expected_optimum"] = e.get("value")
        out["expected_reference_seconds"] = e.get("seconds")
        out["expected_reference_actions"] = e.get("actions")
        if e["status"] == "OPTIMAL":
            mass = g.mass()
            out["optimum_ET"] = sum(pw * t for pw, t in zip(mass, e["completion"]))
            out["optimum_Ec"] = sum(pw * g.charge(P)[0] for pw, P in zip(mass, e["paid"]))
        if robust:
            r = ref(problem, "robust", p)
            out["robust_reference"] = r["status"]
            out["robust_optimum"] = r.get("value")
    gap_metrics(out)
    if diagnose:
        out.update(diagnosis(problem, p, h, eb, out))
    violations = []
    O = F(out.get("expected_optimum"))
    for k in ("X6", "M0", "LA", "LB", "LC", "LD", "LE", "X7", "X10", "B4", "X11"):
        v = F(out.get(k))
        if O is not None and v is not None and v > O:
            violations.append(k)
    RO = F(out.get("robust_optimum"))
    for k in ("robust_LA", "robust_LE", "robust_X11"):
        v = F(out.get(k))
        if RO is not None and v is not None and v > RO:
            violations.append(k)
    if out.get("certificates_rejected"):
        violations.append("engine_certificate_rejected")
    if out.get("cut_validation", {}).get("INVALID"):
        violations.append("engine_cut_semantically_invalid")
    out["violations"] = violations
    out["status"] = "EVALUATED"
    out["seconds"] = perf_counter() - began
    return out


def gap_metrics(out):
    O, x6, x11 = F(out.get("expected_optimum")), F(out.get("X6")), F(out.get("X11"))
    if O is None or x6 is None or x11 is None:
        return
    g_old, g_new = O - x6, O - x11
    out["gap_old"], out["gap_new"] = g_old, g_new
    out["gap_class"] = ("NO_OLD_GAP" if g_old == 0 else "CLOSED" if g_new == 0 else
                        "MATERIAL" if (g_old - g_new) / g_old >= Q(PROTOCOL["material_reduction"]) else
                        "REDUCED" if g_new < g_old else "UNCHANGED")
    out["gap_reduction"] = None if g_old == 0 else (g_old - g_new) / g_old
    first = None
    for k in ("LA", "LB", "LC", "X7", "LD", "LE", "X10"):
        v = F(out.get(k))
        if v is not None and v > x6:
            first = k
            break
    out["first_improving_arm"] = first
    out["improves_X6"] = x11 > x6
    for k in ("LB", "B4", "X10"):
        v = F(out.get(k))
        if v is not None:
            out[f"X11_beats_{k}"] = x11 > v


def diagnosis(problem, p, h, eb, out):
    """Population C: fixed-deadline least charge, feasibility, decomposition (Sections 46-48)."""
    from .capacity_conditioned import Engine
    from .capacity_phase3_method import master_inputs

    g = problem.model
    mass = g.mass()
    d = {}
    D = h.get("X5_point")
    if D is None:
        return {"diagnosis": "NO_X5_POINT"}
    D = tuple(D)
    d["diag_D"] = D
    pt = problem
    f = ref(pt, "feasible", p, deadlines=D)
    d["diag_original_feasible_at_X5"] = f["status"]
    mc = ref(pt, "min_charge", p, deadlines=D)
    d["diag_original_least_charge"] = mc.get("value") if mc["status"] == "OPTIMAL" else mc["status"]
    for lv in ("A", "E"):
        e = Engine(problem, D, level=lv).run()
        s = e.summary()
        d[f"diag_charge_level_{lv}"] = None if s["status"] == "INFEASIBLE" else \
            sum(pw * g.charge(P)[0] for pw, P in zip(mass, s["present"]))
        d[f"diag_status_level_{lv}"] = s["status"]
        d[f"diag_rule_level_{lv}"] = s["infeasible_rule"]
    if problem.dispatch != "TIMED":
        ft = ref(timed_semantics(problem), "feasible", p, deadlines=D)
        d["diag_timed_feasible_at_X5"] = ft["status"]
    # decomposition: relaxation point vs optimal policy
    d["diag_relax_ET"] = sum(pw * t for pw, t in zip(mass, D))
    O = F(out.get("expected_optimum"))
    if O is not None:
        d["diag_opt_ET"], d["diag_opt_Ec"] = out.get("optimum_ET"), out.get("optimum_Ec")
    cls = []
    if f["status"] == "INFEASIBLE_PROVEN":
        cls.append("DEADLINE_INFEASIBLE_AT_RELAXED_POINT")
        if problem.dispatch != "TIMED" and d.get("diag_timed_feasible_at_X5") == "SAT":
            cls.append("LOCAL_EVENT_RESTRICTION")
    elif f["status"] == "SAT":
        lc = d["diag_original_least_charge"]
        if isinstance(lc, Q) or isinstance(lc, int):
            if d.get("diag_charge_level_A") is not None and lc > d["diag_charge_level_A"]:
                cls.append("ACQUISITION_UNDERESTIMATE_AT_RELAXED_POINT")
                if d.get("diag_charge_level_E") is not None and d["diag_charge_level_E"] > d["diag_charge_level_A"]:
                    cls.append("CONDITIONED_FORCING_RECOVERS_PART")
            else:
                cls.append("POINT_ACHIEVABLE_TRADEOFF_ELSEWHERE")
    d["diag_classes"] = cls
    return d


# ------------------------------------------------------------------- jobs
def witness_job(task):
    row, p = task
    from .capacity_conditioned import implications, run as erun
    from .capacity_flexible import optimum as flex_opt

    problem = read_problem(row["problem"])
    out = evaluate(problem, p, ident=row["id"])
    out["description"] = row["description"]
    res = []
    O = {"expected": F(out.get("expected_optimum")), "robust": F(out.get("robust_optimum"))}
    for chk in row["checks"]:
        chk = tuple(chk)
        kind = chk[0]
        try:
            if kind == "optimum":
                got, want = O[chk[1]], chk[2]
                okv = got == want
            elif kind == "bound":
                got = F(out.get(chk[1]))
                rhs = chk[3]
                want = O["expected"] if rhs == "opt" else F(out.get(rhs)) if isinstance(rhs, str) else rhs
                okv = got is not None and want is not None and {"==": got == want, "<": got < want,
                                                                ">": got > want}[chk[2]]
            elif kind in ("engine", "engine_present"):
                D = tuple(inf if x == inf else Q(x) for x in chk[1])
                e = erun(problem, D, chk[2])
                s = e.summary()
                if kind == "engine_present":
                    got = chk[4] in s["present"][chk[3]]
                    want = chk[5]
                    okv = got == want
                else:
                    field = chk[3]
                    if field in ("sep", "sep0"):
                        got = s[field].get((0, 1), (None,))[0]
                    elif field in ("orders", "status"):
                        got = s[field] if field != "status" else s["status"]
                    elif field == "rule":
                        got = s["infeasible_rule"]
                    else:
                        got = mechanism(problem, D)[chk[2]][field]
                    want = chk[5]
                    okv = {"==": got == want, ">=": got is not None and got >= want}[chk[4]]
            elif kind in ("implication", "no_implication"):
                D = tuple(Q(x) for x in chk[1])
                im = implications(problem, D, level=chk[2], certify=True)
                hit = [i for i in im["implications"] if i["world"] == chk[3] and i["identity"] == chk[4]]
                if kind == "no_implication":
                    got, want = len(hit), 0
                    okv = not hit
                else:
                    got = (hit[0]["shift"], hit[0]["closed"]) if hit else None
                    want = (chk[5], chk[6])
                    okv = got == want
                    if hit:
                        from .capacity_conditioned_check import verify

                        verify(problem, hit[0]["certificate"])
            elif kind == "reference_required_only":
                r = flex_opt(problem, {"objective": chk[1]}, actions="required")
                got, want = r.get("value"), chk[2]
                okv = got == want
            elif kind in ("frontier_affine", "frontier_lex"):
                from .capacity_joint_reference import frontier_objectives

                r = frontier_objectives(problem, f1="robust", seconds=p["reference_seconds"])
                got = r.get("affine_charge") if kind == "frontier_affine" else r.get("lex")
                want = chk[2]
                okv = got is not None and got <= want
            elif kind == "flexible_affine_unsupported":
                r = flex_opt(problem, {"objective": "affine_charge"})
                got, want = r["status"], "UNSUPPORTED"
                okv = got == want
            else:
                raise ValueError(kind)
            res.append({"check": jsonable(list(chk)), "got": jsonable(got), "want": jsonable(want),
                        "status": "PASS" if okv else "MISMATCH"})
        except Exception as ex:  # noqa: BLE001
            res.append({"check": jsonable(list(chk)), "status": "ERROR", "error": f"{type(ex).__name__}: {ex}"})
    out["checks"] = res
    out["checks_passed"] = sum(r["status"] == "PASS" for r in res)
    out["checks_total"] = len(res)
    return [out]


def lambda_job(task):
    """Expenditure-weight sensitivity of the three-operation witness (Section 90)."""
    lam, p = task
    from .capacity_joint_reference import frontier_objectives
    from .capacity_phase3_cases import three_op

    problem = three_op(f"W01-lambda-{lam}", penalty=Q(lam))
    out = evaluate(problem, p, validate=False, robust=False, ident=f"lambda-{lam}")
    fr = frontier_objectives(problem, f1="expected", seconds=p["reference_seconds"])
    out["lambda"] = Q(lam)
    out["frontier"] = fr.get("frontier")
    early, wait = Q(11, 3) + 3 * Q(lam), 4 + Q(7, 3) * Q(lam)
    out["analytic_early"], out["analytic_wait"] = early, wait
    out["analytic_optimum"] = min(early, wait)
    out["analytic_transition"] = Q(1, 2)
    out["analytic_agrees"] = F(out.get("expected_optimum")) == min(early, wait)
    return [out]


def model_job(task):
    row, p, opts = task
    problem = read_problem(row["problem"])
    out = evaluate(problem, p, ident=row["id"], **opts)
    out["origin"] = row.get("origin")
    out["family"] = row.get("family")
    return [out]


def gaps_job(task):
    row, p, retained = task
    problem = read_problem(row["problem"])
    out = evaluate(problem, p, ident=row["id"], diagnose=True)
    out["gap_group"] = ("substantive" if row["id"] in GAPS_SUBSTANTIVE else "") + \
        (" residual" if row["id"] in GAPS_RESIDUAL else "") + (" robust" if row["id"] in GAPS_ROBUST else "")
    out["retained"] = {k: retained.get(k) for k in ("X6", "X5_status", "expected_optimum", "robust_optimum",
                                                     "robust_W3", "robust_phase1_combined")}
    ro = F(retained.get("robust_optimum"))
    rl = [F(retained.get("robust_W3")), F(retained.get("robust_phase1_combined"))]
    rl = max(x for x in rl if x is not None) if any(x is not None for x in rl) else None
    out["robust_gap_old"] = None if ro is None or rl is None else ro - rl
    rx = F(out.get("robust_X11"))
    out["robust_gap_new"] = None if ro is None or rx is None or rl is None else ro - max(rl, rx)
    return [out]


# ------------------------------------------------------------ repair stages
def repair_scalar_job(row):
    from .capacity_objective import validate as ovalidate
    from .capacity_parametric import solve
    from .capacity_scalar_certificate import issue, mutations, verify, verify_detail
    from .capacity_windows import prepare

    problem = read_problem(row["problem"])
    q = {k: tuple(Q(i) for i in v) if k in ("offset", "slope") else v for k, v in row["query"].items()}
    o = ovalidate(q, problem.model)
    prep = prepare(problem)
    s = solve(prep, o, "W3")
    out = {"id": row["id"], "mode": o.mode, "scalar": s.get("scalar"), "solver_status": s["status"]}
    if s["status"] != "SCALAR_RELAXATION_OPTIMUM":
        return [out | {"certificate": "NOT_ISSUED"}]
    cert, out["issue_seconds"] = timed(issue, prep, s, o, "W3")
    try:
        (status, modes), out["verify_seconds"] = timed(verify_detail, problem, q, cert, "W3")
        out["certificate"], out["modes"] = status, sorted(set(modes))
        out["full_scan_fallback"] = "LEFT_NEIGHBOURHOOD_FULL_SCAN" in modes
    except ValueError as e:
        out["certificate"] = f"REJECTED {e}"
    muts = mutations(cert)
    rejected = 0
    for _, bad in muts:
        try:
            verify(problem, q, bad, "W3")
        except (ValueError, KeyError, TypeError, AssertionError):
            rejected += 1
    out["mutations"], out["mutations_rejected"] = len(muts), rejected
    try:
        verify(problem, {"objective": "expected"}, cert, "W3")
        out["expected_query_rejected"] = False
    except ValueError:
        out["expected_query_rejected"] = True
    if row["id"] == "param-063":
        y = Q(13, 3)
        bad = cert | {"scalar": y, "value": y,
                      "coverage": cert["coverage"][:-1] + [{"kind": "INFEASIBLE_WINDOW", "from": Q(4), "until": y}]}
        try:
            verify(problem, q, bad, "W3")
            out["forged_param063"] = "ACCEPTED"
        except ValueError as e:
            out["forged_param063"] = f"REJECTED {e}"
    return [out]


def repair_flexible_job(task):
    row, p, retained = task
    from .capacity_flexible import optimum
    from .capacity_joint_reference import frontier_objectives, search

    problem = read_problem(row["problem"])
    out = {"id": row["id"], "dispatch": problem.dispatch, "worlds": len(problem.model.worlds)}
    for mode in ("robust", "expected"):
        r = optimum(problem, {"objective": mode}, seconds=60)
        out[f"{mode}_repaired"] = r.get("value")
        out[f"{mode}_repaired_actions"] = r.get("actions")
        out[f"{mode}_retained"] = retained.get(f"{mode}_optimum")
        out[f"{mode}_changed"] = F(r.get("value")) != F(retained.get(f"{mode}_optimum"))
        j = search(problem, mode, seconds=60)
        out[f"{mode}_joint_reference"] = j.get("value")
        out[f"{mode}_joint_agrees"] = j.get("value") == r.get("value")
        if problem.dispatch == "LOCAL_COMPLETION_EVENT":
            rq = optimum(problem, {"objective": mode}, seconds=60, actions="required")
            out[f"{mode}_required_only"] = rq.get("value")
    fr = frontier_objectives(problem, f1="robust", seconds=60)
    out["affine_frontier"], out["lex_frontier"] = fr.get("affine_charge"), fr.get("lex")
    out["flexible_affine_status"] = optimum(problem, {"objective": "affine_charge"})["status"]
    return [out]


def repair_fresh_job(task):
    row, p, retained = task
    from .capacity_expected import CELL_LOG, LIFT_LOG

    problem = read_problem(row["problem"])
    LIFT_LOG.clear()
    CELL_LOG.clear()
    prep, ph, h = hierarchy_of(problem, {**p, "expected_seconds": 20})
    out = {"id": row["id"]}
    for k in ("X5", "X6", "X5_status", "X6_status", "X6_exact", "X5_upper", "X5_bracket_width"):
        out[k] = h.get(k)
    out["retained_X5_status"] = retained.get("X5_status")
    out["retained_X6"] = retained.get("X6")
    out["retained_X5"] = retained.get("X5")
    out["X6_changed"] = F(h.get("X6")) != F(retained.get("X6"))
    out["lift_infinity_repairs"] = len(LIFT_LOG)
    out["c10_inner_budget"] = len(CELL_LOG)
    out["c10_stale_skip_cells"] = CELL_LOG.count("INNER_BUDGET_AFTER_INFEASIBLE")
    return [out]


def repair_history_job(task):
    from .capacity_history import tasks, verify_record

    rows = read(P2 / "historical-reconciliation/results.json")["rows"]
    inst = {t[0]["id"]: t[1] for t in tasks({})}
    out = []
    for r in rows:
        try:
            status = verify_record(dict(r), inst[r["id"]])
        except (ValueError, KeyError, AssertionError) as e:
            status = f"REJECTED {e}"
        out.append({"id": r["id"], "verification": status, "population": r.get("population")})
    r = next(x for x in rows if x["id"] == "pub-heldout-010")
    forged = dict(r)
    forged["verified_lower_after_reconciliation"] = forged["verified_policy_upper_bound"]
    forged["stored_interval_exact"] = True
    forged["stored_interval_width"] = 0
    try:
        st = verify_record(forged, inst[r["id"]])
    except (ValueError, KeyError, AssertionError) as e:
        st = f"REJECTED {e}"
    out.append({"id": "FORGED-pub-heldout-010", "verification": st})
    out.append({"id": "COUNTS", **history_counts(rows)})
    return out


def history_counts(rows):
    def fr(x):
        return None if x in (None, "inf") else Q(x)

    exact_before = sum(1 for r in rows if r.get("previous_exact") or r.get("exact_before"))
    pos = [r for r in rows if fr(r.get("verified_lower_after_reconciliation") or r.get("verified_lower_bound")) is not None
           and fr(r.get("verified_policy_upper_bound")) is not None
           and fr(r.get("verified_lower_after_reconciliation") or r.get("verified_lower_bound"))
           < fr(r.get("verified_policy_upper_bound"))]
    known = [r for r in rows if r.get("known_optimal_value") not in (None, "")]
    return {"records": len(rows), "positive_width_intervals": len(pos),
            "records_with_known_value": len(known), "records_without_known_value": len(rows) - len(known),
            "positive_width_ids": [r["id"] for r in pos], "exact_before_field_count": exact_before}


# --------------------------------------------------------- populations H, I
def historical_job(task):
    record, inst, p = task
    from .capacity_bounds import original_resources
    from .normalform_historical import recognize

    out = {"id": record["id"], "population": record.get("population"),
           "known": record.get("known_optimal_value"),
           "lower": record.get("verified_lower_after_reconciliation") or record.get("verified_lower_bound"),
           "upper": record.get("verified_policy_upper_bound")}
    g, conditions, reasons, _ = recognize(inst)
    if not all(conditions.values()):
        return [out | {"status": "UNSUPPORTED", "reasons": reasons}]
    problem = original_resources(g)
    ev = evaluate(problem, p, exact=False, robust=False, validate=False, ident=record["id"], fast=True)
    for k in ("X6", "LA", "LB", "LD", "LE", "X7", "X10", "B4", "X11", "phase3_supported", "certificates_rejected",
              "LE_engine_conflicts", "LE_engine_implications", "status", "seconds", "mechanism_X5"):
        out[k] = ev.get(k)
    lo, up, kn = F(out["lower"]), F(out["upper"]), F(out["known"])
    x11 = F(ev.get("X11"))
    out["improves_lower"] = bool(x11 is not None and lo is not None and x11 > lo)
    out["violation"] = bool(x11 is not None and ((kn is not None and x11 > kn) or (up is not None and x11 > up)))
    out["new_lower"] = max(x for x in (lo, x11) if x is not None) if (lo is not None or x11 is not None) else None
    out["closes_interval"] = bool(out["new_lower"] is not None and up is not None and out["new_lower"] == up)
    return [out]


def _phase2_psplib():
    path = P2 / "psplib" / "results.json"
    if not path.exists():
        return {}
    return {(r["id"], r.get("overlay")): r for r in json.loads(path.read_text())["rows"]}


def psplib_job(task):
    inst_name, raw, group, index, opt, p = task
    from .capacity_conditioned import implications
    from .capacity_conditioned_check import verify
    from .capacity_objective import validate as ovalidate
    from .capacity_parametric import solve
    from .capacity_phase2_study import shared_overlay
    from .capacity_psplib import parse, physical
    from .capacity_windows import prepare

    original = parse(inst_name, raw)
    try:
        base = physical(original, overlay=True)
    except ValueError as e:
        return [{"id": inst_name, "status": "UNSUPPORTED_TERMINAL_STRUCTURE", "reason": str(e)}]
    rows = []
    for label, problem in (("phase1_overlay", base), ("shared_overlay", shared_overlay(base))):
        g = problem.model
        m = len(g.worlds)
        out = {"id": inst_name, "group": group, "index": index, "overlay": label, "deterministic_optimum": opt}
        began = perf_counter()
        prep = prepare(problem)
        s = solve(prep, ovalidate({"objective": "robust"}, g), "W3")
        root = s.get("scalar")
        out["root_W3"] = root
        if root is None:
            rows.append(out | {"status": "NO_ROOT"})
            continue
        # Robust cut loop with VERIFIED engine conflicts: every policy has
        # max_w T_w >= L + shift whenever the certificate proves that no policy
        # meets D = L*1 (+ t on the core).  Levels B (ordinary disjunctive
        # resource reasoning) and E (conditioned information) are run separately
        # so improvements are attributed to the right mechanism.
        for lv in ("B", "E"):
            L, its, verified, last = root, 0, 0, None
            for its in range(1, 31):
                im = implications(problem, (L,) * m, level=lv, certify=True)
                c = im["conflict"]
                if c is None or not c["core"] or c["shift"] in (0, inf):
                    last = "NO_CONFLICT" if c is None else "NO_POSITIVE_SHIFT"
                    break
                try:
                    verify(problem, c["certificate"])
                except ValueError as e:
                    last = f"CERTIFICATE_REJECTED {e}"
                    break
                verified += 1
                L = L + c["shift"]
            out[f"lower_{lv}"], out[f"iterations_{lv}"], out[f"verified_{lv}"], out[f"stop_{lv}"] = L, its, verified, last
            out[f"rules_{lv}"] = None if im["conflict"] is None else im["conflict"]["rules"]
        out["phase3_lower"] = max(out["lower_B"], out["lower_E"])
        out["improves_root"] = out["phase3_lower"] > root
        out["E_beyond_B"] = out["lower_E"] > out["lower_B"]
        prior = _phase2_psplib().get((inst_name, label), {})
        # Phase 4 (C-12): retained JSON values are rational strings; parse exactly.
        from .capacity_numeric import exact_or_none

        up, kn = exact_or_none(prior.get("upper")), exact_or_none(opt)
        p2 = exact_or_none(prior.get("phase2_lower"))
        out["phase2_lower"], out["retained_upper"] = p2, up
        out["violation_vs_retained_upper"] = bool(up is not None and out["phase3_lower"] > up)
        out["violation_vs_deterministic"] = bool(kn is not None and out["phase3_lower"] > kn)
        out["improves_phase2"] = bool(p2 is not None and out["phase3_lower"] > p2)
        out["seconds"] = perf_counter() - began
        rows.append(out)
    return rows


def symbolic_job(task):
    row, p = task if isinstance(task, tuple) else (task, PROTOCOL)
    from .capacity_phase3_symbolic import group_arithmetic, structure_queries

    if row == "arithmetic":
        return [r | {"kind": "arithmetic"} for m in (3, 4) for r in group_arithmetic(m)]
    problem = read_problem(row["problem"])
    ev = evaluate(problem, p, exact=False, robust=False, validate=False, ident=row["id"])
    bound = F(ev.get("X11"))
    rows = structure_queries(problem, timeout_ms=p["symbolic_timeout_ms"], master_value=bound)
    from .capacity_phase2_study import structure_key

    key = structure_key(problem)
    return [r | {"origin": row.get("origin"), "kind": "structure", "structure_key": key} for r in rows]


def scaling_job(task):
    row, p = task
    from . import capacity_joint_master as jm
    from .capacity_conditioned import Engine, implications
    from .capacity_conditioned_check import verify
    from .capacity_expected import floors_of
    from .capacity_windows import prepare

    problem = read_problem(row["problem"])
    g = problem.model
    m = len(g.worlds)
    out = {k: row[k] for k in ("id", "worlds", "identities", "pools", "coords", "topology")}
    prep, out["prepare_seconds"] = timed(prepare, problem)
    ph, out["phase1_seconds"] = timed(lower_bounds, problem, mode="expected", cp_seconds=0)
    floors = floors_of(prep, ph.get("floors"))
    D = tuple(f + 1 for f in floors)
    for lv in LEVELS:
        e, sec = timed(lambda: Engine(problem, D, level=lv).run())
        s = e.summary()
        out[f"engine_{lv}_seconds"], out[f"engine_{lv}_facts"] = sec, s["facts"]
        out[f"engine_{lv}_orders"], out[f"engine_{lv}_status"] = s["orders"], s["status"]
    im, out["implications_seconds"] = timed(implications, problem, D, level="E", certify=True)
    certs = [i["certificate"] for i in im["implications"]] + ([im["conflict"]["certificate"]] if im["conflict"] else [])
    t = perf_counter()
    okc = 0
    for c in certs:
        try:
            verify(problem, c)
            okc += 1
        except ValueError:
            pass
    out["certificates"], out["certificates_verified"] = len(certs), okc
    out["verification_seconds"] = perf_counter() - t
    out["certificate_steps_max"] = max((len(c["steps"]) for c in certs), default=0)
    imps = jm.normalized_implications(problem)
    sol, out["master_seconds"] = timed(jm.solve, problem, floors, [], imps, node_limit=200000)
    out["master_status"] = sol["status"]
    if sol["status"] == "MASTER_OPTIMUM":
        r, out["cut_loop_seconds"] = timed(jm.cut_loop, problem, floors, [], imps,
                                           oracle=lambda pr, so: jm.engine_cuts(pr, so, level="E", floors=floors),
                                           max_iter=5, seconds=60, node_limit=200000)
        out["cut_loop_iterations"], out["cut_loop_status"] = r["iterations"], r["status"]
    out["original_exact_optimization"] = "NOT_PERFORMED_AT_SCALE"
    return [out]


def corruption_job(task):
    from .capacity_phase3_corruptions import run_all

    return run_all()


# ------------------------------------------------------------- execution
def retained_rows(name):
    return {r["id"]: r for r in read(P2 / name / "results.json")["rows"]}


def p2_population(name):
    return read(P2 / "populations" / f"{name}.json")


def freeze(out):
    path = out / "preregistration.json"
    pops = populations()
    ids = freeze_ids(pops)
    if path.exists():
        stored = read(path)
        if stored["populations"] != json.loads(json.dumps(jsonable(ids))):
            raise ValueError("Populations differ from the frozen preregistration")
        return pops
    for name, rows in pops.items():
        write(out / "populations" / f"{name}.json", jsonable(rows))
    pre = {
        "schema": "capacity-phase3-preregistration-v1",
        "protocol": PROTOCOL,
        "method": METHOD,
        "populations": jsonable(ids),
        "retrospective": {"gap_substantive": list(GAPS_SUBSTANTIVE), "gap_residual": list(GAPS_RESIDUAL),
                          "gap_robust": list(GAPS_ROBUST), "flexible": "Phase 2 r3 populations/flexible.json (140)"},
        "source_identity": source_identity(),
        "primary_metric": "X11 = max(X6, X9, X10) vs X6 against the exact original expected optimum",
        "material_criterion": PROTOCOL["material_rule"],
        "confirmatory": list(CONFIRMATORY),
        "development": ["development", "witness"],
        "retrospective_populations": ["gaps", "flexible"],
        "method_freeze": "methods frozen at the source identity above; changes require a new run directory",
    }
    write(path, pre)
    (out / "preregistration.sha256").write_text(sha256(path.read_bytes()).hexdigest() + "\n")
    return pops


def stage_tasks(name, out, pops):
    p = PROTOCOL
    if name == "repair_scalar":
        rows = p2_population("parametric")
        return rows, repair_scalar_job, [r["id"] for r in rows]
    if name == "repair_flexible":
        rows, ret = p2_population("flexible"), retained_rows("flexible")
        return [(r, p, ret[r["id"]]) for r in rows], repair_flexible_job, [r["id"] for r in rows]
    if name == "repair_fresh":
        rows, ret = p2_population("fresh"), retained_rows("fresh")
        rows = [r for r in rows if ret.get(r["id"], {}).get("X6") is not None]
        return [(r, p, ret[r["id"]]) for r in rows], repair_fresh_job, [r["id"] for r in rows]
    if name == "repair_history":
        return ["all"], repair_history_job, ["all"]
    if name == "witness":
        rows = pops["witness"]
        return [(r, p) for r in rows], witness_job, [r["id"] for r in rows]
    if name == "lambda":
        lams = ["0", "1/8", "1/4", "3/8", "1/2", "5/8", "3/4", "1", "2", "4"]
        return [(x, p) for x in lams], lambda_job, [f"lambda-{x.replace('/', '_')}" for x in lams]
    if name == "gaps":
        rows, ret = p2_population("flexible"), retained_rows("flexible")
        ids = set(GAPS_SUBSTANTIVE) | set(GAPS_RESIDUAL) | set(GAPS_ROBUST)
        rows = [r for r in rows if r["id"] in ids]
        return [(r, p, ret[r["id"]]) for r in rows], gaps_job, [r["id"] for r in rows]
    if name == "flexible":
        rows = p2_population("flexible")
        return [(r, p, {}) for r in rows], model_job, [r["id"] for r in rows]
    if name in ("tiny", "development", "interaction", "broad"):
        rows = pops[name]
        return [(r, p, {}) for r in rows], model_job, [r["id"] for r in rows]
    if name == "historical":
        from .capacity_history import tasks as history_tasks

        rec = {r["id"]: r for r in read(P2 / "historical-reconciliation/results.json")["rows"]}
        counts = history_counts(list(rec.values()))
        wanted = set(counts["positive_width_ids"])
        items = [(rec[t[0]["id"]], t[1], p) for t in history_tasks({}) if t[0]["id"] in wanted]
        return items, historical_job, [r[0]["id"] for r in items]
    if name == "psplib":
        from tarfile import open as tar_open

        from .capacity_psplib import cases

        directory = Path("/tmp/parsec-capacity-psplib")
        tasks = []
        if (directory / "j30.sm.tgz").exists():
            items = [(o.name, g_, i, opt) for o, g_, i, _, opt in cases(directory)]
            with tar_open(directory / "j30.sm.tgz", "r:gz") as archive:
                names = {Path(mm.name).name: mm for mm in archive if mm.isfile() and mm.name.endswith(".sm")}
                for n_, g_, i, opt in items:
                    tasks.append((n_, archive.extractfile(names[f"{n_}.sm"]).read(), g_, i, opt, p))
        return tasks, psplib_job, [t[0] for t in tasks]
    if name == "symbolic":
        rows = pops["symbolic"]
        return [("arithmetic", p)] + [(r, p) for r in rows], symbolic_job, ["arithmetic"] + [r["id"] for r in rows]
    if name == "scaling":
        rows = pops["scaling"]
        return [(r, p) for r in rows], scaling_job, [r["id"] for r in rows]
    if name == "corruption":
        return ["all"], corruption_job, ["all"]
    raise ValueError(name)


class Job:
    def __init__(self, fn):
        self.fn = fn

    def __call__(self, task):
        return jsonable(self.fn(task))


def run(name, out, *, workers=None, limit=None):
    out = Path(out)
    pops = freeze(out)
    tasks, fn, keys = stage_tasks(name, out, pops)
    if limit is not None:
        tasks, keys = tasks[:limit], (keys[:limit] if keys else None)
    identity = {"stage": name, "protocol": PROTOCOL, "method": METHOD, "sources": source_identity(),
                "populations": digest(jsonable(freeze_ids(pops))), "limit": limit}
    return stage(out, name, tasks, Job(fn), identity=identity, workers=workers or PROTOCOL["workers"], keys=keys)


__all__ = ["STAGES", "run", "freeze", "environment", "evaluate", "asdict"]
