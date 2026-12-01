"""Track A lower bounds and stronger offline policies: validity witnesses.

Every bound is compared with the exact adopted optimum (and, on tiny cases,
with the independent exhaustive enumerator that shares no transition code).
"""

from dataclasses import replace
from fractions import Fraction
from itertools import islice

import pytest

from openvlharness.parsec_vl.research import headroom as H
from openvlharness.parsec_vl.research.independent import exhaustive
from openvlharness.parsec_vl.research.instances import diagnostic, generated
from openvlharness.parsec_vl.research.matched_reference import invariant_times
from openvlharness.parsec_vl.research.publication_cases import population
from openvlharness.parsec_vl.research.reference import Instance, Operation, Scenario

LIMITS = {"max_states": 200_000, "timeout": 30}


def _cases():
    small = [invariant_times(case) for case in islice(generated(2027, 1, "headroom"), 10)]
    publication = [case for case in islice(population("development"), 12) if len(case.operations) <= 6]
    return [invariant_times(diagnostic(1000)), *small, *publication]


CASES = _cases()


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.name)
def test_every_lower_bound_is_below_the_exact_adopted_optimum(case):
    exact = H.exact_row(H.adopted_ref(case), LIMITS)
    assert exact["status"] == "EXACT"
    optimum = Fraction(exact["objective"])
    analytic = H.analytic_bound(case)
    clair, worlds = H.clairvoyant_bound(case, LIMITS)
    shared = H.root_shared_bound(case, LIMITS, seconds=60)
    assert shared["complete"]
    root = Fraction(shared["value"])
    assert analytic <= clair <= root <= optimum
    assert all(w["status"] == "EXACT" for w in worlds.values())
    private = H.exact_row(H.private_ref(case), LIMITS)
    assert Fraction(private["objective"]) <= optimum


@pytest.mark.parametrize("case", CASES[:6], ids=lambda c: c.name)
def test_root_shared_bound_agrees_with_independent_enumeration(case):
    independent = exhaustive(case, adopted=True, supported_guards=True)
    shared = Fraction(H.root_shared_bound(case, LIMITS, seconds=60)["value"])
    assert independent is not None and shared <= independent


def test_single_deterministic_world_clairvoyant_equals_exact():
    case = next(c for c in CASES if len(c.scenarios) > 1)
    single = replace(case, name="single", scenarios=case.scenarios[:1])
    clair, _ = H.clairvoyant_bound(single, LIMITS)
    exact = Fraction(H.exact_row(H.adopted_ref(single), LIMITS)["objective"])
    private = Fraction(H.exact_row(H.private_ref(single), LIMITS)["objective"])
    assert clair == private == exact


def test_solver_limit_falls_back_to_the_analytic_bound_never_to_an_incumbent():
    case = CASES[0]
    clair, worlds = H.clairvoyant_bound(case, {"max_states": 1, "timeout": 30})
    assert all(w["status"] == "LIMIT" for w in worlds.values())
    assert clair == H.analytic_bound(case)


def test_analytic_bound_hand_computed_witness():
    # Two workers, one pool of capacity 1: a -> b chain plus independent c.
    ops = (Operation("a"), Operation("b", dependencies=(0,)), Operation("c", cost=2))
    case = Instance("witness", "witness", ops, (Scenario(1, (3, 4, 5), ("ok",) * 3),), (1,), 2, 4, (4,), cost_weight=10)
    # Critical path 7, pool workload 12 on capacity 1, total charge 4.
    assert H.analytic_bound(case) == 12 + 10 * 4
    assert Fraction(H.exact_row(H.adopted_ref(case), LIMITS)["objective"]) == 12 + 40


@pytest.mark.parametrize("case", CASES[:8], ids=lambda c: c.name)
def test_two_step_rollout_is_nonanticipative_and_no_worse_than_its_base(case):
    rows = H.offline_policies(case, LIMITS, decision_seconds=30)
    one, two = rows["one_step_generous"], rows["two_step"]
    assert one["deadlines"] == 0 and two["incomplete_decisions"] == 0 and two["inner_deadlines"] == 0
    optimum = Fraction(H.exact_row(H.adopted_ref(case), LIMITS)["objective"])
    assert optimum <= Fraction(two["objective"]) <= Fraction(one["objective"])


def test_two_step_decisions_depend_only_on_observable_state():
    case = CASES[0]
    ref = H.adopted_ref(case)
    two = H.TwoStep(ref, H.OneStep(ref), LIMITS, seconds=30)
    state = ref.initial()
    first = two(state)
    # The policy is a function of the public state: a fresh instance repeats it
    # and the call signature carries no world identity.
    assert H.TwoStep(ref, H.OneStep(ref), LIMITS, seconds=30)(state) == first
    assert state.support == tuple(range(len(case.scenarios)))
