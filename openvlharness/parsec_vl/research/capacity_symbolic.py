"""Parameter-symbolic QF_LRA verification of the Phase 2 properties (Gate I).

For a fixed small STRUCTURE (operation DAG, worlds, required sets, outcome
labels, demands, capacities, costs, budgets) the following are symbolic reals:

* every residual duration (shared by all worlds, as the model requires) and
  every world-specific mandatory-observation duration, in a box [lo, hi];
* every deadline D_w in [0, H];
* every physical start s_wi and Boolean presence y_wi of the ORIGINAL policy;
* the interval endpoints a < b of an energetic witness.

The original physical semantics are encoded directly and independently of the
relaxation (no transferred latest start is imposed on the policy):
precedence, required presence, guard eligibility (speculative launches only
before the guard source is observed in that world; non-speculative launches
after), irreversible budgets, cumulative capacities by the start-event
encoding, and nonanticipativity: two worlds take identical launch decisions
before the earliest physical observation completion that distinguishes them
(outcome difference, or a duration difference revealed at the shorter
completion).  Separation dates are therefore derived from symbolic observation
timing and are always realizable by a progressive information structure.

Each property V1-V10 is encoded as the EXISTENCE of a counterexample; UNSAT
over the box is bounded evidence for that structure, not a general theorem.
V7 is not symbolic: it is reported as SAMPLED_PARAMETER_EXACTNESS.
"""

from fractions import Fraction as Q
from random import Random
from time import perf_counter

from .capacity_reference import real_solver, token

NEVER = 10**6


def smt_max(xs):
    xs = list(xs)
    out = xs[0]
    for x in xs[1:]:
        out = f"(ite (>= {x} {out}) {x} {out})"
    return out


def smt_min(xs):
    xs = list(xs)
    out = xs[0]
    for x in xs[1:]:
        out = f"(ite (<= {x} {out}) {x} {out})"
    return out


