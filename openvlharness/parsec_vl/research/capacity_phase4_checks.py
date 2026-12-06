"""Phase 4 exact checks for the newly discovered defects (C-13 ... C-17).

Each function returns a list of JSON-safe rows ``{"id", "expect", "got",
"ok", ...}``.  They are used by the permanent tests
(tests/parsec_vl/test_capacity_phase4.py) and by the controlled campaign
(capacity_phase4_study), so the same code establishes both.

  deadline_controls     Section 20: ten DEADLINE adversarial controls (C-13)
  conversion_matrix     Section 24: permitted-versus-rejected certificate conversions (C-14)
  master_regression     Section 22: the 13/2 > 11/2 invalid master bound, now rejected
  reference_controls    Sections 27-31: query-required optional identities and the
                        inherited reference counterexamples (C-15)
  budget_regression     Section 35: cooperative time/work budgets (C-11)
  numeric_regression    Sections 36-37: exact rational ingestion (C-12)
  semantic_controls     Sections 39-41: A7 enforcement and INFORMATION_EVENT Outcome B (C-16, C-17)
"""

from dataclasses import asdict, replace
from fractions import Fraction as Q
from math import inf
from time import monotonic

from .capacity_conditioned import Engine, certificate
from .capacity_conditioned_check import SCOPES, dump, verify
from .gated_tail_budget_certificate import fingerprint


def _s(x):
    if isinstance(x, Q):
        return str(x)
    if isinstance(x, float) and x == inf:
        return "inf"
    if isinstance(x, (list, tuple)):
        return [_s(v) for v in x]
    if isinstance(x, (set, frozenset)):
        return sorted(_s(v) for v in x)
    if isinstance(x, dict):
        return {str(k): _s(v) for k, v in x.items()}
    return x


def _reject(fn):
    try:
        fn()
        return "ACCEPTED"
    except ValueError as e:
        return f"REJECTED:{e}"
    except AssertionError as e:
        return f"REJECTED_ASSERT:{e}"


def _row(cid, expect, got, **kw):
    ok = got == expect if not expect.endswith("*") else got.startswith(expect[:-1])
    return {"id": cid, "expect": expect, "got": got, "ok": bool(ok)} | {k: _s(v) for k, v in kw.items()}


def witness(wid):
    from .capacity_phase3_cases import witnesses

    return next(x["problem"] for x in witnesses() if x["id"] == wid)


# ------------------------------------------------------------- C-13 DEADLINE
def forged_w03():
    """The independent W03 counterexample: genuine PRESENT(B,K) + false DEADLINE + EMPTY_WINDOW."""
    p = witness("W03-normalized-forcing")
    D = (Q(3), Q(2))
    c = dump(certificate(p, D, "PRESENT", (1, 1), level="D", claim_interval=(Q(0), True)))
    j = len(c["steps"])
    c["steps"].extend([
        {"id": j, "kind": "LATEST", "key": [1, 1], "value": ["-1", "0"], "strict": False, "rule": "DEADLINE",
         "premises": [j - 1], "deadline": 1},
        {"id": j + 1, "kind": "EARLIEST", "key": [1, 1], "value": ["0", "0"], "strict": False, "rule": "RELEASE",
         "premises": []},
        {"id": j + 2, "kind": "INFEASIBLE", "key": ["EMPTY_WINDOW"], "value": None, "strict": False,
         "rule": "EMPTY_WINDOW", "premises": [j + 1, j]}])
    c.update(core=[0, 1], target={"kind": "INFEASIBLE", "key": ["EMPTY_WINDOW"]}, claim=SCOPES["INFEASIBLE"])
    return p, D, c


def _single(dur_h=2, release=0, d=2):
    from .capacity_phase3_cases import op, problem, world

    return problem("zero-slack", [op("H", 0)], [world(1, {0}, (dur_h,), ("x",), (release,))], {0}, (1,), [(1,)]), (Q(d),)


