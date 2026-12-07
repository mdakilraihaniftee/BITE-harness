"""Mechanism logging and attribution for conditional executions (refinement §55-58).

* ``outcome_attribution`` — per record, from the declared plan, the observed outcome and the
  execution trace: required vs. not-required paid credits in the realized outcome, the failure
  disposition (STARVATION vs INITIALLY_INFEASIBLE vs tool failure / timeout / invalid plan /
  missing artifact / other blocking), and the reason-code histogram of the decision trace.
* ``dispatch_signature`` — the launch sequence used to compare methods on matched configurations.
* ``divergence`` — B7 against a control on one matched configuration: adapter invocation,
  deduction generation, decision change, physical dispatch change, outcome difference and the
  first observed divergence.

A reason code supports interpretation of a mechanism; it does not by itself prove that an action
caused a performance difference (the controlled ablations and the factorial do that).
"""

from __future__ import annotations

from collections import Counter
from typing import Any

FAILURE_CLASSES = ("STARVATION", "STARVATION_AMBIGUOUS", "INITIALLY_INFEASIBLE", "TOOL_FAILURE", "INVALID_PLAN",
                   "TIMEOUT", "MISSING_ARTIFACT", "OTHER_BLOCKING", "NONE")

STARVATION_DEFINITION = (
    "a required action of the realized outcome was refused by the hard budget cap although the realized mandatory "
    "charge fits the cap (initially feasible), AND the refused required work would have been affordable without the "
    "credits spent on actions not required in that outcome (counterfactual: mandatory + failed-attempt credits <= "
    "cap). If removing the failed attempts would equally have sufficed, the case is STARVATION_AMBIGUOUS. If the "
    "failed attempts alone exhaust the cap, or no unnecessary credit was spent, the refusal is TOOL_FAILURE "
    "(retry exhaustion).")


def budget_refusal_class(*, mandatory: int, failed: int, unnecessary: int, cap: int) -> dict[str, Any]:
    """Causal accounting of a refusal of required work by the hard cap (initially feasible budget).

    2026-12-07 correction: ``unnecessary > 0`` was treated as sufficient for STARVATION. It is
    only necessary; the refusal is attributed to unnecessary expenditure only when the required
    work would have fitted without it. The rule never changes a scheduling decision.
    """
    without_unnecessary = mandatory + failed <= cap        # remove the unnecessary credits only
    without_failed = mandatory + unnecessary <= cap         # remove the failed-attempt credits only
    if unnecessary <= 0:
        cls, sub = "TOOL_FAILURE", "retry_exhaustion"
    elif without_unnecessary and (failed == 0 or not without_failed):
        cls, sub = "STARVATION", "unnecessary_expenditure"
    elif without_unnecessary and without_failed:
        cls, sub = "STARVATION_AMBIGUOUS", "either_unnecessary_or_failed_attempts_sufficient"
    else:
        cls, sub = "TOOL_FAILURE", "retry_exhaustion_despite_unnecessary_expenditure"
    return {"failure_class": cls, "failure_subclass": sub,
            "counterfactual": {"mandatory_realized": mandatory, "failed_attempt_credits": failed,
                               "unnecessary_credits": unnecessary, "cap": cap,
                               "affordable_without_unnecessary": without_unnecessary,
                               "affordable_without_failed_attempts": without_failed}}


def _world(inv, rec: dict):
    name = rec.get("realized_world")
    if name is None and rec.get("measured_outcomes"):
        obs = rec["measured_outcomes"]
        hits = [w for w in inv.worlds if all(w.outcomes.get(p) == v for p, v in obs.items())]
        return hits[0] if len(hits) == 1 else None
    return next((w for w in inv.worlds if w.name == name), None)


