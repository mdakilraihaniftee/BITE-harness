"""Diagnostics added by the 2026-12-07 small-run correction pass (`prompts/fix_after_first_result.md`).

Every function here reads stored records, traces and population manifests. Nothing changes a
scheduling decision, a budget, a deadline, a population or an endpoint. The diagnostics are:

* ``outcome_semantics`` / ``failure_decomposition`` (§9). Five distinct success metrics, plus
  overlapping failure reasons. A low joint-success rate is attributed to answer accuracy only when
  the native scoring supports that reading.
* ``deadline_pressure`` (§12). Modeled versus realized deadline pressure per physical record.
  The realized class is retrospective only.
* ``starvation_reaccounting`` (§10). Recomputes the outcome attribution from the stored traces
  with the corrected causal rule. Ambiguous cases are recorded, not forced.
* ``divergence_summary`` (§11). Six-level B7 vs B6R comparison from the traces, with the first
  differing decision.
* ``accounting`` (§14). Provenance-based reconciliation of planned, executed, reused (within and
  across experiments), blocked and failed configurations against the progress counters.
* ``fidelity_reconciliation`` (§13). Reconciles the physical population eligible for fidelity,
  gives a per-tool duration decomposition, and adds an outcome-conditioned prospective diagnostic
  (realized world, frozen estimates). This diagnostic separates world sampling from duration
  error. It never fits anything to the test observations.
"""

from __future__ import annotations

import statistics as st
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .checkpoints import read_json, read_jsonl
from .registry import EXPERIMENTS
from .result_schema import BLOCKED_STATUSES, infrastructure_invalid

CONDITIONAL = ("E01F", "E02L", "E03L", "E04L", "E08L", "E13L")
NATURAL = ("E01", "E01P")


def _m(r: dict) -> str:
    return r["method"] if r.get("variant") in (None, "-") else f"{r['method']}/{r['variant']}"


def _rate(k: int, n: int) -> float | None:
    return round(k / n, 4) if n else None


def records(run: Path, eid: str) -> list[dict]:
    out = []
    for p in sorted(Path(run).glob(f"*/{EXPERIMENTS[eid].directory}/raw_results.jsonl")):
        out += [r for r in read_jsonl(p) if "_corrupt_line" not in r]
    return out


def _scientific(rows: list[dict]) -> list[dict]:
    return [r for r in rows if r.get("status") not in BLOCKED_STATUSES and not infrastructure_invalid(r)
            and r.get("budget_level") != "INFEASIBLE_CONTROL"]


# --------------------------------------------------------------------------- §9 joint success
def outcome_semantics(rows: list[dict]) -> list[dict]:
    """Five distinct success metrics per method, each with its own denominator.

    1. answer_correct: correct answer regardless of execution outcome (denominator: scored answers);
    2. evidence_complete: the required evidence of the realized outcome was acquired (attempted);
    3. correct_within_budget: correct and budget respected (attempted);
    4. correct_within_deadline: correct and the evidence deadline met (attempted);
    5. joint_success_answer: correct, evidence complete, budget respected and deadline met
       (attempted). This is the frozen P1 endpoint.

    It also reports the systems-level joint_success (evidence, budget, deadline; no answer),
    accuracy among evidence-complete runs, and a conformance check of the stored
    joint_success_answer against definition 5.
    """
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in _scientific(rows):
        groups[_m(r)].append(r)
    out = []
    for m, rs in sorted(groups.items()):
        n = len(rs)
        scored = [r for r in rs if r.get("correct") is not None]
        correct = [r for r in scored if r["correct"]]
        # Natural (agent-decided) runs have no declared evidence set, budget or evidence deadline: those
        # metrics are undefined for them (reported as None with the reason), never counted as failures.
        defined = [r for r in rs if r.get("evidence_complete") is not None]
        nd = len(defined)
        ev = [r for r in defined if r.get("evidence_complete")]
        # deadline_met is None when evidence never became ready: the deadline was not met.
        defn5 = [bool(r.get("correct")) and bool(r.get("evidence_complete")) and bool(r.get("budget_respected"))
                 and bool(r.get("deadline_met")) for r in defined]
        stored = [r.get("joint_success_answer") for r in defined]
        mismatch = sum(1 for d, s_ in zip(defn5, stored) if s_ is not None and bool(s_) != d)
        undefined = sum(1 for s_ in stored if s_ is None)
        ev_scored = [r for r in ev if r.get("correct") is not None]
        out.append({
            "method": m, "attempted": n, "scored_answers": len(scored), "execution_metrics_defined": nd,
            "answer_correct": _rate(len(correct), len(scored)),
            "evidence_complete": _rate(len(ev), nd),
            "correct_within_budget": _rate(sum(1 for r in defined if r.get("correct") and r.get("budget_respected")), nd),
            "correct_within_deadline": _rate(sum(1 for r in defined if r.get("correct") and r.get("deadline_met")), nd),
            "joint_success_answer_definition5": _rate(sum(defn5), nd),
            "systems_joint_success": _rate(sum(1 for r in rs if r.get("joint_success")), n),
            "accuracy_given_evidence_complete": _rate(sum(1 for r in ev_scored if r["correct"]), len(ev_scored)),
            "stored_endpoint_mismatches": mismatch, "stored_endpoint_undefined": undefined,
            "note": None if nd else "natural run: no declared evidence set, budget or evidence deadline; execution "
                                    "metrics and definition 5 are undefined (systems_joint_success = scored correctness)",
        })
    return out


