"""Freeze the Phase 1 claim register, acceptance ledger and verification evidence."""

import argparse
from collections import Counter
from datetime import datetime
from pathlib import Path
import subprocess
from zoneinfo import ZoneInfo

from progressive_audit import all_hashes, eq
from openvlharness.parsec_vl.research.progressive_study import DOC, PRIOR, read, sha, write

REPORT=Path("docs/ICAPS2027_PROGRESSIVE_PHASE1_RESEARCH_REPORT.md")
START_HEAD="72e68b8a2bcd065c023f0e2befd8354d40cff2ad"


def validate_claims(run,claims,audit):
    expected={"TABLE","DIRECT","FLOOR","CAP","DEADLINES","CLOSURE","XP","BOUND","INFO","COMPATIBILITY",
              "REFERENCE","TIMING","WORKFLOWS","HISTORY"}
    eq({a["claim_id"] for a in claims},expected,"required claim set")
    for a in claims:
        if a["human_review_status"]!="HUMAN_REVIEW_PENDING" or not a["assumptions"] or not a["limitations"]:
            raise ValueError("Unqualified claim")
        for name in a["independent_validation"]:
            if not (run/name).is_file():
                raise ValueError(f"Missing claim evidence {name}")
        if a["claim_id"]=="XP" and "XP" not in a["statement"]:
            raise ValueError("Incorrect complexity classification")
        if a["claim_id"]=="TIMING" and "scaling/results.json" not in a["independent_validation"]:
            raise ValueError("Unmeasured timing claim")
        for k,v in a["effect_size"].items():
            if k in audit:
                eq(audit[k],v,f"{a['claim_id']} {k}")
        for phrase in ("human approved","strongly polynomial","fpt algorithm","production acceleration","official accuracy",
                       "universally faster","universal information monotonicity", "general endogenous scheduling"):
            if phrase in a["statement"].lower():
                raise ValueError(f"Unsupported claim {phrase}")


