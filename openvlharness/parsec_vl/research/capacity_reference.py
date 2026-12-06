"""Independent physical CP and exact real satisfiability references."""

from ctypes import CDLL, c_char_p, c_void_p
from ctypes.util import find_library
from fractions import Fraction as Q
from math import inf, lcm

from .causal_capacity import verify_policy
from .normalform_model import normalize
from .progressive_model import separations


def fixed_physical(problem, *, seconds=1, mode="expected", D=None):
    """Cumulative CP-SAT with fixed observation execution, independent of resource cuts.

    Claims about the original require a fixed/dedicated backbone and the timed
    dispatch contract. Shared-resource flexible instances use a different arm.
    """
    from ortools.sat.python import cp_model as cp

    if not problem.dedicated() or problem.dispatch != "TIMED":
        return {"status": "UNSUPPORTED", "scope": "FIXED_BACKBONE_TIMED_ONLY"}
    g = problem.model
    n = normalize(g, relax_capacity=True)
    m, N = len(g.worlds), len(g.operations)
    ticks = lcm(
        *(
            Q(x).denominator
            for w in g.worlds
            for x in (*w.durations, *w.releases)
            if x is not None
        ),
        *(Q(x).denominator for x in (() if D is None else D)),
    )
    horizon = max(
        (int(r * ticks) for w in g.worlds for r in w.releases if r is not None),
        default=0,
    ) + sum(max(int(w.durations[i] * ticks) for w in g.worlds) for i in range(N))
    if horizon >= 2**45:
        return {"status": "UNSUPPORTED", "scope": "INTEGER_RANGE"}
    model = cp.CpModel()
    resources, demands = problem.physical_resources()
    starts = []
    paid = []
    ends = []
    T = []
    for w, world in enumerate(g.worlds):
        ss = [model.new_int_var(0, horizon, f"s{w}_{i}") for i in range(N)]
        yy = [model.new_bool_var(f"y{w}_{i}") for i in range(N)]
        ee = [s + int(p * ticks) for s, p in zip(ss, world.durations)]
        intervals = []
        for i, op in enumerate(g.operations):
            if i in world.required:
                model.add(yy[i] == 1)
            if i in g.backbone:
                model.add(ss[i] == int(n.backbone_starts[w][i] * ticks))
            release = world.releases[i]
            if release is None:
                model.add(yy[i] == 0)
            else:
                model.add(ss[i] >= int(release * ticks)).only_enforce_if(yy[i])
            for p in op.parents:
                model.add_implication(yy[i], yy[p])
                model.add(ss[i] >= ee[p]).only_enforce_if(yy[i])
                if world.outcomes[p] == "failed" and g.operations[p].must_succeed:
                    model.add(yy[i] == 0)
            for j, truth in op.guard:
                if world.outcomes[j] != truth:
                    if op.speculative:
                        model.add(ss[i] < ee[j]).only_enforce_if(yy[i])
                    else:
                        model.add(yy[i] == 0)
                elif not op.speculative:
                    model.add(ss[i] >= ee[j]).only_enforce_if(yy[i])
            if g.adoption == "adopted":
                for p in op.parents:
                    for j, truth in g.operations[p].guard:
                        if world.outcomes[j] != truth:
                            model.add(yy[i] == 0)
                        else:
                            model.add(ss[i] >= ee[j]).only_enforce_if(yy[i])
            intervals.append(
                model.new_optional_fixed_size_interval_var(
                    ss[i], int(world.durations[i] * ticks), yy[i], f"p{w}_{i}"
                )
            )
        for r, c in enumerate(resources):
            model.add_cumulative(intervals, [d[r] for d in demands], c)
        if g.budget is not None:
            for j, B in enumerate(g.budget):
                unit = lcm(
                    Q(B).denominator, *(Q(o.costs[j]).denominator for o in g.operations)
                )
                model.add(
                    sum(int(o.costs[j] * unit) * z for o, z in zip(g.operations, yy))
                    <= int(B * unit)
                )
        t = model.new_int_var(0, horizon, "completion" + str(w))
        model.add_max_equality(t, [ee[i] for i in world.required] or [0])
        if D is not None:
            model.add(t <= int(D[w] * ticks))
        T.append(t)
        starts.append(ss)
        paid.append(yy)
        ends.append(ee)
    delta = separations(n.residual)
    for w in range(m):
        for v in range(w):
            d = delta[w][v]
            for i in n.residual_index:
                if d == inf:
                    model.add(paid[w][i] == paid[v][i])
                    model.add(starts[w][i] == starts[v][i]).only_enforce_if(paid[w][i])
                elif d:
                    split = int(d * ticks)
                    before = model.new_bool_var(f"b{w}_{v}_{i}")
                    for u in (w, v):
                        model.add_implication(before, paid[u][i])
                        model.add(starts[u][i] < split).only_enforce_if(before)
                        model.add(starts[u][i] >= split).only_enforce_if(
                            [~before, paid[u][i]]
                        )
                    model.add(starts[w][i] == starts[v][i]).only_enforce_if(before)
    if mode == "robust":
        score = model.new_int_var(0, horizon, "worst")
        model.add_max_equality(score, T)
        model.minimize(score)
    else:
        nodes = [*T, *(z for row in paid for z in row)]
        weights = [
            *(p / Q(ticks) for p in g.mass()),
            *(p * g.penalty * o.costs[0] for p in g.mass() for o in g.operations),
        ]
        denominator = lcm(*(Q(x).denominator for x in weights))
        coef = [int(c * denominator) for c in weights]
        if sum(x * max(1, horizon) for x in coef) >= 2**60:
            return {"status": "UNSUPPORTED", "scope": "INTEGER_OBJECTIVE_RANGE"}
        model.minimize(sum(c * x for c, x in zip(coef, nodes)))
    solver = cp.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 1
    answer = solver.solve(model)
    if answer not in (cp.OPTIMAL, cp.FEASIBLE):
        return {
            "status": "INFEASIBLE_PROVEN" if answer == cp.INFEASIBLE else "TIME_LIMIT",
            "scope": "FIXED_BACKBONE_EXACT_GRID",
        }
    table = tuple(
        tuple(
            Q(solver.value(s), ticks) if solver.value(y) else inf
            for s, y in zip(row, marks)
        )
        for row, marks in zip(starts, paid)
    )
    actual = verify_policy(problem, table, mode=mode)
    return {
        "status": "EXACT_OPTIMAL" if answer == cp.OPTIMAL else "FEASIBLE_INCUMBENT",
        "value": actual["value"],
        "starts": table,
        "scope": "FIXED_BACKBONE_EXACT_GRID",
    }


