"""Independent original joint deadline-charge references (Additional Phase 3).

Exhaustive AND-OR search over causal event policies of the ORIGINAL physical
model (same semantics as Reference D, separately coded and generalized):

* decisions at time 0 and at observation epochs (TIMED), or at time 0 and at
  epochs where the world observes one of its own completions
  (LOCAL_COMPLETION_EVENT);
* action enumeration: TIMED uses the union of the support's required
  identities (removal + left-shift lemmas, docs/.../REFERENCE_EXACTNESS_CONTRACT.md);
  LOCAL_COMPLETION_EVENT uses EVERY legal identity, including optional
  zero-charge noninformative identities that create dispatch opportunities;
* nonanticipativity by construction: one launch batch per support node; a
  support splits only on actually simulated completions, outcomes and
  survival; observations precede dispatch at equal times;
* shared renewable pools, at-most-once launches, pathwise vector budgets.

Query modes (leaf constraints may combine deadlines, forbidden or required
(world, identity) pairs and per-world first-coordinate charge caps):

  robust      min max_w (T_w - a_w)/b_w                      (max-decomposable)
  expected    min sum_w p_w (T_w + lambda c_1(P_w))          (additive)
  mean        min sum_w p_w T_w
  min_charge  min sum_w p_w c_1(P_w)        (fixed-deadline least original charge)
  feasible    existence of a policy satisfying the leaf constraints
  slack       min max_{w: D_w finite} (T_w - D_w)
  separation  min first distinction time of a world pair among feasible policies
  launch      min launch time of identity h in world w among feasible policies
  frontier    nondominated (f1, E[c_1]) pairs, f1 = max_w T_w ('robust') or
              E[T] ('expected'); weighted-affine and lexicographic optima are
              read off the frontier exactly (they do not decompose over subtrees).

Unsupported (rejected): INFORMATION_EVENT, public or world-dependent releases.

Query contract (Phase 4, C-15).  ``require`` pairs (w, i) mean ACQUISITION:
identity i is launched (its irreversible charge paid) in some history
compatible with world w; completion of a query-required optional identity is
NOT demanded and it does not enter T_w.  When a query requires an identity
outside M_w for its world w, the removal lemma behind REQUIRED_UNION no longer
applies, so the search switches to complete legal-action enumeration
(ALL_LEGAL); ``done`` additionally demands that every query-required identity
of the node's support has been launched.  A pair both required and forbidden
is INFEASIBLE_PROVEN without search; out-of-range pairs are rejected.

Budgets (Phase 4, C-11): ``seconds``/``max_states`` and an optional caller
``budget`` (capacity_budget.Budget, remaining time propagated) are checked
cooperatively inside action-batch enumeration, recursive expansion and
frontier combination, on the monotonic clock.  A limit returns
{"status": "LIMIT", "disposition": "TIME_LIMIT" | "WORK_LIMIT"}.
Every optimum of robust/expected/mean/min_charge is replayed by the independent
original verifier (causal_capacity.verify_policy).
"""

from fractions import Fraction as Q
from itertools import combinations
from math import inf
from time import perf_counter

from .capacity_budget import BudgetExceeded, WorkLimit, ensure
from .progressive_model import fits

MODES = ("robust", "expected", "mean", "min_charge", "feasible", "slack", "separation", "launch", "frontier")


class Limit(Exception):
    pass


def supported(problem):
    g = problem.model
    if problem.dispatch not in ("TIMED", "LOCAL_COMPLETION_EVENT"):
        return False, "UNSUPPORTED_DISPATCH_CONTRACT"
    if g.public_releases:
        return False, "UNSUPPORTED_PUBLIC_RELEASES"
    for i in range(len(g.operations)):
        if len({w.releases[i] for w in g.worlds}) > 1:
            return False, "UNSUPPORTED_WORLD_DEPENDENT_RELEASE"
    return True, None


def pareto(points):
    pts = sorted(set(points))
    out = []
    best2 = inf
    for a, b in pts:
        if b < best2:
            out.append((a, b))
            best2 = b
    return tuple(out)