def publish(run,branch_path):
    manifest=all_hashes(run)
    audit=read(run/"independent_audit.json")
    if audit["status"]!="PASS":
        raise ValueError("Missing independent numerical pass")
    full=read(branch_path)
    stages=full["steps"]
    eq(len(stages),28,"complete branch-wide stage count")
    eq(set(row["status"] for row in stages),{"PASS"},"full branch verification")
    tests=next(row["tests"] for row in stages if row["stage_id"]=="full-retained-tests")
    log=(run/"logs/isolated-reproduction.log").read_text()
    if not {"Standalone principal reproduction passed","Anonymous supplement smoke and independent audit passed"}<=set(log.splitlines()):
        raise ValueError("Isolated principal benchmark reproduction remains incomplete")
    if "175 passed" not in (run/"logs/targeted.log").read_text():
        raise ValueError("Targeted validation missing")
    head=subprocess.check_output(("git","rev-parse","HEAD"),text=True).strip()
    eq(head,START_HEAD,"checked-out branch head")
    cached=subprocess.check_output(("git","diff","--cached","--stat"),text=True)
    eq(cached,"","staged user state")
    appendix=(run/"logs/branch-verifier-summary.json")
    appendix.write_bytes(branch_path.read_bytes())
    (run/"logs/branch-verifier-SUMMARY.md").write_bytes((branch_path.parent/"SUMMARY.md").read_bytes())
    start_states={"head":head,"branch":subprocess.check_output(("git","branch","--show-current"),text=True).strip(),
                 "staged_diff_empty":True,"preserved_inputs":["advisor_ui_demo_kit.zip","prompts/f1.md","scripts/start_live_services.sh"]}
    write(run/"repository_identity.json",start_states)
    verification={"status":"PASS","targeted_tests":175,"full_python":tests,
                  "branch_total":28,"branch_passed":28,"branch_summary_sha256":sha(appendix),
                  "source_scope":"The branch-wide run used the final r3 mathematical sources. Reporting scripts and CLI malformed-input validation were finalized and checked separately.",
                  "independent_numerical_audit":"PASS","corruptions_rejected":len(audit["corruption_tests"]),
                  "full_witness_payloads":audit["witness_payloads"],"isolated_smoke_and_science":"PASS",
                  "isolated_reference_rows":17073,"previous_delivery_hashes_sha256":sha(PRIOR/"delivery/SHA256SUMS"),
                  "human_proof_review":"PENDING"}
    write(run/"VERIFICATION.json",verification)
    (run/"VERIFICATION.md").write_text(
        f"# Phase 1 verification\n\n"
        f"- Targeted CP-SAT-enabled tests passed 175 of 175.\n"
        f"- Full retained regression passed {tests['passed']:,} tests and {tests['subtests']:,} subtests, "
        f"with {tests['skipped']} optional-dependency skips and zero failures or errors.\n"
        f"- Branch-wide offline verifier passed 28 of 28 stages. The immutable r3 research core was present at launch. "
        "Final CLI checks and artifact generation ran separately.\n"
        f"- The independent audit reconciled {audit['deadline_queries']:,} deadline and {audit['outcomes']['independent_exact_objective']:,} exact objective comparisons.\n"
        f"- It verified {audit['witness_payloads']} full proof witnesses and rejected {len(audit['corruption_tests'])} deliberate corruptions.\n"
        "- Principal exact outcomes reproduced from the isolated benchmark and the anonymous supplement audited in its own extraction.\n"
        "- Human proof and originality review pending.\n"
    )
    assumptions=["common physical DAG","fixed prescribed root probes","explicit refining information calendar",
                 "positive invariant durations","monotone physical releases","ample renewable capacity",
                 "fixed obligations and nonnegative additive shared path budgets"]
    statements=(
        ("TABLE","Physically feasible deadline tables form an earlier/later lattice.","P1","progressive_oracle.py",
         ["exhaustive/results.json"],{},"KNOWN_SPECIALIZATION"),
        ("DIRECT","The direct separation-tail minimum gives the greatest feasible physical start table.","P2–P3","progressive_oracle.py",
         ["deadline_audit/results.json","exhaustive/results.json"],{"deadline_queries":audit["deadline_queries"]},"PLAUSIBLY_DIFFERENTIATED"),
        ("FLOOR","Effective physical release floors characterize the product region of physically feasible deadlines.","P4",
         "progressive_oracle.py",["expanded_controls/results.json"],{},"PLAUSIBLY_DIFFERENTIATED"),
        ("CAP","The greatest table attains every coordinate of the least sufficient budget vector simultaneously.","P5–P6",
         "progressive_oracle.py",["deadline_audit/results.json","tables/08_minimum_sufficient_budget.json"],{},"PLAUSIBLY_DIFFERENTIATED"),
        ("DEADLINES","Floors and strict separation-tail thresholds give sufficient horizon-independent candidates.","P7","progressive_closure.py",
         ["tables/horizon.json","tables/07_physical_floor_edges.json"],{},"PLAUSIBLY_DIFFERENTIATED"),
        ("CLOSURE","The compact loose-cap progressive closure reconstructs an exact original physical optimum.","P8","progressive_closure.py",
         ["scaling/results.json","witnesses/results.json"],{},"KNOWN_SPECIALIZATION"),
        ("XP","Budgeted deadline enumeration is XP in the explicit world count.","P9","progressive_closure.py",
         ["frozen_validation/results.json","binding_stress/results.json"],{},"KNOWN_SPECIALIZATION"),
        ("BOUND","Minimal closure affordability is an iff criterion for equality of the constrained and loose optima.","P10","progressive_certificate.py",
         ["witnesses/results.json","tables/10_binding_stress.json"],{},"KNOWN_SPECIALIZATION"),
        ("INFO","Matched intermediate information value can vary nonmonotonically with irreversible budget.","P11–P12","progressive_study.py",
         ["tables/four_world.json","information/results.json"],{"information_positive":audit["information_positive"]},"PLAUSIBLY_DIFFERENTIATED"),
        ("COMPATIBILITY","The preserved single-reveal objective and budget interventions reproduced exactly.","Special case","progressive_study.py",
         ["compatibility/results.json"],{"compatibility":audit["compatibility"]},"COMPUTATIONAL_EVIDENCE"),
        ("REFERENCE","All main and stress optima agree with separately modeled physical CP-SAT.","Validation","progressive_integer_reference.py",
         ["frozen_validation/results.json","binding_stress/results.json"],{"independent_exact_objective":audit["outcomes"]["independent_exact_objective"]},
         "COMPUTATIONAL_EVIDENCE"),
        ("TIMING","Paired scaling shows a lower median construction cost for the direct incidence builder.","Preliminary scaling","progressive_closure.py",
         ["scaling/results.json"],{"median_end_to_end_ratio_propagated_over_direct":audit["median_end_to_end_ratio_propagated_over_direct"]},
         "COMPUTATIONAL_EVIDENCE"),
        ("WORKFLOWS","Seven declared domain-inspired workflow graphs pass exact synthetic replay.","Workflow scope","progressive_benchmarks.py",
         ["workflows/physical_floor_supplement.json"],{"workflow_supported":audit["workflow_supported"]},"COMPUTATIONAL_EVIDENCE"),
        ("HISTORY","None of the 348 historical graphs passed strict original-instance recognition.","Preflight","progressive_audit.py",
         ["historical_preflight/results.json"],{"historical":audit["historical"]},"COMPUTATIONAL_EVIDENCE"),
    )
    claims=[{"claim_id":c,"statement":statement,"status":"COMPUTATIONALLY_VALIDATED",
             "assumptions":assumptions if c!="HISTORY" else ["static conservatively sufficient conformance checks"],
             "proof_reference":"THEORY.md "+proof,"implementation_reference":path,"independent_validation":evidence,
             "benchmark_population":evidence[0].split("/")[0],
             "effect_size":effect,"uncertainty_or_bounds":{"exact_model":c not in {"TIMING","HISTORY"}},
             "limitations":["human proof review pending","scope restricted to declared conditions"],
             "prior_art_status":prior,"human_review_status":"HUMAN_REVIEW_PENDING"}
            for c,statement,proof,path,evidence,effect,prior in statements]
    validate_claims(run,claims,audit)
    write(run/"CLAIMS.json",{"status":"PASS","claims":claims})
    requirements=[
        ("P0","Fixed progressive contract","progressive_model.py","freeze","generation_manifest.json","Validated exact model and source hashes"),
        ("P0","Repair false optimality","gated_tail_budget_certificate.py","targeted pytest","logs/targeted.log","217 falsely tagged exact is rejected; true optimum 197"),
        ("P0","Start tables and physical lattice","progressive_oracle.py","targeted pytest","THEORY.md","Minimum/maximum physical proof and budget counterexample"),
        ("P0","Independent backward propagation","progressive_oracle.py","deadline-audit","deadline_audit/results.json","10,000 agreements"),
        ("P0","Direct separation-tail formula","progressive_oracle.py","verify","independent_audit.json","Greatest table and physical checks"),
        ("P0","Greatest and least acquisition","progressive_reference.py","exhaustive","exhaustive/results.json","120 complete physical grid references"),
        ("P0","Exact deadline feasibility","progressive_oracle.py","deadline-audit","deadline_audit/results.json","Exact original cap checks"),
        ("P0","Physical deadline floor","progressive_oracle.py","progressive_support.py","expanded_controls/results.json","360 boundary checks and repaired fixed start floor"),
        ("P0","Minimum sufficient vector","progressive_oracle.py","verify","tables/08_minimum_sufficient_budget.json","All coordinates witnessed by one least table"),
        ("P0","Horizon-independent candidate compression","progressive_closure.py","verify","tables/horizon.json","Invariant direct graph size under common time scaling"),
        ("P0","Progressive closure","progressive_closure.py","scaling","scaling/results.json","Compact, dense and propagated exact agreement"),
        ("P0","Exact binding-budget methods","progressive_closure.py","optimize","binding_stress/results.json","Exact tuple and package comparator"),
        ("P0","Fixed-world complexity and inherited hardness","progressive_closure.py","proof dossier","THEORY.md","Polynomial arithmetic in explicit input for fixed m, XP and precise hardness map"),
        ("P0","Independent physical CP-SAT","progressive_integer_reference.py","optimize","independent_audit.json","1,152 matched exact objectives"),
        ("P0","Four-world progressive witness","progressive_benchmarks.py","witnesses","tables/four_world.json","All four exact cap values and all matched classes"),
        ("P0","Single-revelation preservation","progressive_study.py","compatibility","compatibility/results.json","All 5,760 archived exact values"),
        ("P1","Separation and floor falsification","progressive_study.py","verify","independent_audit.json","Randomized rational and equality tests"),
        ("P1","Complete tiny physical verification","progressive_reference.py","exhaustive","exhaustive/results.json","120 verified greatest tables or infeasibility proofs"),
        ("P1","Six-family frozen optimization","progressive_benchmarks.py","optimize","frozen_validation/results.json","144 base graphs and 864 outcomes"),
        ("P1","Binding stress","progressive_benchmarks.py","optimize","binding_stress/results.json","48 stress graphs and 43 strict losses"),
        ("P1","Independent dynamic search","progressive_reference.py","dynamic-reference","dynamic_reference/results.json","41 exact matches, 55 recorded limits"),
        ("P1","Matched classical time expansion","progressive_time_expanded.py","progressive_support.py","expanded_controls/results.json","120 exact matches on small safe integer horizons"),
        ("P1","Matched faster construction and scaling","progressive_closure.py","scaling","scaling/results.json","20 base layouts with recorded timings and statuses"),
        ("P1","Matched revelation interventions","progressive_study.py","information","information/results.json","72 matched cap cases across 24 bases"),
        ("P1","Workflow generalization","progressive_benchmarks.py","workflows","workflows/physical_floor_supplement.json","7 supported, 1 unsupported, 28 additional floor/check outcomes"),
        ("P1","Historical preflight","progressive_audit.py","historical","historical_preflight/results.json","348 independently inspected models"),
        ("P1","Prior-art and novelty assessment","LITERATURE_MATRIX.md","primary-text review","LITERATURE_MATRIX.md","Scoped differentiation and explicit human review pending"),
        ("P1","Independent certificate and numerical audit","progressive_certificate.py","verify","independent_audit.json","22 deliberate corruptions rejected"),
        ("P1","Full retained and branch-wide regression","tests/parsec_vl","verify_parsec.sh --full","logs/branch-verifier-summary.json","All 28 stages passed"),
        ("P1","Vector figures and machine tables","progressive_exhibits.py","exhibits","tables/figure_captions.json","14 vector figures and 22 table categories"),
        ("P1","Modeled-scope rejection","progressive_study.py","unsupported","unsupported/results.json","18 explicit negative controls"),
        ("P1","Portable and isolated reproducibility","package_icaps_progressive.py","extract and reproduce","logs/isolated-reproduction.log","Principal outcomes reproduced and anonymous audit passed"),
        ("P1","Scoped claim manifest","progressive_publish.py","publication reconciliation","CLAIMS.json","14 checked claim records"),
    ]
    ledger=[]
    for i,(priority,name,impl,validation,path,actual) in enumerate(requirements,1):
        ledger.append({"id":f"F1-{i:02}","priority":priority,"requirement":name,"scientific_purpose":name,
                       "implementation":impl,"validation":validation,"expected":"scoped independent evidence",
                       "actual":actual,"evidence":path,"evidence_sha256":sha(run/path),"status":"PASS","explanation":actual})
    for name,actual,path,status in (
        ("Historical direct applicability","None of 348 original models met the exact contract","historical_preflight/results.json","NEGATIVE_SCIENTIFIC_RESULT"),
        ("Complete independent event coverage","55 of 96 event searches reached configured limits","dynamic_reference/results.json","NEGATIVE_SCIENTIFIC_RESULT"),
        ("Expanded scaling coverage","All 40 scaling calls hit the predetermined expansion size guard","scaling/results.json","NEGATIVE_SCIENTIFIC_RESULT"),
        ("General intermediate-gap monotonicity","Four-world cap sweep is a counterexample","tables/four_world.json","NEGATIVE_SCIENTIFIC_RESULT"),
        ("General FPT and endogenous relation","The proof is XP and relies on fixed exogenous histories","THEORY.md","UNSUPPORTED_THEOREM"),
        ("Complete human novelty approval","Requires human co-author and closest-prior-art review","LITERATURE_MATRIX.md","DEFERRED_OPTIONAL"),
        ("Probe normalization and informative durations","Designated Phase 2 theorem objectives","PHASE2_HANDOFF.md","DEFERRED_OPTIONAL"),
    ):
        ledger.append({"id":f"F1-{len(ledger)+1:02}","priority":"scope","requirement":name,"scientific_purpose":name,
                       "implementation":"scope analysis","validation":"recorded proof, experiment or declared deferral",
                       "expected":"truthful classification","actual":actual,"evidence":path,"evidence_sha256":sha(run/path),
                       "status":status,"explanation":actual})
    summary=dict(Counter(r["status"] for r in ledger))
    write(run/"REQUIREMENTS_ACCEPTANCE.json",{"total":len(ledger),"counts":summary,"requirements":ledger})
    gates={"G1":{"status":"PASS","scope":"fixed calendar; corrected fixed-probe floor","human_review":"PENDING"},
           "G2":{"status":"PASS","unexplained_discrepancies":0,"repaired_prior_false_certificate":True},
           "G3":{"status":"PASS","main_base":144,"stress_base":48,"independent_physical_optima":1152},
           "G4":{"status":"PASS_SCOPED","originality":"PLAUSIBLY_DIFFERENTIATED","main_remaining_weakness":"historical applicability"},
           "G5":{"status":"PASS_TECHNICAL","phase2_path":"fixed probe normalization and timing-informative mandatory probes",
                 "human_review":"PENDING"}}
    write(run/"GATE_PHASE1.json",gates)
    write(run/"BENCHMARK_MANIFEST.json",{"source":"generation_manifest.json","sha256":sha(run/"generation_manifest.json"),
                                        "populations":{k:len(v) for k,v in manifest.items() if isinstance(v,list)}})
    write(run/"COVERAGE_REPORT.json",{"frozen_base":192,"world_counts":[3,4,6,8],
                                      "matched":{"main":864,"stress":288},"shared_rows":audit["shared_rows"],
                                      "additional_overlap":audit["overlapping_rows"],"adaptive_positive":audit["information_positive"],
                                      "dynamic_limits":55})
    write(run/"SUMMARY.json",{"status":"COMPLETED","gates":gates,"audit":audit,"acceptance":summary,"verification":verification})
    paths=[p for p in run.rglob("*") if p.is_file() and p.name!="NUMBERS_FREEZE.json"
           and not set(p.relative_to(run).parts)&{"delivery","checkpoints",".matplotlib"}]
    write(run/"NUMBERS_FREEZE.json",{"phase":"progressive-phase1-r3",
            "time_eastern":datetime.now(ZoneInfo("America/New_York")).isoformat(),
            "file_sha256":{p.relative_to(run).as_posix():sha(p) for p in sorted(paths)},
            "human_proof_review":"PENDING"})
    print("Published the technical Phase 1 gate and acceptance freeze",summary,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    p.add_argument("branch_summary",type=Path)
    args=p.parse_args()
    for name in ("THEORY.md","THEOREM_REGISTER.md","LITERATURE_MATRIX.md","PHASE2_HANDOFF.md","REPRODUCIBILITY.md","RESEARCH_ANSWERS.md"):
        (args.run/name).write_bytes((DOC/name).read_bytes())
    (args.run/"REPORT.md").write_text(REPORT.read_text().replace("](icaps2027/","](../../../../docs/icaps2027/"))
    publish(args.run,args.branch_summary)
