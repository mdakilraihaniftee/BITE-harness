"""Benchmark catalog, preparation, selection, sealing, evaluation bridge, and suite runner."""

from __future__ import annotations

import base64
import io
import json
import os
from pathlib import Path

import pandas as pd
import pytest
from PIL import Image

from evaluation_kit.dataset import DATASET_CLASSES
from evaluation_kit.dataset import benchmark_runs as runs
from evaluation_kit.dataset import benchmark_suite as suite
from evaluation_kit.dataset.benchmark_catalog import BENCHMARKS, SUITES
from evaluation_kit.dataset.parsec import benchmark, build_public_task, catalog, verify_public_task

ROOT = Path(__file__).resolve().parents[2]
TABLE1 = [
    "FSC147_val", "CountQA", "FSCD_147_bbox_val", "FSCD_LVIS_bbox_val", "ODinW13_bbox_val_qwen3",
    "MMSearch", "MMSearchPlus", "RealXBench", "FVQA_test", "hle", "BrowseCompVL",
    "RealWorldQA", "SimpleVQA", "HallusionBench", "FREAK_VQA", "FREAK_MCQ", "VStarBench",
    "MMSIBench_wo_circular", "ERQA", "EmbSpatialBench", "SparBench_tiny", "MindCubeBench_tiny_raw_qa",
]


def _png(color=(200, 10, 10), size=(8, 6)) -> str:
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()


class FakeDataset:
    """Minimal loader: prompt reads only question/image/options, like the real MCQ loaders."""

    def __init__(self, data, img_root="."):
        self.data = data
        self.img_root = img_root

    def build_prompt(self, line):
        row = self.data.iloc[line] if isinstance(line, int) else line
        parts = []
        for value in str(row["image"]).split("|") if "image" in row and isinstance(row["image"], str) else []:
            parts.append({"type": "image", "value": value if value.startswith("data:") else f"data:image/png;base64,{value}"})
        text = str(row["question"])
        for option in "ABCD":
            if option in row and isinstance(row[option], str):
                text += f"\n{option}. {row[option]}"
        parts.append({"type": "text", "value": text})
        return parts


class LeakyDataset(FakeDataset):
    """A broken loader whose prompt depends on the label: the projection must catch it."""

    def build_prompt(self, line):
        parts = super().build_prompt(line)
        row = self.data.iloc[line] if isinstance(line, int) else line
        if "answer" in row:
            parts[-1]["value"] += f"\nHint: {row['answer']}"
        return parts


# ---- registry and catalog -------------------------------------------------------------

def test_every_table1_identifier_is_catalogued_and_registered():
    assert SUITES["table1"] == TABLE1
    registered = {name for cls in DATASET_CLASSES for name in cls.supported_datasets()}
    for name in TABLE1 + SUITES["extended"] + SUITES["subsets"]:
        assert name in registered, name
        info = benchmark(name)
        assert info.display_tier in {"TABLE1", "EXTENDED", "SUBSET"}
        assert info.loader_class != "custom TSV"


def test_split_is_explicit_not_the_last_name_token():
    assert benchmark("ODinW13_bbox_val_qwen3").split == "val"
    assert benchmark("MindCubeBench_tiny_raw_qa").split == "tiny"
    assert BENCHMARKS["FVQA_test_300"].parent == "FVQA_test"


def test_unknown_or_malicious_identifiers_are_rejected():
    for name in ("../etc/passwd", "a b", "", "x" * 200):
        with pytest.raises(ValueError):
            benchmark(name)
    with pytest.raises(ValueError):
        suite.prepare("NotARealBenchmark")
    with pytest.raises(ValueError):
        runs.suite_dir("../escape")


def test_listing_is_filesystem_only_and_reports_missing_data(tmp_path, monkeypatch):
    monkeypatch.setenv("LMUData", str(tmp_path))
    import urllib.request

    def forbidden(*args, **kwargs):
        raise AssertionError("listing must not touch the network")

    monkeypatch.setattr(urllib.request, "urlopen", forbidden)
    monkeypatch.setattr(urllib.request, "urlretrieve", forbidden)
    records = {row["dataset_id"]: row for row in catalog()}
    assert records["RealWorldQA"]["local_data_status"] == "NOT_PRESENT"
    assert suite.local_status("LVIS_bbox_val_federated")["local_data_status"] == "REQUIRES_ANNOTATIONS"
    assert suite.prepare("RealWorldQA", allow_download=False)["local_data_status"] in {"NOT_PRESENT", "PREPARED"}
    assert not (tmp_path / "RealWorldQA.tsv").exists() or suite.local_status("RealWorldQA")["local_data_status"] == "PREPARED"


