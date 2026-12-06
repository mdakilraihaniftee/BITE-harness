"""Parameter-symbolic QF_LRA verification of the Phase 3 rules (V11-V20).

For a fixed STRUCTURE (DAG, worlds, required sets, outcome labels, demands,
capacities, costs, budgets, releases) every residual duration, every
world-specific observation duration and every deadline is a symbolic real in
a box (capacity_symbolic.Encoder).  The ORIGINAL policy is encoded directly
(precedence, guards, budgets, cumulative capacities, releases,
nonanticipativity before the earliest physical distinction).

The Phase 3 rules are re-encoded symbolically, one or two rounds:
  e      normalized earliest starts (releases, precedence, non-speculative guards)
  q      latest starts of mandatory identities, D_w - tail_w(i)
  ORD    i before j when incompatible and q_i < e_j + p_j          (V11)
  E1     observation earliest start after one ordering round        (V12)
  d1     conditioned separation from E1                             (V13)
  FORCE  q_v(o) < d1(w,v) => o executed in w, start <= q_v(o)       (V14, V15)
  E2,d2  second round with forced identities                        (V16)
  BUDGET forced charge exceeds a budget => no policy                (V17)
V18 checks a concrete master lower bound with the independent exact-real
physical SMT model (strict objective-below query); V19 checks the
scenario-group packing aggregation as pure arithmetic; V20 checks
monotonicity of the forcing condition in the deadlines.

Each property is the EXISTENCE of a counterexample: UNSAT over the box is
bounded evidence for that structure, not a general theorem.  Controls (SAT
expected): policies exist; equality treated as pre-observation; one
information channel omitted; overweighted group packing.
"""

from fractions import Fraction as Q
from math import inf

from .capacity_reference import token
from .capacity_symbolic import NEVER, Encoder, record, smt_max, smt_min


class P3(Encoder):
    def policy(self, deadlines=None, tag="o"):
        S, Y = super().policy(deadlines, tag)
        for w, world in enumerate(self.g.worlds):
            for i, r in enumerate(world.releases):
                if r is None:
                    self.add(f"(not {Y[w][i]})")
                elif r:
                    self.add(f"(=> {Y[w][i]} (>= {S[w][i]} {token(r)}))")
        return S, Y

    def incompatible(self, i, j):
        return any(self.dem[i][r] + self.dem[j][r] > c for r, c in enumerate(self.caps))

    def rules(self, D, tag="r", omit=None, rounds=1):
        """Symbolic Phase 3 quantities at deadline terms D (list of SMT terms)."""
        g, m, n = self.g, self.m, self.n
        e = [[None] * n for _ in range(m)]
        for w, world in enumerate(g.worlds):
            for i, op in enumerate(g.operations):
                terms = ["0"] + ([token(world.releases[i])] if world.releases[i] else [])
                terms += [f"(+ {e[w][q]} {self.dur(w, q)})" for q in op.parents]
                if not op.speculative:
                    terms += [f"(+ {e[w][j]} {self.dur(w, j)})" for j, _ in op.guard]
                e[w][i] = self.define(f"{tag}e_{w}_{i}", smt_max(terms))
        tail = [[None] * n for _ in range(m)]
        for w, world in enumerate(g.worlds):
            for i in sorted(world.required, reverse=True):
                kids = [c for c in world.required if i in g.operations[c].parents]
                tail[w][i] = self.define(f"{tag}l_{w}_{i}",
                                         f"(+ {self.dur(w, i)} {smt_max(['0'] + [tail[w][c] for c in kids])})")
        q = [{i: self.define(f"{tag}q_{w}_{i}", f"(- {D[w]} {tail[w][i]})") for i in world.required}
             for w, world in enumerate(g.worlds)]
        order = {}
        for w, world in enumerate(g.worlds):
            for i in world.required:
                for j in world.required:
                    if i != j and self.incompatible(i, j):
                        order[(w, i, j)] = f"(< {q[w][i]} (+ {e[w][j]} {self.dur(w, j)}))"
        E1 = self.observation_earliest(e, order, tag + "a")
        d1 = self.separation(E1, tag + "a", omit)
        forced = {}
        for w in range(m):
            for v in range(m):
                if v == w:
                    continue
                for o in g.worlds[v].required - g.worlds[w].required:
                    forced.setdefault((w, o), []).append((v, f"(< {q[v][o]} {d1[min(w, v)][max(w, v)]})"))
        out = {"e": e, "q": q, "order": order, "E1": E1, "d1": d1, "forced": forced, "tail": tail}
        if rounds >= 2:
            order2 = dict(order)
            for (w, o), srcs in forced.items():
                cond = "(or " + " ".join(c for _, c in srcs) + ")"
                qo = smt_min([q[v][o] for v, _ in srcs])
                for h in sorted(g.backbone):
                    if self.incompatible(o, h):
                        order2[(w, o, h)] = f"(and {cond} (< {qo} (+ {E1[w][h]} {self.dur(w, h)})))"
            E2 = self.observation_earliest(e, order2, tag + "b", base=E1)
            out["E2"], out["d2"] = E2, self.separation(E2, tag + "b", omit)
        return out

    def observation_earliest(self, e, order, tag, base=None):
        g = self.g
        E = [dict() for _ in range(self.m)]
        for w in range(self.m):
            for h in sorted(g.backbone):
                terms = [e[w][h] if base is None else base[w][h]]
                terms += [f"(ite {c} (+ {e[w][i]} {self.dur(w, i)}) 0)"
                          for (ww, i, j), c in order.items() if ww == w and j == h]
                E[w][h] = self.define(f"{tag}E_{w}_{h}", smt_max(terms))
        return E

    def separation(self, E, tag, omit=None):
        g = self.g
        d = [[None] * self.m for _ in range(self.m)]
        for w in range(self.m):
            for v in range(w + 1, self.m):
                terms = [f"(ite {self.distinguishing(w, v, h)} (+ {smt_max([E[w][h], E[v][h]])} "
                         f"{smt_min([self.dur(w, h), self.dur(v, h)])}) {NEVER})"
                         for h in sorted(g.backbone) if h != omit]
                d[w][v] = self.define(f"{tag}d_{w}_{v}", smt_min(terms) if terms else str(NEVER))
        return d


