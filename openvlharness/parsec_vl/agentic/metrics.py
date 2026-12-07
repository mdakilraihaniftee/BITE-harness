"""Descriptive metrics over result records (every attempted record keeps its denominator)."""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any, Callable, Iterable

from .result_schema import BLOCKED_STATUSES, COMPLETED_STATUSES


def describe(values: Iterable[float | None]) -> dict[str, Any]:
    xs = sorted(float(v) for v in values if v is not None and not (isinstance(v, float) and math.isnan(v)))
    n = len(xs)
    if not n:
        return {"n": 0}

    def q(p):
        k = (n - 1) * p
        lo, hi = math.floor(k), math.ceil(k)
        return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)

    mean = sum(xs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return {"n": n, "mean": mean, "median": q(0.5), "sd": sd, "iqr": q(0.75) - q(0.25), "p90": q(0.9),
            "p95": q(0.95), "max": xs[-1], "min": xs[0]}


def coverage(records: list[dict]) -> dict[str, int]:
    out = defaultdict(int)
    out["attempted"] = sum(1 for r in records if r["status"] not in BLOCKED_STATUSES)
    for r in records:
        out[r["status"]] += 1
        if r["status"] in COMPLETED_STATUSES:
            out["completed"] += 1
        if r.get("correct") is True:
            out["correct"] += 1
        elif r.get("correct") is False:
            out["incorrect"] += 1
    out["records"] = len(records)
    out["timed_out"] = out.get("TIMEOUT", 0)
    out["failed"] = sum(out.get(s, 0) for s in ("TOOL_ERROR", "MODEL_ERROR", "INVALID_PLAN", "BUDGET_EXHAUSTED",
                                                "PARTIAL"))
    out["unsupported"] = sum(out.get(s, 0) for s in ("UNSUPPORTED_DATASET", "UNSUPPORTED_MODEL",
                                                     "UNSUPPORTED_THEORETICAL_SCOPE", "NOT_APPLICABLE"))
    out["not_executed"] = sum(out.get(s, 0) for s in ("NOT_EXECUTED", "SKIPPED_BY_PRIORITY", "MISSING_DEPENDENCY",
                                                      "AUTHORIZATION_REQUIRED"))
    return dict(out)


def latency(r: dict) -> float | None:
    t = r.get("timing") or {}
    return t.get("completion_s") if t.get("completion_s") is not None else t.get("latency_s")


def credits(r: dict) -> float | None:
    return (r.get("cost") or {}).get("committed_credits", (r.get("cost") or {}).get("tool_calls"))


def rate(records: list[dict], predicate: Callable[[dict], bool | None]) -> dict[str, Any]:
    vals = [predicate(r) for r in records]
    known = [v for v in vals if v is not None]
    return {"n": len(known), "denominator": len(records), "rate": (sum(known) / len(known)) if known else None}


def group_summary(records: list[dict], keys: tuple[str, ...]) -> list[dict[str, Any]]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in records:
        groups[tuple(_label(r, k) for k in keys)].append(r)
    rows = []
    for key, rs in sorted(groups.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
        lat = describe(latency(r) for r in rs)
        cov = coverage(rs)
        row = dict(zip(keys, key))
        row.update({
            "records": len(rs), "completed": cov.get("completed", 0), "correct": cov.get("correct", 0),
            "timeouts": cov.get("timed_out", 0), "blocked": cov.get("not_executed", 0) + cov.get("unsupported", 0),
            "score_mean": _mean(r.get("official_score") for r in rs),
            "correct_rate": rate(rs, lambda r: r.get("correct"))["rate"],
            "latency_median_s": lat.get("median"), "latency_mean_s": lat.get("mean"), "latency_p90_s": lat.get("p90"),
            "credits_mean": _mean(credits(r) for r in rs),
            "speculative_calls_mean": _mean((r.get("cost") or {}).get("speculative_calls") for r in rs),
            "unused_speculative_mean": _mean((r.get("cost") or {}).get("unused_speculative") for r in rs),
            "deadline_met_rate": rate(rs, lambda r: r.get("deadline_met"))["rate"],
            "budget_respected_rate": rate(rs, lambda r: r.get("budget_respected"))["rate"],
            "joint_success_rate": rate(rs, lambda r: r.get("joint_success"))["rate"],
            "scheduler_overhead_mean_s": _mean((r.get("timing") or {}).get("scheduler_seconds") for r in rs),
            "mechanism_activation_rate": rate(rs, lambda r: (r.get("scheduling") or {}).get("activated"))["rate"],
        })
        rows.append(row)
    return rows


def _label(r: dict, key: str):
    if key == "method_variant":
        return r["method"] if r.get("variant") in (None, "-") else r["variant"]
    return r.get(key)


def _mean(values) -> float | None:
    xs = [float(v) for v in values if v is not None]
    return sum(xs) / len(xs) if xs else None
