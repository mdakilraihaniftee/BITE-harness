"""Frozen Additional Phase 3 bound computation (hierarchy X7-X11, arms B0-B10).

Definitions (proofs: docs/icaps2027/capacity_phase3/EXPECTED_COUPLING_RELAXATION.md):

  master M(L, I)  exact branch-and-bound value of the joint deadline-charge
                  master (capacity_joint_master.solve) over Phase 1/2 floors,
                  Phase 2 subset-root and X5 closure conflicts, normalized
                  forcing implications, plus the cut family generated at
                  engine level L (A-E); every engine cut enters only after the
                  independent checker verified its certificate.
  X7   level-D cut loop, ACQUISITION IMPLICATIONS ONLY (conditioned necessary
       acquisitions; engine conflicts discarded)
  X8   level-D cut loop, implications + joint deadline-charge conflicts
  X9   level-E cut loop (iterated feedback, closure, shaving)
  X10  scenario-group packing bound (models with >= 3 worlds; exact
       restricted-support references; NOT_APPLICABLE for two worlds)
  X11  max(X6, X9, X10)          (each term is a valid lower bound)

Arms (task Section 128): B0 = X0, B1 = floor bound sum p_w f_w + lambda E[c(M)],
B2 = Phase 1 combined (X1), B3 = X6, B4 = deadline-only pair coupling (exact
restricted references, noncomparable for two worlds), B5 = level B, B6 = level
C, B7 = X7, B8 = X8, B9 = X10, B10 = X11, B11 = independent exact reference.
Every reported master value is the certified optimum of the master (or its
root bound on a node limit), hence a valid original lower bound.
"""

from math import inf
from time import perf_counter

from . import capacity_joint_master as jm

LEVELS = ("A", "B", "C", "D", "E")
METHOD = {
    "schema": "capacity-phase3-method-v1",
    "engine_rounds": 20,
    "cut_iterations": 25,
    "cut_seconds": 30,
    "master_node_limit": 2_000_000,
    "pair_reference_seconds": 10,
    "group_reference_seconds": 10,
    "group_max_worlds": 4,
    "material_reduction": "1/2",
}


def supported(problem):
    g = problem.model
    if g.public_releases:
        return False, "UNSUPPORTED_PUBLIC_RELEASES"
    if any(len({w.releases[i] for w in g.worlds}) > 1 for i in g.backbone):
        return False, "UNSUPPORTED_WORLD_DEPENDENT_BACKBONE_RELEASE"
    return True, None


def oracle(level, floors, *, conflicts=True):
    def run(problem, sol):
        c, i, info = jm.engine_cuts(problem, sol, level=level, floors=floors)
        return (c if conflicts else []), i, info

    return run


def master_inputs(problem, prep, phase1, hier):
    from .capacity_expected import floors_of

    m = len(problem.model.worlds)
    floors = floors_of(prep, phase1.get("floors"))
    conf = jm.phase2_conflicts(hier, m) + jm.x5_conflicts(hier)
    imps = jm.normalized_implications(problem)
    return floors, conf, imps


