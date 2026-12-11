from dataclasses import replace
from fractions import Fraction
from math import inf
from types import SimpleNamespace

import pytest

from openvlharness.parsec_vl.agentic.commit_late import (
    CommitLatePolicy,
    deadline_seconds,
    duration_seconds,
    timed_problem,
    verify_witness,
)
from openvlharness.parsec_vl.agentic.duration_profile import (
    DurationProfile,
    Timing,
    grouped_split,
)
from openvlharness.parsec_vl.agentic.investigations import (
    Action,
    Investigation,
    World,
    topological,
)
from openvlharness.parsec_vl.agentic.live_tools import run_live
from openvlharness.parsec_vl.agentic.policies import BASELINES
from openvlharness.parsec_vl.agentic.replay import ReplaySettings, run
from openvlharness.parsec_vl.agentic.timed_reference import (
    constrained_reference,
    operating_points,
)
from openvlharness.parsec_vl.agentic.world_complete import evaluate_worlds
from openvlharness.parsec_vl.research.causal_capacity import verify_policy


def investigation(actions, worlds=None):
    return Investigation("diagnostic", "diagnostic", "conditional", "human_diagnostic", {}, "", actions,
                         worlds or [World("only", 1, {})])


def action(name, pool, duration, **options):
    return Action(name, "Visual_Grounding_Tool" if options.get("probe") else "Zoom_In_Tool",
                  {}, pool=pool, estimate=duration, **options)


def model(inv, settings):
    return timed_problem(inv, {a.id: a.estimate for a in inv.actions}, capacities=settings.capacities,
                         workers=settings.workers, per_worker=settings.per_worker_cap, budget=settings.budget_cap)


def table(inv, rows):
    return tuple(tuple(row.get(aid, inf) for aid in topological(inv)) for row in rows)


@pytest.fixture
def insurance_case():
    inv = investigation([
        action("p", "observation", 3, probe=True, expect="detections", charge=2),
        action("k", "insurance", 4, guards=(("p", "ok"),), speculative_ok=True, charge=3),
        action("z", "ordinary", 6, charge=2),
    ], [World("found", 1, {"p": "ok"}), World("absent", 2, {"p": "failed"})])
    settings = ReplaySettings({"observation": 1, "insurance": 1, "ordinary": 1}, 3, None,
                              budget_cap=7, deadline=6.5)
    return inv, settings


@pytest.mark.parametrize("observed_at", [1.5, 2.0, 3.0])
def test_early_negative_cancels_and_late_probe_purchases_at_verified_timer(insurance_case, observed_at):
    inv, settings = insurance_case
    result = run(inv, BASELINES["B8"], settings, world=1, durations={"p": observed_at, "z": 6, "k": 4})
    assert result["status"] == "COMPLETED"
    buy = [e for e in result["timeline"] if e["action"] == "k"]
    assert result["cost"]["committed_credits"] == (7 if observed_at > 2 else 4)
    if observed_at <= 2:
        assert not buy
        assert result["scheduling"]["timed"]["cancelled_reservations"] == 1
    else:
        assert buy[0]["start"] == 2 and buy[0]["speculative"]
    assert result["decisions"][0]["reservation"] == 7
    assert result["decisions"][0]["reservation_after_dispatch"] == 3
    assert result["resources"]["capacity_violations"] == 0


def test_slack_and_world_complete_cost_with_declared_weights(insurance_case):
    inv, settings = insurance_case
    result = evaluate_worlds(inv, BASELINES["B8"], replace(settings, deadline=8),
                             durations={"p": 3, "k": 4, "z": 6})
    assert result["robust_deadline_met"] and result["budget_respected_all_worlds"]
    assert result["expected_paid_credits"] == 5
    assert result["expected_unnecessary_credits"] == 0
    assert {row["scheduling"]["timed_mode"] for row in result["worlds"]} == {"VERIFIED_WAITING"}


def test_infeasibility_scope_and_duration_overrun(insurance_case):
    inv, settings = insurance_case
    duration = {"p": 3.1, "k": 4, "z": 6}
    result = run(inv, BASELINES["B8"], settings, world=1, durations=duration)
    assert result["scheduling"]["witness_status"] == "DURATION_ENVELOPE_VIOLATED"
    assert result["budget_respected"]
    result = run(inv, BASELINES["B8"], replace(settings, budget_cap=6), world=0, durations=duration)
    assert result["scheduling"]["witness_status"] == "PROVEN_INFEASIBLE"
    assert result["budget_respected"]
    result = run(inv, BASELINES["B8"], replace(settings, deadline=5.9, extra={"witness_durations_s": duration}),
                 world=0, durations=duration)
    assert result["scheduling"]["witness_status"] == "FEASIBILITY_UNKNOWN"


