"""TRACE_REPLAY executor: discrete-event execution of an investigation under a policy.

Replay results are NOT live measurements. Durations come either from a recorded
trace (``durations`` taken from a FIXED_PLAN_LIVE/LIVE run) or from the declared
stochastic duration model (lognormal around the development estimate, sigma 0.3,
the shape of ``montecarlo.PROBE_PRIORS``), drawn deterministically per
(plan, action, seed) so every method sees identical actual durations. The realized
world is drawn per (plan, seed) from the declared weights, again identical across
methods. Decisions happen at time 0 and at every completion (LOCAL_COMPLETION_EVENT);
observations become available at the completing action's finish time.

The executor (not the policy) enforces: dispatch only of pending, physically ready
actions; pool, global-slot and per-worker capacities; the hard budget cap (charged at
dispatch, exactly once per committed attempt; failed attempts stay charged; a retry is
a new charged attempt); speculative outputs adopted only after their guard resolves.
Any policy request violating these is refused and counted (``invalid_dispatch_prevented``).

Measured scheduler computation time is reported separately and added to the
evidence-ready time to give the overhead-inclusive completion used for deadlines.
"""

from __future__ import annotations

import hashlib
import math
import random
from dataclasses import dataclass, field
from typing import Any

from .investigations import Investigation, PlanInvalid, validate
from .policies import Policy, PolicyConfig, View

SIGMA = 0.3


def _rng(*parts) -> random.Random:
    return random.Random(int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:16], 16))


def actual_durations(inv: Investigation, seed: int, *, scale: float = 1.0, probe_scale: float = 1.0) -> dict[str, float]:
    out = {}
    for a in inv.actions:
        r = _rng(inv.plan_id, a.id, seed)
        value = a.estimate * math.exp(r.gauss(-SIGMA * SIGMA / 2, SIGMA))
        out[a.id] = round(value * scale * (probe_scale if a.probe else 1.0), 6)
    return out


def realized_world(inv: Investigation, seed: int, *, adversarial: bool = False) -> int:
    if adversarial:  # R5: the declared usefulness prior is wrong — the least likely world occurs
        return min(range(len(inv.worlds)), key=lambda i: (inv.worlds[i].weight, i))
    r = _rng(inv.plan_id, "world", seed)
    total = sum(w.weight for w in inv.worlds)
    x = r.uniform(0, total)
    for i, w in enumerate(inv.worlds):
        x -= w.weight
        if x <= 0:
            return i
    return len(inv.worlds) - 1


@dataclass
class ReplaySettings:
    capacities: dict
    workers: int
    per_worker_cap: int | None = 2
    deadline: float | None = None
    budget_cap: int | None = None
    retry_limit: int = 1
    fail_first_attempt: frozenset = frozenset()      # R4 controlled failures
    reject_adoption: frozenset = frozenset()         # R9 adoption rejected / artifact unavailable
    coordination_seconds: float = 0.0                # declared per-rollout coordination overhead
    max_events: int = 10_000
    extra: dict = field(default_factory=dict)


