"""Evaluate a frozen benchmark suite with each benchmark's official evaluator.

For every selected example the *actual final* run is used: the last attempt that
reached a final state (completed, failed, budget-exhausted or timed out). Failed and
timed-out investigations are scored as failed predictions, never dropped. Results are
subset diagnostics on the selected rows and are labelled as such.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .benchmark_catalog import BENCHMARKS
from .benchmark_runs import _read, _write, load_status, suite_dir

FINAL_STATES = {"COMPLETED", "FAILED", "BUDGET_EXHAUSTED", "TIMED_OUT"}


def final_runs(directory: Path, dataset: str) -> tuple[list[Path], list[dict[str, Any]]]:
    selection = _read(directory / dataset / "selected_examples.json", {"examples": []})
    status = load_status(directory, dataset)
    chosen, missing = [], []
    for example in selection["examples"]:
        row = str(example["row_position"])
        attempts = [a for a in status["examples"].get(row, {}).get("attempts", []) if a.get("state") in FINAL_STATES]
        if not attempts:
            missing.append({"row_position": int(row), "state": status["examples"].get(row, {}).get("state", "READY")})
            continue
        chosen.append(directory / "runs" / attempts[-1]["run_id"])
    return chosen, missing


def evaluate_suite(suite_id: str, datasets: list[str] | None = None, *, judge_config: str | None,
                   publish_studio: bool = False) -> dict[str, dict[str, Any]]:
    from .parsec_evaluate import evaluate_runs

    directory = suite_dir(suite_id)
    manifest = _read(directory / "manifest.json")
    if manifest is None:
        raise ValueError(f"Suite {suite_id} not found")
    results = {}
    for name in datasets or list(manifest["datasets"]):
        runs, missing = final_runs(directory, name)
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        output = directory / name / "evaluation" / stamp
        if not runs:
            result = {"dataset": name, "status": "EVALUATION_PENDING", "reason": "No example has a final run yet",
                      "not_run": missing}
        else:
            spec = BENCHMARKS[name]
            judge = judge_config if spec.judge_requirement != "none" else None
            result = evaluate_runs(name, runs, output, judge_config=judge, publish_studio=publish_studio,
                                   accept_nonterminal=True)
            result["not_run"] = missing
            result["evaluation_directory"] = str(output.relative_to(directory))
            result["judge_matches_paper"] = _judge_matches_paper(name, result.get("judge_model"))
        result["evaluated_at"] = datetime.now(UTC).isoformat()
        _write(directory / name / "evaluation" / "summary.json", result)
        results[name] = result
    return results


_PAPER_QWEN_JUDGED = {"SimpleVQA", "SimpleVQA_300", "FREAK_VQA"}


def _judge_matches_paper(name: str, judge_model: str | None) -> str:
    spec = BENCHMARKS[name]
    if spec.judge_requirement == "none":
        return "not_applicable (rule-based metric)"
    if judge_model in (None, "exact_matching"):
        return "rule-based extraction only"
    if name in _PAPER_QWEN_JUDGED or spec.judge_requirement == "optional_fallback":
        return "yes (paper used Qwen3-VL-8B-Instruct for this judge/extractor role)"
    return "no (paper used GPT-4o; this is a local Qwen3-VL-8B-Instruct alternative judge)"


def summary_table(suite_id: str) -> list[dict[str, Any]]:
    directory = suite_dir(suite_id)
    manifest = _read(directory / "manifest.json")
    return [dict(dataset=name, **(_read(directory / name / "evaluation" / "summary.json", {}) or {}))
            for name in manifest["datasets"]]


def json_dump(value: Any) -> str:
    return json.dumps(value, indent=2, default=str)
