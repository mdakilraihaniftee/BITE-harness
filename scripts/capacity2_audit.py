"""Additional Phase 2 independent audit (Audits A-H) and correctness gate.

The audit re-derives evidence from stored rows and re-executes independent
checks with fresh seeds; it never trusts a stored PASS flag alone.
"""

import json
import sys
from dataclasses import replace
from fractions import Fraction as Q
from math import inf
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openvlharness.parsec_vl.research.progressive_study import write  # noqa: E402

STAGES = ("regression", "interval", "parametric", "flexible", "development", "fresh",
          "historical", "psplib", "symbolic", "scaling")


def num(x):
    if x is None or x == "inf" or x == "-inf":
        return None if x is None else (inf if x == "inf" else -inf)
    if isinstance(x, list):
        return tuple(num(v) for v in x)
    return Q(x) if isinstance(x, str) else x


def rows(out, name):
    path = out / name / "results.json"
    if not path.exists():
        return None
    return json.loads(path.read_text())


def audit_a(out):
    reg = rows(out, "regression")["rows"]
    contract = [r for r in reg if r["check"] == "objective_contract"]
    routes = [r for r in reg if r["check"] == "route_consistency"]
    par = rows(out, "parametric")["rows"]
    weighted = [r for r in par if r.get("mode") in ("affine_charge", "lex")]
    from openvlharness.parsec_vl.research.capacity_cases import shared_witness
    from openvlharness.parsec_vl.research.capacity_objective import ObjectiveContractError, validate

    g = shared_witness().model
    fresh_corruptions = 0
    for bad in ({"objective": "expected", "offset": (1, 2)}, {"objective": "lex", "slope": (1,)},
                {"objective": "affine_charge", "offset": ("x", 0)}, {"objective": "robust", "slope": (1, -2)},
                {"objective": "mean", "offset": None, "slope": (1, 1)}):
        try:
            validate(bad, g)
        except (ObjectiveContractError, TypeError, ValueError):
            fresh_corruptions += 1
    ok = (all(r["pass"] for r in contract + routes) and fresh_corruptions == 5
          and all(r.get("certificate") == "GLOBAL_SCALAR_OBJECTIVE_VERIFIED" for r in weighted))
    return {"audit": "A_objective_consistency", "pass": ok, "route_checks": len(routes),
            "contract_corruptions_rejected": sum(r["rejected"] for r in contract),
            "fresh_corruptions_rejected": fresh_corruptions, "weighted_certificates": len(weighted)}


def audit_b(out):
    from openvlharness.parsec_vl.research.capacity_history import tasks, verify_record

    rec = json.loads((out / "historical-reconciliation/results.json").read_text())["rows"]
    instances = {t[0]["id"]: t[1] for t in tasks({})}
    failures = []
    def decode(r):
        r = dict(r)
        for k in ("verified_lower_after_reconciliation", "verified_policy_upper_bound", "known_optimal_value"):
            r[k] = num(r[k])
        ex = dict(r.get("exact_original_reference") or {})
        if "value" in ex:
            ex["value"] = num(ex["value"])
        r["exact_original_reference"] = ex
        return r

    for r in rec:
        try:
            verify_record(decode(r), instances[r["id"]])
        except (ValueError, AssertionError, KeyError) as e:
            failures.append((r["id"], str(e)))
    hist = rows(out, "historical")
    viol = [r["id"] for r in hist["rows"] if r.get("violation")] if hist else ["MISSING"]
    newly = [r for r in rec if r.get("newly_established_optimum")]
    return {"audit": "B_historical_provenance", "pass": not failures and not viol,
            "records": len(rec), "record_failures": failures[:10], "bound_violations": viol[:10],
            "newly_established_claims": len(newly)}


