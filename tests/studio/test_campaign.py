"""Studio adapter checks using small fixtures and the local archive when present."""

import hashlib
import importlib.util
import json
from pathlib import Path
from zipfile import ZipFile

import pytest
from fastapi.testclient import TestClient

from openvlharness.studio.campaign import Campaign, observable, root_schedule
from openvlharness.studio.replay import normalize_event
from openvlharness.studio.server import create_app

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "outputs/b9-final-icaps-campaign"
HEADERS = {"X-Studio-Token": "viewer"}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def campaign(tmp_path):
    return tmp_path / "campaign"


def plan_row(method, *, deadline=7):
    return {
        "schema": "parsec-agentic-v1", "method": method, "plan_id": "same-plan",
        "dataset": "CountQA", "question_id": "sample-a", "run_id": f"run-{method}",
        "trace_path": "main/trace.json", "operating_point": "OP1", "status": "COMPLETED",
        "limits": {"budget_cap": 4, "deadline_s": deadline},
        "timing": {"clock": "monotonic seconds since investigation start", "evidence_ready_s": 2.241},
        "cost": {"budget_cap": 4, "committed_credits": 2},
        "scoring": {"correct": False}, "correct": False, "final_answer": "6",
    }


def test_catalog_is_paginated_and_only_offers_matched_operating_points(tmp_path, campaign):
    source = campaign / "native/runs/main-final/results.json"
    write(source, [plan_row("B9"), plan_row("B8"), plan_row("B3", deadline=6)])
    store = campaign / "b9-checkout/outputs/parsec_vl/icaps2027-agentic-experiments/run-B9/main/trace.json"
    write(store, {"timeline": [{"action": "p", "start": 0.0, "finish": 2.241, "charge": 2}], "decisions": []})
    before = source.read_bytes(), store.read_bytes()
    app = TestClient(create_app(tmp_path / "runs", viewer_token="viewer", evaluator_token="eval", campaign_dir=campaign))
    listing = "/api/campaign/development/records"
    assert app.get(listing).status_code == 401
    page = app.get(listing, headers=HEADERS, params={"offset": 1, "limit": 1}).json()
    assert page["total"] == 3
    assert [row["id"] for row in page["records"]] == ["development.0.1"]
    endpoint = "/api/campaign/records/development.0.0"
    result = app.get(endpoint, headers=HEADERS).json()
    assert result["execution"] == "physical"
    assert result["timeline"][0]["finish"] == result["outcome"]["timing"]["evidence_ready_s"] == 2.241
    assert result["outcome"]["committed"] == 2
    assert [row["method"] for row in result["matches"]] == ["B9", "B8"]
    assert "correct" not in result["outcome"]
    assert app.get(endpoint, headers={**HEADERS, "X-Studio-Evaluator-Token": "eval"}).json()["outcome"]["correct"] is False
    assert app.get(endpoint + "/assets/not-a-recorded-image", headers=HEADERS).status_code == 404
    assert app.get(endpoint.replace(".0.0", ".0.900"), headers=HEADERS).status_code == 404
    assert before == (source.read_bytes(), store.read_bytes())


def test_compact_zip_fallback_reads_a_single_trace(campaign):
    name = "BICAS-VL-ICAPS2027-FINAL-COMPACT-SCIENTIFIC-EVIDENCE.zip"
    archive = campaign / "archives" / name
    archive.parent.mkdir(parents=True)
    row = plan_row("B9")
    member = ("BICAS-VL-ICAPS2027-FINAL-COMPACT-EVIDENCE/07_INDEPENDENT_CONFIRMATION/"
              "execution_traces/run-B9/main/trace.json")
    trace = {"timeline": [{"action": "p", "start": 0.1, "finish": 1.2}], "decisions": []}
    with ZipFile(archive, "w") as zipped:
        zipped.writestr(member, json.dumps(trace))
    index = Campaign(campaign, None)
    assert index._physical_trace(row) == (trace, member)
    with pytest.raises(KeyError):
        index._physical_trace({**row, "trace_path": "../../../../outside.json"})


