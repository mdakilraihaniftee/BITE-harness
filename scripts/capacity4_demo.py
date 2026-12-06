"""Phase 4 advisor demonstration (Section 157): ten demonstrations from live computation
and the Phase 4 run records.  Steps 1-5 and 9 reuse the validated Phase 3 demonstration
code (scripts/capacity3_demo.py) on the CURRENT (Phase 4) source; steps 6-8 and 10 are new.

Usage: python scripts/capacity4_demo.py RUN
Writes RUN/demo/advisor_demo_phase4.{json,md}.
"""

import json
import sys
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


def s(x):
    if isinstance(x, Q):
        return str(x)
    if isinstance(x, (list, tuple)):
        return [s(v) for v in x]
    if isinstance(x, dict):
        return {str(k): s(v) for k, v in x.items()}
    return x


def main(run):
    import capacity3_demo as D3

    from openvlharness.parsec_vl.research import capacity_phase4_checks as C
    from openvlharness.parsec_vl.research.capacity_joint_reference import search
    from openvlharness.parsec_vl.research.capacity_phase3_cases import three_op

    run = Path(run)
    old = {st["step"]: st for st in D3.demo(run)}  # validated Phase 3 steps, recomputed on the Phase 4 source
    N = json.loads((run / "FINAL_NUMBERS_FREEZE.json").read_text())
    steps = []

    def step(n, title, result, source, note=None):
        steps.append({"step": n, "title": title, "result": s(result), "source": source, "note": note})

    step(1, "Exact acquisition structure (capacity-free): greatest starts, least paid identities, minimum budgets",
         old[1]["result"], old[1]["source"], "Exact for the normalized (ample-capacity) problem only.")
    step(2, "Information induces physical resource constraints (shared-pool witness: 2 -> 4)", old[2]["result"],
         old[2]["source"])
    step(3, "Exact parametric relaxation: param-063 = 88/21; forged 13/3 rejected", old[3]["result"], old[3]["source"],
         "Acquisition-removal thresholds alone miss the energetic crossings (W0 root < W3 root).")
    step(4, "Resource contention delays information (W01, D = (3,4)): separation 1 -> 3", old[4]["result"],
         old[4]["source"])
    step(5, "Resource-induced additional acquisition: T_A < 4 => K in P_B", old[5]["result"], old[5]["source"])
    lam = [r for r in json.loads((run / "lambda/results.json").read_text())["rows"]]
    frontier = []
    for r in lam:
        L = Q(r["lambda"])
        closed = min(Q(11, 3) + 3 * L, 4 + Q(7, 3) * L)
        frontier.append({"lambda": str(L), "reference_optimum": r.get("expected_optimum"), "closed_form": str(closed),
                         "agrees": Q(str(r.get("expected_optimum"))) == closed})
    step(6, "Joint completion-charge frontier OPT(lambda) = min{11/3 + 3 lambda, 4 + 7/3 lambda}", {
        "rows": frontier, "transition": "lambda = 1/2 (11/3 + 3/2 = 4 + 7/6 = 31/6)",
        "all_agree": all(x["agrees"] for x in frontier)}, "lambda/results.json (exact reference)")
    agg = N["aggregate"]
    step(7, "Verified empirical evidence: X7 / X9 / X11 on 318 confirmatory records", {
        "all": agg["all"], "sampled": agg["sampled"], "structured": agg["structured"],
        "baselines": agg["baselines"],
        "reading": "X7 (normalized implications only) vs X9 = LE (capacity-conditioned cuts) isolates the structural "
                   "mechanism; X11 adds generic scenario grouping (X10)."}, "FINAL_NUMBERS_FREEZE.json")
    p, _, forged = C.forged_w03()
    from openvlharness.parsec_vl.research.capacity_conditioned_check import verify

    reg = {r["id"]: r for r in C.master_regression()}
    q = C.reference_controls()
    step(8, "Final correctness guarantees (live)", {
        "false_DEADLINE_certificate": C._reject(lambda: verify(p, forged)),
        "false_certificate_to_cut_conversion": reg["converter-rejects-earliest"]["got"],
        "master_after_repair_vs_OPT": [reg["normal-master-valid"]["master"], reg["normal-master-valid"]["opt"]],
        "frozen_cut_would_give": reg["frozen-cut-would-be-invalid"]["master"],
        "required_optional_reference": next(r for r in q if r["id"] == "27-required-optional"),
        "local_event_and_affine": [r for r in q if r["id"].startswith(("30i", "31"))]}, "live (capacity_phase4_checks)")
    step(9, "Scientific limitations", {"negative_boundaries": old[8]["result"],
                                      "W25_packing": "nonpreemptive packing obstruction not captured by acquisition "
                                                     "reasoning (gap remains)",
                                      "psplib_over_phase2": N["psplib_summary"]["improves_phase2"],
                                      "statement": "structural necessary bounds, not general finite-capacity exact "
                                                   "optimization"}, old[8]["source"] + " + FINAL_NUMBERS_FREEZE.json")
    w01 = search(three_op(), "expected")
    step(10, "Publication conclusion", {
        "contributions": ["C1 exact capacity-free acquisition structure (NF, T1, LA, MB)",
                          "C2 transfer to physical resources (necessary direction)",
                          "C3 capacity-conditioned separation and cross-world purchase forcing; certified master"],
        "W01_original_optimum": w01.get("value"),
        "closest_prior_art": ["Colvin & Maravelias (resource-constrained testing, endogenous uncertainty; abstract only)",
                              "Goel & Grossmann conditional nonanticipativity", "CSTN dynamic-consistency theory"],
        "human_review": "HUMAN_REVIEW_PENDING"}, "live + THEOREM_LEVEL_DIFFERENTIATION.md")
    (run / "demo").mkdir(exist_ok=True)
    (run / "demo/advisor_demo_phase4.json").write_text(json.dumps(steps, indent=1, default=str) + "\n")
    lines = ["# Phase 4 advisor demonstration (live, Phase 4 source)", ""]
    for st in steps:
        lines += [f"## {st['step']}. {st['title']}", f"source: `{st['source']}`", ""]
        if st.get("note"):
            lines += [st["note"], ""]
        lines += ["```json", json.dumps(st["result"], indent=1, default=str)[:4000], "```", ""]
    (run / "demo/advisor_demo_phase4.md").write_text("\n".join(lines))
    print("demo written", len(steps), "steps")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
