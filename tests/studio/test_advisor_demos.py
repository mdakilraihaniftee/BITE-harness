"""Advisor demonstrations: coordinator context, fixed-workload replay, demo endpoints, timelines."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from openvlharness.parsec_vl.demo_replay import DEMO_PLAN, METHOD_SETTINGS, ReplayPlanPolicy
from openvlharness.studio.demos import run_timeline
from openvlharness.studio.server import create_app

ROOT = Path(__file__).resolve().parents[2]


def _user(text: str) -> dict:
    return {"role": "user", "content": text}


def _assistant_call() -> dict:
    return {"role": "assistant", "content": "", "tool_calls": [{"id": "x", "function": {"name": "t", "arguments": "{}"}}]}


def _call(response: dict) -> tuple[str, dict]:
    call = response["choices"][0]["message"]["tool_calls"][0]["function"]
    return call["name"], json.loads(call["arguments"])


def test_tool_less_coordinator_gets_no_tool_inventory(tmp_path):
    """End to end: the coordinator's real model messages carry no tool-call image inventory."""
    from openvlharness.parsec_vl.fixture import run_plan_fixture

    orchestrator, _, result, _ = run_plan_fixture(tmp_path, policy="off", workers=1, plan="fallback", tool_delay=0.0,
                                                  run_id="coordinator_context")
    assert result["extra_records"]["status"] == "COMPLETED"
    coordinator = json.loads((orchestrator.run_dir / "coordinator" / "trajectory.json").read_text())
    text = json.dumps(coordinator)
    assert "Currently available image IDs for tool calls" not in text and "No images are available" not in text
    workers = json.dumps([json.loads(p.read_text()) for p in (orchestrator.run_dir / "workers").glob("*/trajectory.json")])
    assert "Currently available image IDs for tool calls" in workers  # tool-using workers still receive it
    prompt = (ROOT / "openvlharness/prompts/coordinator_system.txt").read_text()
    assert "You may not see the input images yourself" in prompt and "weigh conflicting" in prompt


def test_fixed_workload_methods_reuse_existing_configuration():
    assert METHOD_SETTINGS["raw"] == {"tool_scheduler": "off", "legacy": True}
    assert {METHOD_SETTINGS[m]["plan_dispatch"] for m in ("sequential", "parallel", "critical-path")} == {"e0", "e1", "e2"}
    assert METHOD_SETTINGS["e5-further"] == {"tool_scheduler": "e5", "performance_profile": "further"}
    actions = {a["id"]: a for a in DEMO_PLAN["actions"]}
    assert actions["z"]["depends_on"] == ["g"] and actions["ocr_crop"]["depends_on"] == ["z"]
    assert "Researcher-authored" in DEMO_PLAN["rationale"]


def test_replay_policy_issues_plan_or_resolves_actions_one_per_turn():
    plan_policy = ReplayPlanPolicy("worker_01", DEMO_PLAN, legacy=False)
    name, arguments = _call(plan_policy({"messages": [_user("What does the sign say?")]}))
    assert name == "Execute_Action_Plan" and arguments["actions"] == DEMO_PLAN["actions"]

    legacy = ReplayPlanPolicy("worker_01", DEMO_PLAN, legacy=True)
    history = [_user("What does the sign say?")]
    assert _call(legacy({"messages": history})) == ("OCR_Tool", {"image_id": "input_image_1"})
    history += [_assistant_call(), _user("OCR_Tool transcribed the following text from the image:\n\nEXIT 42")]
    assert _call(legacy({"messages": history}))[0] == "Visual_Grounding_Tool"
    history += [_assistant_call(), _user('grounded 1 objects ```json\n[{"bbox_2d": [63, 100, 313, 276], "label": "sign"}]``` '
                                         "refer to it as tool_generated_image_2.")]
    assert _call(legacy({"messages": history})) == ("Zoom_In_Tool", {"image_id": "input_image_1", "coords": [63, 100, 313, 276]})
    history += [_assistant_call(), _user("Zoomed in image rendered below; refer to it as tool_generated_image_3."),
                _user("Currently available image IDs for tool calls: tool_generated_image_3")]
    assert _call(legacy({"messages": history})) == ("OCR_Tool", {"image_id": "tool_generated_image_3"})