def audit_c(out):
    from openvlharness.parsec_vl.research.capacity_energy import reference_maximum, separate

    inter = rows(out, "interval")["rows"]
    stored = all(r["complete_agrees"] for r in inter)
    rng = Random(90210)
    disagreements = 0
    for _ in range(300):
        jobs = []
        for k in range(rng.randrange(1, 8)):
            e = Q(rng.randrange(0, 15), rng.choice((1, 2, 3)))
            p = Q(rng.randrange(1, 9), rng.choice((1, 2)))
            jobs.append((k, e, e + Q(rng.randrange(0, 7), rng.choice((1, 2, 4))), p, rng.randrange(1, 4)))
        c = max(max(j[4] for j in jobs), rng.randrange(1, 6))
        if separate(jobs, c)["maximum"] != reference_maximum(jobs, c)["maximum"]:
            disagreements += 1
    five = [r for r in rows(out, "regression")["rows"] if r["check"] == "five_job"][0]
    return {"audit": "C_fixed_query_separation", "pass": stored and disagreements == 0 and five["pass"],
            "population_cases": len(inter), "phase1_missed": sum(r["phase1_missed"] for r in inter),
            "fresh_random_cases": 300, "fresh_disagreements": disagreements}


def audit_d(out):
    from openvlharness.parsec_vl.research.capacity_bounds import read_problem
    from openvlharness.parsec_vl.research.capacity_objective import validate
    from openvlharness.parsec_vl.research.capacity_parametric import reference, solve
    from openvlharness.parsec_vl.research.capacity_scalar_certificate import issue, verify
    from openvlharness.parsec_vl.research.capacity_windows import prepare

    par = rows(out, "parametric")["rows"]
    agree = all(r.get("agree_W2") and r.get("agree_W3") for r in par)
    certs = all(str(r.get("certificate", "")).startswith("GLOBAL_SCALAR") for r in par)
    muts = all(r["mutations"] == r["mutations_rejected"] for r in par)
    bracket = all(r["S1_contains"] for r in par)
    model = [r for name in ("development", "fresh") for r in rows(out, name)["rows"]]
    rejected = [r["id"] for r in model if str(r.get("certificate", "")).startswith("REJECTED")]
    # independent re-execution on a fresh random sample of fresh cases
    pops = json.loads((out / "populations/fresh.json").read_text())
    rng = Random(4242)
    sample = rng.sample(pops, 24)
    redo = 0
    for row in sample:
        p = read_problem(row["problem"])
        o = validate({"objective": "robust"}, p.model)
        prep = prepare(p)
        s = solve(prep, o, "W3")
        if s["status"] != "SCALAR_RELAXATION_OPTIMUM":
            continue
        verify(p, {"objective": "robust"}, issue(prep, s, o, "W3"), "W3")
        if len(p.model.worlds) * len(p.model.operations) <= 120:
            assert reference(prep, o.offset, o.slope, "W3")["scalar"] == s["scalar"]
        redo += 1
    return {"audit": "D_parametric_exactness", "pass": agree and certs and muts and bracket and not rejected,
            "comparisons": 2 * len(par), "certificates": len(par),
            "mutations": sum(r["mutations"] for r in par), "model_certificates_rejected": rejected,
            "fresh_resample_reverified": redo}


def audit_e(out):
    flex = rows(out, "flexible")["rows"]
    bad = []
    for r in flex:
        exact = num(r.get("expected_optimum"))
        chain = [num(r.get(k)) for k in ("X2", "X3", "X4", "X5", "X6")]
        if exact is None or any(c is None for c in chain):
            continue
        if chain != sorted(chain) or chain[-1] > exact:
            bad.append(r["id"])
    model = [r for name in ("development", "fresh") for r in rows(out, name)["rows"]]
    for r in model:
        x6 = num(r.get("X6"))
        for k in ("expected_upper", "expected_exact"):
            v = num(r.get(k))
            if x6 is not None and v is not None and x6 > v:
                bad.append(r["id"] + ":" + k)
    hist = rows(out, "historical")["rows"]
    bad += [r["id"] for r in hist if r.get("violation")]
    return {"audit": "E_expected_conflict_bounds", "pass": not bad, "violations": bad[:20],
            "flexible_exact_comparisons": sum(r.get("expected_reference") == "OPTIMAL" for r in flex),
            "model_rows": len(model), "historical_rows": len(hist)}


