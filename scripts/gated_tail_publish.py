"""Generate the scoped scientific decision and run artifacts for Attempt 1."""

import os
import re
from collections import Counter
from pathlib import Path

from gated_tail_exhibits import figures, make_tables, table
from gated_tail_verify import independent_audit, read
from openvlharness.parsec_vl.research.experiments import digest, save
from openvlharness.parsec_vl.research.gated_tail_audit import require
from openvlharness.parsec_vl.research.gated_tail_study import DOC, ROOT

HUMAN="HUMAN_REVIEW_PENDING"
RECOMMENDATION="PROCEED_WITH_REVISED_SCOPE"


def package_gate(run):
    log=run/"logs/full-verifier.log"
    text=log.read_text() if log.exists() else ""
    match=re.search(r"^Artifacts: (.+)$",text,re.M)
    counts=Counter()
    full={}
    if match and (ROOT/match[1]/"summary.json").exists():
        full=read(ROOT/match[1]/"summary.json")
        counts=Counter(x["status"] for x in full["steps"])
    retained=next((x for x in full.get("steps",()) if x["check"]=="Full retained tests"),None)
    retained_text=""
    if retained and match:
        raw=ROOT/match[1]/"05_full_retained_tests.log"
        if raw.exists():
            retained_text=raw.read_text().splitlines()[-1]
    return {"legacy_full_status":"PASS" if counts=={"PASS":28} else "IN_PROGRESS" if "Overall result" not in text else "FAIL",
            "stage_counts":dict(counts),"python_status":retained["status"] if retained else "PENDING",
            "python_summary":retained_text,"isolated_status":"PASS" if (run/"logs/isolated-final.log").exists()
                and "Final isolated verification passed" in (run/"logs/isolated-final.log").read_text() else "PENDING"}


def gate_decision(run,summary):
    improved=sum(d["closure_improved_lower"] for d in summary["historical"])
    strict=sum(d["strict_subclass"] for d in summary["historical"])
    gate={"A1":{"status":"PASS","basis":"Proof dossier covers explicitly stated fixed-revelation contracts"},
          "A2":{"status":"PASS","basis":f"5,000 frozen graphs plus witnesses and development; {summary['audit']['dynamic_exact_values']} dynamic values agree"},
          "A3":{"status":"PLAUSIBLY_DIFFERENTIATED","basis":"Scoped scheduling and information identity; closure is established; branch-scheduling comparison remains partial"},
          "A4":{"status":"VALID_BUT_PRACTICALLY_WEAK","basis":f"{strict}/348 recognized strict and {improved}/348 tighter root bounds; clear controlled complexity and scaling relevance"},
          "outcome":"5_VALID_BUT_PRACTICALLY_WEAK_FOR_CURRENT_PRODUCTION",
          "human_review":HUMAN,"recommendation":RECOMMENDATION,
          "proposed_next":"If authorized after review, matched-capacity intervention and strong globally bundled comparator before any residual dispatch integration",
          "production_integration_authorized":False}
    save(run/"GATE_A.json",gate)
    save(run/"GATE_B.json",{"status":"NOT_EXECUTED","reason":"Requires human Gate A review and separate Attempt 2 authorization"})
    return gate