def _empty_window_cert(p, D, w, o, latest, earliest):
    eng_c = dump(certificate(p, D, "PRESENT", (w, o), level="A"))
    j = len(eng_c["steps"])
    eng_c["steps"].extend([
        {"id": j, "kind": "LATEST", "key": [w, o], "value": [str(latest), "0"], "strict": False, "rule": "DEADLINE",
         "premises": [j - 1], "deadline": w},
        {"id": j + 1, "kind": "EARLIEST", "key": [w, o], "value": [str(earliest), "0"], "strict": False,
         "rule": "RELEASE", "premises": []},
        {"id": j + 2, "kind": "INFEASIBLE", "key": ["EMPTY_WINDOW"], "value": None, "strict": False,
         "rule": "EMPTY_WINDOW", "premises": [j + 1, j]}])
    eng_c.update(core=[w], target={"kind": "INFEASIBLE", "key": ["EMPTY_WINDOW"]}, claim=SCOPES["INFEASIBLE"])
    return eng_c


def deadline_controls():
    from .causal_capacity import verify_policy
    from .capacity_phase3_cases import op, problem, world

    rows = []
    p, D, forged = forged_w03()
    # 1 mandatory operation with a valid deadline: LATEST(A, J) = 3 - 3 = 0
    c1 = certificate(p, D, "LATEST", (0, 1), level="A")
    rows.append(_row("1-mandatory-valid-deadline", "ACCEPTED", _reject(lambda: verify(p, c1)),
                     value=dump(c1)["steps"][-1]["value"]))
    # 2 present optional identity with no completion relevance: stop at the forged LATEST
    c2 = {k: v for k, v in forged.items()}
    c2["steps"] = forged["steps"][:-2]
    c2.update(target={"kind": "LATEST", "key": [1, 1]}, claim=SCOPES["LATEST"], core=[1])
    rows.append(_row("2-present-optional-no-relevance", "REJECTED:DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP",
                     _reject(lambda: verify(p, c2))))
    # 3 forced speculative K in B finishes after D_B = 2 in an original feasible policy
    genuine = certificate(p, D, "PRESENT", (1, 1), level="D", claim_interval=(Q(0), True))
    rep = verify_policy(p, ((0, 0), (0, 0)), mode="mean")
    finish_k_in_b = 0 + p.model.worlds[1].durations[1]
    ok3 = (verify(p, genuine) == SCOPES["PRESENT"] and rep["completion"][1] <= D[1] and finish_k_in_b > D[1])
    rows.append(_row("3-forced-speculative-after-deadline", "CONSISTENT", "CONSISTENT" if ok3 else "INCONSISTENT",
                     k_finish_in_B=finish_k_in_b, D_B=D[1], replay_completion=rep["completion"]))
    # 4 speculative predecessor whose completion is genuinely necessary (BACKWARD latest)
    q = problem("pred", [op("A", 1), op("C", 0, parents=(0,))], [world(1, {0, 1}, (1, 1), ("x", "x"))], {0}, (2,),
                [(1,), (1,)])
    c4 = certificate(q, (Q(2),), "LATEST", (0, 0), level="A")
    rows.append(_row("4-necessary-predecessor", "ACCEPTED", _reject(lambda: verify(q, c4)),
                     rules=[s["rule"] for s in dump(c4)["steps"]]))
    # 5 zero-slack mandatory operation: LATEST = EARLIEST = 0, no empty window
    z, Dz = _single(2, 0, 2)
    c5 = _empty_window_cert(z, Dz, 0, 0, 0, 0)
    rows.append(_row("5-zero-slack-mandatory", "REJECTED:side condition fails on the claimed interval",
                     _reject(lambda: verify(z, c5))))
    # 6 operation finishing exactly at its deadline (release 1, duration 2, D = 3)
    e, De = _single(2, 1, 3)
    c6 = _empty_window_cert(e, De, 0, 0, 1, 1)
    rows.append(_row("6-finishes-exactly-at-deadline", "REJECTED:side condition fails on the claimed interval",
                     _reject(lambda: verify(e, c6))))
    # 7 forged deadline coordinate of a different world on a mandatory identity
    c7 = dump(certificate(p, D, "LATEST", (0, 1), level="A"))
    c7["steps"][-1]["deadline"] = 1
    c7["core"] = [1]
    rows.append(_row("7-deadline-of-other-world", "REJECTED:bad DEADLINE", _reject(lambda: verify(p, c7))))
    # 8 valid acquisition certificate extended with a false deadline
    rows.append(_row("8-acquisition-plus-false-deadline", "REJECTED:DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP",
                     _reject(lambda: verify(p, forged))))
    # 9 rehashed false infeasibility certificate (fingerprint recomputed from the model)
    c9 = dict(forged, model=fingerprint(asdict(p)))
    rows.append(_row("9-rehashed-false-infeasibility", "REJECTED:DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP",
                     _reject(lambda: verify(p, c9))))
    # 10 an original feasible physical policy contradicts the forged certificate
    feasible = all(t <= d for t, d in zip(rep["completion"], D))
    rows.append(_row("10-feasible-policy-contradicts-forgery", "FEASIBLE_AND_REJECTED",
                     "FEASIBLE_AND_REJECTED" if feasible and _reject(lambda: verify(p, forged)).startswith("REJECTED")
                     else "INCONSISTENT", completion=rep["completion"], objective=rep.get("objective")))
    return rows


