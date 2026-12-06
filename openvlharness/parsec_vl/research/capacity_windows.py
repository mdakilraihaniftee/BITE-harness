"""Necessary original start windows W0-W3 and the fixed-query relaxation R(D).

For a deadline vector D (entries may be +inf: an unconstrained world) every
original feasible policy meeting D executes, in each world w, a set of physical
identities containing the windows' job set, and starts each such identity j at
a time s_wj in [e_wj, q_wj]:

W0  mandatory identities M_w; e = precedence/release earliest start;
    q = D_w - tail_w(j) (longest mandatory tail including j).
W1  least paid set P_w^D; mandatory as W0; each extra forced residual identity
    uses the coarse bound max_v D_v - p_j (Additional Phase 1 'acquisition').
W2  P_w^D; residual identities use the transferred greatest-table entry
    q_wj(D) (Additional Phase 1 start-transfer theorem); backbone as W0.
W3  W2 strengthened by three independently justified rules (Phase 2):
    (a) backbone forcing: s_wj <= D_v - tail_v(j) whenever that value is
        strictly below the normalized separation delta(w, v);
    (b) backward precedence: s_wj <= q_wc - p_wj for each child c in P_w^D;
    (c) earliest guard/adoption proof: a non-speculative identity (or, under
        adoption, a child of a guarded identity) starts after its guard
        source can have completed.
Proofs: docs/icaps2027/capacity_phase2/ORIGINAL_WINDOW_STRENGTHENING.md.
"""

from dataclasses import dataclass
from fractions import Fraction as Q
from math import inf

from .capacity_bounds import mandatory_tail, physical_bounds
from .capacity_energy import precheck, separate
from .normalform_model import available, normalize
from .progressive_model import fits
from .tree_deadline import forcing_recurrences, prepare_tree

LEVELS = ("W0", "W1", "W2", "W3")


@dataclass(frozen=True)
class Prepared:
    problem: object
    tree: object  # TreePreparation (compact normalized, relaxed capacity)
    tails: tuple  # original mandatory tails per world
    earliest: tuple  # W0-W2 earliest starts per world
    strengthened: tuple  # W3 earliest starts per world
    caps: tuple
    demands: tuple
    analytic_floors: tuple  # deterministic per-world capacity floors


def precedence_earliest(g, w, *, guards=False):
    world = g.worlds[w]
    starts = [None] * len(g.operations)
    order = sorted(range(len(g.operations)), key=lambda i: (i not in g.backbone, i))
    for i in order:
        op = g.operations[i]
        terms = [available(world.releases[i])]
        terms += [starts[p] + world.durations[p] for p in op.parents]
        if guards:
            if not op.speculative:
                terms += [starts[j] + world.durations[j] for j, _ in op.guard]
            if g.adoption == "adopted":
                terms += [
                    starts[j] + world.durations[j]
                    for p in op.parents
                    for j, _ in g.operations[p].guard
                ]
        starts[i] = max(terms)
    return tuple(starts)


def prepare(problem):
    problem.validate()
    g = problem.model
    tree = prepare_tree(g, relax_capacity=True)
    caps, demands = problem.physical_resources()
    return Prepared(
        problem,
        tree,
        tuple(tuple(mandatory_tail(g, w)) for w in range(len(g.worlds))),
        tuple(precedence_earliest(g, w) for w in range(len(g.worlds))),
        tuple(precedence_earliest(g, w, guards=True) for w in range(len(g.worlds))),
        tuple(caps),
        tuple(map(tuple, demands)),
        tuple(physical_bounds(problem, w)["deterministic_lb"] for w in range(len(g.worlds))),
    )


def residual_latest(prep, D):
    """Greatest residual table by tree forcing recurrences (production path)."""
    _, inherited = forcing_recurrences(prep.tree, D)
    return tuple(inherited[node] for node in prep.tree.normalized.tree.terminal)