class Encoder:
    def __init__(self, problem, *, lo=Q(1, 2), hi=Q(6), horizon=Q(40), timeout_ms=20000):
        problem.validate()
        self.p = problem
        self.g = problem.model
        self.caps, self.dem = problem.physical_resources()
        self.lo, self.hi, self.H = lo, hi, horizon
        self.lines = [f"(set-option :timeout {timeout_ms})", "(set-logic QF_LRA)"]
        self.reals, self.bools = 0, 0
        g = self.g
        self.m, self.n = len(g.worlds), len(g.operations)
        for i in range(self.n):
            if i in g.backbone:
                for w in range(self.m):
                    self.real(f"p_{w}_{i}", lo, hi)
            else:
                self.real(f"p_{i}", lo, hi)
        for w in range(self.m):
            self.real(f"D_{w}", 0, horizon)

    # -------------------------------------------------------------- helpers
    def real(self, name, lo=None, hi=None):
        self.lines.append(f"(declare-const {name} Real)")
        self.reals += 1
        if lo is not None:
            self.add(f"(>= {name} {token(lo)})")
        if hi is not None:
            self.add(f"(<= {name} {token(hi)})")
        return name

    def boolean(self, name):
        self.lines.append(f"(declare-const {name} Bool)")
        self.bools += 1
        return name

    def define(self, name, expr):
        self.real(name)
        self.add(f"(= {name} {expr})")
        return name

    def add(self, x):
        self.lines.append(f"(assert {x})")

    def dur(self, w, i):
        return f"p_{w}_{i}" if i in self.g.backbone else f"p_{i}"

    def distinguishing(self, w, v, j):
        """SMT condition: observation j distinguishes worlds w and v."""
        g = self.g
        if g.worlds[w].outcomes[j] != g.worlds[v].outcomes[j]:
            return "true"
        return f"(not (= {self.dur(w, j)} {self.dur(v, j)}))"

    # ----------------------------------------------------- original policy
    def policy(self, deadlines=None, tag="o"):
        """Original physical feasibility meeting D on `deadlines` worlds."""
        g, m, n = self.g, self.m, self.n
        deadlines = range(m) if deadlines is None else deadlines
        S = [[self.real(f"{tag}s_{w}_{i}", 0) for i in range(n)] for w in range(m)]
        Y = [[self.boolean(f"{tag}y_{w}_{i}") for i in range(n)] for w in range(m)]
        for w, world in enumerate(g.worlds):
            for i, op in enumerate(g.operations):
                s, y = S[w][i], Y[w][i]
                if i in world.required:
                    self.add(y)
                for q in op.parents:
                    self.add(f"(=> {y} (and {Y[w][q]} (>= {s} (+ {S[w][q]} {self.dur(w, q)}))))")
                for j, x in op.guard:
                    seen = f"(+ {S[w][j]} {self.dur(w, j)})"
                    if not op.speculative:
                        self.add(f"(=> {y} (>= {s} {seen}))")
                    if world.outcomes[j] != x:
                        self.add(f"(=> {y} (< {s} {seen}))")
            if w in deadlines:
                for i in world.required:
                    self.add(f"(<= (+ {S[w][i]} {self.dur(w, i)}) D_{w})")
            if g.budget is not None:
                for k, B in enumerate(g.budget):
                    terms = [f"(ite {Y[w][i]} {token(op.costs[k])} 0)" for i, op in enumerate(g.operations)]
                    self.add(f"(<= (+ 0 {' '.join(terms)}) {token(B)})")
            for r, c in enumerate(self.caps):
                users = [i for i in range(n) if self.dem[i][r]]
                for i in users:
                    load = [
                        f"(ite (and {Y[w][j]} (<= {S[w][j]} {S[w][i]}) (< {S[w][i]} (+ {S[w][j]} {self.dur(w, j)}))) {self.dem[j][r]} 0)"
                        for j in users if j != i
                    ]
                    self.add(f"(=> {Y[w][i]} (<= (+ {self.dem[i][r]} {' '.join(load) or '0'}) {c}))")
        # nonanticipativity before the earliest distinguishing completion
        for w in range(m):
            for v in range(w + 1, m):
                terms = [
                    f"(ite {self.distinguishing(w, v, j)} (+ {S[w][j]} {smt_min([self.dur(w, j), self.dur(v, j)])}) {NEVER})"
                    for j in sorted(g.backbone)
                ]
                sigma = self.define(f"{tag}sig_{w}_{v}", smt_min(terms) if terms else str(NEVER))
                for i in range(n):
                    for a, b in ((w, v), (v, w)):
                        self.add(
                            f"(=> (and {Y[a][i]} (< {S[a][i]} {sigma})) (and {Y[b][i]} (= {S[b][i]} {S[a][i]})))"
                        )
        return S, Y

    # ------------------------------------------------ relaxation quantities
    def normalized(self, tag="n"):
        """Symbolic normalized earliest backbone, separation and residual tails."""
        g, m, n = self.g, self.m, self.n
        E = [[None] * n for _ in range(m)]
        for w in range(m):
            for j in sorted(g.backbone):
                parents = [f"(+ {E[w][q]} {self.dur(w, q)})" for q in g.operations[j].parents]
                E[w][j] = self.define(f"{tag}E_{w}_{j}", smt_max(["0"] + parents))
        delta = [[None] * m for _ in range(m)]
        for w in range(m):
            for v in range(m):
                if w == v:
                    continue
                terms = [
                    f"(ite {self.distinguishing(w, v, j)} (+ {E[w][j]} {smt_min([self.dur(w, j), self.dur(v, j)])}) {NEVER})"
                    for j in sorted(g.backbone)
                ]
                delta[w][v] = self.define(f"{tag}del_{w}_{v}", smt_min(terms) if terms else str(NEVER))
        tail = [[None] * n for _ in range(m)]
        for v, world in enumerate(g.worlds):
            for i in sorted(world.required, reverse=True):
                kids = [c for c in world.required if i in g.operations[c].parents]
                tail[v][i] = self.define(
                    f"{tag}l_{v}_{i}",
                    f"(+ {self.dur(v, i)} {smt_max(['0'] + [tail[v][c] for c in kids])})",
                )
        return E, delta, tail

    def windows(self, D, delta, tail, tag="w", level="W3"):
        """Presence, earliest and latest starts of the relaxation at deadlines D.

        D[v] is an SMT term or None (deadline removed: no incidence, no window).
        """
        g, m, n = self.g, self.m, self.n
        out = []
        for w, world in enumerate(g.worlds):
            rows = {}
            early = {}
            for i, op in enumerate(g.operations):
                terms = ["0"] + [f"(+ {early[q]} {self.dur(w, q)})" for q in op.parents]
                if level == "W3" and not op.speculative:
                    terms += [f"(+ {early[j]} {self.dur(w, j)})" for j, _ in op.guard]
                early[i] = self.define(f"{tag}e_{w}_{i}", smt_max(terms))
            for i in range(n):
                incid = []
                for v in range(m):
                    if D[v] is None or i not in g.worlds[v].required:
                        continue
                    bound = f"(- {D[v]} {tail[v][i]})"
                    if v == w:
                        incid.append(("true", bound))
                    elif i not in g.backbone or level == "W3":
                        incid.append((f"(< {bound} {delta[w][v]})", bound))
                if not incid:
                    continue
                present = "(or " + " ".join(c for c, _ in incid) + ")" if len(incid) > 1 else incid[0][0]
                latest = str(NEVER)
                for c, bnd in incid:
                    latest = f"(ite (and {c} (< {bnd} {latest})) {bnd} {latest})"
                pres = self.boolean(f"{tag}x_{w}_{i}")
                self.add(f"(= {pres} {present})")
                q = self.define(f"{tag}q_{w}_{i}", latest)
                rows[i] = [pres, early[i], q]
            if level == "W3":
                for c in sorted(rows, reverse=True):
                    for j in g.operations[c].parents:
                        if j in rows:
                            pc, qc = rows[c][0], rows[c][2]
                            q2 = self.define(
                                f"{tag}qb_{w}_{j}_{c}",
                                f"(ite (and {pc} (< (- {qc} {self.dur(w, j)}) {rows[j][2]})) (- {qc} {self.dur(w, j)}) {rows[j][2]})",
                            )
                            rows[j][2] = q2
            out.append(rows)
        return out

    def excess(self, rows, w, r, a, b):
        terms = []
        for i, (pres, e, q) in rows[w].items():
            d = self.dem[i][r]
            if not d:
                continue
            p = self.dur(w, i)
            om = f"(ite (<= {smt_min([p, f'(- {b} {a})', f'(- (+ {e} {p}) {a})', f'(- {b} {q})'])} 0) 0 {smt_min([p, f'(- {b} {a})', f'(- (+ {e} {p}) {a})', f'(- {b} {q})'])})"
            terms.append(f"(ite {pres} (* {d} {om}) 0)")
        return f"(- (+ 0 {' '.join(terms)}) (* {self.caps[r]} (- {b} {a})))"

    def run(self, extra=()):
        script = "\n".join(self.lines + [f"(assert {x})" for x in extra] + ["(check-sat)"])
        began = perf_counter()
        answer = real_solver(script)
        return answer.split()[0] if answer else "UNKNOWN", perf_counter() - began, len(script)