def _demo_dir(tmp_path: Path) -> Path:
    runs = tmp_path / "demos" / "runs"
    run = runs / "demo_run"
    run.mkdir(parents=True)
    events = [
        {"event_type": "RUN_STARTED", "timestamp": "2026-12-01T00:00:00+00:00", "agent_id": "orchestrator"},
        {"event_type": "MODEL_REQUEST_STARTED", "timestamp": "2026-12-01T00:00:00.100+00:00", "agent_id": "worker_01"},
        {"event_type": "MODEL_RESPONSE_RECEIVED", "timestamp": "2026-12-01T00:00:00.400+00:00", "agent_id": "worker_01"},
        {"event_type": "SCHEDULER_TASK_FINISHED", "timestamp": "2026-12-01T00:00:00.700+00:00", "agent_id": "worker_01",
         "payload": {"operation": "OCR_Tool", "start_wall": "2026-12-01T00:00:00.450+00:00", "start_time": 1.0,
                     "finish_time": 1.2, "enqueue_time": 0.95, "agent_id": "worker_01", "metadata": {"action_id": "ocr"}}},
        {"event_type": "SCHEDULER_TASK_FINISHED", "timestamp": "2026-12-01T00:00:00.700+00:00", "agent_id": "worker_01",
         "payload": {"operation": "Visual_Grounding_Tool", "start_wall": "2026-12-01T00:00:00.460+00:00", "start_time": 1.01,
                     "finish_time": 1.15, "agent_id": "worker_01", "metadata": {"action_id": "g", "speculative": True}}},
        {"event_type": "PLAN_DEPENDENCY_READY", "timestamp": "2026-12-01T00:00:00.610+00:00", "agent_id": "worker_01",
         "payload": {"action_id": "g"}},
        {"event_type": "FINAL_ANSWER_RECORDED", "timestamp": "2026-12-01T00:00:00.900+00:00", "agent_id": "coordinator"},
    ]
    (run / "events.jsonl").write_text("\n".join(json.dumps(e) for e in events) + "\n")
    (run / "final_result.json").write_text(json.dumps({"final_answer": "EXIT 42", "performance": {"answer_ready_seconds": 0.9}}))
    (run / "run_state.json").write_text(json.dumps({"status": "COMPLETED"}))
    (run / "run_manifest.json").write_text(json.dumps({"worker_count": 1}))
    manifest = {"schema_version": "parsec.demo-manifest.v1", "methods": {}, "demos": [{"id": 1, "comparisons": {"fixed": {
        "recorded": {"raw": {"runs": [{"run_id": "demo_run", "evaluation": {"correct": True}}]}}}}}]}
    (tmp_path / "demos" / "manifest.json").write_text(json.dumps(manifest))
    return runs


def test_run_timeline_uses_scheduler_records_and_markers(tmp_path):
    timeline = run_timeline(_demo_dir(tmp_path) / "demo_run")
    assert timeline["physical_tool_calls"] == 2 and timeline["overlapping_tool_pairs"] == 1
    tools = {t["tool"]: t for t in timeline["tools"]}
    assert abs(tools["OCR_Tool"]["start"] - 0.45) < 1e-6 and abs(tools["OCR_Tool"]["end"] - 0.65) < 1e-6
    assert tools["Visual_Grounding_Tool"]["speculative"] and abs(tools["OCR_Tool"]["queue_wait"] - 0.05) < 1e-6
    assert timeline["dependency_ready"] == 1 and abs(timeline["answer_ready_at"] - 0.9) < 1e-6
    assert timeline["model_requests"] == 1 and timeline["final_answer"] == "EXIT 42"