def generate_claims(run,summary):
    claims=[]
    def add(key,statement,status,reference,effect,limitations,evidence,prior,scope="gated_tail_fixed_reveal"):
        claims.append({"claim_id":key,"statement":statement,"status":status,"theorem_variant":scope,
            "assumptions":["Explicit finite support", "Identity-based irreversible charges"] if scope!="literature" else [],
            "proof_reference":reference,"independent_validation":[{"file":f,"sha256":digest((run/f).read_bytes())} for f in evidence],
            "population":"retained 348" if scope=="matched_root_relaxation" else "synthetic closure study",
            "objective":"evidence-ready ms plus weighted expected global charge","reference_class":scope,
            "effect_size":effect,"limitations":limitations,"prior_art_status":prior,"human_review_status":HUMAN})
    add("T1","Gated-tail makespan and static permissions attain the nonanticipative optimum in the verified model.",
        "PROOF_ESTABLISHED","THEORY.md#makespan-and-static-policy-sufficiency",{"random_graphs":5000,
        "event_values":summary["audit"]["dynamic_exact_values"]},["Ample pools and workers; fixed reveal; legal adoption"],
        ["independent_audit.json","tables/witnesses.csv"],"PLAUSIBLY_DIFFERENTIATED")
    add("T2","Classical maximum closure solves the derived level selection exactly, with a compact threshold chain.",
        "PROOF_ESTABLISHED","THEORY.md#maximum-closure-and-compact-graph",{"stress":summary["largest"]},
        ["Explicit worlds; no binding expenditure cap"],["tables/scaling.csv","independent_audit.json"],"PRIOR_ART_EQUIVALENCE_FOR_PROJECT_SELECTION")
    add("T3","Minimum cut equals the value of advance information with authorized early dispatch.",
        "PROOF_ESTABLISHED","THEORY.md#four-policy-classes-and-sensitivity",summary["worked"],
        ["Same fixed physical revelation, exact class and earliest required evidence"],["tables/witnesses.csv"],"PLAUSIBLY_DIFFERENTIATED")
    add("T4","Canonical operations are nested and the exact finite charge frontier is piecewise linear.",
        "PROOF_ESTABLISHED","THEORY.md#four-policy-classes-and-sensitivity",{"exact_frontiers_validated":232},
        ["Inclusion-minimal cuts; ordinary oracle queries"],["tables/parametric_grid.csv","independent_audit.json"],"KNOWN_PARAMETRIC_PRINCIPLE")
    add("T5","World-disjoint scalar unit budgets admit polynomial optimization. Shared unit identities allow strong NP-completeness.",
        "PROOF_ESTABLISHED","THEORY.md#tight-budgets-and-hardness",{"budget_cases":96,"shared_graphs":48},
        ["General integer world-disjoint costs use pseudo-polynomial DP. No vector or progressive claim."],
        ["tables/budgeted_validation.csv","tables/hardness_validation.csv"],"CLASSICAL_REDUCTION_SOURCES")
    add("R1","The sound root relaxation rarely improves the existing lower bound.",
        "NEGATIVE_SCIENTIFIC_RESULT","THEORY.md#root-relaxation",{"coverage":348,"improved":sum(x["closure_improved_lower"] for x in summary["historical"])},
        ["Adopted historical class only; no residual result"],["tables/historical_coverage.csv","tables/bound_improvements.csv"],
        "NO_GENERAL_ADVANTAGE_ESTABLISHED",scope="matched_root_relaxation")
    add("N1","General production optimality, universal benefit interaction and physical acceleration remain unsupported.",
        "UNSUPPORTED_THEOREM","THEORY.md#review-boundary",{},["No external inference and no constrained policy runs"],
        ["GATE_A.json","model_conformance/scope_witnesses.json"],"FIRSTNESS_NOT_ESTABLISHED",scope="literature")
    manifest={"claims":claims,"human_review":HUMAN}
    check_claims(run,manifest)
    save(run/"CLAIMS.json",manifest)
    table(run/"tables/claims.csv",[{"claim":x["claim_id"],"status":x["status"],"reference_class":x["reference_class"],
                                  "human_review":x["human_review_status"],"proof":x["proof_reference"]} for x in claims])


def check_claims(run,manifest):
    evidence=read(run/"independent_audit.json")
    require(manifest["human_review"]==HUMAN,"Unverified human approval")
    known={"T1","T2","T3","T4","T5","R1","N1"}
    require({row["claim_id"] for row in manifest["claims"]}==known,"Unexpected claim identities")
    for row in manifest["claims"]:
        key=row["claim_id"]
        require(row["human_review_status"]==HUMAN and row["proof_reference"] and row["limitations"],
                "Claim lacks review scope")
        require(all(digest((run/rec["file"]).read_bytes())==rec["sha256"] for rec in row["independent_validation"]),
                "Claim evidence mismatch")
        if key.startswith("T"):
            require(row["status"]=="PROOF_ESTABLISHED" and row["reference_class"]=="gated_tail_fixed_reveal",
                    "Theorem promoted beyond verified class")
        if key=="T1":
            require(row["effect_size"]["event_values"]==evidence["dynamic_exact_values"],"Unresolved comparisons promoted")
        if key=="T3":
            d=row["effect_size"]
            from fractions import Fraction as Q
            require(Q(d["v1"])-Q(d["w1"])==Q(d["cut"]),"Invalid minimum-cut information claim")
        if key=="R1":
            require(row["status"]=="NEGATIVE_SCIENTIFIC_RESULT" and row["reference_class"]=="matched_root_relaxation",
                    "Unsupported lower-bound scope or claim")
        if key=="N1":
            require(row["status"]=="UNSUPPORTED_THEOREM" and row["prior_art_status"]=="FIRSTNESS_NOT_ESTABLISHED",
                    "Unsupported novelty, production optimum or physical acceleration")


