"""Phase 4 permanent regressions for C-11 ... C-17 (see capacity_phase4_checks)."""

from fractions import Fraction as Q

import pytest

from openvlharness.parsec_vl.research import capacity_phase4_checks as C


def _all_ok(rows):
    bad = [r for r in rows if not r["ok"]]
    assert not bad, bad


def test_deadline_requires_mandatory_membership():
    from openvlharness.parsec_vl.research.capacity_conditioned_check import verify

    p, _, forged = C.forged_w03()
    with pytest.raises(ValueError, match="DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP"):
        verify(p, forged)


def test_deadline_controls():
    rows = C.deadline_controls()
    assert len(rows) == 10
    _all_ok(rows)


def test_master_13_over_2_regression():
    rows = {r["id"]: r for r in C.master_regression()}
    _all_ok(rows.values())
    assert rows["normal-master-valid"]["master"] == "11/2" == rows["normal-master-valid"]["opt"]
    assert rows["frozen-cut-would-be-invalid"]["master"] == "13/2"


def test_conversion_matrix():
    rows = C.conversion_matrix()
    _all_ok(rows)
    accepted = {(r["family"], r["interface"]) for r in rows if r["got"] == "ACCEPTED"}
    assert all(f in ("conditional-purchase", "unconditional-purchase", "infeasibility", "budget-infeasibility")
               for f, _ in accepted)
    for fam in ("earliest", "latest", "separation", "resource-order"):
        assert not any(f == fam for f, _ in accepted)


def test_reference_controls():
    _all_ok(C.reference_controls())


def test_required_optional_counterexample():
    from openvlharness.parsec_vl.research.capacity_joint_reference import search
    from openvlharness.parsec_vl.research.capacity_phase3_cases import op, problem, world

    p = problem("require-optional", [op("H", 0), op("X", 1)], [world(1, {0}, (2, 1), ("x", "x"))], {0}, (2,),
                [(1,), (1,)])
    r = search(p, "min_charge", deadlines=(Q(2),), require=((0, 1),))
    assert r["status"] == "OPTIMAL" and r["value"] == 1 and r["completion"] == (Q(2),)
    assert r["replay"] == "ORIGINAL_POLICY_FEASIBILITY_VERIFIED"


def test_budget_regression():
    _all_ok(C.budget_regression())


def test_numeric_regression():
    _all_ok(C.numeric_regression())


def test_semantic_controls():
    _all_ok(C.semantic_controls())


def test_capability_ledger_consistent():
    from openvlharness.parsec_vl.research.capacity_semantics import CAPABILITIES

    info = CAPABILITIES["INFORMATION_EVENT dispatch"]
    assert info["exact_reference"] == "REJECTED" and info["conditioned_checker"] == "NECESSARY"
    assert all(v == "REJECTED" for v in CAPABILITIES["zero or negative durations (A7)"].values())
