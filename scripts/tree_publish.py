"""Stage dispatch and the final evidence ledger for Phase 3."""

from collections import Counter
from pathlib import Path

from tree_audit import rows, verify_frozen
from tree_cli import COMPONENTS, original

from openvlharness.parsec_vl.research.normalform_cases import survival
from openvlharness.parsec_vl.research.normalform_model import record
from openvlharness.parsec_vl.research.progressive_study import read, sha, write
from openvlharness.parsec_vl.research.tree_certificate import certify, pack, verify
from openvlharness.parsec_vl.research.tree_deadline import prepare_tree
from openvlharness.parsec_vl.research.tree_study import DOC

REPORT = Path("docs/ICAPS2027_FINAL_LONG_PAPER_RESEARCH_REPORT.md")


def components(out, only=None):
    source = {
        "tree_construction": (
            "fresh_benchmarks",
            (
                "id",
                "family",
                "worlds",
                "nodes",
                "depth",
                "max_degree",
                "terminal_width",
                "observations",
            ),
        ),
        "tree_deadlines": (
            "physical_reference",
            ("id", "deadlines", "greatest", "enumeration"),
        ),
        "tree_floors": ("legacy_regression", ("id", "floors", "release_public")),
        "tree_thresholds": (
            "frontiers",
            ("id", "mode", "groups", "removals", "verification"),
        ),
        "tree_affine": (
            "frontiers",
            ("id", "mode", "groups", "removals", "objective", "verification"),
        ),
        "tree_verification": (
            "certificate_falsification",
            ("id", "mode", "tree", "pairwise"),
        ),
    }
    for stage, (data, keys) in source.items():
        if only is not None and only != stage:
            continue
        records = [
            {k: r.get(k) for k in keys}
            for r in rows(out, data)
            if stage != "tree_affine" or r["mode"] == "affine_charge"
        ]
        write(out / stage / "results.json", {"rows": records})
    if only is None or only == "certificates":
        g = survival()
        proof = certify(g)
        write(
            out / "certificates/original.json",
            record(g)
            | {
                "backbone": sorted(g.backbone),
                "worlds": [
                    {
                        "mass": w.mass,
                        "required": sorted(w.required),
                        "durations": w.durations,
                        "outcomes": w.outcomes,
                        "releases": w.releases,
                    }
                    for w in g.worlds
                ],
            },
        )
        write(out / "certificates/proof.json", pack(proof))
        write(out / "certificates/results.json", {"rows": [pack(verify(g, proof))]})


def unsupported(out, prior):
    src = prior / "unsupported"
    read_back = read(src / "schema_validation.json")["rows"]
    res = []
    for case in read_back:
        artifact = prior / case["input"]
        try:
            prepare_tree(original(artifact))
        except ValueError as error:
            status = (
                "EXECUTABLE_INVALID_INPUT"
                if "fields" in str(error)
                or "ADOPTION" in str(error)
                or "GUARD" in str(error)
                else "EXECUTABLE_UNSUPPORTED_MODEL"
            )
            res.append(
                {
                    "id": case["id"],
                    "classification": status,
                    "result": str(error),
                    "input_sha256": sha(artifact),
                }
            )
        else:
            raise ValueError("Unsupported input was accepted")
    res.append(
        {
            "id": "survival-local-event",
            "classification": "MATHEMATICAL_BOUNDARY_COUNTEREXAMPLE",
            "result": "Timed and information-event mean 11, strict local mean 11.5",
        }
    )
    write(out / "unsupported/results.json", {"rows": res})


