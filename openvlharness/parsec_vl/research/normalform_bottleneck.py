"""Exact affine deadline sweep, scalar resource frontier and certificate audit."""

from dataclasses import asdict, replace
from fractions import Fraction as Q
from math import inf
from time import perf_counter

from .gated_tail_budget_certificate import fingerprint
from .normalform_model import normalize, oracle, replay, restore
from .progressive_certificate import (
    independently_enumerate,
    structural_data,
    verify_result,
)
from .progressive_closure import solve as expected_residual
from .progressive_model import EXACT, fits
from .progressive_oracle import prepare


class MaxSpend:
    """Indexed decreasing-key max heap, at most one entry per realized world."""

    def __init__(self, costs, coordinate):
        self.costs = costs
        self.coordinate = coordinate
        self.heap = sorted(
            range(len(costs)), key=lambda w: costs[w][coordinate], reverse=True
        )
        self.index = [0] * len(costs)
        for i, w in enumerate(self.heap):
            self.index[w] = i

    def update(self, w):
        position = self.index[w]
        heap, values, j = self.heap, self.costs, self.coordinate
        while 2 * position + 1 < len(heap):
            child = 2 * position + 1
            if (
                child + 1 < len(heap)
                and values[heap[child + 1]][j] > values[heap[child]][j]
            ):
                child += 1
            v = heap[child]
            if values[v][j] <= values[w][j]:
                break
            heap[position] = v
            self.index[v] = position
            position = child
        heap[position] = w
        self.index[w] = position

    def maximum(self):
        return self.costs[self.heap[0]][self.coordinate]


def affine_coefficients(m, offset=None, slope=None):
    a = (0,) * m if offset is None else tuple(offset)
    b = (1,) * m if slope is None else tuple(slope)
    if (
        len(a) != m
        or len(b) != m
        or any(type(x) not in EXACT for x in (*a, *b))
        or any(x <= 0 for x in b)
    ):
        raise ValueError("Invalid rational affine objective")
    return a, b


def model_binding(n):
    return {
        "version": "mandatory-backbone-v2",
        "original_sha256": fingerprint(asdict(n.original)),
        "normalized_sha256": fingerprint(asdict(n)),
        "objective_time": "EVIDENCE_READY",
        "dispatch": "TIMED",
        "capacity": "RELAXED" if n.relaxation else "PHYSICAL",
    }


def threshold_groups(s, a, b):
    model = s.model
    removable = {}
    for w, world in enumerate(model.worlds):
        for i in world.required:
            tail = s.tails[w][i]
            for v, split in enumerate(s.separation[w]):
                if i not in model.essential(v):
                    t = (tail + split - a[w]) / Q(b[w]) if split != inf else inf
                    removable[v, i] = max(t, removable.get((v, i), -inf))
    first = max((x - y) / Q(z) for x, y, z in zip(s.floors, a, b))
    groups = {}
    for key, t in removable.items():
        if t > first:
            groups.setdefault(t, []).append(key)
    return first, tuple((t, tuple(sorted(ops))) for t, ops in sorted(groups.items()))


def sweep(
    n, *, offset=None, slope=None, objective="robust", frontier=True, prepared=None
):
    started = perf_counter()
    s = prepare(n.residual) if prepared is None else prepared
    if s.model != n.residual:
        raise ValueError("Sweep data belongs to a different original residual instance")
    if objective not in ("robust", "affine_charge", "lex"):
        return {"status": "INVALID_INPUT", "reason": "UNKNOWN_OBJECTIVE"}
    try:
        a, b = affine_coefficients(len(n.original.worlds), offset, slope)
    except ValueError as error:
        return {"status": "INVALID_INPUT", "reason": str(error)}
    if inf in s.floors:
        return {"status": "INFEASIBLE_PHYSICAL", "floors": s.floors}
    prepared_at = perf_counter()
    first, groups = threshold_groups(s, a, b)
    grouped_at = perf_counter()
    return sweep_groups(
        n,
        s.floors,
        first,
        groups,
        a,
        b,
        objective,
        frontier,
        lambda d: oracle(n, d, structure=s),
        s.timings
        | {"prepare_s": prepared_at - started, "threshold_s": grouped_at - prepared_at},
        started,
    )


