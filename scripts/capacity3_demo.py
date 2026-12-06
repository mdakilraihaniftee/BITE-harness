"""Advisor demonstration for Additional Phase 3 (task section 224).

    python scripts/parsec.py research capacity phase3 demo --out RUN

Demonstrations 1-6 and 9 are computed live from the frozen witness generators
and the independent checkers.  Demonstrations 7, 8 and 10 read the run
directory's stored records (checked by the Phase 3 audit) and recompute the
selected rows' witnesses where possible.  Negative findings are shown as they
are; nothing is staged.  Writes RUN/demo/advisor_demo.json and
RUN/demo/advisor_demo.md and prints the markdown.
"""

import json
import sys
from dataclasses import replace
from fractions import Fraction as Q
from math import inf
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))


def s(x):
    if isinstance(x, Q):
        return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    if isinstance(x, float) and x == inf:
        return "inf"
    if isinstance(x, (frozenset, set)):
        return sorted(s(v) for v in x)
    if isinstance(x, (list, tuple)):
        return [s(v) for v in x]
    if isinstance(x, dict):
        return {str(k): s(v) for k, v in x.items()}
    return x


def F(x):
    return None if x is None else Q(str(x))


def rows_of(run, stage):
    path = Path(run) / stage / "results.json"
    return json.loads(path.read_text())["rows"] if path.exists() else []