def real_solver(script):
    """Invoke installed Z3's stable C SMT-LIB evaluator without a Python package."""
    path = find_library("z3") or "libz3.so.4"
    try:
        z3 = CDLL(path)
    except OSError:
        return "UNSUPPORTED"
    z3.Z3_mk_config.restype = c_void_p
    z3.Z3_mk_context.argtypes = [c_void_p]
    z3.Z3_mk_context.restype = c_void_p
    z3.Z3_del_config.argtypes = [c_void_p]
    z3.Z3_del_context.argtypes = [c_void_p]
    z3.Z3_eval_smtlib2_string.argtypes = [c_void_p, c_char_p]
    z3.Z3_eval_smtlib2_string.restype = c_char_p
    config = z3.Z3_mk_config()
    ctx = z3.Z3_mk_context(config)
    z3.Z3_del_config(config)
    try:
        return z3.Z3_eval_smtlib2_string(ctx, script.encode()).decode().strip().upper()
    finally:
        z3.Z3_del_context(ctx)


def token(x):
    x = Q(x)
    positive = (
        str(abs(x.numerator))
        if x.denominator == 1
        else f"(/ {abs(x.numerator)} {x.denominator})"
    )
    return f"(- {positive})" if x < 0 else positive


def symbolic_physical(
    problem, D, *, extra=(), capacities=True, flexible=False, timeout_ms=800
):
    """Exact real feasibility with explicit physical executions and observations."""
    g = problem.model
    n = normalize(g, relax_capacity=True)
    delta = separations(n.residual)
    resources, demands = problem.physical_resources()
    m, N = len(g.worlds), len(g.operations)
    smt = [f"(set-option :timeout {timeout_ms})", "(set-logic QF_LRA)"]

    def add(x):
        smt.append(f"(assert {x})")

    if flexible and (g.public_releases or problem.dispatch == "INFORMATION_EVENT"):
        return "UNSUPPORTED"

    def finish(w, i):
        return f"(+ s_{w}_{i} {token(g.worlds[w].durations[i])})"

    for w, world in enumerate(g.worlds):
        if not world.required and D[w] != inf and D[w] < 0:
            add("false")
        for i in range(N):
            smt.extend(
                (f"(declare-const s_{w}_{i} Real)", f"(declare-const y_{w}_{i} Bool)")
            )
        for i, op in enumerate(g.operations):
            s = f"s_{w}_{i}"
            y = f"y_{w}_{i}"
            p = token(world.durations[i])
            add(f"(>= {s} 0)")
            if i in world.required:
                add(y)
                if D[w] != inf:  # Phase 3: an unconstrained world has no deadline
                    add(f"(<= (+ {s} {p}) {token(D[w])})")
            if i in g.backbone and not flexible:
                add(f"(= {s} {token(n.backbone_starts[w][i])})")
            if flexible and problem.dispatch == "LOCAL_COMPLETION_EVENT":
                events = " ".join(
                    f"(and y_{w}_{j} (= {s} {finish(w, j)}))"
                    for j in range(N)
                    if j != i
                )
                add(f"(=> {y} (or (= {s} 0) {events}))")
            if world.releases[i] is None:
                add(f"(not {y})")
            else:
                add(f"(=> {y} (>= {s} {token(world.releases[i])}))")
            for parent in op.parents:
                j = f"s_{w}_{parent}"
                v = f"y_{w}_{parent}"
                d = token(world.durations[parent])
                add(f"(=> {y} (and {v} (>= {s} (+ {j} {d}))))")
                if (
                    world.outcomes[parent] == "failed"
                    and g.operations[parent].must_succeed
                ):
                    add(f"(not {y})")
            for j, label in op.guard:
                at = finish(w, j) if flexible else token(n.backbone_finish[w][j])
                if world.outcomes[j] != label:
                    add(f"(=> {y} (< {s} {at}))" if op.speculative else f"(not {y})")
                elif not op.speculative:
                    add(f"(=> {y} (>= {s} {at}))")
            if g.adoption == "adopted":
                for parent in op.parents:
                    for j, label in g.operations[parent].guard:
                        at = (
                            finish(w, j) if flexible else token(n.backbone_finish[w][j])
                        )
                        add(
                            f"(=> {y} (>= {s} {at}))"
                            if world.outcomes[j] == label
                            else f"(not {y})"
                        )
        if g.budget is not None:
            for r, c in enumerate(g.budget):
                terms = " ".join(
                    f"(ite y_{w}_{i} {token(o.costs[r])} 0)"
                    for i, o in enumerate(g.operations)
                )
                add(f"(<= (+ 0 {terms}) {token(c)})")
        if capacities:
            for k in range(N):
                for r, c in enumerate(resources):
                    parts = " ".join(
                        f"(ite (and y_{w}_{i} (<= s_{w}_{i} s_{w}_{k}) (< s_{w}_{k} (+ s_{w}_{i} {token(world.durations[i])}))) {p[r]} 0)"
                        for i, p in enumerate(demands)
                        if p[r]
                    )
                    if parts:
                        add(f"(=> y_{w}_{k} (<= (+ 0 {parts}) {c}))")
    for w in range(m):
        for v in range(w):
            if flexible:
                changed = [
                    (j, min(g.worlds[w].durations[j], g.worlds[v].durations[j]))
                    for j in g.backbone
                    if (g.worlds[w].durations[j], g.worlds[w].outcomes[j])
                    != (g.worlds[v].durations[j], g.worlds[v].outcomes[j])
                ]
                for i in range(N):
                    for a, b in ((w, v), (v, w)):
                        split = " ".join(
                            f"(and y_{a}_{j} y_{b}_{j} (= s_{a}_{j} s_{b}_{j}) "
                            f"(<= (+ s_{a}_{j} {token(d)}) s_{a}_{i}))"
                            for j, d in changed
                        )
                        match = f"(and y_{b}_{i} (= s_{a}_{i} s_{b}_{i}))"
                        add(f"(=> y_{a}_{i} (or {match} {split}))")
                continue
            t = delta[w][v]
            for i in n.residual_index:
                equal = f"(and y_{w}_{i} y_{v}_{i} (= s_{w}_{i} s_{v}_{i}))"
                trigger = (
                    f"(or y_{w}_{i} y_{v}_{i})"
                    if t == inf
                    else (
                        f"(or (and y_{w}_{i} (< s_{w}_{i} {token(t)})) (and y_{v}_{i} (< s_{v}_{i} {token(t)})))"
                    )
                )
                add(f"(=> {trigger} {equal})")
    for x in extra:
        add(x)
    return real_solver("\n".join((*smt, "(check-sat)")))