def sweep_groups(
    n, floors, first, groups, a, b, objective, frontier, reconstruct, timings, started
):
    """Common expenditure sweep, independent of the threshold representation."""
    if any(t == inf for t, _ in groups):
        raise AssertionError(
            "Permanent acquisitions belong to essential terminal initial sets"
        )
    grouped_at = perf_counter()
    model = n.residual
    total_budget = n.original.budget
    d = len(n.backbone_charge)
    spent = [list(n.backbone_charge) for _ in model.worlds]
    original_cost = [set(model.essential(w)) for w in range(len(model.worlds))]
    for _, pairs in groups:
        for w, i in pairs:
            original_cost[w].add(i)
    for w, selected in enumerate(original_cost):
        for j, c in enumerate(model.charge(selected)):
            spent[w][j] += c
    prob = model.mass()
    expected = sum(p * c[0] for p, c in zip(prob, spent))
    bad = (
        0
        if total_budget is None
        else sum(v > c for row in spent for v, c in zip(row, total_budget))
    )
    heaps = [MaxSpend(spent, j) for j in range(d)] if frontier else []
    rows = []
    best = None
    for t, pairs in ((first, ()), *groups):
        for w, i in pairs:
            costs = model.operations[i].costs
            expected -= prob[w] * costs[0]
            for j, c in enumerate(costs):
                if total_budget is not None:
                    bad -= spent[w][j] > total_budget[j]
                spent[w][j] -= c
                if total_budget is not None:
                    bad += spent[w][j] > total_budget[j]
                if heaps and c:
                    heaps[j].update(w)
        value = (
            (t, expected)
            if objective == "lex"
            else t + n.original.penalty * expected
            if objective == "affine_charge"
            else t
        )
        if frontier:
            rows.append(
                {
                    "scalar": t,
                    "charge": expected,
                    "minimum_total_budget": tuple(h.maximum() for h in heaps),
                    "removed": pairs,
                    "violated_cap_cells": bad,
                    "affordable": bad == 0,
                }
            )
        if bad == 0 and (best is None or value < best[0]):
            best = (value, t)
            if not frontier and objective in ("robust", "lex"):
                break
    solved_at = perf_counter()
    base = {
        "model_binding": model_binding(n),
        "objective_type": objective,
        "floor": first,
        "floors": floors,
        "breakpoints": len(groups),
        "removed_acquisitions": sum(len(p) for _, p in groups),
        "initial_paid": tuple(tuple(sorted(r)) for r in original_cost),
        "permanent_extra": tuple(
            tuple(sorted(model.essential(w) - world.required))
            for w, world in enumerate(model.worlds)
        ),
        "offset": a,
        "slope": b,
        "frontier": rows,
        "contract": "TIMED",
        "timings": timings | {"updates_s": solved_at - grouped_at},
    }
    if best is None:
        return base | {"status": "INFEASIBLE_BUDGET"}
    answer, scalar = best
    r = reconstruct(tuple(u + v * scalar for u, v in zip(a, b)))
    if r["status"] != "FEASIBLE":
        raise AssertionError("Sweep produced an infeasible cap")
    actual = r["actual"]
    t = max((x - y) / Q(z) for x, y, z in zip(actual["completion"], a, b))
    charge = actual["expected_charge"]
    operational = (
        (t, charge)
        if objective == "lex"
        else t + n.original.penalty * charge
        if objective == "affine_charge"
        else t
    )
    if operational != answer:
        raise AssertionError("Sweep score differs from actual operational objective")
    return base | {
        "status": "OPTIMAL",
        "objective_type": objective,
        "objective": operational,
        "scalar": scalar,
        "selected": r,
        "timings": base["timings"]
        | {
            "reconstruction_s": perf_counter() - solved_at,
            "total_s": perf_counter() - started,
        },
    }