def test_retries_are_charged_and_cannot_starve_the_hard_cap(insurance_case):
    inv, settings = insurance_case
    result = run(inv, BASELINES["B8"], replace(settings, fail_first_attempt=frozenset({"p"})), world=0,
                 durations={"p": 3, "k": 4, "z": 6})
    assert result["cost"]["committed_credits"] <= 7
    assert result["cost"]["failed_credits"] == 2
    assert result["scheduling"]["witness_status"] == "RETRY_REQUIRED"
    assert not result["evidence_complete"]
    assert result["cost"]["retry_credits"] == sum(e["charge"] for e in result["timeline"] if e["attempt"] > 1)


def test_nonmonotone_safe_start_and_joint_capacity():
    inv = investigation([action("ready", "clock", 1), action("critical", "tool", 1, depends_on=("ready",)),
                         action("tail", "clock", 1, depends_on=("critical",)), action("optional", "tool", 1)])
    problem = model(inv, ReplaySettings({"clock": 1, "tool": 1}, 2, None, budget_cap=4))
    fixed = {"ready": 0, "critical": 1, "tail": 2}
    assert verify_witness(problem, table(inv, [fixed | {"optional": 0}]), 3)
    assert verify_witness(problem, table(inv, [fixed | {"optional": Fraction(1, 2)}]), 3) is None
    assert verify_witness(problem, table(inv, [fixed | {"optional": 2}]), 3)


def test_duration_relaxation_with_timers_and_local_event_counterexample():
    inv = investigation([action("p", "probe", 2, probe=True),
                         action("a", "tool", 1, depends_on=("p",), guards=(("p", "ok"),))],
                        [World("yes", 1, {"p": "ok"}), World("no", 1, {"p": "failed"})])
    settings = ReplaySettings({"probe": 1, "tool": 1}, 1, None, budget_cap=2)
    slow = model(inv, settings)
    fast = timed_problem(inv, {"p": 1, "a": 1}, capacities=settings.capacities, workers=1, per_worker=None, budget=2)
    policy = table(inv, [{"p": 0, "a": 2}, {"p": 0}])
    assert verify_witness(slow, policy, 3).paid == verify_witness(fast, policy, 3).paid
    verify_policy(replace(slow, dispatch="LOCAL_COMPLETION_EVENT"), policy)
    with pytest.raises(ValueError, match="ORIGINAL_EVENT_OPPORTUNITY"):
        verify_policy(replace(fast, dispatch="LOCAL_COMPLETION_EVENT"), policy)
    with pytest.raises(ValueError, match="ORIGINAL_NONANTICIPATIVITY"):
        verify_policy(slow, table(inv, [{"p": 0, "a": 1}, {"p": 0}]))


def test_joint_reference_and_quantization(insurance_case):
    inv, settings = insurance_case
    problem = model(inv, settings)
    assert duration_seconds(0.001001) == Fraction(2, 1000)
    assert deadline_seconds(0.001999) == Fraction(1, 1000)
    exact = constrained_reference(problem, deadline=6.5)
    assert exact["status"] == "OPTIMAL" and exact["expected_paid_credits"] == 7
    assert exact["witness_verified"]
    bounded = constrained_reference(problem, max_states=0)
    assert bounded["status"] == "LIMIT" and bounded["certified_lower_s"] is None
    points = operating_points(inv, {a.id: a.estimate for a in inv.actions}, capacities=settings.capacities,
                              workers=settings.workers, per_worker=settings.per_worker_cap, budget=7)
    assert points["status"] == "JOINTLY_FEASIBLE"
    assert points["optimal"]["robust_completion_s"] == 6
    assert points["waiting"]["robust_completion_s"] == 7
    assert points["deadline_s"] == 6.5


def test_timer_with_no_running_operations_in_replay_and_physical_loop(monkeypatch):
    inv = investigation([action("a", "tool", 0.03)])
    settings = ReplaySettings({"tool": 1}, 1, deadline=1)

    def delayed_initialization(self, view):
        self.origin = view.t
        self.problem = model(inv, settings)
        self.witness = verify_witness(self.problem, ((Fraction(1, 100),),), Fraction(1))
        self.names = ("a",)
        self.mode = "VERIFIED_COMMIT_LATE"

    monkeypatch.setattr(CommitLatePolicy, "_initialize", delayed_initialization)
    replay = run(inv, BASELINES["B8"], settings, world=0, durations={"a": 0.01})
    assert replay["timeline"][0]["start"] == 0.01
    assert replay["decisions"][1]["timer_wakeup_delay_s"] == 0
    capability = SimpleNamespace(prepare=lambda call, memory: SimpleNamespace(args={}),
                                 run_backend=lambda call, memory, prepared: SimpleNamespace(ok=True, data={}))
    tools = SimpleNamespace(new_memory=lambda images: None, capabilities={"Zoom_In_Tool": capability})
    physical = run_live(inv, BASELINES["B8"], settings, tools=tools, images={}, per_call_timeout=1)
    assert physical["status"] == "COMPLETED"
    assert physical["timeline"][0]["start"] >= 0.009
    assert physical["decisions"][1]["timer_wakeup_delay_s"] >= 0


