"""Regression witnesses for scoped scheduling and recovery certificates."""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location

import pytest

from openvlharness.parsec_vl.research.closeout import perfect_information, price_bounds, replay
from openvlharness.parsec_vl.research.headroom import adopted_ref
from openvlharness.parsec_vl.research.independent import exhaustive
from openvlharness.parsec_vl.research.matched_reference import MatchedReference
from openvlharness.parsec_vl.research.recovery import Exact, Operational, RInstance, ROp, RWorld, verify
from openvlharness.parsec_vl.research.reference import Instance, Operation, Scenario

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/icaps_headroom_analysis.py"
SPEC = spec_from_file_location("headroom_aggregate", SCRIPT)
ANALYSIS = module_from_spec(SPEC)
SPEC.loader.exec_module(ANALYSIS)


def test_extended_adopted_optimum_is_both_endpoints():
    archive = {"rows": {"base": {"completion": 1, "status": "EVALUATED", "objective_fraction": "10",
                                 "objective_ms": 10}, "clairvoyant": {"status": "EXACT", "objective_fraction": "2"}}}
    bounds = {"analytic": "3", "clairvoyant": "4", "root_shared": {"value": None}, "worlds": {},
              "adopted_extended": {"status": "EXACT", "objective": "8"},
              "private_extended": {"status": "EXACT", "objective": "5"}}
    offline = {"two_step": {"status": "LIMIT", "objective": "6"},
               "one_step_generous": {"status": "SAMPLED", "objective": "1"},
               "clairvoyant": {"status": "EVALUATED", "objective": "2"}}
    low, _, _, exact = ANALYSIS.lower_bound(bounds, archive)
    assert low == exact == 8
    assert ANALYSIS.upper_bound(archive, offline, exact) == (8, "adopted_exact")
    bounds["adopted_extended"]["status"] = "LIMIT"
    low, _, _, exact = ANALYSIS.lower_bound(bounds, archive)
    assert low == 5 and exact is None
    assert ANALYSIS.upper_bound(archive, offline, exact) == (10, "base")


def branching(duration=8):
    ops = (Operation("required_probe"), Operation("a", when=((0, "a"),), speculative=True),
           Operation("b", when=((0, "b"),), speculative=True))
    return Instance("price", "witness", ops, (
        Scenario(1, (duration, 4, 4), ("a", "ok", "ok")),
        Scenario(1, (duration, 4, 4), ("b", "ok", "ok")),
    ), (2,), 2, 2, (2,), cost_weight=3)


def endpoints(case):
    exact = adopted_ref(case).solve()
    na = exact.metrics.objective(case)
    assert exhaustive(case, adopted=True, supported_guards=True) == na
    pi, upper, _ = perfect_information(case, {}, max_states=5000, timeout=2)
    assert pi == upper
    return na, pi


def test_positive_price_and_required_observation_cost():
    na, pi = endpoints(branching())
    assert (na, pi) == (18, 14)  # both physical identities are paid even with the world known
    assert price_bounds(na, na, pi, pi) == (4, 4)
    assert price_bounds(na, na + Fraction(1, 100), pi, pi) == (4, Fraction(401, 100))


def test_zero_price_does_not_remove_the_required_probe():
    case = branching()
    case = replace(case, operations=tuple(replace(op, speculative=False) for op in case.operations))
    assert endpoints(case) == (18, 18)
    assert price_bounds(18, 18, 18, 18) == (0, 0)


def test_timing_and_survival_are_observed_before_a_required_probe_finishes():
    case = branching()
    ops = (Operation("timing"), *tuple(replace(op, when=tuple((i + 1, v) for i, v in op.when))
                                       for op in case.operations))
    first, second = case.scenarios
    case = replace(case, operations=ops, workers=3, capacities=(3,), budget=3, actor_budgets=(3,), scenarios=(
        replace(first, durations=(1, *first.durations), outcomes=("ok", *first.outcomes)),
        replace(second, durations=(11, *second.durations), outcomes=("ok", *second.outcomes)),
    ))
    with pytest.raises(ValueError, match="world-invariant"):
        adopted_ref(case)
    ref = MatchedReference(case, supported_guards=True, adopted=True)
    solution = ref.solve(retain_policy=True)
    assert solution.metrics.objective(case) == exhaustive(case, adopted=True, supported_guards=True)
    assert replay(case, solution.policy.__getitem__)[0] == solution.metrics.objective(case)


def recovery_case():
    return RInstance("limit-witness", (ROp("cheap", cost=1, duration=1), ROp("expensive", cost=1, duration=8)),
                     (RWorld(1, ("ok", "ok"), (((0,), (1,)),)),), 2, (2,))


@pytest.mark.parametrize(("unknown_action", "expected"), [(0, (None, "LIMIT")), (1, (1.0, "EXACT"))])
def test_viability_limit_can_only_be_skipped_with_a_valid_dominance_bound(monkeypatch, unknown_action, expected):
    problem = Operational(recovery_case(), cost_weight=0)
    delegate = problem.viability.solve
    monkeypatch.setattr(problem.viability, "solve",
                        lambda paid, support: ("LIMIT", None) if paid == {unknown_action} else delegate(paid, support))
    assert problem.optimum() == expected


def test_recovery_public_state_rejects_hidden_world_and_duplicate_dispatch():
    instance = recovery_case()
    instance = replace(instance, worlds=2 * instance.worlds)
    terminal = {"action": None, "support": [0]}
    assert Exact(instance).solve({0}, (0,)) == ("INVALID_INPUT", None)
    assert not verify(instance, {0}, (0,), terminal)[0]
    assert Exact(instance).admissible((), (0, 1), (0, 0)) == ("INVALID_INPUT", None)


def test_paid_budget_validated_before_a_terminal_goal_in_every_coordinate():
    instance = recovery_case()
    cert = {"action": None, "support": [0]}
    for case in (replace(instance, budget=0), replace(instance, actor_budgets=(0,))):
        assert Exact(case).solve({0}) == ("INVALID_INPUT", None)
        assert Operational(case).optimum({0}) == (None, "INVALID_INPUT")
        assert not verify(case, {0}, (0,), cert)[0]


def test_guarded_control_has_no_speculative_duration_statistic():
    from openvlharness.parsec_vl.research.final_study import _design

    case = branching()
    case = replace(case, operations=tuple(replace(op, speculative=False) for op in case.operations))
    assert _design(case)["early_to_optional_duration"] is None


def test_fixed_obligation_union_and_mandatory_only_corollary_exhaustively():
    from itertools import combinations
    from openvlharness.parsec_vl.research.admission import slack

    ref = adopted_ref(branching())
    state = ref.initial()
    root = set(ref.required[0]) & set(ref.required[1])
    assert slack(ref, state, ()) >= 0
    for n in range(len(root) + 1):
        for batch in combinations(sorted(root), n):
            assert slack(ref, state, batch) == slack(ref, state, ())
    for size in range(len(ref.ops) + 1):
        for batch in combinations(range(len(ref.ops)), size):
            safe = all(all(used <= cap for used, cap in zip(ref.vector(tuple(set(batch) | set(ref.required[w]))),
                                                            ref.budgets)) for w in state.support)
            assert ref.viable_budget(state, batch) == safe