def expected_bounds(problem, *, prep, phase1, hier, objective="expected", method=METHOD,
                    pair=True, groups=True, levels=LEVELS):
    """All Phase 3 expected (or robust) arms for one model. Returns a flat dict."""
    ok, why = supported(problem)
    out = {"phase3_supported": ok}
    if not ok:
        return out | {"phase3_reason": why}
    g = problem.model
    m = len(g.worlds)
    lam = g.penalty if objective == "expected" else 0
    mass = g.mass()
    floors, conf, imps = master_inputs(problem, prep, phase1, hier)
    base_charge = sum(mass[w] * g.charge(g.worlds[w].required)[0] for w in range(m)) if lam else 0
    out["B1"] = (max(floors) if objective == "robust" else sum(p * f for p, f in zip(mass, floors))) \
        + lam * base_charge
    began = perf_counter()
    m0 = jm.solve(problem, floors, conf, imps, objective=objective, node_limit=method["master_node_limit"])
    out["M0"], out["M0_status"] = m0.get("value"), m0["status"]
    out["M0_seconds"] = perf_counter() - began
    log0 = dict(jm.CERT_LOG)
    kw = dict(objective=objective, max_iter=method["cut_iterations"], seconds=method["cut_seconds"],
              node_limit=method["master_node_limit"])
    if method.get("cut_hard_seconds") is not None:  # Phase 4 (C-11): cooperative bound on each loop
        kw["hard_seconds"] = method["cut_hard_seconds"]

    def loop(name, orc):
        t = perf_counter()
        r = jm.cut_loop(problem, floors, conf, imps, oracle=orc, **kw)
        out[name] = r["value"]
        out[name + "_status"] = r["status"]
        out[name + "_attained"] = r["attained"]
        out[name + "_iterations"] = r["iterations"]
        out[name + "_seconds"] = perf_counter() - t
        new_c = [c for c in r["conflicts"] if c["source"].startswith("ENGINE")]
        new_i = [i for i in r["implications"] if i["source"].startswith("ENGINE")]
        out[name + "_engine_conflicts"] = len(new_c)
        out[name + "_engine_implications"] = len(new_i)
        out[name + "_core_sizes"] = sorted(len(c["core"]) for c in new_c + new_i)
        out[name + "_rules"] = sorted({x for c in new_c + new_i for x in c.get("rules", ())})
        out[name + "_point"] = r["point"]
        return r

    results = {}
    for lv in levels:
        results[lv] = loop(f"L{lv}", oracle(lv, floors))
    out["X7"] = loop("X7", oracle("D", floors, conflicts=False))["value"]
    out["X8"] = out.get("LD")
    out["X9"] = out.get("LE")
    if groups and m >= 3 and m <= method["group_max_worlds"]:
        t = perf_counter()
        try:
            gb = jm.group_bound(problem, objective=objective, seconds=method["group_reference_seconds"],
                                total_seconds=method.get("group_total_seconds"))
        except Exception as e:  # noqa: BLE001 - Phase 4: an optional comparator never discards the row
            gb = {"status": "ERROR", "error": f"{type(e).__name__}: {e}"}
        out["X10"], out["X10_status"] = gb.get("value"), gb["status"]
        if gb.get("disposition"):
            out["X10_disposition"] = gb["disposition"]
        if gb.get("group_log") is not None:
            out["X10_group_dispositions"] = sorted({str(x["disposition"] or x["status"]) for x in gb["group_log"]})
        out["X10_seconds"] = perf_counter() - t
    else:
        out["X10"], out["X10_status"] = None, ("NOT_APPLICABLE_TWO_WORLDS" if m < 3 else "NOT_RUN_WORLD_LIMIT")
    if pair:
        t = perf_counter()
        r = jm.cut_loop(problem, floors, conf, imps,
                        oracle=lambda pr, sol: (jm.reference_pair_cuts(pr, sol, seconds=method["pair_reference_seconds"])[0], [], {}),
                        **kw)
        out["B4"], out["B4_status"] = r["value"], r["status"]
        out["B4_seconds"] = perf_counter() - t
        out["B4_full_problem"] = m <= 2  # restricted pair = whole instance: noncomparable
    x6 = hier.get("X6") if objective == "expected" else hier.get("robust_root")
    terms = [x for x in (x6, out.get("X9"), out.get("X10")) if x is not None]
    out["X11"] = max(terms) if terms else None
    out["component_status"] = component_status(out, x6)
    out["certificates_verified"] = jm.CERT_LOG["verified"] - log0["verified"]
    out["certificates_rejected"] = jm.CERT_LOG["rejected"] - log0["rejected"]
    out["engine_cuts_by_level"] = {lv: (out.get(f"L{lv}_engine_conflicts"), out.get(f"L{lv}_engine_implications"))
                                   for lv in levels}
    return out


def component_status(out, x6):
    """Phase 4 structured statuses (capacity_budget.STATUSES) per arm.

    A cut-loop iterate's value is a valid lower bound whatever its loop status
    (every iterate is); a group bound is valid only when formed (GROUP_BOUND).
    """
    st = {"X6": "VALID_LOWER_BOUND" if x6 is not None else "UNSUPPORTED"}
    for name in ("M0", "LA", "LB", "LC", "LD", "LE", "X7", "B4"):
        v, s = out.get(name), out.get(name + "_status")
        if s is None and name == "X7":
            s = out.get("X7_status")
        if v is None:
            st[name] = "UNSUPPORTED" if s is None else ("TIME_LIMIT" if "TIME" in str(s) else "ERROR")
        else:
            st[name] = "VALID_LOWER_BOUND"
    x10s = out.get("X10_status")
    if x10s == "GROUP_BOUND":
        st["X10"] = "VALID_LOWER_BOUND"
    elif x10s in ("NOT_APPLICABLE_TWO_WORLDS", "NOT_RUN_WORLD_LIMIT", None):
        st["X10"] = "UNSUPPORTED"
    elif x10s == "ERROR":
        st["X10"] = "ERROR"
    else:
        st["X10"] = out.get("X10_disposition") or "TIME_LIMIT"
    limited = any(v in ("TIME_LIMIT", "WORK_LIMIT", "ERROR") for v in st.values())
    st["row"] = "PARTIAL_COMPONENTS" if limited else "VALID_LOWER_BOUND"
    return st


def mechanism(problem, D, *, floors=None):
    """Mechanism metrics (Section 133) of every engine level at one deadline vector."""
    from .capacity_conditioned import Engine

    g = problem.model
    m = len(g.worlds)
    base = Engine(problem, D, level="A", floors=floors).run()
    bs = base.summary()
    out = {}
    for lv in LEVELS:
        e = Engine(problem, D, level=lv, floors=floors).run()
        s = e.summary()
        extra = sum(len(s["present"][w] - bs["present"][w]) for w in range(m)) if s["status"] != "INFEASIBLE" else None
        stronger_e = sum(1 for k, v in s["earliest"].items() if v > bs["earliest"][k])
        stronger_sep = 0
        gain = 0
        for k, (v, _) in s["sep"].items():
            b = bs["sep0"].get(k, (None, None))[0]
            if b is not None and v != inf and v > b:
                stronger_sep += 1
                gain = max(gain, v - b)
        out[lv] = {"status": s["status"], "rule": s["infeasible_rule"], "orders": s["orders"],
                   "rounds": s["rounds"], "facts": s["facts"], "extra_acquisitions": extra,
                   "stronger_earliest": stronger_e, "stronger_separation_pairs": stronger_sep,
                   "max_separation_gain": gain,
                   "extra_charge": None if extra is None else
                   sum(mass * (g.charge(s["present"][w])[0] - g.charge(bs["present"][w])[0])
                       for w, mass in enumerate(g.mass()))}
    return out