def test_run_timeline_describes_steps_dependencies_and_wasted_speculation(tmp_path):
    """Advisor View data: literal tool summaries, plan edges, recorded capacity and honest cancellation."""
    run = tmp_path / "spec_run"
    run.mkdir()
    ts = lambda ms: f"2026-12-01T00:00:00.{ms:03d}+00:00"  # noqa: E731
    events = [
        {"event_type": "RUN_STARTED", "timestamp": ts(0), "agent_id": "orchestrator"},
        {"event_type": "TASK_RECEIVED", "timestamp": ts(1), "agent_id": "orchestrator", "artifact_refs": ["artifact_in"]},
        {"event_type": "SCHEDULER_CONFIGURED", "timestamp": ts(2), "agent_id": "orchestrator",
         "payload": {"capacities": {"service:127.0.0.1:8086": 1}}},
        {"event_type": "PLAN_CANDIDATES_GENERATED", "timestamp": ts(3), "agent_id": "worker_01", "payload": {"plan": {"branches": [
            {"name": "primary", "goal": "ocr_full", "actions": [{"id": "ocr_full", "tool": "OCR_Tool", "depends_on": []}]},
            {"name": "alt1", "goal": "ocr_crop", "actions": [{"id": "g", "tool": "Visual_Grounding_Tool", "depends_on": []},
                                                            {"id": "z", "tool": "Zoom_In_Tool", "depends_on": ["g"]}]}]}}},
        {"event_type": "TOOL_CALL_REQUESTED", "timestamp": ts(4), "agent_id": "worker_01", "tool_name": "OCR_Tool",
         "payload": {"invocation_id": "r.worker_01.plan1.primary.ocr_full", "arguments": {"image_id": "input_image_1"}}},
        {"event_type": "TOOL_CALL_COMPLETED", "timestamp": ts(300), "agent_id": "worker_01", "tool_name": "OCR_Tool", "artifact_refs": [],
         "payload": {"invocation_id": "r.worker_01.plan1.primary.ocr_full", "result": {"text": "EXIT 42"}}},
        {"event_type": "SCHEDULER_TASK_FINISHED", "timestamp": ts(300), "agent_id": "worker_01", "payload": {
            "task_id": "worker_01.primary.ocr_full.t00001", "operation": "OCR_Tool", "start_wall": ts(10), "start_time": 1.0,
            "finish_time": 1.29, "enqueue_time": 1.0, "agent_id": "worker_01", "resource_pool": "service:127.0.0.1:8085", "metadata": {}}},
        {"event_type": "SPECULATIVE_TASK_CANCEL_REQUESTED", "timestamp": ts(310), "agent_id": "worker_01",
         "payload": {"task_id": "worker_01.alt1.g.t00002", "backend_cancelled": False}},
        {"event_type": "PLAN_EXECUTION_COMPLETED", "timestamp": ts(320), "agent_id": "worker_01", "payload": {"winning_branch": "primary"}},
        {"event_type": "SCHEDULER_TASK_FINISHED", "timestamp": ts(500), "agent_id": "worker_01", "payload": {
            "task_id": "worker_01.alt1.g.t00002", "operation": "Visual_Grounding_Tool", "start_wall": ts(12), "start_time": 1.0,
            "finish_time": 1.45, "enqueue_time": 0.9, "agent_id": "worker_01", "resource_pool": "service:127.0.0.1:8086",
            "metadata": {"speculative": True}}},
        {"event_type": "FINAL_ANSWER_RECORDED", "timestamp": ts(400), "agent_id": "coordinator", "payload": {"final_answer": "EXIT 42"}},
    ]
    (run / "events.jsonl").write_text("\n".join(json.dumps(e) for e in events) + "\n")
    (run / "artifacts.json").write_text(json.dumps({"artifacts": {"artifact_in": {"mime_type": "image/png", "width": 64}}}))
    (run / "inputs").mkdir()
    (run / "inputs" / "original_task.json").write_text(json.dumps({"task": "\nWhat does the sign say?\n"}))
    timeline = run_timeline(run)
    ocr, grounding = timeline["tools"]
    assert ocr["label"] == "OCR · full image" and ocr["summary"] == "read “EXIT 42”" and ocr["branch"] == "primary"
    assert grounding["speculative"] and grounding["branch"] == "alt1" and grounding["action"] == "g"
    assert grounding["summary"] == "result not used (speculative work was not needed)"
    assert abs(grounding["queue_wait"] - 0.1) < 1e-6
    assert timeline["dependencies"] == [{"from": "g", "to": "z", "branch": "alt1"}]
    assert {b["name"]: b.get("outcome") for b in timeline["branches"]} == {"primary": "winning", "alt1": None}
    assert timeline["capacities"] == {"service:127.0.0.1:8086": 1}
    assert timeline["inputs"] == ["artifact_in"] and timeline["question"] == "What does the sign say?"
    cancel = next(m for m in timeline["markers"] if m["kind"] == "SPECULATIVE_TASK_CANCEL_REQUESTED")
    assert cancel["action"] == "g" and cancel["backend_cancelled"] is False
    texts = [s["text"] for s in timeline["steps"]]
    assert any("already running, so it finished, was charged and its result discarded" in t for t in texts)
    assert any(t.startswith("Coordinator recorded the final answer “EXIT 42”") for t in texts)
    assert timeline["steps"] == sorted(timeline["steps"], key=lambda s: s["at"])


