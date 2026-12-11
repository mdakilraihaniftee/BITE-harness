"""Online scheduling policies (B2-B7) and PARSEC-VL ablations (A0-A9).

Every policy sees the same ``View`` (observable state only): current time, which
actions are pending/running/done/failed, start times of running actions, observed
probe outcomes, the support (declared worlds consistent with the observations), the
declared world weights, duration *estimates*, charges, the deadline, the hard budget
cap and what has been committed, and free resource units. No policy can read the
realized world, actual durations, future tool results or ground-truth answers.

Speculation candidates are guarded, speculation-safe actions whose guards are not yet
resolved (``active is None``) and whose inputs are physically ready. Necessary
candidates are ready actions whose guards hold (``active is True``).

The policies differ only in the components listed in ``PolicyConfig``; the executors
(replay, live) enforce causality, artifact readiness, capacities and the hard budget
identically for all of them.
"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass, replace
from math import inf
from typing import Any

from .investigations import Investigation, topological
from .phase4_adapter import Phase4Adapter

LATENCY_WEIGHT = 1.0   # lambda, per second (PlanningConfig.latency_weight, declared before this study)
COST_WEIGHT = 0.25     # mu, per local credit (PlanningConfig.cost_weight, declared before this study)


@dataclass(frozen=True)
class PolicyConfig:
    method: str
    variant: str = "-"
    label: str = ""
    serial: bool = False
    speculation: str = "none"          # none | eager | greedy
    priority: str = "fifo"             # fifo | critical_path | latest_start
    information_priority: bool = False  # observe early: probes before other work at equal urgency
    deductions: bool = False           # run the Phase 4 adapter
    engine_level: str = "E"
    forced_acquisitions: bool = False
    infeasibility_detection: bool = False
    budget_reservation: bool = False
    latency_weight: float = LATENCY_WEIGHT
    cost_weight: float = COST_WEIGHT

    def fingerprint_fields(self) -> dict:
        d = asdict(self)
        d.pop("label")
        return d


@dataclass(frozen=True)
class TimedPolicyConfig(PolicyConfig):
    structural_level: str | None = None
    delay_insurance: bool = True
    waiting_gate: bool = True
    early_commit: bool = False


BASELINES = {
    "B2": PolicyConfig("B2", label="Multi-Agent Sequential", serial=True),
    "B3": PolicyConfig("B3", label="Multi-Agent Parallel (ready actions)"),
    "B4": PolicyConfig("B4", label="Critical-Path Scheduling", priority="critical_path"),
    "B5": PolicyConfig("B5", label="Eager Speculation", speculation="eager"),
    "B6": PolicyConfig("B6", label="Budget-Aware Greedy", speculation="greedy", priority="critical_path"),
    "B7": PolicyConfig("B7", label="PARSEC-VL", speculation="greedy", priority="latest_start",
                       information_priority=True, deductions=True, engine_level="E", forced_acquisitions=True,
                       infeasibility_detection=True, budget_reservation=True),
}
# Deductions x reservation factorial (refinement 2026-12-06). Audit of B7 against B6: B7 differs in
# (1) latest-start priority, (2) information priority (probes first at equal urgency), (3) the
# Phase-4 deductions (forced acquisitions, infeasibility detection, engine level E) and (4) the
# scenario-aware future-budget reservation. Because (2) is neither a deduction nor reservation,
# B7 is NOT the clean full cell; the controlled full cell is B6DR. B7 is unchanged.
#   B6   deductions off, reservation off   (existing baseline)
#   B6R  deductions off, reservation on    B6 + budget_reservation only
#   B6D  deductions on,  reservation off   B6 + Phase-4 deductions (forced early acquisitions,
#                                          latest-start windows as the priority key, infeasibility
#                                          detection, engine level E); hard cap kept
#   B6DR deductions on,  reservation on    B6D + budget_reservation (B7 minus information priority)
_B6 = BASELINES["B6"]
FACTORIAL_DEDUCTIONS = dict(deductions=True, engine_level="E", forced_acquisitions=True,
                            infeasibility_detection=True, priority="latest_start")
BASELINES["B6R"] = replace(_B6, method="B6R", label="Protected Greedy (B6 + reservation)", budget_reservation=True)
BASELINES["B6D"] = replace(_B6, method="B6D", label="Deduction Greedy (B6 + deductions, no reservation)",
                           **FACTORIAL_DEDUCTIONS)
BASELINES["B6DR"] = replace(BASELINES["B6D"], method="B6DR", label="Factorial full cell (B6 + deductions + reservation)",
                            budget_reservation=True)
FACTORIAL = {("off", "off"): "B6", ("off", "on"): "B6R", ("on", "off"): "B6D", ("on", "on"): "B6DR"}
FACTORIAL_METHODS = ("B6", "B6R", "B6D", "B6DR")
_B8 = TimedPolicyConfig("B8", label="Verified Commit-Late BICAS-VL", structural_level="E")
BASELINES.update({
    "B8": _B8,
    "B6R-T": replace(_B8, method="B6R-T", label="Generic protected timed scheduling", structural_level=None),
    "VTO": replace(_B8, method="VTO", label="Verified Timed Optimizer", structural_level=None),
    "B8-EarlyCommit": replace(_B8, method="B8-EarlyCommit", label="Matched verified early commitment", early_commit=True),
    "B8-LevelB": replace(_B8, method="B8-LevelB", label="Timed precedence-only deductions", structural_level="B"),
    "B8-NoTimer": replace(_B8, method="B8-NoTimer", label="Historical no-delay-refinement alias", delay_insurance=False),
    "B8-NoDelayRefine": replace(_B8, method="B8-NoDelayRefine", label="Verified incumbent without delay refinement",
                                delay_insurance=False),
    "B8-NoWait": replace(_B8, method="B8-NoWait", label="Verified timing without the waiting gate", waiting_gate=False),
})


# Per-decision reason codes (assignment section 55). CONDITIONED_INFORMATION is assigned offline
# (phase4_adapter.conditioned_separation on the reached states), never online.
REASON_CODES = ("READY_ACTION", "LATEST_START", "GREEDY_SPECULATION", "EAGER_SPECULATION",
                "FORCED_EARLY_ACQUISITION", "RESERVATION_BLOCK", "HARD_BUDGET_BLOCK", "RESOURCE_BLOCK",
                "SERIAL_BLOCK", "INFEASIBILITY_DETECTED", "CONDITIONED_INFORMATION", "FALLBACK",
                "SPECULATION_NOT_PROFITABLE")
_SELECT_CODE = {"necessary": "READY_ACTION", "forced_acquisition": "FORCED_EARLY_ACQUISITION",
                "greedy_speculation": "GREEDY_SPECULATION", "eager": "EAGER_SPECULATION"}
_REJECT_CODE = {"future_budget_reservation": "RESERVATION_BLOCK", "hard_budget_cap": "HARD_BUDGET_BLOCK",
                "no_capacity": "RESOURCE_BLOCK", "worker_busy": "RESOURCE_BLOCK", "serial_dispatch": "SERIAL_BLOCK"}
# B0 (backbone only) and B1 (original single-agent OpenVLHarness) are natural-run
# baselines with no plan-level scheduler; see natural.py.
NATURAL_ONLY = {"B0": "Backbone only (no tools)", "B1": "Original OpenVLHarness (single agent)"}

_B7 = BASELINES["B7"]
ABLATIONS = {
    "A0": (replace(_B7, variant="A0", label="Full PARSEC-VL"), "none"),
    "A1": (replace(_B7, variant="A1", label="No parallel execution", serial=True), "serial tool dispatch"),
    "A2": (replace(_B7, variant="A2", label="No speculation", speculation="none", forced_acquisitions=False),
           "no speculative launches (neither greedy nor forced)"),
    "A3": (replace(_B7, variant="A3", label="No information-aware acquisition reasoning", forced_acquisitions=False),
           "engine-forced acquisitions removed; latest-start windows and detection kept"),
    "A4": (replace(_B7, variant="A4", label="No capacity-conditioned information reasoning", engine_level="B"),
           "engine level B: normalized (precedence-only) information separation"),
    "A5": (replace(_B7, variant="A5", label="No joint completion-cost reasoning", cost_weight=0.0),
           "speculation scored on latency only (hard caps kept)"),
    "A6": (replace(_B7, variant="A6", label="No critical-path prioritization", priority="latest_start_fifo"),
           "critical-path tie-breaking removed from the priority key"),
    "A7": (replace(_B7, variant="A7", label="No additional feedback propagation", engine_level="D"),
           "engine level D: single pass (no iterated fixed point, closure or shaving)"),
    "A8": (None, "generic scenario grouping (X10) is an offline bound; the online scheduler never uses it"),
    "A9": (replace(_B7, variant="A9", label="No future-budget reservation", budget_reservation=False),
           "mandatory future expenditure no longer protected (hard cap kept)"),
}
PRINCIPAL_ABLATIONS = ("A0", "A1", "A2", "A3", "A4", "A5")
SUPPLEMENTARY_ABLATIONS = ("A6", "A7", "A8", "A9")


def policy_for(method: str, variant: str = "-") -> PolicyConfig | None:
    if variant and variant != "-":
        return ABLATIONS[variant][0]
    return BASELINES[method]


@dataclass
class View:
    t: float
    inv: Investigation
    status: dict            # aid -> pending | running | done | failed | cancelled
    started: dict           # aid -> start time (running/done)
    outcomes: dict          # probe -> ok | failed (observed)
    support: list           # world indices
    deadline: float | None
    budget_cap: int | None
    committed: int
    free_pool: dict         # pool -> free units
    free_slots: int
    worker_inflight: dict   # worker -> running count
    per_worker_cap: int | None
    estimates: dict         # aid -> seconds

    def active(self, aid: str) -> bool | None:
        a = self.inv.by_id()[aid]
        if any(p in self.outcomes and self.outcomes[p] != v for p, v in a.guards):
            return False
        if all(p in self.outcomes for p, _ in a.guards):
            return True
        if not any(aid in self.inv.required(self.inv.worlds[w]) for w in self.support):
            return False
        return None

    def ready(self, aid: str) -> bool:
        """Physically ready: pending and every prerequisite completed (its artifact exists)."""
        a = self.inv.by_id()[aid]
        return self.status[aid] == "pending" and all(self.status[d] == "done" for d in a.depends_on)

    def probability_required(self, aid: str) -> float:
        total = sum(self.inv.worlds[w].weight for w in self.support)
        hit = sum(self.inv.worlds[w].weight for w in self.support if aid in self.inv.required(self.inv.worlds[w]))
        return hit / total if total else 0.0

    def remaining_mandatory(self, exclude: set = frozenset(), extra_required: set = frozenset()) -> int:
        """max over support worlds of the charge of required (or forced) actions not yet launched."""
        by = self.inv.by_id()
        best = 0
        for w in self.support:
            req = self.inv.required(self.inv.worlds[w]) | extra_required
            best = max(best, sum(by[a].charge for a in req if self.status[a] == "pending" and a not in exclude))
        return best


def bottom_levels(view: View, possible: set) -> dict[str, float]:
    by = view.inv.by_id()
    children: dict[str, list[str]] = {a: [] for a in by}
    for a in by.values():
        for d in a.depends_on:
            children[d].append(a.id)
    memo: dict[str, float] = {}
    for aid in reversed(topological(view.inv)):
        own = view.estimates.get(aid, by[aid].estimate) if aid in possible else 0.0
        memo[aid] = own + max((memo[c] for c in children[aid]), default=0.0)
    return memo


@dataclass
class Decision:
    selected: list          # [(aid, speculative, reason)]
    trace: dict
    wakeup: float | None = None


def create_policy(config: PolicyConfig, inv: Investigation, settings):
    resources = {"capacities": settings.capacities, "workers": settings.workers, "per_worker": settings.per_worker_cap}
    if isinstance(config, TimedPolicyConfig):
        from .commit_late import CommitLatePolicy

        return CommitLatePolicy(config, inv, settings=settings, **resources)
    return Policy(config, inv, **resources)


class Policy:
    def __init__(self, config: PolicyConfig, inv: Investigation, *, capacities: dict, workers: int,
                 per_worker: int | None) -> None:
        self.config = config
        self.inv = inv
        self.order = {aid: i for i, aid in enumerate(topological(inv))}
        self.adapter = (Phase4Adapter(inv, capacities=capacities, workers=workers, per_worker=per_worker,
                                      level=config.engine_level) if config.deductions else None)
        self.counters = {"decisions": 0, "adapter_calls": 0, "forced_dispatched": 0, "latest_start_ordered": 0,
                         "infeasible_detected": 0, "budget_infeasible_detected": 0, "reservation_blocked": 0,
                         "greedy_rejected": 0, "speculative_dispatched": 0, "fallback_epochs": 0,
                         "deductions_changed_decision": 0, "supported_epochs": 0, "forced_deduced_epochs": 0,
                         "latest_deduced_epochs": 0, "infeasible_deduced_epochs": 0,
                         "required_blocked_by_budget": 0}
        self.first_infeasible: dict | None = None

    # ------------------------------------------------------------------ decide
    def decide(self, view: View) -> Decision:
        began = time.perf_counter()
        cfg = self.config
        self.counters["decisions"] += 1
        by = self.inv.by_id()
        pending = [a for a in by if view.status[a] == "pending"]
        necessary = [a for a in pending if view.active(a) is True and view.ready(a)]
        possible = {a for a in by if view.status[a] in ("pending", "running") and view.active(a) is not False}
        blocked = [a for a in pending if view.active(a) is not False and not view.ready(a)]
        speculative = [a for a in pending if view.active(a) is None and by[a].speculative_ok and view.ready(a)]
        deductions = None
        forced: set[str] = set()
        latest: dict[str, float] = {}
        infeasible = False
        if self.adapter is not None:
            self.counters["adapter_calls"] += 1
            deductions = self.adapter.analyze(t=view.t, deadline=view.deadline, status=view.status,
                                              started=view.started, support=view.support,
                                              committed=view.committed, budget_cap=view.budget_cap,
                                              estimates=view.estimates)
            if deductions["status"] in ("NO_CONTRADICTION", "INFEASIBLE"):
                self.counters["supported_epochs"] += 1
            if deductions["status"] == "INFEASIBLE":
                self.counters["infeasible_deduced_epochs"] += 1
            if deductions.get("forced"):
                self.counters["forced_deduced_epochs"] += 1
            if deductions.get("latest_start"):
                self.counters["latest_deduced_epochs"] += 1
            if deductions["status"] == "NO_CONTRADICTION":
                latest = deductions["latest_start"]
                if cfg.forced_acquisitions:
                    forced = {a for a in deductions["forced"] if a in speculative}
            elif deductions["status"] == "INFEASIBLE" and cfg.infeasibility_detection:
                infeasible = True
                self.counters["infeasible_detected"] += 1
                if deductions.get("rule") == "BUDGET":
                    self.counters["budget_infeasible_detected"] += 1
                if self.first_infeasible is None:
                    self.first_infeasible = {"t": round(view.t, 6), "rule": deductions.get("rule")}
            elif deductions["status"] == "UNSUPPORTED":
                self.counters["fallback_epochs"] += 1
        bl = bottom_levels(view, possible)

        def key(aid: str):
            fifo = self.order[aid]
            probe = 0 if (cfg.information_priority and by[aid].probe) else 1
            if cfg.priority == "critical_path":
                return (-bl[aid], fifo)
            if cfg.priority in ("latest_start", "latest_start_fifo"):
                ls = latest.get(aid, inf)
                tie = 0.0 if cfg.priority == "latest_start_fifo" else -bl[aid]
                return (ls, probe, tie, fifo)
            return (probe if cfg.information_priority else 0, fifo)

        if latest and cfg.priority.startswith("latest_start"):
            self.counters["latest_start_ordered"] += 1
        necessary.sort(key=key)
        # Forced acquisitions are necessary-early work: they join the necessary queue at their urgency.
        queue = [(a, False, "necessary") for a in necessary]
        queue += sorted([(a, True, "forced_acquisition") for a in forced], key=lambda x: key(x[0]))
        queue.sort(key=lambda x: key(x[0]))
        # Discretionary speculation.
        scores: dict[str, float] = {}
        forced_scores: dict[str, float] = {}   # greedy value of forced actions (shadow comparison only)
        if cfg.speculation in ("eager", "greedy"):
            for aid in speculative:
                if cfg.speculation == "eager":
                    value = 1.0
                else:
                    q = view.probability_required(aid)
                    wait = self._guard_wait(view, aid)
                    gain = min(wait, bl[aid]) if bl[aid] > 0 else wait
                    value = q * cfg.latency_weight * gain - (1 - q) * cfg.cost_weight * by[aid].charge
                if aid in forced:
                    forced_scores[aid] = value
                    continue
                scores[aid] = value
            for aid in sorted(scores, key=lambda a: (-scores[a], self.order[a])):
                if scores[aid] > 0:
                    queue.append((aid, True, "greedy_speculation" if cfg.speculation == "greedy" else "eager"))
                else:
                    self.counters["greedy_rejected"] += 1
        selected, rejected = self._admit(view, queue, reservation=cfg.budget_reservation, extra_required=set(forced))
        for aid, spec, reason in selected:
            if reason == "forced_acquisition":
                self.counters["forced_dispatched"] += 1
            if spec:
                self.counters["speculative_dispatched"] += 1
        self.counters["reservation_blocked"] += sum(1 for _, why in rejected if why == "future_budget_reservation")
        intervened = False
        if self.adapter is not None:
            # Intervention evidence: the same admission without any deduction-derived input
            # (critical-path order, no forced acquisitions, no reservation).
            # Forced actions the greedy rule would also have bought stay in the shadow, and the
            # comparison is on the dispatched SET (launch order within one epoch is immaterial).
            shadow_queue = [(a, False, "necessary") for a in sorted(necessary, key=lambda x: (-bl[x], self.order[x]))]
            greedy_all = {**scores, **forced_scores}
            shadow_queue += [(a, True, "greedy_speculation") for a in
                             sorted(greedy_all, key=lambda a: (-greedy_all[a], self.order[a])) if greedy_all[a] > 0]
            shadow, _ = self._admit(view, shadow_queue, reservation=False, extra_required=set())
            intervened = {x[0] for x in shadow} != {x[0] for x in selected}
            if intervened:
                self.counters["deductions_changed_decision"] += 1
        spent = time.perf_counter() - began
        # Mechanism logging (observable state only; does not influence the decision above).
        necessary_set = set(necessary)
        required_blocked = [aid for aid, why in rejected if why == "hard_budget_cap" and aid in necessary_set]
        self.counters["required_blocked_by_budget"] += len(required_blocked)
        codes = []
        selected_codes = []
        for a, s, r in selected:
            code = _SELECT_CODE.get(r, "READY_ACTION")
            if code == "READY_ACTION" and cfg.priority.startswith("latest_start") and latest.get(a, inf) < inf:
                code = "LATEST_START"
            selected_codes.append(code)
        codes += selected_codes
        codes += [_REJECT_CODE.get(why, why.upper()) for _, why in rejected]
        if infeasible:
            codes.append("INFEASIBILITY_DETECTED")
        if deductions and deductions["status"] == "UNSUPPORTED":
            codes.append("FALLBACK")
        if any(scores.get(a, 1) <= 0 for a in scores):
            codes.append("SPECULATION_NOT_PROFITABLE")
        trace = {
            "t": round(view.t, 6), "observations": dict(view.outcomes), "support": list(view.support),
            "available": necessary, "blocked": blocked, "speculative_candidates": speculative,
            "estimated_durations": {a: round(view.estimates.get(a, by[a].estimate), 6) for a in pending},
            "estimated_charges": {a: by[a].charge for a in pending},
            "remaining_budget": None if view.budget_cap is None else view.budget_cap - view.committed,
            "available_resources": {"pools": dict(view.free_pool), "slots": view.free_slots},
            "deductions": deductions, "forced_acquisitions": sorted(forced), "infeasible": infeasible,
            "speculation_scores": {a: round(s, 6) for a, s in scores.items()},
            "rejected": rejected,
            "rejected_codes": [{"action": a, "code": _REJECT_CODE.get(why, why.upper())} for a, why in rejected],
            "selected": [{"action": a, "speculative": s, "reason": r, "code": c}
                         for (a, s, r), c in zip(selected, selected_codes)],
            "reason_codes": sorted(set(codes)),
            "priority_order": [a for a, _, _ in queue],
            "required_future_reservation": (view.remaining_mandatory(extra_required=set(forced))
                                            if view.budget_cap is not None else None),
            "required_blocked_by_budget": required_blocked,
            "rationale": self._rationale(selected, forced, infeasible, deductions),
            "fallback": bool(deductions and deductions["status"] == "UNSUPPORTED"),
            "deductions_changed_decision": intervened,
            "scheduler_seconds": round(spent, 6),
            # Observable decision state (for offline mechanism diagnostics; never future information).
            "state": {"status": dict(view.status), "started": {a: round(v, 6) for a, v in view.started.items()},
                      "committed": view.committed, "deadline": view.deadline, "budget_cap": view.budget_cap,
                      "estimates": {a: round(v, 6) for a, v in view.estimates.items()}},
        }
        return Decision(selected, trace)

    def _admit(self, view: View, queue: list, *, reservation: bool, extra_required: set) -> tuple[list, list]:
        cfg = self.config
        by = self.inv.by_id()
        selected, rejected = [], []
        free_pool = dict(view.free_pool)
        slots = view.free_slots
        inflight = dict(view.worker_inflight)
        running = sum(1 for s in view.status.values() if s == "running")
        committed = view.committed
        launched: set[str] = set()
        for aid, spec, reason in queue:
            if aid in launched:
                continue
            a = by[aid]
            if cfg.serial and (running + len(selected)) >= 1:
                rejected.append((aid, "serial_dispatch"))
                continue
            if slots <= 0 or free_pool.get(a.pool, 0) <= 0:
                rejected.append((aid, "no_capacity"))
                continue
            if view.per_worker_cap and inflight.get(a.worker, 0) >= view.per_worker_cap:
                rejected.append((aid, "worker_busy"))
                continue
            if view.budget_cap is not None:
                if committed + a.charge > view.budget_cap:
                    rejected.append((aid, "hard_budget_cap"))
                    continue
                if spec and reservation:
                    reserve = view.remaining_mandatory(exclude=launched | {aid}, extra_required=extra_required)
                    if committed + a.charge + reserve > view.budget_cap:
                        rejected.append((aid, "future_budget_reservation"))
                        continue
            selected.append((aid, spec, reason))
            launched.add(aid)
            committed += a.charge
            slots -= 1
            free_pool[a.pool] = free_pool.get(a.pool, 0) - 1
            inflight[a.worker] = inflight.get(a.worker, 0) + 1
        return selected, rejected

    def _guard_wait(self, view: View, aid: str) -> float:
        """Estimated time until this action's guards resolve (observable estimates only)."""
        by = self.inv.by_id()
        waits = []
        for probe, _ in by[aid].guards:
            if probe in view.outcomes:
                continue
            est = view.estimates.get(probe, by[probe].estimate)
            if view.status[probe] == "running":
                waits.append(max(0.0, est - (view.t - view.started.get(probe, view.t))))
            else:
                waits.append(est)
        return max(waits, default=0.0)

    @staticmethod
    def _rationale(selected, forced, infeasible, deductions) -> str:
        parts = []
        if infeasible:
            parts.append(f"engine proved the deadline/budget unattainable ({deductions.get('rule')}): no "
                         "deadline-driven acquisitions")
        if forced:
            parts.append(f"engine-forced early acquisitions {sorted(forced)}")
        n = sum(1 for _, s, _ in selected if not s)
        k = sum(1 for _, s, _ in selected if s)
        parts.append(f"dispatch {n} necessary and {k} speculative action(s)")
        return "; ".join(parts)

    def summary(self) -> dict[str, Any]:
        out = dict(self.counters)
        if self.adapter is not None:
            out["adapter_seconds"] = round(self.adapter.seconds, 6)
            out["engine_level"] = self.adapter.level
        out["first_infeasible"] = self.first_infeasible
        out["reservation"] = {"enabled": self.config.budget_reservation,
                              "blocked_speculations": self.counters["reservation_blocked"],
                              "changed_dispatch": self.counters["reservation_blocked"] > 0}
        # "Activated" = the Phase-4 mechanism changed what was dispatched (shadow comparison
        # against the same policy without deductions), launched a forced acquisition, or
        # detected infeasibility. Merely computing latest starts that did not change the
        # dispatch order is not activation.
        out["activated"] = bool(self.adapter is not None and (
            self.counters["deductions_changed_decision"] or self.counters["forced_dispatched"]
            or self.counters["infeasible_detected"]))
        c = self.counters
        out["mechanism"] = {   # separate signals (a nonzero adapter-call count alone is not activation)
            "adapter_invoked": c["adapter_calls"] > 0,
            "model_supported": c["supported_epochs"] > 0,
            "necessary_acquisition_deduction": c["forced_deduced_epochs"] > 0,
            "latest_start_deduction": c["latest_deduced_epochs"] > 0,
            "infeasibility_deduction": c["infeasible_deduced_epochs"] > 0,
            "budget_reservation_changed": c["reservation_blocked"] > 0,
            "forced_acquisition_dispatched": c["forced_dispatched"] > 0,
            "dispatch_decision_changed": c["deductions_changed_decision"] > 0,
            "fallback_invoked": c["fallback_epochs"] > 0,
            "conditioned_separation_strengthened": None,   # filled offline (phase4_adapter.conditioned_separation)
        } if self.adapter is not None else None
        return out