def record(structure, prop, enc, answer, seconds, size, interpretation, extra=None):
    return {
        "structure": structure,
        "property": prop,
        "answer": answer,
        "seconds": seconds,
        "script_bytes": size,
        "real_variables": enc.reals if enc else 0,
        "boolean_variables": enc.bools if enc else 0,
        "encoding": "QF_LRA original semantics + symbolic relaxation" if enc else "QF_LRA arithmetic",
        "domains": None if enc is None else {
            "durations": [str(enc.lo), str(enc.hi)], "deadlines": ["0", str(enc.H)]},
        "solver": "libz3 SMT-LIB2 C API, QF_LRA, single thread",
        "interpretation": interpretation,
        **(extra or {}),
    }


def structure_queries(problem, *, timeout_ms=20000):
    """V1, V2, V3, V5, V6, V9 on one structure. Returns a list of records."""
    ident = problem.model.identity
    out = []
    g = problem.model
    m = len(g.worlds)

    # V1 / V2: start transfer and forced paid-set necessity.
    for prop in ("V1", "V2"):
        enc = Encoder(problem, timeout_ms=timeout_ms)
        S, Y = enc.policy()
        _, delta, tail = enc.normalized()
        bad = []
        for w in range(m):
            for v in range(m):
                if v == w:
                    continue
                for o in g.worlds[v].required - g.backbone:
                    bound = f"(- D_{v} {tail[v][o]})"
                    active = f"(< {bound} {delta[w][v]})"
                    if prop == "V1":
                        bad.append(f"(and {active} {Y[w][o]} (> {S[w][o]} {bound}))")
                    else:
                        bad.append(f"(and {active} (not {Y[w][o]}))")
        if not bad:
            out.append(record(ident, prop, enc, "VACUOUS", 0, 0, "no cross-world residual incidence"))
            continue
        ans, sec, size = enc.run(["(or " + " ".join(bad) + ")"])
        out.append(record(ident, prop, enc, ans, sec, size,
                          "UNSAT: no original shared-capacity policy violates the transferred bound"
                          if prop == "V1" else "UNSAT: every active incidence forces presence"))

    # V3 / V5: earliest-window necessity and energetic necessity at W3.
    enc = Encoder(problem, timeout_ms=timeout_ms)
    S, Y = enc.policy()
    _, delta, tail = enc.normalized()
    rows = enc.windows([f"D_{v}" for v in range(m)], delta, tail)
    bad = [f"(and {Y[w][i]} {pres} (< {S[w][i]} {e}))" for w in range(m) for i, (pres, e, q) in rows[w].items()]
    ans, sec, size = enc.run(["(or " + " ".join(bad) + ")"] if bad else ["false"])
    out.append(record(ident, "V3", enc, ans, sec, size, "UNSAT: W3 earliest starts exclude no feasible launch"))
    out.append(_energetic(problem, "V5", None, timeout_ms))

    # V6: pointwise monotonicity of the energetic excess (no policy needed).
    enc = Encoder(problem, timeout_ms=timeout_ms)
    _, delta, tail = enc.normalized()
    for w in range(m):
        enc.real(f"Dp_{w}", 0, enc.H)
        enc.add(f"(>= Dp_{w} D_{w})")
    r0 = enc.windows([f"D_{v}" for v in range(m)], delta, tail, tag="u")
    r1 = enc.windows([f"Dp_{v}" for v in range(m)], delta, tail, tag="z")
    enc.real("a")
    enc.real("b")
    enc.add("(< a b)")
    bad = [f"(> {enc.excess(r1, w, r, 'a', 'b')} {enc.excess(r0, w, r, 'a', 'b')})"
           for w in range(m) for r in range(len(enc.caps))]
    ans, sec, size = enc.run(["(or " + " ".join(bad) + ")"])
    out.append(record(ident, "V6", enc, ans, sec, size,
                      "UNSAT: excess is pointwise nonincreasing in D, so R is upward closed"))

    # V9: subset conflict validity with removed deadlines.
    subsets = [[0]] + ([list(range(m - 1))] if m > 2 else [])
    for C in subsets:
        out.append(_energetic(problem, "V9", C, timeout_ms))

    # Non-vacuity controls (SAT expected): the policy encoding admits
    # solutions, and deliberately over-strong claims are refuted.
    enc = Encoder(problem, timeout_ms=timeout_ms)
    enc.policy()
    ans, sec, size = enc.run()
    out.append(record(ident, "CONTROL_POLICY_EXISTS", enc, ans, sec, size,
                      "SAT expected: original feasible policies exist inside the box"))
    enc = Encoder(problem, timeout_ms=timeout_ms)
    S, Y = enc.policy()
    _, delta, tail = enc.normalized()
    rows = enc.windows([f"D_{v}" for v in range(m)], delta, tail)
    bad = [f"(and {Y[w][i]} {pres} (> {S[w][i]} (- {q} 1)))" for w in range(m) for i, (pres, e, q) in rows[w].items()]
    ans, sec, size = enc.run(["(or " + " ".join(bad) + ")"])
    out.append(record(ident, "CONTROL_TIGHTENED_LATEST", enc, ans, sec, size,
                      "SAT expected: latest starts tightened by one unit are refuted"))
    return out


