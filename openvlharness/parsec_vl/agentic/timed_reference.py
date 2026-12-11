"""Matched TIMED references and joint budget/deadline calibration for B8."""

from dataclasses import replace
from fractions import Fraction
from math import inf

from ..research.capacity_joint_reference import search
from .commit_late import (
    charge_penalty,
    deadline_seconds,
    timed_problem,
    verify_witness,
    waiting_problem,
)


def constrained_reference(problem, *, deadline=None, seconds=1.0, max_states=40_000) -> dict:
    """Robust makespan at fixed budget, or charge then time at fixed budget and deadline."""
    model = problem.model
    out = {"dispatch": problem.dispatch, "budget": model.budget[0] if model.budget else None,
           "solver": "capacity_joint_reference.search; table checked by causal_capacity.verify_policy",
           "deadline_s": None, "certified_lower_s": None}
    if deadline is None:
        computed = search(problem, "robust", seconds=seconds, max_states=max_states)
        verified_deadline = inf
        out["objective"] = "minimum robust completion at fixed budget"
    else:
        verified_deadline = deadline_seconds(deadline)
        penalty = charge_penalty(problem, verified_deadline)
        out.update(deadline_s=float(verified_deadline), objective="minimum expected charge, then expected completion")
        computed = search(problem, "expected", deadlines=(verified_deadline,) * len(model.worlds),
                          penalty=penalty, seconds=seconds, max_states=max_states)
    out.update({key: computed[key] for key in ("status", "reason", "states", "seconds", "disposition", "actions")
                if key in computed})
    if computed.get("starts") is None:
        return out
    witness = verify_witness(problem, computed["starts"], verified_deadline)
    if witness is None:
        return out | {"status": "INVALID_WITNESS"}
    exact = computed["status"] == "OPTIMAL"
    if not exact:
        out["status"] = "LIMIT_WITH_INCUMBENT"
    robust = max(witness.completion)
    out.update(robust_completion_s=float(robust), expected_completion_s=float(witness.expected_completion),
               expected_paid_credits=float(witness.expected_charge), witness_verified=True,
               optimality_gap=0 if exact else None,
               starts_s=[{op.identity: float(t) for op, t in zip(model.operations, row, strict=True) if t != inf}
                         for row in witness.starts])
    if deadline is None and exact:
        out["certified_lower_s"] = float(robust)
    return out


def operating_points(inv, durations, *, capacities, workers, per_worker, budget, alpha=Fraction(1, 2),
                     control_margin_s=0.05, seconds=0.5) -> dict:
    alpha = Fraction(str(alpha))
    if not 0 <= alpha <= 1 or control_margin_s <= 0:
        raise ValueError("Operating-point alpha must be in [0, 1] and control margin must be positive")
    problem = timed_problem(inv, durations, capacities=capacities, workers=workers, per_worker=per_worker, budget=budget)
    optimal = constrained_reference(problem, seconds=seconds)
    wait = constrained_reference(waiting_problem(problem), seconds=seconds)
    result = {"budget": budget, "optimal": optimal, "waiting": wait, "alpha": str(alpha)}
    if optimal["status"] == "INFEASIBLE_PROVEN":
        return result | {"status": "INFEASIBLE_CONTROL", "deadline_s": None}
    if optimal["status"] != "OPTIMAL":
        return result | {"status": "FEASIBILITY_UNKNOWN", "deadline_s": None}
    best = Fraction(str(optimal["robust_completion_s"]))
    if wait["status"] == "INFEASIBLE_PROVEN":
        return result | {"status": "WAITING_INFEASIBLE", "deadline_s": None}
    if wait["status"] != "OPTIMAL":
        return result | {"status": "WAITING_BOUND_UNKNOWN", "deadline_s": None}
    waiting = Fraction(str(wait["robust_completion_s"]))
    if waiting < best:
        raise AssertionError("A waiting-only solution cannot improve the unrestricted optimum")
    if best == waiting:
        deadline = deadline_seconds(best + Fraction(str(control_margin_s)))
        return result | {"status": "NO_IMPROVEMENT_CONTROL", "deadline_s": float(deadline)}
    deadline = deadline_seconds(best + alpha * (waiting - best))
    return result | {"status": "JOINTLY_FEASIBLE", "deadline_s": float(deadline)}


def paired_operating_points(inv, *, vectors: dict, capacities: dict, workers: int, per_worker: int | None,
                            tight: int, moderate: int, seconds: float = 1.0, control_margin_s: float = 0.05,
                            timing_allowance_s: float = 0.0) -> dict:
    """Choose OP1/OP2 from nominal anchors and check the same limits under each vector."""
    out = {}
    resources = {"capacities": capacities, "workers": workers, "per_worker": per_worker}
    for name, budget, alpha in (("OP1", tight, Fraction(1, 2)), ("OP2", moderate, Fraction(1, 4))):
        nominal = vectors["nominal"]
        point = operating_points(inv, nominal, **resources, budget=budget, alpha=alpha,
                                 seconds=seconds, control_margin_s=control_margin_s)
        deadline = point["deadline_s"]
        if deadline is None:
            out[name] = point
            continue
        checks = {}
        for label, vector in sorted(vectors.items()):
            problem = timed_problem(inv, vector, **resources, budget=budget)
            event_problem = replace(problem, dispatch="LOCAL_COMPLETION_EVENT")
            checks[label] = {
                "timed": constrained_reference(problem, deadline=deadline, seconds=seconds),
                "event": constrained_reference(event_problem, deadline=deadline, seconds=seconds),
            }
        if not checks["nominal"]["timed"].get("witness_verified"):
            # A robust anchor already contains a verified feasible nominal table.
            # Preserve this witness and keep the paired optimization status separate.
            point["nominal_anchor_is_feasibility_witness"] = bool(
                point["optimal"].get("witness_verified") and point["optimal"]["robust_completion_s"] <= deadline)
        effective = float(deadline_seconds(deadline - timing_allowance_s))
        physical = {}
        for label, vector in sorted(vectors.items()):
            problem = timed_problem(inv, vector, **resources, budget=budget)
            physical[label] = (constrained_reference(problem, deadline=effective, seconds=seconds)
                               if effective > 0 else {"status": "NO_POSITIVE_MODEL_DEADLINE"})
        out[name] = {**point, "paired_references": checks, "physical_references": physical,
                     "effective_model_deadline_s": effective}
    return out