FAILURE_REASONS = ("incorrect_answer", "missing_evidence", "budget_failure", "deadline_failure", "tool_failure",
                   "invalid_plan", "timeout", "starvation", "unscored_answer")


def _reasons(r: dict) -> list[str]:
    a = r.get("attribution") or {}
    out = []
    if r.get("correct") is False:
        out.append("incorrect_answer")
    if r.get("correct") is None and r.get("final_answer") is not None:
        out.append("unscored_answer")
    if r.get("evidence_complete") is False:
        out.append("missing_evidence")
    if r.get("budget_respected") is False:
        out.append("budget_failure")
    if r.get("deadline_met") is False:
        out.append("deadline_failure")
    if r.get("status") in ("TOOL_ERROR", "MISSING_DEPENDENCY") or a.get("failure_class") in ("TOOL_FAILURE",
                                                                                             "MISSING_ARTIFACT"):
        out.append("tool_failure")
    if r.get("status") == "INVALID_PLAN":
        out.append("invalid_plan")
    if r.get("status") == "TIMEOUT":
        out.append("timeout")
    if a.get("starvation"):
        out.append("starvation")
    return out


def failure_decomposition(rows: list[dict]) -> dict[str, Any]:
    """Overlapping failure reasons among runs that fail the joint answer endpoint, per method."""
    per: dict[str, dict] = {}
    for m, rs in sorted(_group(_scientific(rows)).items()):
        natural = all(r.get("evidence_complete") is None for r in rs)
        failing = [r for r in rs if not (r.get("correct") and (natural or (r.get("evidence_complete") and
                                                                         r.get("budget_respected") and
                                                                         r.get("deadline_met"))))]
        reasons = Counter()
        sole = Counter()
        for r in failing:
            rs_ = _reasons(r)
            reasons.update(rs_)
            sole[rs_[0] if len(rs_) == 1 else ("+".join(sorted(rs_)) if rs_ else "unexplained")] += 1
        per[m] = {"attempted": len(rs), "failing_joint_answer": len(failing),
                  "reasons_overlapping": {k: reasons.get(k, 0) for k in FAILURE_REASONS},
                  "reason_combinations": dict(sole.most_common())}
    return {"per_method": per, "note": "reasons overlap: one run can miss evidence and be incorrect; counts do not sum "
                                       "to the number of failing runs"}


def _group(rows: list[dict]) -> dict[str, list[dict]]:
    g: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        g[_m(r)].append(r)
    return g


def accuracy_interpretation(sem: list[dict]) -> str:
    """Whether a low joint answer rate is explained by answer accuracy (native scoring) or by execution."""
    lines = []
    for s in sem:
        if s["joint_success_answer_definition5"] is None:
            continue
        acc, ev, acc_ev = s["answer_correct"], s["evidence_complete"], s["accuracy_given_evidence_complete"]
        if acc is None:
            lines.append(f"{s['method']}: no scored answers; the joint rate cannot be read as accuracy")
            continue
        driver = ("answer accuracy (native scoring)" if (acc_ev is not None and acc_ev < 0.5 and (ev or 0) >= 0.75)
                  else "evidence acquisition and execution constraints" if (ev or 0) < 0.75 else "both")
        lines.append(f"{s['method']}: joint {s['joint_success_answer_definition5']}, accuracy {acc} (scored "
                     f"{s['scored_answers']}), evidence complete {ev}, accuracy given complete evidence {acc_ev} "
                     f"-> limiting factor: {driver}")
    return "\n".join(lines)


