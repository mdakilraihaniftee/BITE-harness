"""Automatic per-experiment and aggregate reports (generated after every invocation).

Every number in a report is computed from the experiment's own records at report time.
Smoke and minor runs are labeled pilot evidence; replay is never labeled live; blocked
configurations are listed with their disposition rather than dropped.
"""

from __future__ import annotations

import csv
import json
import math
import os
import socket
from collections import Counter
from pathlib import Path
from typing import Any

from . import exhibits as X
from .checkpoints import atomic_write_json, read_json, read_jsonl
from .metrics import coverage, describe, group_summary, latency
from .registry import EXPERIMENTS, base_id
from .result_schema import BLOCKED_STATUSES, COMPLETED_STATUSES
from .run_identity import job_hardware
from .statistics import comparisons

TREATMENT = {"E03": "A0", "E12": "B7"}
CONTROLS = {"E01": ["B1", "B2", "B3", "B6", "B4", "B0"], "E01P": ["B3", "B6"],
            "E01F": ["B3", "B5", "B6", "B6R", "B6D", "B6DR"], "E13L": ["B3", "B6", "B6R"],
            "E02": ["B2", "B3", "B5", "B6", "B6R", "B6D", "B6DR"], "E03": ["A1", "A2", "A3", "A4", "A5",
            "A6", "A7", "A9"], "E04": ["B3", "B5", "B6", "B6R"], "E04b": ["B3", "B5", "B6", "B6R"], "E07": ["B3"],
            "E08": ["B3", "B6", "B6R", "A4"], "E09": ["B1", "B3"], "E10": ["B1", "B3"], "E11": ["B3", "B6", "B6R"], "E13": ["B3", "B6", "B6R"],
            "E12": ["B3", "B5"]}
MEASURES = {"natural": ["score", "correct", "latency_s", "tool_calls", "joint_success"],
            "conditional": ["latency_s", "credits", "joint_success"]}
FLAT = ("experiment", "run_mode", "execution_mode", "status", "dataset", "question_id", "plan_id", "investigation_id",
        "family", "structure", "method", "variant", "backbone", "workers", "seed", "budget_level", "deadline_level",
        "resource_config", "perturbation", "correct", "official_score", "deadline_met", "budget_respected",
        "joint_success", "realized_world", "failure_reason", "reused_from", "rollout_key", "trace_path")


def records(exp_dir: Path) -> list[dict]:
    last: dict[str, dict] = {}
    for r in read_jsonl(exp_dir / "raw_results.jsonl"):
        if "_corrupt_line" in r:
            continue
        last[r["rollout_key"]] = r
    return list(last.values())


def kind(eid: str) -> str:
    eid = base_id(eid)
    return "natural" if eid in ("E01", "E01P", "E09", "E10", "E10b", "E13b") else "conditional" if eid in CONTROLS else "other"


def finalize(ctx, eid: str, exp_dir: Path, *, command: str = "") -> dict[str, Any]:
    exp = EXPERIMENTS[eid]
    rows = records(exp_dir)
    cov = coverage(rows)
    stats_cfg = ctx.config["statistics"]
    tables, figures = exp_dir / "tables", exp_dir / "figures"
    _flat_csv(rows, exp_dir / "results.csv")
    _jsonl([{k: r.get(k) for k in ("dataset", "question_id", "method", "variant", "seed", "final_answer", "correct",
                                   "official_score", "status")} for r in rows if r.get("final_answer") is not None],
           exp_dir / "predictions.jsonl")
    _jsonl([{k: r.get(k) for k in FLAT} for r in rows if r["status"] not in COMPLETED_STATUSES], exp_dir / "failures.jsonl")
    by_method = group_summary([r for r in rows if r.get("population_category") != "human_diagnostic"],
                              ("method_variant",))
    by_dataset = group_summary(rows, ("dataset", "method_variant"))
    _dict_csv(by_method, exp_dir / "metrics_by_method.csv")
    _dict_csv(by_dataset, exp_dir / "metrics_by_dataset.csv")
    comps = []
    k = kind(eid)
    confirm = [r for r in rows if r.get("population_category") != "human_diagnostic"]
    if k in ("natural", "conditional"):
        comps = comparisons(confirm, TREATMENT.get(base_id(eid), "B7"), CONTROLS.get(base_id(eid), ["B3"]), MEASURES[k],
                            resamples=stats_cfg["bootstrap_resamples"], seed=stats_cfg["bootstrap_seed"],
                            confidence=stats_cfg["confidence"])
        comps = [c for c in comps if c["matched"] or c["unmatched"]]
    _dict_csv(comps, exp_dir / "paired_comparisons.csv")
    atomic_write_json(exp_dir / "confidence_intervals.json", {"definition": "paired grouped bootstrap of mean "
                      "differences (treatment - control)", "comparisons": comps})
    special = specific(ctx, eid, rows, exp_dir)
    diag = [r for r in rows if r.get("population_category") == "human_diagnostic"]
    if diag:
        special.setdefault("summary", {})["live_path_diagnostic"] = [
            {"method": r["method"], "status": r["status"], "execution_mode": r["execution_mode"],
             "evidence_ready_s": (r.get("timing") or {}).get("evidence_ready_s"),
             "measured_durations": (r.get("timing") or {}).get("measured_durations"),
             "failure_reason": r.get("failure_reason")} for r in diag]
    summary = {"experiment": eid, "title": exp.title, "question": exp.question, "run_id": ctx.run_dir.name,
               "run_mode": ctx.mode, "execution_modes": dict(Counter(r["execution_mode"] for r in rows)),
               "coverage": cov, "by_method": by_method, "specific": special.get("summary"),
               "verification_level": verification_level(rows),
               "pilot": ctx.mode != "full" or getattr(ctx, "split", "test") == "development"}
    atomic_write_json(exp_dir / "summary.json", X.jsonable(summary))
    tbl = X.write_table(by_method, tables, f"{eid}_by_method", caption=f"{eid} {exp.title} by method",
                        columns=["method_variant", "records", "completed", "correct", "timeouts", "blocked",
                                 "score_mean", "latency_median_s", "latency_p90_s", "credits_mean",
                                 "joint_success_rate", "mechanism_activation_rate"])
    from .audit import audit_experiment

    audit = audit_experiment(ctx.run_dir, exp_dir, eid, rows)
    atomic_write_json(exp_dir / "audit.json", audit)
    (exp_dir / "REPORT.md").write_text(report_md(ctx, eid, rows, cov, by_method, comps, special, audit, command))
    (exp_dir / "VERIFICATION.md").write_text(verification_md(eid, rows, audit))
    (exp_dir / "PAPER_FINDINGS.md").write_text(findings_md(ctx, eid, rows, cov, comps, special))
    return {"summary": summary, "tables": [tbl] + special.get("tables", []), "figures": special.get("figures", []),
            "audit": audit}


