"""Advisor demonstration for Additional Phase 2 (task section 171).

    python scripts/parsec.py research capacity phase2 demo --out RUN

Computes items 2-7, 9 and 12 live from the frozen generators. Items 8, 10 and
11 are read from the run directory's stored records, which Audits A-H checked.
Writes RUN/demo/advisor_demo.json and RUN/demo/advisor_demo.md, and prints the
markdown.  Failed or negative findings are shown as they are.
"""

import json
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))


def s(x):
    if isinstance(x, Q):
        return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    if isinstance(x, (list, tuple)):
        return [s(v) for v in x]
    if isinstance(x, dict):
        return {k: s(v) for k, v in x.items()}
    return x


def read(path):
    return json.loads(Path(path).read_text())


def demo(out):
    from openvlharness.parsec_vl.research.capacity_bounds import lower_bounds, read_problem
    from openvlharness.parsec_vl.research.capacity_cases import shared_witness
    from openvlharness.parsec_vl.research.capacity_certificate import relaxation
    from openvlharness.parsec_vl.research.capacity_energy import (
        FIVE_JOB, FIVE_JOB_CAPACITY, certificate, check_overload, endpoint_pairs, reference_maximum, separate)
    from openvlharness.parsec_vl.research.capacity_flexible import optimum
    from openvlharness.parsec_vl.research.capacity_objective import validate
    from openvlharness.parsec_vl.research.capacity_parametric import previous_candidates, solve
    from openvlharness.parsec_vl.research.capacity_phase2_cases import PROTOCOL, parametric_cases
    from openvlharness.parsec_vl.research.capacity_scalar_certificate import issue, verify
    from openvlharness.parsec_vl.research.capacity_windows import prepare
    from openvlharness.parsec_vl.research.causal_capacity import dispatch_policy, verify_policy

    out = Path(out)
    steps = []

    def step(n, title, result, source):
        steps.append({"step": n, "title": title, "result": s(result), "source": source})

    step(1, "Observe early, commit late (existing theory)", {
        "statement": ("Some optimal policy runs the mandatory backbone at its earliest dates and launches each "
                      "residual identity no later than the greatest deadline table q_wo(D) = min{D_v - l_v(o) : "
                      "D_v - l_v(o) < delta(w,v)}; Phase 1 proved the start transfer under shared capacity."),
    }, "docs/icaps2027/capacity_phase1/THEORY.md")

    # 2. shared-pool witness: lower 2 in the capacity-free normal form, optimum 4
    sw = shared_witness()
    lb = lower_bounds(sw, mode="robust", cp_seconds=0)
    p1 = relaxation(sw, {"objective": "robust"}, cp_seconds=0)
    root = solve(prepare(sw), validate({"objective": "robust"}, sw.model), "W3")
    ref = optimum(sw, {"objective": "robust"})
    step(2, "Shared-pool witness", {
        "capacity_free_normal_form": lb.get("normal"), "clairvoyant_capacity_floor": lb.get("perfect_capacity"),
        "phase1_information_capacity_relaxation": p1.get("value"),
        "phase2_W3_root": root.get("scalar"), "reference_D_optimum": ref.get("value"),
        "reference_status": ref["status"]}, "live")

    # 3-4. five-job interval
    jobs, c = FIVE_JOB, FIVE_JOB_CAPACITY
    horizon = max(q + p for _, e, q, p, _ in jobs)
    sep = separate(jobs, c)
    cert = certificate(jobs, c, sep["interval"], resource=0, world=0, context={})
    check_overload(cert, jobs, c)
    step(3, "Five-job interval missed by endpoint-only search", {
        "jobs (key,e,q,p,d)": [list(j) for j in jobs], "capacity": c,
        "phase1_endpoint_maximum": endpoint_pairs(jobs, c, horizon)["maximum"]}, "live")
    step(4, "Complete separator detects it", {
        "maximum_overload": sep["maximum"], "interval": sep["interval"],
        "arrangement_reference": reference_maximum(jobs, c)["maximum"],
        "independent_certificate_check": "ACCEPTED",
        "note": "the task's interval [15/2,12) has excess exactly 0; the strict witness is [8,12)"}, "live")

    # 5-7. parametric case param-063 (rational zero crossing)
    rows = {r["id"]: r for r in parametric_cases(PROTOCOL["seed"], PROTOCOL["parametric_cases"])}
    row = rows.get("param-063")
    if row is not None:
        p = read_problem(row["problem"])
        prep = prepare(p)
        o = validate(row["query"], p.model)
        roots = {lv: solve(prep, o, lv) for lv in ("W0", "W1", "W2", "W3")}
        step(5, "Mandatory-only vs coarse vs full transferred windows (param-063)",
             {lv: r.get("scalar") for lv, r in roots.items()}, "live")
        sc = issue(prep, roots["W3"], o, "W3")
        step(6, "Scalar energetic crossing", {
            "root": roots["W3"].get("scalar"),
            "coverage_kinds": [i.get("kind") for i in sc["coverage"]],
            "query": row["query"]}, "live")
        step(7, "Exact parametric relaxation certificate", {
            "verification": verify(p, row["query"], sc, "W3"),
            "level_bound": "re-verification at W0 is rejected (Audit H)"}, "live")
        prev = previous_candidates(prep, o.offset, o.slope, "W3")
        step(11, "Negative boundary: smaller candidate sets miss this root", {
            "exact_root": roots["W3"].get("scalar"), "previous_candidate_sets": prev}, "live")
    else:
        step(5, "param-063 not regenerated", {"status": "UNAVAILABLE"}, "live")

    run = out
    fresh = read(run / "fresh/results.json")["rows"] if (run / "fresh/results.json").exists() else []
    ex = [r for r in fresh if r.get("X3") is not None and r.get("X2") is not None
          and Q(str(r["X3"])) > Q(str(r["X2"])) and r.get("origin") == "sampled"]
    if ex:
        r = max(ex, key=lambda r: Q(str(r["X6"])) - Q(str(r["X1"])))
        step(8, "Stronger expected-objective conflict (stored, fresh held-out)", {
            "id": r["id"], **{k: r.get(k) for k in ("X0", "X1", "X2", "X3", "X3_core", "X4", "X5", "X5_status",
                                                     "X6", "expected_upper")}}, "fresh/results.json")

    pol = dispatch_policy(sw, order="critical")
    rep = verify_policy(sw, pol["starts"], mode="robust")
    step(9, "Independently verified original shared-capacity policy", {
        "replayed_robust_value": rep["value"], "reference_D_value": ref.get("value"),
        "reference_D_replay": "asserted equal inside capacity_flexible.optimum"}, "live")

    hist = read(run / "historical/results.json")["rows"] if (run / "historical/results.json").exists() else []
    best = [r for r in hist if r["id"] == "pub-heldout-211"]
    if best:
        r = best[0]
        step(10, "Strongest historical improvement (upper side only)", {
            k: r.get(k) for k in ("id", "reconciled_lower", "reconciled_upper", "upper_baseline", "upper_guided",
                                  "old_gap", "new_gap", "improves_reconciled_lower")}, "historical/results.json")
    step(11.5, "Negative result: historical lower bounds", {
        "records": len(hist), "improves_reconciled_lower": sum(1 for r in hist if r.get("improves_reconciled_lower"))},
        "historical/results.json")

    step(12, "Certified original optimization interval (shared witness)", {
        "lower": root.get("scalar"), "upper": rep["value"],
        "exact": root.get("scalar") == rep["value"]}, "live")

    (out / "demo").mkdir(parents=True, exist_ok=True)
    (out / "demo/advisor_demo.json").write_text(json.dumps(steps, indent=1, default=str) + "\n")
    lines = ["# Additional Phase 2 advisor demonstration", ""]
    for st in steps:
        lines += [f"## {st['step']}. {st['title']}", f"source: `{st['source']}`", "",
                  "```json", json.dumps(st["result"], indent=1, default=str), "```", ""]
    text = "\n".join(lines)
    (out / "demo/advisor_demo.md").write_text(text)
    print(text)
    return steps


if __name__ == "__main__":
    demo(sys.argv[1])