def outcome_attribution(inv, rec: dict, timeline: list | None, decisions: list | None) -> dict[str, Any]:
    by = inv.by_id()
    world = _world(inv, rec)
    cap = (rec.get("cost") or {}).get("budget_cap")
    launched = [e for e in (timeline or [])]
    paid = sum(int(e.get("charge") or 0) for e in launched)
    out: dict[str, Any] = {"realized_outcome_known": world is not None,
                           "attribution_basis": "declared plan model (required set of the observed outcome)"
                           if inv.category != "agent_generated" or world is not None else "unavailable"}
    blocked = Counter()
    codes = Counter()
    for d in decisions or []:
        for c in d.get("reason_codes") or []:
            codes[c] += 1
        for a in d.get("required_blocked_by_budget") or []:
            blocked[a] += 1
    out["reason_code_counts"] = dict(sorted(codes.items()))
    if world is not None:
        req = inv.required(world)
        req_credits = sum(int(e.get("charge") or 0) for e in launched if e["action"] in req and not e.get("failed"))
        failed_credits = sum(int(e.get("charge") or 0) for e in launched if e.get("failed"))
        out.update(required_actions=sorted(req), mandatory_realized=sum(by[a].charge for a in req),
                   paid_credits=paid, required_credits_paid=req_credits,
                   unnecessary_credits=sum(int(e.get("charge") or 0) for e in launched
                                           if e["action"] not in req and not e.get("failed")),
                   failed_attempt_credits=failed_credits,
                   unnecessary_actions=sorted({e["action"] for e in launched if e["action"] not in req}))
    status = rec.get("status")
    if rec.get("evidence_complete"):
        cls = "NONE"
    elif status == "INVALID_PLAN":
        cls = "INVALID_PLAN"
    elif status == "TIMEOUT":
        cls = "TIMEOUT"
    elif status in ("TOOL_ERROR", "MISSING_DEPENDENCY"):
        cls = "MISSING_ARTIFACT" if "produced no value" in str(rec.get("failure_reason") or "") else "TOOL_FAILURE"
    elif world is not None and cap is not None and out["mandatory_realized"] > cap:
        cls = "INITIALLY_INFEASIBLE"
    elif world is not None and cap is not None and blocked and any(a in inv.required(world) for a in blocked):
        acc = budget_refusal_class(mandatory=out["mandatory_realized"], failed=out.get("failed_attempt_credits", 0),
                                   unnecessary=out.get("unnecessary_credits", 0), cap=int(cap))
        cls = acc["failure_class"]
        out["failure_subclass"] = acc["failure_subclass"]
        out["budget_refusal"] = acc["counterfactual"]
    elif world is None and blocked:
        cls = "OTHER_BLOCKING"
        out["failure_subclass"] = "budget_refusal_with_unknown_realized_outcome (ambiguous, not classified)"
    else:
        cls = "OTHER_BLOCKING"
    out["failure_class"] = cls
    out["starvation"] = cls == "STARVATION"
    out["starvation_ambiguous"] = cls == "STARVATION_AMBIGUOUS"
    out["budget_refused_actions"] = sorted(blocked)
    out["starved_actions"] = sorted(blocked) if cls in ("STARVATION", "STARVATION_AMBIGUOUS") else []
    out["starvation_definition"] = STARVATION_DEFINITION
    return out


def dispatch_signature(decisions: list | None) -> list[list[str]]:
    """Per decision epoch, the dispatched actions (launch order) — the comparable dispatch record."""
    return [list(d.get("dispatched") or []) for d in decisions or []]


def divergence(b7: dict, ctrl: dict) -> dict[str, Any]:
    """B7 vs one control on the same matched configuration (records with ``dispatch`` fields)."""
    sa, sb = b7.get("dispatch") or {}, ctrl.get("dispatch") or {}
    seq_a, seq_b = sa.get("sequence") or [], sb.get("sequence") or []
    flat_a = [x for ep in seq_a for x in ep]
    flat_b = [x for ep in seq_b for x in ep]
    first = None
    for i, (x, y) in enumerate(zip(flat_a, flat_b)):
        if x != y:
            first = {"position": i, "b7": x, "control": y}
            break
    if first is None and len(flat_a) != len(flat_b):
        i = min(len(flat_a), len(flat_b))
        first = {"position": i, "b7": flat_a[i] if i < len(flat_a) else None,
                 "control": flat_b[i] if i < len(flat_b) else None}
    mech = (b7.get("scheduling") or {}).get("mechanism") or {}
    ja, jb = b7.get("joint_success"), ctrl.get("joint_success")
    la = (b7.get("timing") or {}).get("evidence_ready_s")
    lb = (ctrl.get("timing") or {}).get("evidence_ready_s")
    return {"adapter_invoked": bool(mech.get("adapter_invoked")),
            "deduction_generated": bool(mech.get("necessary_acquisition_deduction") or mech.get("latest_start_deduction")
                                        or mech.get("infeasibility_deduction")),
            "decision_changed": bool(mech.get("dispatch_decision_changed")),
            "launch_order_differs": flat_a != flat_b,
            "physical_dispatch_changed": set(flat_a) != set(flat_b),
            "outcome_differs": ja != jb or (la is not None and lb is not None and abs(la - lb) > 1e-6),
            # physical latency always differs by noise: success-only and >5% latency differences separately
            "success_differs": ja != jb,
            "latency_differs_5pct": (la is not None and lb is not None and abs(la - lb) > 0.05 * max(la, lb)),
            "first_divergence": first}


