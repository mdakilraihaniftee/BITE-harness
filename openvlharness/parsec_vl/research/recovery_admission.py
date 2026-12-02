"""Track D admission methods: baselines, certificate reuse, local repair.

All methods answer the same query: may batch A be dispatched at observable
state (P, S)? Exact labels come from ``Exact.admissible``.

Methods
-------
hard            c(P ∪ A) <= B.
fixed_route     Commit up front to the cheapest route per requirement (and its
                first prerequisite alternative, recursively) and apply the
                fixed-obligation scenario-wise test with those sets.
                Sound only under protected revelation (D1); measured, not assumed.
conservative    Summed union of every route of every requirement over all
                supported worlds (plus prerequisites): safe when its own
                fixed policy completes, potentially very conservative.
per_world       Independent per-world (clairvoyant) feasibility after A: a
                relaxation; can be false-safe under progressive information.
fresh           Exact AND-OR solve from scratch for every query.
incremental     Exact AND-OR with a persistent transposition table across queries
                (generic cached-subproblem incrementality).
reuse           Transform the current certificate to the post-admission state
                (skip operations already paid by A, restrict to each outcome part),
                then verify independently. Reject (NOT_CERTIFIED) on failure.
repair          ``reuse``; on failure repair the failing branches bottom-up with
                bounded exact subtree solves, then fall back to a bounded exact
                solve of the failing outcome part. Every result is verified.
"""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from .recovery import Exact, Model, verify

# -------------------------------------------------- fixed-obligation adapters


def _closure(model, ops, world):
    """Add the first satisfiable prerequisite alternative of each operation, recursively."""
    base = set(ops)
    out, stack = set(), list(ops)
    while stack:
        i = stack.pop()
        if i in out:
            continue
        out.add(i)
        alts = model.inst.ops[i].requires_any
        usable = [alt for alt in alts if all(model.good(d, world) for d in alt)] or list(alts)
        # Prefer an alternative already inside the committed set, then the cheapest.
        chosen = min(usable, key=lambda alt: (not set(alt) <= (base | out),
                                              sum(model.inst.ops[d].cost for d in alt if d not in base | out)))
        stack.extend(chosen)
    return out


def fixed_route_sets(model, support):
    sets = {}
    for w in support:
        chosen = set()
        for req in model.inst.worlds[w].requirements:
            route = min(req, key=lambda r: (sum(model.inst.ops[i].cost for i in r), r))
            chosen |= set(route)
        sets[w] = _closure(model, chosen, w)
    return sets


def fixed_route(model, paid, support, batch):
    if not model.affordable(set(paid) | set(batch)):
        return False
    sets = fixed_route_sets(model, support)
    return all(model.affordable(set(paid) | set(batch) | sets[w]) for w in support)


def conservative(model, paid, support, batch):
    union = set()
    for w in support:
        for req in model.inst.worlds[w].requirements:
            for route in req:
                union |= _closure(model, route, w)
    return model.affordable(set(paid) | set(batch) | union)


def hard(model, paid, support, batch):
    return model.affordable(set(paid) | set(batch))


# -------------------------------------------------- certificate transforms


def restrict(model, cert, paid, part):
    """Follow ``cert`` for the worlds in ``part`` given extra paid operations.

    Nodes whose action is already paid are skipped by descending into the
    child of the (known, common) outcome. Decisions are unchanged, so the
    result stays nonanticipative: it uses a coarsening of the new history.
    """
    if not part:
        return None
    node = cert
    while node.get("action") is not None and node["action"] in paid:
        outcome = model.inst.worlds[part[0]].outcomes[node["action"]]
        node = node.get("children", {}).get(outcome)
        if node is None:
            return None
    if node.get("action") is None:
        return {"support": list(part), "action": None}
    i = node["action"]
    children = {}
    for key, sub in model.split(part, (i,)).items():
        child = node.get("children", {}).get(key[0])
        if child is None:
            return None
        restricted = restrict(model, child, paid | {i}, sub)
        if restricted is None:
            return None
        children[key[0]] = restricted
    return {"support": list(part), "action": i, "children": children}


@dataclass
class Counters:
    queries: int = 0
    reuse_verified: int = 0
    repaired: int = 0
    fallback_solves: int = 0
    not_certified: int = 0
    proven_inadmissible: int = 0
    verify_seconds: float = 0.0
    repair_seconds: float = 0.0
    solver_states: int = 0
    invalidated_nodes: int = 0
    reused_nodes: int = 0


def _size(cert):
    if cert is None:
        return 0
    return 1 + sum(_size(c) for c in cert.get("children", {}).values())