# --------------------------------------------------------------------------- §12 deadline pressure
def _population_rows(run: Path, eid: str) -> dict[str, dict]:
    pop = read_json(Path(run) / "main" / EXPERIMENTS[eid].directory / "population.json") or {}
    return {row.get("plan_id"): row for row in pop.get("rows") or [] if row.get("plan_id")}


def deadline_pressure(run: Path, eids=("E02L", "E03L", "E04L", "E01F", "E08L")) -> dict[str, Any]:
    out_rows, clock_issues, order_issues = [], [], set()
    for eid in eids:
        pop = _population_rows(run, eid)
        for r in _scientific(records(run, eid)):
            t = r.get("timing") or {}
            prow = pop.get(r.get("plan_id")) or {}
            d = prow.get("deadline") or {}
            lv = (d.get("levels") or {})
            ds = t.get("deadline_s") or (r.get("limits") or {}).get("deadline_s")
            ev = t.get("evidence_ready_s")
            t_opt = d.get("T_opt") or _f((t.get("references") or {}).get("T_opt"))
            t_wait = d.get("T_wait") or (t.get("references") or {}).get("T_wait")
            t_cl = d.get("T_clairvoyant")
            if lv:
                vals = [((lv.get(k) or {}).get("deadline_s")) for k in ("TIGHT", "MODERATE", "LOOSE")]
                if all(v is not None for v in vals) and not (vals[0] <= vals[1] <= vals[2]):
                    order_issues.add((eid, r.get("plan_id")))
            if ds is not None and t_opt is not None and t_wait is not None:
                modeled = ("MODEL_INFEASIBLE" if ds < t_opt - 1e-9 else
                           "MODEL_BINDING_SPECULATION_REQUIRED" if ds < t_wait - 1e-9 else
                           "MODEL_WAITING_SUFFICIENT")
            else:
                modeled = "UNKNOWN (no model reference)"
            ratio = (ev / ds) if (ev is not None and ds) else None
            realized = ("MISSED" if r.get("deadline_met") is False else
                        "UNDEFINED (no evidence-ready time)" if ratio is None else
                        "PHYSICALLY_BINDING (>= 90% of deadline)" if ratio >= 0.9 else
                        "MODERATE_SLACK (50-90%)" if ratio >= 0.5 else "TIMING_INSENSITIVE (< 50% of deadline)")
            comp = t.get("completion_s")
            coord = t.get("coordination_seconds") or 0.0
            obs = [x for v in (t.get("observation_times") or {}).values() for x in (v or [])]
            if comp is not None and ev is not None and abs(comp - (ev + coord)) > 1e-3:
                clock_issues.append({"experiment": eid, "rollout_key": r.get("rollout_key"),
                                     "issue": "completion_s != evidence_ready_s + coordination_seconds"})
            if ev is not None and obs and (min(obs) < -1e-6 or max(obs) > ev + 1e-3):
                clock_issues.append({"experiment": eid, "rollout_key": r.get("rollout_key"),
                                     "issue": "observation time outside [0, evidence_ready_s]"})
            out_rows.append({"experiment": eid, "plan_id": r.get("plan_id"), "method": _m(r),
                             "budget_level": r.get("budget_level"), "deadline_level": r.get("deadline_level"),
                             "T_opt_estimated_s": t_opt, "T_clairvoyant_s": t_cl, "T_wait_s": t_wait,
                             "speculation_opportunity_s": None if (t_opt is None or t_wait is None)
                             else round(t_wait - t_opt, 6),
                             "deadline_s": ds, "evidence_ready_s": ev,
                             "slack_s": None if ev is None or ds is None else round(ds - ev, 6),
                             "evidence_over_deadline": None if ratio is None else round(ratio, 4),
                             "modeled_class": modeled, "population_classification":
                             (lv.get(r.get("deadline_level")) or {}).get("classification"),
                             "realized_diagnostic": realized, "deadline_met": r.get("deadline_met")})
    summ = defaultdict(Counter)
    for x in out_rows:
        summ[(x["experiment"], x["method"])][(x["modeled_class"], x["realized_diagnostic"])] += 1
    ratios = [x["evidence_over_deadline"] for x in out_rows if x["evidence_over_deadline"] is not None]
    plans_unordered = sorted({p for _, p in order_issues})
    return {"rows": out_rows,
            "deadline_level_order": {"plans_with_TIGHT_above_MODERATE_or_LOOSE": len(plans_unordered),
                                     "plans": plans_unordered,
                                     "explanation": "TIGHT = multiplier x T_opt while MODERATE interpolates between "
                                                    "T_opt and T_wait; when T_wait - T_opt is small the TIGHT level "
                                                    "exceeds MODERATE. The frozen levels are reported as configured and "
                                                    "are not recalibrated."},
            "summary": {f"{e}|{m}": {f"{a} / {b}": n for (a, b), n in c.items()} for (e, m), c in sorted(summ.items())},
            "evidence_over_deadline_range": [min(ratios), max(ratios)] if ratios else None,
            "clock_compatibility": {"issues": clock_issues, "checked": len(out_rows),
                                    "definition": "deadline_s and evidence_ready_s are seconds from the rollout start "
                                                  "(the same monotonic origin); completion = evidence_ready + "
                                                  "coordination"},
            "deadline_levels_not_ordered": sorted(order_issues),
            "note": "the realized class is retrospective only; deadlines are frozen and are not recalibrated, and the "
                    "confirmatory population is not changed on this basis"}