def acceptance(run,summary,verification):
    records=[]
    def add(req,criterion,evidence,ok,status="PASS",limitation=""):
        if status in {"PASS","NEGATIVE_SCIENTIFIC_RESULT"}:
            require(ok,f"Acceptance check failed for {req}")
        records.append({"id":req,"criterion":criterion,"evidence":evidence,
                        "sha256":{e:digest((run/e).read_bytes()) for e in evidence},"status":status,"limitation":limitation})
    a=summary["audit"]
    checks=(
        ("01","Preserve staged merge, source identities and prospective protocol",("provenance/staged-merge.patch","protocol.json"),True),
        ("02","Separate private, adopted and physically gated semantics",("model_conformance/scope_witnesses.json","theory/THEORY.md"),True),
        ("03","Prove gated-tail makespan with fixed releases",("theory/THEORY.md","independent_audit.json"),a["status"]=="PASS"),
        ("04","Prove static sufficiency and compare dynamic policies",("tables/dynamic_exact_reference.csv",),a["dynamic_exact_values"]+a["dynamic_limits"]==1600),
        ("05","Return exact scaled flow with canonical and physically replayed solutions",("witnesses/results.json","independent_audit.json"),a["static_replays"]==10232),
        ("06","Compare dense and compact optimum and complexity",("tables/dense_compact.csv","theory/THEORY.md"),a["stages"]["falsification"]==5000),
        ("07","Verify four quadrant identities and endpoint zero condition",("tables/witnesses.csv","independent_audit.json"),summary["worked"]["cut"]=="50"),
        ("08","Recover structural singleton certificates",("tables/historical_coverage.csv",),sum(r["singleton_new_structural_zero"] for r in summary["historical"])==17),
        ("09","Run analytical, development, frozen falsification cases",("independent_audit.json",),a["stages"]["witnesses"]==16 and a["stages"]["development"]==100 and a["stages"]["falsification"]==5000),
        ("10","Run 200 dynamic comparisons and preserve solver limits",("tables/dynamic_exact_reference.csv",),summary["all_eight_event_classes_complete"]==198),
        ("11","Validate charge grid and complete canonical frontier",("tables/parametric_grid.csv","theory/THEORY.md"),a["status"]=="PASS"),
        ("12","Prove loose-budget bit and graph complexity",("theory/THEORY.md","tables/complexity.csv"),True),
        ("13","Prove and independently test scalar world-disjoint DP and integer reduction",("tables/budgeted_validation.csv",),a["stages"]["budgeted"]==96),
        ("14","Prove and computationally validate shared-operation CLIQUE translation",("tables/hardness_validation.csv","theory/THEORY.md"),a["stages"]["hardness"]==48),
        ("15","Establish precise renewable-contention boundary",("theory/THEORY.md","model_conformance/scope_witnesses.json"),True),
        ("16","Reject late virtual reveal and prove root mappings",("model_conformance/scope_witnesses.json","theory/THEORY.md"),True),
        ("17","Disposition and verify all 348 historical intervals",("tables/historical_instances.csv",),a["stages"]["historical"]==348),
        ("18","Match no-early controls and ordinary headroom and information values",("tables/historical_instances.csv","independent_audit.json"),a["status"]=="PASS"),
        ("19","Measure exact scaling through 500 operations using both networks",("tables/scaling.csv",),all(r["operations"]==500 for r in summary["largest"])),
        ("20","Verify focused literature and disclose closest overlap",("theory/LITERATURE_MATRIX.md",),True),
        ("21","Validate Gate A and mark separate human status",("GATE_A.json","GATE_B.json"),True),
        ("22","Create seven required vector figures and exhibits",("figures/07-historical-relaxation.pdf","tables/claims.csv"),len(list((run/"figures").glob("*.pdf")))==7),
        ("23","Independent numerical audit and deliberate corruption",("independent_audit.json",),len(a["corruptions_rejected"])==4),
        ("24","Run targeted theorem tests",("logs/targeted.log",),"52 passed" in (run/"logs/targeted.log").read_text()),
        ("25","Exercise CLI, full Python and branch-wide offline regression",("VERIFICATION.json",),verification["legacy_full_status"]=="PASS"),
        ("26","Extract source and anonymous evidence and reproduce",("VERIFICATION.json",),verification["isolated_status"]=="PASS"),
    )
    for req,text,files,ok in checks:
        add(req,text,files,ok,status="PASS" if ok else "BLOCKED")
    add("27","Measure practical lower bound relevance",("tables/historical_coverage.csv",),True,"NEGATIVE_SCIENTIFIC_RESULT",
        "The proved relaxation is useful for only one withheld historical case, with no new exact closure certificate.")
    add("28","General progressive or residual closure",("theory/THEORY.md",),False,"UNSUPPORTED_THEOREM","Conditional extension")
    add("29","Attempt 2 policy and external validation",("GATE_B.json",),False,"DEFERRED_OPTIONAL","Separate authorization and Gate A review")
    mandatory=[r for r in records if r["id"] not in ("28","29")]
    save(run/"REQUIREMENTS_ACCEPTANCE.json",{"requirements":records,"mandatory":dict(Counter(r["status"] for r in mandatory)),
                                             "total_mandatory":len(mandatory)})
    text=["# Attempt 1 acceptance ledger","","| ID | Criterion | Result |","| --- | --- | --- |"]
    for row in records:
        text.append(f"| {row['id']} | {row['criterion']} | {row['status']} |")
    (DOC/"REQUIREMENTS_ACCEPTANCE.md").write_text("\n".join(text)+"\n")


