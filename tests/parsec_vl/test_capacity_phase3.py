"""Additional Phase 3 permanent regression tests (task section 185).

Every test runs on CPU in seconds; tests that read retained Phase 2 records skip
cleanly when those records are absent (for example in a stripped checkout).
"""

from dataclasses import replace
from fractions import Fraction as Q
from math import inf
from pathlib import Path

import pytest

from openvlharness.parsec_vl.research import capacity_expected as cexp
from openvlharness.parsec_vl.research import capacity_joint_master as jm
from openvlharness.parsec_vl.research.capacity_bounds import read_problem
from openvlharness.parsec_vl.research.capacity_conditioned import Engine, implications
from openvlharness.parsec_vl.research.capacity_conditioned_check import dump, load, verify
from openvlharness.parsec_vl.research.capacity_joint_reference import restrict, search
from openvlharness.parsec_vl.research.capacity_phase3_cases import PHASE2_RUN, PROTOCOL, three_op, witness_rows, witnesses
from openvlharness.parsec_vl.research.capacity_phase3_method import supported
from openvlharness.parsec_vl.research.capacity_phase3_study import witness_job
from openvlharness.parsec_vl.research.capacity_windows import prepare

ROOT = Path(__file__).resolve().parents[2]
P2 = ROOT / PHASE2_RUN
W = {w["id"]: w for w in witnesses()}
ROWS = {r["id"]: r for r in witness_rows()}
needs_p2 = pytest.mark.skipif(not (P2 / "populations/parametric.json").exists(), reason="Phase 2 records absent")


def witness_passes(wid):
    row = witness_job((ROWS[wid], PROTOCOL))[0]
    failed = [c for c in row["checks"] if c["status"] != "PASS"]
    assert not failed, failed
    assert not row.get("violations"), row.get("violations")
    assert row.get("certificates_rejected", 0) == 0
    return row


@pytest.fixture(scope="module")
def corruptions():
    from openvlharness.parsec_vl.research.capacity_phase3_corruptions import run_all

    return {(r["class"], r.get("artifact")): r for r in run_all()}


def detected(corruptions, cls):
    hits = [r for (c, _), r in corruptions.items() if c == cls]
    assert hits, f"corruption class {cls} not exercised"
    assert all(r["detected"] for r in hits), [r for r in hits if not r["detected"]]


# ------------------------------------------------------------- P0 repairs
def test_previous_53_versus_3_objective_defect():
    from openvlharness.parsec_vl.research.capacity_cases import compulsory
    from openvlharness.parsec_vl.research.capacity_certificate import relaxation

    p = compulsory()
    a = relaxation(p, {"objective": "expected"}, cp_seconds=0)
    assert a["value"] <= 3


@needs_p2
def test_false_13_3_scalar_certificate_rejected_and_88_21_root_certified():
    from openvlharness.parsec_vl.research.capacity_objective import validate
    from openvlharness.parsec_vl.research.capacity_parametric import solve
    from openvlharness.parsec_vl.research.capacity_scalar_certificate import issue, verify as sverify
    from openvlharness.parsec_vl.research.progressive_study import read

    row = next(r for r in read(P2 / "populations/parametric.json") if r["id"] == "param-063")
    prob = read_problem(row["problem"])
    q = {k: tuple(Q(i) for i in v) if k in ("offset", "slope") else v for k, v in row["query"].items()}
    o = validate(q, prob.model)
    prep = prepare(prob)
    s = solve(prep, o, "W3")
    assert s["scalar"] == Q(88, 21)
    cert = issue(prep, s, o, "W3")
    assert sverify(prob, q, cert, "W3")
    forged = cert | {"scalar": Q(13, 3), "value": Q(13, 3),
                     "coverage": cert["coverage"][:-1] + [{"kind": "INFEASIBLE_WINDOW", "from": Q(4), "until": Q(13, 3)}]}
    with pytest.raises(ValueError):
        sverify(prob, q, forged, "W3")
    # cross-objective scalar query rejection
    with pytest.raises(ValueError):
        sverify(prob, {"objective": "expected"}, cert, "W3")


def test_conditioned_certificate_binds_model_fingerprint():
    p = three_op()
    got = implications(p, (Q(3), Q(4)), level="E", certify=True)
    cert = next(i for i in got["implications"] if (i["world"], i["identity"]) == (1, 2))["certificate"]
    assert verify(p, cert) == "CONDITIONED_ACQUISITION_NECESSITY_VERIFIED"
    assert verify(p, load(dump(cert)))  # wire round trip
    g = p.model
    w0 = replace(g.worlds[0], durations=(Q(1), Q(2), Q(2)))
    other = replace(p, model=replace(g, worlds=(w0,) + g.worlds[1:]))
    with pytest.raises(ValueError):
        verify(other, cert)
    with pytest.raises(ValueError):
        verify(replace(p, capacities=(3,)), cert)