def audit_f(out):
    import json as _json

    from openvlharness.parsec_vl.research.capacity_bounds import read_problem
    from openvlharness.parsec_vl.research.capacity_flexible import optimum
    from openvlharness.parsec_vl.research.capacity_reference import fixed_physical

    flex = rows(out, "flexible")["rows"]
    viol = [r["id"] for r in flex if r.get("violations")]
    smt = sum(r.get("smt_at_optimum") == "SAT" and r.get("smt_below_optimum") == "UNSAT" for r in flex)
    solved = sum(r.get("robust_reference") == "OPTIMAL" for r in flex)
    flexobs = sum(bool(r.get("flexible_observation")) for r in flex)
    # cross-check Reference D against the Phase 1 dedicated CP-SAT comparator
    phase1 = Path(__file__).resolve().parents[1] / "outputs/parsec_vl/icaps2027-capacity/additional-phase1-20261205-r4/manifest.json"
    cp_agree = cp_n = 0
    if phase1.exists():
        tiny = _json.loads(phase1.read_text())["tiny"][:60]
        for raw in tiny:
            p = read_problem(raw)
            if not (p.dedicated() and p.dispatch == "TIMED") or p.model.public_releases:
                continue
            f = optimum(p, {"objective": "robust"}, seconds=20)
            c = fixed_physical(p, seconds=2, mode="robust")
            if f["status"] == "OPTIMAL" and c.get("status") == "EXACT_OPTIMAL":
                cp_n += 1
                cp_agree += f["value"] == c["value"]
    return {"audit": "F_original_physical_reference", "pass": not viol and smt == solved and cp_agree == cp_n,
            "flexible_models": len(flex), "flexible_observation_models": flexobs,
            "reference_D_optimal": solved, "reference_A_consistent": smt,
            "dedicated_cp_comparisons": cp_n, "dedicated_cp_agreements": cp_agree, "violations": viol[:10]}


def audit_g(out):
    from openvlharness.parsec_vl.research.capacity_cases import shared_witness
    from openvlharness.parsec_vl.research.capacity_flexible import optimum, smt_query
    from openvlharness.parsec_vl.research.capacity_reference import fixed_physical

    p = shared_witness()
    checks = {
        "flexible_rejects_information_event": optimum(replace(p, dispatch="INFORMATION_EVENT"),
                                                      {"objective": "robust"})["status"] == "UNSUPPORTED",
        "smt_rejects_information_event": smt_query(replace(p, dispatch="INFORMATION_EVENT"), (5, 5)) == "UNSUPPORTED",
        "fixed_cp_rejects_shared_backbone": fixed_physical(p, seconds=1, mode="robust")["status"] == "UNSUPPORTED",
        "flexible_rejects_public_releases": optimum(replace(p, model=replace(p.model, public_releases=True)),
                                                    {"objective": "robust"})["status"] == "UNSUPPORTED",
    }
    hist = rows(out, "historical")["rows"]
    unsupported_numeric = [r["id"] for r in hist if r.get("status") == "UNSUPPORTED" and r.get("X6") is not None]
    return {"audit": "G_unsupported_contracts", "pass": all(checks.values()) and not unsupported_numeric,
            **checks, "historical_unsupported": sum(r.get("status") == "UNSUPPORTED" for r in hist),
            "unsupported_with_numeric_claim": unsupported_numeric}