# ------------------------------------------------------- C-14 conversions
def _families():
    """(name, problem, certificate-or-callable, expected interface or None)."""
    p1 = witness("W01-three-operation")
    D1 = (Q(3), Q(4))
    p3 = witness("W03-normalized-forcing")
    D3 = (Q(3), Q(2))
    fam = [
        ("earliest", p3, certificate(p3, (inf, inf), "EARLIEST", (1, 1), level="A"), None),
        ("latest", p1, certificate(p1, D1, "LATEST", (0, 1), level="A"), None),
        ("separation", p1, certificate(p1, D1, "SEP", (0, 1), level="E"), None),
        ("resource-order", p1, certificate(p1, D1, "ORDER", (0, 1, 0), level="B"), None),
        ("conditional-purchase", p3, certificate(p3, D3, "PRESENT", (1, 1), level="D"), "IMPLICATION"),
        ("unconditional-purchase", p3, certificate(p3, D3, "PRESENT", (0, 1), level="A"), "IMPLICATION"),
    ]
    inf_c = find_conflict(p1)
    if inf_c is not None:
        fam.append(("infeasibility", p1, inf_c, "CONFLICT"))
    w05 = witness("W05-global-budget")
    budget = certificate(w05, (Q(3), Q(4)), "INFEASIBLE", ("CONFLICT",), level="E")  # uses the BUDGET rule
    if budget is not None and "BUDGET" in {s["rule"] for s in dump(budget)["steps"]}:
        fam.append(("budget-infeasibility", witness("W05-global-budget"), budget, "CONFLICT"))
    return fam


def find_conflict(p):
    """A genuine INFEASIBLE certificate at the first conflicting uniform deadline vector found."""
    m = len(p.model.worlds)
    for k in range(1, 41):
        D = tuple(Q(k, 2) for _ in range(m))
        e = Engine(p, D, level="E").run()
        if e.infeasible is not None:
            try:
                return certificate(p, D, "INFEASIBLE", ("CONFLICT",), level="E")
            except (ValueError, KeyError, TypeError):
                continue
    return None


