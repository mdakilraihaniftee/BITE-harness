"""Independent checker for capacity-conditioned deduction certificates.

The checker never calls capacity_conditioned.Engine.  It recomputes every step
of a certificate from the ORIGINAL model data (durations, demands, capacities,
mandatory sets, parents, guards, releases, budgets, deadlines) and from the
recomputed values of the step's premises, re-derives every side condition from
the rule's mathematical definition (the certificate's own condition list is
ignored), and verifies each condition on the claimed parameter interval.

Accepted rule semantics are those stated in capacity_conditioned and proved in
docs/icaps2027/capacity_phase3/*_PROOF.md.  Premises must have strictly
smaller ids (acyclic proof DAG); missing, mistyped or forward premises are
rejected, so circular support is impossible.
"""

from dataclasses import asdict
from fractions import Fraction as Q
from math import inf

from .capacity_semantics import require_positive_durations
from .gated_tail_budget_certificate import fingerprint
from .progressive_model import fits

SCHEMA = "capacity-conditioned-deduction-v1"


class Val:
    """c + k t (exact); separately coded from capacity_conditioned.Aff."""

    def __init__(self, c, k=0):
        self.c = c if c == inf else Q(c)
        self.k = Q(0) if c == inf else Q(k)

    def plus(self, x):
        x = x if isinstance(x, Val) else Val(x)
        return Val(inf) if inf in (self.c, x.c) else Val(self.c + x.c, self.k + x.k)

    def minus(self, x):
        x = x if isinstance(x, Val) else Val(x)
        if x.c == inf:
            raise ValueError("subtracting infinity")
        return Val(inf) if self.c == inf else Val(self.c - x.c, self.k - x.k)

    def same(self, other):
        o = other if not isinstance(other, (list, tuple)) else Val(*other)
        if hasattr(o, "c"):
            return self.c == o.c and self.k == o.k
        return False


def num(x):
    if x is None:
        return None
    if x == inf or x == "inf":
        return inf
    return Q(x)


def val_of(x):
    """Claimed value in memory (Aff), wire form ([c, k]) or None."""
    if x is None:
        return None
    if hasattr(x, "wire"):
        x = x.wire()
    c, k = x
    return Val(num(c), num(k))


def _w(x):
    if hasattr(x, "wire"):
        x = x.wire()
    if isinstance(x, (list, tuple)):
        return [_w(y) for y in x]
    if isinstance(x, dict):
        return {k: _w(v) for k, v in x.items()}
    if isinstance(x, Q):
        return str(x)
    if isinstance(x, float) and x == inf:
        return "inf"
    return x


def dump(cert):
    """JSON-safe wire form (Fractions as strings, +inf as 'inf')."""
    out = _w(cert)
    for s in out["steps"]:
        s.pop("conds", None)  # never trusted by the checker
        s.pop("jobs", None)
    return out


def load(obj):
    """Inverse of dump for the fields the checker reads."""
    c = dict(obj)
    c["deadlines"] = tuple(num(x) for x in obj["deadlines"])
    c["direction"] = tuple(num(x) for x in obj["direction"])
    hi, closed = obj["interval"]
    c["interval"] = (num(hi), bool(closed))
    steps = []
    for s in obj["steps"]:
        s = dict(s)
        s["key"] = tuple(s["key"])
        s["premises"] = tuple(s["premises"])
        if s.get("interval") is not None:
            s["interval"] = tuple(num(x) for x in s["interval"])
        if s.get("capacity") is not None:
            s["capacity"] = num(s["capacity"])
        if s.get("floor") is not None:
            s["floor"] = num(s["floor"])
        steps.append(s)
    c["steps"] = steps
    return c


def holds(f, strict, side, hi, closed):
    """Affine f(t) < 0 (strict) or <= 0 on the interval; f=None means trivially true."""
    if f is None:
        return True
    c, k = f
    if side == "point":
        ok0 = c < 0 if strict else c <= 0
    else:
        ok0 = c < 0 or (c == 0 and (k < 0 if strict else k <= 0))
    if not ok0:
        return False
    if hi == inf:
        return k < 0 or (k == 0 and (c < 0 if strict else c <= 0))
    v = c + k * hi
    if closed:
        return v < 0 if strict else v <= 0
    return v <= 0


def diff(a, b):
    """a - b as an affine pair, None if b infinite (a < inf holds when a finite)."""
    if b.c == inf:
        return None if a.c != inf else (Q(1), Q(0))
    if a.c == inf:
        return (Q(1), Q(0))  # inf < finite fails
    return (a.c - b.c, a.k - b.k)