# ---------------------------------------------------------------- component attribution (2026-12-07)
REASON_COMPONENT = {
    "FORCED_EARLY_ACQUISITION": "forced_early_acquisition",
    "LATEST_START": "latest_start_reasoning",
    "INFEASIBILITY_DETECTED": "structural_infeasibility_detection",
    "RESERVATION_BLOCK": "future_budget_reservation",
    "GREEDY_SPECULATION": "generic_greedy_speculation",
    "EAGER_SPECULATION": "generic_eager_speculation",
    "READY_ACTION": "ordinary_ready_action_execution",
    "SPECULATION_NOT_PROFITABLE": "generic_greedy_speculation",
    "HARD_BUDGET_BLOCK": "hard_budget_cap",
    "RESOURCE_BLOCK": "resource_capacity",
    "SERIAL_BLOCK": "serial_execution",
    "FALLBACK": "fallback",
}


def _epoch_view(d: dict) -> dict[str, Any]:
    ded = d.get("deductions") or {}
    return {"dispatched": list(d.get("dispatched") or []), "priority_order": list(d.get("priority_order") or []),
            "forced": sorted(ded.get("forced") or d.get("forced_acquisitions") or []),
            "infeasible": bool(d.get("infeasible")),
            "latest_start": {k: round(float(v), 3) for k, v in (ded.get("latest_start") or {}).items()},
            "reservation": d.get("required_future_reservation"),
            "codes": {x.get("action"): x.get("code") for x in d.get("selected") or []},
            "rejected": {x.get("action"): x.get("code") for x in d.get("rejected_codes") or []}}


def divergence_detail(b7_trace: dict, ctrl_trace: dict, b7: dict, ctrl: dict) -> dict[str, Any]:
    """Six-level comparison of B7 with a control on one matched configuration, from the stored traces,
    with the first genuinely different dispatch decision and the component that B7's own decision
    record names for it. A component label documents *which rule acted*; it is not evidence that the
    component improved performance (only the factorial and ablations estimate that)."""
    da, db = b7_trace.get("decisions") or [], ctrl_trace.get("decisions") or []
    ta, tb = b7_trace.get("timeline") or [], ctrl_trace.get("timeline") or []
    va, vb = [_epoch_view(d) for d in da], [_epoch_view(d) for d in db]
    levels = {
        "internal_deductions_differ": any(x["forced"] != y["forced"] or x["infeasible"] != y["infeasible"] or
                                          (x["latest_start"] and y["latest_start"] and x["latest_start"] != y["latest_start"])
                                          for x, y in zip(va, vb)) or (any(x["forced"] or x["infeasible"] for x in va)
                                                                        != any(y["forced"] or y["infeasible"] for y in vb)),
        "priority_values_differ": any(x["priority_order"] != y["priority_order"] for x, y in zip(va, vb)),
        "planned_launch_order_differs": [x for v in va for x in v["dispatched"]] != [x for v in vb for x in v["dispatched"]],
        "action_sets_differ": {e["action"] for e in ta} != {e["action"] for e in tb},
        "physical_launch_times_differ_100ms": _launch_times_differ(ta, tb, 0.1),
        "outcomes_differ": (b7.get("joint_success_answer", b7.get("joint_success")) !=
                            ctrl.get("joint_success_answer", ctrl.get("joint_success"))),
    }
    first = None
    for i, (x, y) in enumerate(zip(va, vb)):
        if x["dispatched"] != y["dispatched"]:
            extra = [a for a in x["dispatched"] if a not in y["dispatched"]]
            missing = [a for a in y["dispatched"] if a not in x["dispatched"]]
            comp_b7 = sorted({REASON_COMPONENT.get(x["codes"].get(a), x["codes"].get(a) or "unknown") for a in extra})
            comp_ctrl = sorted({REASON_COMPONENT.get(x["rejected"].get(a) or "", "not_selected_by_B7") for a in missing})
            if not comp_b7 and not comp_ctrl:
                comp_b7 = ["information_priority" if x["priority_order"] != y["priority_order"] else "unknown"]
            first = {"epoch": i, "b7_dispatched": x["dispatched"], "control_dispatched": y["dispatched"],
                     "b7_only": extra, "control_only": missing, "b7_components": comp_b7,
                     "b7_reasons_for_control_only_actions": comp_ctrl,
                     "priority_differs_at_epoch": x["priority_order"] != y["priority_order"]}
            break
    if first is None and len(va) != len(vb):
        first = {"epoch": min(len(va), len(vb)), "note": "same dispatches while both traces lasted; different epoch count"}
    return {"levels": levels, "first_different_decision": first,
            "note": "component labels name the rule recorded in B7's decision; they are not causal effect estimates"}


def _launch_times_differ(ta: list, tb: list, tol: float) -> bool:
    sa = {e["action"]: e["start"] for e in ta if e.get("attempt", 1) == 1}
    sb = {e["action"]: e["start"] for e in tb if e.get("attempt", 1) == 1}
    if set(sa) != set(sb):
        return True
    return any(abs(float(sa[a]) - float(sb[a])) > tol for a in sa)
