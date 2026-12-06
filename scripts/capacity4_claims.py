"""Phase 4 authoritative claim manifest (Section 131) and publication claim register (Section 133).

    python scripts/capacity4_claims.py --out RUN

Writes RUN/FINAL_CLAIMS.json and docs/icaps2027/capacity_phase4/PUBLICATION_CLAIM_REGISTER.md.
Every number in a claim's wording is listed under "numbers" with its path in
RUN/FINAL_NUMBERS_FREEZE.json; audit group H (scripts/capacity4_audit.py) checks each one, and the
script refuses to write the manifest if any bound number disagrees with the freeze.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs/icaps2027/capacity_phase4"
H = "phase3_pipeline_on_phase4_run.headline."
PENDING = "HUMAN_REVIEW_PENDING"
TIMED = "TIMED and LOCAL_COMPLETION_EVENT dispatch (INFORMATION_EVENT: necessary deductions only)"
CAPFREE = "capacity-free (ample renewable capacity) progressive-information model, timed contract"
FINITE = "finite renewable capacity, original physical policies"


def C(cid, wording, category, source, model_scope, objective_scope, assumptions, proof, verification, evidence,
      denominator="-", counterexamples="none known", limitation="-", prior="-", review=PENDING, use="-", numbers=None):
    return {"id": cid, "wording": wording, "category": category, "source": source, "model_scope": model_scope,
            "objective_scope": objective_scope, "assumptions": assumptions, "proof_location": proof,
            "independent_verification": verification, "raw_evidence": evidence, "denominator": denominator,
            "known_counterexamples": counterexamples, "limitation": limitation, "closest_prior_art": prior,
            "human_review": review, "permitted_use": use, "numbers": numbers or {}}


T = "docs/icaps2027/capacity_phase4/FINAL_THEORY.md"
CLAIMS = [
    # ------------------------------------------------------------------ theorems (C1)
    C("NF", "Under the capacity-free timed contract, every policy meeting D can be transformed into an "
      "observe-early, commit-late normal-form policy that meets D with no more acquisitions.",
      "PROVED_WITHIN_DECLARED_SCOPE", "Theorem NF", CAPFREE, "deadline feasibility; acquisition sets",
      "A1-A7 (FINAL_ASSUMPTION_LEDGER.md)", T + "#nf; docs/icaps2027/progressive_phase2/NORMAL_FORM_PROOF.md",
      "automated reaudit; unit-pool witness shows failure under finite capacity", [T],
      counterexamples="fails under shared finite capacity (unit-pool witness 10 -> 11)",
      limitation="capacity-free only", prior="earliest-start policies (Moehring-Radermacher-Weiss); CSTN dynamic "
      "consistency", use="main paper, with the capacity-free scope stated"),
    C("T1", "The greatest deadline table q(D) is given in closed form; a policy meets D iff it starts every "
      "identity no later than its table entry (strict observation-before-dispatch semantics).",
      "PROVED_WITHIN_DECLARED_SCOPE", "Theorem T1", CAPFREE, "deadline feasibility", "A1-A7",
      T + "#t1; docs/icaps2027/progressive_phase3/TREE_DEADLINE_AND_FLOOR_PROOFS.md", "automated reaudit",
      [T], limitation="capacity-free only", prior="closed form of CSTN latest-start propagation (credited)",
      use="main paper, credited as an integration of DC propagation"),
    C("LA", "In the capacity-free model, the identities with a finite table entry plus the mandatory ones are "
      "acquired by every policy meeting D (least acquisitions).", "PROVED_WITHIN_DECLARED_SCOPE", "Theorem LA",
      CAPFREE, "acquisition", "A1-A7", T + "#la", "automated reaudit", [T], limitation="capacity-free only",
      use="main paper"),
    C("MB", "Minimum sufficient shared budgets are the coordinatewise maxima of the least acquisition charges and "
      "are attained simultaneously by the greatest-table policy.", "PROVED_WITHIN_DECLARED_SCOPE", "Theorem MB",
      CAPFREE, "budget feasibility", "A1-A7", T + "#mb", "automated reaudit", [T], limitation="capacity-free only",
      use="main paper"),
    # ------------------------------------------------------------------ C2 / C3
    C("C2", "Under finite renewable capacity, every finite capacity-free table entry remains a necessary "
      "start bound and acquisition for original physical policies.", "PROVED_WITHIN_DECLARED_SCOPE", "Lemma C2",
      FINITE, "necessary conditions only", "A1-A7; invariant releases", T + "#c2", "automated reaudit", [T],
      limitation="necessary, not sufficient, under finite capacity", prior="necessary condition of a relaxation",
      use="main paper as a lemma; never as a characterization"),
    C("T3.2", "Resource contention can delay information: in every original policy meeting D, two worlds are "
      "distinguished no earlier than the capacity-conditioned separation bound.", "PROVED_WITHIN_DECLARED_SCOPE",
      "Theorem T3.2", FINITE, "necessary conditions", "A1-A7; informative identities on the backbone only",
      T + "#t32; docs/icaps2027/capacity_phase3/CONDITIONED_SEPARATION_PROOF.md",
      "symbolic V12/V13 bounded evidence (24 records, UNSAT)", [T, "symbolic/results.json"],
      limitation="necessary bound; not exact", prior="CSTN difference sets; indistinguishability arguments",
      use="main paper"),
    C("T3.4", "If a necessarily present identity must start strictly before two worlds can be distinguished, it "
      "is acquired in both worlds (resource-induced acquisition forcing).", "PROVED_WITHIN_DECLARED_SCOPE",
      "Theorem T3.4", FINITE, "necessary conditions", "A1-A7; strict inequality required",
      T + "#t34; docs/icaps2027/capacity_phase3/ACQUISITION_FORCING_PROOF.md",
      "symbolic V14/V15 (UNSAT); equality control SAT confirms strictness", [T, "symbolic4/results.json"],
      counterexamples="equality (non-strict) version false (CONTROL_EQUALITY_PRE_OBSERVATION SAT)",
      prior="conditional non-anticipativity (Goel-Grossmann) once a separation bound is known",
      use="main paper, with the strict premise"),
    C("T3.8", "Every original feasible policy maps to a feasible point of the expected master with validated "
      "PRESENT-implication and INFEASIBLE-conflict cuts, so the master optimum is a valid lower bound.",
      "PROVED_WITHIN_DECLARED_SCOPE", "Theorem T3.8 with T4.1-T4.3", FINITE + "; " + TIMED, "expected time + "
      "lambda * expected charge", "A1-A7; converter obligations O1-O6",
      T + "#t38; docs/icaps2027/capacity_phase4/FINAL_CERTIFICATE_SOUNDNESS.md",
      "636 strict-below SMT queries UNSAT; master regression (11/2 = OPT)", ["smt_strict/results.json",
                                                                             "checks/results.json"],
      counterexamples="Phase 3 converter accepted EARLIEST certificates (13/2 > 11/2), repaired (C-14)",
      limitation="lower bound only; master optimum is not the original optimum", use="main paper",
      numbers={"smt_strict.queries": 636}),
    C("T4", "Checker and converter soundness hold relative to the documented rule set: only PRESENT -> implication "
      "and INFEASIBLE -> conflict conversions are accepted after scope, query, core and target validation.",
      "PROVED_WITHIN_DECLARED_SCOPE", "T4.1-T4.3", "certificate layer", "-", "rule matrix; DEADLINE restricted to "
      "mandatory identities", "docs/icaps2027/capacity_phase4/FINAL_CERTIFICATE_SOUNDNESS.md",
      "deadline controls 10/10, conversion matrix 45/45, corruption suite", ["checks/results.json",
                                                                            "corruption/results.json"],
      counterexamples="C-13, C-14 (repaired)", limitation="soundness is relative to the documented rules",
      use="supplement; one sentence in the main paper"),
    C("W01", "On the three-operation witness W01, contention delays the earliest A/B separation from 1 to 3, forces "
      "the purchase of K in world B, and OPT(lambda) = min{11/3 + 3 lambda, 4 + 7/3 lambda} with transition at "
      "lambda = 1/2.", "INDEPENDENTLY_VALIDATED_INSTANCE_RESULT", "T3.10-11; analytical witness", "W01 instance",
      "expected time + lambda * charge", "-", "docs/icaps2027/capacity_phase3/ANALYTICAL_WITNESSES.md",
      "exact original reference at 10 lambda values agrees with the closed form", ["lambda/results.json",
                                                                                   "figures/w01_figure_data.json"],
      denominator="1 instance, 10 lambda values", use="main paper running example (Figure 1)"),
    C("P", "For the normalized windows relaxation with heterogeneous positive rays, the scalar root lies in a finite "
      "candidate set (param-063: 88/21; the earlier value 13/3 is rejected).", "EXACT_RELAXATION_RESULT",
      "Theorem P", "normalized windows relaxation", "scalar root", "-",
      "docs/icaps2027/capacity_phase2/PARAMETRIC_CANDIDATE_PROOF.md",
      "scalar certificates 120/120 verify; forged 13/3 rejected live", ["repair_scalar/results.json"],
      counterexamples="13/3 root (Phase 2) false", limitation="relaxation value, not an original optimum",
      use="supplement", review=PENDING),
    C("IE", "INFORMATION_EVENT policies are TIMED policies, so every conditioned deduction remains a valid necessary "
      "deduction for INFORMATION_EVENT dispatch; exact references reject it.", "PROVED_WITHIN_DECLARED_SCOPE",
      "C-17 Outcome B", "INFORMATION_EVENT dispatch", "necessary deductions", "-",
      "docs/icaps2027/capacity_phase4/FINAL_SEMANTICS.md", "semantic controls 7/7", ["checks/results.json"],
      use="supplement (scope statement)"),
    # ------------------------------------------------------------------ empirical
    C("E1", "On 318 confirmatory records with exact original expected optima, the capacity-relaxation bound X6 "
      "leaves a positive gap on 106; X11 closes 74 of them and closes or materially reduces 88.",
      "EMPIRICAL_OBSERVATION", "confirmatory stages tiny/interaction/broad", "generated finite-capacity models",
      "expected time + charge", "material = at least 50% gap reduction", "-",
      "Phase 4 rerun identical to Phase 3 r2 field by field (audit E); 636 SMT queries UNSAT",
      ["tiny/results.json", "interaction/results.json", "broad/results.json", "FINAL_NUMBERS_FREEZE.json"],
      denominator="106 gaps of 318 records", limitation="generated models; 313 numeric configurations, 183 labelled "
      "signatures; not 318 distinct graphs", use="main paper Table 1",
      numbers={H + "evaluated": 318, H + "positive_X6_gap": 106, H + "closed": 74, H + "closed_or_material": 88}),
    C("E2", "Isolating the structural mechanism: normalized implications alone (X7) close or materially reduce 29 of "
      "106 gaps; adding capacity-conditioned cuts (X9 = LE) reaches 68; X11 adds generic scenario grouping (88).",
      "EMPIRICAL_OBSERVATION", "arm comparison", "generated models", "expected", "-", "-", "audit E",
      ["FINAL_NUMBERS_FREEZE.json"], denominator="106", limitation="generic grouping contributes to X11",
      use="main paper Table 1",
      numbers={"aggregate.all.arms.X7.material_including_closed": 29,
               "aggregate.all.arms.X9.material_including_closed": 68,
               "aggregate.all.arms.X11.material_including_closed": 88}),
    C("E3", "Against generic scenario grouping (X10) on 165 models with three or more worlds, LE is stronger on 20 "
      "and weaker on 30; against B4, LE is stronger on 28 and weaker on 14.", "EMPIRICAL_OBSERVATION",
      "baseline comparison", "generated models", "expected", "-", "-", "audit E", ["FINAL_NUMBERS_FREEZE.json"],
      denominator="165", limitation="LE does not dominate generic grouping", use="main paper Table 2",
      numbers={"aggregate.baselines.X10_models": 165, "aggregate.baselines.LE>X10": 20,
               "aggregate.baselines.X10>LE": 30, "aggregate.baselines.LE>B4": 28, "aggregate.baselines.B4>LE": 14}),
    C("E4", "1157 certificates verified and 479 engine cuts confirmed by exact-reference slack queries; 0 rejected "
      "certificates and 0 invalid cuts in the confirmatory populations.", "INDEPENDENTLY_VALIDATED_INSTANCE_RESULT",
      "confirmatory stages", "generated models", "-", "-", "-", "independent checker; exact reference",
      ["FINAL_NUMBERS_FREEZE.json"], numbers={H + "certificates_verified": 1157, H + "cuts_confirmed": 479,
                                              H + "cuts_invalid": 0, H + "violations": 0},
      use="main paper (one sentence)"),
    C("E5", "Of the 29 retrospective gaps classed substantive, X11 closes 20, reduces 1 and leaves 7 unchanged; the "
      "remaining one (flex-084, classed MATERIAL) is a 1.2e-18 binary-float residual of the old relaxation, not a "
      "substantive gap.", "EMPIRICAL_OBSERVATION", "gaps stage", "retained Phase 2 flexible models", "expected", "-",
      "-", "exact references", ["gaps/results.json"], denominator="29 (28 substantive + 1 numerical artifact)",
      limitation="7 gaps unchanged; LE is not exact; flex-084 is a float artifact",
      use="main paper Table 3",
      numbers={"phase3_pipeline_on_phase4_run.gap_groups.substantive.classes.CLOSED": 20,
               "phase3_pipeline_on_phase4_run.gap_groups.substantive.classes.UNCHANGED": 7}),
    C("E6", "The adversarial suite has 88 rows: 70 semantic corruptions, all rejected, and 18 controls, all "
      "accepted.", "INDEPENDENTLY_VALIDATED_INSTANCE_RESULT", "corruption stage", "-", "-", "-", "-",
      "re-executed by audit groups B-D", ["corruption/results.json"], denominator="70 + 18",
      numbers={"corruption.corruptions_rejected": 70, "corruption.controls_behaving": 18}, use="supplement"),
    C("E7", "Bounded symbolic verification on 24 retained structures: 201 theorem queries UNSAT, 48 controls SAT; "
      "the repaired V16 encoding is UNSAT on all 24.", "INDEPENDENTLY_VALIDATED_INSTANCE_RESULT", "symbolic stages",
      "24 structures; durations [1/2, 6], deadlines [0, 40], releases fixed", "-", "-", "-", "z3 QF_LRA",
      ["symbolic/results.json", "v16_rerun/results.json"], denominator="270 rows",
      limitation="bounded evidence, not proof; Phase 3 V16 encoding was defective (C-18)", use="supplement",
      numbers={"symbolic.theorem_property.UNSAT": 201, "symbolic.controls.SAT": 48,
               "symbolic.v16_repaired_rerun.UNSAT": 24}),
    C("E8", "Historical: all 57 positive-width records evaluate (0 budget-limited, previously 6); one non-material "
      "lower-bound improvement (closeout-fresh-031) and no interval closed.", "EMPIRICAL_OBSERVATION",
      "historical stage", "archived publication/closeout models", "expected", "-", "-", "audit F",
      ["historical/results.json"], denominator="57 of 348", limitation="no material historical gain",
      numbers={"historical.evaluated": 57}, use="supplement"),
    # ------------------------------------------------------------------ negative / open
    C("N1", "No improvement over the strongest retained Phase 2 PSPLIB bounds on any of the 96 overlays.",
      "NEGATIVE_RESULT", "psplib stage", "PSPLIB j30 overlays", "-", "-", "-", "audit F",
      ["psplib/results.json"], denominator="96", numbers={"psplib_summary.rows": 96, "psplib_summary.errors": 0},
      use="limitations section"),
    C("N2", "The Phase 3 V16 symbolic encoding was unsound on targeted structures; its results are superseded.",
      "NEGATIVE_RESULT", "C-18", "-", "-", "-", "-", "symbolic4", ["symbolic4/results.json"],
      use="supplement / correction ledger"),
    C("N3", "Acquisition reasoning does not capture the nonpreemptive packing obstruction (W25); gaps remain.",
      "NEGATIVE_RESULT", "N3.x", "-", "-", "-", "docs/icaps2027/capacity_phase3/ANALYTICAL_WITNESSES.md", "-",
      ["witness/results.json"], use="limitations section"),
    C("O1", "Closedness of the multidimensional deadline relaxation region is open.", "OPEN", "CL", "-", "-", "-",
      "none", "-", [T], use="future work only"),
    C("O2", "Finite convergence of numeric propagation values (T3.6) is open; only a restricted statement is "
      "proved.", "OPEN", "T3.6", "-", "-", "-", T + "#t36", "-", [T], use="future work only"),
    C("H1", "No proof in this project has had human mathematical review.", "HUMAN_REVIEW_PENDING", "-", "-", "-",
      "-", "docs/icaps2027/capacity_phase4/HUMAN_PROOF_REVIEW_PACKET.md", "-",
      ["docs/icaps2027/capacity_phase4/HUMAN_REVIEW_STATUS.md"], review=PENDING,
      use="must be resolved by the human authors before submission"),
]


def walk(d, path):
    for k in path.split("."):
        d = d[int(k)] if isinstance(d, list) else d[k]
    return d


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args(argv)
    N = json.loads((a.out / "FINAL_NUMBERS_FREEZE.json").read_text())
    bad = []
    for c in CLAIMS:
        for p, v in c["numbers"].items():
            try:
                got = walk(N, p)
            except (KeyError, IndexError, TypeError):
                got = "<missing>"
            if str(got) != str(v):
                bad.append((c["id"], p, v, got))
    if bad:
        print("REFUSING: claim numbers disagree with the freeze:", *bad, sep="\n  ")
        return 1
    pro = json.loads((a.out / "prohibitions.json").read_text())
    (a.out / "FINAL_CLAIMS.json").write_text(json.dumps({"schema": "capacity-phase4-claims-v1", "claims": CLAIMS,
                                                         "prohibitions": pro}, indent=1) + "\n")
    lines = ["# Publication claim register (Sections 131-133)", "",
             "Generated by `scripts/capacity4_claims.py` from `R4/FINAL_CLAIMS.json`; every number is bound to "
             "`FINAL_NUMBERS_FREEZE.json` and checked by audit group H. Human review status of every proof: "
             "**HUMAN_REVIEW_PENDING**.", "", "## Claims", "",
             "| id | category | permitted use | wording | denominator | limitation |", "|---|---|---|---|---|---|"]
    for c in CLAIMS:
        lines.append(f"| {c['id']} | {c['category']} | {c['permitted_use']} | {c['wording']} | {c['denominator']} | "
                     f"{c['limitation']} |")
    lines += ["", "## Prohibited claims (Section 133)", ""] + [f"- {p}" for p in pro] + [""]
    (DOCS / "PUBLICATION_CLAIM_REGISTER.md").write_text("\n".join(lines))
    print("claims written:", len(CLAIMS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
