"""Additional Phase 2 study: stages, frozen populations and per-case jobs.

Every stage runs through capacity_runner.stage (identity-bound checkpoints;
a failing case becomes an ERROR row, never a silent drop).  Populations are
generated and hashed by `freeze` before any evaluation stage executes.
"""

import json
import platform
import sys
from dataclasses import asdict, replace
from fractions import Fraction as Q
from hashlib import sha256
from math import inf
from pathlib import Path
from time import perf_counter

from .capacity_bounds import lower_bounds, read_problem
from .capacity_energy import (
    FIVE_JOB,
    FIVE_JOB_CAPACITY,
    endpoint_pairs,
    phase1_dates,
    reference_maximum,
    selected_intervals,
    separate,
    timetable,
    workload,
)
from .capacity_objective import ObjectiveContractError, validate
from .capacity_phase2_cases import PROTOCOL, digest, freeze as freeze_ids, populations
from .capacity_runner import source_identity, stage
from .progressive_study import read, write

ROOT = Path(__file__).resolve().parents[3]
PHASE1_RUN = ROOT / "outputs/parsec_vl/icaps2027-capacity/additional-phase1-20261205-r4"
STAGES = ("regression", "interval", "parametric", "flexible", "development", "fresh",
          "historical", "psplib", "symbolic", "scaling")
LEVELS = ("W0", "W1", "W2", "W3")


# ------------------------------------------------------------------ helpers
def jsonable(x):
    if isinstance(x, frozenset | set):
        return sorted(jsonable(v) for v in x)
    if isinstance(x, dict):
        return {str(k) if not isinstance(k, str) else k: jsonable(v) for k, v in x.items()}
    if isinstance(x, tuple | list):
        return [jsonable(v) for v in x]
    if isinstance(x, Q):
        return str(x) if x.denominator != 1 else int(x)
    if isinstance(x, float):
        if x == inf:
            return "inf"
        if x == -inf:
            return "-inf"
    return x


def timed(fn, *args, **kw):
    began = perf_counter()
    out = fn(*args, **kw)
    return out, perf_counter() - began


def flat(prefix, d, keys):
    return {f"{prefix}_{k}": d.get(k) for k in keys}


