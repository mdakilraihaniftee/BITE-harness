"""Independent flexible original physical references (Additional Phase 2, Gate F).

Reference D (``optimum``): exhaustive AND-OR search over causal event policies
of the ORIGINAL physical model.  Mandatory observations are ordinary decisions
(no normalized dates), every identity shares the original cumulative resources,
irreversible vector budgets are charged on launch in every compatible world,
and information arrives only through actual completions, outcomes and survival
observed in the simulated physical process.  A decision node holds one batch of
launches common to its compatible support, so nonanticipativity holds by
construction and no circular clairvoyance is possible: a support splits only
when the worlds' actually simulated completions differ.

Supported contracts
  TIMED                  decisions at time 0 and at every observation epoch.
                         Exact for regular objectives by the event-driven
                         dominance lemma (FLEXIBLE_ORIGINAL_REFERENCE.md):
                         a launch between epochs can be left-shifted to the
                         previous epoch without changing information, paid
                         sets or resource feasibility.
  LOCAL_COMPLETION_EVENT decisions at time 0 and at epochs where the world
                         observes one of its own completions.
Unsupported (rejected): INFORMATION_EVENT, public or world-dependent releases.

Additional Phase 3 corrections (docs/icaps2027/capacity_phase3/PHASE2_CORRECTIONS.md):
  C-3  The Phase 2 search enumerated only identities required by some world of
       the current support.  Under LOCAL_COMPLETION_EVENT an optional,
       noninformative identity can create a dispatch opportunity (its own
       completion is a local event), so the omission was unsafe: the reported
       optimum 12 of the optional-tick witness is beaten by a verified policy
       of value 11.  LOCAL_COMPLETION_EVENT now enumerates every legal identity.
       TIMED keeps the required-union restriction, justified by the removal
       lemma (an optional noninformative identity changes no observation, so
       deleting it keeps a policy feasible and does not worsen any regular
       objective) together with the left-shift lemma.
  C-4  Weighted-affine ('affine_charge') and lexicographic objectives do not
       decompose over subtrees (max_w T_w + lambda E[c] is not minimized by
       minimizing the same expression in each child).  They are rejected here;
       capacity_joint_reference.frontier computes them exactly from the
       nondominated (worst completion, expected charge) frontier.

Every optimum is extracted as an original start table and replayed by the
independent original verifier (causal_capacity.verify_policy).
"""

from fractions import Fraction as Q
from itertools import combinations
from math import inf
from time import perf_counter

from .capacity_objective import validate
from .progressive_model import fits


class Limit(Exception):
    pass


def supported(problem):
    g = problem.model
    if problem.dispatch not in ("TIMED", "LOCAL_COMPLETION_EVENT"):
        return False, "UNSUPPORTED_DISPATCH_CONTRACT"
    if g.public_releases:
        return False, "UNSUPPORTED_PUBLIC_RELEASES"
    for i in range(len(g.operations)):
        values = {w.releases[i] for w in g.worlds}
        if len(values) > 1:
            return False, "UNSUPPORTED_WORLD_DEPENDENT_RELEASE"
    return True, None


