"""Scoring through the repository's established evaluators (no new metrics).

Two layers, always labeled:

* ``official`` — ``evaluation_kit.dataset.parsec_evaluate.evaluate_runs``: the registered
  dataset evaluator on a subset of terminal run directories (the paper's scores);
* ``rule`` — a per-example diagnostic using the *same* rule extractors the evaluators use
  (``fsc147.parse_count``, ``matching_util.can_infer``, ``spatial_bench`` option match and
  mean relative accuracy, ``yorn.YOrN_Extraction``) so that each record carries an
  immediate correctness field. Formats needing an LLM judge are ``JUDGE_REQUIRED`` and are
  never guessed.
"""

from __future__ import annotations

import string
from pathlib import Path
from typing import Any

from . import datasets as ds

JUDGE_REQUIRED = "JUDGE_REQUIRED"
NOT_SCORABLE = "NOT_SCORABLE_BY_RULE"


def _choices(row: dict) -> dict[str, str]:
    return {k: str(row[k]) for k in string.ascii_uppercase[:10] if k in row and str(row[k]).strip() not in ("", "nan")}


def rule_score(dataset: str, row: dict, prediction: str | None) -> dict[str, Any]:
    spec = ds.spec(dataset)
    fmt = getattr(spec, "answer_format", None)
    gt = row.get("answer")
    if prediction is None or str(prediction).strip() == "":
        return {"scorer": "rule", "correct": False, "score": 0.0, "parsed": None, "note": "empty prediction"}
    text = str(prediction)
    if fmt == "integer_count":
        from evaluation_kit.dataset.utils.fsc147 import parse_count

        parsed = parse_count(text)
        try:
            target = int(float(gt))
        except (TypeError, ValueError):
            return {"scorer": "rule", "correct": None, "score": None, "parsed": parsed, "note": NOT_SCORABLE}
        ok = parsed is not None and parsed == target
        return {"scorer": "rule:fsc147.parse_count", "correct": ok, "score": float(ok), "parsed": parsed}
    if fmt == "multiple_choice":
        from evaluation_kit.utils.matching_util import can_infer

        choices = _choices(row)
        parsed = can_infer(text, choices) if choices else None
        if not choices:
            from evaluation_kit.dataset.utils.spatial_bench.matching_func import can_match_option

            parsed = can_match_option(text)
        ok = bool(parsed) and str(parsed).strip().upper() == str(gt).strip().upper()
        return {"scorer": "rule:matching_util.can_infer", "correct": ok, "score": float(ok), "parsed": parsed or None}
    if fmt == "yes_no":
        from evaluation_kit.dataset.utils.yorn import YOrN_Extraction

        parsed = YOrN_Extraction(text)
        ok = parsed.lower() == str(gt).strip().lower()
        return {"scorer": "rule:yorn.YOrN_Extraction", "correct": ok, "score": float(ok), "parsed": parsed}
    if fmt == "mixed":   # SparBench: options or numeric fill (MRA)
        if str(row.get("format_type", "")) == "fill":
            import re

            from evaluation_kit.dataset.utils.spatial_bench.cal_scores import mean_relative_accuracy

            nums = re.findall(r"-?\d+(?:\.\d+)?", text)
            try:
                target = float(gt)
            except (TypeError, ValueError):
                return {"scorer": "rule", "correct": None, "score": None, "parsed": None, "note": NOT_SCORABLE}
            if not nums:
                return {"scorer": "rule:spatial_bench.MRA", "correct": False, "score": 0.0, "parsed": None}
            mra = mean_relative_accuracy(float(nums[-1]), target)
            return {"scorer": "rule:spatial_bench.MRA", "correct": mra >= 0.5, "score": mra, "parsed": float(nums[-1])}
        from evaluation_kit.dataset.utils.spatial_bench.matching_func import can_match_option

        parsed = can_match_option(text)
        ok = bool(parsed) and str(parsed).upper() == str(gt).strip().upper()
        return {"scorer": "rule:spatial_bench.can_match_option", "correct": ok, "score": float(ok), "parsed": parsed or None}
    if getattr(spec, "judge_requirement", None) == "required":
        return {"scorer": JUDGE_REQUIRED, "correct": None, "score": None, "parsed": None,
                "note": "official evaluator needs an LLM judge; not run without authorization"}
    return {"scorer": NOT_SCORABLE, "correct": None, "score": None, "parsed": None,
            "note": f"answer format {fmt} is scored only by the official evaluator"}


def official(dataset: str, run_dirs: list[Path], output: Path, *, judge_config: str | None = None) -> dict[str, Any]:
    """Registered evaluator on a subset of terminal run directories (labelled partial)."""
    from evaluation_kit.dataset.parsec_evaluate import evaluate_runs

    spec = ds.spec(dataset)
    if getattr(spec, "judge_requirement", None) == "required" and not judge_config:
        return {"status": "AUTHORIZATION_REQUIRED", "reason": "LLM judge required and not authorized"}
    try:
        return {"status": "OK", "result": evaluate_runs(dataset, list(run_dirs), Path(output), judge_config=judge_config,
                                                        accept_nonterminal=True)}
    except Exception as exc:  # noqa: BLE001 - evaluator failures are dispositions
        return {"status": "ERROR", "reason": f"{type(exc).__name__}: {exc}"[:400]}
