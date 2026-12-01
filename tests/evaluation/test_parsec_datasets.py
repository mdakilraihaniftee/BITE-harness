"""Tests for the downstream runner's public-input and evaluator boundaries."""

import base64
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
from PIL import Image

from evaluation_kit.dataset import SUPPORTED_DATASETS
from evaluation_kit.dataset.parsec import (
    MAIN_DOMAINS,
    SCHEMA,
    build_public_task,
    catalog,
    load_local_dataset,
    public_preview,
    verify_public_task,
)
from evaluation_kit.dataset.parsec_evaluate import _detections, evaluate_runs
from openvlharness.studio.reference import ReferenceResolver

LABEL = "EVALUATOR_LABEL_438961"


def _image(path, color):
    Image.new("RGB", (16, 12), color).save(path)
    return path


def test_registry_and_missing_data_never_build_loaders(tmp_path, monkeypatch):
    monkeypatch.setenv("LMUData", str(tmp_path))
    build = "evaluation_kit.dataset.parsec.build_dataset"

    def unexpected_load(*args):
        pytest.fail("The loader was called for a missing dataset")

    monkeypatch.setattr(build, unexpected_load)
    rows = catalog()
    assert {row["dataset_id"] for row in rows} == set(SUPPORTED_DATASETS)
    assert len(MAIN_DOMAINS) == 22
    assert {row["dataset_id"] for row in rows if row["paper_membership"] == "PAPER_MAIN"} == set(MAIN_DOMAINS)
    assert all(row["data_status"] == "DATA_MISSING" for row in rows)
    with pytest.raises(FileNotFoundError, match="local TSV missing"):
        load_local_dataset("MMSIBench_wo_circular")
    with pytest.raises(ValueError, match="Invalid"):
        load_local_dataset("../outside")


def test_checksum_mismatch_never_downloads(tmp_path, monkeypatch):
    monkeypatch.setenv("LMUData", str(tmp_path))
    (tmp_path / "FSC147_val.tsv").write_text("index\timage_path\tquestion\n")
    monkeypatch.setattr("evaluation_kit.dataset.image_base.download_file", lambda *_: pytest.fail("download attempted"))
    with pytest.warns(UserWarning, match="md5 does not match"), pytest.raises(FileNotFoundError, match="modified"):
        load_local_dataset("FSC147_val")


class Interleaved:
    def __init__(self, first, second):
        self.data = pd.DataFrame([{"index": 407, "question": "Compare the pictures.", "image_path": [first, second],
                                   "answer": LABEL, "boxes": LABEL, "gold_evidence": LABEL, "hint": "Use the original order."}])

    def build_prompt(self, position):
        row = self.data.iloc[position]
        assert "answer" not in row and "boxes" not in row and "gold_evidence" not in row
        return [{"type": "text", "value": row["hint"]},
                {"type": "image", "value": row["image_path"][0]},
                {"type": "text", "value": row["question"]},
                {"type": "image", "value": row["image_path"][1]}]


def test_multimodal_order_embedding_and_image_identity(tmp_path):
    first = _image(tmp_path / "first.png", "red")
    second = _image(tmp_path / "second.png", "blue")
    data = "data:image/png;base64," + base64.b64encode(second.read_bytes()).decode()
    dataset = Interleaved(str(first), data)
    prompt, task = build_public_task(dataset, "ERQA", 0, embedded_dir=tmp_path / "embedded")
    assert [item["type"] for item in prompt] == ["text", "image", "text", "image"]
    assert Path(prompt[3]["value"]).read_bytes() == second.read_bytes()
    assert [item["alias"] for item in task["images"]] == ["input_image_1", "input_image_2"]
    assert task["dataset_index"] == "407"
    assert LABEL not in json.dumps(task)
    verify_public_task(dataset, task)
    preview = public_preview(dataset, "ERQA", 0, "407")
    assert [item["type"] for item in preview["parts"]] == ["text", "image", "text", "image"]
    assert LABEL not in json.dumps(preview)
    _image(first, "green")
    with pytest.raises(ValueError, match="does not match"):
        verify_public_task(dataset, task)
    with pytest.raises(ValueError, match="outside"):
        build_public_task(dataset, "ERQA", -1)
    with pytest.raises(ValueError, match="missing"):
        build_public_task(Interleaved("missing.png", data), "ERQA", 0)


def _write_run(tmp, run_id, task, prediction, *, status="COMPLETED"):
    run = tmp / run_id
    (run / "inputs").mkdir(parents=True)
    (run / "inputs" / "dataset_task.json").write_text(json.dumps(task))
    (run / "run_state.json").write_text(json.dumps({"status": status}))
    (run / "final_result.json").write_text(json.dumps({"final_answer": prediction}))
    return run