# ---------------------------------------------------------------- regression
def regression_job(name):
    from .capacity_bounds import objective as bounds_objective
    from .capacity_cases import compulsory, shared_witness
    from .capacity_certificate import issue, relaxation, verify_interval_certificate
    from .causal_capacity import dispatch_policy, verify_policy

    rows = []
    if name == "five_job":
        jobs, c = FIVE_JOB, FIVE_JOB_CAPACITY
        horizon = max(q + p for _, e, q, p, _ in jobs)
        ref = reference_maximum(jobs, c)
        rows.append({
            "check": "five_job", "reference": ref["maximum"], "reference_interval": ref["interval"],
            "complete": separate(jobs, c)["maximum"],
            "phase1_endpoints": endpoint_pairs(jobs, c, horizon)["maximum"],
            "phase1_selected": selected_intervals(jobs, c, horizon)["maximum"],
            "phase1_dates": phase1_dates(jobs, horizon),
            "audit_witness_value": sum(d * max(0, min(p, 12 - Q(15, 2), e + p - Q(15, 2), 12 - q))
                                       for _, e, q, p, d in jobs) - c * Q(9, 2),
            "pass": ref["maximum"] == separate(jobs, c)["maximum"] == 1,
        })
    elif name == "objective_53_vs_3":
        p = compulsory(0)
        m = len(p.model.worlds)
        rejected = []
        for bad in ({"objective": "expected", "offset": (50,) * m},
                    {"objective": "mean", "slope": (2,) * m},
                    {"objective": "robust", "offset": (0,)},
                    {"objective": "robust", "slope": (0,) * m},
                    {"objective": "robust", "unknown": 1},
                    {"objective": "robust", "offset": (0.5,) * m},
                    {"objective": "nonsense"}):
            try:
                validate(bad, p.model)
                rejected.append(False)
            except ObjectiveContractError:
                rejected.append(True)
        relax = relaxation(p, {"objective": "expected"}, cp_seconds=0)
        rows.append({"check": "objective_contract", "corruptions": len(rejected),
                     "rejected": sum(rejected), "expected_relaxation": relax.get("value"),
                     "pass": all(rejected)})
        # route consistency: optimization, bound, certificate and replay agree
        sw = shared_witness()
        for mode in ("robust", "affine_charge", "lex", "expected", "mean"):
            pol = dispatch_policy(sw, order="critical")
            rep = verify_policy(sw, pol["starts"], mode=mode)
            direct = bounds_objective(sw, rep["completion"], tuple(v[0] for v in rep["spend"]), mode, None, None)
            ok = rep["value"] == direct
            lb = lower_bounds(sw, mode=mode, cp_seconds=0)
            cert_ok = None
            if mode in ("robust", "affine_charge", "lex", "expected", "mean"):
                try:
                    cert = issue(sw, {"objective": mode}, pol["starts"])
                    cert_ok = verify_interval_certificate(sw, {"objective": mode}, cert) is not None
                    # A certificate bound to one objective must not verify for another.
                    other = "robust" if mode != "robust" else "expected"
                    try:
                        verify_interval_certificate(sw, {"objective": other}, cert)
                        cert_ok = "CROSS_OBJECTIVE_ACCEPTED"
                    except ValueError:
                        pass
                except (ValueError, KeyError, TypeError) as e:  # recorded, not hidden
                    cert_ok = f"NOT_ISSUED: {e}"
            rows.append({"check": "route_consistency", "mode": mode, "replay": rep["value"],
                         "evaluator": direct, "lower": lb.get("combined"), "certificate": cert_ok,
                         "pass": ok and cert_ok is True and (lb.get("combined") is None or lb["combined"] <= rep["value"]
                                                            if mode != "lex" else True)})
    elif name == "analytical":
        from .capacity_cases import analytical
        from .capacity_parametric import solve
        from .capacity_windows import prepare

        for problem, infeasible, value, family in analytical():
            g = problem.model
            o = validate({"objective": "robust"}, g)
            try:
                s = solve(prepare(problem), o, "W3")
                got = s.get("scalar")
            except Exception as e:  # noqa: BLE001
                got = f"ERROR {e}"
            rows.append({"check": "analytical", "family": family, "identity": g.identity,
                         "phase1_infeasible": infeasible, "phase1_value": value, "phase2_root": got,
                         "pass": not isinstance(got, str) and (value is None or got is None or got <= value)})
    return rows


# ------------------------------------------------------------------ interval
def interval_job(row):
    jobs, c = tuple(tuple(j) for j in row["jobs"]), row["capacity"]
    horizon = max(q + p for _, e, q, p, _ in jobs)
    out = {"id": row["id"], "kind": row["kind"], "jobs": len(jobs)}
    for name, fn in (("E0", lambda: workload(jobs, c, horizon)), ("E1", lambda: timetable(jobs, c)),
                     ("E2", lambda: selected_intervals(jobs, c, horizon)),
                     ("E3", lambda: endpoint_pairs(jobs, c, horizon)),
                     ("E4", lambda: separate(jobs, c)), ("REF", lambda: reference_maximum(jobs, c))):
        r, sec = timed(fn)
        out[name] = r.get("maximum", Q(0)) if r.get("status") in ("OVERLOAD", "NO_VIOLATION") else r["status"]
        out[name + "_seconds"] = sec
        if name in ("E4", "REF"):
            out[name + "_interval"] = r.get("interval")
    out["vertices"] = r.get("vertices")
    out["complete_agrees"] = out["E4"] == out["REF"]
    out["phase1_missed"] = out["E3"] != out["REF"]
    return [out]