# ------------------------------------------------------------------ experiment-specific exhibits
def specific(ctx, eid: str, rows: list[dict], exp_dir: Path) -> dict:
    from . import refined_reporting as R

    eid_orig = eid
    eid = base_id(eid)
    t, f = exp_dir / "tables", exp_dir / "figures"
    mode = mode_label(rows)
    done = [r for r in rows if r["status"] in COMPLETED_STATUSES]
    out: dict[str, Any] = {"tables": [], "figures": [], "summary": {}}
    if eid in ("E01", "E01P", "E09", "E10", "E10b", "E13b"):
        per = group_summary(rows, ("dataset", "method_variant"))
        out["tables"].append(X.write_table(per, t, f"{eid}_natural_performance", caption="Natural benchmark performance",
                                           columns=["dataset", "method_variant", "records", "completed", "correct_rate",
                                                    "score_mean", "latency_median_s", "joint_success_rate",
                                                    "blocked"]))
        out["figures"].append(X.method_points(group_summary(done, ("dataset", "method_variant")), f,
                                              f"{eid}_latency_by_dataset", key="latency_median_s",
                                              label="median end-to-end latency (s)", mode_label=mode,
                                              title="Natural latency", group_key="dataset"))
        active = [r for r in done if (r.get("scheduling") or {}).get("activated")]
        out["summary"]["scheduler_active_subset"] = {"n": len(active), "denominator": len(done),
                                                     "note": "diagnostic only; never replaces the full population"}
    if eid in ("E02", "E03", "E07", "E08", "E11", "E12", "E13"):
        fam = group_summary(rows, ("family", "method_variant"))
        out["tables"].append(X.write_table(fam, t, f"{eid}_by_family", caption="Per-family results",
                                           columns=["family", "method_variant", "records", "completed",
                                                    "latency_median_s", "credits_mean", "joint_success_rate",
                                                    "speculative_calls_mean", "unused_speculative_mean",
                                                    "mechanism_activation_rate"]))
        out["figures"].append(X.method_points(group_summary(done, ("method_variant",)), f, f"{eid}_completion",
                                              key="latency_median_s", label="median completion (s)", mode_label=mode,
                                              title=EXPERIMENTS[eid].title))
        out["summary"]["mechanism"] = mechanism_summary(done)
    if eid == "E04":
        s = group_summary(done, ("budget_level", "method_variant"))
        out["tables"].append(X.write_table(s, t, "E04_budget_levels", caption="Budget trade-off"))
        out["figures"].append(X.level_plot(s, f, "E04_budget_tradeoff", level_key="budget_level",
                                           levels=["TIGHT", "MODERATE", "LOOSE"],
                                           measures=[("latency_median_s", "median completion (s)"),
                                                     ("joint_success_rate", "joint success rate"),
                                                     ("credits_mean", "mean committed credits")],
                                           mode_label=mode, title="Budget trade-off"))
        out["summary"]["budget_distinctness"] = budget_distinctness_from_records(rows)
        atomic_write_json(exp_dir / "budget_distinctness.json", out["summary"]["budget_distinctness"])
    if eid == "E04b":
        s = group_summary(done, ("deadline_level", "method_variant"))
        out["tables"].append(X.write_table(s, t, "E04b_deadline_levels", caption="Deadline sensitivity"))
        out["figures"].append(X.level_plot(s, f, "E04b_deadline_sensitivity", level_key="deadline_level",
                                           levels=["TIGHT", "MODERATE", "LOOSE"],
                                           measures=[("deadline_met_rate", "deadline met rate"),
                                                     ("joint_success_rate", "joint success rate"),
                                                     ("credits_mean", "mean committed credits")],
                                           mode_label=mode, title="Deadline sensitivity"))
    if eid == "E07":
        s = group_summary(done, ("workers", "method_variant"))
        s = [{**r, "workers": str(r["workers"])} for r in s]
        levels = sorted({r["workers"] for r in s}, key=int)
        out["figures"].append(X.level_plot(s, f, "E07_worker_scaling", level_key="workers", levels=levels,
                                           measures=[("latency_median_s", "median completion (s)"),
                                                     ("scheduler_overhead_mean_s", "scheduler time (s)")],
                                           mode_label=mode, title="Worker scaling (fixed capacity and budget)"))
    if eid == "E08":
        s = group_summary(done, ("resource_config", "method_variant"))
        out["tables"].append(X.write_table(s, t, "E08_resource_configs", caption="Resource contention"))
        case = next((r for r in done if "shared_blocking" in str(r.get("structure"))), None)
        rule = "preregistered: first shared-blocking (W14-pattern) investigation, C4_shared"
        if case:
            traces = []
            for m in ("B3", "B7"):
                match = next((r for r in done if r.get("plan_id") == case["plan_id"] and r["method"] == m
                              and r.get("variant") in (None, "-") and r.get("resource_config") == case.get("resource_config")
                              and r.get("trace_path")), None)
                if match:
                    tr = read_json(ctx.run_dir / match["trace_path"]) or {}
                    tr["evidence_ready_s"] = (match.get("timing") or {}).get("evidence_ready_s")
                    traces.append((m, tr))
            out["figures"].append(X.timeline(traces, f, "E08_timeline", mode_label=mode,
                                             title="Contention timeline", selection_rule=rule))
        else:
            out["figures"].append(X.no_data(f, "E08_timeline", "no completed shared-blocking case in this run"))
        out["summary"]["timeline_selection_rule"] = rule
    if eid == "E11":
        s = group_summary(rows, ("perturbation", "method_variant"))
        out["tables"].append(X.write_table(s, t, "E11_perturbations", caption="Robustness (one factor at a time)",
                                           columns=["perturbation", "method_variant", "records", "completed",
                                                    "latency_median_s", "credits_mean", "deadline_met_rate",
                                                    "budget_respected_rate", "joint_success_rate"]))
        out["summary"]["invalid_dispatch_prevented"] = sum((r.get("scheduling") or {}).get(
            "invalid_dispatch_prevented") or 0 for r in rows)
    if eid == "E13":
        s = group_summary(done, ("seed", "method_variant"))
        out["tables"].append(X.write_table(s, t, "E13_seeds", caption="Repeated seeds"))
    if eid_orig in R.CONDITIONAL:
        R.conditional_exhibits(ctx, eid_orig, rows, exp_dir, out)
    if eid_orig == "E02F":
        R.fidelity_exhibits(rows, exp_dir, out)
    if eid == "E00":
        vals: dict[str, list[float]] = {}
        for r in done:
            if (r.get("timing") or {}).get("service_s") is not None and r["execution_mode"] == "LIVE":
                vals.setdefault(r.get("tool"), []).append(r["timing"]["service_s"])
        out["figures"].append(X.distribution(vals, f, "E00_tool_latency", label="service time (s)", mode_label=mode,
                                             title="Tool latency"))
        out["summary"].update(profile_outputs(ctx, rows, exp_dir))
    if eid == "E05":
        out["summary"].update(theory_tables(rows, t, out))
    if eid == "E05b":
        out["summary"].update(reference_tables(rows, t, out))
        from .suite import agent_plan_reference_inventory

        inv = agent_plan_reference_inventory(ctx)
        if inv:
            out["summary"]["agent_plan_inventory"] = inv
            out["tables"].append(X.write_table(inv, t, "E05b_agent_plan_inventory",
                                               caption="E05b: every E1P-F candidate, its eligibility and whether the "
                                                       "exact reference evaluates it"))
    if eid == "E06":
        analysis = next((r.get("analysis") for r in rows if r.get("analysis")), None)
        out["summary"]["analysis"] = analysis
        comp = (analysis or {}).get("comprehensive")
        if comp and comp.get("rows"):
            out["summary"]["coverage"] = comp["coverage"]
            out["tables"].append(X.write_table(comp["rows"], t, "E06_applicability_activation",
                                               caption="E06: applicability and mechanism activation per experiment, "
                                                       "execution mode and method (explicit denominators)"))
    if eid == "E12":
        out["summary"]["comparator_status"] = dict(Counter((r.get("comparator"), r["status"]) for r in rows
                                                           if r.get("comparator")).items()).__repr__()
    return out