def search(problem, mode, *, deadlines=None, forbid=(), require=(), caps=None, penalty=None,
           offset=None, slope=None, pair=None, target=None, f1="robust", actions="auto",
           max_states=600000, seconds=120, budget=None):
    ok, reason = supported(problem)
    if not ok:
        return {"status": "UNSUPPORTED", "reason": reason}
    if mode not in MODES:
        raise ValueError("Unknown reference mode")
    problem.validate()
    from .capacity_semantics import require_positive_durations

    require_positive_durations(problem)  # A7 defense in depth
    g = problem.model
    caps_r, demands = problem.physical_resources()
    N, m = len(g.operations), len(g.worlds)
    mass = g.mass()
    lam = g.penalty if penalty is None else penalty
    a = tuple(offset) if offset is not None else (0,) * m
    b = tuple(slope) if slope is not None else (1,) * m
    D = tuple(deadlines) if deadlines is not None else (inf,) * m
    ref = D  # slack is measured against D, which is then not enforced
    if mode == "slack":
        D = (inf,) * m
    forbid, require = frozenset(forbid), frozenset(require)
    for (w, i) in forbid | require:
        if not (isinstance(w, int) and isinstance(i, int) and 0 <= w < m and 0 <= i < N):
            raise ValueError("presence constraint outside the model")
    if forbid & require:
        return {"status": "INFEASIBLE_PROVEN", "reason": "REQUIRED_AND_FORBIDDEN_SAME_PAIR", "states": 0,
                "seconds": 0.0, "actions": "NONE", "mode": mode}
    beyond = any(i not in g.worlds[w].required for (w, i) in require)
    release = tuple(0 if g.worlds[0].releases[i] is None else g.worlds[0].releases[i] for i in range(N))
    never = tuple(g.worlds[0].releases[i] is None for i in range(N))
    every = actions == "all" or (actions == "auto" and (problem.dispatch == "LOCAL_COMPLETION_EVENT" or beyond))
    tails = []
    for world in g.worlds:
        t = [0] * N
        for i in sorted(world.required, reverse=True):
            t[i] = max(t[i], world.durations[i])
            for j in g.operations[i].parents:
                t[j] = max(t[j], t[i] + world.durations[j])
        tails.append(t)
    began = perf_counter()
    bud = ensure(budget, seconds)
    counter = [0]
    memo, choice = {}, {}
    fmemo = {}

    def tick():
        counter[0] += 1
        if counter[0] > max_states:
            raise WorkLimit()
        bud.charge(1)
        bud.check_time()

    def eligible(t, support, starts, observed):
        need = range(N) if every else sorted(frozenset().union(*(g.worlds[w].required for w in support)))
        out = []
        for i in need:
            if starts[i] is not None or never[i] or release[i] > t:
                continue
            if any((w, i) in forbid for w in support):
                continue  # forbidden in a compatible world: a common launch would buy it there
            op = g.operations[i]
            if any(observed[p] is None for p in op.parents):
                continue
            if any(observed[p] == "failed" and g.operations[p].must_succeed for p in op.parents):
                continue
            if any(observed[j] is not None and observed[j] != x for j, x in op.guard):
                continue
            if not op.speculative and any(observed[j] is None for j, _ in op.guard):
                continue
            if g.adoption == "adopted" and any(
                observed[j] != x for p in op.parents for j, x in g.operations[p].guard
            ):
                continue
            out.append(i)
        return out

    def load(t, w, starts):
        used = [0] * len(caps_r)
        for i, s in enumerate(starts):
            if s is not None and s <= t < s + g.worlds[w].durations[i]:
                for r, d in enumerate(demands[i]):
                    used[r] += d
        return used

    def charge1(P):
        return g.charge(P)[0]

    def batches(t, support, starts, observed, may):
        items = eligible(t, support, starts, observed) if may else []
        used = [load(t, w, starts) for w in support]
        paid = {i for i, s in enumerate(starts) if s is not None}
        out = []
        for k in range(len(items) + 1):
            for B in combinations(items, k):
                bud.charge(1)  # cooperative: one node may enumerate 2^|items| batches
                extra = [sum(demands[i][r] for i in B) for r in range(len(caps_r))]
                if any(u[r] + extra[r] > c for u in used for r, c in enumerate(caps_r)):
                    continue
                P = paid | set(B)
                if not all(fits(g.charge(P | g.worlds[w].required), g.budget) for w in support):
                    continue
                if caps is not None and any(
                    caps[w] is not None and charge1(P | g.worlds[w].required) > caps[w] for w in support
                ):
                    continue
                out.append(B)
        return out

    qreq = {}
    for (w, i) in require:
        qreq.setdefault(w, set()).add(i)

    def done(support, observed, starts):
        if not all(all(observed[i] is not None for i in g.worlds[w].required) for w in support):
            return False
        return all(starts[i] is not None for w in support for i in qreq.get(w, ()))

    def doomed(t, support, starts):
        for w in support:
            if D[w] == inf:
                continue
            for i in g.worlds[w].required:
                if starts[i] is None and t + tails[w][i] > D[w]:
                    return True
        return False

    def leaf_rows(support, starts):
        P = frozenset(i for i, s in enumerate(starts) if s is not None)
        rows = []
        for w in support:
            world = g.worlds[w]
            T = max((starts[i] + world.durations[i] for i in world.required), default=0)
            ok = T <= D[w] and all((w, i) not in forbid for i in P) and all(i in P for (v, i) in require if v == w)
            if caps is not None and caps[w] is not None and charge1(P) > caps[w]:
                ok = False
            rows.append((w, T, charge1(P), ok))
        return rows

    def advance(t, support, starts, observed, B):
        new = list(starts)
        for i in B:
            new[i] = t
        new = tuple(new)
        running = [i for i, s in enumerate(new) if s is not None and observed[i] is None]
        epoch = min((new[i] + g.worlds[w].durations[i] for w in support for i in running), default=inf)
        future = [r for i, r in enumerate(release) if new[i] is None and r > t and not never[i]]
        if future:
            epoch = min(epoch, min(future))
        if epoch == inf:
            return None
        parts = {}
        for w in support:
            world = g.worlds[w]
            seen = tuple((i, world.outcomes[i]) for i in running if new[i] + world.durations[i] == epoch)
            parts.setdefault(seen, []).append(w)
        kids = []
        for seen, ws in parts.items():
            obs = list(observed)
            for i, x in seen:
                obs[i] = x
            local = bool(seen) or problem.dispatch == "TIMED"
            kids.append((epoch, tuple(ws), new, tuple(obs), local))
        return kids

    # ---------------------------------------------------------- value DP
    def leaf_value(rows):
        if not all(r[3] for r in rows):
            return None
        if mode == "robust":
            return max((T - a[w]) / Q(b[w]) for w, T, _, _ in rows)
        if mode == "slack":
            fin = [T - ref[w] for w, T, _, _ in rows if ref[w] != inf]
            return max(fin, default=-inf)
        if mode == "expected":
            return sum(mass[w] * (T + lam * c) for w, T, c, _ in rows)
        if mode == "mean":
            return sum(mass[w] * T for w, T, _, _ in rows)
        if mode == "min_charge":
            return sum(mass[w] * c for w, _, c, _ in rows)
        if mode == "feasible":
            return 0
        if mode == "frontier":
            x = max(T for _, T, _, _ in rows) if f1 == "robust" else sum(mass[w] * T for w, T, _, _ in rows)
            return ((x, sum(mass[w] * c for w, _, c, _ in rows)),)
        raise AssertionError(mode)

    def merge(values):
        if mode in ("robust", "slack", "feasible"):
            return max(values)
        if mode == "frontier":
            acc = ((Q(0) if f1 == "robust" else Q(0), Q(0)),)
            first = True
            for v in values:
                if first:
                    acc, first = v, False
                    continue
                bud.charge(len(acc) * len(v))
                acc = pareto(((max(x1, y1) if f1 == "robust" else x1 + y1, x2 + y2)
                              for x1, x2 in acc for y1, y2 in v))
            return acc
        return sum(values)

    def better(x, y):
        if y is None:
            return True
        return x < y

    def solve(key):
        if key in memo:
            return memo[key]
        tick()
        t, support, starts, observed, may = key
        if done(support, observed, starts):
            memo[key] = leaf_value(leaf_rows(support, starts))
            return memo[key]
        if doomed(t, support, starts):
            memo[key] = None
            return None
        best, arg = None, None
        front = []
        for B in batches(t, support, starts, observed, may):
            kids = advance(t, support, starts, observed, B)
            if kids is None:
                continue
            vals = []
            for k in kids:
                v = solve(k)
                if v is None:
                    break
                vals.append(v)
            else:
                v = merge(vals)
                if mode == "frontier":
                    front.extend(v)
                    arg = B
                elif better(v, best):
                    best, arg = v, B
        if mode == "frontier":
            best = pareto(front) if front else None
        memo[key] = best
        choice[key] = arg
        return best

    # ------------------------------------------------- min-time DPs (sep/launch)
    def feasible_node(key):
        if key in fmemo:
            return fmemo[key]
        tick()
        t, support, starts, observed, may = key
        if done(support, observed, starts):
            fmemo[key] = all(r[3] for r in leaf_rows(support, starts))
            return fmemo[key]
        if doomed(t, support, starts):
            fmemo[key] = False
            return False
        for B in batches(t, support, starts, observed, may):
            kids = advance(t, support, starts, observed, B)
            if kids is not None and all(feasible_node(k) for k in kids):
                fmemo[key] = True
                return True
        fmemo[key] = False
        return False

    def earliest(key):
        """min first-distinction / launch time over feasible continuations (None: infeasible)."""
        if key in memo:
            return memo[key]
        tick()
        t, support, starts, observed, may = key
        if done(support, observed, starts):
            memo[key] = inf if all(r[3] for r in leaf_rows(support, starts)) else None
            return memo[key]
        if doomed(t, support, starts):
            memo[key] = None
            return None
        best = None
        for B in batches(t, support, starts, observed, may):
            kids = advance(t, support, starts, observed, B)
            if kids is None:
                continue
            if mode == "launch":
                w, h = target
                if w in support and h in B:
                    if all(feasible_node(k) for k in kids):
                        best = t if best is None else min(best, t)
                    continue
                inner = [k for k in kids if w in k[1]]
            else:
                w, v = pair
                if not (w in support and v in support):
                    inner = []
                else:
                    inner = [k for k in kids if w in k[1] or v in k[1]]
            others = [k for k in kids if k not in inner]
            if not all(feasible_node(k) for k in others):
                continue
            if mode == "separation" and len(inner) == 2:
                if all(feasible_node(k) for k in inner):
                    val = inner[0][0]  # the epoch: the pair splits here
                else:
                    continue
            elif inner:
                vals = [earliest(k) for k in inner]
                if any(x is None for x in vals):
                    continue
                val = min(vals)
            else:
                val = inf
            best = val if best is None else min(best, val)
        memo[key] = best
        return best

    root = (Q(0), tuple(range(m)), (None,) * N, (None,) * N, True)
    try:
        if mode in ("separation", "launch"):
            value = earliest(root)
        else:
            value = solve(root)
    except BudgetExceeded as e:
        return {"status": "LIMIT", "disposition": e.status, "states": counter[0],
                "seconds": perf_counter() - began}
    except Limit:
        return {"status": "LIMIT", "disposition": "WORK_LIMIT", "states": counter[0],
                "seconds": perf_counter() - began}
    except RecursionError:
        return {"status": "LIMIT", "reason": "RECURSION", "states": counter[0]}
    base = {"states": counter[0], "seconds": perf_counter() - began,
            "actions": "ALL_LEGAL" if every else "REQUIRED_UNION", "mode": mode}
    if value is None:
        return base | {"status": "INFEASIBLE_PROVEN"}
    if mode in ("separation", "launch"):
        return base | {"status": "EXACT", "value": value}
    if mode == "feasible":
        return base | {"status": "SAT"}
    if mode == "frontier":
        return base | {"status": "EXACT_FRONTIER", "frontier": value}
    table = extract(root, choice, advance, done, N, m)
    out = base | {"status": "OPTIMAL", "value": value, "starts": table}
    replay = verify(problem, table, mode, lam, a, b, D, forbid, require, caps, ref)
    if replay["value"] != value:
        raise AssertionError(f"reference value {value} differs from independent replay {replay['value']}")
    return out | {"completion": replay["completion"], "paid": replay["paid"],
                  "replay": "ORIGINAL_POLICY_FEASIBILITY_VERIFIED"}