def omega(e, q, p, a, b):
    return max(Q(0), min(p, b - a, e + p - a, b - q))


RULE_KINDS = {
    "MANDATORY": {"PRESENT"}, "DEADLINE": {"LATEST"}, "BACKWARD": {"PRESENT", "LATEST"},
    "RELEASE": {"EARLIEST"}, "PRECEDENCE": {"EARLIEST"}, "GUARD": {"EARLIEST"},
    "ADOPTION": {"EARLIEST"}, "ORDER": {"ORDER"}, "ORDER_EARLIEST": {"EARLIEST"},
    "ORDER_LATEST": {"LATEST"}, "SEP_PERMANENT": {"SEP", "SEP0"}, "SEP_BASE": {"SEP", "SEP0"},
    "SEP_CLOSURE": {"SEP", "SEP0"}, "FORCE": {"PRESENT", "LATEST"}, "FORCED_ILLEGAL": {"INFEASIBLE"},
    "BUDGET": {"INFEASIBLE"}, "EMPTY_WINDOW": {"INFEASIBLE"}, "FLOOR": {"INFEASIBLE"},
    "ORDER_CYCLE": {"INFEASIBLE"}, "ENERGETIC": {"INFEASIBLE"}, "SHAVE": {"EARLIEST"},
}
VALUED = {"EARLIEST", "LATEST", "SEP", "SEP0"}
SCOPES = {
    "ORDER": "ORIGINAL_RESOURCE_ORDER_VERIFIED",
    "EARLIEST": "ORIGINAL_OBSERVATION_EARLIEST_BOUND_VERIFIED",
    "SEP": "CONDITIONED_SEPARATION_LOWER_BOUND_VERIFIED",
    "SEP0": "CONDITIONED_SEPARATION_LOWER_BOUND_VERIFIED",
    "PRESENT": "CONDITIONED_ACQUISITION_NECESSITY_VERIFIED",
    "LATEST": "CONDITIONED_LATEST_START_VERIFIED",
    "INFEASIBLE": "JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED",
}


def _independent_floors(problem):
    from .capacity_expected import floors_of
    from .capacity_scalar_certificate import _floors
    from .capacity_windows import prepare

    a, b = _floors(problem), floors_of(prepare(problem))
    return tuple(max(x, y) for x, y in zip(a, b))


