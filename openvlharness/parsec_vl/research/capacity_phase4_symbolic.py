"""Phase 4 symbolic corrections (Sections 79-84).

1. V16 active forcing sources (Section 82).  The Phase 3 two-round encoding
   (capacity_phase3_symbolic.P3.rules, rounds=2) derives the second-round
   order of a forced identity o before an observation h in world w from

       OR_v c_v   AND   min_v q_v(o) < E1_w(h) + p_w(h)

   where the minimum ranges over ALL candidate source worlds v, including
   inactive sources (c_v false).  The justified rule (the engine's FORCE
   LATEST, checked per source by capacity_conditioned_check) transfers only
   the latest start of an ACTIVE source:  OR_v (c_v AND q_v(o) < E1 + p).
   ``P4`` implements the justified form.  ``v16_investigation`` runs, on
   targeted three-world structures with one active and one inactive source
   whose inactive latest start is smaller:
     - DIVERGENCE: can the frozen premise hold while the justified premise
       fails?  (SAT = the frozen encoding derives an unjustified order)
     - V16_FROZEN / V16_REPAIRED: is there an original policy violating the
       second-round bounds?  (SAT = unsound bound, UNSAT = bounded evidence)

2. Equality-sensitive control (Section 83): a structure in which a launch
   exactly at the distinguishing date is legal, so weakening the strict
   forcing premise q < d to q <= d must produce SAT; the strict V14 stays UNSAT.

3. Exact-real checks for the discovered defects (Section 84) with the
   independent physical SMT model (capacity_reference.symbolic_physical),
   which never uses the target theorems as premises.

Every answer is reported as SAT / UNSAT / UNKNOWN / TIMEOUT separately.
"""

from fractions import Fraction as Q
from math import inf

from .capacity_phase3_symbolic import P3
from .capacity_symbolic import record, smt_min


class P4(P3):
    """P3 with the justified (active-source) second-round transfer."""

    def rules(self, D, tag="r", omit=None, rounds=1, active=True):
        out = super().rules(D, tag=tag, omit=omit, rounds=1)
        if rounds < 2:
            return out
        g = self.g
        q, E1, e, forced = out["q"], out["E1"], out["e"], out["forced"]
        order2 = dict(out["order"])
        for (w, o), srcs in forced.items():
            for h in sorted(g.backbone):
                if not self.incompatible(o, h):
                    continue
                if active:
                    parts = [f"(and {c} (< {q[v][o]} (+ {E1[w][h]} {self.dur(w, h)})))" for v, c in srcs]
                    order2[(w, o, h)] = "(or " + " ".join(parts) + ")"
                else:  # the frozen Phase 3 form, kept for the comparison
                    cond = "(or " + " ".join(c for _, c in srcs) + ")"
                    qo = smt_min([q[v][o] for v, _ in srcs])
                    order2[(w, o, h)] = f"(and {cond} (< {qo} (+ {E1[w][h]} {self.dur(w, h)})))"
        E2 = self.observation_earliest(e, order2, tag + "b", base=E1)
        out["order2"] = order2
        out["E2"], out["d2"] = E2, self.separation(E2, tag + "b", omit)
        return out


def _ans(enc, extra):
    ans, sec, size = enc.run(extra)
    return ans, sec, size


def v16_structures():
    """Targeted three-world structures (Section 82)."""
    from .capacity_phase3_cases import op, problem, world

    out = []
    # S1: w = world 0 (o optional); v1 = world 1 distinguished late by b; v2 = world 2 distinguished
    # early by a; o shares a unit pool with b (incompatible), a uses a second pool.
    ops = [op("a", 0), op("b", 0), op("o", 1)]
    ws = [world(1, {0, 1}, (1, 2, 1), ("x", "x", "x")),
          world(1, {0, 1, 2}, (1, 2, 1), ("x", "y", "x")),
          world(1, {0, 1, 2}, (1, 2, 1), ("y", "x", "x"))]
    out.append(problem("V16-S1-active-inactive", ops, ws, {0, 1}, (1, 1), [(0, 1), (1, 0), (1, 0)]))
    # S2: same, plus a fourth world identical to w on a and b (more candidate sources)
    ws2 = ws + [world(1, {0, 1, 2}, (1, 2, 1), ("y", "y", "x"))]
    out.append(problem("V16-S2-four-worlds", ops, ws2, {0, 1}, (1, 1), [(0, 1), (1, 0), (1, 0)]))
    # S3: o incompatible with both observations (single pool), three worlds
    out.append(problem("V16-S3-single-pool", ops, ws, {0, 1}, (1,), [(1,), (1,), (1,)]))
    return out


