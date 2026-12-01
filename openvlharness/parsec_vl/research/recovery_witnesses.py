"""Track D analytical witnesses with hand-derived expected labels (§94-95, §135).

Each entry: (instance, expected exact label, expected per-world label, note).
Labels: "FEASIBLE" / "INFEASIBLE". Certificate-validity witnesses live in
``invalid_certificates`` and target individual verifier checks.
"""

from __future__ import annotations

from dataclasses import replace

from .recovery import FAIL, RInstance, ROp, RWorld, nonanticipativity_witness


def _inst(name, ops, worlds, budget, actors=None, family="witness"):
    actors = actors or (budget,)
    return RInstance(name, tuple(ops), tuple(worlds), budget, tuple(actors), family)


def W(weight, outcomes, *reqs):
    return RWorld(weight, tuple(outcomes), tuple(tuple(tuple(r) for r in req) for req in reqs))


def catalogue():
    out = []
    add = lambda inst, exact, per_world, note: out.append((inst, exact, per_world, note))

    # 1 fixed-obligation regression: one route per requirement, probe guards.
    ops = [ROp("q"), ROp("a"), ROp("b")]
    worlds = [W(1, ("A", "ok", "ok"), [(0,)], [(1,)]), W(1, ("B", "ok", "ok"), [(0,)], [(2,)])]
    add(_inst("fixed-regression-fits", ops, worlds, 2), "FEASIBLE", "FEASIBLE", "probe then world-specific single route")
    add(_inst("fixed-regression-starved", ops, worlds, 1), "INFEASIBLE", "INFEASIBLE", "probe plus one route needs 2")

    # 2 D1 full revelation sufficiency with alternatives.
    ops = [ROp("q"), ROp("a1", cost=2), ROp("a2"), ROp("b1"), ROp("b2", cost=3)]
    worlds = [W(1, ("A",) + ("ok",) * 4, [(0,)], [(1,), (2,)]), W(1, ("B",) + ("ok",) * 4, [(0,)], [(3,), (4,)])]
    add(_inst("d1-revelation", ops, worlds, 2), "FEASIBLE", "FEASIBLE", "probe reveals; cheapest route per world")
    add(_inst("d1-revelation-tight", ops, worlds, 1), "INFEASIBLE", "INFEASIBLE", "probe alone exhausts budget")

    # 3 D2 incompatible per-world witnesses (§94) and its loosened control.
    w = nonanticipativity_witness()
    add(w, "INFEASIBLE", "FEASIBLE", "mandatory §94 witness")
    add(replace(w, name="nonanticipativity-budget3", budget=3, actor_budgets=(3,)), "FEASIBLE", "FEASIBLE", "one more unit restores viability")

    # 4 shared alternative prerequisites: q after a OR b; world needs q and either a or b.
    ops = [ROp("a"), ROp("b"), ROp("q", requires_any=((0,), (1,)))]
    worlds = [W(1, ("ok", "ok", "A"), [(2,)], [(0,), (1,)]), W(1, ("ok", "ok", "B"), [(2,)], [(0,), (1,)])]
    add(_inst("or-prereq-common", ops, worlds, 2), "FEASIBLE", "FEASIBLE", "any prerequisite is a common route")

    # 5 common observation prefix: q1 then q2 (needs q1) reveals world; routes after.
    ops = [ROp("q1"), ROp("q2", requires_any=((0,),)), ROp("a"), ROp("b")]
    worlds = [W(1, ("x", "A", "ok", "ok"), [(1,)], [(2,)]), W(1, ("x", "B", "ok", "ok"), [(1,)], [(3,)]),
              W(1, ("y", "C", "ok", "ok"), [(1,)], [(2,)])]
    add(_inst("progressive-prefix", ops, worlds, 3), "FEASIBLE", "FEASIBLE", "two-stage observation prefix")

    # 6 multiple requirements, alternatives, heterogeneous charges.
    ops = [ROp("q"), ROp("o1", cost=2), ROp("o2"), ROp("g", cost=3), ROp("z")]
    worlds = [W(1, ("A",) + ("ok",) * 4, [(0,)], [(1,), (2,)], [(3,), (4,)]),
              W(2, ("B",) + ("ok",) * 4, [(0,)], [(2,)], [(4,)])]
    add(_inst("multi-requirement", ops, worlds, 3), "FEASIBLE", "FEASIBLE", "q + o2 + z in both worlds")
    add(_inst("multi-requirement-tight", ops, worlds, 2), "INFEASIBLE", "INFEASIBLE", "needs 3 units")

    # 7 shared reusable work: prefix p feeds world-specific reads; speculation on p is reusable.
    ops = [ROp("q"), ROp("p", cost=2), ROp("ra", requires_any=((1,),)), ROp("rb", requires_any=((1,),)), ROp("da", cost=4), ROp("db", cost=4)]
    worlds = [W(1, ("A",) + ("ok",) * 5, [(0,)], [(2,), (4,)]), W(1, ("B",) + ("ok",) * 5, [(0,)], [(3,), (5,)])]
    add(_inst("shared-prefix-reuse", ops, worlds, 4), "FEASIBLE", "FEASIBLE", "q + p + read = 4")

    # 8 binding global budget with heterogeneous charges.
    ops = [ROp("q"), ROp("a", cost=3), ROp("b", cost=2)]
    worlds = [W(1, ("A", "ok", "ok"), [(0,)], [(1,), (2,)]), W(1, ("B", "ok", "ok"), [(0,)], [(2,)])]
    add(_inst("global-binding", ops, worlds, 3), "FEASIBLE", "FEASIBLE", "q + b everywhere")
    add(_inst("global-binding-short", ops, worlds, 2), "INFEASIBLE", "INFEASIBLE", "q + b needs 3")

    # 9 global affordable but actor-specific infeasible.
    ops = [ROp("q", actor=0), ROp("a", actor=1, cost=2), ROp("b", actor=0, cost=2)]
    worlds = [W(1, ("A", "ok", "ok"), [(0,)], [(1,), (2,)]), W(1, ("B", "ok", "ok"), [(0,)], [(1,), (2,)])]
    add(_inst("actor-binding", ops, worlds, 5, (2, 1)), "INFEASIBLE", "INFEASIBLE", "actor 0 has q=1 so b(2) exceeds; actor 1 cap 1 < a")
    add(_inst("actor-binding-relaxed", ops, worlds, 5, (3, 1)), "FEASIBLE", "FEASIBLE", "actor 0 can afford q + b")

    # 10 individually feasible actor plans that cannot compose globally.
    ops = [ROp("q", actor=0), ROp("x", actor=0, cost=2), ROp("y", actor=1, cost=2)]
    worlds = [W(1, ("A", "ok", "ok"), [(0,)], [(1,)], [(2,)])]
    add(_inst("actor-composition", ops, worlds, 4, (3, 2)), "INFEASIBLE", "INFEASIBLE", "actors fit locally (3,2) but global 5 > 4")

    # 11 correlated worlds sharing outcomes; observation only partially informative.
    ops = [ROp("q"), ROp("a"), ROp("b")]
    worlds = [W(1, ("x", "ok", "ok"), [(0,)], [(1,)]), W(1, ("x", "ok", "ok"), [(0,)], [(2,)])]
    add(_inst("indistinguishable-worlds", ops, worlds, 2), "INFEASIBLE", "FEASIBLE",
        "q cannot separate the worlds; both a and b needed robustly")
    add(_inst("indistinguishable-worlds-3", ops, worlds, 3), "FEASIBLE", "FEASIBLE", "pay both routes")

    # 12 common route more expensive than every clairvoyant route but required for robustness.
    ops = [ROp("a"), ROp("b"), ROp("c", cost=2)]
    worlds = [W(1, ("ok", "ok", "ok"), [(0,), (2,)]), W(1, ("ok", "ok", "ok"), [(1,), (2,)])]
    add(_inst("common-route-premium", ops, worlds, 2), "FEASIBLE", "FEASIBLE",
        "no observation: c (cost 2) or a+b (2) both robust; clairvoyant cost 1")
    add(_inst("common-route-premium-tight", ops, worlds, 1), "INFEASIBLE", "FEASIBLE", "clairvoyant 1 vs robust 2")

    # 13 paid but failed operations: a fails in world B; alternative route needed there.
    ops = [ROp("q"), ROp("a"), ROp("b")]
    worlds = [W(1, ("A", "ok", "ok"), [(0,)], [(1,), (2,)]), W(1, ("B", FAIL, "ok"), [(0,)], [(1,), (2,)])]
    add(_inst("paid-failure", ops, worlds, 2), "FEASIBLE", "FEASIBLE", "q first, then a in A or b in B")
    # Speculating a first wastes budget in B (checked as an admission witness).

    # 14 route choices alter future information availability (q needs a or b) with slack.
    ops = [ROp("a"), ROp("b"), ROp("q", requires_any=((0,), (1,))), ROp("c")]
    worlds = [W(1, ("ok", "ok", "A", "ok"), [(2,)], [(0,), (3,)]), W(1, ("ok", "ok", "B", "ok"), [(2,)], [(1,), (3,)])]
    add(_inst("information-dependent-route", ops, worlds, 3), "FEASIBLE", "FEASIBLE", "a, q, then c if B")
    add(_inst("information-dependent-route-tight", ops, worlds, 2), "INFEASIBLE", "FEASIBLE", "§94 variant with fallback c")

    # 15 exact infeasibility under any order (impossible requirement).
    ops = [ROp("a", cost=2)]
    worlds = [W(1, ("ok",), [(0,)])]
    add(_inst("over-budget", ops, worlds, 1), "INFEASIBLE", "INFEASIBLE", "single requirement exceeds budget")
    worlds = [W(1, (FAIL,), [(0,)])]
    add(_inst("only-route-fails", ops, worlds, 5), "INFEASIBLE", "INFEASIBLE", "the only route fails")

    # 16 loose budgets: everything viable.
    ops = [ROp("q"), ROp("a"), ROp("b"), ROp("c")]
    worlds = [W(1, ("A", "ok", "ok", "ok"), [(0,)], [(1,), (2,)]), W(1, ("B", "ok", "ok", "ok"), [(0,)], [(3,)])]
    add(_inst("loose", ops, worlds, 10), "FEASIBLE", "FEASIBLE", "generous budget")

    # 17 single deterministic world: per-world and exact coincide.
    worlds = [W(1, ("A", "ok", "ok", "ok"), [(0,)], [(1,), (2,)])]
    add(_inst("single-world", ops, worlds, 2), "FEASIBLE", "FEASIBLE", "one world")
    add(_inst("single-world-tight", ops, worlds, 1), "INFEASIBLE", "INFEASIBLE", "one world, short")

    # 18 three worlds, two-level partition with OR-prerequisite observation.
    ops = [ROp("a"), ROp("b"), ROp("q", requires_any=((0,), (1,))), ROp("r", requires_any=((2,),))]
    worlds = [W(1, ("ok", "ok", "A", "1"), [(3,)], [(0,)]), W(1, ("ok", "ok", "A", "2"), [(3,)], [(0,)]),
              W(1, ("ok", "ok", "B", "3"), [(3,)], [(1,)])]
    add(_inst("progressive-or", ops, worlds, 3), "INFEASIBLE", "FEASIBLE",
        "three-world §94 variant: a,q,r fits A-worlds but B then needs b (4 units); symmetric for b first. "
        "Initially mislabelled FEASIBLE by hand; corrected after solver and enumerator agreed")
    add(_inst("progressive-or-4", ops, worlds, 4), "FEASIBLE", "FEASIBLE", "one more unit restores viability")
    return out


