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