def structure_queries(problem, *, timeout_ms=30000, master_value=None):
    ident = problem.model.identity
    g = problem.model
    m = len(g.worlds)
    out = []
    Dt = [f"D_{w}" for w in range(m)]

    def fresh():
        enc = P3(problem, timeout_ms=timeout_ms)
        S, Y = enc.policy()
        return enc, S, Y

    def run(prop, enc, bad, text, extra=None, vacuous="no instance of the rule in this structure"):
        if not bad:
            out.append(record(ident, prop, enc, "VACUOUS", 0, 0, vacuous, extra))
            return
        ans, sec, size = enc.run(["(or " + " ".join(bad) + ")"])
        out.append(record(ident, prop, enc, ans, sec, size, text, extra))

    # V11 resource order
    enc, S, Y = fresh()
    R = enc.rules(Dt)
    bad = [f"(and {c} (not (<= (+ {S[w][i]} {enc.dur(w, i)}) {S[w][j]})))" for (w, i, j), c in R["order"].items()]
    run("V11", enc, bad, "UNSAT: every derived disjunctive order holds in every original policy meeting D")
    # V12 observation earliest start
    enc, S, Y = fresh()
    R = enc.rules(Dt)
    bad = [f"(< {S[w][h]} {R['E1'][w][h]})" for w in range(m) for h in sorted(g.backbone)]
    run("V12", enc, bad, "UNSAT: conditioned observation earliest starts are necessary")
    # V13 conditioned separation (+ omitted-channel control)
    enc, S, Y = fresh()
    R = enc.rules(Dt)
    bad = [f"(< o{'sig'}_{w}_{v} {R['d1'][w][v]})" for w in range(m) for v in range(w + 1, m)]
    run("V13", enc, bad, "UNSAT: the actual first distinction is never earlier than the conditioned bound")
    multi = [(w, v) for w in range(m) for v in range(w + 1, m)
             if sum(1 for h in g.backbone if (g.worlds[w].durations[h], g.worlds[w].outcomes[h])
                    != (g.worlds[v].durations[h], g.worlds[v].outcomes[h])) >= 2]
    if multi:
        h0 = min(g.backbone)
        enc, S, Y = fresh()
        R = enc.rules(Dt, omit=h0)
        bad = [f"(< osig_{w}_{v} {R['d1'][w][v]})" for w, v in multi]
        run("CONTROL_V13_OMITTED_CHANNEL", enc, bad,
            "SAT expected when the omitted channel can be the first distinction (over-strong claim refuted)",
            {"omitted": h0})
    # V14 / V15 additional acquisition and latest start (+ equality control)
    for prop in ("V14", "V15", "CONTROL_EQUALITY_PRE_OBSERVATION"):
        enc, S, Y = fresh()
        R = enc.rules(Dt)
        bad = []
        for (w, o), srcs in R["forced"].items():
            for v, c in srcs:
                if prop == "V14":
                    bad.append(f"(and {c} (not {Y[w][o]}))")
                elif prop == "V15":
                    bad.append(f"(and {c} {Y[w][o]} (> {S[w][o]} {R['q'][v][o]}))")
                else:
                    c2 = c.replace("(< ", "(<= ", 1)
                    bad.append(f"(and {c2} (not {Y[w][o]}))")
        run(prop, enc, bad, {"V14": "UNSAT: every forced acquisition is executed in every original policy meeting D",
                             "V15": "UNSAT: forced identities start no later than the transferred latest start",
                             }.get(prop, "SAT expected: a launch exactly at the distinction date is not forced"))
    # V16 two-round propagation
    enc, S, Y = fresh()
    R = enc.rules(Dt, rounds=2)
    bad = [f"(< osig_{w}_{v} {R['d2'][w][v]})" for w in range(m) for v in range(w + 1, m)]
    bad += [f"(< {S[w][h]} {R['E2'][w][h]})" for w in range(m) for h in sorted(g.backbone)]
    run("V16", enc, bad, "UNSAT: two justified propagation rounds remain sound")
    # V17 joint deadline-charge conflict
    enc, S, Y = fresh()
    R = enc.rules(Dt)
    bad = []
    for w, world in enumerate(g.worlds):
        for k in range(len(g.operations[0].costs)):
            forced_terms = [f"(ite (or {' '.join(c for _, c in R['forced'].get((w, o), []))}) {token(g.operations[o].costs[k])} 0)"
                            for o in range(len(g.operations)) if (w, o) in R["forced"]]
            base = sum(g.operations[o].costs[k] for o in world.required)
            paid = " ".join(f"(ite {Y[w][o]} {token(g.operations[o].costs[k])} 0)" for o in range(len(g.operations)))
            need = f"(+ {token(base)} {' '.join(forced_terms) or '0'})"
            bad.append(f"(< (+ 0 {paid}) {need})")
    run("V17", enc, bad, "UNSAT: every policy meeting D pays at least the mandatory plus forced charge "
                         "(so a forced charge above a budget is a valid joint conflict)")
    # V18 concrete expected lower bound (independent exact-real physical SMT)
    if master_value is not None:
        from .capacity_joint_reference import smt, smt_expected_below

        import time
        t = time.perf_counter()
        ans = smt(problem, (inf,) * m, [smt_expected_below(problem, master_value)], timeout_ms=timeout_ms)
        out.append(record(ident, "V18", None, ans, time.perf_counter() - t, 0,
                          "UNSAT: no original policy has expected objective strictly below the Phase 3 bound "
                          "(concrete durations)", {"bound": str(master_value)}))
    # V20 monotonicity of the forcing condition
    enc = P3(problem, timeout_ms=timeout_ms)
    for w in range(m):
        enc.real(f"Dp_{w}", 0, enc.H)
        enc.add(f"(>= Dp_{w} D_{w})")
    R0 = enc.rules(Dt, tag="u")
    R1 = enc.rules([f"Dp_{w}" for w in range(m)], tag="z")
    bad = []
    for key, srcs in R1["forced"].items():
        for (v, c1), (_, c0) in zip(srcs, R0["forced"][key]):
            bad.append(f"(and {c1} (not {c0}))")
    run("V20", enc, bad, "UNSAT: an acquisition forced at larger deadlines is forced at smaller deadlines")
    enc = P3(problem, timeout_ms=timeout_ms)
    enc.policy()
    ans, sec, size = enc.run()
    out.append(record(ident, "CONTROL_POLICY_EXISTS", enc, ans, sec, size, "SAT expected"))
    return out


