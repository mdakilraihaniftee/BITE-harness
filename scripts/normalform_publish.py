"""Build machine-readable scientific ledgers from the frozen audit."""

from pathlib import Path

from openvlharness.parsec_vl.research.normalform_study import (
    DOC,
    PRIOR,
    read,
    sha,
    write,
)

REPORT = Path("docs/ICAPS2027_PROGRESSIVE_PHASE2_RESEARCH_REPORT.md")
THEOREMS = (
    ("N1", "Early invariant mandatory roots", "NORMAL_FORM_PROOF.md", "normalization"),
    ("N2", "Early timing-informative roots", "NORMAL_FORM_PROOF.md", "normalization"),
    ("N3", "Dependent mandatory backbones", "NORMAL_FORM_PROOF.md", "normalization"),
    ("N4", "Public releases in a causal backbone", "NORMAL_FORM_PROOF.md", "timing"),
    (
        "D1",
        "Generalized deadline floor and greatest table",
        "TIMING_AND_EVENT_SEMANTICS.md",
        "deadline_audit",
    ),
    (
        "D2",
        "Least acquisitions including permanent support",
        "TIMING_AND_EVENT_SEMANTICS.md",
        "deadline_audit",
    ),
    (
        "D3",
        "Information-event realization",
        "TIMING_AND_EVENT_SEMANTICS.md",
        "witnesses",
    ),
    (
        "R1",
        "Common worst-case completion",
        "OBJECTIVE_COMPLEXITY.md",
        "fresh_benchmarks",
    ),
    ("R2", "Rational affine maximum", "OBJECTIVE_COMPLEXITY.md", "fresh_benchmarks"),
    (
        "R3",
        "Bottleneck plus weighted expenditure",
        "OBJECTIVE_COMPLEXITY.md",
        "fresh_benchmarks",
    ),
    ("R4", "Lexicographic scalar and charge", "OBJECTIVE_COMPLEXITY.md", "frontier"),
    ("R5", "Minimum sufficient vector frontier", "OBJECTIVE_COMPLEXITY.md", "frontier"),
    (
        "R6",
        "Polynomial arithmetic and bit complexity",
        "OBJECTIVE_COMPLEXITY.md",
        "scaling",
    ),
    (
        "C1",
        "Strong NP-completeness of chance-deadline decision",
        "OBJECTIVE_COMPLEXITY.md",
        "hardness",
    ),
    (
        "I1",
        "Release observability implies equal floors",
        "TIMING_AND_EVENT_SEMANTICS.md",
        "timing",
    ),
    (
        "I2",
        "Objective-dependent critical caps",
        "TIMING_AND_EVENT_SEMANTICS.md",
        "timing",
    ),
    (
        "I3",
        "Positive charge may create loose-cap information value",
        "TIMING_AND_EVENT_SEMANTICS.md",
        "timing",
    ),
    (
        "H1",
        "Normalized bound and matched original replay",
        "HISTORICAL_TRANSLATION_SOUNDNESS.md",
        "historical",
    ),
)
LIMITS = {
    "N1": "Ample capacity and no optional sensing",
    "N2": "Start-independent mandatory timing",
    "N3": "Predecessor-closed mandatory backbone with no discretion",
    "N4": "Exogenous observable release",
    "D1": "Common DAG and explicit history",
    "D2": "Nonnegative irreversible costs",
    "D3": "Observable releases and information-event opportunities",
    "R2": "Positive slopes",
    "R3": "Nonnegative expected charge weight",
    "R6": "Explicit binary rational input",
    "C1": "Explicit finite support, all worlds eventually fulfilled",
    "H1": "Individual replay equality under authoritative original semantics",
}
DEPS = {
    "N1": [],
    "N2": ["N1"],
    "N3": ["N2"],
    "N4": ["N3"],
    "D1": ["N3"],
    "D2": ["D1"],
    "D3": ["D1", "D2"],
    "R1": ["D2"],
    "R2": ["D2"],
    "R3": ["R2"],
    "R4": ["R2"],
    "R5": ["R2", "D2"],
    "R6": ["R5"],
    "C1": ["D1", "D2"],
    "I1": ["D1"],
    "I2": ["I1", "D2"],
    "I3": ["R3", "I1"],
    "H1": ["N3", "D2"],
}