def test_run_timeline_flow_drives_the_animated_framework(tmp_path):
    """Flow events: model calls, messages, plan-internal requests, commit-time observations and tool boxes."""
    run = tmp_path / "flow_run"
    run.mkdir()
    ts = lambda ms: f"2026-12-01T00:00:00.{ms:03d}+00:00"  # noqa: E731
    plan_inv = "flow_run.worker_01.plan0001.primary.g"
    events = [
        {"event_type": "RUN_STARTED", "timestamp": ts(0), "agent_id": "orchestrator", "event_id": "e0"},
        {"event_type": "TASK_RECEIVED", "timestamp": ts(1), "agent_id": "orchestrator", "event_id": "e1", "artifact_refs": ["artifact_in"]},
        {"event_type": "MESSAGE_SENT", "timestamp": ts(2), "agent_id": "coordinator", "event_id": "e2",
         "payload": {"message_id": "m1", "recipient_id": "worker_01", "message_type": "TASK_ASSIGNMENT"}},
        {"event_type": "MODEL_REQUEST_STARTED", "timestamp": ts(3), "agent_id": "worker_01", "event_id": "e3", "payload": {"request_id": "r1"}},
        {"event_type": "MODEL_RESPONSE_RECEIVED", "timestamp": ts(5), "agent_id": "worker_01", "event_id": "e4", "payload": {"request_id": "r1"}},
        {"event_type": "TOOL_CALL_REQUESTED", "timestamp": ts(6), "agent_id": "worker_01", "event_id": "e5", "tool_name": "Execute_Action_Plan",
         "payload": {"invocation_id": "inv_plan", "arguments": {"actions": [{"id": "g"}]}}},
        {"event_type": "SCHEDULER_TASK_FINISHED", "timestamp": ts(40), "agent_id": "worker_01", "event_id": "e6", "payload": {
            "task_id": "worker_01.primary.g.t00001", "operation": "Visual_Grounding_Tool", "start_wall": ts(10), "start_time": 1.0,
            "finish_time": 1.02, "enqueue_time": 1.0, "agent_id": "worker_01", "metadata": {}}},
        # The plan action's public request and observation are published at commit time, after it physically ran.
        {"event_type": "TOOL_CALL_REQUESTED", "timestamp": ts(50), "agent_id": "worker_01", "event_id": "e7", "tool_name": "Visual_Grounding_Tool",
         "payload": {"invocation_id": plan_inv, "arguments": {"query": "sign", "image_id": "input_image_1"}}},
        {"event_type": "TOOL_CALL_COMPLETED", "timestamp": ts(51), "agent_id": "worker_01", "event_id": "e8", "tool_name": "Visual_Grounding_Tool",
         "payload": {"invocation_id": plan_inv, "result": {"prompt": "sign", "pred_boxes": [[1, 2, 30, 40]], "orig_img_w": 64, "orig_img_h": 48}}},
        {"event_type": "MESSAGE_SENT", "timestamp": ts(60), "agent_id": "worker_01", "event_id": "e9",
         "payload": {"message_id": "m2", "recipient_id": "coordinator", "message_type": "CANDIDATE_ANSWER"}},
        {"event_type": "FINAL_ANSWER_RECORDED", "timestamp": ts(70), "agent_id": "coordinator", "event_id": "e10", "payload": {"final_answer": "EXIT 42"}},
    ]
    (run / "events.jsonl").write_text("\n".join(json.dumps(e) for e in events) + "\n")
    (run / "artifacts.json").write_text(json.dumps({"artifacts": {"artifact_in": {"mime_type": "image/png", "width": 64}}}))
    timeline = run_timeline(run)
    flow = {f["event"] + ":" + str(f.get("tool") or f.get("to") or ""): f for f in timeline["flow"]}
    assert flow["MESSAGE_SENT:worker_01"]["type"] == "message" and flow["MESSAGE_SENT:worker_01"]["kind"] == "assignment"
    assert flow["MESSAGE_SENT:coordinator"]["kind"] == "report"
    assert [f["type"] for f in timeline["flow"] if f["event"].startswith("MODEL_")] == ["model_start", "model_end"]
    assert flow["TOOL_CALL_REQUESTED:Execute_Action_Plan"]["type"] == "plan_request"
    assert flow["TOOL_CALL_REQUESTED:Visual_Grounding_Tool"]["plan_action"] is True
    observation = flow["TOOL_CALL_COMPLETED:Visual_Grounding_Tool"]
    assert observation["type"] == "observation" and observation["summary"] == "located 1 region(s) for “sign”"
    (tool,) = timeline["tools"]
    assert tool["start"] < tool["observed_at"] and abs(tool["observed_at"] - 0.051) < 1e-6   # physical run precedes the public commit
    assert tool["boxes"] == [[1.0, 2.0, 30.0, 40.0]] and tool["image_size"] == [64, 48] and tool["input_index"] == 1
    assert flow["FINAL_ANSWER_RECORDED:"]["type"] == "final" and flow["FINAL_ANSWER_RECORDED:"]["text"] == "EXIT 42"


