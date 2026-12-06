"""Capacity-conditioned information separation and resource-induced acquisition
forcing (Additional Phase 3).

Fixed-query contract.  A *conditioning query* is a deadline vector D (entries
may be +inf).  Every statement derived here holds for every ORIGINAL feasible
nonanticipative policy pi of the capacity model whose evidence-ready
completion satisfies T_w(pi) <= D_w for every world w (worlds with D_w = +inf
are unconstrained).  Supported information contract: the model's validated
contract (backbone observations with start-independent durations and outcomes,
noninformative discretionary identities, world-invariant releases; models with
public releases are rejected because a release could distinguish worlds).

Facts (each carries a rule name, premise fact ids, exact side conditions and
the deadline coordinates it reads):

  PRESENT(w,o)            o is irreversibly acquired (executed) in world w
  LATEST(w,o) <= x        s_{w,o} <= x                    (o present)
  EARLIEST(w,o) >= e      s_{w,o} >= e  (strict: > e)     (if o executed)
  ORDER(w,i,j)            i completes before j starts      (i, j present)
  SEP(w,v) >= d           first legitimate distinction delta^pi(w,v) >= d
                          (strict: > d)
  INFEASIBLE              no original policy meets the conditioning query

Rules (proofs: docs/icaps2027/capacity_phase3/RESOURCE_ORDER_PROOF.md,
CONDITIONED_SEPARATION_PROOF.md, ACQUISITION_FORCING_PROOF.md):

  MANDATORY      o in M_w                                 => PRESENT(w,o)
  DEADLINE       o in M_w, D_w finite                     => LATEST <= D_w - p_w(o)
  BACKWARD       PRESENT(w,c), LATEST(w,c) <= x, j parent => PRESENT(w,j),
                                                             LATEST(w,j) <= x - p_w(j)
  RELEASE / PRECEDENCE / GUARD / ADOPTION  earliest starts (forward pass)
  ORDER          i,j present, incompatible on some pool r (a_ir + a_jr > k_r)
                 and e_j + p_j > q_i (>= when e_j strict) => ORDER(w,i,j)
                 [classical disjunctive reasoning, not claimed as new]
  ORDER_EARLIEST ORDER(w,i,j) => EARLIEST(w,j) >= EARLIEST(w,i) + p_i
  ORDER_LATEST   ORDER(w,i,j) => LATEST(w,i) <= LATEST(w,j) - p_i
  SEP_BASE       SEP(w,v) >= min_{h in H_wv} [max(E_wh, E_vh) + min(p_wh, p_vh)]
                 H_wv = backbone identities whose (duration, outcome) differ.
                 The first distinguishing observation has a common launch
                 (all actions before the first distinction are common), so
                 its start is >= both worlds' necessary earliest starts.
  SEP_PERMANENT  H_wv empty => SEP(w,v) = +inf
  SEP_CLOSURE    SEP(w,v) >= min(SEP(w,u), SEP(u,v))      (progressive refinement)
  FORCE          PRESENT(v,o), LATEST(v,o) <= x, SEP(w,v) >= d, x < d
                 (x <= d when strict)  => PRESENT(w,o), LATEST(w,o) <= x
                 [the launch precedes the distinction, so it is common]
  BUDGET / EMPTY_WINDOW / FLOOR / ORDER_CYCLE / FORCED_ILLEGAL => INFEASIBLE
  ENERGETIC      complete energetic overload of the present jobs' windows
  SHAVE          windows with q_h := a overload  =>  EARLIEST(w,h) > a

Every fact is derived only from earlier facts (ids strictly increase), so the
proof trace is a DAG: circular "assume a purchase, delay an observation, use
the delay to justify the purchase" support cannot be represented.

Levels (ablation of task Section 129):
  A  normalized separation (SEP_BASE from precedence earliest only) + forcing
  B  A + resource-order window propagation (information bounds unchanged)
  C  B + conditioned separation used only to tighten present identities
  D  B + conditioned separation forcing new acquisitions (one pass)
  E  D iterated to a bounded fixed point + SEP_CLOSURE + energetic SHAVE

Parametric mode.  With a direction d >= 0 every value is affine in t for
D(t) = D + t d.  Branches are decided at t = 0 (or t = 0+ with side='right')
and every premise comparison is recorded as an affine side condition; the
derivation therefore holds on the whole t-interval where all side conditions
hold (computed exactly).  Because a conclusion at D(t) applies to every policy
meeting D(t), the union over the interval gives strict-boundary implications
such as  T_A < 4 => K in P_B  for the three-operation witness.
"""

