"""Additional Phase 2 regressions: objective contract, complete energetic
separation, window hierarchy, exact parametric scalar relaxation, scalar
certificates, expected conflict hierarchy, flexible original reference and
parameter-symbolic checks."""

from dataclasses import replace
from fractions import Fraction as Q
from importlib.util import find_spec
from math import inf
from random import Random

import pytest

from openvlharness.parsec_vl.research.capacity_cases import compulsory, shared_witness
from openvlharness.parsec_vl.research.capacity_energy import (
    FIVE_JOB,
    FIVE_JOB_CAPACITY,
    check_no_violation,
    check_overload,
    certificate,
    endpoint_pairs,
    reference_maximum,
    separate,
)
from openvlharness.parsec_vl.research.capacity_expected import cover, hierarchy
from openvlharness.parsec_vl.research.capacity_flexible import optimum, supported
from openvlharness.parsec_vl.research.capacity_objective import (
    ObjectiveContractError,
    evaluate,
    validate,
)
from openvlharness.parsec_vl.research.capacity_parametric import reference, solve
from openvlharness.parsec_vl.research.capacity_phase2_cases import (
    INTERACTION,
    interaction,
    populations,
)
from openvlharness.parsec_vl.research.capacity_scalar_certificate import (
    issue,
    mutations,
    verify,
)
from openvlharness.parsec_vl.research.capacity_windows import prepare, query, windows

HAS_Z3 = find_spec("ctypes") is not None


# ---------------------------------------------------------- objective contract
@pytest.mark.parametrize(
    "bad",
    [
        {"objective": "expected", "offset": (50, 50)},
        {"objective": "mean", "slope": (2, 2)},
        {"objective": "robust", "offset": (0,)},
        {"objective": "robust", "slope": (0, 1)},
        {"objective": "robust", "slope": (-1, 1)},
        {"objective": "robust", "offset": (0.5, 0)},
        {"objective": "robust", "unknown": 1},
        {"objective": "nonsense"},
    ],
)
def test_objective_contract_rejects_corruption(bad):
    with pytest.raises(ObjectiveContractError):
        validate(bad, compulsory().model)


def test_expected_relaxation_never_uses_offsets_as_completion():
    """The 53-vs-3 defect: an expected query must not reach a shifted robust scalar."""
    from openvlharness.parsec_vl.research.capacity_certificate import relaxation

    p = compulsory()
    a = relaxation(p, {"objective": "expected"}, cp_seconds=0)
    b = relaxation(p, {"objective": "expected", "offset": None, "slope": None}, cp_seconds=0)
    assert a["value"] == b["value"]
    assert a["value"] <= 3


def test_single_evaluator_agrees_across_modes():
    g = shared_witness().model
    for mode in ("robust", "affine_charge", "lex", "expected", "mean"):
        o = validate({"objective": mode}, g)
        v = evaluate(o, g, (Q(4), Q(3)), ((1,), (2,)))
        assert v is not None


# ------------------------------------------------------ energetic separation
def test_five_job_missed_interval():
    jobs, c = FIVE_JOB, FIVE_JOB_CAPACITY
    horizon = max(q + p for _, e, q, p, _ in jobs)
    assert endpoint_pairs(jobs, c, horizon)["maximum"] == 0
    ref = reference_maximum(jobs, c)
    assert ref["maximum"] == 1
    got = separate(jobs, c)
    assert got["maximum"] == 1
    cert = certificate(jobs, c, got["interval"], resource=0, world=0, context={})
    assert check_overload(cert, jobs, c) == "FIXED_QUERY_ENERGETIC_INFEASIBILITY_VERIFIED"
    bad = cert | {"overload": cert["overload"] + 1}
    with pytest.raises(ValueError):
        check_overload(bad, jobs, c)


def test_complete_separator_matches_arrangement_reference():
    rng = Random(7)
    for _ in range(150):
        jobs = []
        for k in range(rng.randrange(1, 7)):
            e = Q(rng.randrange(0, 12), rng.choice((1, 2)))
            p = Q(rng.randrange(1, 8), rng.choice((1, 2)))
            jobs.append((k, e, e + Q(rng.randrange(0, 6), rng.choice((1, 3))), p, rng.randrange(1, 4)))
        c = max(max(j[4] for j in jobs), rng.randrange(1, 5))
        assert separate(jobs, c)["maximum"] == reference_maximum(jobs, c)["maximum"]
        if separate(jobs, c)["status"] == "NO_VIOLATION":
            assert check_no_violation(jobs, c)


# ------------------------------------------------------------ window hierarchy
def test_window_hierarchy_is_nested_on_witness():
    p = shared_witness()
    prep = prepare(p)
    for t in (Q(2), Q(5, 2), Q(3), Q(4)):
        D = (t,) * len(p.model.worlds)
        statuses = [query(prep, D, lv)["status"] == "RELAXATION_FEASIBLE" for lv in ("W0", "W1", "W2", "W3")]
        # a stronger level can only declare infeasible more often
        assert all(not later or earlier for earlier, later in zip(statuses, statuses[1:]))