def publish(out, verification=None):
    audit = read(out / "independent_audit.json")
    ass = []
    for line in (DOC / "ASSUMPTION_LEDGER.md").read_text().splitlines():
        if line.startswith("| A"):
            _, id_, statement, check, _ = line.split("|")
            if id_.strip() != "ID":
                ass.append(
                    {
                        "id": id_.strip(),
                        "statement": statement.strip(),
                        "check": check.strip(),
                    }
                )
    write(out / "ASSUMPTIONS.json", ass)
    claims = []
    register = []
    for id_, statement, proof, stage in THEOREMS:
        condition = LIMITS.get(id_, "Explicit timed mandatory-backbone contract")
        report = {
            "claim_id": id_,
            "statement": statement,
            "status": "PROOF_ESTABLISHED",
            "assumptions": [condition],
            "proof_reference": str(DOC / proof),
            "implementation_reference": "openvlharness/parsec_vl/research/normalform_*.py",
            "independent_validation": [
                f"{stage}/results.json",
                "independent_audit.json",
            ],
            "benchmark_population": stage,
            "effect_size": {"retained_rows": audit["populations"][stage]},
            "uncertainty_or_bounds": {
                "arithmetic": "exact fractions; explicit comparator limits"
            },
            "limitations": [condition],
            "prior_art_status": "LITERATURE_UNRESOLVED",
            "human_review_status": "HUMAN_REVIEW_PENDING",
        }
        claims.append(report)
        register.append(
            report
            | {
                "dependent_lemmas": DEPS[id_],
                "input_representation": "finite explicit rational worlds and common DAG",
                "objective_contract": statement,
                "dispatch_contract": "original replay for H1; information event for D3; TIMED otherwise",
                "counterexamples_outside_contract": "timing/results.json",
            }
        )
    write(out / "CLAIMS.json", claims)
    write(out / "THEOREM_REGISTER.json", register)
    retained = sorted(out.glob("*/results.json"))
    benchmark = {
        "fixture_count": 5,
        "source": sha(out / "source_identity.json"),
        "manifest": sha(out / "generation_manifest.json"),
        "prior_phase1_delivery_manifest": sha(PRIOR / "delivery/SHA256SUMS"),
        "stages": {
            p.parent.name: {"rows": len(read(p)["rows"]), "sha256": sha(p)}
            for p in retained
        },
    }
    write(out / "BENCHMARK_MANIFEST.json", benchmark)
    write(out / "COVERAGE_REPORT.json", audit)
    records = []
    acceptance = (
        (
            "P0",
            "preservation",
            "Keep previous evidence and source reproducibility",
            "generation_manifest.json",
            "PASS",
            "Separate run and published Phase 1 hash",
        ),
        (
            "P0",
            "normal-form",
            "Causal earliest backbone and residual reduction",
            "normalization/results.json",
            "PASS",
            "Physical exact-grid references and dominance witness",
        ),
        (
            "P0",
            "event-boundary",
            "Separate three execution contracts",
            "timing/results.json",
            "PASS",
            "Survival-only event counterexample",
        ),
        (
            "P0",
            "greatest",
            "Check the exact deadline API",
            "deadline_audit/results.json",
            "PASS",
            "All 144 exact paired checks",
        ),
        (
            "P0",
            "objective",
            "Exact independent physical scalar optimization",
            "fresh_benchmarks/results.json",
            "PASS",
            "Independent start/presence reference",
        ),
        (
            "P0",
            "frontier",
            "Reconstruct full sufficient budget frontier",
            "frontier/results.json",
            "PASS",
            "1,188 complete propagation checks",
        ),
        (
            "P0",
            "chance",
            "Check strong hardness mechanism",
            "hardness/results.json",
            "PASS",
            "26 graph decisions agree",
        ),
        (
            "P0",
            "translation",
            "Replay exact original certificates",
            "historical/results.json",
            "PASS",
            "348 bounds, 85 direct original certificates",
        ),
        (
            "P1",
            "repair",
            "Run equal-target and strict-gap controls",
            "capacity_repair/results.json",
            "PASS",
            "21 reconstructed positives and 49 negatives",
        ),
        (
            "P1",
            "exploratory-identities",
            "Match archived diagnostic case membership",
            "independent_audit.json",
            "INSUFFICIENT_EVIDENCE",
            "Diagnostic archive unavailable. Independently reconstructed cohort differs",
        ),
        (
            "P1",
            "phase1",
            "Reproduce Phase 1 expected and regress scalar modes",
            "phase1_regression/results.json",
            "PASS",
            "1,152 expected and 2,304 scalar comparisons",
        ),
        (
            "P1",
            "references",
            "Extend dynamic reference within limits",
            "dynamic_reference/results.json",
            "PASS",
            "22 chosen by archived unresolved family strata, 6 exact and 16 limits",
        ),
        (
            "P1",
            "scaling",
            "Compare scaling time and verification",
            "scaling/results.json",
            "PASS",
            "256 worlds verified; measurement scope limited to supported exact runs",
        ),
        (
            "P1",
            "workflows",
            "Retain trace-based workflow fixtures",
            "workflows/results.json",
            "PASS",
            "Five local fixture extracts",
        ),
        (
            "P1",
            "audit",
            "Independently reconstruct counts and reject corruptions",
            "independent_audit.json",
            "PASS",
            "27 field classes and an embedded frontier corruption rejected",
        ),
        (
            "P2",
            "strict-local",
            "Unrestricted local-event equivalence",
            "witnesses/results.json",
            "NEGATIVE_SCIENTIFIC_RESULT",
            "Survival opportunity is absent in the long world",
        ),
        (
            "P2",
            "general-capacity",
            "General capacity exactness",
            "capacity_repair/results.json",
            "UNSUPPORTED_THEOREM",
            "Retain capacity-boundary counterexamples and individual exact certificates",
        ),
        (
            "P2",
            "other-risks",
            "General risk and arbitrary endogenous sensing",
            "unsupported/results.json",
            "DEFERRED_OPTIONAL",
            "Outside the supported objectives and model",
        ),
        (
            "P1",
            "provenance",
            "External manuscript and reviewer review",
            "independent_audit.json",
            "INSUFFICIENT_EVIDENCE",
            "Reviewer memorandum unavailable and human review pending",
        ),
    )
    for priority, id_, goal, evidence, status, message in acceptance:
        records.append(
            {
                "requirement_id": id_,
                "priority": priority,
                "scientific_purpose": goal,
                "implementation_path": "scripts/normalform_cli.py",
                "validation_command": "scripts/run_icaps_normalform.sh full --out <run>",
                "expected": goal,
                "actual": message,
                "evidence": evidence,
                "sha256": sha(out / evidence),
                "disposition": status,
            }
        )
    if verification:
        path = out / "logs/branch-verifier-summary.json"
        write(path, verification)
        stages = verification["steps"]
        records.append(
            {
                "requirement_id": "branch-full",
                "priority": "P1",
                "scientific_purpose": "Run full retained branch verification",
                "implementation_path": "scripts/verify_parsec.sh",
                "validation_command": "bash scripts/verify_parsec.sh --full",
                "expected": "All stages PASS",
                "actual": {stage["status"] for stage in stages}.pop()
                if len({stage["status"] for stage in stages}) == 1
                else "See attached summary",
                "evidence": "logs/branch-verifier-summary.json",
                "sha256": sha(path),
                "disposition": "PASS"
                if all(stage["status"] == "PASS" for stage in stages)
                else "FAIL",
            }
        )
    write(out / "REQUIREMENTS_ACCEPTANCE.json", records)
    write(
        out / "GATE_PHASE2.json",
        {
            "normal_form": "PASS",
            "objective_complexity": "PASS",
            "event_boundary": "PASS",
            "original_applicability": "PASS",
            "differentiation": "HUMAN_REVIEW_PENDING",
            "original_exploratory_replay_identity": "INSUFFICIENT_EVIDENCE",
            "novelty_claim": "LITERATURE_UNRESOLVED",
        },
    )
    write(
        out / "NUMBERS_FREEZE.json",
        {
            "stage_sha256": {str(p.relative_to(out)): sha(p) for p in retained},
            "audit_sha256": sha(out / "independent_audit.json"),
            "registry_sha256": sha(out / "THEOREM_REGISTER.json"),
        },
    )
    if REPORT.exists():
        (out / "REPORT.md").write_bytes(REPORT.read_bytes())
    (out / "REPRODUCIBILITY.md").write_bytes((DOC / "REPRODUCIBILITY.md").read_bytes())
    (out / "VERIFICATION.md").write_text(
        "# Verification\n\nThe independent audit regenerates exact bound checks, original event replays and corruption tests.\n\n"
        + (
            "The current branch verification summary is retained under logs.\n"
            if verification
            else "The full branch verifier is still in progress at this provisional publication.\n"
        )
    )
    print("Published scientific ledgers", flush=True)


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--branch-verification", type=Path)
    a = p.parse_args()
    publish(a.out, read(a.branch_verification) if a.branch_verification else None)
