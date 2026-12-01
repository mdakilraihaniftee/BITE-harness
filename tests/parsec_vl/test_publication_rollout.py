"""Validation for bounded conditional rollout, keeping audit logic independent."""

from dataclasses import replace
from random import Random

import pytest

from openvlharness.parsec_vl import conditional_rollout as rollout
from openvlharness.parsec_vl.research.continuation_cases import progressive
from openvlharness.parsec_vl.research.matched_reference import MatchedReference
from openvlharness.parsec_vl.research.publication_cases import factorial, timing_case
from openvlharness.parsec_vl.research.publication_study import BOUNDS, GENERATORS, projected_admission, timing


def test_generators_match_independent_oracle_across_reachable_states():
    rng = Random(8023)
    for index in range(16):
        instance = factorial("analytical", index)
        instance = replace(instance, operations=tuple(replace(op, cost=min(op.cost, i % 3))
                                                       for i, op in enumerate(instance.operations)))
        ref = MatchedReference(instance, invariant=True, adopted=True, supported_guards=True)
        state = ref.initial()
        while not ref.complete(state):
            legal = {b for b in ref.batches(state) if ref.viable_budget(state, b)}
            assert all(set(rollout.BatchSpace(ref, state, simplify=g != "generic").batches(g)) == legal
                       for g in GENERATORS)
            if not legal:
                break
            state = rng.choice(ref.advance(state, rng.choice(sorted(legal))))[1]


@pytest.mark.parametrize("index", range(8))
def test_exact_bounds_and_candidate_order_do_not_change_completed_choice(index):
    ref = MatchedReference(factorial("analytical", index), invariant=True, adopted=True, supported_guards=True)
    state = ref.initial()
    choices = []
    for bound in BOUNDS:
        config = rollout.Planning(seconds=4, bound=bound, order="bound", world_order="mass",
                                  post_decision=True, cache=index % 2 == 0)
        scores = rollout.select(ref, state, config)
        choices.append((scores.batch, scores.predicted_selected))
        for batch in rollout.BatchSpace(ref, state).structured():
            for world in state.support:
                if bound == "none":
                    continue
                true_score = rollout._Continuation(ref, config, float("inf")).world_value(state, batch, world)
                lower = rollout.optimistic_value(ref, state, batch, world, bound)
                assert true_score is None or lower <= true_score
    assert len(set(choices)) == 1


def test_union_delta_zero_penalty_and_generic_equivalence():
    case = progressive()
    ref = MatchedReference(case, adopted=True, invariant=True, supported_guards=True)
    state = ref.initial()
    for batch in rollout.BatchSpace(ref, state).structured():
        for world in state.support:
            value = lambda label: rollout.optimistic_value(ref, state, batch, world, label)
            owed = sum(ref.ops[i].cost for i in ref.required[world] if i not in batch)
            assert value("critical_union") - value("critical_paid") == case.cost_weight * owed
            assert value("resource_generic") == value("resource_union")
    free = ref.view(replace(case, cost_weight=0))
    assert rollout.optimistic_value(free, state, (), 0, "critical_union") == rollout.optimistic_value(
        free, state, (), 0, "critical_paid")


def test_anytime_uses_only_a_completed_incumbent(monkeypatch):
    ref = MatchedReference(progressive(), adopted=True, invariant=True, supported_guards=True)
    state = ref.initial()
    original = rollout._Continuation.world_value
    seen = set()
    base = rollout.base_action(ref, state, rollout.Planning())

    def mocked(self, s, candidate, world):
        if candidate not in seen and len(seen) >= 2:
            raise rollout._Deadline
        seen.add(candidate)
        return original(self, s, candidate, world) if candidate == base else 1

    monkeypatch.setattr(rollout._Continuation, "world_value", mocked)
    decision = rollout.select(ref, state, rollout.Planning(seconds=3, anytime=True))
    assert decision.status == "deadline_retained" and decision.batch != base
    assert decision.predicted_selected == 1
    assert rollout.BatchSpace(ref, state).allows(decision.batch)
    assert rollout.select(ref, state, rollout.Planning(seconds=0, anytime=True)).batch == base


def test_timing_and_projection_have_explicit_scopes():
    report = timing(timing_case(1))
    assert report["rows"]["timing_exact"]["status"] == "EXACT"
    instance = progressive(spare=0)
    ref = MatchedReference(instance, adopted=True, invariant=True, supported_guards=True)
    expected = ref.solve(policy=projected_admission(ref, "expected"))
    robust = ref.solve(policy=projected_admission(ref, "robust"))
    assert expected.metrics.completion <= robust.metrics.completion == 1