class CertificateAdmission:
    """Maintain a verified recovery certificate; reuse, optionally repair, revalidate."""

    def __init__(self, instance, *, repair=True, max_states=200_000, timeout=5.0):
        self.inst = instance
        self.model = Model(instance)
        self.repair_enabled = repair
        self.max_states, self.timeout = max_states, timeout
        self.c = Counters()
        self.cert = None  # certificate valid at the current (paid, support)

    def initialise(self, paid, support):
        status, cert = Exact(self.inst, max_states=10 * self.max_states, timeout=10 * self.timeout).solve(paid, support)
        self.cert = cert
        return status

    def _verify(self, paid, part, cert):
        began = perf_counter()
        ok = cert is not None and verify(self.inst, paid, part, cert)[0]
        self.c.verify_seconds += perf_counter() - began
        return ok

    def _solve(self, paid, part):
        solver = Exact(self.inst, max_states=self.max_states, timeout=self.timeout)
        status, cert = solver.solve(paid, part)
        self.c.solver_states += solver.stats.states
        return status, cert

    def _repair(self, paid, part, cert):
        """Bottom-up branch-local repair; returns (status, certificate)."""
        if cert is None:
            return self._solve(paid, part)
        if self._verify(paid, part, cert):
            self.c.reused_nodes += _size(cert)
            return "FEASIBLE", cert
        action = cert.get("action")
        if action is not None and self.model.legal(action, paid, part) and self.model.affordable(paid | {action}):
            children, ok = {}, True
            for key, sub in self.model.split(part, (action,)).items():
                child = cert.get("children", {}).get(key[0])
                status, fixed = self._repair(paid | {action}, sub, child)
                if status != "FEASIBLE":
                    ok = False
                    break
                children[key[0]] = fixed
            if ok:
                return "FEASIBLE", {"support": list(part), "action": action, "children": children}
        self.c.invalidated_nodes += 1
        return self._solve(paid, part)

    def admit(self, paid, support, batch):
        """Return (label, certificates per outcome part)."""
        self.c.queries += 1
        paid, support, batch = tuple(paid), tuple(support), tuple(batch)
        m = self.model
        if (m.state_error(paid, support) or len(set(batch)) != len(batch)
                or any(type(i) is not int or not 0 <= i < m.n for i in batch)):
            return "INVALID_INPUT", None
        paid, batch = frozenset(paid), tuple(sorted(batch))
        if any(not m.legal(i, paid, support) for i in batch) or not m.affordable(paid | set(batch)):
            self.c.proven_inadmissible += 1
            return "PROVEN_INADMISSIBLE", None
        new = paid | set(batch)
        certs, repaired = {}, False
        for key, part in m.split(support, batch).items():
            candidate = restrict(m, self.cert, new, part) if self.cert is not None else None
            if self._verify(new, part, candidate):
                certs[key] = candidate
                continue
            if not self.repair_enabled:
                self.c.not_certified += 1
                return "NOT_CERTIFIED", None
            began = perf_counter()
            status, fixed = self._repair(new, part, candidate)
            self.c.repair_seconds += perf_counter() - began
            if status == "INFEASIBLE":
                self.c.proven_inadmissible += 1
                return "PROVEN_INADMISSIBLE", None
            if status != "FEASIBLE" or not self._verify(new, part, fixed):
                self.c.not_certified += 1
                return "NOT_CERTIFIED", None
            certs[key] = fixed
            repaired = True
        self.c.repaired += repaired
        self.c.reuse_verified += not repaired
        return "CERTIFIED_ADMISSIBLE", certs

    def commit(self, paid, support, batch, certs, observed_key):
        """After dispatch and observation, keep the branch certificate (or the old one on rejection)."""
        if certs is not None:
            self.cert = certs[observed_key]

    def advance_rejected(self, paid, support, outcome_support):
        """Follow the maintained certificate's own action when nothing was admitted."""
        self.cert = restrict(self.model, self.cert, frozenset(paid), outcome_support) if self.cert else None


class FreshAdmission:
    def __init__(self, instance, *, persistent=False, max_states=200_000, timeout=5.0):
        self.solver = Exact(instance, persistent=persistent, max_states=max_states, timeout=timeout)

    def admit(self, paid, support, batch):
        label, certs = self.solver.admissible(paid, support, batch)
        return label, certs


class HybridAdmission:
    """Verified certificate reuse first; generic persistent-memo exact solving on NOT_CERTIFIED.

    Labels equal the exact labels whenever the exact fallback completes, so the
    method is sound and loses no viable proposal; its only purpose is computation.
    """

    def __init__(self, instance, *, max_states=200_000, timeout=5.0):
        self.reuse = CertificateAdmission(instance, repair=False, max_states=max_states, timeout=timeout)
        self.exact = Exact(instance, persistent=True, max_states=max_states, timeout=timeout)
        self.fallbacks = 0

    @property
    def cert(self):
        return self.reuse.cert

    @cert.setter
    def cert(self, value):
        self.reuse.cert = value

    @property
    def c(self):
        return self.reuse.c

    def initialise(self, paid, support):
        return self.reuse.initialise(paid, support)

    def admit(self, paid, support, batch):
        label, certs = self.reuse.admit(paid, support, batch)
        if label != "NOT_CERTIFIED":
            return label, certs
        self.fallbacks += 1
        label, found = self.exact.admissible(frozenset(paid), support, batch)
        if found is not None:
            certs = {tuple(key.split("|")): cert for key, cert in found.items()}
        return label, certs