def extract(root, choice, advance, done, N, m):
    table = [[inf] * N for _ in range(m)]
    stack = [root]
    while stack:
        key = stack.pop()
        t, support, starts, observed, may = key
        if done(support, observed, starts):
            for w in support:
                for i, s in enumerate(starts):
                    if s is not None:
                        table[w][i] = s
            continue
        kids = advance(t, support, starts, observed, choice[key])
        stack.extend(kids)
    return tuple(map(tuple, table))


def verify(problem, table, mode, lam, a, b, D, forbid, require, caps, ref=None):
    """Independent replay (causal_capacity.verify_policy) + leaf-constraint check."""
    from .causal_capacity import verify_policy

    g = problem.model
    r = verify_policy(problem, table, mode="mean")
    T = r["completion"]
    spend = [s[0] for s in r["spend"]]
    for w in range(len(g.worlds)):
        if T[w] > D[w]:
            raise AssertionError("replayed policy misses a deadline")
        P = r["paid"][w]
        if any((w, i) in forbid for i in P) or any(i not in P for (v, i) in require if v == w):
            raise AssertionError("replayed policy violates a presence constraint")
        if caps is not None and caps[w] is not None and spend[w] > caps[w]:
            raise AssertionError("replayed policy violates a charge cap")
    mass = g.mass()
    if mode == "robust":
        v = max((t - x) / Q(y) for t, x, y in zip(T, a, b))
    elif mode == "slack":
        v = max((t - d for t, d in zip(T, ref) if d != inf), default=-inf)
    elif mode == "expected":
        v = sum(p * (t + lam * c) for p, t, c in zip(mass, T, spend))
    elif mode == "mean":
        v = sum(p * t for p, t in zip(mass, T))
    else:
        v = sum(p * c for p, c in zip(mass, spend))
    return {"value": v, "completion": T, "paid": r["paid"]}


