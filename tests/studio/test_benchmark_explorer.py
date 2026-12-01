"""Studio benchmark explorer: label-free catalog, example states, run index, coverage."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from openvlharness.studio.replay import list_runs
from openvlharness.studio.server import create_app

SEALED = ("alternative_gt_answers", "\"answer\"", "reference_value", "\"metrics\":", "\"per_row\":", "\"hit\"")


def _write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


def _suite(tmp_path: Path) -> Path:
    suite = tmp_path / "bmtest"
    runs = suite / "runs"
    _write(suite / "manifest.json", {"schema_version": "parsec.benchmark-suite.v1", "suite_id": "bmtest", "suite": "table1",
                                    "run_config": {"agent_config": "configs/benchmarks/paper_tools_no_image_search.yaml"},
                                    "datasets": {"RealWorldQA": {"selected": 2}}})
    _write(suite / "RealWorldQA" / "selected_examples.json", {
        "display_name": "RealWorldQA", "selection_rule": "seeded permutation", "selection_seed": 654,
        "examples": [
            {"row_position": 7, "official_sample_id": "7", "image_count": 1, "task_type": "multiple_choice",
             "answer_format": "multiple_choice", "formatted_prompt_hash": "abc", "interleaving": ["image", "text"]},
            {"row_position": 9, "official_sample_id": "9", "image_count": 1, "task_type": "multiple_choice",
             "answer_format": "multiple_choice", "formatted_prompt_hash": "def", "interleaving": ["image", "text"]}]})
    _write(suite / "RealWorldQA" / "status.json", {"examples": {"7": {"state": "COMPLETED", "attempts": [
        {"state": "RUNNING", "run_id": "bmtest__RealWorldQA__r00007__a1"},
        {"state": "COMPLETED", "run_id": "bmtest__RealWorldQA__r00007__a1"}]}}})
    _write(suite / "RealWorldQA" / "evaluation" / "summary.json", {"status": "EVALUATED", "metrics": [{"Overall": 1.0}],
                                                                   "per_row": {"7": {"hit": 1}}})
    run = runs / "bmtest__RealWorldQA__r00007__a1"
    _write(run / "run_manifest.json", {"original_task": "Which way?", "worker_count": 1, "created_at": "2026-12-01T00:00:00+00:00",
                                       "effective_config": {"tool_scheduler": {"policy": "e5"}}})
    _write(run / "run_state.json", {"status": "COMPLETED"})
    _write(run / "final_result.json", {"final_answer": "B", "performance": {"answer_ready_seconds": 3.5},
                                       "planning": {"worker_01": {"stats": {"plans": 0, "valid": 0, "invalid": 0}}}})
    _write(run / "budgets.json", {"global": {"tool_calls": {"used": 2}, "model_requests": {"used": 6}}})
    _write(run / "inputs" / "dataset_task.json", {"dataset": "RealWorldQA", "row_position": 7, "dataset_index": "7",
                                                  "task_type": "multiple_choice", "answer_format": "multiple_choice",
                                                  "domain": "vqa", "image_count": 1, "evidence_category": "REAL_AGENT",
                                                  "question": "Which way?"})
    (run / "events.jsonl").write_text(json.dumps({"event_type": "RUN_STARTED", "timestamp": "2026-12-01T00:00:00+00:00"}) + "\n")
    return runs


def test_explorer_endpoints_are_authenticated_label_free_and_suite_aware(tmp_path):
    runs = _suite(tmp_path)
    client = TestClient(create_app(runs, viewer_token="viewer", evaluator_token="evaluator"))
    assert client.get("/api/benchmarks").status_code == 401
    headers = {"x-studio-token": "viewer"}
    catalog = client.get("/api/benchmarks", headers=headers).json()
    assert catalog["suite"]["suite_id"] == "bmtest"
    assert catalog["suite"]["runs_dir"].endswith("runs")
    record = next(b for b in catalog["benchmarks"] if b["dataset_id"] == "RealWorldQA")
    assert record["in_suite"] and record["selected_example_count"] == 2 and record["completed_example_count"] == 1
    assert record["evaluation_status"] == "EVALUATED"
    for key in ("metrics", "per_row", "reference"):
        assert key not in record
    examples = client.get("/api/benchmarks/RealWorldQA/examples", headers=headers).json()
    states = {e["row_position"]: e for e in examples["examples"]}
    assert states[9]["state_label"] == "Ready — not yet executed" and states[9]["runs"] == []
    assert states[7]["runs"][0]["run_id"] == "bmtest__RealWorldQA__r00007__a1" and states[7]["attempts"] == 1
    body = json.dumps(examples) + json.dumps(record)
    for sealed in SEALED:
        assert sealed not in body
    coverage = client.get("/api/coverage", headers=headers).json()
    assert coverage["tiers"]["TABLE1"]["selected"] == 2 and coverage["table1_supported"] == 1
    assert client.get("/api/benchmarks/..%2F..%2Fetc/examples", headers=headers).status_code in {404, 422}
    assert client.get("/api/benchmarks/bad name/examples", headers=headers).status_code == 422


def test_run_index_exposes_public_identity_and_metrics_only(tmp_path):
    runs = _suite(tmp_path)
    record = list_runs(runs)[0]
    assert record["dataset_task"]["dataset"] == "RealWorldQA" and "question" not in record["dataset_task"]
    assert record["usage"] == {"tool_calls": 2, "model_requests": 6}
    assert record["plans"] == {"proposed": 0, "valid": 0, "invalid": 0}
    assert record["final_answer"] == "B" and record["answer_ready_seconds"] == 3.5
    # The index is cached until a run file changes.
    again = list_runs(runs)[0]
    assert again == record
    _write(runs / record["run_id"] / "run_state.json", {"status": "FAILED"})
    assert list_runs(runs)[0]["status"] == "FAILED"


def test_static_bundle_includes_benchmark_module():
    static = Path(__file__).resolve().parents[2] / "openvlharness/studio/static"
    html = (static / "index.html").read_text()
    assert html.index("/static/benchmarks.js") < html.index("/static/app.js")
    assert "onsubmit" not in html and "bench-explorer" in html and "search-evidence" in html
    assert "FSC147_val ${row}" not in (static / "app.js").read_text()