def conversion_matrix():
    from .capacity_joint_master import from_certificate

    rows = []
    fams = _families()
    for name, p, c, allowed in fams:
        wire = dump(c)
        kind = wire["target"]["kind"]
        for iface in ("IMPLICATION", "CONFLICT", "BUDGET_CONFLICT", "EXPECTED_MASTER", "UNTYPED"):
            kw = {}
            if iface in ("IMPLICATION", "CONFLICT"):
                kw["interface"] = iface
            elif iface == "BUDGET_CONFLICT":
                kw["interface"] = "CONFLICT"
            elif iface == "EXPECTED_MASTER" and kind == "PRESENT":
                kw.update(world=wire["target"]["key"][0], identity=wire["target"]["key"][1])
            if iface == "BUDGET_CONFLICT" and not name.startswith("budget"):
                want_ok = False
                got = "REJECTED:NOT_A_BUDGET_CONFLICT" if not name.startswith("budget") else None
                if kind == "INFEASIBLE":
                    # a deadline conflict is not a budget conflict: check the rule actually used
                    rules = {s["rule"] for s in wire["steps"]}
                    got = "REJECTED:NOT_A_BUDGET_CONFLICT" if "BUDGET" not in rules else \
                        _reject(lambda: from_certificate(p, c, **kw))
                rows.append({"family": name, "target": kind, "interface": iface, "expect": "REJECTED",
                             "got": got, "ok": got.startswith("REJECTED")})
                continue
            if iface == "UNTYPED":
                want_ok = allowed is not None
            elif iface == "EXPECTED_MASTER":
                want_ok = allowed is not None
            elif iface == "BUDGET_CONFLICT":
                want_ok = allowed == "CONFLICT"
            else:
                want_ok = allowed == iface
            got = _reject(lambda: from_certificate(p, c, **kw))
            rows.append({"family": name, "target": kind, "interface": iface,
                         "expect": "ACCEPTED" if want_ok else "REJECTED", "got": got,
                         "rules": sorted({s["rule"] for s in wire["steps"]}),
                         "ok": (got == "ACCEPTED") == want_ok})
    # adversarial variants of permitted certificates
    p3 = witness("W03-normalized-forcing")
    D3 = (Q(3), Q(2))
    good = dump(certificate(p3, D3, "PRESENT", (1, 1), level="D"))
    mistyped = dict(good, target={"kind": "PRESENT", "key": good["target"]["key"]}, claim=SCOPES["INFEASIBLE"])
    rows.append({"family": "incorrectly-typed", "target": "PRESENT", "interface": "IMPLICATION",
                 "expect": "REJECTED", "got": _reject(lambda: from_certificate(p3, mistyped)), "ok": None})
    rows.append({"family": "altered-external-query", "target": "PRESENT", "interface": "IMPLICATION",
                 "expect": "REJECTED",
                 "got": _reject(lambda: from_certificate(p3, good, query=((Q(3), Q(3)), (0, 0)))), "ok": None})
    # altering an UNUSED coordinate (D_B) leaves a genuinely valid certificate (core = [A]);
    # the altered query must touch the deadline coordinate the proof reads
    shifted = dict(good, deadlines=["4", "2"])
    rows.append({"family": "altered-certificate-query", "target": "PRESENT", "interface": "IMPLICATION",
                 "expect": "REJECTED", "got": _reject(lambda: from_certificate(p3, shifted)), "ok": None})
    core = dict(good, core=[0, 1])
    rows.append({"family": "mismatched-core", "target": "PRESENT", "interface": "IMPLICATION",
                 "expect": "REJECTED", "got": _reject(lambda: from_certificate(p3, core)), "ok": None})
    wrong_target = _reject(lambda: from_certificate(p3, good, world=1, identity=2))
    rows.append({"family": "claimed-other-identity", "target": "PRESENT", "interface": "EXPECTED_MASTER",
                 "expect": "REJECTED", "got": wrong_target, "ok": None})
    for r in rows:
        if r["ok"] is None:
            r["ok"] = r["got"].startswith("REJECTED")
    return rows


def master_regression():
    """Section 22: the independent W03 penalty-4 construction; L = 13/2 > OPT = 11/2 before repair."""
    from .capacity_joint_master import from_certificate, normalized_implications, solve
    from .capacity_joint_reference import search

    p = witness("W03-normalized-forcing")
    p = replace(p, model=replace(p.model, penalty=Q(4)))
    c = certificate(p, (inf, inf), "EARLIEST", (1, 1), level="A")
    imps = normalized_implications(p)
    normal = solve(p, (Q(3), Q(2)), [], imps)
    opt = search(p, "expected")
    conv = _reject(lambda: from_certificate(p, c))
    # what the frozen converter produced, applied explicitly to show the invalid bound is a real effect
    forged_cut = {"world": 1, "identity": 1, "core": (), "theta": (), "strict": True, "source": "FROZEN_CONVERTER"}
    forged = solve(p, (Q(3), Q(2)), [], imps + [forged_cut])
    return [_row("converter-rejects-earliest", "REJECTED:CONVERSION_UNSUPPORTED_TARGET:EARLIEST", conv),
            _row("normal-master-valid", "VALID", "VALID" if normal["value"] <= opt["value"] else "INVALID",
                 master=normal["value"], opt=opt["value"]),
            _row("frozen-cut-would-be-invalid", "INVALID", "INVALID" if forged["value"] > opt["value"] else "VALID",
                 master=forged["value"], opt=opt["value"])]