def _vertices(groups, m, caps=True):
    """Exact vertices of {a >= 0, sum_{C contains w} a_C <= 1 for every w} (or of a box when caps=False)."""
    from itertools import combinations

    n = len(groups)
    rows = [([Q(int(i == j)) for j in range(n)], Q(0), ">=") for i in range(n)]
    rows += [([Q(int(w in C)) for C in groups], Q(1), "<=") for w in range(m)] if caps else \
            [([Q(int(i == j)) for j in range(n)], Q(2), "<=") for i in range(n)]
    seen = []
    for tight in combinations(range(len(rows)), n):
        A = [list(rows[i][0]) + [rows[i][1]] for i in tight]
        # Gauss-Jordan elimination over the rationals
        ok = True
        for c in range(n):
            piv = next((r for r in range(c, n) if A[r][c] != 0), None)
            if piv is None:
                ok = False
                break
            A[c], A[piv] = A[piv], A[c]
            A[c] = [x / A[c][c] for x in A[c]]
            for r in range(n):
                if r != c and A[r][c] != 0:
                    A[r] = [x - A[r][c] * y for x, y in zip(A[r], A[c])]
        if not ok:
            continue
        a = tuple(A[i][n] for i in range(n))
        if all((sum(co * x for co, x in zip(r[0], a)) >= r[1]) if r[2] == ">=" else
               (sum(co * x for co, x in zip(r[0], a)) <= r[1]) for r in rows) and a not in seen:
            seen.append(a)
    return seen