# ---------------------------------------------------------------- parametric
def parametric_job(row):
    from .capacity_parametric import bracket, previous_candidates, reference, solve
    from .capacity_scalar_certificate import issue, mutations, verify
    from .capacity_windows import prepare

    problem = read_problem(row["problem"])
    g = problem.model
    q = row["query"]
    o = validate(q, g)
    prep = prepare(problem)
    out = {"id": row["id"], "style": row["style"], "origin": row.get("origin"), "mode": o.mode,
           "worlds": len(g.worlds), "operations": len(g.operations)}
    for lv in LEVELS:
        s, sec = timed(solve, prep, o, lv)
        out[f"S2_{lv}"] = s.get("scalar")
        out[f"S2_{lv}_objective"] = s.get("objective")
        out[f"S2_{lv}_seconds"] = sec
        out[f"S2_{lv}_regions"] = s.get("regions")
        if lv in ("W2", "W3"):
            r, sec = timed(reference, prep, o.offset, o.slope, lv)
            out[f"S4_{lv}"] = r.get("scalar")
            out[f"S4_{lv}_seconds"] = sec
            out[f"agree_{lv}"] = r.get("scalar") == s.get("scalar")
        if lv == "W3":
            cert = issue(prep, s, o, lv)
            out["certificate"] = verify(problem, q, cert, lv)
            rejected = 0
            muts = mutations(cert)
            for _, bad in muts:
                try:
                    verify(problem, q, bad, lv)
                except (ValueError, KeyError, TypeError, AssertionError):
                    rejected += 1
            out["mutations"] = len(muts)
            out["mutations_rejected"] = rejected
            out["above_floor"] = s.get("scalar") != s.get("floor")
            out["trace_kinds"] = sorted({t["kind"] for t in s["trace"]})
    b, sec = timed(bracket, prep, o.offset, o.slope, "W3", iterations=30)
    out["S1_infeasible"], out["S1_feasible"], out["S1_seconds"] = b.get("infeasible"), b.get("feasible"), sec
    out["S1_contains"] = (b.get("infeasible") is None or b["infeasible"] < out["S2_W3"]) and b.get("feasible", inf) >= out["S2_W3"]
    prev = previous_candidates(prep, o.offset, o.slope, "W3")
    out["ablation_paid_set_candidates"] = prev["paid_set_thresholds"]
    out["ablation_incidence_candidates"] = prev["incidence_thresholds"]
    out["ablation_paid_misses"] = prev["paid_set_thresholds"] != out["S2_W3"]
    out["ablation_incidence_misses"] = prev["incidence_thresholds"] != out["S2_W3"]
    # Phase 1 S0: retained scalar frontier lower bound
    try:
        ph = lower_bounds(problem, mode=o.mode, offset=o.offset, slope=o.slope, cp_seconds=0)
        out["S0_phase1_combined"] = ph.get("combined")
    except Exception as e:  # noqa: BLE001
        out["S0_phase1_combined"] = f"ERROR {type(e).__name__}"
    return [out]


# ------------------------------------------------------------------ flexible
def flexible_job(task):
    row, p = task
    from .capacity_expected import hierarchy
    from .capacity_flexible import flexible_observation, optimum, smt_query, supported
    from .capacity_parametric import solve
    from .capacity_realization import realize
    from .capacity_reference import fixed_physical
    from .capacity_windows import prepare

    problem = read_problem(row["problem"])
    g = problem.model
    out = {"id": row["id"], "origin": row.get("origin"), "worlds": len(g.worlds),
           "operations": len(g.operations), "dispatch": problem.dispatch,
           "dedicated": problem.dedicated(), "flexible_observation": flexible_observation(problem)}
    ok, why = supported(problem)
    if not ok:
        return [out | {"status": "UNSUPPORTED", "reason": why}]
    prep = prepare(problem)
    violations = []
    rob = validate({"objective": "robust"}, g)
    f, sec = timed(optimum, problem, {"objective": "robust"}, seconds=p["flexible_seconds"])
    out["robust_reference"] = f["status"]
    out["robust_optimum"] = f.get("value")
    out["robust_reference_seconds"] = sec
    out["robust_reference_states"] = f.get("states")
    if f["status"] == "OPTIMAL":
        for lv in LEVELS:
            s = solve(prep, rob, lv).get("scalar")
            out[f"robust_{lv}"] = s
            if s is not None and s > f["value"]:
                violations.append(f"robust_{lv}")
        ph = lower_bounds(problem, mode="robust", cp_seconds=p["cp_seconds"])
        out["robust_phase1_combined"] = ph.get("combined")
        if ph.get("combined") is not None and ph["combined"] > f["value"]:
            violations.append("robust_phase1")
        at = smt_query(problem, f["completion"])
        below = smt_query(problem, tuple(f["value"] - Q(1, 1000) for _ in g.worlds))
        out["smt_at_optimum"], out["smt_below_optimum"] = at, below
        if at == "UNSAT" or below == "SAT":
            violations.append("reference_A_disagrees")
        cp = fixed_physical(problem, seconds=p["cp_seconds"], mode="robust")
        out["phase1_cp_scope"] = cp.get("status")
        r = realize(problem, {"objective": "robust"}, prep, root=out["robust_W3"])
        out["robust_upper_baseline"], out["robust_upper_guided"] = r["best_baseline"], r["best_guided"]
        for k in ("best_baseline", "best_guided"):
            if r[k] is not None and r[k] < f["value"]:
                violations.append("policy_below_optimum")
    fe, sec = timed(optimum, problem, {"objective": "expected"}, seconds=p["flexible_seconds"])
    out["expected_reference"] = fe["status"]
    out["expected_optimum"] = fe.get("value")
    out["expected_reference_seconds"] = sec
    if fe["status"] == "OPTIMAL":
        ph = lower_bounds(problem, mode="expected", cp_seconds=p["cp_seconds"])
        h = hierarchy(problem, {"objective": "expected"}, prep=prep, phase1=ph, seconds=p["expected_seconds"])
        for k in ("X0", "X1", "X2", "X3", "X4", "X5", "X6"):
            out[k] = h.get(k)
            if h.get(k) is not None and h[k] > fe["value"]:
                violations.append(k)
        out["X5_status"] = h.get("X5_status")
        r = realize(problem, {"objective": "expected"}, prep, root=h.get("robust_root"), x5_point=h.get("X5_point"))
        out["expected_upper_baseline"], out["expected_upper_guided"] = r["best_baseline"], r["best_guided"]
    out["violations"] = violations
    return [out]