from fractions import Fraction as Q
from math import inf

from .progressive_model import fits

LEVELS = ("A", "B", "C", "D", "E")


# --------------------------------------------------------------- arithmetic
class Aff:
    """c + k t with exact rationals; c = +inf is an infinite constant."""

    __slots__ = ("c", "k")

    def __init__(self, c, k=0):
        self.c = c if c == inf else Q(c)
        self.k = Q(0) if c == inf else Q(k)

    def __add__(self, o):
        o = aff(o)
        if self.c == inf or o.c == inf:
            return Aff(inf)
        return Aff(self.c + o.c, self.k + o.k)

    __radd__ = __add__

    def __sub__(self, o):
        o = aff(o)
        if o.c == inf:
            raise ValueError("subtracting an infinite value")
        if self.c == inf:
            return Aff(inf)
        return Aff(self.c - o.c, self.k - o.k)

    def at(self, t):
        return inf if self.c == inf else self.c + self.k * t

    def __eq__(self, o):
        o = aff(o)
        return self.c == o.c and self.k == o.k

    def __hash__(self):
        return hash((self.c, self.k))

    def __repr__(self):
        return str(self.c) if not self.k else f"({self.c}{'+' if self.k > 0 else ''}{self.k}t)"

    def wire(self):
        return [self.c, self.k]


def aff(x):
    return x if isinstance(x, Aff) else Aff(x)


class Ctx:
    """Decides comparisons at t = 0 ('point') or t = 0+ ('right')."""

    def __init__(self, side="point"):
        if side not in ("point", "right"):
            raise ValueError("side")
        self.side = side

    def key(self, x):
        x = aff(x)
        return (x.c, x.k if self.side == "right" else 0)

    def lt(self, x, y):
        return self.key(x) < self.key(y)

    def le(self, x, y):
        return self.key(x) <= self.key(y)


def cond_interval(conds, side="point"):
    """Largest t-interval [0, hi) / [0, hi] ((0, ..) for 'right') where all hold.

    Each condition (lhs, op, rhs) with op in '<', '<=' is affine in t and holds
    at the reference point by construction.  Returns (hi, closed).
    """
    hi, closed = inf, False
    for lhs, op, rhs in conds:
        f = aff(lhs) - aff(rhs) if aff(rhs).c != inf else None
        if f is None:  # x < +inf (or <=) holds everywhere when x finite
            continue
        if f.c == inf:
            raise ValueError("infinite left side in a recorded condition")
        if f.k <= 0:
            continue
        root = -f.c / f.k
        c_closed = op == "<="
        if root < hi or (root == hi and not c_closed):
            hi, closed = root, c_closed if root < hi else closed and c_closed
    return hi, closed