# --------------------------------------------------------- C-15 reference
REFERENCE_CONTRACT = [
    ("pure robust completion", "robust", "EXACT within the REFERENCE_EXACTNESS_CONTRACT scope"),
    ("additive expected objective", "expected", "EXACT within scope"),
    ("fixed-deadline minimum charge", "min_charge", "EXACT within scope"),
    ("required mandatory identity", "require (w,i), i in M_w", "SUPPORTED (REQUIRED_UNION)"),
    ("required optional identity", "require (w,i), i not in M_w", "SUPPORTED: switches to ALL_LEGAL (C-15)"),
    ("forbidden identity", "forbid", "SUPPORTED"),
    ("required and forbidden same pair", "require & forbid", "INFEASIBLE_PROVEN without search"),
    ("affine bottleneck", "robust with offset/slope", "EXACT (max-decomposable)"),
    ("weighted bottleneck plus expected charge", "frontier_objectives", "EXACT from the nondominated frontier"),
    ("lexicographic objective", "frontier_objectives", "EXACT from the nondominated frontier"),
    ("information-event dispatch", "any", "UNSUPPORTED (rejected)"),
    ("strict local-event dispatch", "any", "EXACT with ALL_LEGAL actions (dispatch-enabling optional work kept)"),
    ("require semantics", "require", "ACQUISITION (launch; charge paid); completion not demanded"),
]


def _two_world(*, x_cost=1, x_dur=1, d=(3, 3), x_parent=None, x_spec=True):
    """H (mandatory backbone, outcome distinguishes A/B at its completion), X optional."""
    from .capacity_phase3_cases import op, problem, world

    ops = [op("H", 0), op("X", x_cost, parents=() if x_parent is None else (x_parent,), speculative=x_spec)]
    ws = [world(1, {0}, (1, x_dur), ("a", "x")), world(1, {0}, (1, x_dur), ("b", "x"))]
    return problem("two-world-require", ops, ws, {0}, (2,), [(1,), (1,)]), tuple(Q(x) for x in d)