def test_structured_reference_has_terminal_and_identity_checks(tmp_path):
    image = _image(tmp_path / "input.png", "blue")

    class FSCD147BBoxDataset:
        data = pd.DataFrame([{"index": "21_7", "image_path": str(image), "question": "Find it.", "answer": "[[1,2,3,4]]"}])

        def build_prompt(self, position):
            row = self.data.iloc[position]
            return [{"type": "image", "value": row["image_path"]}, {"type": "text", "value": row["question"] + " Use 0–1000."}]

    dataset = FSCD147BBoxDataset()
    _, task = build_public_task(dataset, "FSCD_147_bbox_val", 0)
    _write_run(tmp_path, "run", task, "[[1,2,3,4]]")
    _write_run(tmp_path, "active", task, None, status="RUNNING")
    _write_run(tmp_path, "mismatch", dict(task, prompt_sha256="wrong"), "[]")
    store = tmp_path / ".references"
    store.mkdir()
    resolver = ReferenceResolver(store, dataset_loader=lambda _: dataset)
    assert resolver.status(tmp_path, "run", evaluator=False)["state"] == "ACCESS_DENIED"
    assert resolver.status(tmp_path, "active", evaluator=True)["state"] == "SEALED"
    assert resolver.status(tmp_path, "mismatch", evaluator=True)["state"] == "REFERENCE_ERROR"
    release = resolver.status(tmp_path, "run", evaluator=True)
    assert release["state"] == "AVAILABLE"
    assert release["value"] == [[1, 2, 3, 4]]
    assert release["provenance"]["coordinate_frame"] == "normalized_xyxy_1000"
    assert release["evaluation_status"] == "REQUIRES_OFFICIAL_EVALUATION"
    metrics = store / "run.evaluation.json"
    metrics.write_text(json.dumps({
        "run_id": "run", "dataset": "FSCD_147_bbox_val", "prompt_sha256": task["prompt_sha256"],
        "prediction_sha256": hashlib.sha256(b"[[1,2,3,4]]").hexdigest(),
        "status": "EVALUATED", "scope": "subset", "rows": 1, "split_rows": 1286,
        "metrics": [{"AP": 50.0}],
    }))
    assert "official_evaluation" not in resolver.status(tmp_path, "run", evaluator=False)
    assert resolver.status(tmp_path, "run", evaluator=True)["official_evaluation"]["metrics"] == [{"AP": 50.0}]
    metrics.write_text(metrics.read_text().replace(task["prompt_sha256"], "stale"))
    assert "official_evaluation" not in resolver.status(tmp_path, "run", evaluator=True)


@pytest.mark.parametrize("dataset,blocked", [("FSC147_val", False), ("MMSearch", True)])
def test_prediction_export_keeps_annotations_in_evaluator_only(tmp_path, monkeypatch, dataset, blocked):
    from evaluation_kit.smp import load

    frame = pd.DataFrame([{"index": "a1", "answer": LABEL, "question": "A"},
                          {"index": "a2", "answer": "12", "question": "B"}])

    def evaluate(file, **kwargs):
        result = load(file)
        assert list(result["answer"]) == [LABEL]
        assert str(result.loc[0, "prediction"]) == "3"
        return {"called": 1}

    loader = SimpleNamespace(data=frame, evaluate=evaluate)
    monkeypatch.setattr("evaluation_kit.dataset.parsec_evaluate.load_local_dataset", lambda _: loader)
    monkeypatch.setattr("evaluation_kit.dataset.parsec_evaluate.verify_public_task", lambda *_: None)
    run = _write_run(tmp_path, "run", {"schema_version": SCHEMA, "dataset": dataset, "row_position": 0,
                                     "dataset_index": "a1", "image_count": 1}, "3")
    result = evaluate_runs(dataset, [run], tmp_path / "eval")
    assert result["scope"] == "subset" and result["rows"] == 1
    assert result["status"] == ("BLOCKED" if blocked else "EVALUATED")
    assert all(LABEL not in file.read_text() for file in run.rglob("*.json"))
    with pytest.raises(ValueError, match="outside"):
        evaluate_runs(dataset, [run], run / "private")
    with pytest.raises(ValueError, match="Duplicate"):
        evaluate_runs(dataset, [run, run], tmp_path / "other")


def test_detection_export_ignores_wrong_coordinate_frames(tmp_path):
    p = tmp_path / "workers" / "worker_01" / "trajectory.json"
    p.parent.mkdir(parents=True)
    p.write_text(json.dumps({"tool_detections": [
        {"image_ref": "input_image_1", "scores": [.1]},
        {"image_ref": "tool_gen_img_1", "scores": [.99]},
        {"image_ref": "input_image_2", "scores": [.8]},
    ]}))
    assert _detections(tmp_path, 2) == []
    assert _detections(tmp_path, 1) == [{"image_ref": "input_image_1", "scores": [.1], "actor": "worker_01", "tool_call_idx": 0}]