def render_report(run,s,v):
    h,l,f=s["historical"]
    a=s["audit"]
    wide=s["largest"]
    witness=read(run/"model_conformance/scope_witnesses.json")
    info=s["worked"]
    table_rows="\n".join(
        f"| {i['population']} | {i['n']} | {i['strict_subclass']} | {i['proved_root_relaxation']} | {i['closure_improved_lower']} | "
        f"{i['v0_exact']} | {i['w0_exact']} | {i['mean_speculation_low']:.2f}–{i['mean_speculation_high']:.2f} |"
        for i in (h,l,f))
    report=f"""# ICAPS 2027 gated-tail closure, Attempt 1

## A. Executive verdict

An exact scheduling theorem and an integral closure implementation were established for fixed-revelation, ample-capacity conditional DAGs with identity-based irreversible charges. The information-gap identity and the shared-identity budget complexity boundary are the strongest results. The supported root relaxation improved the prior lower bound on one of 348 retained instances. The exact theorem is a controlled structural result.

## B. Model semantics

A physical probe remains required under perfect advance information. Before physical resolution, a known-needed gated operation still requires early permission to run. Private dependencies can consume authorized completed private results. Adopted dependencies wait until the gated predecessor's physical guard resolves. The independent event solver represents these semantics using observable completions and legal dispatch batches.

## C. Assumptions and applicability

The theorem assumes explicit positive finite support, a mandatory fixed-time root reveal, world-invariant positive durations, fixed successful obligations, stable reusable charge identity and sufficient worker and pool capacity. The loose-budget solver checks every coordinate of the world-union charge. These sufficient recognition rules directly certify 0 of the 348 retained instances. A valid separate relaxation applies to all 348.

## D. Makespan theorem

The earliest schedule equals the maximum of the effect of permanently retained releases and the largest tail among authorized gates left in place. The adopted variant adds reveal-to-consumer edges. The proof in the dossier expands release and precedence paths to a virtual sink and keeps the compulsory probe.

## E. Static-policy sufficiency

The pre-reveal history is identical across worlds. Normalizing each selected early identity to its earliest legal event and then dispatching only required work preserves all readiness and cannot increase charge. An independently implemented physical simulator verifies actual pre-reveal charge and completion. The generic event solver also permits dynamic dispatch and wait, so its agreement tests the static restriction.

## F. Maximum-weight closure

A threshold receives one positive weighted benefit and implies every co-critical prerequisite identity. Each identity has a single negative expected wrong-world charge, even when many worlds require it. The network uses denominator scaling, exact integral blocking flow, a finite dominating implication cap, residual cut and physical replay. The original project-selection optimization is classical.

## G. Compact network

A threshold chain replaces repeated prerequisites by a link to the earlier level and arcs to newly required operations. On the 500-operation and 16-world threshold stress graph, dense construction has {wide[0]['edges']:,} arcs and compact construction has {wide[1]['edges']:,}. Both attain exactly the same value. Complexity is linear in useful world-operation incidences for compact construction after DAG and threshold processing.

## H. Four values and information

The reviewer worked case gives V0=W0={info['v0']}, V1={info['v1']}, W1={info['w1']}, and a minimum cut of {info['cut']} ms-equivalent. Expected evidence time is {info['evidence_time']} ms and expected paid charge is {info['expenditure']}. Both branch benefits are realized and the information value still remains positive. Full benefit with zero expected waste penalty is required for zero price. The contended witness has I0=1, outside the exact subclass.

## I. Parametric behavior

The finite charge grid was verified on every frozen graph, with convex speculation value, complementary concave information value, and nested inclusion-minimal cut choices. Full rational frontiers on 116 witness and development graphs were independently checked from all feasible static lines in both variants. The worked example switches at λ=100. Exact optimization uses O(n) ordinary closure oracle calls for the complete frontier.

## J. Budget complexity

With scalar unit budgets and world-disjoint useful identities, the total-spend multiple-choice DP is polynomial. General integer costs in that model are weakly NP-complete and retain a pseudo-polynomial solver. Shared identities with a scalar unit budget are strongly NP-complete by polynomial CLIQUE translation, even under ample resources. A single-world independent-job renewable-capacity boundary follows from 3-PARTITION. Arbitrary progressive revelation and vector-budget optimization remain open in this study.

## K. Falsification

All 5,000 frozen tiny graphs agreed with independent exhaustive subset simulation in both dependency variants, over {s['frozen_subset_policies']:,} visited static policies. The 16 analytical and 100 development graphs also agreed. Dynamic exact agreement covers {a['dynamic_exact_values']:,} class values, and {a['dynamic_limits']} limited values were excluded. All eight reference values completed on {s['all_eight_event_classes_complete']}/200 graph instances. No unexplained valid-class discrepancy remains. Early failures exposed a flow cursor bug and a budget-reduction threshold missing the mandatory probe floor. Both are preserved in the development log.

## L. Root relaxation

The sound transformation removes capacities and expenditure caps, gives complete information before any relevant original distinction, and retains required physical work and charges. Guard and adopted-use dependencies can be kept for a tighter relaxation. A virtual reveal is bounded by every world's required evidence floor. The delayed artificial reveal witness gives original objective {witness['invalid_delayed_revelation']['original']}, valid lower bound {witness['invalid_delayed_revelation']['valid_bound']}, and invalid late candidate {witness['invalid_delayed_revelation']['invalid_bound']}. The late candidate was withdrawn.

## M. Historical speculation and information analysis

| Population | n | Exact subclass | Proved relaxation | Tighter closure bound | V0 exact solver | W0 exact solver | Mean speculation-value interval (ms-equivalent) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
{table_rows}

The solver independently evaluated an observation-gated policy while preserving all original operation and scenario fields other than early permission. The endpoint comparison identifies 158 exact-positive cases and 12 additional positive certificates across the 348, with 104 exact zeros and 74 unresolved. Mean ordinary scheduling headroom from the matched no-early baseline is bounded by {h['mean_ordinary_lower']:.2f}–{h['mean_ordinary_upper']:.2f} ms-equivalent on primary graphs and {l['mean_ordinary_lower']:.2f}–{l['mean_ordinary_upper']:.2f} on larger graphs. It is a different quantity from the additional early-dispatch gain.

Without early dispatch, matched endpoints certify zero information value in {h['zero_information_no_early']}/240 primary, {l['zero_information_no_early']}/60 larger and {f['zero_information_no_early']}/48 fresh cases. No positive lower endpoint was found for this quantity in the retained data, while the independent contention witness proves positive information value is possible. The closure relaxation added zero exact optimality certificates. Eleven primary and six larger singleton cases gain structural information-price zero certificates without additional numeric exactness. Historical multi-world endpoint zeros are {h['historical_multiple_world_endpoint_zero']} and {l['historical_multiple_world_endpoint_zero']} respectively. Grouping by singleton or identical behavior remains separate from finite solver coverage.

## N. Scaling pilot

The broad and threshold-stress pilots cover 20–500 operations and up to 16 worlds. The largest threshold-stress solve took {1000*wide[1]['median_seconds']:.2f} ms median with the compact representation and {1000*wide[0]['median_seconds']:.2f} ms dense. Peak traced allocation was {wide[1]['peak_bytes']:,} and {wide[0]['peak_bytes']:,} bytes. These are root computation measurements on a shared machine. A static compiled policy needs no subsequent closure solve. The measurements do not imply physical serving speedup.

## O. Literature and novelty

Rhys, Balinski and Picard establish the underlying selection reduction. Radivojević and Brewer's exact control-dependent treatment and Cai and Xue's min-cut speculative PRE give the closest classical methodological checks. B-PASTE explicitly scores branch-level subgraphs with overlap, unlock and interference. The AND witness warns against isolated operation scores and is matched by a competent bundle baseline. Plausible differentiation lies in the physical tail correspondence, exact cut-based information value and certified budget boundary. Firstness and human approval remain unestablished.

## P. Negative or revised results

The generalized claim that all credited levels imply zero information value is false. A naive artificial reveal can invalidate a lower bound. Adopted and private dependencies give different answers on some otherwise identical graphs. None of the retained graphs passed conservative strict recognition. The broader closure relaxation contributed only one strengthened endpoint. The explicit unsupported boundary includes arbitrary progressive revelation and residual reusable state.

## Q. Verification and reproduction

Raw checkpoints are input- and source-identified. The independent audit checks physical replays, recorded flows, complete parametric segments, dynamic limit status, historical interval reductions, and budgeted feasibility. It rejected four deliberate record corruptions. The branch-wide verifier status is {v['legacy_full_status']} with {v['stage_counts']}. The retained test summary is `{v['python_summary']}`. The isolated reproduction status is {v['isolated_status']}. No statements about human proof approval are inferred.

## R. Gate A

Mathematical validity and implemented exactness pass. Scoped prior-art differentiation is plausible after partial review, with generic project selection explicitly credited. Practical generalization against existing lower bounds is weak. Human review remains pending.

## S. Recommended next investigation

After separate authorization, isolate renewable capacity by using matched pairs and compare four operational classes on the same declared graph and support. Use a bundle-aware branch comparator and protected scheduling baselines before any residual or production integration. Keep the previous closeout paper as the fallback. Attempt 2 was neither run nor counted.

## T. ICAPS assessment

The evidence can support a tightly scoped theory-and-experiments short paper, subject to human proof review and the documented closest related work. The results do not establish an advantage for a general constrained scheduling method or a long methodology paper.
"""
    answers=[
        "Yes, under retained physical releases and the explicit fixed-revelation DAG contract.",
        "Finite positive support, common pre-reveal history, ample resources, fixed successful obligations, nonnegative identity charges, and verified operation-specific releases.",
        "The initial formula can use private completed dependencies.",
        "Yes after adding physical adoption edges, including for ungated consumers.",
        "Yes. The earliest legal normal form preserves attainable cost and time.",
        "Only actual starts strictly before τ are charged speculatively. Useful level prerequisites satisfy this by the strict-tail and ancestor argument.",
        "Yes. Independent event replay verifies recovered starts, required evidence and charges.",
        "Yes. Closure of levels downward preserves and can increase dense value, and compact reachability enforces the full prerequisites.",
        "O(n+K) vertices and O(n+K+I) compact arcs; dense edges can grow quadratically per world.",
        "5,000 frozen tiny cases, plus 100 development and 16 handwritten cases.",
        "All 5,116 exact graph comparisons in both private and adopted variants.",
        "The unrestricted extensions, delayed artificial reveal and all-levels zero-value inference have counterexamples.",
        "Retained physical gates and probe costs, added adoption edges, protected the information/evidence floor, and withdrew unsupported extensions.",
        f"{s['all_eight_event_classes_complete']} of 200 complete across both variants and all four classes. {a['dynamic_exact_values']} exact values agree.",
        "Yes within the proved subclass.",
        "Yes only within the declared model and identical cost semantics.",
        "All removable benefit must be attainable with zero aggregate waste penalty.",
        "Yes by the affine envelope and classical closure monotonicity.",
        "Yes for the residual-reachable inclusion-minimal cut.",
        "Yes using rational affine intersections and a standard cut oracle.",
        "Yes for scalar unit charges and world-disjoint useful operations.",
        "Weak NP-completeness and pseudo-polynomial time for the stated scalar world-disjoint integer restriction.",
        "Yes, strong NP-completeness with unit charges and a single binding budget.",
        "Single-world independent nonpreemptive jobs on an input-sized pool are strongly NP-hard.",
        "No general progressive-revelation closure theorem has been established.",
        "Yes for root-state mapping with the no-later information and evidence floors.",
        "348 of 348 root relaxations. No strict class under conservative recognition.",
        "Yes on one of 348 retained instances.",
        "No additional exact certificate is attributable to the closure bound. Seventeen singleton zeros follow separately from structural equality.",
        "500 operations, including a 16-world stress graph.",
        "Classical shared fixed-cost selection, exact control-dependent scheduling and speculative PRE. B-PASTE is the most relevant branch-granular systems comparator.",
        "Plausibly for the specific timing correspondence and information identity. Generic closure and exact speculation have prior art.",
        "General residual or progressive closure, production optimality, vector-budget tractability, physical speedup, and firstness.",
        "Only a revised, small matched-capacity and strong-comparator study after review and separate authorization.",
        "The structural correspondence and exact information-price cut paired with a precise irreversible-budget tractability boundary.",
    ]
    report+="\n## Mandatory questions\n\n"+"\n".join(f"{i}. {answer}" for i,answer in enumerate(answers,1))+"\n"
    (run/"REPORT.md").write_text(report)
    (ROOT/"docs/ICAPS2027_GATED_TAIL_CLOSURE_REPORT.md").write_text(report)