def budget_distinctness_from_records(rows: list[dict]) -> dict:
    """Effective caps per investigation and budget level, as executed (records' ``limits``)."""
    caps: dict[str, dict] = {}
    for r in rows:
        lim = r.get("limits") or {}
        if r.get("budget_level") and "budget_cap" in lim:
            caps.setdefault(r.get("investigation_id"), {})[r["budget_level"]] = lim["budget_cap"]
    hist: dict[str, int] = {}
    dup_rows = []
    for inv, by_level in sorted(caps.items(), key=lambda kv: str(kv[0])):
        n = len(set(by_level.values()))
        hist[str(n)] = hist.get(str(n), 0) + 1
        if n < len(by_level):
            dup_rows.append({"investigation_id": inv, "caps": by_level})
    return {"investigations": len(caps), "distinct_conditions_histogram": hist,
            "investigations_with_duplicate_caps": len(dup_rows), "duplicates": dup_rows,
            "note": "levels with the same effective cap are one configuration (same rollout fingerprint, reused); "
                    "comparisons across such levels are not independent conditions"}


def mechanism_summary(done: list[dict]) -> dict:
    b7 = [r for r in done if r["method"] == "B7"]
    sch = [r.get("scheduling") or {} for r in b7]
    return {"B7_or_variant_records": len(b7), "activated": sum(bool(s.get("activated")) for s in sch),
            "deductions_changed_decision": sum(s.get("deductions_changed_decision") or 0 for s in sch),
            "forced_dispatched": sum(s.get("forced_dispatched") or 0 for s in sch),
            "infeasible_detected": sum(s.get("infeasible_detected") or 0 for s in sch),
            "reservation_blocked": sum(s.get("reservation_blocked") or 0 for s in sch),
            "adapter_seconds_total": sum(s.get("adapter_seconds") or 0 for s in sch)}


REPLICA_TOLERANCE = 1.25     # max/min ratio of per-replica warm medians accepted as one common profile
SIZE_MIN_N, SIZE_MIN_RHO = 15, 0.5