def backbone_latest(prep, D):
    """W3(a): information-forced latest starts for mandatory backbone identities."""
    g = prep.problem.model
    tree = prep.tree.normalized.tree
    m = len(g.worlds)
    out = []
    for w in range(m):
        row = {}
        for j in g.backbone:
            best = D[w] - prep.tails[w][j]
            for v in range(m):
                x = D[v] - prep.tails[v][j]
                if x < best and x < tree.separation(w, v):
                    best = x
            row[j] = best
        out.append(row)
    return out


def windows(prep, D, level, *, residual=None):
    """Return {'status', 'rows', 'paid', 'spend'} for a deadline vector."""
    if level not in LEVELS:
        raise ValueError("Unknown window level")
    g = prep.problem.model
    n = prep.tree.normalized
    m = len(g.worlds)
    D = tuple(D)
    if len(D) != m:
        raise ValueError("One deadline per world")
    if any(t < f for t, f in zip(D, prep.tree.floors)):
        return {"status": "INFEASIBLE_PHYSICAL_FLOOR"}
    q_res = residual_latest(prep, D) if residual is None else residual
    paid, spend = [], []
    for w in range(m):
        P = set(g.backbone) | {n.residual_index[o] for o, t in enumerate(q_res[w]) if t != inf}
        P |= set(g.worlds[w].required)
        paid.append(frozenset(P))
        spend.append(g.charge(P))
    if not all(fits(c, g.budget) for c in spend):
        return {"status": "INFEASIBLE_BUDGET", "paid": paid, "spend": spend}
    back = backbone_latest(prep, D) if level == "W3" else None
    finite = [t for t in D if t != inf]
    top = max(finite) if finite else inf
    rows = []
    for w, world in enumerate(g.worlds):
        tail = prep.tails[w]
        early = prep.strengthened[w] if level == "W3" else prep.earliest[w]
        chosen = world.required if level == "W0" else paid[w]
        latest = {}
        position = {actual: o for o, actual in enumerate(n.residual_index)}
        for i in chosen:
            if i in g.backbone or level == "W0":
                latest[i] = D[w] - tail[i]
                if level == "W3" and i in g.backbone:
                    latest[i] = back[w][i]
            elif level == "W1":
                latest[i] = D[w] - tail[i] if i in world.required else top - world.durations[i]
            else:
                latest[i] = q_res[w][position[i]]
        if level == "W3":
            for c in sorted(chosen, reverse=True):
                for j in g.operations[c].parents:
                    if j in latest:
                        latest[j] = min(latest[j], latest[c] - world.durations[j])
        rows.append(
            tuple(
                (i, early[i], latest[i], world.durations[i], prep.demands[i])
                for i in sorted(chosen)
            )
        )
    return {"status": "WINDOWS", "rows": tuple(rows), "paid": paid, "spend": spend}


def resource_jobs(row, r):
    return [(i, e, q, p, d[r]) for i, e, q, p, d in row]


def query(prep, D, level="W3", *, separator=separate, floors=True, certificate=False):
    """Fixed-query relaxation R(D): floors, budget, windows and complete energy."""
    from .capacity_energy import certificate as make_certificate

    D = tuple(D)
    if floors:
        for w, (t, f) in enumerate(zip(D, prep.analytic_floors)):
            if t < f:
                return {"status": "INFEASIBLE_CAPACITY_FLOOR", "world": w, "floor": f}
    out = windows(prep, D, level)
    if out["status"] != "WINDOWS":
        return out
    worst = None
    for w, row in enumerate(out["rows"]):
        for r, c in enumerate(prep.caps):
            jobs = resource_jobs(row, r)
            blocked = precheck(jobs, c)
            if blocked:
                return blocked | {"world": w, "resource": r}
            found = separator(jobs, c)
            if found["status"] == "OVERLOAD" and (worst is None or found["maximum"] > worst[0]):
                worst = (found["maximum"], w, r, found["interval"], jobs, c)
    if worst is None:
        return {"status": "RELAXATION_FEASIBLE", "paid": out["paid"], "spend": out["spend"]}
    value, w, r, interval, jobs, c = worst
    result = {"status": "ENERGETIC_OVERLOAD", "world": w, "resource": r, "interval": interval,
              "overload": value}
    if certificate:
        result["certificate"] = make_certificate(
            jobs, c, interval, resource=r, world=w,
            context={"deadlines": D, "level": level},
        )
    return result