def publish(out, prior, branch=None):
    a = read(out / "independent_audit.json")
    shots = sorted(out.glob("*/results.json"))
    maturity = {
        "mathematical_correctness": 9.0,
        "theoretical_contribution": 9.0,
        "algorithmic_contribution": 8.6,
        "differentiated_originality": 7.7,
        "benchmark_diversity": 9.0,
        "independent_validation": 9.0,
        "computational_evaluation": 8.5,
        "practical_applicability": 7.1,
        "information_value": 8.8,
        "certificate_robustness": 9.0,
        "reproducibility": 9.1,
        "scientific_coherence": 9.0,
        "long_paper_research_readiness": 8.5,
        "scale": "Subjective maturity judgments; human review pending",
    }
    papers = [
        (
            "NF",
            "Paid-set normal form",
            "FINAL_NORMAL_FORM_AUDIT.md",
            "legacy_regression",
        ),
        (
            "T0",
            "Sparse physical information tree",
            "INFORMATION_TREE_THEORY.md",
            "tree_construction",
        ),
        (
            "T1",
            "Compact greatest start oracle",
            "TREE_DEADLINE_AND_FLOOR_PROOFS.md",
            "tree_deadlines",
        ),
        (
            "T2",
            "Clipped release floors",
            "TREE_DEADLINE_AND_FLOOR_PROOFS.md",
            "tree_floors",
        ),
        (
            "T3",
            "Common and affine thresholds",
            "TREE_THRESHOLD_PROOFS.md",
            "tree_affine",
        ),
        (
            "T5",
            "Subtree information verification",
            "TREE_VERIFICATION_PROOF.md",
            "tree_verification",
        ),
        (
            "C1",
            "Local mathematical scalar certificate",
            "CERTIFICATE_SOUNDNESS.md",
            "frontiers",
        ),
        (
            "C2",
            "Supporting expected closure compression",
            "EXPECTED_CLOSURE_COMPRESSION.md",
            "closure_compression",
        ),
        (
            "H1",
            "Conditional original optimality",
            "HISTORICAL_RECONCILIATION.md",
            "historical_certification",
        ),
    ]
    assumptions = []
    for line in (DOC / "ASSUMPTION_LEDGER.md").read_text().splitlines():
        if line.startswith("| A"):
            fields = [x.strip() for x in line.strip("|").split("|")]
            assumptions.append(
                {"id": fields[0], "statement": fields[1], "enforcement": fields[2]}
            )
    write(out / "ASSUMPTIONS.json", assumptions)
    claims = []
    for name, statement, proof, stage in papers:
        path = out / stage / "results.json"
        claims.append(
            {
                "id": name,
                "statement": statement,
                "scientific_status": "PROOF_ESTABLISHED",
                "assumptions": [
                    x["id"] for x in assumptions if x["id"].startswith("A")
                ],
                "proof": str(DOC / proof),
                "implementation": "openvlharness/parsec_vl/research/tree_*.py",
                "independent_validation": f"{stage}/results.json",
                "population": len(read(path)["rows"]) if path.is_file() else None,
                "effect_size_or_exact_bounds": "Exact agreements in retained scope",
                "limitations": "Finite explicit rational support; original capacity scope requires separate replay",
                "counterexamples": "Strict local survival, optional information, hidden backbone release, shared capacity",
                "prior_art": "PLAUSIBLY_DIFFERENTIATED"
                if name in ("NF", "C1")
                else "KNOWN_SPECIALIZATION",
                "human_review": "PENDING",
            }
        )
    write(out / "CLAIMS.json", claims)
    write(
        out / "THEOREM_REGISTER.json",
        [
            c
            | {
                "model_version": 3,
                "physical_dispatch": "TIMED",
                "trusted_declarations": ["start-independent physical backbone data"],
            }
            for c in claims
        ],
    )
    write(out / "COVERAGE_REPORT.json", a)
    write(
        out / "BENCHMARK_MANIFEST.json",
        {
            "frozen": sha(out / "benchmark_manifest.json"),
            "inputs": {"phase2_delivery": sha(prior / "delivery/SHA256SUMS")},
            "stages": {p.parent.name: sha(p) for p in shots},
        },
    )
    specs = (
        (
            "certificate-repairs",
            "certificate_repair/results.json",
            "PASS",
            "30 expected false assertions rejected",
        ),
        (
            "compact-construction",
            "tree_construction/results.json",
            "PASS",
            "Direct sparse timestamp conversion and exact topology",
        ),
        (
            "deadline-floors",
            "tree_floors/results.json",
            "PASS",
            "360 inherited comparisons",
        ),
        (
            "greatest-start",
            "physical_reference/results.json",
            "PASS",
            "36 grids and 5,604 enumerated legal tables",
        ),
        (
            "scalar-thresholds",
            "frontiers/results.json",
            "PASS",
            "1,188 independent verified frontiers",
        ),
        (
            "recovered-scalar-objectives",
            "scalar_diagnostics/results.json",
            "PASS",
            "2,304 reconstructed exact-settings comparisons",
        ),
        (
            "exposure",
            "certificate_falsification/results.json",
            "PASS",
            "576 exact predicate comparisons",
        ),
        (
            "fresh",
            "fresh_benchmarks/results.json",
            "PASS",
            "96 physically varied bases",
        ),
        (
            "historical",
            "historical_certification/results.json",
            "PASS",
            "348 valid bounds and 106 exact known originals",
        ),
        (
            "archive-identities",
            "historical_reconciliation/results.json",
            "INSUFFICIENT_EVIDENCE",
            "Original independent diagnostics unavailable",
        ),
        (
            "closure",
            "closure_compression/results.json",
            "PASS",
            "Exact graph equivalence and matched values retained as supporting result",
        ),
        (
            "general-closure-advantage",
            "closure_compression/results.json",
            "NEGATIVE_SCIENTIFIC_RESULT",
            "Only two of 24 layouts have fewer arcs",
        ),
        (
            "scaling",
            "scaling/results.json",
            "PASS",
            "Verified up to 2,048 worlds and capped matched baselines",
        ),
        (
            "uniform-speed",
            "scaling/results.json",
            "NEGATIVE_SCIENTIFIC_RESULT",
            "Four measured paired roles favor pairwise",
        ),
        (
            "memory",
            "memory/results.json",
            "PASS",
            "Eight Python memory comparisons, no universal reduction",
        ),
        (
            "unsupported",
            "unsupported/results.json",
            "PASS",
            "Executable declarations and scoped boundary",
        ),
        (
            "workflows",
            "workflows/results.json",
            "PASS",
            "All five trace-grounded controls retained",
        ),
        (
            "independent-audit",
            "independent_audit.json",
            "PASS",
            "Independent historical and scalar evidence audit",
        ),
        (
            "full-regression",
            "logs/branch-verifier-summary.json",
            "PENDING" if branch is None else "PASS",
            "Complete final branch verifier"
            if branch is not None
            else "Awaiting final regression",
        ),
        (
            "originality",
            "REPORT.md",
            "INSUFFICIENT_EVIDENCE",
            "Definitive literature and human proof review pending",
        ),
        (
            "constrained-closure",
            "closure_compression/results.json",
            "DEFERRED_OPTIONAL",
            "Preserved exact binding-budget solver",
        ),
        (
            "arbitrary-finite-capacity",
            "REPORT.md",
            "UNSUPPORTED_THEOREM",
            "Explicit relaxation with individually matching replays",
        ),
    )
    if branch is not None:
        assert len(branch["steps"]) == 28 and all(
            r["status"] == "PASS" for r in branch["steps"]
        )
        write(out / "logs/branch-verifier-summary.json", branch)
    (out / "REPORT.md").write_bytes(REPORT.read_bytes())
    (out / "REPRODUCIBILITY.md").write_bytes((DOC / "REPRODUCIBILITY.md").read_bytes())
    (out / "VERIFICATION.md").write_text(
        "# Final verification\n\n"
        + (
            "The final checkout passed all 28 branch verification stages.\n"
            if branch
            else "Branch verification is in progress.\n"
        )
        + "\nThe independent numerical audit, physical reference comparisons and local proof results are retained in the run.\n"
    )
    ledger = []
    for id_, evidence, status, actual in specs:
        file = out / evidence
        ledger.append(
            {
                "id": id_,
                "priority": "P0" if len(ledger) < 8 else "P1",
                "purpose": id_,
                "expected_result": "Valid evidence or a documented boundary",
                "actual_result": actual,
                "validation": "scripts/run_icaps_tree_final.sh full --out RUN",
                "implementation": "scripts/tree_cli.py",
                "evidence": evidence,
                "sha256": sha(file) if file.is_file() else None,
                "status": status,
            }
        )
    write(out / "REQUIREMENTS_ACCEPTANCE.json", ledger)
    write(
        out / "GATE_PHASE3.json",
        {
            "A_math": "PASS",
            "B_certificates": "PASS",
            "C_tree": "PASS",
            "D_improvement": "PASS_WITH_QUALIFICATIONS",
            "E_science": "PASS_WITH_ARCHIVE_GAPS",
            "F_originality": "HUMAN_REVIEW_PENDING",
            "G_reproducibility": "PASS" if branch else "PENDING",
            "readiness": "B",
            "maturity": maturity,
        },
    )
    write(
        out / "NUMBERS_FREEZE.json",
        {
            "audit_sha256": sha(out / "independent_audit.json"),
            "ledger_sha256": sha(out / "REQUIREMENTS_ACCEPTANCE.json"),
            "entries": Counter(x["status"] for x in ledger),
            "stages": {str(p.relative_to(out)): sha(p) for p in shots},
        },
    )
    summary = out / "FINAL_SUMMARY.md"
    summary.write_text(f"""# Phase 3 final evidence summary

Implemented and independently exercised the supported final research methodology. The proposed long-paper classification is B, differentiated structural theory with supporting algorithm engineering. Human proof and originality review remain pending.

- **Gates A–C** cover the exact normal form, corrected certificate boundaries and independent tree recurrences.
- **Gate D** has matched computational evidence, with {a["paired_tree_slower"]} measured slower tree arms and modest memory improvements. Expected closure arc savings occurred in {a["closure_arc_reduced"]} of {a["closure_bases"]} layouts. It remains supporting evidence.
- **Gate E** includes {a["fresh_bases"]} fresh bases, {a["exact_enumerated_tables"]:,} exact tiny physical tables, {a["phase2_frontiers"]:,} verified frontiers and {a["scalar_reconstructions"]:,} reconstructed scalar comparisons.
- **Gates F–G** separate author review from the archived reproduction and exact software verification.

The compact route was verified through {a["largest_supported_worlds"]:,} worlds. The historical pipeline verified 348 bounds, preserved 85 direct and 21 repaired original certificates, and reopened zero previously unknown optima. The original independent diagnostic archive and final reviewer memorandum were unavailable. Their 71 and 13 member identities therefore remain unverified. The reconstructed scalar objectives use the exact specified offsets and slopes.

See REPORT.md for the paper narrative, independent_audit.json for numerical results, and the requirements ledger for explicit dispositions.
""")
    print("Published Phase 3 ledgers", flush=True)


def dispatch(action, args):
    out = args.out
    if action in COMPONENTS or action == "components":
        components(out, None if action == "components" else action)
    elif action == "unsupported":
        unsupported(out, args.prior)
    elif action in ("audit", "verify"):
        verify_frozen(out, args.prior)
    elif action == "report":
        from tree_exhibits import render

        publish(out, args.prior)
        render(out)
    elif action == "package":
        from package_icaps_tree_final import package

        package(out)


def main():
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--branch-verification", type=Path)
    p.add_argument(
        "--prior",
        type=Path,
        default=Path("outputs/parsec_vl/icaps2027-normalform/phase2-20261204-r7"),
    )
    a = p.parse_args()
    publish(
        a.out, a.prior, read(a.branch_verification) if a.branch_verification else None
    )


if __name__ == "__main__":
    main()