def audit_h(out):
    from openvlharness.parsec_vl.research.capacity_cases import shared_witness
    from openvlharness.parsec_vl.research.capacity_certificate import issue as issue_interval
    from openvlharness.parsec_vl.research.capacity_certificate import verify_interval_certificate
    from openvlharness.parsec_vl.research.capacity_energy import FIVE_JOB, FIVE_JOB_CAPACITY, certificate, check_overload, separate
    from openvlharness.parsec_vl.research.capacity_objective import validate
    from openvlharness.parsec_vl.research.capacity_parametric import solve
    from openvlharness.parsec_vl.research.capacity_scalar_certificate import issue, verify
    from openvlharness.parsec_vl.research.capacity_windows import prepare
    from openvlharness.parsec_vl.research.causal_capacity import dispatch_policy

    corruptions = []
    jobs, c = FIVE_JOB, FIVE_JOB_CAPACITY
    cert = certificate(jobs, c, separate(jobs, c)["interval"], resource=0, world=0, context={})
    corruptions += [
        ("energy_capacity", lambda: check_overload(cert | {"capacity": c + 1}, jobs, c)),
        ("energy_contribution", lambda: check_overload(cert | {"contributions": cert["contributions"][:-1]}, jobs, c)),
        ("energy_job_window", lambda: check_overload(cert, tuple((k, e, q + 1, p, d) for k, e, q, p, d in jobs), c)),
        ("energy_interval_inverted", lambda: check_overload(cert | {"interval": cert["interval"][::-1]}, jobs, c)),
    ]
    p = shared_witness()
    prep = prepare(p)
    o = validate({"objective": "robust"}, p.model)
    s = solve(prep, o, "W3")
    sc = issue(prep, s, o, "W3")
    corruptions += [
        ("scalar_other_objective", lambda: verify(p, {"objective": "robust", "offset": (1, 0)}, sc, "W3")),
        ("scalar_other_level", lambda: verify(p, {"objective": "robust"}, sc, "W0")),
        ("scalar_kind", lambda: verify(p, {"objective": "robust"}, sc | {"kind": "X"}, "W3")),
        ("scalar_other_model", lambda: verify(replace(p, capacities=(3,)), {"objective": "robust"}, sc, "W3")),
    ]
    pol = dispatch_policy(p, order="critical")
    ic = issue_interval(p, {"objective": "expected"}, pol["starts"])
    corruptions += [
        ("interval_objective_identity", lambda: verify_interval_certificate(p, {"objective": "robust"}, ic)),
        ("interval_lower_raised", lambda: verify_interval_certificate(
            p, {"objective": "expected"}, ic | {"lower": (ic.get("lower") or 0) + 100})),
    ]
    rejected, accepted = 0, []
    for name, fn in corruptions:
        try:
            fn()
            accepted.append(name)
        except (ValueError, KeyError, TypeError, AssertionError):
            rejected += 1
    return {"audit": "H_adversarial_semantic_corruption", "pass": not accepted,
            "corruptions": len(corruptions), "rejected": rejected, "accepted": accepted}


def audit(out):
    out = Path(out)
    stage_status = {}
    for name in STAGES:
        r = rows(out, name)
        stage_status[name] = None if r is None else {"status": r["status"], "errors": r["errors"], "rows": len(r["rows"])}
    results = [stage_status]
    gate = all(v is not None and v["errors"] == 0 for v in stage_status.values())
    for fn in (audit_a, audit_b, audit_c, audit_d, audit_e, audit_f, audit_g, audit_h):
        try:
            r = fn(out)
        except Exception as e:  # noqa: BLE001 - an audit crash is a failure, recorded
            import traceback

            r = {"audit": fn.__name__, "pass": False, "crash": traceback.format_exc()[-2000:]}
        write(out / "audits" / f"{r['audit']}.json", r)
        results.append(r)
        gate = gate and r["pass"]
        print(r["audit"], "PASS" if r["pass"] else "FAIL", flush=True)
    summary = {"stages": stage_status, "audits": {r["audit"]: r["pass"] for r in results[1:]},
               "correctness_gate": "PASSED" if gate else "FAILED"}
    write(out / "audits/summary.json", summary)
    lines = ["# Additional Phase 2 verification", "",
             f"Correctness gate: **{summary['correctness_gate']}**", "", "## Stages", "",
             "| Stage | Status | Errors | Rows |", "|---|---|---:|---:|"]
    for k, v in stage_status.items():
        lines.append(f"| {k} | {v and v['status']} | {v and v['errors']} | {v and v['rows']} |")
    lines += ["", "## Audits", "", "| Audit | Result | Evidence |", "|---|---|---|"]
    for r in results[1:]:
        ev = {k: v for k, v in r.items() if k not in ("audit", "pass", "crash")}
        lines.append(f"| {r['audit']} | {'PASS' if r['pass'] else 'FAIL'} | `{json.dumps(ev, default=str)[:400]}` |")
    (out / "VERIFICATION.md").write_text("\n".join(lines) + "\n")
    print("correctness gate", summary["correctness_gate"])
    return 0 if gate else 1


if __name__ == "__main__":
    raise SystemExit(audit(sys.argv[1]))
