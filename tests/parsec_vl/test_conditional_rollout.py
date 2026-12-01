"""Validate the conditional action class, pruning, rollout and host execution."""

from dataclasses import replace
from random import Random

import pytest

from openvlharness.multi_agent.budget import BudgetManager
from openvlharness.parsec_vl.conditional_rollout import BatchSpace, Planning, optimistic_value, select
from openvlharness.parsec_vl.montecarlo import PlanEvaluator
from openvlharness.parsec_vl.research.continuation_cases import progressive
from openvlharness.parsec_vl.research.continuation_fixture import extended, fixture_specs
from openvlharness.parsec_vl.research.independent import exhaustive
from openvlharness.parsec_vl.research.matched_reference import MatchedReference, invariant_times
from openvlharness.parsec_vl.research.reference import FAIL, Instance, Operation, Scenario


def test_private_chains_change_the_exact_optimum():
    case = progressive("private", "reusable", durations=(1, 5, 5, 5), spare=2)
    case = replace(case, scenarios=tuple(replace(s, durations=(1, 5, 5, 5, 5)) for s in case.scenarios))
    private = MatchedReference(case, invariant=True, supported_guards=True)
    adopted = MatchedReference(case, invariant=True, supported_guards=True, adopted=True)
    p, a = private.solve(), adopted.solve()
    assert p.metrics.objective(case) <= a.metrics.objective(case)
    for ref, result in ((private, p), (adopted, a)):
        assert exhaustive(case, adopted=ref.adopted, supported_guards=True) == result.metrics.objective(case)


def test_completion_times_reveal_only_in_timing_informative_class():
    probes = (Operation("hint", must_succeed=False), Operation("next", pool=1, must_succeed=False),
              Operation("left", pool=1, speculative=True, when=((1, "ok"),)))
    worlds = (Scenario(1, (2, 5, 3), ("ok", FAIL, "ok")), Scenario(1, (3, 5, 3), ("ok", "ok", "ok")))
    case = Instance("timing", "control", probes, worlds, (1, 2), 3, 3, (3,))
    timing = MatchedReference(case)
    assert {s.support for _, s in timing.advance(timing.initial(), (0, 1))} == {(0,), (1,)}
    with pytest.raises(ValueError, match="world-invariant"):
        MatchedReference(case, invariant=True)
    invariant = MatchedReference(invariant_times(case), invariant=True)
    [(probability, state)] = invariant.advance(invariant.initial(), (0, 1))
    assert state.support == (0, 1) and probability == 1


def test_structured_batches_equal_exhaustive_with_zero_and_weighted_costs():
    rng = Random(11637)
    for iteration in range(32):
        case = progressive(f"test-{iteration}", "actor_tight", spare=iteration % 3, units=False)
        ops = tuple(replace(op, cost=rng.randrange(0, op.cost + 1)) for op in case.operations)
        case = replace(case, operations=ops)
        ref = MatchedReference(case, invariant=True, adopted=bool(iteration % 2), supported_guards=True)
        state = ref.initial()
        while not ref.complete(state):
            exhaustive_batches = {batch for batch in ref.batches(state) if ref.viable_budget(state, batch)}
            assert set(BatchSpace(ref, state).structured()) == exhaustive_batches
            assert set(BatchSpace(ref, state).conventional()) == exhaustive_batches
            assert not BatchSpace(ref, state).allows((0, 0))
            if not exhaustive_batches:
                break
            state = rng.choice(ref.advance(state, min(exhaustive_batches)))[1]


def test_rollout_includes_base_and_bound_preserves_the_decision():
    case = progressive()
    ref = MatchedReference(case, adopted=True, invariant=True, supported_guards=True)
    settings = Planning(seconds=2, base="lookahead")

    def decision(state, config):
        return select(ref, state, config)

    base = ref.solve(policy=lambda s: decision(s, replace(settings, evaluate=False)).batch)
    rollout = ref.solve(policy=lambda s: decision(s, settings).batch)
    assert rollout.metrics.objective(case) <= base.metrics.objective(case)
    root = ref.initial()
    canonical = decision(root, replace(settings, generator="conventional"))
    bounded = decision(root, replace(settings, bounds=True))
    assert bounded.batch == canonical.batch
    assert bounded.predicted_selected == canonical.predicted_selected
    assert bounded.worlds_evaluated <= canonical.worlds_evaluated
    assert decision(root, replace(settings, seconds=0)).batch == canonical.base
    solution = ref.solve()
    for world in root.support:
        clairvoyant = ref.solve(support=(world,))
        lower = min(optimistic_value(ref, root, batch, world) for batch in BatchSpace(ref, root).structured())
        assert lower <= clairvoyant.metrics.objective(case)
    assert ref.clairvoyant().objective(case) <= solution.metrics.objective(case)


def test_common_random_numbers_match_across_worker_counts():
    ref = MatchedReference(progressive(), adopted=True, invariant=True, supported_guards=True)
    settings = Planning(samples=31, seed=934, seconds=10)
    expected = select(ref, ref.initial(), settings)
    with PlanEvaluator(processes=2) as pool:
        pool.start()
        result = select(ref, ref.initial(), settings, evaluator=pool)
    assert result.status == "sampled"
    assert result.batch == expected.batch
    assert result.predicted_selected == expected.predicted_selected


def test_runtime_runs_shared_rollout_and_adopts_one_tool_call(tmp_path):
    spec = next(row for row in fixture_specs() if row["name"] == "v2-fixture-artifact-2")
    run = extended(tmp_path, spec, "rollout", planning=Planning(seconds=0.1, bounds=True))
    assert run["status"] == "completed"
    assert any(event["event"] == "rollout_decision" and event["evaluated"] > 0 for event in run["events"])
    assert run["bound_text"]["right_actor"] == {"right_read": "EXIT 42"}
    assert len([row for row in run["tasks"] if row["metadata"]["action_id"] == "right"]) == 1
    assert not any(ref.startswith("tool_generated") for ref in run["actor_registries"]["left_actor"])


def test_snapshot_is_revalidated_after_unrelated_reservation():
    events = []
    ledger = BudgetManager({"tool_calls": 2}, {}, lambda a, t, p, **kw: events.append(p))
    ops = {"need": ("actor", 1), "optional": ("actor", 1)}
    assert ledger.begin_tool_contract("snapshot", ops, {0: frozenset({"need"})}, frozenset(ops))
    before = ledger.tool_budget_view("snapshot")
    assert ledger.reserve("unrelated", "tool_calls").granted
    denied = ledger.reserve("actor", "tool_calls", contract_token="snapshot", operation="optional",
                            snapshot_revision=before.revision)
    assert not denied.granted and denied.reason == "contingent_budget"
    assert events[-1]["snapshot_stale"]
    assert before.global_capacity == 2 and ledger.tool_budget_view("snapshot").global_capacity == 1
    ledger.end_tool_contract("snapshot")