# ------------------------------------------------------------ independent path
def independent_rows(problem, D, level):
    """Rebuild W-level windows without the information tree or its tails.

    Uses the uncompressed normalized model, calendar-block backward propagation
    for the residual greatest table, the separation matrix for backbone forcing,
    and a separately coded earliest-start pass.  Used by certificate checkers.
    """
    from .progressive_model import separations
    from .progressive_oracle import propagate

    g = problem.model
    n = normalize(g, relax_capacity=True)
    m = len(g.worlds)
    resid = propagate(n.residual, tuple(D))
    delta = separations(n.residual)
    caps, demands = problem.physical_resources()
    rows = []
    for w, world in enumerate(g.worlds):
        tail = [0] * len(g.operations)
        for i in sorted(world.required, reverse=True):
            tail[i] = max(tail[i], world.durations[i])
            for j in g.operations[i].parents:
                tail[j] = max(tail[j], tail[i] + world.durations[j])
        early = []
        for i, op in enumerate(g.operations):
            # Backbone identities have only backbone parents (validated model),
            # and guards reference the backbone, so index order suffices for
            # parents and a separate backbone pass suffices for guard sources.
            early.append(None)
        for phase in (True, False):
            for i, op in enumerate(g.operations):
                if (i in g.backbone) != phase:
                    continue
                t = available(world.releases[i])
                for p in op.parents:
                    t = max(t, early[p] + world.durations[p])
                if level == "W3":
                    if not op.speculative:
                        for j, _ in op.guard:
                            t = max(t, early[j] + world.durations[j])
                    if g.adoption == "adopted":
                        for p in op.parents:
                            for j, _ in g.operations[p].guard:
                                t = max(t, early[j] + world.durations[j])
                early[i] = t
        paid = set(g.backbone) | set(world.required)
        paid |= {n.residual_index[o] for o, t in enumerate(resid[w]) if t != inf}
        chosen = world.required if level == "W0" else paid
        latest = {}
        for i in chosen:
            if i in g.backbone or level == "W0" or (level == "W1" and i in world.required):
                latest[i] = D[w] - tail[i]
                if level == "W3" and i in g.backbone:
                    for v in range(m):
                        vt = [0] * len(g.operations)
                        for k in sorted(g.worlds[v].required, reverse=True):
                            vt[k] = max(vt[k], g.worlds[v].durations[k])
                            for j in g.operations[k].parents:
                                vt[j] = max(vt[j], vt[k] + g.worlds[v].durations[j])
                        x = D[v] - vt[i]
                        if x < delta[w][v]:
                            latest[i] = min(latest[i], x)
            elif level == "W1":
                finite = [t for t in D if t != inf]
                latest[i] = (max(finite) if finite else inf) - world.durations[i]
            else:
                latest[i] = resid[w][n.residual_index.index(i)]
        if level == "W3":
            for c in sorted(chosen, reverse=True):
                for j in g.operations[c].parents:
                    if j in latest:
                        latest[j] = min(latest[j], latest[c] - world.durations[j])
        rows.append(tuple((i, early[i], latest[i], world.durations[i], tuple(demands[i])) for i in sorted(chosen)))
    return tuple(rows), tuple(caps)


def verify_query_certificate(problem, D, level, cert):
    """Independent check of an ENERGETIC_OVERLOAD certificate for R(D)."""
    from .capacity_energy import check_overload

    if cert.get("deadlines") != tuple(D) or cert.get("level") != level:
        raise ValueError("Certificate is bound to a different query")
    rows, caps = independent_rows(problem, D, level)
    w, r = cert["world"], cert["resource"]
    if not 0 <= w < len(rows) or not 0 <= r < len(caps):
        raise ValueError("Unknown world or resource")
    jobs = resource_jobs(rows[w], r)
    return check_overload(cert, jobs, caps[r])


def q(x):
    return x if x == inf else Q(x)