# ------------------------------------------------------------ model studies
def separator_variants():
    def wrap(fn, horizon_based):
        def sep(jobs, c):
            if horizon_based:
                live = [j for j in jobs if j[2] != inf and j[4]]
                h = max((q + pp for _, e, q, pp, _ in live), default=0)
                r = fn(jobs, c, h)
            else:
                r = fn(jobs, c)
            return {"status": r["status"], "maximum": r["maximum"], "interval": r.get("interval")}
        return sep

    return {"E0": wrap(workload, True), "E1": wrap(timetable, False),
            "E2": wrap(selected_intervals, True), "E3": wrap(endpoint_pairs, True)}


def model_job(task):
    row, p, small_ref = task
    from .capacity_certificate import relaxation
    from .capacity_expected import hierarchy
    from .capacity_flexible import flexible_observation, optimum, supported
    from .capacity_parametric import bracket, solve
    from .capacity_realization import realize
    from .capacity_scalar_certificate import issue, verify
    from .capacity_windows import prepare

    problem = read_problem(row["problem"])
    g = problem.model
    began = perf_counter()
    out = {"id": row["id"], "origin": row.get("origin"), "worlds": len(g.worlds),
           "operations": len(g.operations), "dispatch": problem.dispatch,
           "dedicated": problem.dedicated(), "flexible_observation": flexible_observation(problem),
           "budget": g.budget is not None, "resources": len(problem.capacities)}
    violations = []
    prep, out["prepare_seconds"] = timed(prepare, problem)
    rob = validate({"objective": "robust"}, g)
    ph, out["phase1_robust_seconds"] = timed(lower_bounds, problem, mode="robust", cp_seconds=p["cp_seconds"])
    out["phase1_robust_combined"] = ph.get("combined")
    out["phase1_robust_normal"] = ph.get("normal")
    try:
        r1, out["phase1_relax_seconds"] = timed(relaxation, problem, {"objective": "robust"}, cp_seconds=0)
        out["phase1_robust_relaxation"] = r1.get("value")
    except Exception as e:  # noqa: BLE001
        out["phase1_robust_relaxation"] = None
        out["phase1_relax_error"] = type(e).__name__
    for lv in LEVELS:
        s, sec = timed(solve, prep, rob, lv)
        out[f"root_{lv}"] = s.get("scalar")
        out[f"root_{lv}_seconds"] = sec
        if lv == "W3":
            out["root_status"] = s["status"]
            out["above_floor"] = s.get("scalar") is not None and s.get("scalar") != s.get("floor")
            out["floor"] = s.get("floor")
            if s["status"] == "SCALAR_RELAXATION_OPTIMUM":
                cert, sec = timed(issue, prep, s, rob, lv)
                try:
                    out["certificate"], out["certificate_seconds"] = timed(verify, problem, {"objective": "robust"}, cert, lv)
                except ValueError as e:
                    out["certificate"] = f"REJECTED {e}"
                    violations.append("certificate_rejected")
    phase1_best = max(x for x in (out["phase1_robust_combined"], out.get("phase1_robust_relaxation")) if x is not None) \
        if any(x is not None for x in (out["phase1_robust_combined"], out.get("phase1_robust_relaxation"))) else None
    out["phase1_robust_best"] = phase1_best
    out["phase2_robust_lower"] = max(x for x in (phase1_best, out["root_W3"]) if x is not None) \
        if any(x is not None for x in (phase1_best, out["root_W3"])) else None
    # separator ablation on the W3 scalar (bracket lower ends)
    if out["root_W3"] is not None and len(g.worlds) * len(g.operations) <= 400:
        for name, sep in separator_variants().items():
            b = bracket(prep, rob.offset, rob.slope, "W3", iterations=20, separator=sep)
            out[f"ablation_{name}_infeasible"] = b.get("infeasible")
            out[f"ablation_{name}_feasible"] = b.get("feasible")
    # weighted objective (affine charge, lambda = model penalty)
    aff = validate({"objective": "affine_charge"}, g)
    s = solve(prep, aff, "W3")
    out["affine_W3_objective"] = s.get("objective")
    # expected objective hierarchy
    phe, out["phase1_expected_seconds"] = timed(lower_bounds, problem, mode="expected", cp_seconds=p["cp_seconds"])
    out["phase1_expected_combined"] = phe.get("combined")
    try:
        r1 = relaxation(problem, {"objective": "expected"}, cp_seconds=0)
        out["phase1_expected_relaxation"] = r1.get("value")
    except Exception as e:  # noqa: BLE001
        out["phase1_expected_relaxation"] = None
        out["phase1_expected_relax_error"] = type(e).__name__
    h = {}
    if phe.get("status") == "LOWER_BOUND_VERIFIED":
        h, out["hierarchy_seconds"] = timed(hierarchy, problem, {"objective": "expected"}, prep=prep,
                                            phase1=phe, seconds=p["expected_seconds"])
        for k in ("X0", "X1", "X2", "X3", "X4", "X5", "X6", "X5_status", "X6_status", "X3_core",
                  "relaxation_queries", "time_X2", "time_X3", "time_X4", "time_X5", "time_X6"):
            out[k] = h.get(k)
        out["conflicts"] = len(h.get("conflicts", ()))
    # policies (upper bounds), matched candidate counts
    rr = realize(problem, {"objective": "robust"}, prep, root=out["root_W3"])
    out["robust_upper_baseline"], out["robust_upper_guided"] = rr["best_baseline"], rr["best_guided"]
    out["robust_upper"] = rr["best_any"]
    re_ = realize(problem, {"objective": "expected"}, prep, root=h.get("robust_root"), x5_point=h.get("X5_point"))
    out["expected_upper_baseline"], out["expected_upper_guided"] = re_["best_baseline"], re_["best_guided"]
    out["expected_upper"] = re_["best_any"]
    # exact original reference where tractable
    if small_ref and supported(problem)[0]:
        f = optimum(problem, {"objective": "robust"}, seconds=p["flexible_seconds"], max_states=200000)
        out["robust_exact"] = f.get("value") if f["status"] == "OPTIMAL" else None
        out["robust_exact_status"] = f["status"]
        fe = optimum(problem, {"objective": "expected"}, seconds=p["flexible_seconds"], max_states=200000)
        out["expected_exact"] = fe.get("value") if fe["status"] == "OPTIMAL" else None
        out["expected_exact_status"] = fe["status"]
    # validity checks
    for lo_key, up_key in (("phase2_robust_lower", "robust_upper"), ("X6", "expected_upper"),
                           ("phase2_robust_lower", "robust_exact"), ("X6", "expected_exact")):
        lo, up = out.get(lo_key), out.get(up_key)
        if lo is not None and up is not None and lo > up:
            violations.append(f"{lo_key}>{up_key}")
    out["violations"] = violations
    out["seconds"] = perf_counter() - began
    return [out]


