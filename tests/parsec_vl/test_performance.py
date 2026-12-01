"""Regression checks for Course Phase 2 profiling and planner decisions."""

from concurrent.futures import Future
from datetime import UTC, datetime, timedelta

import pytest

from openvlharness.parsec_vl.controller import PlanningConfig, choose_planning_backend, planning_costs
from openvlharness.parsec_vl.dag import Task
from openvlharness.parsec_vl.experiments import benchmark_candidates, speculation
from openvlharness.parsec_vl.fixture import run_plan_fixture
from openvlharness.parsec_vl.harness import pools_for, resource_pool
from openvlharness.parsec_vl.montecarlo import AdaptiveRollouts, PlanEvaluator, finalize_spec
from openvlharness.parsec_vl.profiling import observed_tool_path, run_performance
from openvlharness.parsec_vl.scheduler import Scheduler


def test_activity_uses_interval_union_and_distinct_completion_boundaries():
    epoch = datetime(2026, 1, 1, tzinfo=UTC)

    def event(seconds, kind, agent="coordinator", **payload):
        return {"timestamp": (epoch + timedelta(seconds=seconds)).isoformat(), "event_type": kind,
                "agent_id": agent, "payload": payload}

    events = [
        event(0, "RUN_STARTED"),
        event(1, "MODEL_REQUEST_STARTED", "a", request_id="shared"),
        event(2, "MODEL_REQUEST_STARTED", "b", request_id="shared"),
        event(3, "MODEL_RESPONSE_RECEIVED", "a", request_id="shared", latency_seconds=2),
        event(4, "MODEL_RESPONSE_RECEIVED", "b", request_id="shared", latency_seconds=2),
        event(4.5, "MODEL_REQUEST_STARTED", "b", request_id="pending"),
        event(5, "RUN_COMPLETED", answer_ready_seconds=5.0),
        event(6, "RUN_RESOURCES_DRAINED", resource_drained_seconds=6.0),
    ]
    profile = run_performance(events)
    assert profile["activity"]["model_request"] == {"work_seconds": 4, "busy_seconds": 3}
    assert profile["unclosed_model_requests"] == 1
    assert profile["answer_ready_seconds"] == 5 and profile["post_answer_seconds"] == 1
    assert run_performance(events[:-1])["resource_drained_seconds"] is None
    assert run_performance([])["answer_ready_seconds"] is None


def test_observed_path_uses_recorded_edges_and_reports_incomplete_relationships():
    base = {"task_id": "a", "start_time": 0.0, "finish_time": 1.0}
    child = {"task_id": "b", "start_time": 3.0, "finish_time": 5.0, "enqueue_time": 2.0,
             "metadata": {"published_prerequisite_tasks": ["a"]}}
    sibling = {"task_id": "c", "start_time": 0.0, "finish_time": 2.5, "dependency_ids": ["missing"]}
    trace = observed_tool_path([child, sibling, base])
    assert trace["task_ids"] == ["a", "b"]
    assert trace["span_seconds"] == 3 and trace["edges"] == trace["unresolved_edges"] == 1
    assert trace["dependency_release"]["total"] == trace["dispatch_queue"]["total"] == 1
    assert not trace["end_to_end_path_known"]


def test_measured_gate_distinguishes_work_cost_pool_state_and_contention():
    candidates = benchmark_candidates()
    config = PlanningConfig.for_mode("e5", planning_gate="measured", rollouts=50, min_stakes_s=5.0)
    with PlanEvaluator(2) as pool:
        assert choose_planning_backend(candidates[:1], config, pool)[0] == "heuristic"
        small, cold = choose_planning_backend(candidates, config, pool)
        assert small == "sequential" and not cold["pool_warm"] and not pool.started
        pool.start()
        _, warm = choose_planning_backend(candidates, config, pool)
        assert warm["predicted_parallel_s"] < cold["predicted_parallel_s"]
        large = PlanningConfig.for_mode("e5", planning_gate="measured", rollouts=2000, min_stakes_s=5.0)
        assert choose_planning_backend(candidates, large, pool)[0] == "parallel"
        with pool._admission:
            selected, busy = choose_planning_backend(candidates, large, pool)
        assert selected != "parallel" and busy["pool_busy"]
        assert busy["predicted_parallel_s"] > warm["predicted_parallel_s"]


def _deterministic_costs():
    def serial(seconds):
        return finalize_spec({"actions": {"a": {"duration": ("fixed", seconds), "p_ok": 1.0,
                                                "pool": "cpu", "deps": ()}},
                              "branches": [{"actions": ["a"], "goal": "a"}],
                              "workers": 1, "capacities": {"cpu": 1}, "budget": None})
    return [(serial(1.0), ()), (serial(2.0), ())]