# ------------------------------------------------------------ convenience
def frontier_objectives(problem, *, f1="robust", **kw):
    """Exact affine_charge and lex optima from the nondominated frontier."""
    r = search(problem, "frontier", f1=f1, **kw)
    if r["status"] != "EXACT_FRONTIER":
        return r
    lam = problem.model.penalty
    pts = r["frontier"]
    return r | {"affine_charge": min(x + lam * c for x, c in pts), "lex": min(pts),
                "expected_check": min(x + lam * c for x, c in pts) if f1 == "expected" else None}


def restrict(problem, worlds):
    """Restricted-support subproblem (original masses renormalized inside)."""
    from dataclasses import replace

    g = problem.model
    return replace(problem, model=replace(g, worlds=tuple(g.worlds[w] for w in worlds)))


# ----------------------------------------------------- independent SMT side
def smt(problem, D, extra=(), timeout_ms=8000):
    """Reference A (exact-real flexible SMT, capacity_reference.symbolic_physical)."""
    from .capacity_reference import symbolic_physical

    if problem.dispatch == "INFORMATION_EVENT" or problem.model.public_releases:
        return "UNSUPPORTED"
    return symbolic_physical(problem, tuple(D), extra=list(extra), flexible=True, timeout_ms=timeout_ms)


def smt_forbid(w, o):
    return f"(not y_{w}_{o})"