def test_safe_extract_rejects_path_traversal(tmp_path):
    import zipfile

    archive = tmp_path / "bad.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("../escape.txt", "x")
    with pytest.raises(ValueError):
        suite._safe_extract(archive, tmp_path / "out")
    assert not (tmp_path / "escape.txt").exists()


# ---- selection ------------------------------------------------------------------------

def _frame(rows=12, images=1):
    image = "|".join([_png()] * images)
    return pd.DataFrame({
        "index": [f"q{i}" for i in range(rows)], "question": [f"Question {i}?" for i in range(rows)],
        "image": [image] * rows, "A": ["yes"] * rows, "B": ["no"] * rows,
        "answer": ["A"] * rows, "category": ["x" if i % 2 else "y" for i in range(rows)],
    })


def test_selection_is_reproducible_stratified_and_outcome_independent(monkeypatch):
    monkeypatch.setitem(BENCHMARKS, "RealWorldQA", BENCHMARKS["RealWorldQA"].__class__(
        **{**BENCHMARKS["RealWorldQA"].__dict__, "subtype_column": "category"}))
    dataset = FakeDataset(_frame())
    first = suite.select_examples("RealWorldQA", dataset)
    second = suite.select_examples("RealWorldQA", FakeDataset(_frame()))
    assert [e["row_position"] for e in first["examples"]] == [e["row_position"] for e in second["examples"]]
    assert len(first["examples"]) == 5
    assert set(first["subtypes_represented"]) == {"x", "y"}
    assert all(e["prompt_matches_full_row"] for e in first["examples"])
    other_seed = suite.select_examples("RealWorldQA", FakeDataset(_frame()), seed=1)
    assert [e["row_position"] for e in other_seed["examples"]] != [e["row_position"] for e in first["examples"]]


def test_missing_or_corrupt_image_is_excluded_in_frozen_order():
    data = _frame()
    data.loc[:, "image"] = ["not-an-image"] * 3 + [_png()] * 9
    selection = suite.select_examples("RealWorldQA", FakeDataset(data))
    assert len(selection["examples"]) == 5
    bad = {0, 1, 2}
    assert not bad & {e["row_position"] for e in selection["examples"]}
    excluded = {p for item in selection["exclusions"] for p in item["positions"]}
    assert excluded <= bad


def test_projection_detects_a_prompt_that_depends_on_sealed_columns():
    selection = suite.select_examples("RealWorldQA", LeakyDataset(_frame()))
    assert not selection["examples"]
    assert all("public field" in item["reason"] for item in selection["exclusions"])


def test_hallusionbench_selects_complete_groups():
    rows = []
    for l2 in ("VD_illusion", "VS_chart"):
        for set_id in range(3):
            for figure in range(2):
                for question in range(2):
                    rows.append({"index": f"{l2}_1_{set_id}_{figure}_{question}", "l2-category": l2,
                                 "category": l2[:2], "question": "Is it?", "image": _png(), "answer": "Yes"})
    data = pd.DataFrame(rows)
    selection = suite.select_examples("HallusionBench", FakeDataset(data))
    groups = {e["group_id"] for e in selection["examples"]}
    assert selection["complete_group_count"] == len(groups) >= 2
    for group in groups:
        members = [r for r in rows if f"{r['l2-category']}|set{r['index'].split('_')[3]}" == group]
        chosen = [e for e in selection["examples"] if e["group_id"] == group]
        assert len(chosen) == len(members) == 4
    from evaluation_kit.dataset.parsec_evaluate import _hallusion_complete_groups

    positions = [e["row_position"] for e in selection["examples"]]
    assert _hallusion_complete_groups(FakeDataset(data), positions)
    assert not _hallusion_complete_groups(FakeDataset(data), positions[:-1])


def test_multi_image_order_and_interleaving_are_preserved():
    red, blue = _png((255, 0, 0)), _png((0, 0, 255), size=(5, 9))
    data = pd.DataFrame({"index": ["m0"], "question": ["Compare Image 1 and Image 2."],
                         "image": [f"{red}|{blue}"], "answer": ["A"]})
    prompt, task = build_public_task(FakeDataset(data), "MMSIBench_wo_circular", 0)
    assert [part["type"] for part in prompt] == ["image", "image", "text"] == task["interleaving"]
    assert [image["alias"] for image in task["images"]] == ["input_image_1", "input_image_2"]
    assert (task["images"][0]["width"], task["images"][1]["height"]) == (8, 9)
    swapped = pd.DataFrame({**data.to_dict(orient="list"), "image": [f"{blue}|{red}"]})
    _, other = build_public_task(FakeDataset(swapped), "MMSIBench_wo_circular", 0)
    assert other["prompt_sha256"] != task["prompt_sha256"]
    with pytest.raises(ValueError):
        verify_public_task(FakeDataset(swapped), {**task, "dataset": "MMSIBench_wo_circular"})