# ---------------------------------------------------------------- historical
def historical_job(task):
    record, inst = task
    from .capacity_expected import hierarchy
    from .capacity_windows import prepare, windows
    from .causal_capacity import realize_historical
    from .normalform_bottleneck import expected
    from .normalform_historical import recognize
    from .normalform_model import normalize
    from .capacity_bounds import original_resources

    out = {"id": record["id"], "population": record["population"],
           "known": record.get("known_optimal_value"),
           "reconciled_lower": record.get("verified_lower_after_reconciliation") or record.get("verified_lower_bound"),
           "reconciled_upper": record.get("verified_policy_upper_bound")}
    g, conditions, reasons, _ = recognize(inst)
    if not all(conditions.values()):
        return [out | {"status": "UNSUPPORTED", "reasons": reasons}]
    problem = original_resources(g)
    began = perf_counter()
    prep = prepare(problem)
    phe = lower_bounds(problem, mode="expected", cp_seconds=0.25)
    h = hierarchy(problem, {"objective": "expected"}, prep=prep, phase1=phe, seconds=15)
    for k in ("X0", "X1", "X2", "X3", "X4", "X5", "X6", "X5_status", "X6_status"):
        out[k] = h.get(k)
    out["hierarchy_seconds"] = perf_counter() - began
    known = None if out["known"] is None else Q(out["known"])
    upper = None if out["reconciled_upper"] is None else Q(out["reconciled_upper"])
    lower = None if out["reconciled_lower"] is None else Q(out["reconciled_lower"])
    x6 = h.get("X6")
    out["violation"] = bool(x6 is not None and ((known is not None and x6 > known) or (upper is not None and x6 > upper)))
    out["improves_reconciled_lower"] = bool(x6 is not None and lower is not None and x6 > lower)
    out["new_lower"] = max(x for x in (lower, x6) if x is not None) if (lower is not None or x6 is not None) else None
    # conflict-guided realization through the authoritative original transition
    guided = None
    pt = h.get("X5_point")
    if pt is not None:
        w = windows(prep, tuple(pt), "W3")
        if w["status"] == "WINDOWS":
            table = [[inf] * len(g.operations) for _ in g.worlds]
            for wi, row in enumerate(w["rows"]):
                for i, e, q, pp, d in row:
                    table[wi][i] = q
            best = None
            for order in ("latest", "informed"):
                r = realize_historical(inst, g, guidance=table, order=order)
                if "replay" in r:
                    v = r["replay"]["objective"]
                    best = v if best is None or v < best else best
            guided = best
    normal = expected(normalize(g, relax_capacity=True))
    base = None
    for order in ("protected", "mandatory", "critical", "latest", "informed"):
        r = realize_historical(inst, g, guidance=normal["starts"], order=order)
        if "replay" in r:
            v = r["replay"]["objective"]
            base = v if base is None or v < base else base
    out["upper_baseline"], out["upper_guided"] = base, guided
    best = min((x for x in (upper, base, guided) if x is not None), default=None)
    out["new_upper"] = best
    if best is not None and out["new_lower"] is not None and out["new_lower"] > best:
        out["violation"] = True
    out["new_gap"] = None if best is None or out["new_lower"] is None else best - out["new_lower"]
    out["old_gap"] = None if upper is None or lower is None else upper - lower
    out["closed"] = out["new_gap"] == 0
    out["status"] = "EVALUATED"
    out["seconds"] = perf_counter() - began
    return [out]