def _energetic(problem, prop, subset, timeout_ms):
    g = problem.model
    m = len(g.worlds)
    C = range(m) if subset is None else subset
    enc = Encoder(problem, timeout_ms=timeout_ms)
    enc.policy(deadlines=C)
    _, delta, tail = enc.normalized()
    rows = enc.windows([f"D_{v}" if v in C else None for v in range(m)], delta, tail)
    enc.real("a")
    enc.real("b")
    enc.add("(< a b)")
    bad = [f"(> {enc.excess(rows, w, r, 'a', 'b')} 0)" for w in range(m) for r in range(len(enc.caps))]
    ans, sec, size = enc.run(["(or " + " ".join(bad) + ")"])
    text = ("UNSAT: no original policy meeting D coexists with a W3 energetic overload"
            if prop == "V5" else "UNSAT: the reduced conflict stays valid when other deadlines are removed")
    return record(problem.model.identity, prop, enc, ans, sec, size, text,
                  {"subset": None if subset is None else list(subset)})


def arithmetic_queries(timeout_ms=20000):
    """V4, V8, V10: structure-free symbolic arithmetic."""
    out = []
    # V4: start-dependent occupation never below the compulsory formula.
    s = ["(set-logic QF_LRA)", f"(set-option :timeout {timeout_ms})"]
    for x in ("e", "q", "p", "a", "b", "s"):
        s.append(f"(declare-const {x} Real)")
    s += ["(assert (> p 0))", "(assert (<= e s))", "(assert (<= s q))", "(assert (< a b))"]
    occ = f"(ite (<= {smt_min(['b', '(+ s p)'])} {smt_max(['a', 's'])}) 0 (- {smt_min(['b', '(+ s p)'])} {smt_max(['a', 's'])}))"
    om = smt_min(["p", "(- b a)", "(- (+ e p) a)", "(- b q)"])
    s.append(f"(assert (< {occ} (ite (<= {om} 0) 0 {om})))")
    s.append("(check-sat)")
    began = perf_counter()
    out.append(record("arithmetic", "V4", None, real_solver("\n".join(s)).split()[0], perf_counter() - began,
                      len("\n".join(s)), "UNSAT: omega is a valid minimum occupation"))
    # V4b: the formula is attained (it is the exact minimum), SAT expected for equality.
    # V8: expected subset lift arithmetic for |C| <= 3 worlds of 4.
    for k in (1, 2, 3):
        s = ["(set-logic QF_LRA)", f"(set-option :timeout {timeout_ms})"]
        for w in range(4):
            s += [f"(declare-const P{w} Real)", f"(declare-const f{w} Real)", f"(declare-const T{w} Real)",
                  f"(assert (> P{w} 0))", f"(assert (>= T{w} f{w}))"]
        s.append("(assert (= (+ P0 P1 P2 P3) 1))")
        s.append("(declare-const tC Real)")
        C = list(range(k))
        s.append("(assert (or " + " ".join(f"(>= T{w} tC)" for w in C) + "))")
        lift = smt_min([f"(* P{w} (ite (> tC f{w}) (- tC f{w}) 0))" for w in C])
        # products P*T are nonlinear: fix masses to rationals in a second variant
        s.append(f"(assert (< (+ {' '.join(f'(* P{w} T{w})' for w in range(4))}) (+ {' '.join(f'(* P{w} f{w})' for w in range(4))} {lift})))")
        s.append("(check-sat)")
        text = "\n".join(s).replace("QF_LRA", "QF_NRA")
        began = perf_counter()
        ans = real_solver(text).split()[0]
        out.append(record("arithmetic", "V8", None, ans, perf_counter() - began, len(text),
                          "Nonlinear (symbolic masses): UNKNOWN is not a proof; UNSAT is",
                          {"subset_size": k, "logic": "QF_NRA"}))
        # linear variant with fixed rational masses
        masses = [Q(1, 10), Q(2, 10), Q(3, 10), Q(4, 10)]
        lin = text.replace("QF_NRA", "QF_LRA")
        for w, pm in enumerate(masses):
            lin = lin.replace(f"(assert (> P{w} 0))", f"(assert (= P{w} {token(pm)}))")
        lin = lin.replace("(assert (= (+ P0 P1 P2 P3) 1))", "")
        for w, pm in enumerate(masses):
            lin = lin.replace(f"(* P{w} ", f"(* {token(pm)} ")
        began = perf_counter()
        out.append(record("arithmetic", "V8", None, real_solver(lin).split()[0], perf_counter() - began, len(lin),
                          "UNSAT: subset lift is a valid expected lower bound (fixed masses)",
                          {"subset_size": k, "logic": "QF_LRA"}))
    # V10: scalar contract identity  max_w ((a_w + b_w t) - a_w)/b_w = t  with fixed b.
    for b in ((1, 1), (2, 3), (Q(1, 2), 5)):
        s = ["(set-logic QF_LRA)", f"(set-option :timeout {timeout_ms})", "(declare-const t Real)"]
        terms = []
        for w, bw in enumerate(b):
            s.append(f"(declare-const a{w} Real)")
            terms.append(f"(* {token(1 / Q(bw))} (- (+ a{w} (* {token(bw)} t)) a{w}))")
        s.append(f"(assert (not (= {smt_max(terms)} t)))")
        s.append("(check-sat)")
        began = perf_counter()
        out.append(record("arithmetic", "V10", None, real_solver("\n".join(s)).split()[0], perf_counter() - began,
                          len("\n".join(s)), "UNSAT: scalar relaxation value and replay evaluation agree on the ray",
                          {"slopes": [str(x) for x in b]}))
    return out