def test_demo_endpoints_authenticate_and_hide_outcomes_from_viewers(tmp_path):
    runs = _demo_dir(tmp_path)
    client = TestClient(create_app(runs, viewer_token="viewer", evaluator_token="evaluator"))
    assert client.get("/api/demos").status_code == 401
    viewer = client.get("/api/demos", headers={"x-studio-token": "viewer"}).json()
    assert viewer["available"] and '"evaluation"' not in json.dumps(viewer) and '"correct"' not in json.dumps(viewer)
    evaluator = client.get("/api/demos", headers={"x-studio-token": "viewer", "x-studio-evaluator-token": "evaluator"}).json()
    assert '"correct": true' in json.dumps(evaluator)
    timelines = client.get("/api/demos/timelines?runs=demo_run", headers={"x-studio-token": "viewer"}).json()
    assert timelines["timelines"][0]["physical_tool_calls"] == 2 and "evaluation" not in timelines["timelines"][0]
    for bad in ("missing_run", "..%2Fx", "a b"):
        assert client.get(f"/api/demos/timelines?runs={bad}", headers={"x-studio-token": "viewer"}).status_code == 404


def test_spatial_multiple_choice_uses_rule_based_matching():
    sys.path.insert(0, str(ROOT / "scripts"))
    from demo_record import judge_for

    assert judge_for("MMSIBench_wo_circular") is None and judge_for("ERQA") is None
    assert judge_for("VisBrowseBench") == "configs/benchmarks/judge_local_qwen.yaml"