def test_adaptive_reuses_common_prefix_and_honors_minimum_and_maximum():
    candidates = _deterministic_costs()
    with PlanEvaluator(0, batch_size=32) as seq, PlanEvaluator(2, batch_size=32) as pool:
        a = seq.evaluate(candidates, 240, 654, adaptive=AdaptiveRollouts(minimum=64))
        b = pool.evaluate(candidates, 240, 654, adaptive=AdaptiveRollouts(minimum=64))
        fixed = seq.evaluate(candidates, 64, 654)
        maximum = seq.evaluate([candidates[0], candidates[0]], 75, 654, adaptive=AdaptiveRollouts())
    assert a.stop_reason == b.stop_reason == "stable_ranking"
    assert a.estimates == b.estimates == fixed.estimates
    assert all(e.rollouts == 75 for e in maximum.estimates)
    assert maximum.stop_reason == "maximum_rollouts"


def test_duration_and_planning_cost_updates_are_bounded():
    costs = planning_costs(PlanningConfig())
    result = PlanEvaluator(0).evaluate(benchmark_candidates(), 100, 654, bounded=True)
    result.cpu_seconds = 10_000
    old = costs.rollout_s
    costs.observe(result, cold=False)
    assert old < costs.rollout_s <= old * 1.2 + 1e-10
    with Scheduler(policy="e2", duration_feedback=True) as scheduler:
        scheduler.submit([Task("first", "tool", lambda _: 123, estimated_cost=1.0)])
        assert scheduler.wait(timeout=3)
        scheduler.submit([Task("second", "tool", lambda _: 456, estimated_cost=1.0)])
        assert scheduler.wait(timeout=3)
    first, second = scheduler.records()
    assert second["estimated_cost"] == first["duration_updated"]
    assert second["duration_samples"] == 2
    assert second["backend_finish_time"] >= second["backend_start_time"]


def test_deadline_and_residual_work_are_recorded_without_starting_unneeded_pool():
    candidates = benchmark_candidates()
    with PlanEvaluator(2, batch_size=16) as evaluator:
        untouched = evaluator.evaluate(candidates, 5000, 654, time_budget=0, bounded=True)
        assert not evaluator.started and untouched.stop_reason == "deadline"
        assert {e.rollouts for e in untouched.estimates} == {0}
        detached = Future()
        evaluator._residual.add(detached)
        busy = evaluator.evaluate(candidates, 100, 654, bounded=True)
        assert busy.stop_reason == "busy" and not evaluator.started
        detached.set_result((0, 0, 0, 0, 0, 0, 0, (), .125))
        assert evaluator.drain_residual()["cpu_seconds"] == .125


def test_multiple_tool_interfaces_may_share_one_physical_pool():
    from types import SimpleNamespace

    overrides = {"OCR_Tool": "service:shared-gpu", "Visual_Grounding_Tool": "service:shared-gpu"}
    agent = SimpleNamespace(capabilities={name: object() for name in overrides})
    capacities = pools_for([agent], overrides=overrides)
    assert capacities["service:shared-gpu"] == 1
    assert {resource_pool(tool, overrides, name) for name, tool in agent.capabilities.items()} == {"service:shared-gpu"}


def test_calibrated_speculation_rejects_unsafe_capacity_before_simulation():
    trials = speculation(1, [("calibrated", {"mode": "e5", "planning": {"calibrated_speculation": True}})],
                        processes=0, scenarios=["C_limited_resources"])
    [row] = trials["raw_trials"]
    decision = row["decision"]["speculation"]
    assert decision["method"] == "constraints"
    assert decision["terms"]["alt1"] == {"rejected": "capacity-one primary service", "incremental_model_s": 0.0}
    assert row["planning_seconds"] == 0.0 and row["wasted_calls"] == 0


@pytest.mark.parametrize("budget, early_expected", [(20, True), (3, False)])
def test_dependency_ready_uses_private_coordinates_and_keeps_ordered_observations(tmp_path, budget, early_expected):
    arms = []
    for early in (False, True):
        _, builder, result, events = run_plan_fixture(
            tmp_path, policy="e5", plan="parallel", workers=1, tool_delay=.015, original_ocr_delay=.23,
            global_tool_calls=budget, planning={"dependency_ready": early, "heuristic_alternatives": False},
            run_id=f"early_{early}")
        physical = {e["payload"]["metadata"]["action_id"]: e["payload"] for e in events
                    if e["event_type"] == "SCHEDULER_TASK_FINISHED" and e["payload"].get("backend_start_time") is not None}
        observation_events = [e for e in events if e["event_type"] == "TOOL_CALL_COMPLETED" and
                              e["payload"].get("action_id")]
        observations = [(e["payload"]["action_id"], e["payload"].get("canonical_result"))
                        for e in observation_events]
        zoom = physical["z"]
        assert physical["g"]["backend_finish_time"] <= zoom["backend_start_time"]
        actual_early = zoom["backend_start_time"] < physical["ocr_full"]["backend_finish_time"]
        assert actual_early == (early and early_expected)
        if actual_early:
            ground = next(e for e in observation_events if e["payload"]["action_id"] == "g")
            zoom_request = next(e for e in events if e["event_type"] == "TOOL_CALL_REQUESTED"
                                and e["payload"].get("action_id") == "z")
            assert zoom_request["sequence"] > ground["sequence"]
            ready = next(e for e in events if e["event_type"] == "PLAN_DEPENDENCY_READY")
            assert ready["payload"]["visibility"] == "plan_local" and ready["sequence"] < ground["sequence"]
            assert "boxes_normalized" not in ready["payload"]
        arms.append((result["prediction"], len(builder.log), observations))
    assert arms[0] == arms[1]