def test_text_only_rows_are_supported_and_empty_prompts_rejected():
    data = pd.DataFrame({"index": ["t0", "t1"], "question": ["What is 2+2?", "   "], "answer": ["4", "x"]})
    prompt, task = build_public_task(FakeDataset(data), "RealWorldQA", 0)
    assert task["image_count"] == 0 and prompt[0]["type"] == "text"
    with pytest.raises(ValueError):
        build_public_task(FakeDataset(data), "RealWorldQA", 1)


def test_runtime_task_contract_carries_no_label_fields():
    data = _frame()
    data["alternative_gt_answers"] = ["secret"] * len(data)
    data["explanation"] = ["because"] * len(data)
    prompt, task = build_public_task(FakeDataset(data), "RealWorldQA", 0)
    serialized = json.dumps([prompt, task])
    for sealed in ("secret", "because", '"answer"'):
        assert sealed not in serialized
    assert {"A", "B"} <= set(task["question"].replace(".", " ").split()) or "yes" in task["question"]


# ---- evaluation bridge helpers ---------------------------------------------------------

def test_judge_identity_and_paper_comparison_are_labelled():
    from evaluation_kit.dataset.benchmark_evaluation import _judge_matches_paper

    assert _judge_matches_paper("FSC147_val", None).startswith("not_applicable")
    assert _judge_matches_paper("MMSearch", "Qwen/Qwen3-VL-8B-Instruct").startswith("no (paper used GPT-4o")
    assert _judge_matches_paper("SimpleVQA", "Qwen/Qwen3-VL-8B-Instruct").startswith("yes")


def test_per_row_results_read_evaluator_outputs(tmp_path):
    from evaluation_kit.dataset.parsec_evaluate import per_row_results

    pd.DataFrame({"index": ["a", "b", "c"], "hit": [1, 0, 1], "answer": ["X", "Y", "Z"]}).to_csv(tmp_path / "x_result.csv", index=False)
    rows = per_row_results(tmp_path, ["a", "b"])
    assert rows["a"]["hit"] == 1 and rows["b"]["hit"] == 0 and "c" not in rows
    assert "answer" not in rows["a"]


def test_final_run_is_the_last_final_attempt_not_the_best(tmp_path, monkeypatch):
    from evaluation_kit.dataset.benchmark_evaluation import final_runs

    directory = tmp_path / "s"
    (directory / "D").mkdir(parents=True)
    runs._write(directory / "D" / "selected_examples.json", {"examples": [{"row_position": 3}, {"row_position": 4}]})
    runs._write(directory / "D" / "status.json", {"examples": {"3": {"attempts": [
        {"state": "RUNNING", "run_id": "r1"}, {"state": "BLOCKED_BY_SERVICE", "run_id": "r1"},
        {"state": "RUNNING", "run_id": "r2"}, {"state": "TIMED_OUT", "run_id": "r2"}]}}})
    chosen, missing = final_runs(directory, "D")
    assert [path.name for path in chosen] == ["r2"]
    assert missing == [{"row_position": 4, "state": "READY"}]


# ---- suite runner guards ----------------------------------------------------------------

def _frozen(tmp_path, monkeypatch, cap):
    monkeypatch.setattr(runs, "SUITES_ROOT", tmp_path)
    selection = {"examples": [{"row_position": 0, "formatted_prompt_hash": "h0"}]}
    config = dict(runs.DEFAULT_RUN_CONFIG)
    return runs.freeze_suite("t1", ["RealWorldQA"], {"RealWorldQA": selection}, config=config, readiness=None,
                             search_call_cap=cap, suite_name="test")


def test_search_cap_blocks_runs_before_launch(tmp_path, monkeypatch):
    _frozen(tmp_path, monkeypatch, cap=0)
    launched = []
    monkeypatch.setattr(runs, "run_example", lambda *a, **k: launched.append(a))
    summary = runs.run_suite("t1")
    assert not launched and summary["blocked_by_search_cap"] == 1
    assert runs.example_state(tmp_path / "t1", "RealWorldQA", 0) == "BLOCKED_BY_AUTHORIZATION"


