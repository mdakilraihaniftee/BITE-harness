"""Paired comparisons with reproducible (grouped) bootstrap confidence intervals.

Pairs are matched on the example identity (``pair_key``: dataset/question or plan, plus
budget/deadline/resource/worker configuration). Resampling is over *groups* (the
question or investigation identity, or the benchmark's declared group such as a
HallusionBench figure set) so that repeated seeds or grouped rows are never treated as
independent questions. Pairs match the same seed across methods (same duration draws and
realized world in replay); the per-group mean difference is resampled.
"""

from __future__ import annotations

import random
from collections import Counter, defaultdict
from typing import Any, Callable

from .metrics import credits, latency
from .result_schema import COMPLETED_STATUSES

MEASURES: dict[str, Callable[[dict], float | None]] = {
    "latency_s": latency,
    "credits": credits,
    "score": lambda r: r.get("official_score"),
    "correct": lambda r: None if r.get("correct") is None else float(r["correct"]),
    "joint_success": lambda r: None if r.get("joint_success") is None else float(r["joint_success"]),
    "tool_calls": lambda r: (r.get("cost") or {}).get("calls", (r.get("cost") or {}).get("tool_calls")),
}
LOWER_IS_BETTER = {"latency_s", "credits", "tool_calls"}


def unit_key(r: dict) -> tuple:
    """Independent unit: the frozen plan when the record has one, else the benchmark question.

    2026-12-07 correction: the unit no longer includes dataset/question fields for plan records.
    Records reused across experiments had lost those fields, so a plan whose arms were partly
    executed and partly reused was split into two half-matched units and silently dropped from
    every paired analysis (the E03L factorial kept 6 of 12 plans: exactly those where B6/B6D
    failed were lost).
    """
    if r.get("plan_id"):
        return ("plan", r["plan_id"])
    return ("question", r.get("dataset"), r.get("question_id"))


def pair_key(r: dict) -> tuple:
    return unit_key(r) + (r.get("budget_level"), r.get("deadline_level"), r.get("resource_config"), r.get("workers"),
                          r.get("perturbation"), r.get("seed"), r.get("execution_mode"))


def group_key(r: dict) -> tuple:
    if r.get("plan_id"):
        return ("plan", r["plan_id"])
    return ("question", r.get("dataset"), r.get("group_id") or r.get("question_id"))


def analysable(records: list[dict]) -> tuple[list[dict], dict[str, int]]:
    """Records that enter a scientific denominator, and the excluded ones by reason.

    Excluded: blocked / NOT_APPLICABLE / NOT_EXECUTED configurations (no attempt) and
    infrastructure-invalid records (deployment failure). Every attempted run with a scientific
    disposition — COMPLETED, PARTIAL, TIMEOUT, a plan's own tool failure — is kept: failures are
    never removed because they failed.
    """
    from .result_schema import BLOCKED_STATUSES, infrastructure_invalid

    kept, excluded = [], Counter()
    for r in records:
        if r.get("status") in BLOCKED_STATUSES:
            excluded[f"not_attempted:{r.get('status')}"] += 1
        elif infrastructure_invalid(r):
            excluded[f"infrastructure:{r.get('failure_class')}"] += 1
        else:
            kept.append(r)
    return kept, dict(excluded)


def _method(r: dict) -> str:
    return r["method"] if r.get("variant") in (None, "-") else r["variant"]