def v16_investigation(timeout_ms=60000):
    rows = []
    for p in v16_structures():
        g = p.model
        m = len(g.worlds)
        Dt = [f"D_{w}" for w in range(m)]
        # (a) divergence of the derived premises (no policy needed)
        enc = P4(p, timeout_ms=timeout_ms)
        Ra = enc.rules(Dt, tag="ra", rounds=2, active=True)
        Rf = enc.rules(Dt, tag="rf", rounds=2, active=False)
        div = [f"(and {Rf['order2'][k]} (not {Ra['order2'][k]}))" for k in Ra["order2"]
               if k in Rf["order2"] and k not in Ra["order"]]
        # require one active and one inactive source with the inactive latest start smaller
        multi = [(w, o, srcs) for (w, o), srcs in Ra["forced"].items() if len(srcs) >= 2]
        pattern = []
        for w, o, srcs in multi:
            for v1, c1 in srcs:
                for v2, c2 in srcs:
                    if v1 != v2:
                        pattern.append(f"(and {c1} (not {c2}) (< {Ra['q'][v2][o]} {Ra['q'][v1][o]}))")
        if div and pattern:
            ans, sec, size = _ans(enc, ["(or " + " ".join(div) + ")", "(or " + " ".join(pattern) + ")"])
        else:
            ans, sec, size = "VACUOUS", 0, 0
        rows.append(record(g.identity, "V16_DIVERGENCE", enc, ans, sec, size,
                           "SAT = the frozen encoding derives an order the justified rule does not",
                           {"multi_source_pairs": len(multi)}))
        # (b) soundness of the second-round bounds against the original policy, frozen vs repaired
        for name, active in (("V16_PHASE3_ORIGINAL_CLASS", None), ("V16_FROZEN_ENCODING", False),
                             ("V16_REPAIRED_ENCODING", True)):
            enc = P3(p, timeout_ms=timeout_ms) if active is None else P4(p, timeout_ms=timeout_ms)
            S, Y = enc.policy()
            R = enc.rules(Dt, rounds=2) if active is None else enc.rules(Dt, rounds=2, active=active)
            bad = [f"(< osig_{w}_{v} {R['d2'][w][v]})" for w in range(m) for v in range(w + 1, m)]
            bad += [f"(< {S[w][h]} {R['E2'][w][h]})" for w in range(m) for h in sorted(g.backbone)]
            ans, sec, size = enc.run(["(or " + " ".join(bad) + ")"])
            rows.append(record(g.identity, name, enc, ans, sec, size,
                               "SAT = an original policy violates a second-round bound (unsound); "
                               "UNSAT = bounded evidence for this structure"))
    return rows


def equality_control(timeout_ms=30000):
    """Section 83: strict forcing premise vs its non-strict weakening."""
    from .capacity_phase3_cases import op, problem, world

    # a: backbone observation distinguishing w (outcome x) from v (outcome y); o required in v only,
    # compatible with a (capacity 2), so o may launch in v exactly when a completes.
    p = problem("EQ-control", [op("a", 0), op("o", 1)],
                [world(1, {0}, (1, 1), ("x", "x")), world(1, {0, 1}, (1, 1), ("y", "x"))], {0}, (2,), [(1,), (1,)])
    rows = []
    for prop in ("V14", "CONTROL_EQUALITY_PRE_OBSERVATION"):
        enc = P4(p, timeout_ms=timeout_ms)
        S, Y = enc.policy()
        R = enc.rules([f"D_{w}" for w in range(2)])
        bad = []
        for (w, o), srcs in R["forced"].items():
            for v, c in srcs:
                cc = c if prop == "V14" else c.replace("(< ", "(<= ", 1)
                bad.append(f"(and {cc} (not {Y[w][o]}))")
        ans, sec, size = enc.run(["(or " + " ".join(bad) + ")"]) if bad else ("VACUOUS", 0, 0)
        rows.append(record(p.model.identity, prop, enc, ans, sec, size,
                           "UNSAT expected (strict premise)" if prop == "V14" else
                           "SAT expected: launch exactly at the distinction date is legal, not forced"))
    return rows