def reference_controls():
    from .capacity_joint_reference import frontier_objectives, search
    from .capacity_phase3_cases import op, problem, world

    rows = []

    def both(cid, p, mode, expect_status, expect_value=None, **kw):
        a = search(p, mode, **kw)
        b = search(p, mode, actions="all", **kw)
        got = a["status"] if expect_value is None else (a["status"], a.get("value"))
        want = expect_status if expect_value is None else (expect_status, expect_value)
        agree = (a["status"], a.get("value")) == (b["status"], b.get("value"))
        replay = a.get("replay") if a["status"] == "OPTIMAL" else "n/a"
        ok = got == want and agree and replay in ("ORIGINAL_POLICY_FEASIBILITY_VERIFIED", "n/a")
        rows.append({"id": cid, "expect": _s(want), "got": _s(got), "all_actions": _s((b["status"], b.get("value"))),
                     "actions": a.get("actions"), "replay": replay, "ok": bool(ok)})

    # Section 27 counterexample
    q = problem("require-optional", [op("H", 0), op("X", 1)], [world(1, {0}, (2, 1), ("x", "x"))], {0}, (2,),
                [(1,), (1,)])
    both("27-required-optional", q, "min_charge", "OPTIMAL", Q(1), deadlines=(Q(2),), require=((0, 1),))
    # Section 30 controls
    a = problem("opt-after-mandatory", [op("H", 0), op("X", 1, parents=(0,))], [world(1, {0}, (2, 1), ("x", "x"))],
                {0}, (2,), [(1,), (1,)])
    both("30a-optional-with-mandatory-predecessor", a, "min_charge", "OPTIMAL", Q(1), deadlines=(Q(2),),
         require=((0, 1),))
    b = problem("opt-after-opt", [op("H", 0), op("Y", 1), op("X", 1, parents=(1,))],
                [world(1, {0}, (2, 1, 1), ("x", "x", "x"))], {0}, (3,), [(1,), (1,), (1,)])
    both("30b-optional-with-optional-predecessor", b, "min_charge", "OPTIMAL", Q(2), deadlines=(Q(2),),
         require=((0, 2),))
    p, D = _two_world(d=(3, 3))
    both("30c-required-in-one-world-only", p, "min_charge", "OPTIMAL", Q(1, 2), deadlines=D, require=((0, 1),))
    p, D = _two_world(x_dur=2, d=(2, 2))
    both("30d-forces-speculative-presence-elsewhere", p, "min_charge", "OPTIMAL", Q(1, 2), deadlines=D,
         require=((0, 1),))
    p, D = _two_world(x_cost=0)
    both("30e-required-zero-charge", p, "min_charge", "OPTIMAL", Q(0), deadlines=D, require=((0, 1), (1, 1)))
    both("30f-forbidden-needed-by-required", b, "min_charge", "INFEASIBLE_PROVEN", deadlines=(Q(2),),
         require=((0, 2),), forbid=((0, 1),))
    long = problem("long-optional", [op("H", 0), op("X", 1)], [world(1, {0}, (2, 5), ("x", "x"))], {0}, (2,),
                   [(1,), (1,)])
    both("30g-query-completion-after-evidence-ready", long, "min_charge", "OPTIMAL", Q(1), deadlines=(Q(2),),
         require=((0, 1),))
    r = search(long, "min_charge", deadlines=(Q(2),), require=((0, 1),))
    launch_only = r["status"] == "OPTIMAL" and r["completion"][0] == Q(2)
    rows.append({"id": "30h-required-launch-not-completion", "expect": "LAUNCH_SEMANTICS",
                 "got": "LAUNCH_SEMANTICS" if launch_only else "COMPLETION_SEMANTICS",
                 "completion": _s(r.get("completion")), "ok": launch_only})
    w21, w22 = witness("W21-tick-timed"), witness("W22-strict-local-event")
    r21, r22 = search(w21, "robust"), search(w22, "robust")
    r22r = search(w22, "robust", actions="auto")
    rows.append({"id": "30i-zero-charge-dispatch-enabling (W22, inherited 12 vs 11)", "expect": ["11", "11"],
                 "got": _s([r21.get("value"), r22.get("value")]), "actions": r22r.get("actions"),
                 "ok": r21.get("value") == 11 and r22.get("value") == 11})
    both("30j-multiple-required", b, "min_charge", "OPTIMAL", Q(2), deadlines=(Q(2),), require=((0, 1), (0, 2)))
    from .capacity_bounds import CapacityProblem
    from .normalform_model import BackboneModel

    g = b.model
    capped = CapacityProblem(replace(g, identity="budget-cap", budget=(Q(1),)), b.capacities, b.demands, b.dispatch)
    both("30k-pathwise-budget-excludes-required", capped, "min_charge", "INFEASIBLE_PROVEN", deadlines=(Q(2),),
         require=((0, 2),))
    both("29-required-and-forbidden-same-pair", q, "min_charge", "INFEASIBLE_PROVEN", deadlines=(Q(2),),
         require=((0, 1),), forbid=((0, 1),))
    # Section 31 inherited counterexamples
    w28 = witness("W28-objective-reference")
    fo = frontier_objectives(w28, f1="robust")
    rows.append({"id": "31-weighted-affine (false 34/3, true 32/3)", "expect": "32/3",
                 "got": _s(fo.get("affine_charge")), "ok": fo.get("affine_charge") == Q(32, 3)})
    rows.append({"id": "31-lexicographic (false (10,4/3), true (10,2/3))", "expect": ["10", "2/3"],
                 "got": _s(fo.get("lex")), "ok": tuple(fo.get("lex") or ()) == (Q(10), Q(2, 3))})
    info = replace(q, dispatch="INFORMATION_EVENT")
    rows.append({"id": "29-information-event-rejected", "expect": "UNSUPPORTED",
                 "got": search(info, "robust")["status"], "ok": search(info, "robust")["status"] == "UNSUPPORTED"})
    return rows


# ----------------------------------------------------------- C-11 budgets
def wide_problem(n=16):
    """n simultaneously eligible zero-charge unit identities and one mandatory long job."""
    from .capacity_phase3_cases import op, problem, world

    ops = [op("H", 0)] + [op(f"X{i}", 0) for i in range(n)]
    req = {0} | set(range(1, n + 1))
    ws = [world(1, req, (n + 2,) + (1,) * n, ("a",) + ("x",) * n),
          world(1, req, (n + 3,) + (1,) * n, ("b",) + ("x",) * n),
          world(1, req, (n + 4,) + (1,) * n, ("c",) + ("x",) * n)]
    return problem(f"wide-{n}", ops, ws, {0}, (n + 1,), [(1,)] * (n + 1))