def test_modeled_jsonl_join_uses_world_and_preserves_line_provenance(campaign):
    directory = campaign / "results/modeled-v1"
    directory.mkdir(parents=True)
    records = [{"method": "B9", "plan_id": "p", "point": "OP1", "condition": "scale", "world": i,
                "paid_credits": 2, "evidence_ready_s": float(i + 1)} for i in range(2)]
    (directory / "world_records.jsonl").write_text(
        "malformed\n" + "\n".join(map(json.dumps, records)) + "\n", encoding="utf-8")
    (directory / "traces.jsonl").write_text("\n".join(map(json.dumps, [
        {**row, "timeline": [{"action": "z", "start": 0, "finish": row["evidence_ready_s"]}]}
        for row in reversed(records)])) + "\n", encoding="utf-8")
    index = Campaign(campaign, None)
    run = index.detail("modeled.0.2")
    assert run["execution"] == "modeled"
    assert run["record"]["world"] == 0
    assert run["timeline"][0]["finish"] == 1
    assert run["provenance"]["trace"].endswith("traces.jsonl:2")
    assert run["crops"] == []


def test_root_receipt_reconstruction_requires_exact_fingerprint():
    material = '[["0","3/2",null]]'
    witness = hashlib.sha256(material.encode()).hexdigest()[:24]
    decision = {"elastic": {"receipts": [{
        "kind": "LATENESS_ABSORBED", "history_version": "empty",
        "history": {"now": "1/10000", "starts": [], "outcomes": []},
        "rows": [[0, ["1/1000", "1501/1000", None]]],
    }]}}
    restored = root_schedule({"identity": witness}, [decision])
    assert restored["rows"] == [[0, ["0", "3/2", None]]]
    assert root_schedule({"identity": "unknown"}, [decision]) is None
    decision["elastic"]["receipts"][0]["history"]["starts"] = [[1, "1/10"]]
    assert root_schedule({"identity": witness}, [decision]) is None


def test_historical_event_upgrades_without_losing_tool_provenance():
    raw = {"event_id": "evt", "event_type": "TOOL_CALL_COMPLETED", "sequence": "6",
           "timestamp": "2026-12-01T12:00:00Z", "tool_name": "OCR_Tool", "status": "failed",
           "causal_refs": ["prior"], "artifact_refs": ["original"], "payload": {"text": "visible"}}
    event = normalize_event(raw)
    for field in ("event_id", "event_type", "timestamp", "tool_name", "status", "causal_refs", "artifact_refs", "payload"):
        assert event[field] == raw[field]
    assert event["sequence"] == 6
    with pytest.raises(ValueError):
        normalize_event({**raw, "sequence": "invalid"})
    assert observable({"content": "<thinking>private</thinking>visible", "reasoning_content": "private",
                       "acquisition_credits": 2}) == {"content": "visible", "acquisition_credits": 2}


@pytest.mark.skipif(not (ARCHIVE / "native/runs/main-final/results.json").is_file()
                    or importlib.util.find_spec("pandas") is None, reason="local frozen archive and dataset tools required")
def test_frozen_countqa_and_vstar_values():
    from openvlharness.studio.benchmarks import BenchmarkIndex

    index = Campaign(ARCHIVE, BenchmarkIndex(ROOT / "outputs/multi_agent").dataset)
    selected = index.catalog("development", method="B9", search="countqa_0016_q2")["records"][0]
    case = index.detail(selected["id"], evaluator=True)
    assert case["outcome"]["committed"] == 5
    assert case["outcome"]["timing"]["evidence_ready_s"] == pytest.approx(4.155, abs=0.001)
    assert case["outcome"]["final_answer"] == case["outcome"]["reference"] == "2"
    assert len(case["matches"]) == 6
    selected = index.catalog("development", dataset="VStarBench", method="B9-EarlyCommit", search="136")["records"][0]
    case = index.detail(selected["id"])
    if case["task"].get("unavailable"):
        pytest.skip(case["task"]["unavailable"])
    assert case["crops"][0]["box"] == (0, 0, 2250, 855)
    assert index.asset(selected["id"], "crop-za")[1] == "image/png"