# --------------------------------------------------------------- the engine
class Engine:
    def __init__(self, problem, D, *, level="E", direction=None, side="point",
                 rounds=20, floors=None, shave=None):
        if level not in LEVELS:
            raise ValueError("Unknown level")
        problem.validate()
        from .capacity_semantics import require_positive_durations

        require_positive_durations(problem)  # A7 defense in depth
        g = problem.model
        if g.public_releases:
            raise ValueError("UNSUPPORTED_PUBLIC_RELEASES")
        for i in g.backbone:
            if len({w.releases[i] for w in g.worlds}) > 1:
                raise ValueError("UNSUPPORTED_WORLD_DEPENDENT_BACKBONE_RELEASE")
        self.problem, self.g = problem, g
        self.m, self.N = len(g.worlds), len(g.operations)
        self.caps, self.dem = problem.physical_resources()
        self.level = level
        self.ctx = Ctx(side)
        self.side = side
        d = direction or (0,) * self.m
        self.D = tuple(Aff(inf) if x == inf else Aff(x, k) for x, k in zip(D, d))
        self.direction = tuple(d)
        self.rounds = rounds
        self.floors = floors
        self.shave_on = (level == "E") if shave is None else shave
        self.facts = []
        self.best = {}
        self.infeasible = None
        self.round_log = []
        self.parametric = any(d)

    # ------------------------------------------------------------ fact store
    def add(self, kind, key, value=None, strict=False, rule="", premises=(), conds=(),
            deadline=None, point_only=False, extra=None):
        f = {"id": len(self.facts), "kind": kind, "key": key, "value": value,
             "strict": strict, "rule": rule, "premises": tuple(premises),
             "conds": tuple(conds), "deadline": deadline, "point_only": point_only}
        if extra:
            f.update(extra)
        self.facts.append(f)
        if kind == "INFEASIBLE":
            if self.infeasible is None:
                self.infeasible = f["id"]
        else:
            self.best[(kind, *key)] = f["id"]
        return f["id"]

    def get(self, kind, *key):
        i = self.best.get((kind, *key))
        return None if i is None else self.facts[i]

    def present(self, w, o):
        return ("PRESENT", w, o) in self.best

    def dur(self, w, o):
        return self.g.worlds[w].durations[o]

    def stronger_lower(self, old, value, strict):
        if old is None:
            return True
        a, b = self.ctx.key(value), self.ctx.key(old["value"])
        return a > b or (a == b and strict and not old["strict"])

    def stronger_upper(self, old, value):
        return old is None or self.ctx.key(value) < self.ctx.key(old["value"])

    def set_earliest(self, w, o, value, strict, rule, premises, conds=(), point_only=False):
        old = self.get("EARLIEST", w, o)
        if self.stronger_lower(old, value, strict):
            self.add("EARLIEST", (w, o), aff(value), strict, rule, premises, conds,
                     point_only=point_only)
            return True
        return False

    def set_latest(self, w, o, value, rule, premises, conds=(), deadline=None):
        old = self.get("LATEST", w, o)
        if self.stronger_upper(old, value):
            self.add("LATEST", (w, o), aff(value), False, rule, premises, conds, deadline)
            return True
        return False

    def set_present(self, w, o, rule, premises, conds=()):
        if self.present(w, o):
            return False
        self.add("PRESENT", (w, o), None, False, rule, premises, conds)
        return True

    def set_sep(self, w, v, value, strict, rule, premises, conds=(), family="SEP"):
        a, b = min(w, v), max(w, v)
        old = self.get(family, a, b)
        if self.stronger_lower(old, value, strict):
            self.add(family, (a, b), aff(value), strict, rule, premises, conds)
            return True
        return False

    def fail(self, rule, premises, conds=(), point_only=False, extra=None):
        if self.infeasible is None:
            self.add("INFEASIBLE", (rule,), None, False, rule, premises, conds,
                     point_only=point_only, extra=extra)

    # ------------------------------------------------------------- rules
    def initial(self):
        g = self.g
        for w, world in enumerate(g.worlds):
            for o in sorted(world.required):
                self.set_present(w, o, "MANDATORY", ())
                if self.D[w].c != inf:
                    self.set_latest(w, o, self.D[w] - self.dur(w, o), "DEADLINE",
                                    (self.best[("PRESENT", w, o)],), deadline=w)
            if self.floors is not None and self.D[w].c != inf:
                f = self.floors[w]
                if f != inf and self.ctx.lt(self.D[w], f):
                    self.fail("FLOOR", (), ((self.D[w], "<", Aff(f)),),
                              extra={"world": w, "floor": f, "deadline_world": w})
                    self.facts[-1]["deadline"] = w

    def forward(self):
        g = self.g
        changed = False
        order = sorted(range(self.N), key=lambda i: (i not in g.backbone, i))
        for w, world in enumerate(g.worlds):
            for o in order:
                r = world.releases[o]
                if r is not None:
                    changed |= self.set_earliest(w, o, Aff(r), False, "RELEASE", ())
                op = g.operations[o]
                sources = [(p, "PRECEDENCE") for p in op.parents]
                if not op.speculative:
                    sources += [(j, "GUARD") for j, _ in op.guard]
                if g.adoption == "adopted":
                    sources += [(j, "ADOPTION") for p in op.parents for j, _ in g.operations[p].guard]
                for j, rule in sources:
                    e = self.get("EARLIEST", w, j)
                    if e is None:
                        continue
                    changed |= self.set_earliest(w, o, e["value"] + self.dur(w, j), e["strict"],
                                                 rule, (e["id"],))
        return changed

    def order_earliest(self):
        changed = False
        for key, fid in list(self.best.items()):
            if key[0] != "ORDER":
                continue
            _, w, i, j = key
            e = self.get("EARLIEST", w, i)
            if e is not None:
                changed |= self.set_earliest(w, j, e["value"] + self.dur(w, i), e["strict"],
                                             "ORDER_EARLIEST", (fid, e["id"]))
        return changed

    def backward(self):
        g = self.g
        changed = False
        for w in range(self.m):
            for c in range(self.N - 1, -1, -1):
                if not self.present(w, c):
                    continue
                pc = self.best[("PRESENT", w, c)]
                for j in g.operations[c].parents:
                    changed |= self.set_present(w, j, "BACKWARD", (pc,))
                    lc = self.get("LATEST", w, c)
                    if lc is not None:
                        changed |= self.set_latest(w, j, lc["value"] - self.dur(w, j), "BACKWARD",
                                                   (lc["id"], self.best[("PRESENT", w, j)]))
        for key, fid in list(self.best.items()):
            if key[0] != "ORDER":
                continue
            _, w, i, j = key
            lj = self.get("LATEST", w, j)
            if lj is not None:
                changed |= self.set_latest(w, i, lj["value"] - self.dur(w, i), "ORDER_LATEST",
                                           (fid, lj["id"]))
        return changed

    def incompatible(self, i, j):
        return [r for r, c in enumerate(self.caps) if self.dem[i][r] + self.dem[j][r] > c]

    def orders(self):
        changed = False
        for w in range(self.m):
            jobs = [o for o in range(self.N) if self.present(w, o)]
            for i in jobs:
                li = self.get("LATEST", w, i)
                if li is None:
                    continue
                for j in jobs:
                    if i == j or ("ORDER", w, i, j) in self.best:
                        continue
                    pools = self.incompatible(i, j)
                    if not pools:
                        continue
                    ej = self.get("EARLIEST", w, j)
                    if ej is None:
                        continue
                    lhs, rhs = li["value"], ej["value"] + self.dur(w, j)
                    ok = self.ctx.le(lhs, rhs) if ej["strict"] else self.ctx.lt(lhs, rhs)
                    if not ok:
                        continue
                    self.add("ORDER", (w, i, j), None, False, "ORDER",
                             (self.best[("PRESENT", w, i)], self.best[("PRESENT", w, j)], li["id"], ej["id"]),
                             ((lhs, "<=" if ej["strict"] else "<", rhs),), extra={"pool": pools[0]})
                    changed = True
                    if ("ORDER", w, j, i) in self.best:
                        self.fail("ORDER_CYCLE", (self.best[("ORDER", w, i, j)], self.best[("ORDER", w, j, i)]))
                        return changed
        return changed

    def distinguishing(self, w, v):
        g = self.g
        a, b = g.worlds[w], g.worlds[v]
        return [h for h in sorted(g.backbone)
                if (a.durations[h], a.outcomes[h]) != (b.durations[h], b.outcomes[h])]

    def separation(self, family="SEP"):
        changed = False
        for w in range(self.m):
            for v in range(w + 1, self.m):
                H = self.distinguishing(w, v)
                if not H:
                    changed |= self.set_sep(w, v, Aff(inf), False, "SEP_PERMANENT", (), family=family)
                    continue
                terms = []
                for h in H:
                    ew, ev = self.get("EARLIEST", w, h), self.get("EARLIEST", v, h)
                    pick = ew if self.ctx.key(ew["value"]) >= self.ctx.key(ev["value"]) else ev
                    terms.append((pick["value"] + min(self.dur(w, h), self.dur(v, h)), pick["strict"], pick["id"], h))
                best = min(terms, key=lambda x: self.ctx.key(x[0]))
                conds = tuple((best[0], "<=", t[0]) for t in terms if t is not best)
                strict = all(t[1] for t in terms)
                changed |= self.set_sep(w, v, best[0], strict, "SEP_BASE", tuple(t[2] for t in terms),
                                        conds, family=family)
        return changed

    def closure(self):
        changed = False
        for u in range(self.m):
            for w in range(self.m):
                for v in range(w + 1, self.m):
                    if u in (w, v):
                        continue
                    a = self.get("SEP", min(w, u), max(w, u))
                    b = self.get("SEP", min(u, v), max(u, v))
                    if a is None or b is None:
                        continue
                    lo, hi = (a, b) if self.ctx.key(a["value"]) <= self.ctx.key(b["value"]) else (b, a)
                    eq = self.ctx.key(a["value"]) == self.ctx.key(b["value"])
                    strict = (a["strict"] and b["strict"]) if eq else lo["strict"]
                    changed |= self.set_sep(w, v, lo["value"], strict, "SEP_CLOSURE",
                                            (a["id"], b["id"]), ((lo["value"], "<=", hi["value"]),))
        return changed

    def forcing(self, family, allow_new):
        g = self.g
        changed = False
        for o in range(self.N):
            for v in range(self.m):
                lv = self.get("LATEST", v, o)
                if lv is None or not self.present(v, o):
                    continue
                for w in range(self.m):
                    if w == v:
                        continue
                    sep = self.get(family, min(w, v), max(w, v))
                    if sep is None:
                        continue
                    x, d = lv["value"], sep["value"]
                    ok = self.ctx.le(x, d) if sep["strict"] else self.ctx.lt(x, d)
                    if not ok:
                        continue
                    cond = ((x, "<=" if sep["strict"] else "<", d),) if d.c != inf else ()
                    new = not self.present(w, o)
                    if new and not allow_new:
                        continue
                    prem = (self.best[("PRESENT", v, o)], lv["id"], sep["id"])
                    if new:
                        if not self.legal(w, o):
                            self.fail("FORCED_ILLEGAL", prem, cond, extra={"world": w, "identity": o})
                            return True
                        self.set_present(w, o, "FORCE", prem, cond)
                        changed = True
                    changed |= self.set_latest(w, o, x, "FORCE", prem + (self.best[("PRESENT", w, o)],), cond)
        return changed

    def legal(self, w, o):
        g = self.g
        world, op = g.worlds[w], g.operations[o]
        if world.releases[o] is None:
            return False
        if any(world.outcomes[p] == "failed" and g.operations[p].must_succeed for p in op.parents):
            return False
        if not op.speculative and any(world.outcomes[j] != x for j, x in op.guard):
            return False
        if g.adoption == "adopted" and any(
            world.outcomes[j] != x for p in op.parents for j, x in g.operations[p].guard
        ):
            return False
        return True

    def checks(self, energetic=True):
        g = self.g
        for w in range(self.m):
            P = [o for o in range(self.N) if self.present(w, o)]
            if g.budget is not None and not fits(g.charge(P), g.budget):
                self.fail("BUDGET", tuple(self.best[("PRESENT", w, o)] for o in P), extra={"world": w})
                return
            for o in P:
                e, l = self.get("EARLIEST", w, o), self.get("LATEST", w, o)
                if e is None or l is None:
                    continue
                bad = self.ctx.le(l["value"], e["value"]) if e["strict"] else self.ctx.lt(l["value"], e["value"])
                if bad:
                    self.fail("EMPTY_WINDOW", (e["id"], l["id"]),
                              ((l["value"], "<=" if e["strict"] else "<", e["value"]),),
                              extra={"world": w, "identity": o})
                    return
        if energetic and self.side == "point":
            self.energetic()

    def window_jobs(self, w, r, override=None):
        jobs, ids = [], []
        for o in range(self.N):
            if not self.present(w, o) or not self.dem[o][r]:
                continue
            e, l = self.get("EARLIEST", w, o), self.get("LATEST", w, o)
            q = inf if l is None else l["value"].at(0)
            if override is not None and override[0] == o:
                q = override[1]
            jobs.append((o, e["value"].at(0), q, self.dur(w, o), self.dem[o][r]))
            ids += [e["id"]] + ([l["id"]] if l is not None else [])
        return jobs, ids

    def energetic(self):
        from .capacity_energy import separate

        for w in range(self.m):
            for r, c in enumerate(self.caps):
                jobs, ids = self.window_jobs(w, r)
                if not jobs:
                    continue
                got = separate(jobs, c)
                if got["status"] in ("OVERLOAD", "INFEASIBLE_WINDOW", "DEMAND_EXCEEDS_CAPACITY"):
                    prem = tuple(ids) + tuple(self.best[("PRESENT", w, o)] for o, *_ in jobs)
                    self.fail("ENERGETIC", prem, point_only=True,
                              extra={"world": w, "resource": r, "capacity": c,
                                     "interval": got.get("interval"), "detail": got["status"],
                                     "jobs": tuple(jobs)})
                    return

    def shave(self):
        from .capacity_energy import separate

        changed = False
        g = self.g
        for w in range(self.m):
            for h in sorted(g.backbone):
                e = self.get("EARLIEST", w, h)
                l = self.get("LATEST", w, h)
                if e is None:
                    continue
                cands = sorted({self.get("EARLIEST", w, j)["value"].at(0) + self.dur(w, j)
                                for j in range(self.N) if self.present(w, j) and j != h})
                lo = e["value"].at(0)
                hi = inf if l is None else l["value"].at(0)
                cands = [a for a in cands if lo <= a <= hi]
                best = None
                for a in reversed(cands):
                    hit = None
                    for r, c in enumerate(self.caps):
                        if not self.dem[h][r]:
                            continue
                        jobs, ids = self.window_jobs(w, r, override=(h, a))
                        got = separate(jobs, c)
                        if got["status"] in ("OVERLOAD", "INFEASIBLE_WINDOW", "DEMAND_EXCEEDS_CAPACITY"):
                            hit = (r, c, got, jobs, ids)
                            break
                    if hit:
                        best = (a, hit)
                        break
                if best is None:
                    continue
                a, (r, c, got, jobs, ids) = best
                old = self.get("EARLIEST", w, h)
                if self.stronger_lower(old, Aff(a), True):
                    prem = tuple(i for i in ids if True) + tuple(self.best[("PRESENT", w, o)] for o, *_ in jobs
                                                               if ("PRESENT", w, o) in self.best)
                    self.add("EARLIEST", (w, h), Aff(a), True, "SHAVE", prem, (), point_only=True,
                             extra={"resource": r, "capacity": c, "interval": got.get("interval"),
                                    "jobs": tuple(jobs), "shaved": h})
                    changed = True
        return changed

    # ------------------------------------------------------------ driver
    def run(self):
        level = self.level
        self.initial()
        if self.infeasible is not None:
            return self
        self.forward()
        self.backward()
        self.separation("SEP0")
        for rnd in range(self.rounds if level == "E" else 1):
            before = len(self.facts)
            self.forward()
            self.backward()
            if level != "A":
                self.orders()
                self.order_earliest()
                self.forward()
                self.backward()
            if self.infeasible is not None:
                break
            self.forcing("SEP0", True)
            if level in ("C", "D", "E"):
                self.separation("SEP")
                if level == "E":
                    self.closure()
                self.forcing("SEP", level != "C")
            self.forward()
            self.backward()
            if self.infeasible is not None:
                break
            self.checks(energetic=False)
            if self.infeasible is not None:
                break
            if level == "E" and self.shave_on and self.side == "point":
                self.shave()
                self.forward()
            self.round_log.append(len(self.facts) - before)
            if len(self.facts) == before:
                break
        if level != "A" and self.infeasible is None:
            self.orders()
        if self.infeasible is None:
            self.checks(energetic=True)
        return self

    # ------------------------------------------------------------ outputs
    def present_sets(self):
        return tuple(frozenset(o for o in range(self.N) if self.present(w, o)) for w in range(self.m))

    def summary(self):
        P = self.present_sets()
        sep = {}
        for fam in ("SEP0", "SEP"):
            sep[fam] = {(w, v): (self.get(fam, w, v)["value"].at(0), self.get(fam, w, v)["strict"])
                        for w in range(self.m) for v in range(w + 1, self.m) if self.get(fam, w, v)}
        return {
            "status": "INFEASIBLE" if self.infeasible is not None else "NO_CONTRADICTION",
            "infeasible_rule": None if self.infeasible is None else self.facts[self.infeasible]["rule"],
            "present": P,
            "spend": tuple(self.g.charge(p) for p in P),
            "orders": sum(1 for k in self.best if k[0] == "ORDER"),
            "rounds": len(self.round_log),
            "round_new_facts": tuple(self.round_log),
            "facts": len(self.facts),
            "sep0": sep["SEP0"],
            "sep": sep["SEP"],
            "earliest": {(w, h): self.get("EARLIEST", w, h)["value"].at(0)
                         for w in range(self.m) for h in sorted(self.g.backbone)},
        }


