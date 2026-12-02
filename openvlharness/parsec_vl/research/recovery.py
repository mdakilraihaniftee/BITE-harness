"""Track D: alternative fulfillment, robust nonanticipative viability and recovery certificates.

Formal model (single declaration, D1/D2)
----------------------------------------
* Operations V with an owning actor, a nonnegative integer charge, and
  *alternative* prerequisite sets ``requires_any`` (a DNF: the operation may
  start once every operation of at least one listed set has completed with a
  successful outcome). ``((),)`` means no prerequisite.
* Finite supported worlds. A world fixes every operation's outcome label
  (``"failed"`` means paid but unusable; any other label is a successful,
  reusable result whose label is the observation) and the world's evidence
  requirements. A requirement is a tuple of alternative routes; a route is a
  set of operations that must all have completed successfully.
* Budgets: a global coordinate and one coordinate per actor. A dispatched
  operation is charged irreversibly; failed operations stay charged.
* Information: a completed operation reveals its outcome label. The support
  is the set of worlds consistent with every revealed label.

Abstraction used for viability: all paid work completes, with its declared
outcome, before the next recovery decision. Recovery has no deadline, so
waiting for running work never reduces viability, and dispatching one
operation at a time with intermediate observation weakly dominates any batch
(a batch is simulated by its elements in any order, ignoring observations;
prerequisites are monotone in the completed set). Durations are therefore
irrelevant for viability and only matter for operational scheduling.

``viable(P, S)``: every world in S already satisfies its requirements, or
some legal affordable operation o has every outcome-successor viable. This
is standard strong contingent planning (AND-OR search); no originality is
claimed for the recursion.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass
from time import perf_counter

FAIL = "failed"


@dataclass(frozen=True)
class ROp:
    name: str
    actor: int = 0
    cost: int = 1
    requires_any: tuple[tuple[int, ...], ...] = ((),)
    duration: int = 100  # ms; only used by the single-worker operational objective


@dataclass(frozen=True)
class RWorld:
    weight: int
    outcomes: tuple[str, ...]
    requirements: tuple[tuple[tuple[int, ...], ...], ...]


@dataclass(frozen=True)
class RInstance:
    name: str
    ops: tuple[ROp, ...]
    worlds: tuple[RWorld, ...]
    budget: int
    actor_budgets: tuple[int, ...]
    family: str = ""

    def __post_init__(self):
        n = len(self.ops)
        if not self.ops or not self.worlds:
            raise ValueError("Nonempty operations and worlds required")
        if len({op.name for op in self.ops}) != n:
            raise ValueError("Operation names must be unique")
        if any(b < 0 for b in (self.budget, *self.actor_budgets)):
            raise ValueError("Budgets must be nonnegative")
        for op in self.ops:
            if op.cost < 0 or op.duration < 0 or not 0 <= op.actor < len(self.actor_budgets):
                raise ValueError("Invalid operation cost or actor")
            if not op.requires_any or any(not 0 <= d < n for alt in op.requires_any for d in alt):
                raise ValueError("Invalid prerequisite structure")
        for world in self.worlds:
            if world.weight <= 0 or len(world.outcomes) != n:
                raise ValueError("Each world needs a positive weight and one outcome per operation")
            if any(not route or any(not 0 <= i < n for i in route) for req in world.requirements for route in req):
                raise ValueError("Routes must be nonempty sets of declared operations")
            if any(not req for req in world.requirements):
                raise ValueError("A requirement needs at least one route")


# --------------------------------------------------------------- semantics


class Model:
    """Shared, deliberately small semantic layer for solvers and baselines."""

    def __init__(self, instance: RInstance):
        self.inst = instance
        self.n = len(instance.ops)
        self.budgets = (instance.budget, *instance.actor_budgets)

    def vector(self, ops) -> tuple[int, ...]:
        actors = [0] * len(self.inst.actor_budgets)
        for i in ops:
            actors[self.inst.ops[i].actor] += self.inst.ops[i].cost
        return (sum(actors), *actors)

    def affordable(self, ops) -> bool:
        return all(c <= b for c, b in zip(self.vector(ops), self.budgets))

    def good(self, i, world) -> bool:
        return self.inst.worlds[world].outcomes[i] != FAIL

    def legal(self, i, paid, support) -> bool:
        """Prerequisites hold in every supported world (identical by consistency)."""
        w = support[0]
        return i not in paid and any(all(d in paid and self.good(d, w) for d in alt)
                                     for alt in self.inst.ops[i].requires_any)

    def satisfied(self, world, paid) -> bool:
        return all(any(all(i in paid and self.good(i, world) for i in route) for route in req)
                   for req in self.inst.worlds[world].requirements)

    def split(self, support, batch):
        parts = {}
        for w in support:
            key = tuple(self.inst.worlds[w].outcomes[i] for i in batch)
            parts.setdefault(key, []).append(w)
        return {k: tuple(v) for k, v in parts.items()}

    def root_support(self):
        return tuple(range(len(self.inst.worlds)))

    def state_error(self, paid, support, *, known_world=False):
        """Validate a completed paid state under the declared observation contract."""
        if len(set(paid)) != len(paid) or any(type(i) is not int or not 0 <= i < self.n for i in paid):
            return "invalid or repeated paid operation"
        if (not support or len(set(support)) != len(support)
                or any(type(w) is not int or not 0 <= w < len(self.inst.worlds) for w in support)):
            return "invalid or empty support"
        if not self.affordable(paid):
            return "initial paid budget exceeded"
        outcomes = self.inst.worlds[support[0]].outcomes
        compatible = {w for w, world in enumerate(self.inst.worlds)
                      if all(world.outcomes[i] == outcomes[i] for i in paid)}
        if (known_world and len(support) != 1) or (not known_world and compatible != set(support)):
            return "support does not match observed paid outcomes"
        # Replay a topological ordering of the paid subgraph with the
        # prerequisites' actual successful outcomes.
        done = set()
        while len(done) < len(paid):
            ready = {i for i in paid if self.legal(i, done, support)}
            if not ready:
                return "paid prerequisites were never satisfied"
            done.update(ready)
        return None


# --------------------------------------------------------------- exact AND-OR


class Limit(Exception):
    pass


@dataclass
class Stats:
    states: int = 0
    hits: int = 0
    expansions: int = 0
    seconds: float = 0.0


class Exact:
    """Memoised strong-contingent viability with explicit certificate extraction.

    ``persistent=True`` keeps the transposition table across queries: the
    standard generic incremental technique (cached subproblem results).
    """

    def __init__(self, instance, *, persistent=False, max_states=2_000_000, timeout=60.0):
        self.m = Model(instance)
        self.persistent = persistent
        self.memo: dict = {}
        self.max_states, self.timeout = max_states, timeout
        self.stats = Stats()

    def _order(self, paid, support):
        ops = [i for i in range(self.m.n) if self.m.legal(i, paid, support)
               and self.m.affordable(paid | {i})]
        # Prefer operations that appear in some route of a supported world.
        useful = {i for w in support for req in self.m.inst.worlds[w].requirements for r in req for i in r}
        return sorted(ops, key=lambda i: (i not in useful, self.m.inst.ops[i].cost, i))

    def viable(self, paid, support, deadline):
        key = (paid, support)
        if key in self.memo:
            self.stats.hits += 1
            return self.memo[key]
        self.stats.states += 1
        self._query_states += 1
        if self._query_states > self.max_states or perf_counter() > deadline:
            raise Limit
        if all(self.m.satisfied(w, paid) for w in support):
            self.memo[key] = ("done",)
            return self.memo[key]
        result = None
        for i in self._order(paid, support):
            self.stats.expansions += 1
            new = paid | {i}
            if all(self.viable(new, part, deadline) is not None for part in self.m.split(support, (i,)).values()):
                result = ("op", i)
                break
        self.memo[key] = result
        return result

    def solve(self, paid=frozenset(), support=None):
        """Return (status, certificate or None)."""
        support = self.m.root_support() if support is None else tuple(support)
        return self._solve(tuple(paid), support, known_world=False)

    def _solve(self, paid, support, *, known_world):
        if self.m.state_error(paid, support, known_world=known_world):
            return "INVALID_INPUT", None
        support = tuple(sorted(support))
        paid = frozenset(paid)
        if not self.persistent:
            self.memo = {}
        self._query_states = 0
        began = perf_counter()
        try:
            value = self.viable(paid, support, began + self.timeout)
        except Limit:
            self.stats.seconds += perf_counter() - began
            return "LIMIT", None
        self.stats.seconds += perf_counter() - began
        if value is None:
            return "INFEASIBLE", None
        return "FEASIBLE", self.extract(paid, support)

    def extract(self, paid, support):
        decision = self.memo[(paid, support)]
        if decision[0] == "done":
            return {"support": list(support), "action": None}
        i = decision[1]
        return {"support": list(support), "action": i,
                "children": {"|".join(k): self.extract(paid | {i}, part)
                             for k, part in self.m.split(support, (i,)).items()}}

    def admissible(self, paid, support, batch):
        """Exact three-valued label for dispatching ``batch`` now."""
        paid, support, batch = tuple(paid), tuple(support), tuple(batch)
        if (self.m.state_error(paid, support) or len(set(batch)) != len(batch)
                or any(type(i) is not int or not 0 <= i < self.m.n for i in batch)):
            return "INVALID_INPUT", None
        paid, batch = frozenset(paid), tuple(sorted(batch))
        if any(not self.m.legal(i, paid, support) for i in batch) or not self.m.affordable(paid | set(batch)):
            return "PROVEN_INADMISSIBLE", None
        parts = self.m.split(support, batch)
        certs = {}
        limited = False
        for key, part in parts.items():
            status, cert = self.solve(paid | set(batch), part)
            if status == "LIMIT":
                limited = True
            if status == "INFEASIBLE":
                return "PROVEN_INADMISSIBLE", None
            if status == "INVALID_INPUT":
                return "INVALID_INPUT", None
            certs["|".join(key)] = cert
        return ("NOT_CERTIFIED", None) if limited else ("CERTIFIED_ADMISSIBLE", certs)


# ------------------------------------------------------ independent checks


def verify(instance, paid, support, cert, *, max_depth=None):
    """Independent replay of every supported world through a certificate.

    Checks coverage, nonanticipative navigation (children are keyed only by
    revealed outcome labels and each node's recorded support must equal the
    worlds that reach it), legality from successful prerequisites, global and
    actor budgets including paid work, terminal satisfaction and progress
    (each step pays a new operation; depth bounded by the operation count).
    Returns (ok, reason, worlds_checked, steps).
    """
    ops, worlds = instance.ops, instance.worlds
    n = len(ops)
    budgets = (instance.budget, *instance.actor_budgets)
    max_depth = n if max_depth is None else max_depth
    paid, support = tuple(paid), tuple(support)
    invalid = Model(instance).state_error(paid, support)
    if invalid:
        return False, invalid, 0, 0
    if not isinstance(cert, dict):
        return False, "invalid certificate", 0, 0

    def spend(ids):
        per = [0] * len(instance.actor_budgets)
        for i in ids:
            per[ops[i].actor] += ops[i].cost
        return (sum(per), *per)

    reach = {}
    steps = 0
    for w in support:
        node, have, depth = cert, set(paid), 0
        while True:
            steps += 1
            reach.setdefault(id(node), (node, set()))[1].add(w)
            if node.get("action") is None:
                for req in worlds[w].requirements:
                    if not any(all(i in have and worlds[w].outcomes[i] != FAIL for i in route) for route in req):
                        return False, f"world {w} terminal without requirement {req}", len(support), steps
                break
            i = node["action"]
            if not isinstance(i, int) or not 0 <= i < n or i in have:
                return False, f"world {w}: invalid or repeated operation {i}", len(support), steps
            if not any(all(d in have and worlds[w].outcomes[d] != FAIL for d in alt) for alt in ops[i].requires_any):
                return False, f"world {w}: prerequisites of {i} not satisfied", len(support), steps
            have.add(i)
            if any(c > b for c, b in zip(spend(have), budgets)):
                return False, f"world {w}: budget exceeded after {i}", len(support), steps
            depth += 1
            if depth > max_depth:
                return False, "nonterminating certificate", len(support), steps
            child = node.get("children", {}).get(worlds[w].outcomes[i])
            if child is None:
                return False, f"world {w}: missing branch for outcome {worlds[w].outcomes[i]}", len(support), steps
            node = child
    for node, members in reach.values():
        if set(node.get("support", members)) != members:
            return False, "node support differs from the worlds reaching it", len(support), steps
    return True, "ok", len(support), steps


def enumerate_viable(instance, paid=frozenset(), support=None):
    """Independent bottom-up viability over all (paid set, support) pairs (tiny instances).

    Uses bit masks and its own legality/budget code; shares nothing with ``Exact``.
    """
    ops, worlds = instance.ops, instance.worlds
    n, k = len(ops), len(worlds)
    budgets = (instance.budget, *instance.actor_budgets)
    support = tuple(range(k)) if support is None else tuple(support)

    def spend(mask):
        per = [0] * len(instance.actor_budgets)
        for i in range(n):
            if mask >> i & 1:
                per[ops[i].actor] += ops[i].cost
        return (sum(per), *per)

    def fits(mask):
        return all(c <= b for c, b in zip(spend(mask), budgets))

    def good(i, w):
        return worlds[w].outcomes[i] != FAIL

    def done(mask, w):
        return all(any(all(mask >> i & 1 and good(i, w) for i in route) for route in req) for req in worlds[w].requirements)


    @functools.cache
    def win(mask, sup):
        if all(done(mask, w) for w in sup):
            return True
        w0 = sup[0]
        for i in range(n):
            if mask >> i & 1:
                continue
            if not any(all(mask >> d & 1 and good(d, w0) for d in alt) for alt in ops[i].requires_any):
                continue
            nxt = mask | 1 << i
            if not fits(nxt):
                continue
            groups = {}
            for w in sup:
                groups.setdefault(worlds[w].outcomes[i], []).append(w)
            if all(win(nxt, tuple(g)) for g in groups.values()):
                return True
        return False

    mask = 0
    for i in paid:
        mask |= 1 << i
    return fits(mask) and win(mask, support)


def per_world_affordable(instance, paid=frozenset(), support=None, **limits):
    """Independent per-world (clairvoyant) feasibility: a relaxation, not a certificate."""
    solver = Exact(instance, **limits)
    support = solver.m.root_support() if support is None else tuple(support)
    paid = tuple(paid)
    if not support or len(set(support)) != len(support):
        return "INVALID_INPUT", {}
    labels = {}
    for w in support:
        status, _ = solver._solve(paid, (w,), known_world=True)
        labels[w] = status
    if any(v == "INVALID_INPUT" for v in labels.values()):
        return "INVALID_INPUT", labels
    if all(v == "FEASIBLE" for v in labels.values()):
        return "FEASIBLE", labels
    if any(v == "INFEASIBLE" for v in labels.values()):
        return "INFEASIBLE", labels
    return "LIMIT", labels


# ------------------------------------------------------ analytical witnesses


def nonanticipativity_witness() -> RInstance:
    """§94: per-world affordable, robustly nonviable.

    Budget 2; a, b, q cost 1; q may run after a or after b and reveals the
    world. World A requires {a, q}; world B requires {b, q}.
    """
    ops = (ROp("a"), ROp("b"), ROp("q", requires_any=((0,), (1,))))
    return RInstance("nonanticipativity-witness", ops, (
        RWorld(1, ("ok", "ok", "A"), (((0, 2),),)),
        RWorld(1, ("ok", "ok", "B"), (((1, 2),),)),
    ), 2, (2,), "witness")


# ------------------------------------------------- D1: protected revelation


def d1_certificate(instance, paid, support, reveal, **limits):
    """Per-world witnesses under protected revelation (D1).

    Applies when (i) the observation set ``reveal`` can be executed from
    ``paid`` in a fixed order with prerequisites that succeed in every
    supported world, (ii) its outcome signature separates every supported
    world, and (iii) for every world a single-world recovery exists from
    ``paid ∪ reveal``. Then dispatching ``reveal`` and following the world's
    own witness is a nonanticipative policy: before revelation every world
    takes the same actions, and afterwards the world is known.
    Returns (status, certificate): status is "CERTIFIED", "NOT_APPLICABLE" or
    "NO_WITNESS". The certificate is always passed to ``verify`` by callers.
    """
    m = Model(instance)
    support = tuple(support)
    order, have = [], set(paid)
    pending = [i for i in reveal if i not in have]
    while pending:
        ready = [i for i in pending if any(all(d in have and all(m.good(d, w) for w in support) for d in alt)
                                           for alt in instance.ops[i].requires_any)]
        if not ready:
            return "NOT_APPLICABLE", None
        order.append(ready[0])
        have.add(ready[0])
        pending.remove(ready[0])
    signatures = {tuple(instance.worlds[w].outcomes[i] for i in reveal) for w in support}
    if len(signatures) != len(support):
        return "NOT_APPLICABLE", None
    witnesses = {}
    for w in support:
        status, cert = Exact(instance, **limits).solve(frozenset(have), (w,))
        if status != "FEASIBLE":
            return ("UNKNOWN" if status == "LIMIT" else "NO_WITNESS"), None
        witnesses[w] = cert

    def build(position, members, current):
        if position == len(order):
            (w,) = members
            return witnesses[w]
        i = order[position]
        children = {}
        for key, part in m.split(members, (i,)).items():
            children[key[0]] = build(position + 1, part, current | {i})
        return {"support": list(members), "action": i, "children": children}

    return "CERTIFIED", build(0, support, set(paid))


# ------------------------------------------------- operational opportunity


class Operational:
    """Exact expected objective of robust nonanticipative recovery policies (single worker).

    Regime: one worker executes operations sequentially; each executed
    operation contributes ``duration + cost_weight * cost`` (evidence-ready time
    and charges are both additive in this regime). Only actions whose every
    successor stays viable are allowed, so every evaluated policy is robust.
    ``allowed`` restricts the operation set (e.g. precommitted fixed routes).
    """

    def __init__(self, instance, *, cost_weight=250, allowed=None, max_states=2_000_000, timeout=120.0):
        self.m = Model(instance)
        self.viability = Exact(instance, persistent=True, max_states=max_states, timeout=timeout)
        self.lam = cost_weight
        self.allowed = None if allowed is None else frozenset(allowed)
        self.memo = {}
        self.deadline = None
        self.max_states = max_states
        if cost_weight < 0:
            raise ValueError("Cost weight must be nonnegative")

    def step(self, i):
        op = self.m.inst.ops[i]
        return op.duration + self.lam * op.cost

    def weight(self, support):
        return sum(self.m.inst.worlds[w].weight for w in support)

    def candidate_statuses(self, paid, support):
        for i in range(self.m.n):
            if self.allowed is not None and i not in self.allowed:
                continue
            if not self.m.legal(i, paid, support) or not self.m.affordable(paid | {i}):
                continue
            statuses = {self.viability.solve(paid | {i}, part)[0]
                        for part in self.m.split(support, (i,)).values()}
            if "INVALID_INPUT" in statuses:
                raise ValueError("Invalid internally generated recovery state")
            if "INFEASIBLE" not in statuses:
                yield i, statuses == {"FEASIBLE"}

    def candidates(self, paid, support):
        return [i for i, certified in self.candidate_statuses(paid, support) if certified]

    def value(self, paid, support):
        key = (paid, support)
        if key in self.memo:
            return self.memo[key]
        if len(self.memo) > self.max_states or perf_counter() > self.deadline:
            raise Limit
        if all(self.m.satisfied(w, paid) for w in support):
            self.memo[key] = (0.0, None)
            return self.memo[key]
        best = (None, None)
        total = self.weight(support)
        unresolved = []
        for i, certified in self.candidate_statuses(paid, support):
            if not certified:
                unresolved.append(self.step(i))
                continue
            v = self.step(i)
            lower = v
            try:
                for part in self.m.split(support, (i,)).values():
                    sub, _ = self.value(paid | {i}, part)
                    if sub is None:
                        v = None
                        break
                    v += self.weight(part) / total * sub
            except Limit:
                unresolved.append(lower)
                continue
            if v is not None and (best[0] is None or v < best[0]):
                best = (v, i)
        if unresolved and (best[0] is None or min(unresolved) < best[0]):
            raise Limit
        self.memo[key] = best
        return best

    def optimum(self, paid=frozenset(), support=None):
        support = self.m.root_support() if support is None else tuple(support)
        paid = tuple(paid)
        if self.m.state_error(paid, support):
            return None, "INVALID_INPUT"
        self.deadline = perf_counter() + self.viability.timeout
        try:
            value = self.value(frozenset(paid), tuple(sorted(support)))[0]
            return (None, "INFEASIBLE") if value is None else (value, "EXACT")
        except Limit:
            return None, "LIMIT"

    def evaluate(self, policy, paid=frozenset(), support=None):
        """Exact expected objective of a nonanticipative policy(paid, support) -> op."""
        support = self.m.root_support() if support is None else tuple(support)
        paid = tuple(paid)
        if self.m.state_error(paid, support):
            raise ValueError("Invalid operational evaluation state")
        return self._evaluate(policy, frozenset(paid), tuple(sorted(support)))

    def _evaluate(self, policy, paid, support):
        if all(self.m.satisfied(w, paid) for w in support):
            return 0.0
        i = policy(paid, support)
        if i is None:
            return None
        if (type(i) is not int or not 0 <= i < self.m.n or not self.m.legal(i, paid, support)
                or not self.m.affordable(paid | {i}) or (self.allowed is not None and i not in self.allowed)):
            raise ValueError("Illegal operational policy dispatch")
        total = self.weight(support)
        v = self.step(i)
        for part in self.m.split(support, (i,)).values():
            sub = self._evaluate(policy, paid | {i}, part)
            if sub is None:
                return None
            v += self.weight(part) / total * sub
        return v

    def rollout(self, base):
        """One-step rollout over a base policy with exact expected continuation (nonanticipative)."""
        cache = {}

        def continuation(paid, support):
            key = (paid, support)
            if key not in cache:
                cache[key] = self.evaluate(base, paid, support)
            return cache[key]

        def policy(paid, support):
            total = self.weight(support)
            best = (None, None)
            for i in self.candidates(paid, support):
                v = self.step(i)
                for part in self.m.split(support, (i,)).values():
                    sub = continuation(paid | {i}, part)
                    if sub is None:
                        v = None
                        break
                    v += self.weight(part) / total * sub
                if v is not None and (best[0] is None or v < best[0]):
                    best = (v, i)
            return best[1] if best[1] is not None else base(paid, support)
        return policy

    def greedy(self, key):
        """Protected myopic route policy: viable candidate that serves an open requirement, by key."""
        def policy(paid, support):
            useful = {i for w in support for req in self.m.inst.worlds[w].requirements
                      if not any(all(j in paid and self.m.good(j, w) for j in r) for r in req)
                      for r in req for i in r}
            options = self.candidates(paid, support)
            preferred = [i for i in options if i in useful] or options
            if not preferred:
                return None
            return min(preferred, key=lambda i: (key(self.m.inst.ops[i]), i))
        return policy


__all__ = [name for name in globals() if not name.startswith("_")]