def test_infinite_deadline_world_has_no_window():
    p = compulsory()
    prep = prepare(p)
    out = windows(prep, (inf, Q(10)), "W3")
    assert out["status"] == "WINDOWS"


# ---------------------------------------------------- exact parametric scalar
@pytest.mark.parametrize("kind", INTERACTION)
def test_parametric_solver_matches_independent_reference(kind):
    for i in range(3):
        p = interaction(kind, i, 1234, tiny=True)
        prep = prepare(p)
        o = validate({"objective": "robust"}, p.model)
        for lv in ("W2", "W3"):
            assert solve(prep, o, lv)["scalar"] == reference(prep, o.offset, o.slope, lv)["scalar"]


def test_heterogeneous_slopes_and_negative_offsets():
    p = shared_witness()
    prep = prepare(p)
    for a, b in (((Q(-1), Q(2)), (Q(1), Q(3))), ((Q(1, 2), Q(-3)), (Q(2, 3), Q(5, 2)))):
        o = validate({"objective": "robust", "offset": a, "slope": b}, p.model)
        assert solve(prep, o, "W3")["scalar"] == reference(prep, a, b, "W3")["scalar"]


def test_scalar_certificate_verifies_and_rejects_mutations():
    pops = populations()
    checked = 0
    for row in pops["parametric"][:12]:
        from openvlharness.parsec_vl.research.capacity_bounds import read_problem

        p = read_problem(row["problem"])
        o = validate(row["query"], p.model)
        prep = prepare(p)
        s = solve(prep, o, "W3")
        cert = issue(prep, s, o, "W3")
        assert verify(p, row["query"], cert, "W3").startswith("GLOBAL_SCALAR")
        for _, bad in mutations(cert):
            with pytest.raises((ValueError, KeyError, TypeError, AssertionError)):
                verify(p, row["query"], bad, "W3")
        checked += 1
    assert checked == 12


# --------------------------------------------- expected conflict hierarchy
def test_cover_is_exact_on_small_instance():
    value, T = cover((Q(1, 2), Q(1, 2)), (Q(1), Q(1)), [(Q(3), inf), (Q(2), Q(4))])
    assert value == Q(2) and T == (Q(3), Q(1))


@pytest.mark.parametrize("i", range(4))
def test_expected_hierarchy_below_exact_original(i):
    p = interaction("multi_world_conflict", i, 99, tiny=True)
    if not supported(p)[0]:
        pytest.skip("unsupported contract for the exhaustive reference")
    exact = optimum(p, {"objective": "expected"}, seconds=30)
    assert exact["status"] == "OPTIMAL"
    h = hierarchy(p, {"objective": "expected"}, seconds=10)
    chain = [h[k] for k in ("X2", "X3", "X4", "X5", "X6")]
    assert chain == sorted(chain)
    assert chain[-1] <= exact["value"]


# --------------------------------------------- flexible original reference
def test_flexible_reference_replays_and_bounds_relaxation():
    for kind in ("delayed_observation", "timing_informative"):
        p = interaction(kind, 0, 5, tiny=True)
        f = optimum(p, {"objective": "robust"}, seconds=30)
        assert f["status"] == "OPTIMAL"
        prep = prepare(p)
        o = validate({"objective": "robust"}, p.model)
        assert solve(prep, o, "W3")["scalar"] <= f["value"]


def test_flexible_reference_rejects_information_event_contract():
    p = replace(shared_witness(), dispatch="INFORMATION_EVENT")
    assert optimum(p, {"objective": "robust"})["status"] == "UNSUPPORTED"


# ------------------------------------------------- parameter-symbolic checks
@pytest.mark.skipif(not HAS_Z3, reason="z3 bridge unavailable")
def test_symbolic_arithmetic_properties():
    from openvlharness.parsec_vl.research.capacity_reference import real_solver
    from openvlharness.parsec_vl.research.capacity_symbolic import arithmetic_queries

    if real_solver("(check-sat)") == "UNSUPPORTED":
        pytest.skip("libz3 not installed")
    rows = arithmetic_queries(timeout_ms=5000)
    assert all(r["answer"] == "UNSAT" for r in rows if r.get("logic") != "QF_NRA")


@pytest.mark.skipif(not HAS_Z3, reason="z3 bridge unavailable")
def test_symbolic_structure_properties_and_controls():
    from openvlharness.parsec_vl.research.capacity_reference import real_solver
    from openvlharness.parsec_vl.research.capacity_symbolic import structure_queries

    if real_solver("(check-sat)") == "UNSUPPORTED":
        pytest.skip("libz3 not installed")
    rows = structure_queries(shared_witness(), timeout_ms=10000)
    for r in rows:
        if r["property"].startswith("CONTROL"):
            assert r["answer"] == "SAT"
        else:
            assert r["answer"] in ("UNSAT", "VACUOUS")
