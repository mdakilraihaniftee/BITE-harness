"""E06: behaviour, applicability and mechanism activation across every population of a run.

2026-12-07 correction. E06 used to read only E01 (natural) and E02 (replay) records, and it ran
before E01P had executed. It now covers natural agents (E01), live plan-enabled agents (E01P),
frozen agent-generated plans (E01F), the physical controlled experiments (E02L, E03L, E04L, E08L,
E13L) and the replay populations (E02, E03, E04, E08). Execution modes are never pooled: every
row is one (experiment, execution mode, method/variant).

Denominators are explicit. Activation is reported among all attempted examples, among examples
that declared a plan, and among mathematically supported plans. Adapter invocation is reported
but is not evidence of a practical methodological contribution: only the matched comparisons
and the factorial estimate effects.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from statistics import median
from typing import Any

from .checkpoints import read_jsonl
from .registry import EXPERIMENTS
from .result_schema import BLOCKED_STATUSES, infrastructure_invalid

SUPPORTED = ("EXACT_MODEL_SUPPORTED", "FINITE_CAPACITY_NECESSARY_BOUNDS_SUPPORTED", "APPROXIMATE_MODEL_ONLY")
NATURAL = ("E01", "E01P", "E09", "E10")


def _m(r: dict) -> str:
    return r["method"] if r.get("variant") in (None, "-") else f"{r['method']}/{r['variant']}"


def _rate(k: int, n: int) -> float | None:
    return round(k / n, 4) if n else None


def _records(source: Path, eid: str) -> list[dict]:
    d = EXPERIMENTS[eid].directory
    rows = []
    for path in sorted(Path(source).glob(f"*/{d}/raw_results.jsonl")):
        rows += [r for r in read_jsonl(path) if "_corrupt_line" not in r]
    return rows


def _row(eid: str, mode: str, method: str, rs: list[dict]) -> dict[str, Any]:
    natural = eid in NATURAL
    n = len(rs)
    sched = [r.get("scheduling") or {} for r in rs]
    mech = [s.get("mechanism") or {} for s in sched]
    attr = [r.get("attribution") or {} for r in rs]
    cost = [r.get("cost") or {} for r in rs]
    if natural:
        declared = [r for r, s in zip(rs, sched) if (s.get("declared_plans") or 0) > 0]
        valid = [r for r in declared if (r.get("scheduling") or {}).get("phase4_events")]
        supported = valid
        adapter = [r for r in rs if (r.get("scheduling") or {}).get("phase4_events")]
    else:
        declared = rs                      # fixed plans: the plan is given (frozen agent plan or controlled)
        valid = [r for r in rs if r.get("applicability") not in (None, "INVALID_PLAN")]
        supported = [r for r in rs if r.get("applicability") in SUPPORTED]
        adapter = [r for r, m in zip(rs, mech) if m.get("adapter_invoked")]
    ded = [r for r, m in zip(rs, mech) if m.get("necessary_acquisition_deduction") or m.get("latest_start_deduction")
           or m.get("infeasibility_deduction")]
    meaningful = [r for r, m in zip(rs, mech) if m.get("dispatch_decision_changed") or m.get("forced_acquisition_dispatched")
                  or m.get("budget_reservation_changed")]
    reservation = [r for r, a, m, s in zip(rs, attr, mech, sched) if (a.get("reason_code_counts") or {}).get("RESERVATION_BLOCK")
                   or m.get("budget_reservation_changed") or (s.get("reservation_blocked") or 0) > 0]
    starved = [r for r, a in zip(rs, attr) if a.get("starvation")]
    capacity = [r for r, m in zip(rs, mech) if m.get("conditioned_separation_strengthened")]
    spec = [c for c in cost if (c.get("speculative_calls") or 0) > 0]
    spec_calls = sum(c.get("speculative_calls") or 0 for c in cost)
    adopted = sum(c.get("adopted_speculative") or 0 for c in cost)
    fallback = [r for r, m in zip(rs, mech) if m.get("fallback_invoked") or (r.get("fallback") or {}).get("active")]
    overhead = [(r.get("timing") or {}).get("scheduler_seconds", (r.get("scheduling") or {}).get("adapter_seconds"))
                for r in rs]
    overhead = [x for x in overhead if x is not None]
    tool_calls = [c.get("calls", c.get("tool_calls")) for c in cost]
    model_req = [c.get("model_requests") for c in cost]
    answers = sum(1 for r in rs if r.get("answer_generation"))
    return {
        "experiment": eid, "execution_mode": mode, "method": method, "attempted": n,
        "declared_plans": len(declared) if natural else f"{n} (plan given)",
        "plan_declaration_rate": _rate(len(declared), n) if natural else None,
        "valid_plan_rate": _rate(len(valid), len(declared)),
        "mathematical_applicability_rate": _rate(len(supported), len(declared)),
        "adapter_invocation_rate_all": _rate(len(adapter), n),
        "adapter_invocation_rate_declared": _rate(len(adapter), len(declared)),
        "deduction_generation_rate_all": _rate(len(ded), n),
        "deduction_generation_rate_supported": _rate(len([r for r in ded if r in supported]), len(supported)),
        "meaningful_intervention_rate_all": _rate(len(meaningful), n),
        "meaningful_intervention_rate_declared": _rate(len(meaningful), len(declared)),
        "meaningful_intervention_rate_supported": _rate(len([r for r in meaningful if r in supported]), len(supported)),
        "reservation_activation_rate": _rate(len(reservation), n),
        "starvation_incidence": _rate(len(starved), n),
        "capacity_conditioned_activation_rate": _rate(len(capacity), n),
        "speculation_frequency": _rate(len(spec), n),
        "speculative_adoption_rate": _rate(adopted, spec_calls),
        "fallback_frequency": _rate(len(fallback), n),
        "scheduler_overhead_median_s": round(median(overhead), 6) if overhead else None,
        "tool_calls_mean": (round(sum(x for x in tool_calls if x is not None) / len([x for x in tool_calls if x is not None]), 3)
                            if any(x is not None for x in tool_calls) else None),
        "tool_calls_unavailable": sum(1 for x in tool_calls if x is None),
        "model_requests_mean": (round(sum(x for x in model_req if x is not None) / len([x for x in model_req if x is not None]), 3)
                                if any(x is not None for x in model_req) else None),
        "model_requests_unavailable": sum(1 for x in model_req if x is None),
        "answer_generation_calls": answers,
    }


def comprehensive(source: Path, populations: tuple, ctx=None, divergence_rows: dict | None = None) -> dict[str, Any]:
    rows, coverage, excluded = [], {}, defaultdict(dict)
    for eid in populations:
        if eid not in EXPERIMENTS:
            continue
        recs = _records(source, eid)
        if not recs:
            coverage[eid] = {"records": 0, "found": False}
            continue
        groups: dict[tuple, list[dict]] = defaultdict(list)
        for r in recs:
            if r.get("status") in BLOCKED_STATUSES:
                excluded[eid][f"not_attempted:{r.get('status')}"] = excluded[eid].get(f"not_attempted:{r.get('status')}", 0) + 1
                continue
            if infrastructure_invalid(r):
                excluded[eid]["infrastructure"] = excluded[eid].get("infrastructure", 0) + 1
                continue
            if r.get("budget_level") == "INFEASIBLE_CONTROL":
                excluded[eid]["infeasible_budget_control (separate population)"] = \
                    excluded[eid].get("infeasible_budget_control (separate population)", 0) + 1
                continue
            groups[(r.get("execution_mode"), _m(r))].append(r)
        coverage[eid] = {"records": len(recs), "found": True, "attempted": sum(len(v) for v in groups.values()),
                         "execution_modes": sorted({k[0] for k in groups}), "excluded": dict(excluded[eid])}
        for (mode, method), rs in sorted(groups.items(), key=lambda kv: [str(x) for x in kv[0]]):
            rows.append(_row(eid, mode, method, rs))
    found = [e for e, c in coverage.items() if c.get("found")]
    return {"rows": rows, "coverage": {"experiments_requested": list(populations), "experiments_found": found,
                                       "experiments_missing": [e for e in populations if e not in found],
                                       "per_experiment": coverage},
            "denominators": {"all": "attempted configurations (blocked, not-applicable, infrastructure-invalid and "
                                    "infeasible-control records excluded and counted per experiment)",
                             "declared": "natural runs that declared at least one plan; fixed-plan runs: every run "
                                         "(the plan is given)",
                             "supported": "runs whose plan is in the supported mathematical scope"},
            "interpretation": "adapter invocation and reason codes show that a component acted; they are not evidence "
                              "of a practical benefit (see the factorial, ablations and matched comparisons)"}