# -------------------------------------------------------------------- PSPLIB
def shared_overlay(problem):
    """New overlay: the probe also occupies one unit of the first J30 resource."""
    H = problem.model.backbone
    demands = tuple(((1,) + d[1:]) if i in H else d for i, d in enumerate(problem.demands))
    return replace(problem, demands=demands,
                   model=replace(problem.model, identity=problem.model.identity + "-shared"))


def psplib_job(task):
    inst_name, raw, group, index, opt = task
    from .capacity_parametric import solve
    from .capacity_psplib import parse, physical
    from .capacity_realization import realize
    from .capacity_windows import prepare

    original = parse(inst_name, raw)
    rows = []
    try:
        base = physical(original, overlay=True)
    except ValueError as e:
        return [{"id": inst_name, "status": "UNSUPPORTED_TERMINAL_STRUCTURE", "reason": str(e)}]
    for label, problem in (("phase1_overlay", base), ("shared_overlay", shared_overlay(base))):
        g = problem.model
        out = {"id": inst_name, "group": group, "index": index, "overlay": label,
               "deterministic_optimum": opt, "dedicated": problem.dedicated()}
        began = perf_counter()
        prep = prepare(problem)
        rob = validate({"objective": "robust"}, g)
        ph = lower_bounds(problem, mode="robust", cp_seconds=1.0)
        out["phase1_combined"] = ph.get("combined")
        s = solve(prep, rob, "W3")
        out["root_W3"] = s.get("scalar")
        out["root_W2"] = solve(prep, rob, "W2").get("scalar")
        out["root_W0"] = solve(prep, rob, "W0").get("scalar")
        r = realize(problem, {"objective": "robust"}, prep, root=s.get("scalar"))
        out["upper_baseline"], out["upper_guided"], out["upper"] = r["best_baseline"], r["best_guided"], r["best_any"]
        lo = max(x for x in (out["phase1_combined"], out["root_W3"]) if x is not None)
        out["phase2_lower"] = lo
        out["gap_phase1"] = None if out["upper"] is None or out["phase1_combined"] is None else out["upper"] - out["phase1_combined"]
        out["gap_phase2"] = None if out["upper"] is None else out["upper"] - lo
        out["violation"] = out["upper"] is not None and lo > out["upper"]
        out["seconds"] = perf_counter() - began
        rows.append(out)
    return rows


