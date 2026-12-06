"""Independent original-operation integer CP-SAT and flexible-grid dispatch search."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import inf, lcm
from time import perf_counter

from .gated_tail_integer_reference import INT_SAFE, encode
from .normalform_bottleneck import affine_coefficients
from .normalform_model import replay
from .progressive_integer_reference import configuration
from .progressive_model import fits, separations


def time_domain(g, extra=()):
    ext = [Q(t) for w in g.worlds for t in (*w.durations, *w.releases) if t is not None]
    scale = lcm(*(Q(x).denominator for x in (*ext, *extra)))
    release = max((r for w in g.worlds for r in w.releases if r is not None), default=0)
    horizon = int(
        (
            release
            + sum(
                max(w.durations[i] for w in g.worlds) for i in range(len(g.operations))
            )
        )
        * scale
    )
    if horizon * (len(g.operations) + 2) > INT_SAFE:
        raise OverflowError("UNSUPPORTED_INTEGER_TIME_HORIZON")
    return scale, horizon


def physical_sat(
    n,
    *,
    objective="affine_charge",
    offset=None,
    slope=None,
    seconds=2,
    chance_deadline=None,
    max_cells=None,
):
    """Original operation variables, fixed normalized probe times, independent of threshold packages."""
    try:
        from ortools.sat.python import cp_model as cp
    except ImportError:
        return {"status": "UNSUPPORTED", "reason": "ORTOOLS_UNAVAILABLE"}
    begin = perf_counter()
    g = n.original
    m, k = len(g.worlds), len(g.operations)
    if max_cells is not None and m * m * k > max_cells:
        return {"status": "UNSUPPORTED", "reason": "PROSPECTIVE_PHYSICAL_MODEL_CAP"}
    a, b = affine_coefficients(m, offset, slope)
    try:
        scale, H = time_domain(g, () if chance_deadline is None else (chance_deadline,))
        c = cp.CpModel()
        sx, zx, finish = [], [], []
        subindex = {i: j for j, i in enumerate(n.residual_index)}
        for w, world in enumerate(g.worlds):
            sx.append([c.new_int_var(0, H, f"s{w}_{i}") for i in range(k)])
            zx.append([c.new_bool_var(f"p{w}_{i}") for i in range(k)])
            t = c.new_int_var(0, H, f"T{w}")
            finish.append(t)
            c.add_max_equality(
                t,
                [sx[w][i] + int(world.durations[i] * scale) for i in world.required]
                or [0],
            )
            for i, op in enumerate(g.operations):
                s, z = sx[w][i], zx[w][i]
                if i in world.required:
                    c.add(z == 1)
                else:
                    c.add(s == 0).only_enforce_if(~z)
                if i in g.backbone:
                    c.add(s == int(n.backbone_starts[w][i] * scale))
                else:
                    release = world.releases[i]
                    if release is None:
                        c.add(z == 0)
                    else:
                        c.add(s >= int(release * scale)).only_enforce_if(z)
                    for j, value in op.guard:
                        end = int(n.backbone_finish[w][j] * scale)
                        if world.outcomes[j] != value:
                            c.add(s < end).only_enforce_if(z)
                        elif not op.speculative:
                            c.add(s >= end).only_enforce_if(z)
                    if g.adoption == "adopted":
                        for p in op.parents:
                            for j, value in g.operations[p].guard:
                                if world.outcomes[j] != value:
                                    c.add(z == 0)
                                else:
                                    c.add(
                                        s >= int(n.backbone_finish[w][j] * scale)
                                    ).only_enforce_if(z)
                    if subindex[i] in n.residual.essential(w):
                        c.add(z == 1)
                for p in op.parents:
                    c.add_implication(z, zx[w][p])
                    if world.outcomes[p] == "failed" and g.operations[p].must_succeed:
                        c.add(z == 0)
                    c.add(
                        s >= sx[w][p] + int(world.durations[p] * scale)
                    ).only_enforce_if(z)
            if g.budget is not None:
                for j, B in enumerate(g.budget):
                    (numbers, bound), _ = encode((o.costs[j] for o in g.operations), B)
                    c.add(cp.LinearExpr.weighted_sum(zx[w], numbers) <= bound)
        delta = separations(n.residual)
        for w in range(m):
            for v in range(w):
                split = delta[w][v]
                if split == inf:
                    for i in n.residual_index:
                        c.add(zx[w][i] == zx[v][i])
                        c.add(sx[w][i] == sx[v][i])
                elif split:
                    tick = int(split * scale)
                    for i in n.residual_index:
                        early = c.new_bool_var(f"e{w}_{v}_{i}")
                        for x in (w, v):
                            c.add_implication(early, zx[x][i])
                            c.add(sx[x][i] < tick).only_enforce_if(early)
                            c.add(sx[x][i] >= tick).only_enforce_if([zx[x][i], ~early])
                        c.add(sx[w][i] == sx[v][i]).only_enforce_if(early)
        prob = g.mass()
        nodes, coeff, domains = [], [], []
        if objective == "chance":
            tick = int(chance_deadline * scale)
            if abs(tick) > INT_SAFE:
                raise OverflowError("UNSUPPORTED_CHANCE_DEADLINE")
            for w, p in enumerate(prob):
                hit = c.new_bool_var(f"protected{w}")
                c.add(finish[w] <= tick).only_enforce_if(hit)
                nodes.append(hit)
                coeff.append(-p)
                domains.append(1)
        elif objective == "expected":
            nodes.extend(finish)
            coeff.extend(p / Q(scale) for p in prob)
            domains.extend([H] * m)
        else:
            a1 = [-x / Q(y) for x, y in zip(a, b)]
            b1 = [1 / (Q(y) * scale) for y in b]
            unit = lcm(*(x.denominator for x in (*a1, *b1)))
            ints = tuple((int(x * unit), int(y * unit)) for x, y in zip(a1, b1))
            lower = max(x for x, _ in ints)
            upper = max(x + y * H for x, y in ints)
            if (
                max(abs(lower), abs(upper), *(abs(x) + y * H for x, y in ints))
                > INT_SAFE
            ):
                raise OverflowError("UNSUPPORTED_AFFINE_ENCODING")
            bottleneck = c.new_int_var(lower, upper, "bottleneck")
            for w, (x, y) in enumerate(ints):
                c.add(bottleneck >= x + y * finish[w])
            nodes.append(bottleneck)
            coeff.append(Q(1, unit))
            domains.append(max(abs(lower), abs(upper)))
        if objective in ("expected", "affine_charge"):
            for w, p in enumerate(prob):
                nodes.extend(zx[w])
                coeff.extend(p * g.penalty * o.costs[0] for o in g.operations)
                domains.extend([1] * k)
        numbers, unit = encode(coeff)
        if sum(abs(x) * d for x, d in zip(numbers, domains)) > INT_SAFE:
            raise OverflowError("UNSUPPORTED_OBJECTIVE_ENCODING")
        c.minimize(cp.LinearExpr.weighted_sum(nodes, numbers))
        built = perf_counter()
        solver, answer = configuration(cp, c, seconds)
    except OverflowError as e:
        return {"status": "UNSUPPORTED", "reason": str(e)}
    if solver is None:
        return answer
    answer["statistics"] |= {
        "model_s": built - begin,
        "variables": len(c.proto.variables),
    }
    if answer["status"] not in ("OPTIMAL", "FEASIBLE"):
        return answer
    starts = tuple(
        tuple(
            Q(solver.value(s), scale) if solver.value(z) else inf
            for s, z in zip(sr, zr)
        )
        for sr, zr in zip(sx, zx)
    )
    evidence = replay(
        g, starts, check_capacity=not n.relaxation, information=n.information
    )
    if objective == "expected":
        value = evidence["objective"]
    elif objective == "chance":
        value = sum(
            p for p, t in zip(prob, evidence["completion"]) if t <= chance_deadline
        )
    else:
        value = max((x - y) / Q(z) for x, y, z in zip(evidence["completion"], a, b))
        if objective == "affine_charge":
            value += g.penalty * evidence["expected_charge"]
    integer = sum(v * solver.value(node) for v, node in zip(numbers, nodes)) / unit
    if answer["status"] == "OPTIMAL" and integer != (
        -value if objective == "chance" else value
    ):
        raise ValueError("Exact integer answer and physical replay differ")
    return answer | {"objective": value, "starts": starts, "metrics": evidence}


class Limit(Exception):
    pass


def flexible_grid(
    g,
    *,
    objective="expected",
    contract="TIMED",
    seconds=2,
    states=20000,
    observation_delay=0,
    fixed_backbone=None,
    deadline=None,
):
    """Physical search over an explicitly scaled grid. Probes are dispatch decisions."""
    began = perf_counter()
    scale, H = time_domain(g, (observation_delay,))
    durations = tuple(tuple(int(d * scale) for d in w.durations) for w in g.worlds)
    releases = tuple(
        tuple(inf if r is None else int(r * scale) for r in w.releases)
        for w in g.worlds
    )
    prob = g.mass()
    n = len(g.operations)
    count = 0
    capped_horizon = min(H, 20000)
    last = int(observation_delay * scale)
    fixed = (
        None
        if fixed_backbone is None
        else tuple(
            tuple(inf if a == inf else int(a * scale) for a in row)
            for row in fixed_backbone
        )
    )

    @cache
    def visit(t, support, row, just_separated=False):
        nonlocal count
        count += 1
        if count > states or perf_counter() - began >= seconds:
            raise Limit
        if t > capped_horizon:
            if H > capped_horizon:
                raise Limit
            return None
        done = {w: tuple(s + d for s, d in zip(row, durations[w])) for w in support}
        by_history = {}
        for w in support:
            world = g.worlds[w]
            outcomes = tuple(
                (i, f, world.outcomes[i]) for i, f in enumerate(done[w]) if f <= t
            )
            physical = (
                tuple((i, r) for i, r in enumerate(releases[w]) if r <= t)
                if g.public_releases
                else ()
            )
            by_history.setdefault((outcomes, physical), []).append(w)
        if len(by_history) > 1:
            answers = [visit(t, tuple(v), row, True) for v in by_history.values()]
            if any(x is None for x in answers):
                return None
            values = [x[0] for x in answers]
            assignments = tuple(z for x in answers for z in x[1])
            return (max(values) if objective == "robust" else sum(values)), assignments
        paid = frozenset(i for i, x in enumerate(row) if x != inf)
        if all(all(done[w][i] <= t for i in g.worlds[w].required) for w in support):
            completion = tuple(
                (
                    w,
                    Q(
                        max((done[w][i] for i in g.worlds[w].required), default=0),
                        scale,
                    ),
                )
                for w in support
            )
            charge = g.charge(paid)[0]
            if deadline is not None and any(x > deadline for _, x in completion):
                return None
            value = (
                max(x for _, x in completion)
                if objective == "robust"
                else sum(prob[w] * (x + g.penalty * charge) for w, x in completion)
            )
            return value, tuple((w, row) for w in support)
        w0 = support[0]
        opportunity = contract == "TIMED" or t == 0 or t in done[w0]
        if contract == "INFORMATION_EVENT":
            opportunity |= just_separated or any(
                release == t
                and (g.public_releases or all(releases[w][i] == t for w in support))
                for i, release in enumerate(releases[w0])
            )
        ready = []
        must_now = set()
        # Local-completion scheduling can buy a noninformative operation solely
        # to create a real dispatch opportunity.
        possible = (
            set(range(n))
            if contract == "LOCAL_COMPLETION_EVENT"
            else set().union(*(g.worlds[w].required for w in support))
        )
        for i in sorted(possible - paid):
            op = g.operations[i]
            if i in g.backbone and t < last:
                continue
            if fixed is not None and i in g.backbone:
                at = fixed[w0][i]
                if at < t:
                    return None
                if at > t:
                    continue
                must_now.add(i)
            if not opportunity or any(
                t < releases[w][i]
                or any(
                    done[w][p] > t
                    or (
                        g.worlds[w].outcomes[p] == "failed"
                        and g.operations[p].must_succeed
                    )
                    for p in op.parents
                )
                for w in support
            ):
                continue
            known = [(j, label) for j, label in op.guard if done[w0][j] <= t]
            if (
                any(g.worlds[w0].outcomes[j] != x for j, x in known)
                or not op.speculative
                and len(known) != len(op.guard)
            ):
                continue
            if g.adoption == "adopted" and any(
                any(
                    done[w0][j] > t or g.worlds[w0].outcomes[j] != label
                    for j, label in g.operations[p].guard
                )
                for p in op.parents
            ):
                continue
            ready.append(i)
        running = [i for i in paid if done[w0][i] > t]
        best = None
        for size in range(len(ready), -1, -1):
            for action in combinations(ready, size):
                if not must_now.issubset(action):
                    continue
                active = (*running, *action)
                if g.workers is not None and len(active) > g.workers:
                    continue
                if g.capacities is not None and any(
                    sum(g.operations[i].pool == j for i in active) > c
                    for j, c in enumerate(g.capacities)
                ):
                    continue
                new_paid = paid.union(action)
                if any(
                    not fits(g.charge(new_paid | g.worlds[w].required), g.budget)
                    for w in support
                ):
                    continue
                updated = tuple(t if i in action else s for i, s in enumerate(row))
                answer = visit(t + 1, support, updated)
                if answer is not None and (best is None or answer[0] < best[0]):
                    best = answer
        return best

    try:
        result = visit(0, tuple(range(len(g.worlds))), (inf,) * n)
    except (Limit, RecursionError):
        return {
            "status": "LIMIT_REACHED",
            "states": count,
            "seconds": perf_counter() - began,
            "reference": "DISCRETE_PHYSICAL",
        }
    if result is None:
        return {
            "status": "INFEASIBLE_ON_GRID",
            "states": count,
            "reference": "DISCRETE_PHYSICAL",
        }
    objective_value, assignments = result
    table = tuple(
        tuple(Q(x, scale) if x != inf else inf for x in row)
        for _, row in sorted(assignments)
    )
    verification = replay(g, table, contract=contract)
    return {
        "status": "EXACT_ON_GRID",
        "objective": objective_value,
        "starts": table,
        "metrics": verification,
        "states": count,
        "seconds": perf_counter() - began,
        "reference": "DISCRETE_PHYSICAL",
        "scale": scale,
    }
