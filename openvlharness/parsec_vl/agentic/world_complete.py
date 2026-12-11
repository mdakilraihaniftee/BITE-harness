"""World-complete CPU replay for the declared deterministic duration experiment."""

import time
from copy import deepcopy
from fractions import Fraction
from itertools import combinations, zip_longest

from .commit_late import duration_seconds
from .policies import TimedPolicyConfig, View, create_policy
from .replay import run


def prepare_common_policy(inv, config, settings):
    """Build from the same root information once, before any world is realized."""
    if not isinstance(config, TimedPolicyConfig):
        return None, 0.0
    pools = {a.pool: max(1, int(settings.capacities.get(a.pool, 1))) for a in inv.actions}
    view = View(0, inv, {a.id: "pending" for a in inv.actions}, {}, {}, list(range(len(inv.worlds))),
                settings.deadline, settings.budget_cap, 0, pools, settings.workers, {},
                settings.per_worker_cap,
                settings.extra.get("nominal_durations_s") or {a.id: a.estimate for a in inv.actions})
    policy = create_policy(config, inv, settings)
    began = time.perf_counter()
    policy.prepare(view)
    return policy, time.perf_counter() - began


class NonanticipativityError(ValueError):
    pass


def audit_prefixes(inv, traces):
    """Check all observable decision prefixes, including timer-only decisions."""
    probes = {action.id for action in inv.probes()}
    for index, run_record in traces.items():
        previous = {}
        completions = {}
        for event in run_record["timeline"]:
            if not event.get("failed"):
                completions.setdefault(event["action"], []).append(event.get("observable_at", event["finish"]))
        for state in run_record["observable_trace"]:
            outcomes = state["outcomes"]
            support = [w for w, world in enumerate(inv.worlds)
                       if all(world.outcomes.get(name) == value for name, value in outcomes.items())]
            if support != state["support"] or index not in support or previous.items() - outcomes.items():
                raise NonanticipativityError(f"{inv.plan_id}: inconsistent observed support in world {index}")
            for name in outcomes:
                if (name not in probes or state["status"][name] != "done"
                        or not any(t <= state["t"] + 1e-9 for t in completions.get(name, []))):
                    raise NonanticipativityError(f"{inv.plan_id}: observation used before completion in world {index}")
            previous = outcomes
    checked = 0
    for i, j in combinations(sorted(traces), 2):
        for left, right in zip_longest(traces[i]["observable_trace"], traces[j]["observable_trace"]):
            if left is None or right is None:
                raise NonanticipativityError(f"{inv.plan_id}: unequal decision horizons in indistinguishable worlds {i},{j}")
            if left["outcomes"] != right["outcomes"]:
                # Shared earlier dispatch and invariant durations imply the same public event.
                # Only the outcomes revealed by that event may now separate these histories.
                common = ("t", "starts", "attempts", "committed", "resources", "previous_timer")
                if (any(left[k] != right[k] for k in common)
                        or left["outcomes"].keys() != right["outcomes"].keys()):
                    raise NonanticipativityError(f"{inv.plan_id}: divergent histories before observation in worlds {i},{j}")
                break
            if left != right:
                raise NonanticipativityError(f"{inv.plan_id}: anticipative decision at {left['t']} in worlds {i},{j}")
            checked += 1
    return {"status": "PASS", "world_pairs": len(traces) * (len(traces) - 1) // 2, "shared_epochs": checked}


def evaluate_worlds(inv, config, settings, *, durations, world_order=None) -> dict:
    """Run every declared world from the same compiled observable root."""

    model_durations = {name: float(duration_seconds(value)) for name, value in durations.items()}
    total_weight = sum(w.weight for w in inv.worlds)
    rows = {}
    traces = {}
    common, compilation = prepare_common_policy(inv, config, settings)
    indices = list(range(len(inv.worlds))) if world_order is None else list(world_order)
    if sorted(indices) != list(range(len(inv.worlds))):
        raise ValueError("World order must cover every declared world exactly once")
    for index in indices:
        world = inv.worlds[index]
        result = run(inv, config, settings, world=index, durations=model_durations,
                     prepared_policy=deepcopy(common), capture_observable=True)
        traces[index] = result
        needed = inv.required(world)
        paid = {action["action"] for action in result.get("timeline", [])}
        ready = (result.get("timing") or {}).get("evidence_ready_s")
        # The verifier and reference omit measured interpreter time. Keep the
        # overhead-inclusive executor observation alongside the model endpoint.
        completion = (Fraction(round(ready * 1_000_000), 1_000_000) + Fraction(str(settings.coordination_seconds))
                      if ready is not None else None)
        deadline_met = (completion is not None and completion <= Fraction(str(settings.deadline))
                        if settings.deadline is not None else None)
        rows[index] = {"world": world.name, "weight": world.weight, "status": result["status"],
                     "evidence_complete": result.get("evidence_complete", False),
                     "deadline_met": deadline_met, "deadline_met_with_overhead": result.get("deadline_met"),
                     "completion_s": float(completion) if completion is not None else None,
                     "budget_respected": result.get("budget_respected", False),
                     "paid": sorted(paid), "paid_credits": (result.get("cost") or {}).get("committed_credits", 0),
                     "unnecessary_credits": sum(e["charge"] for e in result.get("timeline", [])
                                                if e["action"] not in needed),
                     "scheduler_s": (result.get("timing") or {}).get("scheduler_seconds"),
                     "scheduling": result.get("scheduling"), "timeline": result.get("timeline"),
                     "observable_trace": result.get("observable_trace"),
                     "dispatch_refusals": (result.get("scheduling") or {}).get("invalid_dispatch_prevented", 0)}
    audit = audit_prefixes(inv, traces)
    rows = [rows[index] for index in sorted(rows)]

    def weighted(field):
        return sum(Fraction(str(row[field])) * row["weight"] for row in rows) / total_weight

    complete = all(row["evidence_complete"] for row in rows)
    robust = all(row["deadline_met"] for row in rows) if settings.deadline is not None else None
    misses = sum(row["weight"] for row in rows if not row["deadline_met"]) if robust is not None else None
    return {"plan_id": inv.plan_id, "investigation": inv.investigation_id, "family": inv.family,
            "method": config.method, "evidence_complete_all_worlds": complete,
            "nonanticipativity": audit, "policy_construction_s": compilation,
            "common_policy_identity": (common.initial_witness or {}).get("identity") if common else None,
            "budget_respected_all_worlds": all(row["budget_respected"] for row in rows),
            "response": "deterministic replay", "robust_deadline_met": robust,
            "weighted_deadline_miss_rate": None if misses is None else misses / total_weight,
            "worst_completion_s": max(row["completion_s"] for row in rows) if complete else None,
            "expected_completion_s": float(weighted("completion_s")) if complete else None,
            "expected_paid_credits": float(weighted("paid_credits")),
            "expected_unnecessary_credits": float(weighted("unnecessary_credits")), "worlds": rows}
