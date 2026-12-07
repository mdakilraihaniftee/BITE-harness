"""Refinement exhibits (2026-12-06): agent-plan main table, per-stratum table, deductions x reservation
factorial, dispatch divergence, starvation / expenditure attribution, answer-level metrics, replay
fidelity and the frozen primary endpoints. Every exhibit is computed from stored records only;
replay never contributes answer correctness; pilot runs are labelled PILOT."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from statistics import median
from typing import Any

from . import exhibits as X
from .checkpoints import atomic_write_json, read_json
from .mechanism import divergence
from .result_schema import BLOCKED_STATUSES
from .statistics import (factorial_effects, factorial_failure_aware_latency, failure_aware_paired, mcnemar_exact,
                         pair_key, paired, primary_endpoints)

CONDITIONAL = ("E01F", "E02", "E02L", "E03", "E03L", "E04", "E04L", "E08", "E08L", "E13L")
FACTORIAL_CELLS = {"00": "B6", "01": "B6R", "10": "B6D", "11": "B6DR"}


def _control(r: dict) -> bool:
    """Infeasible-budget control records: budget level INFEASIBLE_CONTROL (separate denominator)."""
    return r.get("budget_level") == "INFEASIBLE_CONTROL" or \
        "infeasible_budget_control" in (r.get("population_category"), r.get("population_kind"))


def _m(r: dict) -> str:
    return r["method"] if r.get("variant") in (None, "-") else r["variant"]


def _rate(vals: list) -> float | None:
    k = [v for v in vals if v is not None]
    return round(sum(bool(v) for v in k) / len(k), 4) if k else None


def _med(vals: list) -> float | None:
    k = [v for v in vals if v is not None]
    return round(median(k), 4) if k else None


def method_table(rows: list[dict], keys: tuple = ()) -> list[dict]:
    """Principal metrics per method (and optional grouping keys); failures stay in every denominator."""
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        if r.get("status") in BLOCKED_STATUSES:
            continue
        groups[tuple(r.get(k) for k in keys) + (_m(r),)].append(r)
    out = []
    for g, rs in sorted(groups.items(), key=lambda kv: [str(x) for x in kv[0]]):
        ta = [r.get("timing_answer") or {} for r in rs]
        att = [r.get("attribution") or {} for r in rs]
        out.append({**dict(zip(keys, g[:-1])), "method": g[-1], "attempted": len(rs),
                    "evidence_complete_rate": _rate([r.get("evidence_complete") for r in rs]),
                    "answer_score_mean": (round(sum(r["official_score"] for r in rs if r.get("official_score") is not None)
                                                / max(1, sum(1 for r in rs if r.get("official_score") is not None)), 4)
                                          if any(r.get("official_score") is not None for r in rs) else None),
                    "correct_rate": _rate([r.get("correct") for r in rs]),
                    "joint_success_answer_rate": _rate([r.get("joint_success_answer") for r in rs]),
                    "joint_success_evidence_rate": _rate([r.get("joint_success") for r in rs]),
                    "evidence_ready_median_s": _med([(r.get("timing") or {}).get("evidence_ready_s") for r in rs]),
                    "answer_ready_median_s": _med([t.get("answer_ready_s") for t in ta]),
                    "question_to_answer_median_s": _med([t.get("question_to_answer_s") for t in ta]),
                    "credits_mean": (round(sum((r.get("cost") or {}).get("committed_credits") or 0 for r in rs) / len(rs), 3)),
                    "unnecessary_credits_mean": (round(sum(a.get("unnecessary_credits") or 0 for a in att) / len(rs), 3)
                                                 if any("unnecessary_credits" in a for a in att) else None),
                    "starvation_rate": _rate([a.get("starvation") for a in att if a]),
                    "partial_evidence_correct": sum(1 for r in rs if r.get("partial_evidence_correct")),
                    "scheduler_overhead_median_s": _med([(r.get("timing") or {}).get("scheduler_seconds") for r in rs])})
    return out


def stratum_table(rows: list[dict]) -> list[dict]:
    expanded = []
    for r in rows:
        members = (r.get("strata") or {}).get("members") or ["(none)"]
        for s in members:
            expanded.append({**r, "_stratum": s})
    table = method_table(expanded, ("_stratum",))
    for t in table:
        t["stratum"] = t.pop("_stratum")
    return table


def divergence_table(rows: list[dict], controls=("B3", "B6", "B6R", "B6DR")) -> list[dict]:
    by: dict[tuple, dict[str, dict]] = defaultdict(dict)
    for r in rows:
        if r.get("status") not in BLOCKED_STATUSES and r.get("dispatch"):
            by[pair_key(r)][_m(r)] = r
    out = []
    for c in controls:
        ds = [divergence(g["B7"], g[c]) for g in by.values() if "B7" in g and c in g]
        if not ds:
            continue
        out.append({"control": c, "matched": len(ds), **{k: round(sum(bool(d[k]) for d in ds) / len(ds), 4) for k in
                    ("adapter_invoked", "deduction_generated", "decision_changed", "launch_order_differs",
                     "physical_dispatch_changed", "outcome_differs", "success_differs", "latency_differs_5pct")},
                    "first_divergence_examples": [d["first_divergence"] for d in ds if d["first_divergence"]][:3]})
    return out


def factorial_section(rows: list[dict], resamples: int, seed: int) -> dict[str, Any] | None:
    methods = {_m(r) for r in rows}
    if not set(FACTORIAL_CELLS.values()) <= methods:
        return None
    usable = [r for r in rows if r.get("status") not in BLOCKED_STATUSES]
    out = {"cells": FACTORIAL_CELLS, "measures": {}}
    # 2026-12-07: every attempted matched configuration enters (failed arms keep their recorded outcome and
    # expenditure); exclusions are reported per measure. Latency is analysed failure-aware below; the
    # completed-only latency factorial is kept, labelled, as a secondary diagnostic.
    for measure in ("joint_success", "joint_success_answer", "evidence_complete", "unnecessary_credits", "starvation",
                    "latency_s"):
        res = factorial_effects(usable, measure, resamples=resamples, seed=seed)
        if res.get("attempted_units"):
            if measure == "latency_s":
                res["label"] = "COMPLETED-ONLY latency (secondary; see failure_aware_latency)"
            out["measures"][measure] = res
    out["failure_aware_latency"] = factorial_failure_aware_latency(usable, resamples=resamples, seed=seed)
    if "B7" in methods:
        out["B7_vs_B6DR"] = {m: paired(usable, "B7", "B6DR", m, resamples=resamples, seed=seed)
                             for m in ("joint_success", "latency_s", "credits")}
    out["note"] = ("B6DR is the controlled full cell; B7 = B6DR + information priority and is compared with B6DR "
                   "separately. No interaction sign is assumed.")
    return out


def conditional_exhibits(ctx, eid: str, rows: list[dict], exp_dir: Path, out: dict) -> None:
    stats = ctx.config["statistics"]
    t, f = exp_dir / "tables", exp_dir / "figures"
    usable = [r for r in rows if r.get("population_category") != "human_diagnostic" and not _control(r)]
    main = method_table(usable)
    out["tables"].append(X.write_table(main, t, f"{eid}_principal_metrics",
                                       caption=f"{eid}: principal metrics per method (failures in every denominator)"))
    strata = stratum_table(usable)
    if strata:
        out["tables"].append(X.write_table(strata, t, f"{eid}_by_stratum", caption=f"{eid}: metrics by structural stratum"))
    ctl = [r for r in rows if _control(r)]
    if ctl:
        out["tables"].append(X.write_table(method_table(ctl), t, f"{eid}_infeasible_control",
                                           caption=f"{eid}: infeasible-budget control population (separate denominator)"))
    div = divergence_table(usable)
    if div:
        out["tables"].append(X.write_table([{k: v for k, v in d.items() if k != "first_divergence_examples"} for d in div],
                                           t, f"{eid}_dispatch_divergence", caption=f"{eid}: B7 dispatch divergence"))
    fac = factorial_section(usable, stats["bootstrap_resamples"], stats["bootstrap_seed"])
    if fac:
        rows_fac = [{"measure": m, **{k: (round(v["mean"], 4) if v else None) for k, v in (r["effects"] or {}).items()},
                     **{f"{k}_ci": [round(x, 4) for x in v["ci"]] for k, v in (r["effects"] or {}).items()},
                     "units": r["units"], "attempted_units": r.get("attempted_units"),
                     "excluded": len(r.get("excluded_units") or []),
                     "exclusion_reasons": ";".join(f"{k}={v}" for k, v in sorted((r.get("exclusions") or {}).items()))}
                    for m, r in fac["measures"].items()]
        out["tables"].append(X.write_table(rows_fac, t, f"{eid}_factorial", caption=f"{eid}: deductions x reservation "
                                           "(every attempted matched configuration; exclusions listed)"))
        fal = fac["failure_aware_latency"]
        out["tables"].append(X.write_table(
            [{"cell": m, **c} for m, c in fal["cells"].items()] +
            [{"cell": k, "attempted": v.get("units"), "completed": None,
              "failure_aware_median_s": v.get("median_diff"), "ci": v.get("ci")}
             for k, v in fal["contrasts"].items()],
            t, f"{eid}_factorial_latency", caption=f"{eid}: failure-aware latency by factorial cell and simple contrasts"))
        atomic_write_json(exp_dir / "factorial.json", fac)
    from . import correction_analysis as CA

    sem = CA.outcome_semantics(usable)
    if sem:
        out["tables"].append(X.write_table(sem, t, f"{eid}_outcome_semantics",
                                           caption=f"{eid}: five success metrics with their denominators"))
    dec = CA.failure_decomposition(usable)
    if dec["per_method"]:
        out["tables"].append(X.write_table(
            [{"method": m, "attempted": v["attempted"], "failing_joint_answer": v["failing_joint_answer"],
              **v["reasons_overlapping"]} for m, v in dec["per_method"].items()],
            t, f"{eid}_failure_decomposition", caption=f"{eid}: failure reasons (overlapping)"))
    out["summary"]["outcome_semantics"] = sem
    out["summary"]["failure_decomposition"] = dec
    out["summary"]["accuracy_interpretation"] = CA.accuracy_interpretation(sem)
    mc = mcnemar_exact(usable, "B7", "B6R", "joint_success_answer" if any(r.get("joint_success_answer") is not None
                                                                         for r in usable) else "joint_success")
    lat = failure_aware_paired(usable, "B7", "B6R", resamples=stats["bootstrap_resamples"], seed=stats["bootstrap_seed"])
    out["summary"]["refined"] = {"principal_metrics": main, "dispatch_divergence": div, "factorial_available": bool(fac),
                                 "mcnemar_B7_vs_B6R": mc, "failure_aware_latency_B7_vs_B6R": lat,
                                 "starvation_events": sum(1 for r in usable if (r.get("attribution") or {}).get("starvation")),
                                 "answers_generated": sum(1 for r in usable if r.get("answer_generation")),
                                 "answer_errors": sum(1 for r in usable if (r.get("answer_generation") or {}).get("status")
                                                      not in (None, "OK"))}
    pop = read_json(exp_dir / "population.json")
    if pop:
        out["summary"]["population"] = {k: pop.get(k) for k in ("plans", "strata_counts", "quota_report",
                                                                "distinct_replay_budget_levels", "budget_sensitive",
                                                                "timing_insensitive", "a4_model_activation")}
    if eid == "E01F" and ctx.config.get("agent_plans_dir"):
        from .run_identity import REPO

        d = Path(ctx.config["agent_plans_dir"])
        d = d if d.is_absolute() else REPO / d
        inv = read_json(d / "inventory.json") or {}
        out["summary"]["plan_inventory"] = inv.get("summary")
        if inv.get("candidates"):
            out["tables"].append(X.write_table([{k: c.get(k) for k in ("candidate_id", "dataset", "question_id",
                                                                       "disposition", "actions", "guarded_actions",
                                                                       "mandatory_worst", "union", "generation_seconds")}
                                                for c in inv["candidates"]], t, "E01F_candidate_inventory",
                                               caption="E1P-F candidate planning and eligibility inventory"))


def fidelity_exhibits(rows: list[dict], exp_dir: Path, out: dict) -> None:
    rec = next((r for r in rows if r.get("fidelity")), None)
    if rec:
        out["summary"]["fidelity"] = rec["fidelity"]
        fid = rec["fidelity"]
        table = [{"replay": k, **{m: fid[k].get(m) for m in ("n_latency", "undefined", "median_abs_error_s", "mdape",
                                                              "interval_coverage", "success_agreement", "cohen_kappa")}}
                 for k in ("prospective", "retrospective")]
        out["tables"].append(X.write_table(table, exp_dir / "tables", "E02F_fidelity",
                                           caption="Replay fidelity (prospective vs retrospective diagnostic)"))


def primary(ctx, by_experiment: dict[str, list[dict]]) -> dict[str, Any]:
    stats = ctx.config["statistics"]
    spec = stats.get("primary_endpoints") or {}
    res = primary_endpoints(by_experiment, spec, resamples=stats["bootstrap_resamples"], seed=stats["bootstrap_seed"])
    res["pilot"] = ctx.mode != "full" or getattr(ctx, "split", "test") == "development"
    return res


def primary_md(res: dict) -> str:
    lines = ["# Primary endpoints (frozen before confirmatory execution)", ""]
    if res.get("pilot"):
        lines += ["> PILOT: development identities or small scale; not confirmatory evidence.", ""]
    for name, ep in res["endpoints"].items():
        r = ep["result"]
        lines.append(f"## {name}")
        lines.append(f"- definition: {ep['definition'].get('definition')}")
        lines.append(f"- records: {ep['records']}; treatment {ep['definition']['treatment']} vs control "
                     f"{ep['definition']['control']}")
        for k in ("p_value", "discordant", "treatment_only", "control_only", "mean_diff", "median_diff", "ci", "groups",
                  "units", "completion"):
            if k in r:
                lines.append(f"- {k}: {r[k]}")
        lines.append("")
    lines.append(f"Holm-adjusted p-values: {res['holm']['adjusted']} (undefined: {res['holm']['undefined']})")
    lines.append("")
    lines.append(res.get("note", ""))
    return "\n".join(lines) + "\n"
