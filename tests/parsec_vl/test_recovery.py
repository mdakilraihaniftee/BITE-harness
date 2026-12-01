"""Track D: alternative fulfillment, nonanticipative viability and recovery certificates."""

from dataclasses import replace

import pytest

from openvlharness.parsec_vl.research.recovery import (
    Exact,
    Model,
    enumerate_viable,
    nonanticipativity_witness,
    per_world_affordable,
    verify,
)
from openvlharness.parsec_vl.research.recovery_admission import (
    CertificateAdmission,
    conservative,
    fixed_route,
    hard,
    restrict,
)
from openvlharness.parsec_vl.research.recovery_cases import (
    _min_cost_bruteforce,
    min_cost,
    population,
)
from openvlharness.parsec_vl.research.recovery_study import sequence
from openvlharness.parsec_vl.research.recovery_witnesses import (
    catalogue,
    invalid_certificates,
)

CATALOGUE = catalogue()


def test_mandatory_nonanticipativity_witness():
    w = nonanticipativity_witness()
    assert per_world_affordable(w)[0] == "FEASIBLE"
    assert Exact(w).solve()[0] == "INFEASIBLE"
    assert enumerate_viable(w) is False


@pytest.mark.parametrize("entry", CATALOGUE, ids=lambda e: e[0].name)
def test_analytical_witness_labels(entry):
    inst, exact, per_world, _ = entry
    status, cert = Exact(inst).solve()
    assert status == exact
    assert per_world_affordable(inst)[0] == per_world
    assert enumerate_viable(inst) is (exact == "FEASIBLE")
    if cert is not None:
        assert verify(inst, frozenset(), Model(inst).root_support(), cert)[0]


@pytest.mark.parametrize("case", invalid_certificates(), ids=lambda c: c[0])
def test_verifier_rejects_each_certificate_defect(case):
    _, inst, paid, support, cert, expected = case
    ok, reason, *_ = verify(inst, paid, support, cert)
    if expected is None:
        assert ok
    else:
        assert not ok and expected in reason


DEV = population("development", 36)


@pytest.mark.parametrize("inst", DEV, ids=lambda i: i.name)
def test_exact_agrees_with_independent_enumeration_and_certificates_verify(inst):
    status, cert = Exact(inst).solve()
    assert enumerate_viable(inst) is (status == "FEASIBLE")
    if cert:
        assert verify(inst, frozenset(), Model(inst).root_support(), cert)[0]


@pytest.mark.parametrize("inst", DEV[:18], ids=lambda i: i.name)
def test_min_cost_matches_bruteforce(inst):
    assert all(min_cost(inst, w) == _min_cost_bruteforce(inst, w) for w in range(len(inst.worlds)))


@pytest.mark.parametrize("inst", DEV[:24], ids=lambda i: i.name)
def test_repeated_admission_soundness(inst):
    for seed in range(2):
        for q in sequence(inst, seed)["queries"]:
            viable = q["exact"] == "CERTIFIED_ADMISSIBLE"
            assert q["incremental"] == q["exact"]
            assert q["repair"] == q["exact"]
            assert q["reuse"] != "CERTIFIED_ADMISSIBLE" or viable  # zero false-safe
            assert not viable or q["per_world"]  # per-world is a relaxation


def test_relaxation_and_fixed_route_can_be_false_safe():
    from openvlharness.parsec_vl.research.recovery import ROp, RWorld

    base = nonanticipativity_witness()
    # Add a zero-cost authorised speculative operation z. Admitting z keeps every world
    # individually affordable, yet no nonanticipative recovery exists (§94 structure).
    ops = (*base.ops, ROp("z", cost=0))
    worlds = tuple(RWorld(w.weight, (*w.outcomes, "ok"), w.requirements) for w in base.worlds)
    inst = replace(base, name="witness-z", ops=ops, worlds=worlds)
    m = Model(inst)
    z = 3
    assert Exact(inst).admissible(frozenset(), (0, 1), (z,))[0] == "PROVEN_INADMISSIBLE"
    assert per_world_affordable(inst, frozenset({z}), (0, 1))[0] == "FEASIBLE"  # relaxation false-safe
    assert fixed_route(m, frozenset(), (0, 1), (z,))  # fixed-route reservation false-safe
    assert hard(m, frozenset(), (0, 1), (z,))
    assert not conservative(m, frozenset(), (0, 1), (z,))  # summed union {a,b,q} = 3 > 2
    adm = CertificateAdmission(inst)
    assert adm.initialise(frozenset(), (0, 1)) == "INFEASIBLE"
    assert adm.admit(frozenset(), (0, 1), (z,))[0] != "CERTIFIED_ADMISSIBLE"


def test_certificate_restriction_is_nonanticipative_and_verified():
    w = replace(nonanticipativity_witness(), budget=3, actor_budgets=(3,))
    status, cert = Exact(w).solve()
    m = Model(w)
    restricted = restrict(m, cert, frozenset({0}), (0, 1))
    assert verify(w, frozenset({0}), (0, 1), restricted)[0]
    # After observing q = A only world 0 remains; restriction keeps a terminal.
    assert verify(w, frozenset({0, 1, 2}), (0,), restrict(m, cert, frozenset({0, 1, 2}), (0,)))[0]


def test_limit_is_not_infeasibility():
    inst = DEV[0]
    status, cert = Exact(inst, max_states=1).solve()
    assert status == "LIMIT" and cert is None
    adm = CertificateAdmission(inst, max_states=1)
    adm.cert = None
    label, _ = adm.admit(frozenset(), Model(inst).root_support(), (0,))
    assert label in ("NOT_CERTIFIED", "PROVEN_INADMISSIBLE")