def _f(x):
    try:
        from fractions import Fraction

        return float(Fraction(str(x)))
    except (TypeError, ValueError, ZeroDivisionError):
        return None


# --------------------------------------------------------------------------- populations (for traces)
def investigation_index(ctx, eids=("E02L", "E03L", "E04L", "E08L", "E13L")) -> dict[str, Any]:
    """plan_id -> Investigation for the declared physical populations that have records in the run
    (identical populations are built once: building a population computes exact references)."""
    import json as _json

    from .suite import agent_plan_population, live_population

    idx, built = {}, {}
    for eid in eids:
        if not records(ctx.run_dir, eid):
            continue
        key = _json.dumps({"e08l": eid == "E08L", **ctx.samples(eid)}, sort_keys=True, default=str)
        try:
            if key not in built:
                built[key] = live_population(ctx, eid)
            for inv in built[key]:
                idx.setdefault(inv.plan_id, inv)
        except Exception:  # noqa: BLE001 - an experiment absent from the configuration
            continue
    if records(ctx.run_dir, "E01F"):
        try:
            agent, _, _ = agent_plan_population(ctx)
            for inv in agent or []:
                idx.setdefault(inv.plan_id, inv)
        except Exception:  # noqa: BLE001
            pass
    return idx


# --------------------------------------------------------------------------- §10 starvation
def starvation_reaccounting(run: Path, invs: dict[str, Any], eids=CONDITIONAL) -> dict[str, Any]:
    from .mechanism import outcome_attribution

    changes, counts_before, counts_after, missing = [], Counter(), Counter(), Counter()
    corrected: dict[str, dict] = {}
    for eid in eids:
        for r in records(run, eid):
            if r.get("status") in BLOCKED_STATUSES or not r.get("attribution"):
                continue
            inv = invs.get(r.get("plan_id"))
            src = r.get("trace_path")
            trace = read_json(Path(run) / src) if src else None
            if inv is None or trace is None:
                missing["no_population_entry" if inv is None else "no_trace"] += 1
                continue
            new = outcome_attribution(inv, r, trace.get("timeline"), trace.get("decisions"))
            old = r["attribution"]
            counts_before[old.get("failure_class")] += 1
            counts_after[new.get("failure_class")] += 1
            corrected[r["rollout_key"] + "|" + eid] = new
            if old.get("failure_class") != new.get("failure_class") or bool(old.get("starvation")) != bool(new["starvation"]):
                changes.append({"experiment": eid, "rollout_key": r.get("rollout_key"), "method": _m(r),
                                "before": old.get("failure_class"), "after": new.get("failure_class"),
                                "subclass": new.get("failure_subclass"), "counterfactual": new.get("budget_refusal")})
    return {"before": dict(counts_before), "after": dict(counts_after), "changes": changes,
            "not_recomputed": dict(missing), "corrected": corrected}