# ------------------------------------------------------------------ symbolic
def structure_key(problem):
    g = problem.model
    return digest({
        "ops": [(o.parents, o.guard, o.speculative, o.costs) for o in g.operations],
        "worlds": [(sorted(w.required), w.outcomes) for w in g.worlds],
        "backbone": sorted(g.backbone), "caps": problem.capacities, "demands": problem.demands,
        "budget": g.budget,
    })


def symbolic_job(row):
    from .capacity_symbolic import arithmetic_queries, sampled_exactness, structure_queries

    if row == "arithmetic":
        return [r | {"kind": "arithmetic"} for r in arithmetic_queries()]
    problem = read_problem(row["problem"])
    rows = [r | {"kind": "structure", "structure_key": structure_key(problem)}
            for r in structure_queries(problem, timeout_ms=60000)]
    v7 = sampled_exactness(problem)
    rows.append({"kind": "sampled", "structure": problem.model.identity, "property": "V7",
                 "answer": "SAMPLED_PARAMETER_EXACTNESS",
                 "samples": len(v7), "agree": sum(r["agree"] for r in v7),
                 "structure_key": structure_key(problem)})
    return rows


# ------------------------------------------------------------------- scaling
def scaling_job(task):
    row, p = task
    from .capacity_expected import hierarchy
    from .capacity_parametric import solve
    from .capacity_windows import prepare, query, windows

    problem = read_problem(row["problem"])
    g = problem.model
    out = {"id": row["id"], "worlds": len(g.worlds), "operations": len(g.operations)}
    prep, out["prepare_seconds"] = timed(prepare, problem)
    rob = validate({"objective": "robust"}, g)
    for lv in ("W2", "W3"):
        s, sec = timed(solve, prep, rob, lv)
        out[f"root_{lv}"], out[f"root_{lv}_seconds"] = s.get("scalar"), sec
        out[f"regions_{lv}"] = s.get("regions")
    t = out["root_W3"]
    if t is not None:
        D = (t,) * len(g.worlds)
        w = windows(prep, D, "W3")
        jobs = sum(len(r) for r in w.get("rows", ()))
        out["window_jobs"] = jobs
        _, out["fixed_query_seconds"] = timed(query, prep, D, "W3")
        if jobs <= 200:
            from .capacity_windows import resource_jobs

            big = max(w["rows"], key=len)
            jb = resource_jobs(big, 0)
            _, out["separator_complete_seconds"] = timed(separate, jb, prep.caps[0])
            if len(jb) <= 40:
                _, out["separator_reference_seconds"] = timed(reference_maximum, jb, prep.caps[0])
    if len(g.worlds) <= 16:
        phe = lower_bounds(problem, mode="expected", cp_seconds=0)
        h, out["hierarchy_seconds"] = timed(hierarchy, problem, {"objective": "expected"}, prep=prep,
                                            phase1=phe, seconds=p["expected_seconds"], subsets_upto=4)
        out["X2"], out["X6"], out["X5_status"] = h.get("X2"), h.get("X6"), h.get("X5_status")
    return [out]