def scan(n, offset=None, slope=None, *, objective="affine_charge"):
    """Matched nonincremental reference solving propagated deadlines at each scalar."""
    s = prepare(n.residual)
    a, b = affine_coefficients(len(s.floors), offset, slope)
    if inf in s.floors:
        return {"status": "INFEASIBLE_PHYSICAL"}
    first = max((f - x) / Q(y) for f, x, y in zip(s.floors, a, b))
    times = {first}
    g = s.model
    for w, world in enumerate(g.worlds):
        for i in world.required:
            for v in range(len(g.worlds)):
                split = s.separation[w][v]
                if split != inf and i not in g.essential(v):
                    t = (s.tails[w][i] + split - a[w]) / Q(b[w])
                    if t >= first:
                        times.add(t)
    best = None
    tested = 0
    # Evaluate even redundant target-world thresholds. This is a simple upper envelope of the same candidates.
    for t in sorted(times):
        D = tuple(x + t * y for x, y in zip(a, b))
        r = oracle(n, D, method="propagation", structure=s)
        tested += 1
        if r["status"] != "FEASIBLE":
            continue
        charge = r["actual"]["expected_charge"]
        actual = max((c - x) / Q(y) for c, x, y in zip(r["actual"]["completion"], a, b))
        value = (
            (actual, charge)
            if objective == "lex"
            else actual + n.original.penalty * charge
            if objective == "affine_charge"
            else actual
        )
        best = value if best is None else min(value, best)
    return {
        "status": "OPTIMAL" if best is not None else "INFEASIBLE_BUDGET",
        "objective": best,
        "scalars": tested,
    }