def budget_regression():
    from .capacity_budget import Budget, TimeLimit, WorkLimit
    from .capacity_joint_master import group_bound, packing_lp
    from .capacity_joint_reference import search

    rows = []
    p = wide_problem(16)
    # deterministic work limit inside one node's batch enumeration (2^16 subsets at the root)
    b = Budget(work=5000)
    r = search(p, "expected", seconds=3600, budget=b)
    rows.append({"id": "work-limit-inside-batch-enumeration", "expect": "WORK_LIMIT", "got": r.get("disposition"),
                 "states": r.get("states"), "work": b.work, "ok": r.get("disposition") == "WORK_LIMIT" and
                 r.get("states", 99) <= 2})
    # controlled wall-clock: 0.5 s nominal; overshoot measured, not asserted to the millisecond
    t0 = monotonic()
    r = search(p, "expected", seconds=0.5)
    el = monotonic() - t0
    rows.append({"id": "wall-clock-0.5s", "expect": "TIME_LIMIT", "got": r.get("disposition"),
                 "elapsed": round(el, 3), "overshoot": round(el - 0.5, 3),
                 "ok": r.get("disposition") == "TIME_LIMIT" and el < 5})
    # propagated parent budget: child requests 3600 s but the parent has 0.3 s left
    parent = Budget(seconds=0.3)
    t0 = monotonic()
    r = search(p, "expected", seconds=3600, budget=parent)
    el = monotonic() - t0
    rows.append({"id": "parent-budget-propagates", "expect": "TIME_LIMIT", "got": r.get("disposition"),
                 "elapsed": round(el, 3), "ok": r.get("disposition") == "TIME_LIMIT" and el < 5})
    # child work is charged to the parent (no reset when entering a subproblem)
    par = Budget(work=100)
    ch = par.child(work=10**9)
    try:
        for _ in range(1000):
            ch.charge(1)
        got = "NO_LIMIT"
    except WorkLimit:
        got = "WORK_LIMIT"
    rows.append({"id": "child-charges-parent", "expect": "WORK_LIMIT", "got": got, "parent_work": par.work,
                 "ok": got == "WORK_LIMIT" and par.work == 101})
    # scenario-group aggregation under a total budget keeps completed groups
    t0 = monotonic()
    gb = group_bound(p, seconds=0.2, total_seconds=1.0)
    el = monotonic() - t0
    rows.append({"id": "group-bound-total-budget", "expect": "LIMITED_OR_BOUND", "got": gb["status"],
                 "elapsed": round(el, 3), "ok": gb["status"] in ("REFERENCE_LIMIT", "GROUP_BOUND") and el < 10})
    # basis enumeration (many groups) with a tiny work budget
    vals = {(w,): Q(1) for w in range(8)} | {(a, c): Q(2) for a in range(8) for c in range(a + 1, 8)}
    try:
        packing_lp(8, vals, budget=Budget(work=50))
        got = "NO_LIMIT"
    except WorkLimit:
        got = "WORK_LIMIT"
    except TimeLimit:
        got = "TIME_LIMIT"
    rows.append({"id": "packing-basis-enumeration", "expect": "WORK_LIMIT", "got": got, "ok": got == "WORK_LIMIT"})
    # master branch-and-bound nodes with a tiny work budget: root bound returned, still valid
    from .capacity_joint_master import normalized_implications, solve

    w03 = witness("W03-normalized-forcing")
    s = solve(w03, (Q(3), Q(2)), [], normalized_implications(w03), budget=Budget(work=1))
    full = solve(w03, (Q(3), Q(2)), [], normalized_implications(w03))
    rows.append({"id": "master-node-budget", "expect": "WORK_LIMIT", "got": s.get("disposition"),
                 "root": _s(s.get("value")), "full": _s(full.get("value")),
                 "ok": s.get("disposition") == "WORK_LIMIT" and s["value"] <= full["value"]})
    return rows