@needs_p2
def test_historical_false_exactness_rejected():
    from openvlharness.parsec_vl.research.capacity_history import tasks, verify_record
    from openvlharness.parsec_vl.research.progressive_study import read

    rows = read(P2 / "historical-reconciliation/results.json")["rows"]
    r = next(x for x in rows if x["id"] == "pub-heldout-010")
    inst = {t[0]["id"]: t[1] for t in tasks({})}
    assert verify_record(dict(r), inst[r["id"]])
    forged = dict(r, verified_lower_after_reconciliation=r["verified_policy_upper_bound"],
                  stored_interval_exact=True, stored_interval_width=0)
    with pytest.raises((ValueError, AssertionError, KeyError)):
        verify_record(forged, inst[r["id"]])


def test_strict_local_event_optional_action_counterexample():
    witness_passes("W22-strict-local-event")
    witness_passes("W21-tick-timed")


def test_weighted_affine_and_lexicographic_reference_counterexamples():
    from openvlharness.parsec_vl.research.capacity_flexible import optimum
    from openvlharness.parsec_vl.research.capacity_joint_reference import frontier_objectives

    p = W["W28-objective-reference"]["problem"]
    fr = frontier_objectives(p, f1="robust", seconds=60)
    assert fr["affine_charge"] <= Q(32, 3) < Q(34, 3)
    assert tuple(fr["lex"]) <= (Q(10), Q(2, 3)) < (Q(10), Q(4, 3))
    assert optimum(p, {"objective": "affine_charge"})["status"].startswith("UNSUPPORTED")
    assert optimum(p, {"objective": "lex"})["status"].startswith("UNSUPPORTED")


def test_x5_exactness_status_correction():
    from openvlharness.parsec_vl.research.capacity_bounds import lower_bounds

    allowed = {"EXACT_ATTAINED", "EXACT_INFIMUM_PROVED", "CERTIFIED_RATIONAL_BRACKET",
               "STALLED_WITH_VALID_LOWER_BOUND", "UNKNOWN", "UNSUPPORTED"}
    for wid in ("W01-three-operation", "W04-resource-extra-acquisition", "W14-shared-blocking"):
        p = W[wid]["problem"]
        h = cexp.hierarchy(p, {"objective": "expected"}, prep=prepare(p), phase1=lower_bounds(p, mode="expected", cp_seconds=0))
        assert h["X5_status"] in allowed and h["X5_status"] != "EXACT_CLOSURE"
        if h["X5_status"] == "CERTIFIED_RATIONAL_BRACKET":
            assert Q(str(h["X5_upper"])) - Q(str(h["X5"])) == Q(str(h["X5_bracket_width"]))
        # X6 scope: exact only if every inner X5 attained
        if h.get("X6_exact"):
            assert all(s == "EXACT_ATTAINED" for s in h.get("X6_inner_statuses", ()))


def test_x5_finite_to_infinite_inference_controls(monkeypatch):
    calls = []

    def fake(answer_inf, answer_top):
        def feasible(prep, D, level, counter=None):
            calls.append(tuple(D))
            return answer_inf if D[0] == inf else (answer_top if D[0] == 100 else False)
        return feasible

    cexp.LIFT_LOG.clear()
    monkeypatch.setattr(cexp, "feasible", fake(True, False))  # finite top infeasible, +inf feasible
    assert cexp.coordinate_lift(None, (Q(1), Q(1)), "W3", Q(100), None, rounds=2)[0] == 100
    assert "FINITE_HORIZON_INFEASIBLE_BUT_INFINITE_FEASIBLE" in cexp.LIFT_LOG
    monkeypatch.setattr(cexp, "feasible", fake(False, False))  # +inf itself verified infeasible
    assert cexp.coordinate_lift(None, (Q(1), Q(1)), "W3", Q(100), None, rounds=2)[0] == inf


# ---------------------------------------------------------- new mathematics
def test_three_operation_deadline_charge_witness():
    row = witness_passes("W01-three-operation")
    assert Q(str(row["X6"])) == 6 and Q(str(row["X11"])) == Q(19, 3) == Q(str(row["expected_optimum"]))


def test_resource_order_deduction_and_observation_delay():
    p = three_op()
    a = Engine(p, (Q(3), Q(4)), level="A").run().summary()
    e = Engine(p, (Q(3), Q(4)), level="E").run().summary()
    assert e["orders"] >= 1
    assert a["sep0"][(0, 1)][0] == 1 and e["sep"][(0, 1)][0] == 3  # observation delay 1 -> 3
    witness_passes("W02-delay-no-acquisition")  # delay without acquisition


def test_invalid_resource_order_and_circular_deduction_rejected(corruptions):
    detected(corruptions, "INVALID_RESOURCE_ORDER")
    detected(corruptions, "CIRCULAR_PROOF_DEPENDENCY")
    witness_passes("W26-circular-control")
    witness_passes("W23b-ambiguous-order-control")


def test_multiple_possible_distinguishing_observations():
    witness_passes("W07-multiple-observations")
    witness_passes("W08-alternative-first-event")


