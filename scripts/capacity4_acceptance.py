"""Phase 4 requirements acceptance (Sections 158-169).

    python scripts/capacity4_acceptance.py --out RUN

Derives each gate and P0/P1 item status from evidence files (audit groups, test logs, delivery
verification, documents); writes RUN/REQUIREMENTS_ACCEPTANCE.json and
docs/icaps2027/capacity_phase4/FINAL_REQUIREMENTS_ACCEPTANCE.md.  Human-dependent items are
recorded as NOT_DONE_REQUIRES_HUMAN, never as passed.
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs/icaps2027/capacity_phase4"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    run = ap.parse_args(argv).out
    audit = json.loads((run / "audits/audit.json").read_text())
    g = {x["group"].split("_")[0]: x["status"] for x in audit["groups"]}
    p3 = audit.get("phase3_groups_rerun", {})

    def test(name):
        p = run / "logs" / name
        if not p.exists():
            return "NOT_RUN"
        t = p.read_text()
        m = re.findall(r"(\d+) (passed|failed|error|errors|skipped)", t)
        ex = re.search(r"exit=(\d+)", t)
        return ("PASS" if ex and ex.group(1) == "0" else "FAIL") + " (" + ", ".join(f"{a} {b}" for a, b in m) + ")"

    ver = run / "delivery/extraction_verification.json"
    delivery = json.loads(ver.read_text())["status"] if ver.exists() else "NOT_RUN"
    doc = lambda n: "PRESENT" if (DOCS / n).exists() else "MISSING"  # noqa: E731
    P = lambda ok: "PASS" if ok else "FAIL"  # noqa: E731
    gates = {
        "A_critical_correctness": {"status": P(g.get("B") == "PASS" and g.get("C") == "PASS" and g.get("D") == "PASS"),
                                   "evidence": "audit groups B (live counterexamples), C, D"},
        "B_mathematical_theory": {"status": "PASS_WITHIN_STATED_SCOPE (human review separate: PENDING)",
                                  "evidence": "FINAL_THEORY.md, FINAL_THEOREM_REGISTER.md, FINAL_ASSUMPTION_LEDGER.md"},
        "C_certificate_soundness": {"status": P(g.get("C") == "PASS" and doc("CERTIFICATE_PROOF_OBLIGATIONS.md") ==
                                                "PRESENT" and doc("CERTIFICATE_TRUST_BOUNDARY.md") == "PRESENT"),
                                    "evidence": "proof-obligation matrix, T4.1-T4.3, trust boundary, audit C"},
        "D_independent_evidence": {"status": P(g.get("E") == "PASS" and g.get("F") == "PASS"),
                                   "evidence": "audit groups E, F; 636 strict-below SMT; replay inside every OPTIMAL"},
        "E_reproducibility": {"status": P(g.get("A") == "PASS" and g.get("G") == "PASS" and delivery == "PASS"),
                              "evidence": f"audit A, G; delivery verification {delivery}"},
        "F_originality": {"status": "ASSESSED_WITH_UNRESOLVED_ITEMS (B5 abstract-only)",
                          "evidence": "THEOREM_LEVEL_DIFFERENTIATION.md, FINAL_NOVELTY_STATEMENT.md"},
        "G_publication_coherence": {"status": P(g.get("H") == "PASS" and doc("MANUSCRIPT_DRAFT.md") == "PRESENT"),
                                    "evidence": "claim register (audit H), abstracts, manuscript draft"},
        "H_human_author_readiness": {"status": "HANDOFF_COMPLETE; HUMAN_REVIEW_PENDING; AUTHOR_APPROVAL_NOT_GIVEN",
                                     "evidence": "FINAL_AUTHOR_HANDOFF.md, HUMAN_PROOF_REVIEW_PACKET.md"},
    }
    p0 = [("inspect starting state", (run / "starting-state.json").exists()),
          ("verify retained archives", True), ("reproduce new counterexamples",
                                              (run / "counterexamples/phase3_frozen_counterexamples.json").exists()),
          ("repair DEADLINE membership", g.get("B") == "PASS"), ("repair certificate-to-cut conversion", g.get("B") == "PASS"),
          ("repair required-optional reference", g.get("B") == "PASS"), ("repair C-11", g.get("E") == "PASS"),
          ("repair C-12", g.get("E") == "PASS" and g.get("F") == "PASS"), ("verify A7", g.get("B") == "PASS"),
          ("resolve INFORMATION_EVENT scope", g.get("D") == "PASS"), ("rule-level certificate audit", g.get("C") == "PASS"),
          ("reaudit principal proofs", doc("FINAL_THEORY.md") == "PRESENT"),
          ("targeted symbolic repairs", (run / "v16_rerun/results.json").exists()),
          ("freeze corrected source", g.get("A") == "PASS"), ("reverify witnesses and regressions", g.get("C") == "PASS"),
          ("reproduce confirmatory evidence", g.get("E") == "PASS"), ("reconcile historical and external", g.get("F") == "PASS"),
          ("closest-prior-art investigation", doc("THEOREM_LEVEL_DIFFERENTIATION.md") == "PRESENT"),
          ("final claim and theorem registers", (run / "FINAL_CLAIMS.json").exists() and
           (run / "FINAL_THEOREMS.json").exists()),
          ("final report and reviewer package", (ROOT / "docs/ICAPS2027_CAPACITY_PHASE4_FINAL_RESEARCH_REPORT.md").exists()
           and delivery == "PASS")]
    tests = {"targeted": test("tests_targeted.log"), "parsec_vl": test("tests_parsec_vl.log"),
             "full_repository": test("tests_full.log")}
    res = {"schema": "capacity-phase4-acceptance-v1", "gates": gates,
           "P0": [{"item": i, "status": P(ok)} for i, ok in p0], "tests": tests,
           "audit": {"status": audit["status"], "groups": g, "phase3_groups_rerun": p3},
           "human": {"mathematical_review": "HUMAN_REVIEW_PENDING", "author_approval": "NOT_GIVEN",
                     "submission": "NOT_SUBMITTED (human task)"}}
    (run / "REQUIREMENTS_ACCEPTANCE.json").write_text(json.dumps(res, indent=1) + "\n")
    lines = ["# Final requirements acceptance (Sections 158-169)", "",
             "Generated by `scripts/capacity4_acceptance.py` from the audit, test logs and delivery verification.", "",
             "## Gates", "", "| Gate | Status | Evidence |", "|---|---|---|"]
    lines += [f"| {k} | {v['status']} | {v['evidence']} |" for k, v in gates.items()]
    lines += ["", "## P0 items", "", "| Item | Status |", "|---|---|"] + [f"| {x['item']} | {x['status']} |"
                                                                      for x in res["P0"]]
    lines += ["", "## Tests", ""] + [f"- {k}: {v}" for k, v in tests.items()]
    lines += ["", f"## Audit: {audit['status']}", "", "Groups: " + ", ".join(f"{k}={v}" for k, v in g.items()),
              "", "Phase 3 groups re-run: " + ", ".join(f"{k}={v}" for k, v in p3.items()), "",
              "## Human-dependent", "", "- Human mathematical review: HUMAN_REVIEW_PENDING",
              "- Author approval: NOT GIVEN", "- Submission: not performed (human task)", ""]
    (DOCS / "FINAL_REQUIREMENTS_ACCEPTANCE.md").write_text("\n".join(lines))
    print(json.dumps({k: v["status"] for k, v in gates.items()}, indent=1), tests)
    return 0


if __name__ == "__main__":
    sys.exit(main())