def optimum(problem, query, *, max_states=400000, seconds=60, deadlines=None, actions="auto"):
    """Exact original optimum of a decomposable objective (or deadline feasibility).

    ``actions``: 'auto' (LOCAL: every legal identity; TIMED: required union),
    'all', or 'required' (the defective Phase 2 enumeration, kept only to
    reproduce counterexample C-3; never exact under LOCAL_COMPLETION_EVENT).
    """
    ok, reason = supported(problem)
    if not ok:
        return {"status": "UNSUPPORTED", "reason": reason}
    problem.validate()
    g = problem.model
    contract = validate(query, g)
    if deadlines is None and contract.mode in ("affine_charge", "lex"):
        return {"status": "UNSUPPORTED", "reason": "NON_DECOMPOSABLE_OBJECTIVE_USE_FRONTIER_REFERENCE"}
    if actions not in ("auto", "all", "required"):
        raise ValueError("Unknown action enumeration")
    every = actions == "all" or (actions == "auto" and problem.dispatch == "LOCAL_COMPLETION_EVENT")
    caps, demands = problem.physical_resources()
    N, m = len(g.operations), len(g.worlds)
    mass = g.mass()
    release = tuple(0 if g.worlds[0].releases[i] is None else g.worlds[0].releases[i] for i in range(N))
    never = tuple(g.worlds[0].releases[i] is None for i in range(N))
    began = perf_counter()
    memo = {}
    choice = {}
    counter = [0]

    def eligible(t, support, starts, observed):
        need = frozenset(range(N)) if every else frozenset().union(*(g.worlds[w].required for w in support))
        out = []
        for i in sorted(need):
            if starts[i] is not None or never[i] or release[i] > t:
                continue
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
        used = [0] * len(caps)
        for i, s in enumerate(starts):
            if s is not None and s <= t < s + g.worlds[w].durations[i]:
                for r, d in enumerate(demands[i]):
                    used[r] += d
        return used

    def batches(t, support, starts, observed, may_launch):
        items = eligible(t, support, starts, observed) if may_launch else []
        used = [load(t, w, starts) for w in support]
        paid = {i for i, s in enumerate(starts) if s is not None}
        out = []
        for k in range(len(items) + 1):
            for B in combinations(items, k):
                extra = [sum(demands[i][r] for i in B) for r in range(len(caps))]
                if any(u[r] + extra[r] > c for u in used for r, c in enumerate(caps)):
                    continue
                P = paid | set(B)
                if not all(fits(g.charge(P | g.worlds[w].required), g.budget) for w in support):
                    continue
                out.append(B)
        return out

    def finish_value(support, starts):
        """Leaf: every compatible world has completed its required identities."""
        total = []
        for w in support:
            world = g.worlds[w]
            T = max((starts[i] + world.durations[i] for i in world.required), default=0)
            P = {i for i, s in enumerate(starts) if s is not None}
            total.append((w, T, g.charge(P)))
        return total

    def done(support, starts, observed):
        return all(
            all(observed[i] is not None for i in g.worlds[w].required) for w in support
        )

    def solve(t, support, starts, observed, may_launch):
        key = (t, support, starts, observed, may_launch)
        if key in memo:
            return memo[key]
        counter[0] += 1
        if counter[0] > max_states or perf_counter() - began > seconds:
            raise Limit
        if done(support, starts, observed):
            rows = finish_value(support, starts)
            # charge restricted per world; for lex/affine we need per-world split
            memo[key] = score_rows(rows)
            return memo[key]
        best, arg = None, None
        for B in batches(t, support, starts, observed, may_launch):
            new = list(starts)
            for i in B:
                new[i] = t
            new = tuple(new)
            running = [i for i, s in enumerate(new) if s is not None and observed[i] is None]
            epoch = min(
                (new[i] + g.worlds[w].durations[i] for w in support for i in running),
                default=inf,
            )
            future = [r for i, r in enumerate(release) if new[i] is None and r > t and not never[i]]
            if future:
                epoch = min(epoch, min(future))
            if epoch == inf:
                continue
            parts = {}
            for w in support:
                world = g.worlds[w]
                seen = tuple(
                    (i, world.outcomes[i]) for i in running if new[i] + world.durations[i] == epoch
                )
                parts.setdefault(seen, []).append(w)
            children = []
            for seen, ws in parts.items():
                obs = list(observed)
                for i, x in seen:
                    obs[i] = x
                local = bool(seen) or problem.dispatch == "TIMED"
                children.append(solve(epoch, tuple(ws), new, tuple(obs), local))
            if any(c is None for c in children):
                continue
            value = merge(children)
            if best is None or key_of(value) < key_of(best):
                best, arg = value, B
        memo[key] = best
        choice[key] = arg
        return best

    # Per-subtree value: for additive objectives a number; for max-type objectives
    # we keep (worst, charge_sum) so lex/affine charge can be combined exactly.
    def score_rows(rows):
        if deadlines is not None:
            return (max((T - deadlines[w] for w, T, _ in rows), default=-inf), Q(0))
        if contract.mode in ("expected", "mean"):
            lam = g.penalty if contract.mode == "expected" else 0
            return (sum(mass[w] * (T + lam * c[0]) for w, T, c in rows), Q(0))
        worst = max((T - contract.offset[w]) / Q(contract.slope[w]) for w, T, _ in rows)
        return (worst, sum(mass[w] * c[0] for w, _, c in rows))

    def merge(children):
        if deadlines is None and contract.mode in ("expected", "mean"):
            return (sum(c[0] for c in children), Q(0))
        return (max(c[0] for c in children), sum(c[1] for c in children))

    def key_of(v):
        worst, charge = v
        if deadlines is not None or contract.mode in ("expected", "mean", "robust"):
            return (worst,)
        if contract.mode == "affine_charge":
            return (worst + g.penalty * charge,)
        return (worst, charge)

    root = (Q(0), tuple(range(m)), (None,) * N, (None,) * N, True)
    try:
        value = solve(*root)
    except Limit:
        return {"status": "LIMIT", "states": counter[0], "seconds": perf_counter() - began}
    except RecursionError:
        return {"status": "LIMIT", "reason": "RECURSION", "states": counter[0]}
    if value is None:
        return {"status": "INFEASIBLE_PROVEN", "states": counter[0], "seconds": perf_counter() - began}
    # Extract the causal policy as an original start table.
    table = [[inf] * N for _ in range(m)]
    stack = [root]
    while stack:
        key = stack.pop()
        t, support, starts, observed, may = key
        if done(support, starts, observed):
            for w in support:
                for i, s in enumerate(starts):
                    if s is not None:
                        table[w][i] = s
            continue
        B = choice[key]
        new = list(starts)
        for i in B:
            new[i] = t
        new = tuple(new)
        running = [i for i, s in enumerate(new) if s is not None and observed[i] is None]
        epoch = min((new[i] + g.worlds[w].durations[i] for w in support for i in running), default=inf)
        future = [r for i, r in enumerate(release) if new[i] is None and r > t and not never[i]]
        if future:
            epoch = min(epoch, min(future))
        parts = {}
        for w in support:
            world = g.worlds[w]
            seen = tuple((i, world.outcomes[i]) for i in running if new[i] + world.durations[i] == epoch)
            parts.setdefault(seen, []).append(w)
        for seen, ws in parts.items():
            obs = list(observed)
            for i, x in seen:
                obs[i] = x
            local = bool(seen) or problem.dispatch == "TIMED"
            stack.append((epoch, tuple(ws), new, tuple(obs), local))
    table = tuple(map(tuple, table))
    if deadlines is not None:
        worst = value[0]
        return {"status": "SAT" if worst <= 0 else "UNSAT", "slack": worst, "states": counter[0],
                "starts": table, "seconds": perf_counter() - began}
    from .causal_capacity import verify_policy

    replay = verify_policy(problem, table, mode=contract.mode, offset=contract.offset, slope=contract.slope)
    claimed = key_of(value)
    replayed = replay["value"]
    as_key = (replayed,) if not isinstance(replayed, tuple) else replayed
    if contract.mode in ("affine_charge",):
        as_key = (replayed,)
    if as_key != claimed:
        raise AssertionError(f"Reference optimum {claimed} differs from replay {as_key}")
    return {
        "status": "OPTIMAL",
        "value": replayed,
        "states": counter[0],
        "seconds": perf_counter() - began,
        "starts": table,
        "completion": replay["completion"],
        "paid": replay["paid"],
        "scope": f"FLEXIBLE_EVENT_POLICY_{problem.dispatch}",
        "actions": "ALL_LEGAL" if every else "REQUIRED_UNION",
        "exact": actions != "required" or problem.dispatch == "TIMED",
    }


def flexible_observation(problem):
    """True when a mandatory observation shares a binding pool with other work."""
    g = problem.model
    caps, demands = problem.physical_resources()
    for r, c in enumerate(caps):
        back = [i for i in g.backbone if demands[i][r]]
        other = [i for i in range(len(g.operations)) if i not in g.backbone and demands[i][r]]
        if back and other and sum(demands[i][r] for i in back + other) > c:
            return True
    return False


def smt_query(problem, D, *, timeout_ms=4000):
    """Reference A: exact-real flexible SMT feasibility at a deadline vector."""
    from .capacity_reference import symbolic_physical

    if problem.dispatch == "INFORMATION_EVENT" or problem.model.public_releases:
        return "UNSUPPORTED"
    return symbolic_physical(problem, tuple(D), flexible=True, timeout_ms=timeout_ms)