# --------------------------------------------------------------------------- §11 divergence
def divergence_summary(run: Path, eids=("E02L", "E03L", "E04L", "E01F", "E08L"), control="B6R") -> dict[str, Any]:
    from .mechanism import divergence_detail
    from .statistics import pair_key

    out = {}
    for eid in eids:
        rows = [r for r in _scientific(records(run, eid)) if r.get("variant") in (None, "-", "A0")]
        # A0 (the complete method) is B7 itself in the ablation experiments
        b7 = {pair_key(r): r for r in rows if r["method"] == "B7"}
        ct = {pair_key(r): r for r in rows if r["method"] == control}
        levels, comps, n, first = Counter(), Counter(), 0, []
        for k in sorted(set(b7) & set(ct), key=str):
            a, b = b7[k], ct[k]
            ta = read_json(Path(run) / a["trace_path"]) if a.get("trace_path") else None
            tb = read_json(Path(run) / b["trace_path"]) if b.get("trace_path") else None
            if ta is None or tb is None:
                continue
            d = divergence_detail(ta, tb, a, b)
            n += 1
            for lv, v in (d.get("levels") or {}).items():
                levels[lv] += bool(v)
            fd = d.get("first_different_decision")
            if fd:
                for c in fd.get("b7_components") or [fd.get("note") or "unlabelled"]:
                    comps[c] += 1
                if len(first) < 12:
                    first.append({"plan_id": a.get("plan_id"), **fd})
        out[eid] = {"matched_with_traces": n, "levels_true": dict(levels), "first_difference_component": dict(comps),
                    "examples": first}
    return {"control": control, "per_experiment": out,
            "note": "levels and component labels show which rule acted; they are not evidence of a benefit"}


# --------------------------------------------------------------------------- §14 accounting
def accounting(run: Path) -> dict[str, Any]:
    run = Path(run)
    planned = list(read_jsonl(run / "planned_rollouts.jsonl")) if (run / "planned_rollouts.jsonl").is_file() else []
    progress = read_json(run / "campaign_progress.json") or {}
    per, totals = {}, Counter()
    fps_all, tool_req, model_req, answer_calls = set(), 0, 0, 0
    for d in sorted(run.glob("*/E*_*")):
        p = d / "raw_results.jsonl"
        if not p.is_file():
            continue
        eid = d.name.split("_")[0]
        rows = [r for r in read_jsonl(p) if "_corrupt_line" not in r]
        c = Counter()
        for r in rows:
            c["records"] += 1
            fps_all.add(r.get("rollout_fingerprint"))
            ru = r.get("reused_from")
            if r.get("status") in BLOCKED_STATUSES:
                c["blocked_or_not_applicable"] += 1
                c[f"status:{r['status']}"] += 1
                continue
            if ru:
                c["reused_cross_experiment" if ru.get("experiment") != eid else "reused_within_experiment"] += 1
                if (ru.get("run_id") or run.name) != r.get("run_id"):
                    c["reused_from_other_run"] += 1
                continue
            c["executed_new"] += 1
            if infrastructure_invalid(r):
                c["infrastructure_invalid"] += 1
            elif r.get("status") not in ("COMPLETED", "COMPLETED_INCORRECT"):
                c["attempted_failed_or_partial"] += 1
            cost = r.get("cost") or {}
            tool_req += int(cost.get("calls", cost.get("tool_calls")) or 0)
            model_req += int(cost.get("model_requests") or 0)
            answer_calls += 1 if r.get("answer_generation") else 0
        per[eid] = dict(c)
        totals.update(c)
    reused = totals["reused_cross_experiment"] + totals["reused_within_experiment"]
    identity = {"records": totals["records"], "executed_new": totals["executed_new"], "reused": reused,
                "blocked_or_not_applicable": totals["blocked_or_not_applicable"],
                "holds": totals["records"] == totals["executed_new"] + reused + totals["blocked_or_not_applicable"]}
    mon = progress.get("totals") or {}
    return {"per_experiment": per, "totals": dict(totals), "identity": identity,
            "planned_rollouts": len(planned), "distinct_rollout_fingerprints": len(fps_all - {None}),
            "tool_requests_executed": tool_req,
            "model_requests": {"natural_agent_requests": model_req, "final_answer_calls": answer_calls,
                               "note": "natural requests are counted where the record exposes them; B1 usage is "
                                       "unavailable in the original records (recovered in reanalysis)"},
            "monitor": {k: mon.get(k) for k in ("planned", "completed", "new", "reused", "blocked", "skipped_done",
                                                 "success", "failure")},
            "monitor_discrepancy": {"new_minus_provenance_new": (mon.get("new") or 0) - totals["executed_new"],
                                    "provenance_reused_minus_monitor_reused": reused - (mon.get("reused") or 0)},
            "accounting_rule": "provenance-based: a record with reused_from is a reuse (cross-experiment when "
                               "reused_from.experiment differs); a record without it whose status is not blocked was "
                               "executed in this run; records = executed + reused + blocked/not-applicable. The monitor "
                               "of the original run counted cross-experiment reuse performed by replica workers as new "
                               "(fixed: replicas._merge counts merged_reused)."}