def verify_sweep(n, row, *, comprehensive=True):
    """Independent propagated verification of every original removal and chosen value."""
    if comprehensive not in (False, True, "threshold"):
        raise ValueError("Unknown verification scope")
    if row["status"] not in ("OPTIMAL", "INFEASIBLE_PHYSICAL", "INFEASIBLE_BUDGET"):
        raise ValueError("Unknown sweep status")
    if "model_binding" in row and row["model_binding"] != model_binding(n):
        raise ValueError("Different original or normalized model")
    if (
        comprehensive
        and normalize(
            n.original, information=n.information, relax_capacity=n.relaxation
        )
        != n
    ):
        raise ValueError("Original instance implies a different normalization")
    if row["status"] == "INFEASIBLE_PHYSICAL":
        if inf not in structural_data(n.residual)["floors"]:
            raise ValueError("Spurious physical infeasibility")
        return "INFEASIBILITY_VERIFIED"
    data = structural_data(n.residual)
    a, b = affine_coefficients(len(n.original.worlds), row["offset"], row["slope"])
    mode = row.get("objective_type", "robust")
    if mode not in ("robust", "affine_charge", "lex"):
        raise ValueError("Invalid objective contract")
    if not comprehensive and row["status"] != "OPTIMAL":
        raise ValueError("Budget infeasibility requires a complete argument")
    first = max((f - x) / Q(y) for f, x, y in zip(data["floors"], a, b))
    if row["floor"] != first or row["floors"] != data["floors"]:
        raise ValueError("Scalar physical floor differs")
    m = len(n.original.worlds)
    removed = {}
    for v in range(m):
        for i in range(len(n.residual.operations)):
            if i in n.residual.essential(v):
                continue
            limits = [
                (data["tails"][w][i] + data["separation"][v][w] - a[w]) / Q(b[w])
                for w in range(m)
                if data["tails"][w][i] is not None
            ]
            if limits and max(limits) > first:
                removed.setdefault(max(limits), []).append((v, i))
    expected = (
        (first, ()),
        *((t, tuple(sorted(v))) for t, v in sorted(removed.items())),
    )
    if (
        len(removed) != row["breakpoints"]
        or sum(map(len, removed.values())) != row["removed_acquisitions"]
    ):
        raise ValueError("Incomplete removal thresholds")
    if comprehensive:
        if len(row["frontier"]) != len(expected):
            raise ValueError("Incomplete scalar frontier")
        initial = None
        for f, (t, group) in zip(row["frontier"], expected):
            if (f["scalar"], f["removed"]) != (t, group):
                raise ValueError("Incorrect grouped threshold")
            if comprehensive == "threshold":
                paid = [set(n.residual.essential(v)) for v in range(m)]
                for future, pairs in removed.items():
                    if future > t:
                        for v, i in pairs:
                            paid[v].add(i)
                world_spend = tuple(
                    tuple(
                        x + y for x, y in zip(n.backbone_charge, n.residual.charge(P))
                    )
                    for P in paid
                )
                charge = sum(p * c[0] for p, c in zip(n.original.mass(), world_spend))
                budget = tuple(map(max, zip(*world_spend)))
                actual_paid = tuple(tuple(sorted(P)) for P in paid)
            else:
                d = tuple(x + t * y for x, y in zip(a, b))
                ref = oracle(n, d, method="propagation")
                world_spend = ref["actual"]["spend"]
                charge = ref["actual"]["expected_charge"]
                budget = ref["minimum_total_budget"]
                actual_paid = ref["paid"]
            if (budget, charge, fits(budget, n.original.budget)) != (
                f["minimum_total_budget"],
                f["charge"],
                f["affordable"],
            ):
                raise ValueError("Frontier spending or feasibility mismatch")
            bad = (
                0
                if n.original.budget is None
                else sum(
                    a > b for row in world_spend for a, b in zip(row, n.original.budget)
                )
            )
            if bad != f["violated_cap_cells"]:
                raise ValueError("Wrong number of violated path caps")
            if initial is None:
                initial = actual_paid
        if initial != row["initial_paid"]:
            raise ValueError("Incorrect initial least acquisitions")
    permanent = tuple(
        tuple(sorted(n.residual.essential(w) - v.required))
        for w, v in enumerate(n.residual.worlds)
    )
    if row["permanent_extra"] != permanent:
        raise ValueError("Incorrect terminal commitment")
    if row["status"] == "OPTIMAL":
        physical = replay(
            n.original,
            row["selected"]["original_starts"],
            check_capacity=not n.relaxation,
            information=n.information,
        )
        obj = max((t - x) / Q(y) for t, x, y in zip(physical["completion"], a, b))
        if mode == "affine_charge":
            obj += n.original.penalty * physical["expected_charge"]
        elif mode == "lex":
            obj = (obj, physical["expected_charge"])
        if obj != row["objective"] or physical != row["selected"]["actual"]:
            raise ValueError(
                "Claimed selected objective or original physical schedule differs"
            )
        if not comprehensive:
            return "FEASIBILITY_AND_OBJECTIVE_VERIFIED"
        selected = oracle(n, tuple(x + row["scalar"] * y for x, y in zip(a, b)))
        fields = ("starts", "original_starts", "minimum_total_budget", "paid", "status")
        if any(selected.get(key) != row["selected"].get(key) for key in fields):
            raise ValueError(
                "Selected physical schedule is not the claimed greatest table"
            )
    if comprehensive:
        values = []
        for f in row["frontier"]:
            if f["affordable"]:
                t, c = f["scalar"], f["charge"]
                score = (
                    (t, c)
                    if mode == "lex"
                    else t + n.original.penalty * c
                    if mode == "affine_charge"
                    else t
                )
                values.append((score, t))
        if (
            (not values) != (row["status"] == "INFEASIBLE_BUDGET")
            or values
            and min(values) != (row["objective"], row["scalar"])
        ):
            raise ValueError("Whole frontier contradicts reported optimum")
    return (
        "OPTIMALITY_PROVED" if row["status"] == "OPTIMAL" else "INFEASIBILITY_VERIFIED"
    )