def run(inv: Investigation, config: PolicyConfig, settings: ReplaySettings, *, world: int,
        durations: dict[str, float]) -> dict[str, Any]:
    try:
        validate(inv)
    except PlanInvalid as exc:
        return {"status": "INVALID_PLAN", "failure_reason": str(exc), "invalid_dispatch_prevented": 0}
    by = inv.by_id()
    realized = inv.worlds[world]
    needed = inv.required(realized)
    policy = Policy(config, inv, capacities=settings.capacities, workers=settings.workers,
                    per_worker=settings.per_worker_cap)
    status = {a: "pending" for a in by}
    started: dict[str, float] = {}
    finish: dict[str, float] = {}
    attempts: dict[str, int] = {a: 0 for a in by}
    speculative_launch: dict[str, bool] = {}
    adopted: set[str] = set()
    outcomes: dict[str, str] = {}
    support = list(range(len(inv.worlds)))
    pools = {p: max(1, int(settings.capacities.get(p, 1))) for p in {a.pool for a in by.values()}}
    in_use = {p: 0 for p in pools}
    peak = {p: 0 for p in pools}
    worker_inflight: dict[str, int] = {}
    committed = 0
    charges = {"necessary": 0, "speculative": 0, "retry": 0, "failed": 0}
    calls = 0
    events: list[tuple[float, str]] = []
    timeline: list[dict] = []
    decisions: list[dict] = []
    prevented = 0
    t = 0.0
    evidence_ready = None
    scheduler_seconds = 0.0
    failure_reason = None
    status_label = None

    def free_slots() -> int:
        return settings.workers - sum(1 for s in status.values() if s == "running")

    def view() -> View:
        return View(t, inv, dict(status), dict(started), dict(outcomes), list(support), settings.deadline,
                    settings.budget_cap, committed, {p: pools[p] - in_use[p] for p in pools}, free_slots(),
                    dict(worker_inflight), settings.per_worker_cap, {a: by[a].estimate for a in by})

    def dispatch(aid: str, spec: bool, reason: str) -> bool:
        nonlocal committed, calls, prevented
        a = by[aid]
        legal = (status[aid] == "pending" and all(status[d] == "done" for d in a.depends_on)
                 and in_use[a.pool] < pools[a.pool] and free_slots() > 0
                 and (not settings.per_worker_cap or worker_inflight.get(a.worker, 0) < settings.per_worker_cap)
                 and (settings.budget_cap is None or committed + a.charge <= settings.budget_cap))
        if not legal:
            prevented += 1
            return False
        status[aid] = "running"
        started[aid] = t
        attempts[aid] += 1
        in_use[a.pool] += 1
        peak[a.pool] = max(peak[a.pool], in_use[a.pool])
        worker_inflight[a.worker] = worker_inflight.get(a.worker, 0) + 1
        committed += a.charge
        calls += 1
        kind = "retry" if attempts[aid] > 1 else ("speculative" if spec else "necessary")
        charges[kind] += a.charge
        speculative_launch[aid] = spec
        end = t + durations[aid]
        finish[aid] = end
        events.append((end, aid))
        timeline.append({"action": aid, "tool": a.tool, "worker": a.worker, "pool": a.pool, "start": round(t, 6),
                         "finish": round(end, 6), "speculative": spec, "reason": reason, "attempt": attempts[aid],
                         "probe": a.probe, "charge": a.charge,
                         "depends_on": list(a.depends_on), "guards": [list(g) for g in a.guards]})
        return True

    def decide() -> None:
        nonlocal scheduler_seconds
        if evidence_ready is not None:
            return
        d = policy.decide(view())
        scheduler_seconds += d.trace["scheduler_seconds"]
        executed = []
        for aid, spec, reason in d.selected:
            if dispatch(aid, spec, reason):
                executed.append(aid)
        d.trace["dispatched"] = executed
        decisions.append(d.trace)

    def evidence_complete() -> bool:
        return all(status[a] == "done" and (not speculative_launch.get(a) or a in adopted) for a in needed)

    decide()
    guard = 0
    while events and guard < settings.max_events:
        guard += 1
        events.sort()
        t = events[0][0]
        batch = [aid for time_, aid in events if time_ == t]
        events[:] = [(time_, aid) for time_, aid in events if time_ != t]
        for aid in sorted(batch):
            a = by[aid]
            in_use[a.pool] -= 1
            worker_inflight[a.worker] -= 1
            if aid in settings.fail_first_attempt and attempts[aid] == 1:
                status[aid] = "pending" if attempts[aid] <= settings.retry_limit else "failed"
                charges["failed"] += a.charge
                last = max(i for i, e in enumerate(timeline) if e["action"] == aid)
                timeline[last]["failed"] = True
                continue
            status[aid] = "done"
            if a.probe:
                outcomes[aid] = realized.outcomes[aid]
        if outcomes:
            support = [i for i, w in enumerate(inv.worlds) if all(w.outcomes[p] == v for p, v in outcomes.items())]
        # Adoption: a speculative output becomes evidence once its guards hold.
        for aid in list(speculative_launch):
            if speculative_launch[aid] and status[aid] == "done" and aid not in adopted:
                guards = by[aid].guards
                if all(outcomes.get(p) == v for p, v in guards):
                    if aid in settings.reject_adoption:
                        # R9: the speculative artifact is unavailable at adoption; it must be re-run.
                        settings = _with(settings, reject_adoption=settings.reject_adoption - {aid})
                        status[aid] = "pending"
                        speculative_launch[aid] = False
                    else:
                        adopted.add(aid)
        if evidence_ready is None and evidence_complete():
            evidence_ready = t
        decide()
        if evidence_ready is not None and not events:
            break
    drain = max(finish.values(), default=0.0)
    if evidence_ready is None:
        unaffordable = [a for a in needed if status[a] == "pending" and settings.budget_cap is not None
                        and committed + by[a].charge > settings.budget_cap]
        failed = [a for a in needed if status[a] == "failed"]
        if failed:
            status_label, failure_reason = "TOOL_ERROR", f"required action(s) failed: {failed}"
        elif unaffordable:
            status_label, failure_reason = "BUDGET_EXHAUSTED", f"required action(s) unaffordable: {unaffordable}"
        else:
            status_label, failure_reason = "PARTIAL", "no admissible action remained"
    completion = None if evidence_ready is None else evidence_ready + scheduler_seconds + settings.coordination_seconds
    spec_launched = [a for a in speculative_launch if any(e["action"] == a and e["speculative"] for e in timeline)]
    unused = [a for a in spec_launched if a not in adopted]
    deadline_met = None if settings.deadline is None or completion is None else completion <= settings.deadline + 1e-9
    budget_ok = settings.budget_cap is None or committed <= settings.budget_cap
    queue_waits = []
    for e in timeline:
        ready_at = max([0.0] + [finish[d] for d in by[e["action"]].depends_on if d in finish])
        queue_waits.append(max(0.0, e["start"] - ready_at))
    return {
        "status": status_label or "COMPLETED",
        "failure_reason": failure_reason,
        "realized_world": realized.name,
        "evidence_complete": evidence_ready is not None,
        "timing": {"evidence_ready_s": evidence_ready, "completion_s": completion, "drain_s": round(drain, 6),
                   "scheduler_seconds": round(scheduler_seconds, 6),
                   "coordination_seconds": settings.coordination_seconds,
                   "service_seconds": round(sum(e["finish"] - e["start"] for e in timeline), 6),
                   "queue_wait_seconds": round(sum(queue_waits), 6),
                   "observation_times": {e["action"]: [e["start"], e["finish"]] for e in timeline if e["probe"]},
                   "deadline_s": settings.deadline},
        "cost": {"committed_credits": committed, "budget_cap": settings.budget_cap, "calls": calls,
                 "necessary_credits": charges["necessary"], "speculative_credits": charges["speculative"],
                 "retry_credits": charges["retry"], "failed_credits": charges["failed"],
                 "speculative_calls": len(spec_launched), "adopted_speculative": len(adopted),
                 "unused_speculative": len(unused),
                 "unused_speculative_credits": sum(by[a].charge for a in unused),
                 "credit_unit": "local tool credit (not billed currency)"},
        "resources": {"peak_in_use": peak, "capacities": pools, "workers": settings.workers,
                      "per_worker_cap": settings.per_worker_cap,
                      "capacity_violations": sum(1 for p in pools if peak[p] > pools[p])},
        "scheduling": {**policy.summary(), "invalid_dispatch_prevented": prevented},
        "deadline_met": deadline_met,
        "budget_respected": budget_ok,
        "joint_success_evidence": bool(evidence_ready is not None and budget_ok and deadline_met is not False),
        "timeline": timeline,
        "decisions": decisions,
    }


def _with(settings: ReplaySettings, **changes) -> ReplaySettings:
    from dataclasses import replace

    return replace(settings, **changes)


def expected_over_worlds(inv: Investigation, config: PolicyConfig, settings: ReplaySettings, *,
                         seed: int) -> dict[str, Any]:
    """Weighted expectation over all declared worlds (diagnostic; deterministic replay)."""
    durations = {a.id: a.estimate for a in inv.actions}
    total = sum(w.weight for w in inv.worlds)
    t_sum = c_sum = 0.0
    complete = True
    for i, w in enumerate(inv.worlds):
        r = run(inv, config, settings, world=i, durations=durations)
        if r["status"] != "COMPLETED":
            complete = False
            continue
        t_sum += w.weight * r["timing"]["evidence_ready_s"]
        c_sum += w.weight * r["cost"]["committed_credits"]
    return {"expected_evidence_ready_s": round(t_sum / total, 6) if complete else None,
            "expected_credits": round(c_sum / total, 6) if complete else None, "all_worlds_complete": complete}