def test_launcher_rejects_unrecorded_methodologies():
    if not (ROOT / "outputs/parsec_vl/demos/manifest.json").is_file():
        return
    result = subprocess.run([sys.executable, "scripts/advisor_demo.py", "--example", "2", "--method", "sequential",
                             "--no-browser"], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert result.returncode != 0 and "No recording of sequential" in (result.stderr + result.stdout)


def test_live_sessions_are_listed_newest_first_and_hide_outcomes_from_viewers(tmp_path):
    runs = _demo_dir(tmp_path)
    sessions = runs.parent / "live_sessions"
    sessions.mkdir()
    for sid, created in (("c20261201T100000", "2026-12-01T10:00:00+00:00"), ("c20261201T110000", "2026-12-01T11:00:00+00:00")):
        (sessions / f"{sid}.json").write_text(json.dumps({
            "schema_version": "parsec.live-session.v1", "id": sid, "created_at": created, "status": "FINISHED",
            "method": "e5-further", "original": "raw", "runs": [{"run_id": f"live_{sid}_raw_w1_t1", "method": "raw"}],
            "recorded": {"raw": {"correct": 1, "runs": [{"run_id": f"live_{sid}_raw_w1_t1", "evaluation": {"correct": True}}]}}}))
    (sessions / "c_wrong_id.json").write_text(json.dumps({"schema_version": "parsec.live-session.v1", "id": "other"}))
    (sessions / "c_bad_schema.json").write_text(json.dumps({"schema_version": "x", "id": "c_bad_schema"}))
    client = TestClient(create_app(runs, viewer_token="viewer", evaluator_token="evaluator"))
    assert client.get("/api/demos/sessions").status_code == 401
    viewer = client.get("/api/demos/sessions", headers={"x-studio-token": "viewer"}).json()["sessions"]
    assert [s["id"] for s in viewer] == ["c20261201T110000", "c20261201T100000"]
    assert '"correct"' not in json.dumps(viewer) and '"evaluation"' not in json.dumps(viewer)
    evaluator = client.get("/api/demos/sessions", headers={"x-studio-token": "viewer", "x-studio-evaluator-token": "evaluator"}).json()
    assert '"correct": true' in json.dumps(evaluator)


def test_live_compare_always_pairs_the_chosen_method_with_the_original():
    sys.path.insert(0, str(ROOT / "scripts"))
    import live_compare

    example = {"kind": "dataset", "dataset": "CountQA", "row": 3, "prompt_sha256": "abc"}
    chosen = live_compare.command_for(example, "e5-further", 2, "live_x_e5-further_w2_t1")
    original = live_compare.command_for(example, "raw", 2, "live_x_raw_w2_t1")
    assert chosen[chosen.index("--tool-scheduler") + 1] == "e5" and chosen[chosen.index("--performance-profile") + 1] == "further"
    assert original[original.index("--tool-scheduler") + 1] == "off" and "--performance-profile" not in original
    for command in (chosen, original):  # same example, same workers, same tools; only the methodology differs
        assert command[command.index("--num-agents") + 1] == "2" and "--peer-communication" in command
        assert command[command.index("--expect-prompt-sha256") + 1] == "abc" and command[command.index("--row") + 1] == "3"
    same = {"tools_called": ["OCR_Tool"], "model_requests": 2}
    assert live_compare.comparable([same, dict(same)]) and not live_compare.comparable([same, {**same, "model_requests": 3}])
    result = subprocess.run([sys.executable, "scripts/live_compare.py", "--dataset", "CountQA", "--method", "raw"],
                            cwd=ROOT, capture_output=True, text=True, timeout=120, check=False)
    assert result.returncode != 0 and "original runtime" in result.stderr


def test_live_compare_accepts_several_methods_with_one_original_run():
    result = subprocess.run([sys.executable, "scripts/live_compare.py", "--scenario", "speculation", "--method",
                             "fixed-speculation,e5-further", "--trials", "2", "--inspect"],
                            cwd=ROOT, capture_output=True, text=True, timeout=120, check=False)
    planned = [line.split()[0] for line in result.stdout.splitlines() if line.startswith("  live_")]
    assert result.returncode == 0 and len(planned) == 6
    assert [p.rsplit("_", 3)[1] for p in planned] == ["fixed-speculation", "e5-further", "raw", "raw", "fixed-speculation", "e5-further"]