# --------------------------------------------------------------------------- §13 fidelity
def fidelity_reconciliation(ctx, run: Path, invs: dict[str, Any], *, draws: int = 20) -> dict[str, Any]:
    from .fidelity import measured_durations
    from .replay import actual_durations
    from .replay import run as replay_run
    from .suite import method_config, settings_for

    run = Path(run)
    eligible, excl = [], Counter()
    for eid in ("E02L", "E04L"):
        for r in records(run, eid):
            if r.get("execution_mode") != "FIXED_PLAN_LIVE":
                excl[f"{eid}:not_fixed_plan_live"] += 1
            elif r.get("status") in BLOCKED_STATUSES:
                excl[f"{eid}:not_attempted:{r['status']}"] += 1
            elif r.get("reused_from"):
                excl[f"{eid}:duplicate_reuse_of:{r['reused_from'].get('experiment')}"] += 1
            elif not r.get("trace_path"):
                excl[f"{eid}:no_trace"] += 1
            else:
                eligible.append((eid, r))
    pairs_file = run / "main" / EXPERIMENTS["E02F"].directory / "fidelity_pairs.jsonl"
    stored = list(read_jsonl(pairs_file)) if pairs_file.is_file() else []
    tool_ratio: dict[str, list] = defaultdict(list)
    cond_ape, pros_ape, retro_ape, n_cond = [], [], [], 0
    stored_by = {(p.get("plan_id"), p.get("method"), (p.get("config") or [None] * 4)[1]): p for p in stored}
    for eid, r in eligible:
        inv = invs.get(r.get("plan_id"))
        trace = read_json(run / r["trace_path"]) or {}
        if inv is None:
            continue
        by = inv.by_id()
        for e in trace.get("timeline") or []:
            a = by.get(e.get("action"))
            if a is None or e.get("finish") is None or e.get("failed"):
                continue
            tool_ratio[a.tool].append((float(e["finish"]) - float(e["start"])) / max(a.estimate, 1e-9))
        phys = (r.get("timing") or {}).get("evidence_ready_s")
        widx = next((i for i, w in enumerate(inv.worlds) if w.name == r.get("realized_world")), None)
        if phys is None or phys <= 0 or widx is None:
            continue
        _, _, cfg = method_config(r["variant"] if r.get("variant") not in (None, "-") else r["method"])
        settings, _ = settings_for(ctx, inv, budget_level=r.get("budget_level"), deadline_level=r.get("deadline_level"))
        lat = sorted(x for x in (replay_run(inv, cfg, settings, world=widx, durations=actual_durations(inv, 1000 + s))
                                 ["timing"]["evidence_ready_s"] for s in range(draws)) if x is not None)
        if lat:
            n_cond += 1
            cond_ape.append(abs(lat[len(lat) // 2] - phys) / phys)
        sp = stored_by.get((r.get("plan_id"), _m(r).split("/")[-1], r.get("budget_level")))
        if sp:
            pm = ((sp.get("replay") or {}).get("prospective") or {}).get("median_s")
            rr = ((sp.get("replay") or {}).get("retrospective") or {}).get("evidence_ready_s")
            if pm is not None:
                pros_ape.append(abs(pm - phys) / phys)
            if rr is not None:
                retro_ape.append(abs(rr - phys) / phys)
        _ = measured_durations   # retrospective durations are the stored E02F replay (unchanged)
    md = lambda v: round(st.median(v), 4) if v else None  # noqa: E731
    return {
        "eligible_physical_records": len(eligible), "stored_pairs": len(stored),
        "pairs_reconcile": len(eligible) == len(stored), "exclusions": dict(excl),
        "per_tool_measured_over_estimate": {t: {"n": len(v), "median": md(v),
                                                "p10": round(sorted(v)[len(v) // 10], 4) if v else None,
                                                "p90": round(sorted(v)[min(len(v) - 1, 9 * len(v) // 10)], 4) if v else None}
                                            for t, v in sorted(tool_ratio.items())},
        "mdape_decomposition": {
            "prospective (declared world distribution + estimated durations)": md(pros_ape),
            "outcome_conditioned (realized world + estimated durations; diagnostic)": md(cond_ape),
            "retrospective (realized world + measured durations; diagnostic)": md(retro_ape),
            "n_outcome_conditioned": n_cond},
        "interpretation": "the gap between prospective and outcome-conditioned error is due to world sampling; the gap "
                          "between outcome-conditioned and retrospective error is due to the duration model (estimates "
                          "vs measured service times). Nothing is fitted to these observations.",
    }
