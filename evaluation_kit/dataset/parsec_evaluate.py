"""Export terminal multi-agent predictions in the existing evaluator format."""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

import pandas as pd

from evaluation_kit.runner import FAIL_MSG
from evaluation_kit.smp import dump
from evaluation_kit.utils.judge_utils import load_judge_config
from openvlharness.studio.reference import TERMINAL
from openvlharness.studio.replay import read_json

from .local_access import local_only
from .parsec import SCHEMA, benchmark, load_local_dataset, verify_public_task
from .utils.judge_cache import require_judge_for


def _detections(run: Path, image_count: int):
    # Official single-image evaluators compare pixel boxes in the original frame.
    # Crops and other views remain in the recorded trajectories.
    if image_count != 1:
        return []
    records = []
    for path in sorted(run.glob("workers/*/trajectory.json")):
        initial = read_json(path, {}) or {}
        phases = [initial]
        for key, value in initial.items():
            if key.endswith("_rounds") and isinstance(value, list):
                phases.extend(value)
        for phase in phases:
            for detection in phase.get("tool_detections", []):
                if detection.get("image_ref") == "input_image_1":
                    records.append({**detection, "actor": path.parent.name, "tool_call_idx": len(records)})
    return records


def evaluate_runs(
    name: str, runs: list[Path], output: Path, *, judge_config: str | None = None, publish_studio: bool = False
) -> dict:
    """Run the registered evaluator in a separate, private evaluation directory."""
    for run in runs:
        if output.resolve().is_relative_to(run.resolve()):
            raise ValueError("Evaluation output must be outside the inference run directory")
    dataset = load_local_dataset(name)
    info = benchmark(name)
    if dataset is None or info.paper_membership == "CUSTOM":
        raise ValueError("No registered official evaluator for this dataset")
    predictions = {}
    for run in runs:
        task = read_json(run / "inputs" / "dataset_task.json", {})
        final = read_json(run / "final_result.json", None)
        state = read_json(run / "run_state.json", {})
        if not isinstance(task, dict) or task.get("dataset") != name or task.get("schema_version") != SCHEMA:
            raise ValueError(f"{run.name}: missing verified {name} task identity")
        if not isinstance(final, dict) or state.get("status") not in TERMINAL:
            raise ValueError(f"{run.name}: run is not terminal")
        verify_public_task(dataset, task)
        position = int(task["row_position"])
        if position in predictions:
            raise ValueError(f"Duplicate predictions for position {position}")
        answer = final.get("final_answer")
        if state["status"] != "COMPLETED" or answer is None or answer == "":
            answer = FAIL_MSG
        if not isinstance(answer, str):
            answer = json.dumps(answer, ensure_ascii=False)
        predictions[position] = (answer, run, task)
    if not predictions:
        raise ValueError("Supply at least one terminal run")
    partial = len(predictions) != len(dataset.data)
    rows = dataset.data.iloc[sorted(predictions)].copy()
    rows["prediction"] = [predictions[pos][0] for pos in sorted(predictions)]
    rows = rows.drop(columns=["image"], errors="ignore")
    output.mkdir(parents=True, mode=0o700, exist_ok=False)
    os.chmod(output, 0o700)
    prediction_path = output / "predictions.tsv"
    dump(rows, str(prediction_path))
    for _, run, task in predictions.values():
        detections = _detections(run, task["image_count"])
        if detections and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", task["dataset_index"]):
            path = output / "tool_detections" / f"{task['dataset_index']}.json"
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(detections, ensure_ascii=False), encoding="utf-8")

    results = {
        "dataset": name, "scope": "subset" if partial else "full_split",
        "rows": len(rows), "split_rows": len(dataset.data),
        "execution_failures": sum(v[0] == FAIL_MSG for v in predictions.values()),
        "runs": {str(pos): record[1].name for pos, record in predictions.items()},
    }
    try:
        if partial and name == "HallusionBench":
            raise ValueError("HallusionBench group scores require the full split")
        kwargs = {"model": "exact_matching", "nproc": 1} if judge_config is None else load_judge_config(judge_config)
        if judge_config and not Path(judge_config).is_file():
            raise ValueError("Judge configuration file is missing")
        if judge_config is None and info.judge_requirement == "required":
            kwargs["model"] = None
        require_judge_for(type(dataset), name, kwargs)
        if judge_config is None and info.judge_requirement == "required":
            raise ValueError("Dataset requires an explicitly configured judge")
        with local_only():
            metrics = dataset.evaluate(str(prediction_path), **kwargs)
        if metrics is None:
            raise ValueError("The official evaluator returned no metrics")
        results["status"] = "EVALUATED"
        if isinstance(metrics, pd.DataFrame):
            metrics = json.loads(metrics.to_json(orient="records", double_precision=15))
        elif isinstance(metrics, dict):
            metrics = json.loads(pd.Series(metrics).to_json(double_precision=15))
        results["metrics"] = metrics
    except (OSError, ValueError, ImportError, NotImplementedError) as exc:
        results.update(status="BLOCKED", reason=str(exc))
    except Exception as exc:  # noqa: BLE001 - isolate evaluator failures in the report
        results.update(status="FAILED", reason=type(exc).__name__)
    (output / "evaluation.json").write_text(json.dumps(results, indent=2, ensure_ascii=False, default=str) + "\n")
    if publish_studio:
        for prediction, run, task in predictions.values():
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", run.name):
                raise ValueError("Invalid Studio run ID")
            if prediction == FAIL_MSG:
                continue
            store = run.parent / ".references"
            store.mkdir(mode=0o700, exist_ok=True)
            path = store / f"{run.name}.evaluation.json"
            record = {
                **{key: results[key] for key in ("status", "scope", "rows", "split_rows", "dataset")},
                "run_id": run.name, "prompt_sha256": task["prompt_sha256"],
                "prediction_sha256": hashlib.sha256(prediction.encode()).hexdigest(),
            }
            if results.get("metrics") is not None:
                record["metrics"] = results["metrics"]
            with path.open("x", encoding="utf-8") as stream:
                json.dump(record, stream, ensure_ascii=False, default=str)
                stream.write("\n")
    return results
