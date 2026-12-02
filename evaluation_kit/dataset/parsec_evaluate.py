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


def _hallusion_complete_groups(dataset, positions: list[int]) -> bool:
    """True when the rows form complete (l2-category, set_id) groups of the split."""
    data = dataset.data
    key = [f"{data.iloc[i]['l2-category']}|{str(data.iloc[i]['index']).split('_')[3]}" for i in range(len(data))]
    chosen = set(positions)
    groups = {key[i] for i in chosen}
    return all((i in chosen) == (key[i] in groups) for i in range(len(data)) if key[i] in groups)


def _judge_identity(judge_config: str | None, kwargs: dict) -> dict:
    record = {"judge_model": kwargs.get("model"), "judge_configuration": judge_config}
    if judge_config and Path(judge_config).is_file():
        record["judge_configuration_sha256"] = hashlib.sha256(Path(judge_config).read_bytes()).hexdigest()
    return record


SCORE_COLUMNS = ("hit", "score", "correct", "is_correct", "judge_correct", "acc", "match", "exact_match",
                 "MRA", "mra", "relative_accuracy", "judge", "judge_result", "extracted", "extracted_answer",
                 "parsed_prediction", "abs_error", "ap", "AP")


def per_row_results(output: Path, indices: list[str]) -> dict[str, dict]:
    """Collect per-row diagnostic fields from evaluator intermediate files (labelled diagnostics)."""
    from evaluation_kit.smp import load

    wanted = set(map(str, indices))
    rows: dict[str, dict] = {}
    for path in sorted(output.rglob("*")):
        if path.suffix not in {".xlsx", ".tsv", ".csv", ".json", ".pkl"} or path.name in {"predictions.tsv", "evaluation.json"}:
            continue
        try:
            data = load(str(path))
        except Exception:  # noqa: BLE001 - heterogeneous evaluator outputs
            continue
        if not isinstance(data, pd.DataFrame) or "index" not in data.columns:
            continue
        columns = [c for c in data.columns if c in SCORE_COLUMNS]
        if not columns:
            continue
        for _, row in data.iterrows():
            key = str(row["index"])
            if key not in wanted:
                continue
            entry = rows.setdefault(key, {})
            for column in columns:
                value = row[column]
                if isinstance(value, float) and value != value:
                    continue
                entry[f"{path.stem}:{column}" if column in entry else column] = (
                    value.item() if hasattr(value, "item") else value)
            entry.setdefault("_sources", []).append(path.name)
    return rows


def evaluate_runs(
    name: str, runs: list[Path], output: Path, *, judge_config: str | None = None, publish_studio: bool = False,
    accept_nonterminal: bool = False,
) -> dict:
    """Run the registered evaluator in a separate, private evaluation directory.

    ``accept_nonterminal`` scores runs that never reached a terminal state (for example
    killed at the suite's wall-clock limit) as failed predictions instead of refusing.
    """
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
            if not accept_nonterminal:
                raise ValueError(f"{run.name}: run is not terminal")
            final, state = {"final_answer": None}, {"status": "TIMED_OUT"}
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
    results["evaluation_scope_note"] = (
        "Subset diagnostics on the selected rows only; not a reproduction of the paper's full-split score."
        if partial else "Full split")
    try:
        if partial and name == "HallusionBench":
            if not _hallusion_complete_groups(dataset, sorted(predictions)):
                raise ValueError("HallusionBench group scores need complete (l2-category, set_id) groups")
            results["scope"] = "subset_complete_groups"
        if judge_config and not Path(judge_config).is_file():
            raise ValueError("Judge configuration file is missing")
        if info.judge_requirement == "none" or judge_config is None:
            kwargs = {"model": "exact_matching", "nproc": 1}
        else:
            kwargs = load_judge_config(judge_config)
        results.update(_judge_identity(judge_config if kwargs.get("model") != "exact_matching" else None, kwargs))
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
            # Some evaluators add one column per (empty) category; drop all-empty columns and
            # disambiguate any remaining duplicate names so every metric survives serialization.
            metrics = metrics.loc[:, ~metrics.isna().all()]
            if not metrics.columns.is_unique:
                seen: dict[str, int] = {}
                names = []
                for column in map(str, metrics.columns):
                    seen[column] = seen.get(column, 0) + 1
                    names.append(column if seen[column] == 1 else f"{column}_{seen[column]}")
                metrics = metrics.set_axis(names, axis=1)
            metrics = json.loads(metrics.to_json(orient="records", double_precision=15))
        elif isinstance(metrics, dict):
            metrics = json.loads(pd.Series(metrics).to_json(double_precision=15))
        results["metrics"] = metrics
        results["per_row"] = per_row_results(output, [predictions[p][2]["dataset_index"] for p in predictions])
    except (OSError, ValueError, ImportError, NotImplementedError) as exc:
        results.update(status="BLOCKED", reason=str(exc))
    except Exception as exc:  # noqa: BLE001 - isolate evaluator failures in the report
        results.update(status="FAILED", reason=f"{type(exc).__name__}: {exc}"[:500])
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
                **{key: results[key] for key in ("judge_model", "judge_configuration", "evaluation_scope_note")
                   if key in results},
                "row": (results.get("per_row") or {}).get(task["dataset_index"]),
                "run_id": run.name, "prompt_sha256": task["prompt_sha256"],
                "prediction_sha256": hashlib.sha256(prediction.encode()).hexdigest(),
            }
            if results.get("metrics") is not None:
                record["metrics"] = results["metrics"]
            # The newest official evaluation of this exact run and prediction supersedes older ones.
            temporary = path.with_suffix(".tmp")
            with temporary.open("w", encoding="utf-8") as stream:
                json.dump(record, stream, ensure_ascii=False, default=str)
                stream.write("\n")
            os.chmod(temporary, 0o600)
            temporary.replace(path)
    return results
