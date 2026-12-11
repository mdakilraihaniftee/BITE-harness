"""Grouped empirical duration prediction. Intervals are estimates, never hard bounds."""

from __future__ import annotations

import hashlib
import math
import statistics
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Timing:
    physical_id: str
    group: str
    deployment: str
    regime: str
    tool: str
    input_kind: str
    pixels: int | None
    image_count: int | None
    seconds: float


def grouped_split(rows: list[Timing]) -> tuple[list[Timing], list[Timing]]:
    """Hold out whole source groups across methods and deployment repetitions."""
    distinct = {}
    for row in rows:
        old = distinct.setdefault(row.physical_id, row)
        if old != row:
            raise ValueError(f"Inconsistent duplicate physical measurement {row.physical_id}")
    train, held = [], []
    for row in distinct.values():
        bucket = int.from_bytes(hashlib.sha256(row.group.encode()).digest()[:4])
        (held if bucket % 5 == 0 else train).append(row)
    return train, held


def _bin(pixels):
    if pixels is None:
        return None
    return 0 if pixels <= 1_000_000 else 1 if pixels <= 4_000_000 else 2


def _cells(row: Timing):
    base = row.deployment, row.regime, row.tool
    if row.pixels is not None and row.image_count is not None:
        yield "tool_kind_size_count", (*base, row.input_kind, _bin(row.pixels), row.image_count)
    yield "tool_kind", (*base, row.input_kind)
    yield "tool", base


def _quantile(values, probability):
    return values[max(0, math.ceil(probability * len(values)) - 1)]


class DurationProfile:
    def __init__(self, rows: list[Timing], min_count: int = 8):
        if min_count < 2:
            raise ValueError("A duration cell needs at least two observations")
        self.min_count = min_count
        self.cells = defaultdict(list)
        for row in rows:
            if not row.group or not row.deployment or not math.isfinite(row.seconds) or row.seconds <= 0:
                raise ValueError(f"Invalid timing record {row.physical_id}")
            for _, cell in _cells(row):
                self.cells[cell].append(row.seconds)
        for values in self.cells.values():
            values.sort()

    def estimate(self, context: Timing, *, elapsed: float = 0) -> dict:
        if not math.isfinite(elapsed) or elapsed < 0:
            raise ValueError("Elapsed duration must be finite and nonnegative")
        for level, cell in _cells(context):
            observed = self.cells.get(cell, [])
            remaining = [value - elapsed for value in observed if value > elapsed]
            if len(remaining) >= self.min_count:
                lo, nominal, hi = (_quantile(remaining, p) for p in (0.1, 0.5, 0.9))
                return {"status": "EMPIRICAL", "sample_count": len(remaining), "cell_count": len(observed),
                        "level": level, "optimistic_s": lo, "nominal_s": nominal, "conservative_s": hi,
                        "guaranteed_lower_s": 0.0}
        return {"status": "OUTSIDE_CALIBRATION" if elapsed else "INSUFFICIENT_CALIBRATION",
                "sample_count": 0, "guaranteed_lower_s": 0.0, "optimistic_s": None,
                "nominal_s": None, "conservative_s": None}


def calibration_metrics(rows):
    """Rows contain matched observed, lower, median and upper durations."""
    if not rows:
        return {"n": 0}
    errors = [median - actual for actual, _, median, _ in rows]
    absolute = sorted(abs(error) for error in errors)
    return {"n": len(rows), "mae_s": statistics.mean(absolute), "median_absolute_error_s": statistics.median(absolute),
            "p90_absolute_error_s": _quantile(absolute, 0.9), "mean_signed_error_s": statistics.mean(errors),
            "median_absolute_percentage_error": statistics.median(
                abs(median - actual) / actual for actual, _, median, _ in rows),
            "coverage": statistics.mean(low <= actual <= high for actual, low, _, high in rows),
            "mean_interval_width_s": statistics.mean(high - low for _, low, _, high in rows)}


def e0_timings(rows: list[dict], *, deployment: str) -> list[Timing]:
    """Import warm development E0 measurements with their recorded input dimensions."""
    result = []
    for row in rows:
        profile, timing = row.get("profile") or {}, row.get("timing") or {}
        if (row.get("execution_mode") != "LIVE" or row.get("status") != "COMPLETED"
                or row.get("reused_from") or profile.get("split") != "development"
                or timing.get("warm") is not True or row.get("deployment") != deployment):
            continue
        dims = profile.get("input_dimensions")
        pixels = math.prod(dims) if dims and len(dims) == 2 else None
        source = profile.get("image_identity") or row["question_id"]
        result.append(Timing(row["rollout_key"], f"{row['dataset']}:{source}", deployment, "warm_sequential",
                             row["tool"], "original", pixels, profile.get("images"), timing["service_s"]))
    return result


