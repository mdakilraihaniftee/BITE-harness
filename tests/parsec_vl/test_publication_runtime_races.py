"""Check publication concurrency on controlled production event order."""

from threading import Event

from openvlharness.multi_agent.visual_fixture import PixelDetectorClient
from openvlharness.parsec_vl import contingent
from openvlharness.parsec_vl.conditional_rollout import Planning
from openvlharness.parsec_vl.research.continuation_fixture import extended


def test_observation_during_planning_invalidates_the_proposal(tmp_path, monkeypatch):
    release_late = Event()
    pixel = PixelDetectorClient.execute
    original = contingent._Execution._choose
    interrupted = []

    def held(client, name, args, *, tool_call_id):
        assert release_late.wait(timeout=3)
        return pixel(client, name, args, tool_call_id=tool_call_id)

    def interleave(executor):
        batch = original(executor)
        if "early" in executor.observations and "late" not in executor.observations and not interrupted:
            interrupted.append(True)
            release_late.set()
            completed = executor.finished.get(timeout=3)
            assert completed.metadata["action_id"] == "late"
            executor.finished.put(completed)
        return batch

    monkeypatch.setattr(PixelDetectorClient, "execute", held)
    monkeypatch.setattr(contingent._Execution, "_choose", interleave)
    case = {"name": "arrival-during-plan", "kind": "matched", "world": 2, "scale": 0.35}
    row = extended(tmp_path, case, "rollout", planning=Planning(bound="resource_union", anytime=True))
    assert interrupted and row["status"] == "completed"
    assert any(event["event"] == "planning_observation_arrived" for event in row["events"])
    assert row["evidence"] == {"left_actor": ["early"], "right_actor": ["late", "right"]}


def test_backend_failure_counts_only_dispatched_operations(tmp_path):
    case = {"name": "tool-failure", "kind": "tight", "world": 2, "scale": 0.35}
    row = extended(tmp_path, case, "rollout", fail_backend=True)
    assert row["status"] == "early: required_result_failed"
    assert row["budget"]["global"]["tool_calls"]["used"] == sum(task["budget_used"] for task in row["tasks"])
    assert any(task["metadata"]["action_id"] == "early" and task["budget_used"] == 1 for task in row["tasks"])