def test_model_grid_completion_ties_with_exact_protected_timer(monkeypatch):
    inv = investigation([action("a", "tool", 0.323), action("b", "tool", 0.01, depends_on=("a",))])
    settings = ReplaySettings({"tool": 1}, 1, deadline=1)

    def initialize(self, view):
        self.problem = model(inv, settings)
        self.witness = verify_witness(self.problem, ((Fraction(515, 1000), Fraction(838, 1000)),), Fraction(1))
        self.names = ("a", "b")
        self.mode = "VERIFIED_COMMIT_LATE"

    monkeypatch.setattr(CommitLatePolicy, "_initialize", initialize)
    result = run(inv, BASELINES["B8"], settings, world=0, durations={"a": 0.323, "b": 0.01})
    assert result["scheduling"]["witness_status"] == "FEASIBLE_WITNESS"
    assert result["timeline"][1]["start"] == 0.838


def test_unknown_physical_probe_outcome_is_not_completed():
    inv = investigation([action("p", "probe", 0.05, probe=True, expect="detections")],
                        [World("only", 1, {"p": "ok"})])
    settings = ReplaySettings({"probe": 1}, 1, deadline=1)
    capability = SimpleNamespace(prepare=lambda call, memory: SimpleNamespace(args={}),
                                 run_backend=lambda call, memory, prepared: SimpleNamespace(ok=True, data={}))
    tools = SimpleNamespace(new_memory=lambda images: None, capabilities={"Visual_Grounding_Tool": capability})
    result = run_live(inv, BASELINES["B8"], settings, tools=tools, images={})
    assert result["status"] == "TOOL_ERROR"
    assert result["failure_reason"] == "UNSUPPORTED_OBSERVATION_OUTCOME"
    assert result["scheduling"]["witness_status"] == "UNSUPPORTED_OBSERVATION_OUTCOME"
    assert not result["evidence_complete"]


def test_grouped_calibration_residual_and_architecture_backoff():
    template = Timing("t", "group", "pi", "warm", "depth", "crop", 1000, 1, 1.0)
    rows = [replace(template, physical_id=str(i), group=str(i // 2), seconds=i + 1) for i in range(40)]
    train, held = grouped_split([*rows, rows[0]])
    assert {r.group for r in train}.isdisjoint(r.group for r in held)
    assert len(train) + len(held) == 40
    profile = DurationProfile(train)
    assert profile.estimate(template)["level"] == "tool_kind_size_count"
    assert profile.estimate(replace(template, pixels=None))["level"] == "tool_kind"
    assert profile.estimate(template, elapsed=10)["nominal_s"] > 0
    assert profile.estimate(template, elapsed=100)["status"] == "OUTSIDE_CALIBRATION"
    assert profile.estimate(replace(template, deployment="other"))["status"] == "INSUFFICIENT_CALIBRATION"


def test_confirmation_excludes_cross_dataset_image_and_requires_all_source_classes(tmp_path):
    from hashlib import sha256

    from openvlharness.parsec_vl.agentic.confirmation import FAMILIES, freeze, select

    def digest(value):
        return sha256(value.encode()).hexdigest()

    def candidate(family, dataset, identity, image):
        return {"family": family, "dataset": dataset, "question_id": identity,
                "investigation_id": f"{family}-{identity}", "content_sha256": digest(identity),
                "original_image_sha256": [digest(image)]}

    candidates = [candidate(family, "new", family, family) for family in FAMILIES]
    overlap = candidate(FAMILIES[0], "old", "old_q", FAMILIES[0])
    replacement = candidate(FAMILIES[0], "new", "other_q", "other_image")
    population, report = select([*candidates, replacement], [overlap], seed="declared-1", per_family=1)
    assert report["rejected_overlaps"] == 1
    assert candidates[0] not in population and replacement in population
    assert select(list(reversed([*candidates, replacement])), [overlap], seed="declared-1", per_family=1)[0] == population

    missing = tmp_path / "inventory.json"
    missing.write_text("{}")
    with pytest.raises(ValueError, match="historical_main"):
        freeze(tmp_path / "candidates.json", missing, tmp_path / "out", seed="declared-1")
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("probe,call,workers,budget", [(1, 2, 1, 2), (2, 2, 2, 2), (2, 2, 2, 1)])
def test_robust_reference_matches_exhaustive_small_start_tables(probe, call, workers, budget):
    from itertools import product

    inv = investigation([action("p", "probe", probe, probe=True),
                         action("k", "tool", call, guards=(("p", "ok"),), speculative_ok=True)],
                        [World("yes", 1, {"p": "ok"}), World("no", 1, {"p": "failed"})])
    problem = model(inv, ReplaySettings({"probe": 1, "tool": 1}, workers, None, budget_cap=budget))
    feasible = []
    grid = range(probe + call + 1)
    for before, positive, negative in product(grid, grid, [*grid, inf]):
        starts = table(inv, [{"p": before, "k": positive}, {"p": before, "k": negative}])
        witness = verify_witness(problem, starts, Fraction(probe + call))
        if witness:
            feasible.append(max(witness.completion))
    optimum = constrained_reference(problem)
    if feasible:
        assert optimum["robust_completion_s"] == min(feasible)
    else:
        assert optimum["status"] == "INFEASIBLE_PROVEN"