def expected(n, *, method="auto", **limits):
    if n.residual.budget is not None and any(x < 0 for x in n.residual.budget):
        return {"status": "INFEASIBLE_BUDGET"}
    row = expected_residual(n.residual, method=method, **limits)
    if "starts" not in row:
        return row
    original = restore(n, row["starts"])
    metrics = replay(
        n.original, original, check_capacity=not n.relaxation, information=n.information
    )
    extra = n.original.penalty * n.backbone_charge[0]
    if metrics["objective"] != row["upper"] + extra:
        raise AssertionError("Backbone charge or evidence reconstruction differs")
    return {
        "model_binding": model_binding(n),
        "status": row["status"],
        "objective": metrics["objective"],
        "lower": row["verified_lower"] + extra,
        "metrics": metrics,
        "starts": original,
        "residual": row,
    }


def certify_expected(n, row, *, independent=None):
    """Proof by exact cut match, or independent uncompressed enumeration."""
    if row["status"] != "OPTIMAL":
        raise ValueError(
            "Only exact normalized optima support the historical certificate"
        )
    if "model_binding" in row and row["model_binding"] != model_binding(n):
        raise ValueError("Different original or normalized model")
    if (
        normalize(n.original, information=n.information, relax_capacity=n.relaxation)
        != n
    ):
        raise ValueError("Original instance implies a different normalization")
    proof = row["residual"]
    starts = restore(n, proof["starts"])
    actual = replay(
        n.original, starts, check_capacity=not n.relaxation, information=n.information
    )
    if (
        row["starts"] != starts
        or row["metrics"] != actual
        or row["objective"] != actual["objective"]
    ):
        raise ValueError(
            "Original starts, expenditure or objective differ from the residual proof"
        )
    extra = n.original.penalty * n.backbone_charge[0]
    if proof["verified_lower"] + extra != actual["objective"]:
        data = structural_data(n.residual)
        rebuilt, _ = independently_enumerate(n.residual, data)
        if rebuilt is None:
            raise ValueError(
                "The independently enumerable proof exceeds its bounded verification cap"
            )
        checked = rebuilt + extra
        if independent is not None and independent != checked:
            raise ValueError(
                "Trusted reference result disagrees with independent enumeration"
            )
        independent = checked
    answer = verify_result(
        n.residual,
        row["residual"],
        independent=None if independent is None else independent - extra,
    )
    if independent is not None and independent != row["objective"]:
        raise ValueError("Independent optimum differs")
    if row["lower"] != answer["verified_lower"] + extra:
        raise ValueError("Original certified lower bound differs")
    return answer | {
        "residual_verified_lower": answer["verified_lower"],
        "verified_lower": answer["verified_lower"] + extra,
        "original_objective": actual["objective"],
        "model_binding": model_binding(n),
    }


def critical_budgets(g, *, offsets=None, slopes=None):
    n = normalize(replace(g, budget=None, penalty=0))
    p = normalize(replace(g, budget=None, penalty=0), information="perfect")
    a, b = affine_coefficients(len(g.worlds), offsets, slopes)
    pi = prepare(p.residual).floors
    if inf in pi:
        return {"status": "INFEASIBLE_PERFECT_PHYSICALLY"}
    t = max((v - x) / Q(y) for v, x, y in zip(pi, a, b))
    result = {
        k: oracle(n, D)
        for k, D in (
            ("expected", pi),
            ("robust", (max(pi),) * len(pi)),
            ("affine", tuple(x + t * y for x, y in zip(a, b))),
        )
    }
    return {
        "status": "EXACT",
        "PI_deadlines": pi,
        "normalized_floors": prepare(n.residual).floors,
        "release_observable": n.release_observable,
        "critical": {k: v.get("minimum_total_budget") for k, v in result.items()},
        "physical": {
            k: v["status"] != "INFEASIBLE_PHYSICAL" for k, v in result.items()
        },
    }
