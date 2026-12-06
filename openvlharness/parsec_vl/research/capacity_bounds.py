"""Necessary renewable-capacity bounds for physical contingent scheduling."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction as Q
from itertools import combinations, pairwise
from math import inf, lcm
from time import perf_counter

from .gated_tail_budget_certificate import fingerprint
from .normalform_bottleneck import affine_coefficients, expected, sweep_groups
from .normalform_model import BackboneModel, available, decode, normalize
from .progressive_certificate import verify_result
from .progressive_closure import solve as residual_expected
from .progressive_model import EXACT
from .tree_deadline import deadline, prepare_tree
from .tree_thresholds import grouped_thresholds
from .tree_thresholds import solve as scalar


@dataclass(frozen=True)
class CapacityProblem:
    model: BackboneModel
    capacities: tuple
    demands: tuple
    dispatch: str = "TIMED"

    def validate(self):
        errors = self.model.errors()
        if errors:
            raise ValueError(errors)
        if self.dispatch not in (
            "TIMED",
            "INFORMATION_EVENT",
            "LOCAL_COMPLETION_EVENT",
        ):
            raise ValueError("Unknown dispatch contract")
        if not self.capacities or any(
            type(c) is not int or c <= 0 for c in self.capacities
        ):
            raise ValueError("Resource capacities must be positive integers")
        if len(self.demands) != len(self.model.operations) or any(
            len(row) != len(self.capacities)
            or any(type(d) is not int or d < 0 for d in row)
            for row in self.demands
        ):
            raise ValueError("Invalid cumulative demands")

    def dedicated(self):
        """The physical backbone must fit and share no binding residual resource."""
        n = len(self.model.operations)
        H = self.model.backbone
        caps, demands = self.physical_resources()
        for j, c in enumerate(caps):
            back = sum(demands[i][j] for i in H)
            residual = sum(demands[i][j] for i in range(n) if i not in H)
            if back > c or back and residual and back + residual > c:
                return False
        return True

    def physical_resources(self):
        """Preserve all embedded worker and pool constraints in exact references."""
        if self.model.workers is None and self.model.capacities is None:
            return self.capacities, self.demands
        original = original_resources(self.model, self.dispatch)
        return (
            self.capacities + original.capacities,
            tuple(a + b for a, b in zip(self.demands, original.demands)),
        )


def original_resources(g, dispatch="LOCAL_COMPLETION_EVENT"):
    pools = g.capacities or ()
    caps = (*pools, *((g.workers,) if g.workers is not None else ()))
    demands = tuple(
        (
            *[int(op.pool == j) for j in range(len(pools))],
            *((1,) if g.workers is not None else ()),
        )
        for op in g.operations
    )
    return CapacityProblem(
        g,
        caps or (len(g.operations),),
        demands if caps else ((1,),) * len(g.operations),
        dispatch,
    )


def read_problem(raw):
    return CapacityProblem(
        decode(raw["model"]),
        tuple(raw["capacities"]),
        tuple(tuple(x) for x in raw["demands"]),
        raw.get("dispatch", "TIMED"),
    )


def signature(p, request):
    return fingerprint(
        {"schema": "capacity-v1", "model": asdict(p), "expected_query": request}
    )


def earliest(g, w):
    """Precedence-based physical starts, preserving original world-specific releases."""
    world = g.worlds[w]
    starts = []
    for i, op in enumerate(g.operations):
        starts.append(
            max(
                available(world.releases[i]),
                max((starts[j] + world.durations[j] for j in op.parents), default=0),
            )
        )
    return tuple(starts)


def physical_bounds(p, w):
    world = p.model.worlds[w]
    ready = earliest(p.model, w)
    path = max((ready[i] + world.durations[i] for i in world.required), default=0)
    energy = []
    strengthened = []
    for j, c in enumerate(p.capacities):
        jobs = [i for i in world.required if p.demands[i][j]]
        work = sum(p.demands[i][j] * world.durations[i] for i in jobs)
        energy.append(work / Q(c))
        for group, capacity in (
            (jobs, c),
            ([i for i in jobs if 2 * p.demands[i][j] > c], 1),
        ):
            if group:
                # Big jobs are mutually incompatible. Other jobs use energy.
                load = sum(
                    (p.demands[i][j] if capacity != 1 or group is jobs else 1)
                    * world.durations[i]
                    for i in group
                )
                strengthened.append(min(ready[i] for i in group) + load / Q(capacity))
    impossible = any(
        any(d > c for d, c in zip(p.demands[i], p.capacities)) for i in world.required
    )
    return {
        "critical_path": path,
        "energy": max(energy, default=0),
        "deterministic_lb": inf if impossible else max(path, *strengthened, 0),
    }


def perfect_world(p, w, *, seconds=0.4):
    """Direct deterministic cumulative optimization with the unrounded physical time grid."""
    from ortools.sat.python import cp_model

    world = p.model.worlds[w]
    base = physical_bounds(p, w)["deterministic_lb"]
    if base == inf:
        return {"status": "INFEASIBLE_PROVEN", "lower": inf}
    ids = sorted(world.required)
    if not ids:
        return {"status": "EXACT_OPTIMAL", "lower": 0, "upper": 0}
    scale = lcm(
        *(
            Q(x).denominator
            for i in ids
            for x in (world.durations[i], world.releases[i])
        )
    )
    h = sum(int(world.durations[i] * scale) for i in ids) + max(
        int(world.releases[i] * scale) for i in ids
    )
    if h >= 2**52:
        return {
            "status": "UNSUPPORTED",
            "lower": base,
            "reason": "integer-domain protection",
        }
    model = cp_model.CpModel()
    s, e, interval = {}, {}, {}
    for i in ids:
        t = int(world.durations[i] * scale)
        s[i] = model.new_int_var(int(world.releases[i] * scale), h - t, f"s{i}")
        e[i] = model.new_int_var(t, h, f"e{i}")
        interval[i] = model.new_interval_var(s[i], t, e[i], f"i{i}")
        for j in p.model.operations[i].parents:
            model.add(s[i] >= e[j])
    for r, c in enumerate(p.capacities):
        chosen = [i for i in ids if p.demands[i][r]]
        if chosen:
            model.add_cumulative(
                [interval[i] for i in chosen], [p.demands[i][r] for i in chosen], c
            )
    end = model.new_int_var(0, h, "evidence")
    model.add_max_equality(end, list(e.values()))
    model.minimize(end)
    ref = cp_model.CpSolver()
    ref.parameters.num_search_workers = 1
    ref.parameters.max_time_in_seconds = seconds
    status = ref.solve(model)
    if status == cp_model.OPTIMAL:
        return {
            "status": "EXACT_OPTIMAL",
            "lower": Q(ref.value(end), scale),
            "upper": Q(ref.value(end), scale),
            "starts": tuple((i, Q(ref.value(s[i]), scale)) for i in ids),
        }
    if status == cp_model.INFEASIBLE:
        # Positive static capacities and no upper deadlines imply a serial schedule.
        raise AssertionError(
            "Independent deterministic reference rejected proven serial feasibility"
        )
    if status == cp_model.FEASIBLE:
        return {
            "status": "FEASIBLE_INCUMBENT",
            "lower": base,
            "upper": Q(ref.value(end), scale),
        }
    return {
        "status": "TIME_LIMIT" if status == cp_model.UNKNOWN else "UNKNOWN",
        "lower": base,
    }


def minimum_overlap(e, q, p, a, b):
    if p <= 0 or e > q or a >= b:
        raise ValueError("Invalid job or interval")
    return max(0, min(p, b - a, e + p - a, b - q))


def mandatory_tail(g, w):
    world = g.worlds[w]
    tails = [0] * len(g.operations)
    for i in sorted(world.required, reverse=True):
        ends = max(tails[i], world.durations[i])
        tails[i] = ends
        for j in g.operations[i].parents:
            tails[j] = max(tails[j], ends + world.durations[j])
    return tails


def windows(problem, tree, D, level):
    """Return original physical windows implied by a fixed target.

    Causal emulation retains the actual starts of surviving residual identities.
    Therefore its greatest-table upper bounds apply to those starts even when
    the original backbone is itself delayed by contention.
    """
    g = problem.model
    necessary = deadline(tree, D)
    if necessary["status"] != "FEASIBLE":
        return necessary["status"], ()
    rows = []
    for w, world in enumerate(g.worlds):
        tail = mandatory_tail(g, w)
        early = earliest(g, w)
        chosen = (
            world.required if level == "mandatory" else necessary["actual"]["paid"][w]
        )
        q = necessary["original_starts"][w]
        limits = []
        for i in sorted(chosen):
            if i in g.backbone or level == "mandatory":
                latest = D[w] - tail[i]
            elif level == "acquisition":
                latest = (
                    D[w] - tail[i]
                    if i in world.required
                    else max(D) - world.durations[i]
                )
            else:
                latest = q[i]
            # A dedicated verified backbone has a fixed planned use only when
            # starts are enforced by the original contract. Always use safe
            # original earliest/latest windows, including shared resources.
            limits.append((i, early[i], latest, world.durations[i], problem.demands[i]))
        rows.append(tuple(limits))
    return "FEASIBLE", tuple(rows)


def interval_candidates(row, D, exhaustive=False):
    finite = [(e, q, p) for _, e, q, p, _ in row if e != inf and q != inf]
    dates = sorted({0, D, *(v for e, q, p in finite for v in (e, e + p, q, q + p))})
    if exhaustive:
        return combinations(dates, 2)
    # A bounded subset: complete over all start/end events for mandatory
    # common parts, with anchor intervals for non-common energetic terms.
    return sorted(
        {
            *pairwise(dates),
            *((0, b) for b in dates if b > 0),
            *((min(e, q), max(e + p, q + p)) for e, q, p in finite if e <= q),
            *((q, e + p) for e, q, p in finite if q < e + p),
        }
    )


def energy_query(problem, tree, D, *, level="temporal", exhaustive=False):
    if level not in ("mandatory", "acquisition", "temporal"):
        raise ValueError("Unknown resource reasoning level")
    D = tuple(D)
    status, rows = windows(problem, tree, D, level)
    if status != "FEASIBLE":
        return {"status": status}
    tested = 0
    for w, row in enumerate(rows):
        for i, e, q, p, demands in row:
            if e > q or any(d > c for d, c in zip(demands, problem.capacities)):
                return {
                    "status": "INFEASIBLE_WINDOW",
                    "world": w,
                    "operation": i,
                    "window": (e, q),
                    "demands": demands,
                }
        for a, b in interval_candidates(row, D[w], exhaustive=exhaustive):
            for r, cap in enumerate(problem.capacities):
                tested += 1
                overlaps = tuple(
                    (i, minimum_overlap(e, q, p, a, b) * d[r] if q != inf else 0)
                    for i, e, q, p, d in row
                )
                use = sum(x for _, x in overlaps)
                budget = cap * (b - a)
                if use > budget:
                    request = {
                        "deadlines": D,
                        "level": level,
                        "dispatch": problem.dispatch,
                    }
                    return {
                        "status": "COMPULSORY_INTERVAL_INFEASIBLE",
                        "binding": signature(problem, request),
                        "query": request,
                        "world": w,
                        "resource": r,
                        "interval": (a, b),
                        "jobs": row,
                        "overlaps": overlaps,
                        "required_energy": use,
                        "available_energy": budget,
                        "tested": tested,
                        "scope": "ORIGINAL_RESIDUAL_START_PRESERVING_EMULATION",
                    }
    return {
        "status": "NO_NECESSARY_VIOLATION",
        "tested": tested,
        "forced_cells": sum(map(len, rows)),
    }


def verify_interval(problem, expected_deadlines, certificate, *, level="temporal"):
    """Regenerate backward bounds with the previous independent propagation path."""
    from .normalform_model import oracle

    problem.validate()
    D = tuple(expected_deadlines)
    request = {"deadlines": D, "level": level, "dispatch": problem.dispatch}
    if certificate.get("scope") != "ORIGINAL_RESIDUAL_START_PRESERVING_EMULATION" or (
        certificate.get("query"),
        certificate.get("binding"),
        certificate.get("status"),
    ) != (request, signature(problem, request), "COMPULSORY_INTERVAL_INFEASIBLE"):
        raise ValueError("Compulsory certificate differs from expected query or scope")
    g = problem.model
    n = normalize(g, relax_capacity=True)
    result = oracle(n, D, method="propagation")
    if result["status"] != "FEASIBLE":
        raise ValueError(
            "Compulsory witness must correspond to a relaxed-feasible vector"
        )
    w, r = certificate["world"], certificate["resource"]
    if not 0 <= w < len(g.worlds) or not 0 <= r < len(problem.capacities):
        raise ValueError("Unknown world or pool")
    a, b = certificate["interval"]
    if type(a) not in EXACT or type(b) not in EXACT or not 0 <= a < b:
        raise ValueError("Invalid resource interval")
    world = g.worlds[w]
    ancestors = earliest(g, w)
    tail = mandatory_tail(g, w)
    jobs = []
    details = []
    for i in (
        sorted(world.required) if level == "mandatory" else result["actual"]["paid"][w]
    ):
        e, p = ancestors[i], world.durations[i]
        if (
            i in g.backbone
            or level == "mandatory"
            or level == "acquisition"
            and i in world.required
        ):
            q = D[w] - tail[i]
        else:
            q = (
                max(D) - p
                if level == "acquisition"
                else result["original_starts"][w][i]
            )
        demand = problem.demands[i]
        jobs.append((i, e, q, p, demand))
        if e > q or e == inf:
            raise ValueError("No valid job window")
        # Overlap as a function of start is unimodal, so check only its endpoints.
        direct = (
            min(max(0, min(b, s + p) - max(a, s)) for s in (e, q)) if q != inf else 0
        )
        details.append((i, direct * demand[r]))
    required = sum(x for _, x in details)
    capacity = problem.capacities[r] * (b - a)
    if (tuple(jobs), tuple(details), required, capacity) != (
        certificate["jobs"],
        certificate["overlaps"],
        certificate["required_energy"],
        certificate["available_energy"],
    ) or required <= capacity:
        raise ValueError(
            "Incorrect compulsory windows, arithmetic or absence of strict violation"
        )
    return "COMPULSORY_INTERVAL_INFEASIBILITY_VERIFIED"


def objective(problem, finishes, cost, mode, offset=None, slope=None):
    """Delegate to the single authoritative objective contract (Phase 2 repair)."""
    from .capacity_objective import evaluate, validate

    g = problem.model
    contract = validate({"objective": mode, "offset": offset, "slope": slope}, g)
    return evaluate(contract, g, tuple(finishes), tuple((c,) for c in cost))


def optimize_floors(problem, tree, floors, mode, offset=None, slope=None):
    """Exact augmented-deadline objective for scalar modes; verified cut for expected."""
    g = problem.model
    if inf in floors:
        return {"status": "INFEASIBLE_PROVEN"}
    if mode in ("expected", "mean") and (offset is not None or slope is not None):
        raise ValueError("AFFINE_COEFFICIENTS_NOT_PART_OF_EXPECTED_OBJECTIVE")
    if mode in ("expected", "mean"):
        penalty = g.penalty if mode == "expected" else 0
        n = normalize(g, relax_capacity=True)
        residual = replace(n.residual, backbone_floors=floors, penalty=penalty)
        r = residual_expected(residual)
        if "starts" not in r:
            return {"status": r["status"]}
        checked = verify_result(residual, r, require_proof=False)
        return {
            "status": "LOWER_BOUND_VERIFIED",
            "value": checked["verified_lower"] + penalty * n.backbone_charge[0],
            "exact_augmented_relaxation": checked["verified_lower"] == r["upper"],
        }
    a, b = affine_coefficients(len(g.worlds), offset, slope)
    tightened = replace(tree, floors=tuple(floors))
    first, groups = grouped_thresholds(tightened, a, b)

    def reconstruct(D):
        row = deadline(tree, D)
        row["actual"]["completion"] = tuple(
            map(max, zip(row["actual"]["completion"], floors))
        )
        return row

    out = sweep_groups(
        tree.normalized,
        floors,
        first,
        groups,
        a,
        b,
        mode,
        True,
        reconstruct,
        {},
        perf_counter(),
    )
    return {
        "status": out["status"],
        "value": out.get("objective"),
        "frontier": out["frontier"],
    }


def lower_bounds(problem, *, mode="expected", offset=None, slope=None, cp_seconds=0.2):
    from .capacity_objective import validate

    problem.validate()
    g = problem.model
    contract = validate({"objective": mode, "offset": offset, "slope": slope}, g)
    offset, slope = contract.offset, contract.slope
    prepared = prepare_tree(g, relax_capacity=True)
    local = tuple(physical_bounds(problem, w) for w in range(len(g.worlds)))
    pi = tuple(
        perfect_world(problem, w, seconds=cp_seconds)
        if cp_seconds
        else {"status": "CERTIFIED_LOWER_BOUND", "lower": row["deterministic_lb"]}
        for w, row in enumerate(local)
    )
    if any(v["lower"] == inf for v in pi):
        return {"status": "INFEASIBLE_PROVEN", "pi": pi}
    mandatory = tuple(g.charge(world.required)[0] for world in g.worlds)
    normal = (
        expected(
            normalize(
                replace(g, penalty=0 if mode == "mean" else g.penalty),
                relax_capacity=True,
            )
        )
        if mode in ("expected", "mean")
        else scalar(prepared, objective=mode, offset=offset, slope=slope)
    )
    base = normal.get("lower", normal.get("objective"))
    best_pi = tuple(row["lower"] for row in pi)
    value = lambda ts: objective(problem, tuple(ts), mandatory, mode, offset, slope)
    if base is None:
        return {"status": normal["status"], "pi": pi, "local": local}
    ordinary = value(best_pi)
    energy = value(row["energy"] for row in local)
    floors = tuple(map(max, zip(best_pi, prepared.floors)))
    combined = optimize_floors(problem, prepared, floors, mode, offset, slope)
    return {
        "status": "LOWER_BOUND_VERIFIED",
        "normal": base,
        "energy": energy,
        "perfect_capacity": ordinary,
        "simple": max(base, ordinary),
        "combined": max(base, ordinary, combined.get("value", base)),
        "augmented": combined,
        "per_world": pi,
        "local": local,
        "floors": floors,
        "binding": signature(problem, contract.query()),
    }


def common_part_bound(problem, selected, offset, slope):
    """Necessary scalar bound from the load immediately left of an anchor.

    A forced job with earliest finish at least the anchor and a latest start
    strictly below it occupies an interval immediately to its left.
    """
    g = problem.model
    bound = -inf
    for w, world in enumerate(g.worlds):
        early = earliest(g, w)
        tail = mandatory_tail(g, w)
        ends = {i: early[i] + world.durations[i] for i in selected[w]}
        # Use a bounded anchor subset, fixed independently of scheduler outputs.
        anchors = sorted(set(ends.values()) - {inf})[:12]
        for r, capacity in enumerate(problem.capacities):
            pool = [i for i in selected[w] if problem.demands[i][r]]
            for t in anchors:
                limits = [
                    (
                        (t + tail[i] - offset[w]) / Q(slope[w])
                        if i in world.required
                        else min(
                            (t + world.durations[i] - a) / Q(b)
                            for a, b in zip(offset, slope)
                        ),
                        problem.demands[i][r],
                    )
                    for i in pool
                    if ends[i] >= t
                ]
                remaining = sum(d for _, d in limits)
                for date, demand in sorted(limits):
                    if remaining <= capacity:
                        break
                    bound = max(bound, date)
                    remaining -= demand
    return bound


def resource_frontier(problem, tree, floors, *, mode="robust", offset=None, slope=None):
    """Exact optimization of necessary energy and selected common-part inequalities.

    Every forced residual finishes by the maximum target date. Work required in
    that world (including its backbone) is also complete by that date.
    """
    g = problem.model
    n = tree.normalized
    if mode not in ("robust", "affine_charge", "lex"):
        raise ValueError("Scalar resource frontier requires a scalar objective")
    a, b = affine_coefficients(len(g.worlds), offset, slope)
    if inf in floors:
        return {"status": "INFEASIBLE_PROVEN", "candidates": ()}
    augmented = optimize_floors(problem, tree, floors, mode, a, b)
    if augmented.get("value") is None:
        return {"status": augmented["status"], "candidates": ()}
    first, groups = grouped_thresholds(replace(tree, floors=floors), a, b)
    selected = [set(n.residual.essential(w)) for w in range(len(g.worlds))]
    for _, ids in groups:
        for w, i in ids:
            selected[w].add(i)
    load = [
        [
            sum(
                problem.demands[i][r] * world.durations[i]
                for i in (g.backbone | {n.residual_index[j] for j in selected[w]})
            )
            for r in range(len(problem.capacities))
        ]
        for w, world in enumerate(g.worlds)
    ]
    physical = [g.backbone | {n.residual_index[j] for j in row} for row in selected]
    probe_interaction = len(g.worlds) <= 8 and len(g.operations) <= 32
    series = []
    best = None
    for idx, point in enumerate(augmented["frontier"]):
        for w, i in point["removed"]:
            original = n.residual_index[i]
            physical[w] = physical[w] - {original}
            for r, demand in enumerate(problem.demands[original]):
                load[w][r] -= demand * g.worlds[w].durations[original]
        if not point["affordable"]:
            continue
        energy = max(t / Q(c) for row in load for t, c in zip(row, problem.capacities))
        bound = min((energy - x) / Q(y) for x, y in zip(a, b))
        overlap = (
            common_part_bound(problem, physical, a, b) if probe_interaction else -inf
        )
        candidate = max(point["scalar"], bound, overlap)
        next_date = (
            augmented["frontier"][idx + 1]["scalar"]
            if idx + 1 < len(augmented["frontier"])
            else inf
        )
        accepted = candidate < next_date
        charge = point["charge"]
        score = (
            (candidate, charge)
            if mode == "lex"
            else candidate + g.penalty * charge
            if mode == "affine_charge"
            else candidate
        )
        series.append(
            {
                "from": point["scalar"],
                "until": next_date,
                "energy": energy,
                "common_part_threshold": overlap if overlap != -inf else None,
                "candidate": candidate,
                "accepted": accepted,
                "charge": charge,
                "score": score,
            }
        )
        if accepted:
            best = (score, candidate) if best is None else min(best, (score, candidate))
    return {
        "status": "LOWER_BOUND_VERIFIED" if best else "INFEASIBLE_PROVEN",
        "value": best[0] if best else None,
        "scalar": best[1] if best else None,
        "candidates": tuple(series),
        "floor": first,
    }