def sampled_exactness(problem, samples=6, seed=0):
    """V7 (not symbolic): random rational parameter instances of the structure."""
    from dataclasses import replace

    from .capacity_parametric import reference, solve
    from .capacity_windows import prepare

    rng = Random(f"{seed}-{problem.model.identity}")
    g = problem.model
    m = len(g.worlds)
    rows = []
    for k in range(samples):
        res = {i: Q(rng.randrange(1, 13), 2) for i in range(len(g.operations)) if i not in g.backbone}
        worlds = []
        for w in g.worlds:
            d = tuple(res[i] if i in res else Q(rng.randrange(1, 13), 2) for i in range(len(g.operations)))
            worlds.append(replace(w, durations=d))
        p = replace(problem, model=replace(g, worlds=tuple(worlds)))
        try:
            p.validate()
        except ValueError:
            continue
        a = tuple(Q(rng.randrange(-4, 5), 2) for _ in range(m))
        b = tuple(Q(rng.randrange(1, 5), rng.choice((1, 2))) for _ in range(m))
        prep = prepare(p)
        s = solve(prep, None, "W3", offset=a, slope=b)
        r = reference(prep, a, b, "W3")
        rows.append({"sample": k, "solver": s.get("scalar"), "reference": r.get("scalar"),
                     "agree": s.get("scalar") == r.get("scalar")})
    return rows