def defect_checks(timeout_ms=30000):
    """Section 84 exact-real checks on the independent physical SMT model."""
    from dataclasses import replace

    from .capacity_joint_reference import smt, smt_expected_below
    from .capacity_phase3_cases import op, problem, world
    from .capacity_phase4_checks import witness
    from .capacity_reference import token

    rows = []

    def add(cid, ans, expect, text):
        rows.append({"id": cid, "answer": ans, "expect": expect, "ok": ans == expect, "meaning": text})

    w03 = witness("W03-normalized-forcing")
    D = (Q(3), Q(2))
    # DEADLINE needs mandatory membership: K is present in B and finishes after D_B in some policy meeting D
    finish = f"(+ s_1_1 {token(w03.model.worlds[1].durations[1])})"
    add("deadline-requires-mandatory", smt(w03, D, [f"(and y_1_1 (> {finish} {token(D[1])}))"], timeout_ms),
        "SAT", "an original policy meeting D runs optional K in B past D_B (so no DEADLINE on K in B)")
    add("optional-continues-after-evidence-ready", smt(w03, D, [f"(> {finish} {token(D[1])})"], timeout_ms),
        "SAT", "optional work may continue beyond the evidence-ready completion")
    # a conditional earliest-start fact does not imply presence
    add("earliest-does-not-imply-presence", smt(w03, (inf, inf), ["(not y_1_1)"], timeout_ms), "SAT",
        "with no deadlines some original policy never buys K in B")
    # invalid conversion: the 13/2 master value is above the original optimum 11/2
    w4 = replace(w03, model=replace(w03.model, penalty=Q(4)))
    add("frozen-cut-bound-13/2-exceeds-optimum", smt(w4, (inf, inf), [smt_expected_below(w4, Q(13, 2))], timeout_ms),
        "SAT", "some original policy has expected objective < 13/2: the converted cut was invalid")
    add("optimum-11/2-not-undercut", smt(w4, (inf, inf), [smt_expected_below(w4, Q(11, 2))], timeout_ms),
        "UNSAT", "no original policy has expected objective < 11/2")
    # query-required optional identity
    q = problem("require-optional", [op("H", 0), op("X", 1)], [world(1, {0}, (2, 1), ("x", "x"))], {0}, (2,),
                [(1,), (1,)])
    add("required-optional-feasible", smt(q, (Q(2),), ["y_0_1"], timeout_ms), "SAT",
        "a policy buys optional X and meets deadline 2 (false INFEASIBLE_PROVEN refuted)")
    # strict interval endpoint: zero slack is feasible (no empty window)
    z = problem("zero-slack", [op("H", 0)], [world(1, {0}, (2,), ("x",))], {0}, (1,), [(1,)])
    add("zero-slack-feasible", smt(z, (Q(2),), [], timeout_ms), "SAT",
        "finishing exactly at the deadline is feasible (strict endpoint)")
    add("below-zero-slack-infeasible", smt(z, (Q(2) - Q(1, 10**6),), [], timeout_ms), "UNSAT",
        "any smaller deadline is infeasible")
    return rows


def a7_note():
    return {"id": "A7-box", "lower_duration": "1/2", "upper_duration": "6", "deadline_box": "[0, 40]",
            "meaning": "symbolic durations are strictly positive by the box; zero durations are rejected by "
                       "validate() and are outside every symbolic query"}


def v16_rerun(problems, timeout_ms=30000):
    """Rerun V16 with the repaired (active-source) encoding on the retained symbolic records."""
    rows = []
    for p in problems:
        g = p.model
        m = len(g.worlds)
        enc = P4(p, timeout_ms=timeout_ms)
        S, Y = enc.policy()
        R = enc.rules([f"D_{w}" for w in range(m)], rounds=2, active=True)
        bad = [f"(< osig_{w}_{v} {R['d2'][w][v]})" for w in range(m) for v in range(w + 1, m)]
        bad += [f"(< {S[w][h]} {R['E2'][w][h]})" for w in range(m) for h in sorted(g.backbone)]
        ans, sec, size = enc.run(["(or " + " ".join(bad) + ")"])
        rows.append(record(g.identity, "V16_REPAIRED", enc, ans, sec, size,
                           "UNSAT: two justified (active-source) propagation rounds remain sound"))
    return rows