def _spearman(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 3:
        return None

    def ranks(v):
        order = sorted(range(n), key=lambda i: v[i])
        r = [0.0] * n
        for pos, i in enumerate(order):
            r[i] = pos
        return r
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else None


def size_model(rows: list[dict]) -> dict | None:
    """Simple size-aware estimate: medians per input-megapixel tercile, only when the development
    measurements show a clear monotone size effect (Spearman rho >= 0.5, n >= 15)."""
    pts = [((r.get("profile") or {}).get("input_dimensions"), r["timing"]["service_s"]) for r in rows]
    pts = [(d[0] * d[1] / 1e6, t) for d, t in pts if d and len(d) == 2]
    if len(pts) < SIZE_MIN_N:
        return None
    rho = _spearman([p[0] for p in pts], [p[1] for p in pts])
    if rho is None or rho < SIZE_MIN_RHO:
        return {"applied": False, "spearman_rho": rho, "n": len(pts),
                "reason": f"no clear size effect (rho {rho if rho is None else round(rho, 3)} < {SIZE_MIN_RHO})"}
    mp = sorted(p[0] for p in pts)
    edges = [mp[len(mp) // 3], mp[2 * len(mp) // 3]]
    bins = [[t for m, t in pts if m < edges[0]], [t for m, t in pts if edges[0] <= m < edges[1]],
            [t for m, t in pts if m >= edges[1]]]
    meds = [describe(b).get("median") for b in bins]
    if any(m is None for m in meds):
        return {"applied": False, "spearman_rho": rho, "n": len(pts), "reason": "an empty size bin"}
    return {"applied": True, "kind": "median per input-megapixel tercile", "spearman_rho": round(rho, 3),
            "n": len(pts), "edges_megapixels": [round(e, 4) for e in edges], "medians_s": meds,
            "rule": "estimate = median of the bin containing the investigation's input-image megapixels"}


def _tool_stats(rows: list[dict]) -> dict:
    warm = [r for r in rows if r["timing"].get("warm")]
    cold = [r for r in rows if not r["timing"].get("warm")]
    base = warm or cold
    dw, dc = describe([r["timing"]["service_s"] for r in warm]), describe([r["timing"]["service_s"] for r in cold])
    mps = [d[0] * d[1] / 1e6 for d in ((r.get("profile") or {}).get("input_dimensions") for r in rows) if d]
    mem = [((r.get("resources") or {}).get("gpu_memory") or {}).get("used_mib_after_call") for r in rows]
    return {"warm": {k: dw.get(k) for k in ("n", "mean", "median", "sd", "p90", "p95", "min", "max")},
            "cold": {k: dc.get(k) for k in ("n", "mean", "median", "max")},
            "queue_mean_s": describe([r["timing"].get("queue_s") for r in rows]).get("mean"),
            "end_to_end_median_s": describe([r["timing"].get("completion_s") for r in base]).get("median"),
            "input_megapixels": describe(mps) and {k: describe(mps).get(k) for k in ("min", "median", "max")},
            "images_per_call": sorted({(r.get("profile") or {}).get("images") for r in rows} - {None}),
            "gpu_memory_max_mib": max([m for m in mem if m is not None], default=None),
            "basis": "warm" if warm else "cold_only", "size_model": size_model(base)}


def profile_outputs(ctx, rows: list[dict], exp_dir: Path) -> dict:
    """E0 artifacts: tool_profile.json/csv, latency summary, mapping, estimates, charges, readiness.

    Replicated deployments are profiled per replica; a common profile is accepted only when every
    tool's per-replica warm medians agree within REPLICA_TOLERANCE (otherwise the estimates file
    says so and ``Context.estimates`` refuses it)."""
    live = [r for r in rows if r["execution_mode"] == "LIVE" and r["status"] in COMPLETED_STATUSES]
    atomic_write_json(exp_dir / "tool_profile.json", X.jsonable(rows))
    _dict_csv([{"tool": r.get("tool"), "replica": r.get("replica"), "repetition": r.get("repetition"),
                "status": r["status"], **(r.get("timing") or {}), **(r.get("profile") or {})} for r in rows],
              exp_dir / "tool_profile.csv")
    summ, est, per_replica = [], {}, {}
    tools = sorted({r.get("tool") for r in rows if r.get("tool")})
    replicas = sorted({r.get("replica") for r in live if r.get("replica")})
    comparable = {}
    for tool in tools:
        trows = [r for r in live if r.get("tool") == tool]
        st = _tool_stats(trows) if trows else None
        status = Counter(r["status"] for r in rows if r.get("tool") == tool)
        errors = [r.get("failure_reason") for r in rows if r.get("tool") == tool and r["status"] not in COMPLETED_STATUSES]
        reps = {rp: _tool_stats([r for r in trows if r.get("replica") == rp]) for rp in replicas
                if any(r.get("replica") == rp for r in trows)}
        per_replica[tool] = {rp: v["warm"] for rp, v in reps.items()}
        meds = [v["warm"]["median"] for v in reps.values() if v["warm"].get("median")]
        ratio = max(meds) / min(meds) if len(meds) > 1 and min(meds) > 0 else None
        comparable[tool] = {"replica_median_ratio": round(ratio, 3) if ratio else None,
                            "comparable": ratio is None or ratio <= REPLICA_TOLERANCE}
        w = (st or {}).get("warm") or {}
        summ.append({"tool": tool, "warm_calls": w.get("n") or 0, "cold_calls": ((st or {}).get("cold") or {}).get("n") or 0,
                     "mean_s": w.get("mean"), "median_s": w.get("median"), "sd_s": w.get("sd"), "p90_s": w.get("p90"),
                     "p95_s": w.get("p95"), "max_s": w.get("max"), "cold_median_s": ((st or {}).get("cold") or {}).get("median"),
                     "queue_mean_s": (st or {}).get("queue_mean_s"), "end_to_end_median_s": (st or {}).get("end_to_end_median_s"),
                     "gpu_memory_max_mib": (st or {}).get("gpu_memory_max_mib"), "basis": (st or {}).get("basis"),
                     "size_aware": bool(((st or {}).get("size_model") or {}).get("applied")),
                     "replica_median_ratio": comparable[tool]["replica_median_ratio"],
                     "errors": len(errors), "statuses": dict(status)})
        est[tool] = ({"median_s": w["median"], "mean_s": w.get("mean"), "sd_s": w.get("sd"), "p90_s": w.get("p90"),
                      "p95_s": w.get("p95"), "source": "development_profile", "n": w["n"], "basis": st["basis"],
                      "pool": ctx.config["tools"]["pools"].get(tool), "size_model": st["size_model"],
                      "charge_credits": ctx.config["tools"]["charges"].get(tool, ctx.config["tools"]["charges"].get("default")),
                      "per_replica_median_s": {rp: v.get("median") for rp, v in per_replica[tool].items()}}
                     if w.get("n") else
                     {"median_s": None, "source": "prior (montecarlo.PROBE_PRIORS)", "n": 0})
    _dict_csv(summ, exp_dir / "tool_latency_summary.csv")
    atomic_write_json(exp_dir / "tool_profile_statistics.json", {"tools": summ, "per_replica": per_replica})
    atomic_write_json(exp_dir / "tool_resource_mapping.json", ctx.config["tools"]["pools"])
    all_ok = all(v["comparable"] for v in comparable.values())
    hardware = job_hardware()
    provenance = {}
    if hardware:
        provenance["hardware"] = hardware
        from .run_identity import file_sha256

        provenance["tool_profile_sha256"] = file_sha256(exp_dir / "tool_profile.json")
        if hardware.get("cluster") == "tigris":
            provenance["allocation"] = {"node": socket.gethostname(), "job_id": os.environ.get("SLURM_JOB_ID")}
    atomic_write_json(exp_dir / "duration_estimates.json",
                      {"estimates": est, "rule": "median warm service time on development inputs only "
                       "(sampling.development); confirmatory durations never feed the scheduler; tools with a clear "
                       "size effect carry a size_model (median per input-megapixel tercile)",
                       "consumed_by": "--estimates-profile <this file> (Context.estimates): action estimates of every "
                                      "generated plan, every policy's View.estimates, the Phase-4 adapter's residual "
                                      "durations, the deadline/budget anchors (reference_times), and the natural B7 "
                                      "Phase-4 plan executor (natural.run_one(estimates_profile=...); its fingerprint "
                                      "is in the B7 rollout fingerprint and in every phase4 record). Other natural "
                                      "methods (B0-B6) have no hook that reads duration estimates",
                       "deployment": getattr(ctx, "deployment", None),
                       **provenance,
                       "architecture": _architecture(ctx), "replicas": replicas or None,
                       "replica_comparability": {"tolerance_ratio": REPLICA_TOLERANCE, "comparable": all_ok,
                                                 "tools": comparable,
                                                 "rule": "pooled common profile only if every tool's per-replica warm "
                                                         "medians agree within the tolerance"},
                       "run_id": ctx.run_dir.name, "pilot": ctx.mode != "full",
                       "repetitions": {t: (est[t].get("n") or 0) for t in est}})
    atomic_write_json(exp_dir / "charge_configuration.json", ctx.config["tools"]["charges"])
    from .reference import ensure_ortools

    services = ctx.services()
    readiness = {"router": services["router"], "model": services["model"], "tools": services["tools"],
                 "phase4_engine_importable": _importable("openvlharness.parsec_vl.research.capacity_conditioned"),
                 "exact_reference_importable": _importable("openvlharness.parsec_vl.research.capacity_flexible"),
                 "ortools_available": ensure_ortools(), "integration_check": integration_check()}
    atomic_write_json(exp_dir / "system_readiness.json", readiness)
    lines = ["# System readiness", "", f"Router: {services['router']}", f"Model endpoint: {services['model']}", "",
             "| Tool | Backend | Reachable |", "|---|---|---|"]
    lines += [f"| {k} | {v['backend']} | {v['reachable']} |" for k, v in services["tools"].items()]
    lines += ["", f"Phase-4 engine importable: {readiness['phase4_engine_importable']}",
              f"OR-Tools available (CP lower-bound refinement): {readiness['ortools_available']}",
              f"Integration check (B7 on the diagnostic witness, replay): {readiness['integration_check']}", "",
              "Unavailable services were not started by this tool (GPU services may belong to other users)."]
    (exp_dir / "system_readiness_report.md").write_text("\n".join(lines) + "\n")
    return {"latency_summary": summ, "estimates": est}


def _architecture(ctx) -> str | None:
    try:
        from .suite import deployment_architecture

        return deployment_architecture(ctx)
    except Exception:  # noqa: BLE001
        return None


def integration_check() -> dict:
    from .investigations import diagnostic_witness
    from .policies import BASELINES
    from .replay import ReplaySettings, run
    from .suite import DEFAULT_ESTIMATES

    inv = diagnostic_witness(DEFAULT_ESTIMATES, "priors")
    s = ReplaySettings({"gpu_sam3": 1, "gpu_ocr": 1, "gpu_depth": 1, "cpu_local": 2}, 2, 2, deadline=1.0)
    r = run(inv, BASELINES["B7"], s, world=1, durations={a.id: a.estimate for a in inv.actions})
    return {"status": r["status"], "activated": r["scheduling"].get("activated"),
            "forced_dispatched": r["scheduling"].get("forced_dispatched"), "adapter_calls": r["scheduling"].get("adapter_calls")}


def _importable(name: str) -> bool:
    import importlib.util

    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def theory_tables(rows: list[dict], t: Path, out: dict) -> dict:
    agg = next((r["retained"]["value"] for r in rows if (r.get("retained") or {}).get("item") == "aggregate"), None)
    pipe = next((r["retained"]["value"] for r in rows if (r.get("retained") or {}).get("item") ==
                 "phase3_pipeline_on_phase4_run"), None)
    smt = next((r["retained"]["value"] for r in rows if (r.get("retained") or {}).get("item") == "smt_strict"), None)
    table = []
    if agg:
        allv = agg["all"]
        for arm, meaning in (("X7", "capacity-conditioned acquisition implications"),
                             ("X9", "full structural relaxation"),
                             ("X11", "structural relaxation + generic scenario grouping")):
            a = allv["arms"][arm]
            table.append({"arm": arm, "meaning": meaning, "models": allv["n"], "gaps": allv["gaps"],
                          "strict_improvements": a["strict"], "closed_gaps": a["closed"],
                          "material_including_closed": a["material_including_closed"]})
    out["tables"].append(X.write_table(table, t, "E05_theory_summary",
                                       caption="Retained X7-X11 results (Phase 4, verified; X7 is not a capacity-free baseline)"))
    return {"theory_table": table, "smt_strict": smt,
            "certificates_verified": (pipe or {}).get("headline", {}).get("certificates_verified") if pipe else None,
            "source": rows[0]["retained"]["source"] if rows and rows[0].get("retained") else None}


def reference_tables(rows: list[dict], t: Path, out: dict) -> dict:
    """E05b tables, one per population (controlled benchmark-grounded vs actual agent-generated plans;
    2026-12-07 correction: the agent-generated population is evaluated and never pooled)."""
    summary = {}
    for pop, label in (("controlled", "controlled benchmark-grounded models"),
                       ("agent_generated", "actual agent-generated (frozen E1P-F) plan models")):
        table = []
        for r in rows:
            ref = r.get("reference") or {}
            rpop = ref.get("population") or r.get("population_category") or r.get("population_kind")
            if (rpop == "agent_generated") != (pop == "agent_generated"):
                continue
            pol = ref.get("policies") or {}
            pir = ref.get("perfect_information_reference") or {}
            bud = ref.get("budget") or {}
            table.append({"investigation": r.get("investigation_id"), "plan_id": r.get("plan_id"),
                          "structure": r.get("structure"), "status": r["status"],
                          "applicability": (ref.get("applicability") or {}).get("class"),
                          "lower_bound": ref.get("lower_bound"), "perfect_information": pir.get("value"),
                          "exact_opt": ref.get("exact_value"),
                          "model_optimum": ref.get("model_optimum_value", ref.get("exact_value")),
                          "model_optimum_status": ref.get("model_optimum_status", ref.get("exact_status")),
                          **{f"{m}_obj": p_.get("value") for m, p_ in pol.items()}, "gap_B7": ref.get("gap_B7_ms"),
                          "model_gap_B7": ref.get("model_gap_B7_ms", ref.get("gap_B7_ms")),
                          "necessary_budget": bud.get("necessary_worst_case_mandatory"),
                          "sufficient_budget": bud.get("sufficient_union"),
                          "checks_pass": all((ref.get("checks") or {"_": False}).values()),
                          "artifact": ref.get("artifact"),
                          "unsupported": None if r["status"] not in ("UNSUPPORTED_THEORETICAL_SCOPE", "NOT_APPLICABLE")
                          else r.get("failure_reason")})
        if not table:
            summary[pop] = {"rows": 0}
            continue
        name = "E05b_agent_grounded_reference" if pop == "controlled" else "E05b_agent_generated_reference"
        out["tables"].append(X.write_table(
            table, t, name, caption=f"E05b {label}: certified LB <= perfect-information <= exact contingent OPT <= "
                                    "policy objective (seconds, robust, estimated durations; not live latency)"))
        exact = [r for r in table if r["exact_opt"] is not None]
        model = [r for r in table if r["model_optimum"] is not None]
        summary[pop] = {"exact": len(exact), "rows": len(table),
                        "model_optimum_only": len(model) - len(exact),
                        "B7_at_model_optimum": sum(1 for r in model if r["model_gap_B7"] in ("0/1",)),
                        "B7_at_optimum": sum(1 for r in exact if r["gap_B7"] in ("0/1",)),
                        "checks_failed": sum(1 for r in table if r["exact_opt"] is not None and not r["checks_pass"]),
                        "unsupported": sum(1 for r in table if r["unsupported"])}
    c = summary.get("controlled") or {}
    return {"exact": c.get("exact", 0), "rows": c.get("rows", 0), "B7_at_optimum": c.get("B7_at_optimum", 0),
            "checks_failed": c.get("checks_failed", 0) + (summary.get("agent_generated") or {}).get("checks_failed", 0),
            "by_population": summary}


# ------------------------------------------------------------------ markdown
def mode_label(rows: list[dict]) -> str:
    modes = sorted({r["execution_mode"] for r in rows if r["status"] not in BLOCKED_STATUSES}) or ["none executed"]
    return "+".join(modes)


def verification_level(rows: list[dict]) -> str:
    done = [r for r in rows if r["status"] in COMPLETED_STATUSES or r["status"] in ("PARTIAL", "BUDGET_EXHAUSTED",
                                                                                      "INVALID_PLAN", "TOOL_ERROR")]
    modes = {r["execution_mode"] for r in done}
    if {"LIVE", "FIXED_PLAN_LIVE"} & modes:
        return "IMPLEMENTED_AND_LIVE_SMOKE_VERIFIED"
    if modes & {"TRACE_REPLAY", "EXACT_REFERENCE", "RETAINED_EVIDENCE", "TRACE_ANALYSIS"}:
        return "IMPLEMENTED_AND_REPLAY_VERIFIED"
    if "FIXTURE_TEST" in modes:
        return "IMPLEMENTED_AND_FIXTURE_VERIFIED"
    if rows and all(r["status"] in BLOCKED_STATUSES for r in rows):
        return "IMPLEMENTED_BUT_EXTERNAL_DEPENDENCY_BLOCKED"
    return "PARTIALLY_IMPLEMENTED"


def _comp_line(c: dict) -> str:
    ci = "n/a" if c.get("ci") is None else f"[{c['ci'][0]:.4g}, {c['ci'][1]:.4g}]"
    md = "n/a" if c.get("mean_diff") is None else f"{c['mean_diff']:.4g}"
    extra = f"; geometric-mean speedup {c['speedup_geometric_mean']:.3f}" if c.get("speedup_geometric_mean") else ""
    extra += " (pilot: <10 groups, interval unreliable)" if c.get("note") else ""
    return (f"| {c['treatment']} vs {c['control']} | {c['measure']} | {c['matched']} | {c['unmatched']} | "
            f"{c['wins']}/{c['ties']}/{c['losses']} | {md} | {ci}{extra} |")


def report_md(ctx, eid, rows, cov, by_method, comps, special, audit, command) -> str:
    exp = EXPERIMENTS[eid]
    mode = mode_label(rows)
    pilot = ctx.mode != "full" or getattr(ctx, "split", "test") == "development"
    L = [f"# {eid} — {exp.title}", "",
         f"> {'PILOT EVIDENCE (' + ctx.mode + ' mode): not confirmatory. ' if pilot else ''}"
         f"Execution mode(s): **{mode}**." + (" Replay results are not live measurements." if "TRACE_REPLAY" in mode else ""),
         "", "## A. Experiment identity", "", f"- Research question: {exp.question}", f"- Run mode: {ctx.mode}",
         f"- Run identity: `{ctx.run_dir.name}`", f"- Configuration fingerprint: `{ctx.config['_fingerprint']}`",
         f"- Priority / placement: {exp.priority} / {exp.placement}", "",
         "## B. Configuration", "",
         f"- Datasets: {sorted({r.get('dataset') for r in rows if r.get('dataset')}) or 'n/a'}",
         f"- Distinct examples/plans: {len({(r.get('dataset'), r.get('question_id'), r.get('plan_id')) for r in rows})}",
         f"- Methods/variants: {sorted({r['method'] + ('' if r.get('variant') in (None, '-') else '/' + r['variant']) for r in rows})}",
         f"- Backbone: {sorted({r.get('backbone') for r in rows if r.get('backbone')})}",
         f"- Workers: {sorted({r.get('workers') for r in rows if r.get('workers') is not None})}",
         f"- Budget levels: {sorted({r.get('budget_level') for r in rows if r.get('budget_level')})}; "
         f"deadline levels: {sorted({r.get('deadline_level') for r in rows if r.get('deadline_level')})}",
         f"- Resources: {ctx.config['resources']['default']} (logical capacities); "
         f"configs used: {sorted({r.get('resource_config') for r in rows if r.get('resource_config')})}",
         f"- Seeds: {sorted({r.get('seed') for r in rows if r.get('seed') is not None})}",
         f"- Duration estimates: {(lambda e: e[1])(ctx.estimates())}", "",
         "## C. Coverage", "", "| Attempted | Completed | Correct | Incorrect | Timed out | Failed | Unsupported | Not executed / blocked |",
         "|---:|---:|---:|---:|---:|---:|---:|---:|",
         f"| {cov.get('attempted', 0)} | {cov.get('completed', 0)} | {cov.get('correct', 0)} | {cov.get('incorrect', 0)} | "
         f"{cov.get('timed_out', 0)} | {cov.get('failed', 0)} | {cov.get('unsupported', 0)} | {cov.get('not_executed', 0)} |",
         "", f"Status counts: `{ {k: v for k, v in cov.items() if k.isupper()} }`", ""]
    blocked = Counter((r["status"], (r.get("failure_reason") or "")[:140]) for r in rows if r["status"] in BLOCKED_STATUSES)
    if blocked:
        L += ["Blocked configurations (not executed, not counted as results):", ""]
        L += [f"- {n} × {s}: {why}" for (s, why), n in blocked.most_common(12)]
        L.append("")
    L += ["## D. Principal results", "", X.markdown(by_method, ["method_variant", "records", "completed", "correct_rate",
                                                                "score_mean", "latency_median_s", "latency_p90_s",
                                                                "credits_mean", "joint_success_rate",
                                                                "scheduler_overhead_mean_s", "mechanism_activation_rate"]),
          ""]
    if special.get("summary"):
        L += ["Experiment-specific summary:", "", "```json", json.dumps(X.jsonable(special["summary"]), indent=1)[:4000],
              "```", ""]
    L += ["## E. Matched comparisons", ""]
    if comps:
        L += ["| Comparison | Measure | Matched | Unmatched | W/T/L | Mean diff (T−C) | 95% CI |", "|---|---|---:|---:|---|---:|---|"]
        L += [_comp_line(c) for c in comps]
        L += ["", "Differences are treatment minus control; for latency/credits negative favours the treatment. "
              "Intervals: paired grouped bootstrap "
              f"({ctx.config['statistics']['bootstrap_resamples']} resamples, seed {ctx.config['statistics']['bootstrap_seed']})."]
    else:
        L.append("No matched comparison is available (no paired completed records).")
    L += ["", "## F. Methodological interpretation", "", interpretation(eid, rows, comps, special), "",
          "## G. Negative results", "", negatives(rows, comps), "",
          "## H. Limitations", "", limitations(ctx, eid, rows), "",
          "## I. Publication-ready findings", "", "See `PAPER_FINDINGS.md` (generated from these records).", "",
          "## J. Reproduction", "", f"Command used: `{command or ctx.command}`", "",
          f"Reproduce: `python scripts/parsec_vl/experiments/{exp.script} --mode {ctx.mode} --run-id <new-id>`"
          f" (add `--resume --run-id {ctx.run_dir.name}` to continue this run).", "",
          f"Audit: {audit['passed']} checks passed, {audit['failed']} failed (see `VERIFICATION.md`).", ""]
    return "\n".join(L)


def interpretation(eid, rows, comps, special) -> str:
    done = [r for r in rows if r["status"] in COMPLETED_STATUSES]
    if not done:
        return "No configuration completed; nothing can be inferred from this invocation."
    mech = (special.get("summary") or {}).get("mechanism")
    parts = []
    if mech:
        parts.append(f"PARSEC-VL (B7 and its variants) activated its Phase-4 mechanism in {mech['activated']} of "
                     f"{mech['B7_or_variant_records']} completed rollouts (deductions changed the dispatch "
                     f"{mech['deductions_changed_decision']} times; forced acquisitions {mech['forced_dispatched']}; "
                     f"infeasibility detections {mech['infeasible_detected']}).")
    lat = [c for c in comps if c["measure"] == "latency_s" and c.get("mean_diff") is not None]
    for c in lat:
        direction = "lower" if c["mean_diff"] < 0 else "higher" if c["mean_diff"] > 0 else "equal"
        parts.append(f"Against {c['control']}, {c['treatment']} latency was {direction} on average "
                     f"(mean paired difference {c['mean_diff']:.4g} s over {c['groups']} groups; "
                     f"W/T/L {c['wins']}/{c['ties']}/{c['losses']}).")
    if any(r["execution_mode"] == "TRACE_REPLAY" for r in done):
        parts.append("Replay outcomes measure scheduling under the declared duration model; they are not live latencies "
                     "and do not measure answer correctness.")
    return " ".join(parts) or "Completed records exist but no comparative statement is supported."


def negatives(rows, comps) -> str:
    out = []
    for c in comps:
        if c["losses"]:
            out.append(f"- {c['treatment']} lost to {c['control']} on {c['measure']} in {c['losses']} matched pairs.")
        if c.get("mean_diff") is not None and c["measure"] == "latency_s" and c["mean_diff"] >= 0:
            out.append(f"- No mean latency improvement over {c['control']} (mean diff {c['mean_diff']:.4g} s).")
    fails = Counter(r["status"] for r in rows if r["status"] not in COMPLETED_STATUSES and r["status"] not in BLOCKED_STATUSES)
    if fails:
        out.append(f"- Non-completed executions: {dict(fails)}.")
    fb = sum(1 for r in rows if (r.get("fallback") or {}).get("active"))
    if fb:
        out.append(f"- Fallbacks: {fb}.")
    return "\n".join(out) or "- None observed in this invocation (small samples may hide regressions)."


def limitations(ctx, eid, rows) -> str:
    out = []
    if ctx.mode != "full":
        out.append(f"- {ctx.mode} mode: sample sizes are pilot scale; intervals are unreliable.")
    blocked = Counter(r["status"] for r in rows if r["status"] in BLOCKED_STATUSES)
    if blocked:
        out.append(f"- Blocked dispositions: {dict(blocked)} (unavailable services or authorizations).")
    if any(r["execution_mode"] == "TRACE_REPLAY" for r in rows):
        out.append("- Replay uses a declared lognormal duration model around development estimates; live service "
                   "contention, model inference and coordination time are not represented.")
    if base_id(eid) in ("E02", "E03", "E04", "E04b", "E07", "E08", "E11", "E12", "E13"):
        out.append("- Workloads are controlled benchmark-grounded templates (declared structures), not natural agent behaviour.")
    return "\n".join(out) or "- None beyond the experimental design."


def findings_md(ctx, eid, rows, cov, comps, special) -> str:
    exp = EXPERIMENTS[eid]
    done = [r for r in rows if r["status"] in COMPLETED_STATUSES]
    lat = next((c for c in comps if c["measure"] == "latency_s" and c.get("mean_diff") is not None), None)
    mech = (special.get("summary") or {}).get("mechanism")
    effect = ("not available (no matched completed pairs)" if not lat else
              f"{lat['treatment']} − {lat['control']} mean latency difference {lat['mean_diff']:.4g} s, "
              f"W/T/L {lat['wins']}/{lat['ties']}/{lat['losses']}")
    unc = "n/a" if not lat or lat.get("ci") is None else f"95% paired bootstrap CI [{lat['ci'][0]:.4g}, {lat['ci'][1]:.4g}] s"
    permitted = ("None yet: no completed records." if not done else
                 f"On {len({(r.get('dataset'), r.get('question_id'), r.get('plan_id')) for r in done})} "
                 f"{'pilot ' if ctx.mode != 'full' else ''}{mode_label(rows)} examples, {effect}.")
    return "\n".join([
        f"# {eid} — Publication-ready findings", "",
        f"_Generated from records of run `{ctx.run_dir.name}` ({ctx.mode}); "
        f"{'pilot evidence — do not report as confirmatory' if ctx.mode != 'full' else 'full mode'}._", "",
        f"**Research question:** {exp.question}", "",
        f"**Evaluated population:** {exp.population}; {cov.get('records', 0)} records, {cov.get('completed', 0)} completed, "
        f"{cov.get('not_executed', 0)} not executed/blocked.", "",
        f"**Comparison:** {TREATMENT.get(base_id(eid), 'B7')} vs {CONTROLS.get(base_id(eid), ['n/a'])}", "",
        f"**Observed effect:** {effect}", "",
        f"**Exact denominator:** {lat['matched'] if lat else 0} matched pairs in {lat['groups'] if lat else 0} groups "
        f"({lat['unmatched'] if lat else 0} unmatched).", "",
        f"**Uncertainty:** {unc}", "",
        f"**Mechanism-specific evidence:** {json.dumps(mech) if mech else 'n/a'}", "",
        f"**Negative finding:** {negatives(rows, comps).splitlines()[0]}", "",
        f"**Permitted scientific claim:** {permitted}", "",
        "**Unsupported interpretation:** replay or fixture outcomes as live latency; pilot samples as confirmatory; "
        "a non-significant difference as equivalence; scheduler-active subsets as the population result.", ""])


def verification_md(eid, rows, audit) -> str:
    L = [f"# {eid} — Verification", "", f"Verification level: **{verification_level(rows)}**", "",
         f"Audit: {audit['passed']} passed, {audit['failed']} failed, {audit['warnings']} warnings.", "",
         "| Check | Result | Detail |", "|---|---|---|"]
    L += [f"| {c['check']} | {'PASS' if c['ok'] else ('WARN' if c.get('warning') else 'FAIL')} | {str(c.get('detail', ''))[:160]} |"
          for c in audit["checks"]]
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ files
def _flat_csv(rows: list[dict], path: Path) -> None:
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(FLAT) + ["completion_s", "evidence_ready_s", "committed_credits",
                                                        "speculative_calls", "activated"], extrasaction="ignore")
        w.writeheader()
        for r in rows:
            t, c, s = r.get("timing") or {}, r.get("cost") or {}, r.get("scheduling") or {}
            w.writerow({**{k: X._fmt(r.get(k)) for k in FLAT}, "completion_s": X._fmt(latency(r)),
                        "evidence_ready_s": X._fmt(t.get("evidence_ready_s")),
                        "committed_credits": X._fmt(c.get("committed_credits")),
                        "speculative_calls": X._fmt(c.get("speculative_calls")), "activated": s.get("activated")})


def _dict_csv(rows: list[dict], path: Path) -> None:
    cols: list[str] = []
    for r in rows:
        cols += [k for k in r if k not in cols]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols or ["empty"])
        w.writeheader()
        for r in rows:
            w.writerow({k: X._fmt(v) for k, v in r.items()})


def _jsonl(rows: list[dict], path: Path) -> None:
    path.write_text("".join(json.dumps(r, default=str) + "\n" for r in rows))


# ------------------------------------------------------------------ aggregate reports
RQ = [("RQ1", "Does PARSEC-VL help natural agent execution?", ["E01"]),
      ("RQ2", "Does it improve realistic conditional tool scheduling?", ["E02", "E08"]),
      ("RQ3", "Which scheduling components matter?", ["E03"]),
      ("RQ4", "How does it manage budget and deadline trade-offs?", ["E04", "E04b"]),
      ("RQ5", "How close are its scheduling results to independently verified limits?", ["E05", "E05b"])]


def aggregate(ctx, results: dict[str, dict], *, suite: str) -> dict[str, str]:
    """Run-level outputs in dependency order (2026-12-07 correction): statistics (primary endpoints)
    -> tables and reports -> strict audit of the final artifacts -> campaign disposition, which is
    stamped on the results files so a run with a failed audit never reads as verified."""
    run = ctx.run_dir
    paths = {}
    scale = "FULL" if ctx.mode == "full" else "SMALL"   # SMALL (smoke/minor) | FULL (FULL_PLANNED samples)
    try:   # frozen primary endpoints P1-P3 over this run's records (pilot-labelled outside full/test)
        from . import refined_reporting as R

        by_exp = {e: records(d) for e, d in _exp_dirs(run).items()}
        prim = R.primary(ctx, by_exp)
        (run / "statistics").mkdir(exist_ok=True)
        atomic_write_json(run / "statistics" / "PRIMARY_ENDPOINTS.json", X.jsonable(prim))
        paths["PRIMARY_ENDPOINTS.md"] = _write(run / "statistics" / "PRIMARY_ENDPOINTS.md", R.primary_md(prim))
    except Exception as exc:  # noqa: BLE001 - reported, never hides the other outputs
        paths["PRIMARY_ENDPOINTS.error"] = f"{type(exc).__name__}: {exc}"[:300]
    texts = {}
    if suite in ("main_paper", None):
        texts["MAIN_PAPER"] = main_results(ctx, results)
    if suite in ("supplementary", None):
        texts["SUPPLEMENTARY"] = supplementary_results(ctx, results)
    for kind, text in texts.items():
        paths[f"{kind}_RESULTS.md"] = _write(run / f"{kind}_RESULTS.md", text)
        paths[f"{kind}_{scale}_RESULTS.md"] = _write(run / f"{kind}_{scale}_RESULTS.md", text)
    paths["PAPER_RESULTS_INDEX.md"] = _write(run / "PAPER_RESULTS_INDEX.md", results_index(ctx))
    paths["REPRODUCIBILITY.md"] = _write(run / "REPRODUCIBILITY.md", reproducibility(ctx))
    _main_tables(ctx)
    from .audit import audit_run
    from .progress import audit_disposition

    audit = audit_run(run)
    atomic_write_json(run / "audits" / "run_audit.json", audit)
    paths["VERIFICATION.md"] = _write(run / "VERIFICATION.md", run_verification_md(audit))
    disposition = audit_disposition(audit)
    banner = (f"> **Campaign disposition: {disposition}** — strict audit {audit['passed']} pass / {audit['failed']} "
              f"fail / {audit['warnings']} warn (see VERIFICATION.md). "
              + ("Results of a run whose audit failed are not verified." if audit["failed"] else "") + "\n\n")
    for kind, text in texts.items():
        for name in (f"{kind}_RESULTS.md", f"{kind}_{scale}_RESULTS.md"):
            _write(run / name, banner + text)
    atomic_write_json(run / "run_summary.json", {"run_id": run.name, "mode": ctx.mode, "suite": suite,
                                                 "experiments": {e: r["summary"]["coverage"] for e, r in results.items()},
                                                 "audit": {k: audit[k] for k in ("passed", "failed", "warnings")},
                                                 "disposition": disposition})
    return paths


def _write(path: Path, text: str) -> str:
    path.write_text(text)
    return str(path)


def _exp_dirs(run: Path) -> dict[str, Path]:
    out = {}
    for d in sorted(run.glob("*/E*_*")):
        if (d / "raw_results.jsonl").is_file():
            out.setdefault(d.name.split("_")[0], d)
    return out


def main_results(ctx, results) -> str:
    dirs = _exp_dirs(ctx.run_dir)
    L = ["# Main-paper experimental results", "",
         f"Run `{ctx.run_dir.name}` — mode **{ctx.mode}**" + (" (PILOT: not confirmatory)" if ctx.mode != "full" else ""), "",
         "Every statement below is generated from records; blocked experiments are listed as blocked.", ""]
    for rq, question, exps in RQ:
        L += [f"## {rq}. {question}", ""]
        for e in exps:
            d = dirs.get(e)
            if d is None:
                L += [f"- {e}: not run in this invocation.", ""]
                continue
            s = read_json(d / "summary.json") or {}
            cov = s.get("coverage", {})
            L += [f"### {e} — {EXPERIMENTS[e].title}", "",
                  f"- Setup: {EXPERIMENTS[e].population}; execution modes {s.get('execution_modes')}.",
                  f"- Evidence: {cov.get('records', 0)} records, {cov.get('completed', 0)} completed, "
                  f"{cov.get('not_executed', 0)} blocked/not executed. Verification: {s.get('verification_level')}."]
            comps = (read_json(d / "confidence_intervals.json") or {}).get("comparisons", [])
            lat = [c for c in comps if c["measure"] in ("latency_s", "score") and c.get("mean_diff") is not None]
            for c in lat[:4]:
                ci = c.get("ci")
                L.append(f"- {c['treatment']} vs {c['control']} ({c['measure']}): mean diff {c['mean_diff']:.4g}, "
                         f"CI {['%.4g' % x for x in ci] if ci else 'n/a'}, W/T/L {c['wins']}/{c['ties']}/{c['losses']}, "
                         f"n={c['groups']} groups.")
            if not lat:
                L.append("- Principal comparison: not available from this invocation.")
            L += [f"- Tables: `{(d / 'tables').relative_to(ctx.run_dir)}`; figures: `{(d / 'figures').relative_to(ctx.run_dir)}`.",
                  f"- Negative findings / wording: see `{(d / 'PAPER_FINDINGS.md').relative_to(ctx.run_dir)}`.", ""]
    return "\n".join(L) + "\n"


def supplementary_results(ctx, results) -> str:
    dirs = _exp_dirs(ctx.run_dir)
    L = ["# Supplementary experimental results", "", f"Run `{ctx.run_dir.name}` — mode **{ctx.mode}**", "",
         "| Experiment | Records | Completed | Blocked | Verification | Report |", "|---|---:|---:|---:|---|---|"]
    for e, d in sorted(dirs.items()):
        s = read_json(d / "summary.json") or {}
        cov = s.get("coverage", {})
        L.append(f"| {e} {EXPERIMENTS[e].title} | {cov.get('records', 0)} | {cov.get('completed', 0)} | "
                 f"{cov.get('not_executed', 0) + cov.get('unsupported', 0)} | {s.get('verification_level')} | "
                 f"`{(d / 'REPORT.md').relative_to(ctx.run_dir)}` |")
    L += ["", "Statistical methods: paired grouped bootstrap (see each experiment's `confidence_intervals.json`).",
          "Mathematical evidence: E05 (retained, verified Phase-4 artifacts) and E05b (new exact references).",
          "Limitations: see each REPORT.md section H and docs/icaps2027/agentic_experiments/LIMITATIONS.md.", ""]
    return "\n".join(L) + "\n"


def _main_tables(ctx) -> None:
    dirs = _exp_dirs(ctx.run_dir)
    t = ctx.run_dir / "tables"
    mapping = {"E01": ("main_natural_performance", "E01_natural_performance"),
               "E02": ("main_conditional_scheduling", "E02_by_method"),
               "E03": ("main_ablation", "E03_by_method"), "E05": ("main_theory_summary", "E05_theory_summary"),
               "E05b": ("main_agent_grounded_reference", "E05b_agent_grounded_reference")}
    for e, (name, src) in mapping.items():
        d = dirs.get(e)
        if d is None or not (d / "tables" / f"{src}.json").is_file():
            continue
        rows = json.loads((d / "tables" / f"{src}.json").read_text())
        X.write_table(rows, t, name, caption=f"{EXPERIMENTS[e].title} ({ctx.mode}; generated from {d.name})")


def results_index(ctx) -> str:
    dirs = _exp_dirs(ctx.run_dir)
    rel = lambda p: str(p.relative_to(ctx.run_dir))  # noqa: E731
    entries = [("Main Table 1 (natural performance)", "E01", "tables/main_natural_performance.tex"),
               ("Main Table 2 (conditional scheduling)", "E02", "tables/main_conditional_scheduling.tex"),
               ("Main Table 3 (ablation A0-A5)", "E03", "tables/main_ablation.tex"),
               ("Main Figure 1 (budget trade-off)", "E04", None),
               ("Main Figure 2 (execution timeline)", "E08", None),
               ("Main theoretical summary (X7-X11)", "E05", "tables/main_theory_summary.tex"),
               ("Agent-grounded exact references", "E05b", "tables/main_agent_grounded_reference.tex")]
    L = ["# Paper results index", "", f"Run `{ctx.run_dir.name}` ({ctx.mode}).", ""]
    for title, e, table in entries:
        d = dirs.get(e)
        L += [f"## {title}", ""]
        if d is None:
            L += ["Not produced in this run.", ""]
            continue
        figs = sorted(p for p in (d / "figures").glob("*") if p.suffix in (".pdf", ".md"))
        L += [f"- Artifact: `{table}`" if table else f"- Figures: {', '.join('`' + rel(p) + '`' for p in figs) or 'none'}",
              f"- Raw evidence: `{rel(d / 'raw_results.jsonl')}`",
              f"- Statistical analysis: `{rel(d / 'paired_comparisons.csv')}`",
              f"- Interpretation: `{rel(d / 'PAPER_FINDINGS.md')}`", ""]
    L += ["## All experiment reports", ""] + [f"- {e}: `{rel(d / 'REPORT.md')}`" for e, d in sorted(dirs.items())]
    return "\n".join(L) + "\n"


def reproducibility(ctx) -> str:
    return "\n".join([
        "# Reproducibility", "", f"- Run: `{ctx.run_dir.name}`", f"- Mode: {ctx.mode}",
        f"- Configuration fingerprint: `{ctx.config['_fingerprint']}` (resolved in `resolved_config.yaml`)",
        "- Source identity: `source_identity.json` (agentic package, scheduler, configs, scripts, frozen research modules)",
        "- Sample identities: `sample_manifest.json` (frozen outcome-blind order, seed 654)",
        "- Environment (read-only probes): `environment.json`", "",
        "Resume an interrupted run with the same command plus `--resume --run-id " + ctx.run_dir.name + "`.",
        "Resume is refused if the configuration fingerprint, sample manifest or dataset revisions differ.", ""])


def run_verification_md(audit: dict) -> str:
    L = ["# Run verification (independent audit of records)", "",
         f"{audit['passed']} passed, {audit['failed']} failed, {audit['warnings']} warnings.", "",
         "| Experiment | Check | Result | Detail |", "|---|---|---|---|"]
    for e, a in audit["experiments"].items():
        for c in a["checks"]:
            L.append(f"| {e} | {c['check']} | {'PASS' if c['ok'] else ('WARN' if c.get('warning') else 'FAIL')} | "
                     f"{str(c.get('detail', ''))[:140]} |")
    for c in audit.get("run_checks", []):
        L.append(f"| run | {c['check']} | {'PASS' if c['ok'] else ('WARN' if c.get('warning') else 'FAIL')} | {str(c.get('detail', ''))[:140]} |")
    return "\n".join(L) + "\n"