def group_arithmetic(m=3, timeout_ms=30000):
    """V19: packing aggregation sum_w J_w >= sum_w L_w + sum_C alpha_C (L_C - sum_{w in C} L_w).

    For fixed (J, L, L_C) the right-hand side is linear in alpha, so the claim holds on the whole
    weight polytope iff it holds at every vertex.  Each vertex gives a QF_LRA query (decidable and
    fast), avoiding the nonlinear encoding whose solver timeout is not honoured by the C API.
    The control drops the per-world weight cap (box 0 <= alpha <= 2) and must find a violation.
    """
    from itertools import combinations
    from time import perf_counter

    from .capacity_reference import real_solver, token

    groups = [C for k in (1, 2) for C in combinations(range(m), k)]
    names = ["_".join(map(str, C)) for C in groups]

    def query(alpha):
        lines = ["(set-logic QF_LRA)"]
        for w in range(m):
            lines += [f"(declare-const J{w} Real)", f"(declare-const L{w} Real)", f"(assert (>= J{w} L{w}))"]
        for C, n in zip(groups, names):
            lines += [f"(declare-const LC{n} Real)", f"(assert (>= (+ 0 {' '.join(f'J{w}' for w in C)}) LC{n}))"]
        bound = " ".join(f"(* {token(x)} (- LC{n} (+ 0 {' '.join(f'L{w}' for w in C)})))"
                         for x, C, n in zip(alpha, groups, names) if x != 0)
        lines.append(f"(assert (< (+ 0 {' '.join(f'J{w}' for w in range(m))}) (+ 0 {' '.join(f'L{w}' for w in range(m))} {bound})))")
        lines.append("(check-sat)")
        return (real_solver("\n".join(lines)) or "UNKNOWN").split()[0]

    out = []
    for control in (False, True):
        t = perf_counter()
        verts = _vertices(groups, m, caps=not control)
        answers = [query(v) for v in verts]
        sat = [v for v, ans in zip(verts, answers) if ans == "SAT"]
        if control:
            answer = "SAT" if sat else ("UNSAT" if all(x == "UNSAT" for x in answers) else "UNKNOWN")
        else:
            answer = "UNSAT" if all(x == "UNSAT" for x in answers) else ("SAT" if sat else "UNKNOWN")
        out.append({"structure": f"group-packing-{m}", "property": "CONTROL_V19_OVERWEIGHT" if control else "V19",
                    "answer": answer, "seconds": perf_counter() - t, "vertices": len(verts),
                    "witness_weights": [str(x) for x in sat[0]] if sat else None,
                    "encoding": "vertex enumeration of the weight polytope (exact rationals) + one QF_LRA query per vertex",
                    "interpretation": "SAT expected: weights violating the packing constraint are unsound"
                    if control else "UNSAT: the baseline-subtracted packing bound never exceeds the objective"})
    return out


__all__ = ["structure_queries", "group_arithmetic", "Q"]