def run(problem, D, level="E", **kw):
    return Engine(problem, D, level=level, **kw).run()


# ---------------------------------------------------------- proof cones
def cone(facts, target):
    seen, stack = set(), [target]
    while stack:
        i = stack.pop()
        if i in seen:
            continue
        seen.add(i)
        stack.extend(facts[i]["premises"])
    return sorted(seen)


def core_worlds(facts, ids):
    out = set()
    for i in ids:
        f = facts[i]
        if f["deadline"] is not None:
            out.add(f["deadline"])
    return frozenset(out)


def cone_interval(facts, ids, side="point"):
    if any(facts[i]["point_only"] for i in ids):
        return Q(0), True
    conds = [c for i in ids for c in facts[i]["conds"]]
    return cond_interval(conds, side)


def floors_for(problem, prep=None):
    from .capacity_expected import floors_of
    from .capacity_windows import prepare

    return floors_of(prep or prepare(problem))


# ------------------------------------------------ deductions as statements
def baseline_sets(problem, D, floors=None):
    """Level-A presence (normalized information forcing) at the same query."""
    return run(problem, D, "A", floors=floors).present_sets()


def implications(problem, D, *, level="E", floors=None, plus=(), baseline=None, extend=True,
                 certify=False):
    """Deadline-conditioned acquisition implications and deadline conflicts.

    ``plus``: coordinates evaluated at D_w + 0 (open master endpoints); the
    derivation then uses side='right' and holds for t in (0, hi).
    Returns a dict with
      'conflict': None or {'core', 'shift', 'closed', 'rule'}: every original
          policy has some w in core with T_w >= D_w + shift (> when closed);
      'implications': list of {'world', 'identity', 'core', 'shift', 'closed'}:
          if T_w < D_w + shift for all w in core (<= when closed), the identity
          is acquired in that world.
    Implications are reported only for identities outside ``baseline``.
    With ``certify`` every statement carries a proof object (the cone of the
    engine run that produced it, bound to that run's deadlines, direction,
    side and interval) for the independent checker.
    """
    m = len(D)
    plus = frozenset(plus)
    side = "right" if plus else "point"
    d0 = tuple(1 if w in plus else 0 for w in range(m))
    eng = Engine(problem, D, level=level, floors=floors, side=side, direction=d0 if plus else None).run()
    out = {"status": eng.summary()["status"], "implications": [], "conflict": None,
           "rounds": len(eng.round_log), "facts": len(eng.facts),
           "orders": sum(1 for k in eng.best if k[0] == "ORDER")}
    targets = []
    if eng.infeasible is not None:
        targets.append(("CONFLICT", eng.infeasible))
    else:
        base = baseline if baseline is not None else tuple(frozenset(w.required) for w in problem.model.worlds)
        for w in range(m):
            for o in sorted(eng.present_sets()[w] - base[w]):
                targets.append(((w, o), eng.best[("PRESENT", w, o)]))
    for tag, fid in targets:
        ids = cone(eng.facts, fid)
        core = core_worlds(eng.facts, ids)
        shift, closed = (Q(0), not plus)
        proof = (eng, fid, D, d0 if plus else (0,) * m)
        if not core:
            shift, closed = inf, False
        elif extend:
            Dc = tuple(D[w] if w in core else inf for w in range(m))
            d = tuple(1 if w in core else 0 for w in range(m))
            pe = Engine(problem, Dc, level=level, direction=d, side=side, floors=floors).run()
            fid2 = pe.infeasible if tag == "CONFLICT" else pe.best.get(("PRESENT", *tag))
            if fid2 is not None:
                ids2 = cone(pe.facts, fid2)
                if core_worlds(pe.facts, ids2) <= core:
                    shift, closed = cone_interval(pe.facts, ids2, side)
                    proof = (pe, fid2, Dc, d)
                    if side == "right" and shift == 0:
                        shift, closed = Q(0), False  # empty open interval: no usable statement
                        proof = (eng, fid, D, d0)
        rules = sorted({eng.facts[i]["rule"] for i in ids})
        if tag == "CONFLICT":
            item = {"core": sorted(core), "shift": shift, "closed": closed,
                    "rule": eng.facts[fid]["rule"], "cone": len(ids), "rules": rules}
        else:
            item = {"world": tag[0], "identity": tag[1], "core": sorted(core),
                    "shift": shift, "closed": closed, "cone": len(ids), "rules": rules}
        if certify:
            pe_, f_, Dp, dp = proof
            kind, key = ("INFEASIBLE", ()) if tag == "CONFLICT" else ("PRESENT", tag)
            item["certificate"] = make_certificate(problem, pe_, f_, Dp, dp, side, kind, key)
        if tag == "CONFLICT":
            out["conflict"] = item
        else:
            out["implications"].append(item)
    return out