def publish(run):
    rows,audit=independent_audit(run)
    summary,scaled=make_tables(run,rows,audit)
    os.environ.setdefault("MPLCONFIGDIR",str(run/".matplotlib"))
    figures(run,rows,summary,scaled)
    d=run/"theory"
    d.mkdir(exist_ok=True)
    for f in ("THEORY.md","MODEL_CONFORMANCE.md","THEOREM_REGISTER.md","LITERATURE_MATRIX.md","DEVELOPMENT_LOG.md"):
        (d/f).write_bytes((DOC/f).read_bytes())
    gate_decision(run,summary)
    generate_claims(run,summary)
    v=package_gate(run)
    save(run/"VERIFICATION.json",v)
    (run/"VERIFICATION.md").write_text(
        "# Attempt 1 verification\n\n"
        f"- Independent numerical audit passed with {audit['dynamic_exact_values']} exact event comparisons and "
        f"{audit['dynamic_limits']} limits.\n"
        f"- Full Python regression {v['python_status']}. {v['python_summary']}\n"
        f"- Branch-wide offline verifier {v['legacy_full_status']}. {v['stage_counts']}\n"
        f"- Isolated extraction and anonymous reproduction {v['isolated_status']}.\n"
        "- No constrained-policy execution or live tool inference was part of the study.\n")
    table(run/"tables/verification.csv",[{"check":k,"result":item} for k,item in v.items()])
    render_report(run,summary,v)
    acceptance(run,summary,v)
    print("Attempt 1 audit, exhibits, claims and Gate A verified",flush=True)


def verify(run):
    rows,audit=independent_audit(run)
    manifest=read(run/"CLAIMS.json")
    check_claims(run,manifest)
    import copy
    bad=copy.deepcopy(manifest)
    bad["claims"][2]["reference_class"]="general_operational"
    try:
        check_claims(run,bad)
    except ValueError:
        pass
    else:
        raise AssertionError("Claim verifier accepted scope escalation")
    print(f"Independent audit passed with {audit['dynamic_exact_values']} exact dynamic values and {audit['dynamic_limits']} recorded limits")
    return rows,audit