def test_resume_refuses_a_changed_configuration(tmp_path, monkeypatch):
    directory = _frozen(tmp_path, monkeypatch, cap=100)
    manifest = json.loads((directory / "manifest.json").read_text())
    manifest["configuration"]["fingerprint"] = "different"
    (directory / "manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="configuration changed"):
        runs.run_suite("t1")
    with pytest.raises(ValueError, match="different configuration"):
        _frozen(tmp_path, monkeypatch, cap=100)


def test_changed_selection_cannot_be_merged_into_a_suite(tmp_path, monkeypatch):
    _frozen(tmp_path, monkeypatch, cap=10)
    with pytest.raises(ValueError, match="frozen selection differs"):
        runs.freeze_suite("t1", ["RealWorldQA"], {"RealWorldQA": {"examples": [
            {"row_position": 1, "formatted_prompt_hash": "other"}]}}, config=dict(runs.DEFAULT_RUN_CONFIG),
            readiness=None, search_call_cap=10, suite_name="test")


def test_run_ids_are_valid_studio_identifiers():
    import re

    run_id = runs.run_id_for("bm654", "MindCubeBench_tiny_raw_qa", 123, 2)
    assert re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", run_id)
    assert run_id != runs.run_id_for("bm654", "MindCubeBench_tiny_raw_qa", 123, 1)


def test_failure_classification():
    assert runs._classify(0, {"run_status": "COMPLETED"}, False, "") == "COMPLETED"
    assert runs._classify(1, {"run_status": "RUNNING"}, True, "") == "TIMED_OUT"
    assert runs._classify(1, {"run_status": "FAILED", "failure_reason": "ConnectionError: refused"}, False, "") == "BLOCKED_BY_SERVICE"
    assert runs._classify(1, {"run_status": "FAILED", "failure_reason": "ValueError"}, False, "") == "FAILED"
    assert runs._classify(1, {"run_status": "BUDGET_EXHAUSTED"}, False, "") == "BUDGET_EXHAUSTED"


# ---- real prepared data (skipped when the release is not prepared locally) -------------

PREPARED = (ROOT / "data" / "RealWorldQA.tsv").is_file() and (ROOT / "data" / "MMSIBench_wo_circular.tsv").is_file()


@pytest.mark.skipif(not PREPARED, reason="official release data not prepared locally")
def test_real_selected_examples_rebuild_identically(monkeypatch):
    monkeypatch.setenv("LMUData", str(ROOT / "data"))
    from evaluation_kit.dataset.parsec import load_local_dataset

    frozen = ROOT / "outputs/parsec_vl/benchmarks/bm654"
    for name in ("RealWorldQA", "MMSIBench_wo_circular", "HallusionBench"):
        selection_path = frozen / name / "selected_examples.json"
        if not selection_path.is_file():
            pytest.skip("suite bm654 not frozen locally")
        selection = json.loads(selection_path.read_text())
        dataset = load_local_dataset(name)
        for example in selection["examples"][:3]:
            _, task = build_public_task(dataset, name, example["row_position"])
            assert task["prompt_sha256"] == example["formatted_prompt_hash"]
            assert task["dataset_index"] == example["official_sample_id"]
            assert [i["identity"] for i in task["images"]] == example["input_image_hashes"]


@pytest.mark.skipif(not (ROOT / "outputs/parsec_vl/benchmarks/bm654/FSC147_val/evaluation/summary.json").is_file()
                    or not (ROOT / "data" / "FSC147_val.tsv").is_file(), reason="bm654 evaluations not present locally")
def test_bridge_scores_equal_the_direct_official_evaluator(tmp_path, monkeypatch):
    """Same predictions file, evaluated directly with the loader, gives identical metrics."""
    import shutil

    monkeypatch.setenv("LMUData", str(ROOT / "data"))
    from evaluation_kit.dataset.local_access import local_only
    from evaluation_kit.dataset.parsec import load_local_dataset

    for name in ("FSC147_val", "CountQA", "FSCD_147_bbox_val"):
        summary = json.loads((ROOT / f"outputs/parsec_vl/benchmarks/bm654/{name}/evaluation/summary.json").read_text())
        if summary.get("status") != "EVALUATED":
            continue
        source = ROOT / "outputs/parsec_vl/benchmarks/bm654" / summary["evaluation_directory"] / "predictions.tsv"
        copy = tmp_path / name / "predictions.tsv"
        copy.parent.mkdir()
        shutil.copyfile(source, copy)
        # Detection evaluators read the tool-detection sidecars for confidence scores.
        if (source.parent / "tool_detections").is_dir():
            shutil.copytree(source.parent / "tool_detections", copy.parent / "tool_detections")
        with local_only():
            direct = load_local_dataset(name).evaluate(str(copy), model="exact_matching", nproc=1)
        if isinstance(direct, pd.DataFrame):
            direct = json.loads(direct.to_json(orient="records", double_precision=15))
        else:
            direct = json.loads(pd.Series(direct).to_json(double_precision=15))
        assert direct == summary["metrics"], name