# ------------------------------------------------------------ certificates
CERT = "capacity-conditioned-deduction-v1"
SCOPES = {
    "ORDER": "ORIGINAL_RESOURCE_ORDER_VERIFIED",
    "EARLIEST": "ORIGINAL_OBSERVATION_EARLIEST_BOUND_VERIFIED",
    "SEP": "CONDITIONED_SEPARATION_LOWER_BOUND_VERIFIED",
    "PRESENT": "CONDITIONED_ACQUISITION_NECESSITY_VERIFIED",
    "LATEST": "CONDITIONED_LATEST_START_VERIFIED",
    "INFEASIBLE": "JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED",
}


def certificate(problem, D, target_kind, target_key, *, level="E", direction=None, side="point",
                floors=None, claim_interval=None):
    """Proof object: the cone of one conclusion, in id order, plus bindings."""
    from dataclasses import asdict

    from .gated_tail_budget_certificate import fingerprint

    eng = Engine(problem, D, level=level, direction=direction, side=side, floors=floors).run()
    fid = eng.infeasible if target_kind == "INFEASIBLE" else eng.best.get((target_kind, *target_key))
    if fid is None:
        return None
    return make_certificate(problem, eng, fid, D, direction or (0,) * len(D), side, target_kind,
                            target_key, claim_interval)


def make_certificate(problem, eng, fid, D, direction, side, target_kind, target_key, claim_interval=None):
    from dataclasses import asdict

    from .gated_tail_budget_certificate import fingerprint

    ids = cone(eng.facts, fid)
    remap = {old: new for new, old in enumerate(ids)}
    steps = []
    for old in ids:
        f = dict(eng.facts[old])
        f["id"] = remap[old]
        f["premises"] = tuple(remap[p] for p in f["premises"])
        steps.append(f)
    hi, closed = cone_interval(eng.facts, ids, side)
    if claim_interval is not None:
        hi, closed = claim_interval
    return {
        "schema": CERT,
        "claim": SCOPES["SEP" if target_kind in ("SEP", "SEP0") else target_kind],
        "model": fingerprint(asdict(problem)),
        "deadlines": tuple(D),
        "direction": tuple(direction or (0,) * len(D)),
        "side": side,
        "interval": (hi, closed),
        "target": {"kind": target_kind, "key": tuple(target_key)},
        "core": sorted(core_worlds(eng.facts, ids)),
        "steps": steps,
    }