def demo(out):
    from openvlharness.parsec_vl.research.capacity_bounds import lower_bounds, read_problem
    from openvlharness.parsec_vl.research.capacity_cases import shared_witness
    from openvlharness.parsec_vl.research.capacity_certificate import relaxation
    from openvlharness.parsec_vl.research.capacity_conditioned import Engine, implications
    from openvlharness.parsec_vl.research.capacity_conditioned_check import verify as check_conditioned
    from openvlharness.parsec_vl.research.capacity_flexible import optimum
    from openvlharness.parsec_vl.research.capacity_joint_reference import search
    from openvlharness.parsec_vl.research.capacity_objective import validate
    from openvlharness.parsec_vl.research.capacity_parametric import solve
    from openvlharness.parsec_vl.research.capacity_phase3_cases import three_op, witnesses
    from openvlharness.parsec_vl.research.capacity_phase3_method import mechanism
    from openvlharness.parsec_vl.research.capacity_scalar_certificate import issue, verify as check_scalar
    from openvlharness.parsec_vl.research.capacity_windows import prepare, residual_latest, windows
    from openvlharness.parsec_vl.research.progressive_study import read

    out = Path(out)
    steps = []

    def step(n, title, result, source, note=None):
        steps.append({"step": n, "title": title, "result": s(result), "source": source, "note": note})

    # ---------------------------------------------------------------- 1
    w01 = three_op()
    prep = prepare(w01)
    D = (Q(4), Q(4))
    win = windows(prep, D, "W0")
    spend = [x[0] for x in win["spend"]]
    need = max(spend)
    budgeted = lambda b: replace(w01, model=replace(w01.model, budget=(b,)))
    at_need = windows(prepare(budgeted(need)), D, "W0")["status"]
    below = windows(prepare(budgeted(need - 1)), D, "W0")["status"]
    lb = lower_bounds(w01, mode="expected", cp_seconds=0)
    step(1, "Original exact theory (capacity-free normal form) on the three-operation model", {
        "deadlines_D": D,
        "greatest_residual_deadline_table": residual_latest(prep, D),
        "least_paid_identities_per_world": [sorted(x) for x in win["paid"]],
        "least_charge_per_world": spend,
        "minimum_sufficient_per_world_budget": need,
        "status_at_budget": at_need, "status_one_below": below,
        "exact_normalized_objective_X0": lb["normal"]},
        "live: capacity_windows.windows / residual_latest; capacity_bounds.lower_bounds",
        "The normalized (capacity-free) quantities are exact for the normalized problem; they are not "
        "claims about the shared-capacity original.")

    # ---------------------------------------------------------------- 2
    sw = shared_witness()
    p1 = relaxation(sw, {"objective": "robust"}, cp_seconds=0)
    ref = optimum(sw, {"objective": "robust"})
    step(2, "Information creates resource contention (Phase 1 shared-pool witness)", {
        "previous_lower_bound_capacity_free": lower_bounds(sw, mode="robust", cp_seconds=0).get("normal"),
        "information_capacity_lower_bound": p1.get("value"),
        "original_optimum": ref.get("value"), "reference_status": ref["status"]}, "live",
        "Nonanticipativity forces work that must be launched before the worlds are distinguished; that "
        "compulsory work occupies the shared pool in every world, so capacity binds earlier than the "
        "clairvoyant bound suggests.")

    # ---------------------------------------------------------------- 3
    para = read(Path(__file__).resolve().parents[1] /
                "outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3/populations/parametric.json")
    row = next((r for r in para if r["id"] == "param-063"), None)
    if row is not None:
        prob = read_problem(row["problem"])
        q = {k: tuple(Q(i) for i in v) if k in ("offset", "slope") else v for k, v in row["query"].items()}
        o = validate(q, prob.model)
        pp = prepare(prob)
        roots = {lv: solve(pp, o, lv).get("scalar") for lv in ("W0", "W1", "W2", "W3")}
        sol = solve(pp, o, "W3")
        cert = issue(pp, sol, o, "W3")
        genuine = check_scalar(prob, q, cert, "W3")
        forged = cert | {"scalar": Q(13, 3), "value": Q(13, 3),
                         "coverage": cert["coverage"][:-1] + [{"kind": "INFEASIBLE_WINDOW", "from": Q(4),
                                                               "until": Q(13, 3)}]}
        try:
            check_scalar(prob, q, forged, "W3")
            forged_outcome = "ACCEPTED (defect)"
        except (ValueError, KeyError, TypeError, AssertionError, IndexError) as e:
            forged_outcome = f"REJECTED: {type(e).__name__}: {str(e)[:160]}"
        step(3, "Exact parametric relaxation (param-063)", {
            "roots_by_window_level": roots, "true_relaxation_root_W3": roots["W3"],
            "coverage_kinds": [c.get("kind") for c in cert["coverage"]],
            "genuine_certificate": "ACCEPTED" if genuine else genuine,
            "forged_root_13/3": forged_outcome}, "live",
            "The W0 root uses acquisition thresholds only; the exact W3 root needs the energetic crossings, "
            "so thresholds alone are incomplete. The repaired checker (C-9) re-checks the stated "
            "infeasibility reason at each coverage item's left end.")
    else:
        step(3, "param-063 unavailable", {"status": "UNAVAILABLE"}, "live")

    # ---------------------------------------------------------------- 4
    Dt = (Q(3), Q(4))
    eA = Engine(w01, Dt, level="A").run().summary()
    eE = Engine(w01, Dt, level="E").run().summary()
    sep0 = eA["sep0"].get((0, 1), eA["sep0"].get("0,1"))
    sepE = eE["sep"].get((0, 1), eE["sep"].get("0,1"))
    step(4, "Resource contention delays information (three-operation witness, D = (3, 4))", {
        "normalized_earliest_separation_A_B": sep0,
        "conditioned_physical_separation_A_B": sepE,
        "orders_derived": eE["orders"],
        "present_identities_level_A": [sorted(x) for x in eA["present"]],
        "present_identities_level_E": [sorted(x) for x in eE["present"]],
        "mechanism": mechanism(w01, Dt)["E"]}, "live: capacity_conditioned.Engine",
        "Under T_A <= 3 the observing operation H cannot overlap the exclusive common job J (demand 2 = "
        "capacity), so H completes later than its normalized date; B is distinguished only after K must "
        "already have started for A, so K becomes compulsory in B.")

    # ---------------------------------------------------------------- 5
    got = implications(w01, (Q(3), Q(4)), level="E", certify=True)
    hit = [i for i in got["implications"] if (i["world"], i["identity"]) == (1, 2)]
    verdict = check_conditioned(w01, hit[0]["certificate"]) if hit else None
    none4 = implications(w01, (Q(4), Q(4)), level="E")
    h4 = [i for i in none4["implications"] if (i["world"], i["identity"]) == (1, 2)]
    stored = {r["id"]: r for r in rows_of(out, "witness")}
    w01row = stored.get("W01-three-operation", {})
    step(5, "Joint completion-charge conflict:  T_A >= 4  or  K in P_B", {
        "implication_at_D=(3,4)": None if not hit else {
            "world": "B", "identity": "K", "valid_for_T_A_below": Q(3) + hit[0]["shift"],
            "closed": hit[0].get("closed"), "rules": hit[0].get("rules")},
        "independent_certificate_check": verdict,
        "implication_at_D=(4,4)": "NONE (as required)" if not h4 else h4,
        "effect_X6_to_X11": {"X6": w01row.get("X6"), "LD": w01row.get("LD"), "LE": w01row.get("LE"),
                             "X11": w01row.get("X11")}},
        "live + witness/results.json",
        "The conflict adds charge(K) * mass(B) = 2/3 to every policy that finishes A before 4; together with "
        "the completion penalty this lifts the expected lower bound from 6 to 19/3.")

    # ---------------------------------------------------------------- 6
    r = search(w01, "expected", seconds=60)
    step(6, "Original optimum versus relaxation (three-operation witness)", {
        "previous_X6": w01row.get("X6"), "original_optimum": r.get("value"), "replay": r.get("replay"),
        "phase3_bound_X11": w01row.get("X11"), "closes_gap": F(w01row.get("X11")) == F(r.get("value"))
        if w01row else None}, "live reference + witness/results.json")

    # ---------------------------------------------------------------- 7
    pool = []
    for stage in ("tiny", "interaction", "broad", "development"):
        for x in rows_of(out, stage):
            if x.get("status") == "ERROR" or x.get("X11") is None:
                continue
            base = [F(x.get(k)) for k in ("X6", "B4", "LB") if x.get(k) is not None]
            if not base:
                continue
            gain = F(x["X11"]) - max(base)
            if gain > 0 and not x.get("violations"):
                pool.append((gain, stage, x))
    if pool:
        gain, stage, x = max(pool, key=lambda t: (t[0], t[1]))
        step(7, "Strongest independently verified empirical gain over ordinary baselines", {
            "stage": stage, "id": x["id"], "gain_over_max(X6,B4,LB)": gain,
            **{k: x.get(k) for k in ("X6", "B4", "LB", "LD", "LE", "X10", "X11", "expected_optimum",
                                     "gap_class", "first_improving_arm", "LE_rules", "certificates_verified",
                                     "cuts_validated", "cut_validation_invalid")}},
            f"{stage}/results.json",
            "Responsible deduction = rules in the verified certificates of the first improving arm.")
    else:
        step(7, "Strongest empirical gain", {"status": "NO_IMPROVING_SAMPLED_ROW"}, "run records")

    # ---------------------------------------------------------------- 8
    neg = {}
    for wid in ("W02-delay-no-acquisition", "W22-strict-local-event", "W24-pair-insufficient", "W25-packing"):
        x = stored.get(wid)
        if x:
            neg[wid] = {"description": x.get("description"), "checks_passed": x.get("checks_passed"),
                        "checks_total": x.get("checks_total"),
                        **{k: x.get(k) for k in ("X6", "B4", "LE", "X10", "X11", "expected_optimum", "gap_class")}}
    w02 = next(w for w in witnesses() if w["id"] == "W02-delay-no-acquisition")
    neg["W02_live_mechanism_at_(4,5)"] = {lv: {k: v for k, v in m.items() if k in ("orders", "stronger_earliest",
                                                                                   "extra_acquisitions")}
                                          for lv, m in mechanism(w02["problem"], (Q(4), Q(5))).items()}
    step(8, "Important negative boundaries", neg, "witness/results.json + live",
         "Observation delay need not force acquisitions (W02); deadline-only pair cuts miss three-world "
         "interactions (W24); nonpreemptive packing remains partly unresolved (W25); strict local-event "
         "dispatch creates an extra gap the TIMED relaxation cannot see (W22).")

    # ---------------------------------------------------------------- 9
    rep = r.get("replay")
    step(9, "Final certified physical interval (three-operation witness)", {
        "L_verified": w01row.get("X11"), "U_replayed": r.get("value"), "replay": rep,
        "lower_evidence": f"{w01row.get('certificates_verified')} conditioned certificates verified by the "
                          f"independent checker; master optimum over verified cuts",
        "upper_evidence": "original causal policy from the exact reference, replayed by the original-semantics "
                          "feasibility checker"}, "live + witness/results.json")

    # ---------------------------------------------------------------- 10
    nf = Path(out) / "NUMBERS_FREEZE.json"
    numbers = json.loads(nf.read_text()) if nf.exists() else {}
    step(10, "Final scientific conclusion", {"numbers": numbers.get("headline", numbers.get("summary", {})),
                                             "see": "FINAL_STOP_DECISION.md and the Phase 3 report"},
         "NUMBERS_FREEZE.json")

    (out / "demo").mkdir(parents=True, exist_ok=True)
    (out / "demo/advisor_demo.json").write_text(json.dumps(steps, indent=1, default=str) + "\n")
    lines = ["# Additional Phase 3 advisor demonstration", ""]
    for st in steps:
        lines += [f"## {st['step']}. {st['title']}", f"source: `{st['source']}`", ""]
        if st.get("note"):
            lines += [st["note"], ""]
        lines += ["```json", json.dumps(st["result"], indent=1, default=str), "```", ""]
    text = "\n".join(lines)
    (out / "demo/advisor_demo.md").write_text(text)
    print(text)
    return steps


if __name__ == "__main__":
    demo(sys.argv[1])