def evaluate_calibration(rows: list[Timing], *, min_count=8) -> dict:
    """Compare contextual intervals with a tool-only lognormal E0-style comparator."""
    train, held = grouped_split(rows)
    estimator = DurationProfile(train, min_count=min_count)
    grouped = defaultdict(list)
    for sample in train:
        grouped[sample.deployment, sample.regime, sample.tool].append(sample.seconds)
    contextual, e0_style, by_tool, predictions = [], [], defaultdict(list), []
    for sample in held:
        pred = estimator.estimate(sample)
        if pred["status"] != "EMPIRICAL":
            predictions.append({"physical_id": sample.physical_id, "group": sample.group, "tool": sample.tool,
                                "observed_s": sample.seconds, "contextual": pred, "tool_only": None})
            continue
        median = statistics.median(grouped[sample.deployment, sample.regime, sample.tool])
        q = statistics.NormalDist().inv_cdf(0.9) * 0.3
        observed = sample.seconds
        context = observed, pred["optimistic_s"], pred["nominal_s"], pred["conservative_s"]
        contextual.append(context)
        by_tool[sample.tool].append(context)
        comparator = {"lo_s": median * math.exp(-q), "median_s": median, "hi_s": median * math.exp(q)}
        e0_style.append((observed, *comparator.values()))
        predictions.append({"physical_id": sample.physical_id, "group": sample.group, "tool": sample.tool,
                            "observed_s": observed, "contextual": pred, "tool_only": comparator})
    return {"training_n": len(train), "heldout_n": len(held), "minimum_cell_n": min_count,
            "contextual": calibration_metrics(contextual), "e0_style": calibration_metrics(e0_style),
            "by_tool": {tool: calibration_metrics(values) for tool, values in sorted(by_tool.items())},
            "heldout_predictions": predictions}


def frozen_profile(rows: list[Timing], *, hardware: dict, provenance: dict, min_count: int = 8) -> dict:
    """Serialize the empirical cells and their hardware, training and code identity."""
    from dataclasses import asdict

    from .run_identity import fingerprint

    if not hardware.get("fingerprint") or not hardware.get("deployment"):
        raise ValueError("A native profile requires a verified hardware and deployment fingerprint")
    if not provenance.get("training_sha256") or not provenance.get("calibration_sha256"):
        raise ValueError("A duration profile requires training and calibration hashes")
    if not rows or any(r.deployment != hardware["deployment"] for r in rows):
        raise ValueError("Duration samples must all match the profile deployment")
    profile = DurationProfile(rows, min_count=min_count)
    document = {"schema": "b8-duration-v2", "hardware": hardware, "provenance": provenance,
                "min_count": min_count, "quantiles": {"nominal": 0.5, "conservative": 0.9},
                "training_groups": len({r.group for r in rows}),
                "training_samples_fingerprint": fingerprint([asdict(r) for r in rows], 64),
                "cells": [{"key": list(key), "seconds": values} for key, values in sorted(profile.cells.items())]}
    return {**document, "fingerprint": fingerprint(document, 64)}


def load_frozen_profile(document: dict, hardware: dict) -> DurationProfile:
    from .run_identity import fingerprint

    body = {key: value for key, value in document.items() if key != "fingerprint"}
    if body.get("schema") != "b8-duration-v2" or fingerprint(body, 64) != document.get("fingerprint"):
        raise ValueError("Invalid duration profile fingerprint")
    if not hardware or body["hardware"] != hardware:
        raise ValueError("Duration profile hardware differs from this deployment")
    profile = DurationProfile([], min_count=body["min_count"])
    for item in body["cells"]:
        key = tuple(item["key"])
        samples = item["seconds"]
        if key in profile.cells or not samples or any(not math.isfinite(v) or v <= 0 for v in samples):
            raise ValueError("Invalid empirical duration cell")
        profile.cells[key] = sorted(samples)
    return profile


def investigation_vectors(profile: DurationProfile, inv, *, deployment: str, regime: str, pixels_by_alias: dict) -> dict:
    """Use available original-image sizes and leave bound crop sizes unknown."""
    estimates = {}
    for action in inv.actions:
        aliases = action.arguments.get("image_ids") or [action.arguments.get("image_id")]
        derived = any(isinstance(alias, str) and alias.startswith("$") for alias in aliases)
        pixels = None if derived else pixels_by_alias.get(aliases[0])
        context = Timing(action.id, inv.investigation_id, deployment, regime, action.tool,
                         "derived" if derived else "original", pixels, len(aliases), 0)
        estimates[action.id] = profile.estimate(context)
    missing = sorted(aid for aid, row in estimates.items() if row["status"] != "EMPIRICAL")
    return {"status": "INSUFFICIENT_CALIBRATION" if missing else "EMPIRICAL", "missing": missing,
            "contexts": estimates, "nominal_s": {aid: row["nominal_s"] for aid, row in estimates.items()},
            "conservative_s": {aid: row["conservative_s"] for aid, row in estimates.items()}}


def physical_timings(document: dict, *, hardware: dict) -> list[Timing]:
    """Read explicitly normalized, source-bound fixed-plan timing records."""
    if document.get("schema") != "b8-fixed-plan-calibration-v2" or document.get("hardware") != hardware:
        raise ValueError("Fixed-plan timing corpus differs from the verified hardware")
    if not document.get("sources") or document.get("measurement") != "commitment_to_artifact_ready":
        raise ValueError("Fixed-plan timing corpus requires source receipts and declared timing semantics")
    rows = []
    for row in document["measurements"]:
        if row.get("reused") is True:
            continue
        if (row.get("split") not in ("development", "historical_accessed")
                or row.get("regime") != "warm_fixed_plan" or not row.get("physical_id")):
            raise ValueError("Ineligible calibration record")
        # A finite failed-call latency is a measurement. Truly censored calls
        # are counted in the corpus receipt and stay outside a complete-duration quantile.
        if row.get("censored"):
            continue
        values = {key: row[key] for key in Timing.__dataclass_fields__}
        rows.append(Timing(**values))
    return rows