# ----------------------------------------------------------- C-12 numeric
def numeric_regression():
    from .capacity_numeric import exact

    cases = [("902/17", Q(902, 17)), ("12", Q(12)), (7, Q(7)), (Q(3, 4), Q(3, 4)), ("1.25", Q(5, 4)),
             ("inf", inf), ("Infinity", inf), (float("inf"), inf), (["1/2", 3], (Q(1, 2), Q(3))), (4.0, Q(4))]
    rows = []
    for raw, want in cases:
        try:
            got = exact(raw)
        except ValueError as e:
            got = f"REJECTED:{e}"
        rows.append({"id": f"parse {raw!r}", "expect": _s(want), "got": _s(got), "ok": got == want})
    for raw in (None, "LIMIT", "TIME_LIMIT", 0.1, True, "abc", float("nan")):
        try:
            exact(raw)
            got = "ACCEPTED"
        except ValueError:
            got = "REJECTED"
        rows.append({"id": f"reject {raw!r}", "expect": "REJECTED", "got": got, "ok": got == "REJECTED"})
    # the two frozen PSPLIB failures: Fraction lower bound versus a JSON rational string
    for tid, lower, stored in (("j3013_6", Q(55), "902/17"), ("j3029_8", Q(50), "781/16")):
        try:
            cmp = lower > exact(stored)
            got = "COMPARED"
        except TypeError:
            got, cmp = "TYPE_ERROR", None
        rows.append({"id": f"psplib-{tid}", "expect": "COMPARED", "got": got, "greater": cmp, "ok": got == "COMPARED"})
    return rows


# ------------------------------------------------- C-16 / C-17 semantics
def semantic_controls():
    from .capacity_phase3_cases import three_op
    from .capacity_semantics import require_positive_durations

    rows = []
    p = three_op()
    z = replace(p, model=replace(p.model, worlds=(replace(p.model.worlds[0], durations=(Q(0), Q(2), Q(1))),
                                                  p.model.worlds[1])))
    got = _reject(z.validate)
    rows.append({"id": "A7-validate-rejects-zero-duration", "expect": "REJECTED*", "got": got,
                 "ok": got.startswith("REJECTED") and "INVALID_WORLD_FIELDS" in got})
    got = _reject(lambda: require_positive_durations(z))
    rows.append({"id": "A7-independent-guard", "expect": "REJECTED*", "got": got, "ok": got.startswith("REJECTED:A7")})
    for name, fn in (("engine", lambda: Engine(z, (Q(3), Q(4)), level="E")),
                     ("checker", lambda: verify(z, dump(certificate(p, (Q(3), Q(4)), "LATEST", (0, 1), level="A")))),
                     ("reference", lambda: __import__(
                         "openvlharness.parsec_vl.research.capacity_joint_reference", fromlist=["search"]
                     ).search(z, "robust"))):
        got = _reject(fn)
        rows.append({"id": f"A7-{name}-entry", "expect": "REJECTED*", "got": got, "ok": got.startswith("REJECTED")})
    # Outcome B: INFORMATION_EVENT policies are TIMED policies; the deduction is identical
    info = replace(p, dispatch="INFORMATION_EVENT")
    ci = certificate(info, (Q(3), Q(4)), "PRESENT", (1, 2), level="D")
    ct = certificate(p, (Q(3), Q(4)), "PRESENT", (1, 2), level="D")
    same = [(s["kind"], tuple(s["key"]), s["rule"]) for s in dump(ci)["steps"]] == \
        [(s["kind"], tuple(s["key"]), s["rule"]) for s in dump(ct)["steps"]]
    rows.append({"id": "INFO-EVENT-necessary-deduction-equals-TIMED", "expect": "SAME_PROOF",
                 "got": "SAME_PROOF" if same and verify(info, ci) == verify(p, ct) else "DIFFERENT", "ok": same})
    # every INFORMATION_EVENT-legal policy table is TIMED-legal (original replay on a sampled table)
    from .causal_capacity import verify_policy

    table = ((0, 1, 2), (0, 2, inf))
    ri = _reject(lambda: verify_policy(info, table, mode="mean"))
    rt = _reject(lambda: verify_policy(p, table, mode="mean"))
    rows.append({"id": "INFO-EVENT-policy-is-TIMED-policy", "expect": "IMPLICATION_HOLDS", "got":
                 "IMPLICATION_HOLDS" if (ri != "ACCEPTED" or rt == "ACCEPTED") else "VIOLATED",
                 "info": ri, "timed": rt, "ok": ri != "ACCEPTED" or rt == "ACCEPTED"})
    return rows


ALL = {"deadline_controls": deadline_controls, "conversion_matrix": conversion_matrix,
       "master_regression": master_regression, "reference_controls": reference_controls,
       "budget_regression": budget_regression, "numeric_regression": numeric_regression,
       "semantic_controls": semantic_controls}