# --------------------------------------------------------------- execution
def environment():
    import subprocess

    def cmd(c):
        try:
            return subprocess.run(c, capture_output=True, text=True, timeout=10).stdout.strip()
        except Exception:  # noqa: BLE001
            return None

    return {
        "python": sys.version, "platform": platform.platform(), "machine": platform.machine(),
        "cpu_count": __import__("os").cpu_count(),
        "ortools_path": "/tmp/parsec-budgeted-ortools (PYTHONPATH; not in .venv)",
        "z3": "libz3 via ctypes (system library)",
        "gpu": "not used",
        "git_head": cmd(["git", "-C", str(ROOT), "rev-parse", "HEAD"]),
        "git_branch": cmd(["git", "-C", str(ROOT), "rev-parse", "--abbrev-ref", "HEAD"]),
    }


def freeze(out):
    """Generate, hash and store populations BEFORE any evaluation stage."""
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
        "schema": "capacity-phase2-preregistration-v1",
        "protocol": PROTOCOL,
        "populations": jsonable(ids),
        "source_identity": source_identity(),
        "primary_metrics": {
            "robust": "phase2_robust_lower = max(Phase 1 combined, Phase 1 relaxation, W3 exact scalar root) vs Phase 1 best",
            "expected": "X6 vs max(X0, X1, Phase 1 relaxation)",
            "validity": "no lower bound above any verified upper or exact optimum; all certificates verify",
            "policy": "best guided vs best baseline (5 candidates each), independent replay",
        },
        "held_out": ["fresh", "flexible", "psplib", "historical"],
        "development": ["development", "parametric", "interval"],
        "method_freeze": "methods are frozen at the source identity above; changes require a new run directory",
    }
    write(path, pre)
    (out / "preregistration.sha256").write_text(sha256(path.read_bytes()).hexdigest() + "\n")
    return pops


def stage_tasks(name, out, pops):
    p = PROTOCOL
    if name == "regression":
        return ["five_job", "objective_53_vs_3", "analytical"], regression_job, None
    if name == "interval":
        return pops["interval"], interval_job, [r["id"] for r in pops["interval"]]
    if name == "parametric":
        return pops["parametric"], parametric_job, [r["id"] for r in pops["parametric"]]
    if name == "flexible":
        return [(r, p) for r in pops["flexible"]], flexible_job, [r["id"] for r in pops["flexible"]]
    if name in ("development", "fresh"):
        rows = pops[name]
        return ([(r, p, read_problem(r["problem"]).model.worlds.__len__() <= 3
                  and len(read_problem(r["problem"]).model.operations) <= 7) for r in rows],
                model_job, [r["id"] for r in rows])
    if name == "historical":
        from .capacity_history import tasks as history_tasks

        rec = {r["id"]: r for r in read(out / "historical-reconciliation/results.json")["rows"]}
        items = [(rec[t[0]["id"]], t[1]) for t in history_tasks({}) if t[0]["id"] in rec]
        return items, historical_job, [r[0]["id"] for r in items]
    if name == "psplib":
        from tarfile import open as tar_open

        from .capacity_psplib import cases

        directory = Path("/tmp/parsec-capacity-psplib")
        items = []
        if (directory / "j30.sm.tgz").exists():
            with tar_open(directory / "j30.sm.tgz", "r:gz"):
                pass
            for original, group, index, digest_, optimal in cases(directory):
                items.append((original.name, None, group, index, optimal))
        # re-read raw bytes lazily inside the worker (parse needs raw)
        tasks = []
        if items:
            with tar_open(directory / "j30.sm.tgz", "r:gz") as archive:
                names = {Path(m.name).name: m for m in archive if m.isfile() and m.name.endswith(".sm")}
                for name_, _, group, index, optimal in items:
                    raw = archive.extractfile(names[f"{name_}.sm"]).read()
                    tasks.append((name_, raw, group, index, optimal))
        return tasks, psplib_job, [t[0] for t in tasks]
    if name == "symbolic":
        rows = ["arithmetic"] + pops["symbolic"]
        return rows, symbolic_job, ["arithmetic"] + [r["id"] for r in pops["symbolic"]]
    if name == "scaling":
        return [(r, p) for r in pops["scaling"]], scaling_job, [r["id"] for r in pops["scaling"]]
    raise ValueError(name)


class Job:
    """Picklable wrapper making every row JSON-safe (exact rationals as strings)."""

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
    identity = {"stage": name, "protocol": PROTOCOL, "sources": source_identity(),
                "populations": digest(jsonable(freeze_ids(pops))), "limit": limit}
    return stage(out, name, tasks, Job(fn), identity=identity, workers=workers or PROTOCOL["workers"],
                 keys=keys)