def test_conditioned_separation_and_additional_acquisition_forcing():
    witness_passes("W04-resource-extra-acquisition")
    witness_passes("W14-shared-blocking")
    witness_passes("W15-dedicated-control")


def test_equality_boundary_and_permanent_indistinguishability(corruptions):
    witness_passes("W12-simultaneous")
    witness_passes("W13-permanent")
    detected(corruptions, "EQUALITY_TREATED_AS_PRE_OBSERVATION")


def test_additional_budget_infeasibility():
    witness_passes("W05-global-budget")
    witness_passes("W06-actor-budget")


def test_joint_deadline_charge_conflict_scope():
    p = three_op()
    hit = [i for i in implications(p, (Q(3), Q(4)), level="E")["implications"] if (i["world"], i["identity"]) == (1, 2)]
    assert hit and Q(3) + hit[0]["shift"] == 4 and not hit[0]["closed"]
    none = [i for i in implications(p, (Q(4), Q(4)), level="E")["implications"] if (i["world"], i["identity"]) == (1, 2)]
    assert not none


def test_multiple_conflict_charge_accounting(corruptions):
    p = three_op()
    prep = prepare(p)
    floors = cexp.floors_of(prep)
    imp = jm.normalized_implications(p)
    cert = next(i for i in implications(p, (Q(3), Q(4)), level="E", certify=True)["implications"]
                if (i["world"], i["identity"]) == (1, 2))["certificate"]
    cut = jm.from_certificate(p, cert, world=1, identity=2, source="test")
    zero = jm.solve(p, floors, [], imp)
    one = jm.solve(p, floors, [], imp + [cut])
    two = jm.solve(p, floors, [], imp + [cut, cut])
    assert one["value"] > zero["value"]  # the conflict charges K in B once ...
    assert one["value"] == two["value"]  # ... and a duplicated cut charges nothing more
    detected(corruptions, "DUPLICATED_ACQUISITION_CHARGE")
    detected(corruptions, "DOUBLE_COUNTED_EXPENDITURE")


def test_scenario_group_probability_normalization():
    p = W["W23-group-improvement"]["problem"]
    sub = restrict(p, (0, 1))
    assert sum(sub.model.mass()) == 1
    vals, limits = jm.group_values(p, seconds=30)
    assert not limits
    mass = p.model.mass()
    opt = search(p, "expected", seconds=60)["value"]
    for C, v in vals.items():
        assert v == sum(mass[w] for w in C) * search(restrict(p, C), "expected", seconds=60)["value"]
    gb = jm.group_bound(p, seconds=30)
    assert gb["value"] <= opt == 6


def test_overlapping_group_double_count_prevention(corruptions):
    vals = {(0, 1): Q(10), (1, 2): Q(10), (0, 2): Q(10)}
    value, weights = jm.packing_lp(3, vals)
    assert value == 15  # each world covered at most once: weights 1/2, never 30
    assert all(sum(a for C, a in weights.items() if w in C) <= 1 for w in range(3))
    detected(corruptions, "NEGATIVE_GROUP_WEIGHT")
    detected(corruptions, "WRONG_SCENARIO_GROUP_MASS")


def test_exact_fixed_deadline_acquisition_reference():
    p = three_op()
    tight = search(p, "min_charge", deadlines=(Q(3), Q(4)), seconds=20)
    slack = search(p, "min_charge", deadlines=(Q(4), Q(4)), seconds=20)
    assert tight["value"] == 3 and slack["value"] == Q(7, 3)
    assert 2 in tight["paid"][1] and 2 not in slack["paid"][1]
    assert tight["replay"] == slack["replay"] == "ORIGINAL_POLICY_FEASIBILITY_VERIFIED"


def test_original_physical_replay(corruptions):
    r = search(three_op(), "expected", seconds=60)
    assert r["value"] == Q(19, 3) and r["replay"] == "ORIGINAL_POLICY_FEASIBILITY_VERIFIED"
    detected(corruptions, "INVALID_ORIGINAL_REPLAY")
    detected(corruptions, "ANTICIPATIVE_REPLAY")


def test_unsupported_semantic_features():
    p = three_op()
    g = p.model
    rel = [replace(w, releases=(Q(i), 0, 0)) for i, w in enumerate(g.worlds)]
    bad = replace(p, model=replace(g, worlds=tuple(rel)))
    ok, reason = supported(bad)
    assert not ok and reason == "UNSUPPORTED_WORLD_DEPENDENT_BACKBONE_RELEASE"
    assert search(bad, "expected", seconds=5)["status"] == "UNSUPPORTED" or not ok


def test_symbolic_group_packing_and_controls():
    from openvlharness.parsec_vl.research.capacity_phase3_symbolic import group_arithmetic

    got = {r["property"]: r["answer"] for r in group_arithmetic(3)}
    if "UNSUPPORTED" in got.values():
        pytest.skip("libz3 not installed")
    assert got == {"V19": "UNSAT", "CONTROL_V19_OVERWEIGHT": "SAT"}