@pytest.mark.parametrize("workload, selected", [("declared_single", "single_action_fast"), ("chain", "serial_chain_fast")])
def test_structural_path_uses_shared_scheduler_for_every_operation(tmp_path, workload, selected):
    _, builder, result, events = run_plan_fixture(tmp_path, policy="e5", workers=1, plan=workload,
                                                   readable=workload == "declared_single", tool_delay=0,
                                                   planning={"structural_fast_paths": True, "heuristic_alternatives": False})
    assert result["prediction"] == "EXIT 42"
    decision = next(e["payload"]["decision"]["execution"] for e in events if e["event_type"] == "PLAN_SELECTED")
    assert decision["selected_execution_path"] == selected and decision["evaluation_skipped"]
    assert all(e["event_type"] != "PLAN_EVALUATION_STARTED" for e in events)
    assert sum(e["event_type"] == "SCHEDULER_TASK_STARTED" for e in events) == len(builder.log)


def test_bounded_pool_reaps_completed_futures_without_losing_cpu_accounting():
    with PlanEvaluator(0) as evaluator:
        for _ in range(20):
            completed = Future()
            completed.set_result((0, 0, 0, 0, 0, 0, 0, (), .125))
            evaluator._residual.add(completed)
            evaluator.evaluate([], 0, 654, bounded=True)
            assert not evaluator._residual
        drained = evaluator.drain_residual()
        assert drained["completed_batches"] == 20 and drained["cpu_seconds"] == 2.5


def test_verifier_resume_checks_identity_and_artifacts(tmp_path, monkeypatch):
    from pathlib import Path
    import sys

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "scripts"))
    import package_submission
    import parsec_audit

    for name in package_submission.ROOT_FILES:
        (tmp_path / name).write_text("fixture")
    monkeypatch.setattr(parsec_audit, "ROOT", tmp_path)
    monkeypatch.setattr(parsec_audit, "environment", lambda: {"node": "fixture"})
    runner = parsec_audit.Runner("verify", tier="quick", max_stages=2)
    output = runner.out / "proof.log"

    def stage():
        output.write_text("bound to matching source")

    runner.function("first", stage)
    command = [sys.executable, "-c", "print('one checked command')"]
    runner.command("second", command)
    runner.function("third", lambda: None)
    assert [s["status"] for s in runner.steps] == ["PASS", "PASS", "NOT RUN"]
    resumed = parsec_audit.Runner("verify", tier="quick", resume=runner.out)
    resumed.function("first", stage)
    resumed.command("second", command)
    assert resumed.executed == 0
    output.write_text("tampered")
    resumed = parsec_audit.Runner("verify", tier="quick", resume=runner.out)
    resumed.function("first", stage)
    assert resumed.executed == 1 and resumed.history[0]["status"] == "PASS"
    (tmp_path / "README.md").write_text("new source")
    with pytest.raises(ValueError, match="identity changed"):
        parsec_audit.Runner("verify", tier="quick", resume=runner.out)


@pytest.mark.parametrize("plan", ["parallel", "chain", "single"])
def test_fixture_plan_keeps_same_operations_and_answer(tmp_path, plan):
    opts = {"workers": 1, "plan": plan, "readable": plan == "single", "tool_delay": 0.01}
    _, original, a, _ = run_plan_fixture(tmp_path, run_id="original", policy="e0", **opts)
    _, declared, b, events = run_plan_fixture(tmp_path, run_id="declared", policy="e3", **opts)
    assert a["prediction"] == b["prediction"] == "EXIT 42"
    assert sorted(r["tool"] for r in original.log) == sorted(r["tool"] for r in declared.log)
    assert len(original.policies["worker_01"].requests) - len(declared.policies["worker_01"].requests) == {
        "parallel": 3, "chain": 2, "single": 0}[plan]
    p = run_performance(events)
    assert p["resource_drained_seconds"] >= p["answer_ready_seconds"]