def paired(records: list[dict], treatment: str, control: str, measure: str, *, resamples: int = 2000,
           seed: int = 20261206, confidence: float = 0.95, completed_only: bool = False) -> dict[str, Any]:
    fn = MEASURES[measure]
    records, excluded = analysable([r for r in records if _method(r) in (treatment, control)])
    by: dict[tuple, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in records:
        if completed_only and r["status"] not in COMPLETED_STATUSES:
            excluded["completed_only_analysis"] = excluded.get("completed_only_analysis", 0) + 1
            continue
        by[pair_key(r)][_method(r)].append(r)
    groups: dict[tuple, list[float]] = defaultdict(list)
    wins = ties = losses = unmatched = 0
    ratios = []
    for _, methods in by.items():
        t_rows, c_rows = methods.get(treatment, []), methods.get(control, [])
        tv = [fn(r) for r in t_rows if fn(r) is not None]
        cv = [fn(r) for r in c_rows if fn(r) is not None]
        if not tv or not cv:
            if t_rows and c_rows:
                excluded["measure_undefined"] = excluded.get("measure_undefined", 0) + 1
            elif t_rows or c_rows:
                unmatched += 1
                excluded["missing_matched_arm"] = excluded.get("missing_matched_arm", 0) + 1
            continue
        t, c = sum(tv) / len(tv), sum(cv) / len(cv)       # one record per method and pair (mean if repeated)
        d = t - c
        groups[group_key(t_rows[0])].append(d)
        better = (d < -1e-9) if measure in LOWER_IS_BETTER else (d > 1e-9)
        worse = (d > 1e-9) if measure in LOWER_IS_BETTER else (d < -1e-9)
        wins += better
        losses += worse
        ties += not better and not worse
        if measure == "latency_s" and t > 0:
            ratios.append(c / t)
    keys = sorted(groups, key=str)
    diffs = [sum(groups[k]) / len(groups[k]) for k in keys]
    n = len(diffs)
    out = {"treatment": treatment, "control": control, "measure": measure, "matched": sum(len(groups[k]) for k in keys),
           "groups": n, "unmatched": unmatched, "exclusions": excluded, "wins": wins, "ties": ties, "losses": losses,
           "lower_is_better": measure in LOWER_IS_BETTER, "resamples": resamples, "seed": seed,
           "confidence": confidence}
    if not n:
        return out | {"mean_diff": None, "median_diff": None, "ci": None}
    rng = random.Random(seed)
    boots = []
    for _ in range(resamples):
        sample = [diffs[rng.randrange(n)] for _ in range(n)]
        boots.append(sum(sample) / n)
    boots.sort()
    alpha = (1 - confidence) / 2
    lo, hi = boots[int(alpha * resamples)], boots[min(resamples - 1, int((1 - alpha) * resamples))]
    srt = sorted(diffs)
    median = srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2
    out |= {"mean_diff": sum(diffs) / n, "median_diff": median, "ci": [lo, hi]}
    if ratios:
        import math

        out["speedup_geometric_mean"] = math.exp(sum(math.log(x) for x in ratios) / len(ratios))
        rs = sorted(ratios)
        out["speedup_median_paired_ratio"] = rs[len(rs) // 2]
        out["speedup_definition"] = "control latency / treatment latency per matched pair"
    if n < 10:
        out["note"] = "fewer than 10 groups: pilot evidence only; interval is unreliable"
    return out


def comparisons(records: list[dict], treatment: str, controls: list[str], measures: list[str], **kw) -> list[dict]:
    return [paired(records, treatment, c, m, **kw) for c in controls for m in measures if c != treatment]


# ---------------------------------------------------------------- refinement (2026-12-06)
# Primary endpoints, exact McNemar, Holm, failure-aware latency and factorial effects. The
# independent unit is the question / frozen plan (``group_key``); methods, outcomes, budget and
# deadline levels and repetitions are nested inside it and resampled together.
from math import comb, inf


def mcnemar_exact(records: list[dict], treatment: str, control: str, measure: str = "joint_success") -> dict[str, Any]:
    """Exact two-sided McNemar test on one paired binary outcome per independent unit."""
    fn = MEASURES[measure]
    records, excluded = analysable([r for r in records if _method(r) in (treatment, control)])
    by: dict[tuple, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for r in records:
        v = fn(r)
        if v is not None:
            by[group_key(r)][_method(r)].append(bool(v))
        else:
            excluded["measure_undefined"] = excluded.get("measure_undefined", 0) + 1
    b = c = both = neither = multi = 0
    for methods in by.values():
        t, k = methods.get(treatment), methods.get(control)
        if not t or not k:
            excluded["missing_matched_arm"] = excluded.get("missing_matched_arm", 0) + 1
            continue
        if len(t) > 1 or len(k) > 1:
            multi += 1            # more than one condition per unit: McNemar not applicable
            continue
        if t[0] and not k[0]:
            b += 1
        elif k[0] and not t[0]:
            c += 1
        elif t[0]:
            both += 1
        else:
            neither += 1
    n = b + c
    p = 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)
    units = b + c + both + neither
    return {"test": "exact McNemar (two-sided binomial on discordant pairs)", "treatment": treatment,
            "control": control, "measure": measure, "treatment_only": b, "control_only": c, "both": both,
            "neither": neither, "discordant": n, "p_value": p, "matched_units": units,
            "units_with_multiple_conditions": multi, "exclusions": excluded,
            "degenerate": n == 0,
            "interpretation": ("no discordant pair: the test has no information about a difference; this is NOT "
                               "evidence of equivalence (no equivalence margin was declared)") if n == 0 else
                              "two-sided exact test; a non-significant result is not evidence of equivalence",
            "note": "applicable only with one paired outcome per question/plan at the declared operating point"
            if multi else None}


def holm(pvalues: dict[str, float | None], alpha: float = 0.05) -> dict[str, Any]:
    """Holm step-down adjustment over the predeclared primary family."""
    items = sorted(((k, v) for k, v in pvalues.items() if v is not None), key=lambda kv: kv[1])
    m = len(items)
    adjusted, running = {}, 0.0
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        adjusted[k] = running
    return {"method": "Holm", "alpha": alpha, "family": list(pvalues), "adjusted": adjusted,
            "rejected": {k: v <= alpha for k, v in adjusted.items()},
            "undefined": [k for k, v in pvalues.items() if v is None]}


def failure_aware_latency(r: dict) -> float:
    """Evidence-ready latency, +inf for an execution that did not complete its required evidence."""
    t = r.get("timing") or {}
    v = t.get("evidence_ready_s") if t.get("evidence_ready_s") is not None else latency(r)
    return v if (v is not None and r.get("evidence_complete", r.get("status") in COMPLETED_STATUSES)) else inf


def failure_aware_paired(records: list[dict], treatment: str, control: str, *, resamples: int = 10_000,
                         seed: int = 20261206, confidence: float = 0.95) -> dict[str, Any]:
    """Median paired difference of failure-aware latency (a failure is worse than any completion).

    Per pair: finite difference if both complete; +inf / -inf if exactly one failed; 0 (tie) if both
    failed. Per-unit medians are resampled (cluster bootstrap); interval endpoints may be infinite.
    """
    records, excluded = analysable([r for r in records if _method(r) in (treatment, control)])
    by: dict[tuple, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in records:
        by[pair_key(r)][_method(r)].append(r)
    groups: dict[tuple, list[float]] = defaultdict(list)
    comp = {"treatment": [0, 0], "control": [0, 0]}
    for methods in by.values():
        t, c = methods.get(treatment), methods.get(control)
        if not t or not c:
            excluded["missing_matched_arm"] = excluded.get("missing_matched_arm", 0) + 1
            continue
        tv, cv = failure_aware_latency(t[0]), failure_aware_latency(c[0])
        comp["treatment"][0] += tv < inf
        comp["treatment"][1] += 1
        comp["control"][0] += cv < inf
        comp["control"][1] += 1
        d = 0.0 if tv == inf and cv == inf else tv - cv
        groups[group_key(t[0])].append(d)

    def med(xs):
        s = sorted(xs)
        n = len(s)
        if n == 0:
            return None
        if n % 2:
            return s[n // 2]
        a, b = s[n // 2 - 1], s[n // 2]
        return a if a == b else (a + b) / 2 if inf not in (abs(a), abs(b)) else (a if abs(a) == inf else b)
    keys = sorted(groups, key=str)
    unit = [med(groups[k]) for k in keys]
    out = {"treatment": treatment, "control": control, "measure": "failure_aware_evidence_latency_s",
           "units": len(unit), "exclusions": excluded,
           "completion": {k: {"completed": v[0], "attempted": v[1]} for k, v in comp.items()},
           "resamples": resamples, "seed": seed,
           "definition": "evidence-ready latency; incomplete/failed/timeout = +inf (worse than any completion)"}
    if not unit:
        return out | {"median_diff": None, "ci": None}
    rng = random.Random(seed)
    boots = sorted(med([unit[rng.randrange(len(unit))] for _ in unit]) for _ in range(resamples))
    alpha = (1 - confidence) / 2
    return out | {"median_diff": med(unit), "ci": [boots[int(alpha * resamples)],
                                                     boots[min(resamples - 1, int((1 - alpha) * resamples))]]}


def factorial_effects(records: list[dict], measure: str, *, cells: dict | None = None, resamples: int = 10_000,
                      seed: int = 20261206, confidence: float = 0.95) -> dict[str, Any]:
    """Deductions x reservation effects with paired plan-level cluster bootstrap intervals.

    cells: {"00": B6, "01": B6R, "10": B6D, "11": B6DR} (deductions, reservation).
    deductions effect = mean of (10-00, 11-01); reservation effect = mean of (01-00, 11-10);
    interaction = (11-10) - (01-00). No sign is assumed.

    Denominators (2026-12-07 correction): every attempted matched configuration enters, including
    runs that failed (a failed arm scores 0 on a binary outcome and keeps its actual recorded
    expenditure). A configuration is excluded only when a cell is genuinely missing or not attempted,
    infrastructure-invalid, or when the measure is undefined for a cell (for latency: an unfinished
    run has no completion time; use ``factorial_failure_aware_latency`` for the failure-aware
    analysis). Every exclusion is reported by plan and reason.
    """
    cells = cells or {"00": "B6", "01": "B6R", "10": "B6D", "11": "B6DR"}
    fn = MEASURES[measure]
    records, excluded = analysable([r for r in records if _method(r) in cells.values()])
    by: dict[tuple, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for r in records:
        by[pair_key(r)][_method(r)].append(r)
    per_group: dict[tuple, list[tuple]] = defaultdict(list)
    excluded_units: list[dict] = []
    cell_values: dict[str, list[float]] = defaultdict(list)
    for key, methods in by.items():
        vals, reason = {}, None
        for code, m in cells.items():
            rows = methods.get(m)
            if not rows:
                reason = f"missing_cell:{m}"
                break
            vs = [fn(r) for r in rows if fn(r) is not None]
            if not vs:
                reason = f"measure_undefined:{m}:" + ",".join(sorted({str(r.get('status')) for r in rows}))
                break
            vals[code] = sum(vs) / len(vs)
        if reason:
            excluded_units.append({"unit": list(key[:2]), "reason": reason})
            excluded[reason.split(":")[0]] = excluded.get(reason.split(":")[0], 0) + 1
            continue
        for code in cells:
            cell_values[code].append(vals[code])
        g = group_key(next(iter(methods.values()))[0])
        per_group[g].append(((vals["10"] - vals["00"] + vals["11"] - vals["01"]) / 2,
                             (vals["01"] - vals["00"] + vals["11"] - vals["10"]) / 2,
                             (vals["11"] - vals["10"]) - (vals["01"] - vals["00"])))
    keys = sorted(per_group, key=str)
    unit = [tuple(sum(x[i] for x in per_group[k]) / len(per_group[k]) for i in range(3)) for k in keys]
    out = {"measure": measure, "cells": cells, "units": len(unit), "attempted_units": len(by),
           "exclusions": excluded, "excluded_units": excluded_units,
           "cell_means": {cells[c]: (round(sum(v) / len(v), 6) if v else None) for c, v in sorted(cell_values.items())},
           "resamples": resamples, "seed": seed,
           "definitions": {"deductions": "mean over reservation levels of (deductions on - off)",
                           "reservation": "mean over deduction levels of (reservation on - off)",
                           "interaction": "(B6DR - B6D) - (B6R - B6); an empirical interaction is not proof of a "
                                          "theoretical result"}}
    if not unit:
        return out | {"effects": None}
    rng = random.Random(seed)
    n = len(unit)
    boots = [[], [], []]
    for _ in range(resamples):
        s = [unit[rng.randrange(n)] for _ in range(n)]
        for i in range(3):
            boots[i].append(sum(x[i] for x in s) / n)
    alpha = (1 - confidence) / 2
    eff = {}
    for i, name in enumerate(("deductions", "reservation", "interaction")):
        b = sorted(boots[i])
        eff[name] = {"mean": sum(x[i] for x in unit) / n,
                     "ci": [b[int(alpha * resamples)], b[min(resamples - 1, int((1 - alpha) * resamples))]]}
    return out | {"effects": eff}


def factorial_failure_aware_latency(records: list[dict], *, cells: dict | None = None, resamples: int = 10_000,
                                    seed: int = 20261206) -> dict[str, Any]:
    """Failure-aware latency for the factorial: per-cell completion and failure-aware medians, and the
    four simple contrasts (reservation at each deduction level, deductions at each reservation level)
    as failure-aware paired medians. Unfinished runs rank after every finished run (+inf); no
    completion time is ever invented for them."""
    cells = cells or {"00": "B6", "01": "B6R", "10": "B6D", "11": "B6DR"}
    rows, excluded = analysable([r for r in records if _method(r) in cells.values()])
    per_cell = {}
    for m in cells.values():
        vals = sorted(failure_aware_latency(r) for r in rows if _method(r) == m)
        fin = [v for v in vals if v < inf]
        med = (None if not vals else vals[len(vals) // 2] if len(vals) % 2 else
               (vals[len(vals) // 2 - 1] + vals[len(vals) // 2]) / 2)
        per_cell[m] = {"attempted": len(vals), "completed": len(fin),
                       "failure_aware_median_s": "UNFINISHED (median run did not finish)" if med == inf else med,
                       "completed_only_median_s": (sorted(fin)[len(fin) // 2] if fin else None)}
    contrasts = {
        "reservation|deductions_off (B6R vs B6)": ("B6R", "B6"),
        "reservation|deductions_on (B6DR vs B6D)": ("B6DR", "B6D"),
        "deductions|reservation_off (B6D vs B6)": ("B6D", "B6"),
        "deductions|reservation_on (B6DR vs B6R)": ("B6DR", "B6R")}
    return {"measure": "failure_aware_evidence_latency_s", "exclusions": excluded, "cells": per_cell,
            "contrasts": {k: failure_aware_paired(rows, t, c, resamples=resamples, seed=seed)
                          for k, (t, c) in contrasts.items()},
            "definition": "unfinished runs = +inf (worse than any completion); medians of paired differences; "
                          "a mean-based interaction is undefined with infinite values and is not reported"}


def primary_endpoints(by_experiment: dict[str, list[dict]], spec: dict, *, resamples: int, seed: int,
                      strata_of=None) -> dict[str, Any]:
    """Evaluate the frozen primary endpoints P1-P3 (spec from the statistics configuration)."""
    results, pvals = {}, {}
    for name, ep in spec.items():
        rows = [r for e in ep["experiments"] for r in by_experiment.get(e, [])]
        rows = [r for r in rows if all(r.get(k) == v for k, v in (ep.get("where") or {}).items())]
        if ep.get("stratum"):
            rows = [r for r in rows if ep["stratum"] in ((r.get("strata") or {}).get("members") or [])]
        if ep["kind"] == "binary":
            res = mcnemar_exact(rows, ep["treatment"], ep["control"], ep["measure"])
            res["paired_difference"] = paired(rows, ep["treatment"], ep["control"], ep["measure"],
                                              resamples=resamples, seed=seed)
            pvals[name] = res["p_value"] if res["matched_units"] else None
            units = res["matched_units"]
        elif ep["kind"] == "cost":
            res = paired(rows, ep["treatment"], ep["control"], ep["measure"], resamples=resamples, seed=seed)
            pvals[name] = _bootstrap_p(rows, ep, resamples, seed)
            units = res["groups"]
            if res.get("groups") and res.get("mean_diff") == 0 and res.get("ci") == [0, 0]:
                res["interpretation"] = ("every matched difference is exactly zero: no evidence of a difference; "
                                         "not evidence of equivalence")
        else:
            res = failure_aware_paired(rows, ep["treatment"], ep["control"], resamples=resamples, seed=seed)
            pvals[name] = None
            units = res["units"]
        plans = sorted({str(unit_key(r)[1]) for r in rows if _method(r) in (ep["treatment"], ep["control"])})
        results[name] = {"definition": ep, "records": len(rows), "matched_units": units,
                         "plans_in_population": len(plans), "result": res}
    return {"endpoints": results, "holm": holm({k: v for k, v in pvals.items()}),
            "note": "P3 is reported as an estimate with a failure-aware interval (no non-inferiority margin declared); "
                    "it enters the Holm family only if a test is declared"}


def _bootstrap_p(rows: list[dict], ep: dict, resamples: int, seed: int) -> float | None:
    """Two-sided bootstrap p-value of the paired mean difference (percentile inversion)."""
    res = paired(rows, ep["treatment"], ep["control"], ep["measure"], resamples=resamples, seed=seed)
    if not res.get("groups"):
        return None
    fn = MEASURES[ep["measure"]]
    rows, _ = analysable(rows)
    by: dict[tuple, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    unit_of: dict[tuple, tuple] = {}
    for r in rows:
        if fn(r) is not None:
            by[pair_key(r)][_method(r)].append(fn(r))
            unit_of[pair_key(r)] = group_key(r)
    groups: dict[tuple, list[float]] = defaultdict(list)
    for key, m in by.items():
        if m.get(ep["treatment"]) and m.get(ep["control"]):
            groups[unit_of[key]].append(m[ep["treatment"]][0] - m[ep["control"]][0])
    diffs = [sum(v) / len(v) for v in groups.values()]
    if not diffs or all(abs(d) < 1e-12 for d in diffs):
        return 1.0
    rng = random.Random(seed)
    n = len(diffs)
    boots = [sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(resamples)]
    below = sum(b <= 0 for b in boots) / resamples
    return min(1.0, 2 * min(below, 1 - below + 1 / resamples))


MEASURES["joint_success_answer"] = lambda r: (None if r.get("joint_success_answer") is None
                                              else float(r["joint_success_answer"]))
MEASURES["unnecessary_credits"] = lambda r: (r.get("attribution") or {}).get("unnecessary_credits")
MEASURES["evidence_complete"] = lambda r: None if r.get("evidence_complete") is None else float(r["evidence_complete"])
MEASURES["starvation"] = lambda r: (None if (r.get("attribution") or {}).get("failure_class") is None
                                    else float(r["attribution"]["starvation"]))
MEASURES["answer_ready_s"] = lambda r: (r.get("timing_answer") or {}).get("answer_ready_s")
LOWER_IS_BETTER |= {"unnecessary_credits", "starvation", "answer_ready_s"}