def _fix_expected(rows):
    """Expected labels above are hand-derived; ``progressive-or`` is checked in tests separately."""
    return rows


def witnesses():
    return [inst for inst, *_ in catalogue()]


def invalid_certificates():
    """(name, instance, paid, support, certificate, expected failure substring)."""
    w = replace(nonanticipativity_witness(), name="cert-base", budget=3, actor_budgets=(3,))
    good = {"support": [0, 1], "action": 0, "children": {"ok": {"support": [0, 1], "action": 1, "children": {
        "ok": {"support": [0, 1], "action": 2, "children": {"A": {"support": [0], "action": None},
                                                           "B": {"support": [1], "action": None}}}}}}}
    missing = {"support": [0, 1], "action": 0, "children": {"ok": {"support": [0, 1], "action": 2, "children": {
        "A": {"support": [0], "action": None}}}}}
    hidden = {"support": [0, 1], "action": 0, "children": {"ok": {"support": [0], "action": 2, "children": {
        "A": {"support": [0], "action": None}, "B": {"support": [1], "action": 1,
                                                     "children": {"ok": {"support": [1], "action": None}}}}}}}
    wrong_terminal = {"support": [0, 1], "action": 0, "children": {"ok": {"support": [0, 1], "action": 2, "children": {
        "A": {"support": [0], "action": None}, "B": {"support": [1], "action": None}}}}}
    no_prereq = {"support": [0, 1], "action": 2, "children": {}}
    repeat = {"support": [0, 1], "action": 0, "children": {"ok": {"support": [0, 1], "action": 0, "children": {}}}}
    tight = replace(w, budget=2, actor_budgets=(2,))
    _three = replace(w, name="cert-unsupported", worlds=(*w.worlds, RWorld(1, ("ok", "ok", "C"), (((0, 2),),))))
    failing = _inst("cert-failed-route", [ROp("q"), ROp("a"), ROp("b")],
                    [W(1, ("A", FAIL, "ok"), [(0,)], [(1,), (2,)])], 3)
    reuse_failed = {"support": [0], "action": 0, "children": {"A": {"support": [0], "action": 1, "children": {
        FAIL: {"support": [0], "action": None}}}}}
    return [
        ("valid", w, frozenset(), (0, 1), good, None),
        ("missing-branch", w, frozenset(), (0, 1), missing, "missing branch"),
        ("hidden-world-decision", w, frozenset(), (0, 1), hidden, "support differs"),
        ("unsatisfied-terminal", w, frozenset(), (0, 1), wrong_terminal, "terminal without requirement"),
        ("missing-dependency", w, frozenset(), (0, 1), no_prereq, "prerequisites"),
        ("repeated-operation", w, frozenset(), (0, 1), repeat, "invalid or repeated"),
        ("incorrect-cost", tight, frozenset(), (0, 1), good, "budget exceeded"),
        ("stale-state", w, frozenset({0, 1}), (0, 1), good, "invalid or repeated"),
        ("invalid-reuse-of-failed-op", failing, frozenset(), (0,), reuse_failed, "terminal without requirement"),
        ("unsupported-world", _three, frozenset(), (0, 1, 2), good, "missing branch"),
    ]
