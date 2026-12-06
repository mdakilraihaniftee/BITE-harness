"""Original-instance certificates bound to an external capacity objective query."""

from fractions import Fraction as Q

from .capacity_bounds import lower_bounds, resource_frontier, signature
from .capacity_objective import validate
from .causal_capacity import verify_policy
from .tree_deadline import prepare_tree


def relaxation(problem, query, *, cp_seconds=0):
    """Compute a lower bound on original policies and retain the source components.

    Phase 2 repair: the query is validated by the single objective contract.
    Expected objectives reject affine coefficients, and the internal maximum
    completion lift always uses the canonical common robust objective (offset 0,
    slope 1), whose value is a genuine physical maximum completion time.
    """
    problem.validate()
    contract = validate(query, problem.model)
    mode = contract.mode
    a, b = contract.offset, contract.slope
    t = prepare_tree(problem.model, relax_capacity=True)
    base = lower_bounds(problem, mode=mode, offset=a, slope=b, cp_seconds=cp_seconds)
    if base["status"] != "LOWER_BOUND_VERIFIED":
        return base
    horizon = resource_frontier(
        problem,
        t,
        base["floors"],
        mode=mode if contract.scalar else "robust",
        offset=a if contract.scalar else None,
        slope=b if contract.scalar else None,
    )
    lift = None
    if horizon.get("value") is not None:
        if mode in ("expected", "mean"):
            # Some world reaches the certified common lower bound. Minimize
            # the cheapest possible additional weighted latency over that world.
            individually = tuple(row["lower"] for row in base["per_world"])
            penalty = problem.model.penalty if mode == "expected" else 0
            charge = sum(
                p * problem.model.charge(w.required)[0]
                for p, w in zip(problem.model.mass(), problem.model.worlds)
            )
            lift = (
                sum(p * f for p, f in zip(problem.model.mass(), base["floors"]))
                + penalty * charge
                + min(
                    p * max(0, horizon["value"] - f)
                    for p, f in zip(problem.model.mass(), base["floors"])
                )
            )
            base["lift_individual_floors"] = individually
        else:
            lift = horizon["value"]
    return base | {
        "value": max(base["combined"], lift) if lift is not None else base["combined"],
        "information_energy": horizon,
        "information_lift": lift,
        "objective_contract": contract.query(),
    }


def issue(problem, query, starts, *, cp_seconds=0):
    contract = validate(query, problem.model)
    query = contract.query()
    base = relaxation(problem, query, cp_seconds=cp_seconds)
    if base["status"] != "LOWER_BOUND_VERIFIED":
        raise ValueError("No finite original lower bound")
    result = verify_policy(
        problem,
        starts,
        mode=contract.mode,
        offset=contract.offset,
        slope=contract.slope,
    )
    lower, upper = base["value"], result["value"]
    if lower > upper:
        raise ValueError("Feasible original policy contradicts bound")
    absolute = None if isinstance(lower, tuple) else upper - lower
    return {
        "version": "capacity-interval-v2",
        "objective_identity": contract.identity(),
        "binding": signature(problem, query),
        "query": query,
        "cp_seconds": cp_seconds,
        "scope": "ORIGINAL_PHYSICAL_POLICY",
        "lower": lower,
        "upper": upper,
        "starts": starts,
        "physical": result,
        "gap_absolute": absolute,
        "gap_relative": absolute / Q(lower)
        if absolute is not None and lower > 0
        else None,
    }


def verify_interval_certificate(problem, expected_query, record):
    contract = validate(expected_query, problem.model)
    expected_query = contract.query()
    if record.get("objective_identity") != contract.identity():
        raise ValueError("Certificate objective identity differs from expected query")
    if (
        record.get("version"),
        record.get("binding"),
        record.get("query"),
        record.get("scope"),
    ) != (
        "capacity-interval-v2",
        signature(problem, expected_query),
        expected_query,
        "ORIGINAL_PHYSICAL_POLICY",
    ):
        raise ValueError("Different expected optimization query or policy scope")
    # The portable certificate relies on analytic ordinary capacity floors, not
    # an unverified external incumbent or floating backend lower bound.
    if record["cp_seconds"] != 0:
        raise ValueError("Portable proof requires deterministic arithmetic floors")
    new = issue(problem, expected_query, record["starts"])
    if record != new:
        raise ValueError("Original bound, physical output or gap does not reconstruct")
    return {
        "lower": "LOWER_BOUND_VERIFIED",
        "feasibility": "ORIGINAL_POLICY_FEASIBILITY_VERIFIED",
        "objective": "ORIGINAL_OBJECTIVE_VERIFIED",
        "disposition": "ORIGINAL_OPTIMALITY_VERIFIED"
        if new["lower"] == new["upper"]
        else "CERTIFIED_GAP_VERIFIED",
    }