def smt_charge_cap(problem, w, cap):
    from .capacity_reference import token

    g = problem.model
    terms = " ".join(f"(ite y_{w}_{i} {token(op.costs[0])} 0)" for i, op in enumerate(g.operations))
    return f"(<= (+ 0 {terms}) {token(cap)})"


def smt_expected_charge_below(problem, value):
    from .capacity_reference import token

    g = problem.model
    mass = g.mass()
    terms = " ".join(
        f"(* {token(mass[w])} (ite y_{w}_{i} {token(op.costs[0])} 0))"
        for w in range(len(g.worlds)) for i, op in enumerate(g.operations)
    )
    return f"(< (+ 0 {terms}) {token(value)})"


def smt_expected_below(problem, value):
    """Strict expected objective below value (exact max expressions, no free symbols)."""
    from .capacity_reference import token

    g = problem.model
    mass = g.mass()
    out = []
    for w, world in enumerate(g.worlds):
        acc = "0"
        for i in sorted(world.required):
            f = f"(+ s_{w}_{i} {token(world.durations[i])})"
            acc = f"(ite (>= {acc} {f}) {acc} {f})"
        c = "(+ 0 " + " ".join(f"(ite y_{w}_{i} {token(op.costs[0])} 0)" for i, op in enumerate(g.operations)) + ")"
        out.append(f"(* {token(mass[w])} (+ {acc} (* {token(g.penalty)} {c})))")
    return f"(< (+ 0 {' '.join(out)}) {token(value)})"


def smt_robust_below(problem, value):
    from .capacity_reference import token

    g = problem.model
    return "(and true " + " ".join(
        f"(< (+ s_{w}_{i} {token(world.durations[i])}) {token(value)})"
        for w, world in enumerate(g.worlds) for i in world.required
    ) + ")"


def smt_separation_before(problem, w, v, tau):
    """Some common-launch distinguishing observation completes before tau."""
    from .capacity_reference import token

    g = problem.model
    a, b = g.worlds[w], g.worlds[v]
    parts = []
    for j in sorted(g.backbone):
        if (a.durations[j], a.outcomes[j]) != (b.durations[j], b.outcomes[j]):
            d = min(a.durations[j], b.durations[j])
            parts.append(f"(and y_{w}_{j} y_{v}_{j} (= s_{w}_{j} s_{v}_{j}) (< (+ s_{w}_{j} {token(d)}) {token(tau)}))")
    return "(or false " + " ".join(parts) + ")"


def smt_launch_before(w, h, a):
    from .capacity_reference import token

    return f"(and y_{w}_{h} (< s_{w}_{h} {token(a)}))"