def verify(problem, cert):
    """Return the claim scope string or raise ValueError (accepts wire or memory form)."""
    if isinstance(cert.get("interval"), list) or any(isinstance(x, str) for x in cert.get("deadlines", ())):
        cert = load(cert)
    problem.validate()
    require_positive_durations(problem)  # A7 defense in depth (validate() already rejects)
    g = problem.model
    if cert.get("schema") != SCHEMA:
        raise ValueError("unknown certificate schema")
    if cert.get("model") != fingerprint(asdict(problem)):
        raise ValueError("certificate is bound to a different model")
    if g.public_releases:
        raise ValueError("unsupported information contract: public releases")
    if any(len({w.releases[i] for w in g.worlds}) > 1 for i in g.backbone):
        raise ValueError("unsupported information contract: world-dependent backbone release")
    m = len(g.worlds)
    D, d = tuple(cert["deadlines"]), tuple(cert["direction"])
    if len(D) != m or len(d) != m or any(x < 0 for x in d):
        raise ValueError("invalid conditioning query")
    side = cert["side"]
    hi, closed = cert["interval"]
    if side not in ("point", "right") or hi < 0 or (side == "right" and hi == 0) or (hi == inf and closed):
        raise ValueError("invalid interval")
    caps, dem = problem.physical_resources()
    W = [Val(inf) if x == inf else Val(x, k) for x, k in zip(D, d)]
    dur = lambda w, o: g.worlds[w].durations[o]  # noqa: E731
    floors = None
    steps = cert["steps"]
    if not steps:
        raise ValueError("empty proof")
    rec = {}

    def need(i, kind, key=None):
        if i not in rec:
            raise ValueError(f"missing or forward premise {i}")
        f = rec[i]
        kinds = kind if isinstance(kind, tuple) else (kind,)
        if f["kind"] not in kinds or (key is not None and tuple(f["key"]) != tuple(key)):
            raise ValueError(f"premise {i} has the wrong kind or key")
        return f

    def check(f, strict):
        if not holds(f, strict, side, hi, closed):
            raise ValueError("side condition fails on the claimed interval")

    def pos(P, n):
        if len(P) < n:
            raise ValueError("missing premises")

    point_only = False
    for idx, s in enumerate(steps):
        P = list(s.get("premises", ()))
        if s.get("id") != idx or any((not isinstance(p, int)) or p >= idx or p < 0 for p in P):
            raise ValueError("proof trace is not an acyclic id-ordered DAG")
        kind, key, rule = s["kind"], tuple(s["key"]), s["rule"]
        if rule not in RULE_KINDS or kind not in RULE_KINDS[rule]:
            raise ValueError(f"rule {rule} cannot conclude {kind}")
        claimed = val_of(s.get("value"))
        if kind in VALUED and claimed is None:
            raise ValueError("valued fact without a value")
        val, strict = None, False
        if kind in ("SEP", "SEP0") and not (len(key) == 2 and 0 <= key[0] < key[1] < m):
            raise ValueError("bad separation key")
        if kind in ("PRESENT", "LATEST", "EARLIEST") and not (len(key) == 2 and 0 <= key[0] < m
                                                            and 0 <= key[1] < len(g.operations)):
            raise ValueError("bad fact key")
        if s.get("deadline") is not None and rule not in ("DEADLINE", "FLOOR"):
            raise ValueError("only DEADLINE/FLOOR steps read deadline coordinates")
        if rule == "MANDATORY":
            w, o = key
            if o not in g.worlds[w].required or P:
                raise ValueError("bad MANDATORY")
        elif rule == "DEADLINE":
            w, o = key
            # Phase 4 repair (C-13): the evidence-ready deadline D_w bounds only
            # the completion of identities in the mandatory set M_w.  A present
            # optional or speculative identity need not finish by D_w, so a
            # PRESENT premise alone (e.g. from FORCE) never licenses a latest
            # start.  Checked before the premise so the rejection reason is the
            # mathematical one.
            if o not in g.worlds[w].required:
                raise ValueError("DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP")
            pos(P, 1)
            need(P[0], "PRESENT", (w, o))
            if W[w].c == inf or s.get("deadline") != w:
                raise ValueError("bad DEADLINE")
            val = W[w].minus(dur(w, o))
        elif rule == "BACKWARD" and kind == "PRESENT":
            w, j = key
            pos(P, 1)
            c = need(P[0], "PRESENT")
            if c["key"][0] != w or j not in g.operations[c["key"][1]].parents:
                raise ValueError("bad BACKWARD presence")
        elif rule == "BACKWARD":
            w, j = key
            pos(P, 2)
            lc = need(P[0], "LATEST")
            need(P[1], "PRESENT", (w, j))
            if lc["key"][0] != w or j not in g.operations[lc["key"][1]].parents:
                raise ValueError("bad BACKWARD latest")
            val = lc["val"].minus(dur(w, j))
        elif rule == "RELEASE":
            w, o = key
            r = g.worlds[w].releases[o]
            if r is None or P:
                raise ValueError("bad RELEASE")
            val = Val(r)
        elif rule in ("PRECEDENCE", "GUARD", "ADOPTION"):
            w, o = key
            pos(P, 1)
            e = need(P[0], "EARLIEST")
            j = e["key"][1]
            op = g.operations[o]
            allowed = {"PRECEDENCE": set(op.parents),
                       "GUARD": {x for x, _ in op.guard} if not op.speculative else set(),
                       "ADOPTION": {x for p in op.parents for x, _ in g.operations[p].guard}
                       if g.adoption == "adopted" else set()}[rule]
            if e["key"][0] != w or j not in allowed:
                raise ValueError(f"bad {rule}")
            val, strict = e["val"].plus(dur(w, j)), e["strict"]
        elif rule == "ORDER":
            w, i, j = key
            pos(P, 4)
            need(P[0], "PRESENT", (w, i))
            need(P[1], "PRESENT", (w, j))
            li = need(P[2], "LATEST", (w, i))
            ej = need(P[3], "EARLIEST", (w, j))
            if i == j or not any(dem[i][r] + dem[j][r] > c for r, c in enumerate(caps)):
                raise ValueError("ORDER on compatible identities")
            if not (dur(w, i) > 0 and dur(w, j) > 0):  # A7: disjunctive order needs positive durations
                raise ValueError("A7_NONPOSITIVE_DURATION in ORDER")
            check(diff(li["val"], ej["val"].plus(dur(w, j))), not ej["strict"])
        elif rule == "ORDER_EARLIEST":
            w, j = key
            pos(P, 2)
            o = need(P[0], "ORDER")
            e = need(P[1], "EARLIEST")
            if tuple(o["key"]) != (w, e["key"][1], j) or e["key"][0] != w:
                raise ValueError("bad ORDER_EARLIEST")
            val, strict = e["val"].plus(dur(w, e["key"][1])), e["strict"]
        elif rule == "ORDER_LATEST":
            w, i = key
            pos(P, 2)
            o = need(P[0], "ORDER")
            lj = need(P[1], "LATEST")
            if tuple(o["key"]) != (w, i, lj["key"][1]) or lj["key"][0] != w:
                raise ValueError("bad ORDER_LATEST")
            val = lj["val"].minus(dur(w, i))
        elif rule == "SEP_PERMANENT":
            w, v = key
            if distinguishing(g, w, v) or P:
                raise ValueError("bad SEP_PERMANENT")
            val = Val(inf)
        elif rule == "SEP_BASE":
            w, v = key
            H = distinguishing(g, w, v)
            if len(P) != len(H) or not H:
                raise ValueError("bad SEP_BASE premise count")
            terms = []
            for pid, h in zip(P, H):
                e = need(pid, "EARLIEST")
                if tuple(e["key"]) not in ((w, h), (v, h)):
                    raise ValueError("SEP_BASE premise for a different observation")
                terms.append((e["val"].plus(min(dur(w, h), dur(v, h))), e["strict"]))
            match = [t for t in terms if t[0].same(claimed)]
            if not match:
                raise ValueError("SEP_BASE value is not one of the terms")
            val = match[0][0]
            for t, _ in terms:
                check(diff(val, t), False)
            strict = all(x[1] for x in terms)
        elif rule == "SEP_CLOSURE":
            w, v = key
            pos(P, 2)
            a, b = need(P[0], ("SEP",)), need(P[1], ("SEP",))
            ka, kb = set(a["key"]), set(b["key"])
            u = ka & kb
            if len(u) != 1 or (ka | kb) - u != {w, v}:
                raise ValueError("bad SEP_CLOSURE chain")
            if a["val"].same(claimed):
                lo, other = a, b
            elif b["val"].same(claimed):
                lo, other = b, a
            else:
                raise ValueError("SEP_CLOSURE value is neither premise")
            check(diff(lo["val"], other["val"]), False)
            val = lo["val"]
            strict = lo["strict"] and (other["strict"] or holds(diff(lo["val"], other["val"]), True,
                                                                 side, hi, closed))
        elif rule in ("FORCE", "FORCED_ILLEGAL"):
            if rule == "FORCE":
                w, o = key
            else:
                w, o = s.get("world"), s.get("identity")
                if not (isinstance(w, int) and isinstance(o, int) and 0 <= w < m):
                    raise ValueError("bad FORCED_ILLEGAL target")
            pos(P, 3)
            pv = need(P[0], "PRESENT")
            lv = need(P[1], "LATEST", tuple(pv["key"]))
            sep = need(P[2], ("SEP", "SEP0"))
            v = pv["key"][0]
            if pv["key"][1] != o or set(sep["key"]) != {w, v} or w == v:
                raise ValueError("bad FORCE premises")
            check(diff(lv["val"], sep["val"]), not sep["strict"])
            if rule == "FORCE" and kind == "LATEST":
                pos(P, 4)
                need(P[3], "PRESENT", (w, o))
                val = lv["val"]
            if rule == "FORCED_ILLEGAL" and legal(g, w, o):
                raise ValueError("FORCED_ILLEGAL on a legal identity")
        elif rule == "BUDGET":
            w = s.get("world")
            ids = set()
            for p in P:
                f = need(p, "PRESENT")
                if f["key"][0] == w:
                    ids.add(f["key"][1])
            if g.budget is None or fits(g.charge(ids), g.budget):
                raise ValueError("BUDGET conflict not established")
        elif rule == "EMPTY_WINDOW":
            pos(P, 2)
            e, l = need(P[0], "EARLIEST"), need(P[1], "LATEST")
            if tuple(e["key"]) != tuple(l["key"]):
                raise ValueError("bad EMPTY_WINDOW")
            check(diff(l["val"], e["val"]), not e["strict"])
        elif rule == "FLOOR":
            w = s.get("world")
            if not (isinstance(w, int) and 0 <= w < m) or W[w].c == inf or s.get("deadline") != w:
                raise ValueError("bad FLOOR")
            if floors is None:
                floors = _independent_floors(problem)
            f = num(s.get("floor"))
            if f is None or f == inf or f > floors[w]:
                raise ValueError("claimed floor exceeds the independently recomputed floor")
            check(diff(W[w], Val(f)), True)
        elif rule == "ORDER_CYCLE":
            pos(P, 2)
            a, b = need(P[0], "ORDER"), need(P[1], "ORDER")
            if not (a["key"][0] == b["key"][0] and a["key"][1] == b["key"][2] and a["key"][2] == b["key"][1]):
                raise ValueError("bad ORDER_CYCLE")
        elif rule in ("ENERGETIC", "SHAVE"):
            point_only = True
            w = s.get("world") if rule == "ENERGETIC" else key[0]
            r, c = s.get("resource"), num(s.get("capacity"))
            if not (isinstance(r, int) and 0 <= r < len(caps)) or c != caps[r]:
                raise ValueError("capacity mismatch")
            jobs = {}
            for pid in P:
                f = need(pid, ("PRESENT", "EARLIEST", "LATEST", "ORDER"))
                if f["key"][0] != w or f["kind"] == "ORDER":
                    continue
                o = f["key"][1]
                if f["kind"] == "PRESENT":
                    jobs.setdefault(o, {})["present"] = True
                elif f["kind"] == "EARLIEST":
                    jobs.setdefault(o, {})["e"] = f["val"]
                else:
                    jobs.setdefault(o, {})["q"] = f["val"]
            if rule == "SHAVE":
                h = key[1]
                if h not in g.backbone or claimed.k != 0 or not jobs.get(h, {}).get("present") \
                        or "e" not in jobs.get(h, {}):
                    raise ValueError("bad SHAVE target")
            rows = []
            for o, x in jobs.items():
                if not x.get("present") or "e" not in x or not dem[o][r]:
                    continue
                q = x["q"].c if "q" in x else inf
                if rule == "SHAVE" and o == key[1]:
                    q = claimed.c
                    if q < x["e"].c:
                        raise ValueError("SHAVE below the earliest start")
                rows.append((x["e"].c, q, dur(w, o), dem[o][r]))
            iv = s.get("interval")
            if not overloaded(rows, c, tuple(num(z) for z in iv) if iv is not None else None):
                raise ValueError(f"{rule}: no overload on the recomputed windows")
            if rule == "SHAVE":
                val, strict = claimed, True
        if val is not None:
            if not val.same(claimed):
                raise ValueError(f"step {idx} value differs from the recomputation")
            if bool(s.get("strict")) and not strict:
                raise ValueError(f"step {idx} claims a strict bound that is not derived")
        elif kind in VALUED:
            raise ValueError(f"step {idx} value not derivable")
        rec[idx] = {"kind": kind, "key": key, "val": val if val is not None else None,
                    "strict": bool(s.get("strict")) and strict}
    if point_only and not (hi == 0 and closed and side == "point"):
        raise ValueError("point-only energetic steps cannot support a parametric interval")
    last = steps[-1]
    tgt = cert["target"]
    if last["kind"] != tgt["kind"] or (tgt["kind"] != "INFEASIBLE" and tuple(last["key"]) != tuple(tgt["key"])):
        raise ValueError("final step is not the certified target")
    used = sorted({s["deadline"] for s in steps if s.get("deadline") is not None})
    if used != sorted(cert["core"]):
        raise ValueError("declared conflict core differs from the deadline coordinates used")
    if cert.get("claim") != SCOPES[tgt["kind"]]:
        raise ValueError("claim scope does not match the target")
    return SCOPES[tgt["kind"]]


def distinguishing(g, w, v):
    a, b = g.worlds[w], g.worlds[v]
    return [h for h in sorted(g.backbone) if (a.durations[h], a.outcomes[h]) != (b.durations[h], b.outcomes[h])]


def legal(g, w, o):
    world, op = g.worlds[w], g.operations[o]
    if world.releases[o] is None:
        return False
    if any(world.outcomes[p] == "failed" and g.operations[p].must_succeed for p in op.parents):
        return False
    if not op.speculative and any(world.outcomes[j] != x for j, x in op.guard):
        return False
    if g.adoption == "adopted" and any(world.outcomes[j] != x for p in op.parents for j, x in g.operations[p].guard):
        return False
    return True


def overloaded(rows, c, interval):
    """Overload of fixed windows: single-job obstructions or energetic excess on [a, b)."""
    for e, q, p, dmd in rows:
        if q != inf and (e > q or dmd > c):
            return True
    if interval is None:
        return False
    a, b = interval
    if not a < b:
        return False
    total = sum(dmd * omega(e, q, p, a, b) for e, q, p, dmd in rows if q != inf)
    return total > c * (b - a)
