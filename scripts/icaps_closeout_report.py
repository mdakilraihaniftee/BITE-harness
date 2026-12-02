#!/usr/bin/env python3
"""Generate the internal report and claims from validated closeout records."""

import csv
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import mean

from icaps_closeout import DOC, ROOT, TRACK_A, read
from openvlharness.parsec_vl.research.experiments import digest, save


def claims(run):
    study = read(run / "study_summary.json")
    audit = read(run / "independent-audit.json")
    admission = read(run / "admission_heldout/summary.json")
    portfolio = read(run / "portfolio_larger/summary.json")
    closure = read(run / "information_closure/summary.json")
    timing = read(run / "production_timing/summary.json")
    traces = read(run / "real_trace_audit/summary.json")
    source = ROOT / "openvlharness/parsec_vl/research/closeout.py"
    protocol = DOC / "analysis_protocol.json"
    data = []

    def claim(identifier, text, status, category, pop, baseline, effects, uncertainty, coverage, paths, assumptions,
              limitations, *, proof="measurement", units="count", operational_class="ADOPTED_DEPENDENCY"):
        items = []
        for path in paths:
            file = run / path
            items.append({"path": path, "sha256": digest(file.read_bytes())})
        data.append({
            "claim_id": identifier, "claim_text": text, "status": status, "evidence_category": category,
            "population": pop, "policy_class": operational_class,
            "objective": "Evidence-ready time + global charge penalty" if units == "ms-equivalent" else units,
            "units": units, "baseline": baseline, "effect_size": effects, "uncertainty_or_bound": uncertainty,
            "coverage": coverage, "source_identity": digest(source.read_bytes()), "manifest_identity": digest(protocol.read_bytes()),
            "raw_evidence": items, "verification": ["independent-audit.json"], "assumptions": assumptions,
            "limitations": limitations, "proof_class": proof,
        })

    claim("C01", "The scenario-wise union test exactly preserves declared fixed-obligation affordability.",
          "ESTABLISHED_WITHIN_DECLARED_SCOPE", "ANALYTICAL", "All eligible batches in the declared model",
          "Derivation by disjoint paid and incremental identities", {}, {}, {"coordinates": "global and every actor"},
          ["independent-audit.json"], ["fixed obligations; finite supported worlds; additive irreversible charges"],
          ["Operational recovery with alternative fulfillment requires additional hypotheses."], proof="formal")
    for item, label in zip(study["populations"], ("heldout","larger")):
        record = audit[label]
        claim(f"C02-{label}", "Exact and near-optimal nonanticipative certificates cover part of the designed population.",
              "SUPPORTED_EMPIRICAL_RESULT", "SYNTHETIC_BOUNDED", label, "Matched adopted operational reference",
              record["certificate_counts"], {"exact_tolerance_ms": 0, "near_ms": 100, "near_relative": .02},
              {"n": item["n"], "certificate_evaluations": item["n"]},
              [f"references_{label}/results.json","independent-audit.json","tables/instance_certificates.csv"],
              ["Attainable exact expectation", "valid lower bounds for adopted dependencies"],
              ["Designed host-declared graphs; original populations reused."], proof="deterministic_bound")
        claim(f"C03-{label}", "The matched perfect-information lower bound and feasible upper establish zero price in certified cases.",
              "ESTABLISHED_WITHIN_DECLARED_SCOPE", "SYNTHETIC_EXACT", label, "Same physical contract with advance world knowledge",
              {"zero": record["zero_price"], "positive": record["positive_price"]},
              {"zero_proof": "U_NA_equals_L_PI", "near_ms": 1}, {"n": item["n"], "joint_exact": record["verified_joint_exact"]},
              [f"references_{label}/results.json","tables/instance_certificates.csv","independent-audit.json"],
              ["Physical observation charges stay in both references.", "Complete weighted support and exact rational endpoints."],
              ["The unresolved rows retain bounds."], proof="matched_PI_lower_to_NA_feasible_upper")
    v = admission["views"]["trajectory_matched"]
    claim("C04", "Scenario-wise protection retained every affordable matched primary proposal; summed protection rejected affordable speculation.",
          "SUPPORTED_EMPIRICAL_RESULT", "SYNTHETIC_EXACT", "240 primary instances", "Matched mandatory-first incremental admission",
          {"scenario_wise": v["robust"], "summed": v["summed"]}, {"classification": "fixed-obligation union"},
          {"proposals": v["robust"]["proposals"], "safe": v["robust"]["TA"] + v["robust"]["FR"]},
          ["admission_heldout/summary.json","tables/admission_trajectory_matched.csv"],
          ["Common offer set, canonical incremental order, mandatory bypass"], ["Classification rates depend on the offered states."])
    claim("C05", "The frozen simple portfolio failed to beat the strongest constant on the reused larger cases.",
          "NEGATIVE_RESULT", "SYNTHETIC_EXACT", "60 larger instances", portfolio["best_constant"],
          {"gain": portfolio["improvement_over_best_constant"]},
          {"measurement": "weighted accumulated serialized deliberation"}, {"n": portfolio["n"], "development": 72},
          ["portfolio_selector.json","portfolio_larger/summary.json","portfolio_larger/results.json"],
          ["Selection used development only", "Measured host timing"], ["This rule family does not bound all metareasoning."],
          units="ms-equivalent")
    claim("C06", "Per-world affordable continuations can fail to form a strong recovery policy.",
          "ESTABLISHED_WITHIN_DECLARED_SCOPE", "SYNTHETIC_EXACT", "120 sequential Track D instances", "Independent per-world route viability",
          {"false_safe": len(closure["false_safe"])}, {"filter": "defined common information prefix"},
          {"proposals": closure["queries"], "independent_branch_certificates": audit["information_closure_branch_certificates"]},
          ["information_closure/summary.json","recovery/heldout/results.json"], ["Paid work completes before each decision"],
          ["The sufficient prefix is not necessary for arbitrary progressive information acquisition."],
          proof="strong_counterexample", operational_class="SEQUENTIAL_STRONG_RECOVERY")
    claim("C07", "Local selected-rollout fixture runs were slower on average and exhibit substantial timing variation.",
          "NEGATIVE_RESULT", "LOCAL_FIXTURE", "Paired controlled fixtures", "Protected base",
          {"answer_delta_ms": timing["answer_delta_mean_ms"]}, {"residual_ms": timing["unexplained_answer_delta_mean_ms"]},
          {"pairs": timing["n"]}, ["production_timing/summary.json"],
          ["Answer readiness measured on the shared fixture host"], ["Physical action identity and queue decomposition unavailable."],
          units="physical_ms", operational_class="LOCAL_FIXTURE")
    claim("C08", "The retained real detections expose calls and some cross-worker contention while the natural plan count is zero.",
          "SUPPORTED_EMPIRICAL_RESULT", "REAL_AGENT", "Retained benchmark investigations", "Offline trace analysis",
          {"suites": traces["by_suite"]}, {"pending": "recorded scheduler enqueue intervals only"},
          {"unique_examples": traces["unique_examples_across_suites"],
           "investigations": sum(r["investigations"] for r in traces["by_suite"])},
          ["real_trace_audit/summary.json"], ["No new inference was issued"], ["Semantic independence and counterfactual opportunities unknown."],
          operational_class="RECORDED_SERVICE_TRAJECTORY")
    if (run/"structural_generalization/summary.json").exists():
        fresh = read(run/"structural_generalization/summary.json")
        claim("C09", "The fresh designed controls show that ordinary scheduling can have positive headroom.",
              "SUPPORTED_EMPIRICAL_RESULT", "SYNTHETIC_BOUNDED", "48 fresh designed cases", "Protected base vs best feasible",
              {"no_speculation_n": sum(r["n"] for r in fresh["cell_averages"] if not r["speculation"])},
              {"cells": 24, "cluster_count": fresh["distinct_templates"]}, {"n": fresh["n"]},
              ["structural_generalization/summary.json","tables/fresh_factorial.csv"],
              ["Nominal factors measured by achieved ready width and overlap"],
              ["Small constructed cells and partial factor coupling."], proof="deterministic_bound", units="ms-equivalent")
    claim("C10", "Broad physical acceleration and novel general planning mechanisms remain unsupported.",
          "UNSUPPORTED", "HISTORICAL", "Scope of this closeout", "Strong generic alternatives",
          {}, {}, {"fixtures": timing["n"], "natural_plans": 0},
          ["production_timing/summary.json","real_trace_audit/summary.json"],
          ["General rollout, strong planning, safe admission and information value have prior art."],
          ["This study establishes measured scoped comparisons."], operational_class="SCOPE_LIMIT")
    manifest = {"schema": 1, "claims": data}
    validate_claims(run, manifest)
    save(run / "CLAIMS.json", manifest)
    return manifest


def validate_claims(run, manifest):
    expected = {"claim_id","claim_text","status","evidence_category","population","policy_class","objective",
                "baseline","effect_size","uncertainty_or_bound","coverage","source_identity","manifest_identity",
                "raw_evidence","verification","assumptions","limitations","proof_class","units"}
    seen = set()
    independent = read(run / "independent-audit.json")
    for row in manifest["claims"]:
        key = row["claim_id"]
        if not expected <= row.keys() or key in seen or not row["raw_evidence"] or not row["coverage"]:
            raise ValueError(f"Incomplete or repeated claim {key}")
        seen.add(key)
        for item in row["raw_evidence"]:
            file = run / item["path"]
            if not file.is_file() or digest(file.read_bytes()) != item["sha256"]:
                raise ValueError(f"Claim evidence mismatch: {key}")
        if key.startswith("C02-"):
            actual = independent[row["population"]]["certificate_counts"]
            if row["evidence_category"] != "SYNTHETIC_BOUNDED" or row["effect_size"] != actual:
                raise ValueError("Invalid certificate coverage claim")
        if key.startswith("C03-"):
            actual = independent[row["population"]]
            if (row["proof_class"] != "matched_PI_lower_to_NA_feasible_upper"
                    or row["effect_size"] != {"zero": actual["zero_price"], "positive": actual["positive_price"]}
                    or row["evidence_category"] != "SYNTHETIC_EXACT"):
                raise ValueError("Zero-price claim needs a matched PI lower endpoint")
        if key == "C04":
            source = read(run/"admission_heldout/summary.json")["views"]["trajectory_matched"]
            if row["effect_size"] != {"scenario_wise":source["robust"],"summed":source["summed"]} or row["coverage"]["proposals"] != source["robust"]["proposals"]:
                raise ValueError("Admission claim has wrong matching or denominator")
        if key in {"C05", "C07"} and row["status"] != "NEGATIVE_RESULT":
            raise ValueError("Negative outcome mislabeled")
        if key == "C07" and (row["evidence_category"],row["units"]) != ("LOCAL_FIXTURE","physical_ms"):
            raise ValueError("Physical timing must use measured fixture time")
        if key == "C08" and row["evidence_category"] != "REAL_AGENT":
            raise ValueError("Wrong provenance for natural traces")
        if key == "C10" and row["status"] != "UNSUPPORTED":
            raise ValueError("Unsupported physical or novelty claim promoted")


def report(run):
    study = read(run/"study_summary.json")
    h,l = study["populations"]
    retained = read(run/"historical_reanalysis/analysis/summary.json")
    old = read(run/"historical_reanalysis/correction_heldout.json")
    admission = read(run/"admission_heldout/summary.json")
    larger_admission = read(run/"admission_larger/summary.json")
    p = read(run/"portfolio_selector.json")
    hp = read(run/"portfolio_heldout/summary.json")
    lp = read(run/"portfolio_larger/summary.json")
    d = read(run/"information_closure/summary.json")
    t = read(run/"production_timing/summary.json")
    tr = read(run/"real_trace_audit/summary.json")
    fresh = read(run/"structural_generalization/summary.json")
    routes = read(run/"supplementary_route_study/summary.json")
    pre = read(run/"real_tools/preflight.json")
    runtime = read(TRACK_A/"runtime/analysis.json")
    prior = read(TRACK_A/"analysis/summary.json")
    test_tail = (run/"logs/final-regression.log").read_text().splitlines()[-1]
    validation = read(run/"independent-audit.json")
    rows = []
    with (run/"tables/instance_certificates.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    false = d["false_safe"][0]
    held = diagnosis = read(run/"historical_reanalysis/correction_heldout.json")["changed"]
    old_limits = ["pub-heldout-140","pub-heldout-200","pub-heldout-208"]
    fmt = lambda x: f"{x:,.2f}"
    summary = f"""# ICAPS 2027 final closeout

## A. Executive verdict

The evidence supports an ICAPS main-track short paper about admission and certified headroom in host-declared, budget-constrained speculative scheduling. The primary population has 221 exact adopted objective certificates, including 220 completed adopted solves. The 60 larger instances have 34 exact and 19 additional near-optimal certificates. All 34 exact larger certificates also establish zero value of advance world information under the matched physical contract. The development-selected policy portfolio did not improve the strongest larger constant after measured deliberation.

## B. Research context

PARSEC-VL depends on host-declared operations, evidence identity, resource capacities and irreversible per-actor and global tool charges. Track A retains the original fixed-obligation scheduling model. Track D examines sequential recovery with alternative fulfillment. Generic same-information rollout and strong bounds accounted for prior algorithmic improvements. The present work focuses on scope, valid references and reproducible comparisons.

## C. Corrections

The original aggregator omitted the three newly completed adopted exact upper values. The corrected best-known primary mean changed from {fmt(old['old_mean'])} to {fmt(old['new_mean'])} ms-equivalent. Mean achievable headroom increased to {fmt(h['mean_achievable_headroom'])} ms-equivalent. The updated instances are {', '.join(x['name'] for x in held)}. The earlier base reference-limit instances were {', '.join(old_limits)}. The sets are disjoint and the historical primary base classifications remain unchanged. The exact-reference unit checks exclude restricted, private, clairvoyant, incomplete and sampled values from the adopted upper portfolio.

## D. Exact references

For nonanticipative values the upper policy uses only observable histories. Exact expectation uses the manifest weights, every supported world and the same timing, adoption, objective and budget semantics. The known-world class retains required observations and charges. It differs from the broader historical private per-world relaxation. The complete shared-root and private nonanticipative bounds are used for adopted nonanticipative lower values. Rational bound endpoints provide equality with zero tolerance. The near certificate requires both 100 ms-equivalent and 2% of feasible upper value.

## E. Larger certificates

Independent replay verifies legal events, exact physical charges, mandatory completion, resource occupancy and common decisions at identical observable states for every larger row. The first replay reconstructed only 32 exact and 19 near certificates, with two historical near certificates also outside the first replay threshold. Targeted longer-policy evaluation recovered the omitted feasible upper values. The final replay has 34 exact, 19 additional near and 7 valid wider gaps. The protected base itself has {l['base_EXACT_BOUND_MATCH']} exact ties and {l['base_NEAR_OPTIMAL_CERTIFICATE']} additional near certificates.

## F. Price of uncertainty

| Population | NA exact | PI exact | Joint exact | Proven zero | Near-zero upper only | Positive lower | Unresolved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | {h['na_exact']} | {h['pi_exact']} | {h['joint_exact']} | {h['PROVEN_ZERO']} | {h['NEAR_ZERO_UPPER']} | {h['POSITIVE_LOWER']} | {h['UNRESOLVED']} |
| Larger | {l['na_exact']} | {l['pi_exact']} | {l['joint_exact']} | {l['PROVEN_ZERO']} | {l['NEAR_ZERO_UPPER']} | {l['POSITIVE_LOWER']} | {l['UNRESOLVED']} |

The mean price interval is [{fmt(h['mean_price_lower'])}, {fmt(h['mean_price_upper'])}] ms-equivalent on the primary population and [{fmt(l['mean_price_lower'])}, {fmt(l['mean_price_upper'])}] ms-equivalent on the larger set. Zero means advance knowledge adds no value in the declared operational class. It is compatible with required probe execution. An NA-only lower bound provides no valid PI equality criterion. Achievable nonanticipative improvement exceeds the full information upper bound on {study['associations']['heldout']['operational_headroom_exceeds_information']}/240 primary and {study['associations']['larger']['operational_headroom_exceeds_information']}/60 larger instances. Six covered witness properties include zero, positive price, small policy gap alongside a larger information gap, invalid use of NA-only bounds, timing observation and required physical probe cost.

## G. Admission

The primary archive reports 2,387 states and 8,578 proposals, of which 6,976 are affordable. Replay matched per-state archived classifications on all 240 parameterizations. The trajectory-matched scenario-wise rule accepted all 6,976 affordable and zero unsafe proposals. Summed protection safely accepted {admission['views']['trajectory_matched']['summed']['TA']:,} and rejected {admission['views']['trajectory_matched']['summed']['FR']:,} affordable offers. In 5,628 summed-invariant proposals it rejected zero affordable offers. On its own reached states, the common summed classifier rejected 1,327 affordable proposals out of 7,660 eligible proposals. The historical common classifier applied summed reserves to mandatory actions in states outside the summed invariant. All 264 affected mandatory-only offers pass the actual mandatory bypass. Larger archive-state aggregates match in {larger_admission['archive_matched_instances']}/60 cases. Eight deadline-sensitive cases use separately labeled replay records.

Gamma 3 was the smallest historical multiplier with zero unsafe development admissions. INTENT uses an immediate affordability check and a learned expectation of remaining spend. The comparator is a finite-support adaptation. Its modeled affordability violations concern future obligations, while actual dispatches remain subject to the hard cap.

## H. Online portfolio and headroom

Evaluated {p['n']} development cases, including 12 independently seeded larger cases, and froze the selector before the evaluation. It uses selected 8 ms rollout through 12 operations and canonical protected priority above 12. The candidate family was motivated by the historical comparison. The archived fixed-list arm chooses a best order with full instance evaluation. It is a quality reference.

| Comparison with protected base | Primary ms-equivalent | Larger ms-equivalent |
| --- | ---: | ---: |
| Best known feasible, historical corrected | {fmt(h['mean_achievable_headroom'])} | {fmt(l['mean_achievable_headroom'])} |
| Valid upper bound on attainable base improvement | {fmt(h['mean_certified_headroom'])} | {fmt(l['mean_certified_headroom'])} |
| Archived bounded rollout | {fmt(h['mean_bounded_rollout_gain'])} | {fmt(l['mean_bounded_rollout_gain'])} |
| Archived bounded rollout including measured serial planning | {fmt(h['mean_bounded_rollout_serialized_gain_archived'])} | {fmt(l['mean_bounded_rollout_serialized_gain_archived'])} |
| Generous offline rollout | {fmt(h['mean_offline_gain'])} | {fmt(l['mean_offline_gain'])} |
| Frozen portfolio including serial planning | {fmt(h['mean_portfolio_serialized_gain'])} | {fmt(l['mean_portfolio_serialized_gain'])} |

The primary selector chooses rollout on all 240 cases, tying the strongest constant operationally and incurring a tiny selection cost. On the larger set, it is {fmt(-lp['improvement_over_best_constant'])} ms-equivalent worse than always lookahead after serialized computation. The instance-level hindsight ceilings over the five online arms are {fmt(hp['portfolio_gap_to_hindsight'])} and {fmt(lp['portfolio_gap_to_hindsight'])} ms-equivalent better than the selector. They apply only to this menu of complete policies. Shared-host clock interference and deadline sensitivity limit timing transfer.

## I. Structural and template variation

The historical populations contain {h['template_count']} and {l['template_count']} exact layout signatures. The larger meaningful gains occur on {l['meaningful_historical_gain']}/60 instances across {len(study['associations']['larger']['meaningful_template_counts'])} templates. Primary rank associations with achievable headroom are approximately +0.57 for ready width, +0.56 for size and −0.49 for mandatory-set overlap. Resampling keeps comparisons paired by template. Cluster intervals describe sensitivity across the evaluated layouts. The raw per-template and size tables retain solver limits, admission counts, rollout and portfolio effects.

## J. Information closure

The prescribed fixed-prefix witness succeeds at {d['roots']['INFORMATION_CLOSED_WITNESS_FOUND']}/120 roots and at {d['post_proposal_branches']['INFORMATION_CLOSED_WITNESS_FOUND']:,} of 2,327 supported legal post-proposal observation branches. The single independent per-world false-safe example is {false['name']}, with an initially unpaid proposal for r0. When r0 fails, worlds 0 and 1 remain grouped. Individually, world 0 can pay for r2, r7 and q after r0, and world 1 can pay for r3, r6 and q. Both use the five-charge budget. Trying r2 first on the shared failure branch spends two even when it fails in world 1. Trying r3 then q leaves only two charges, below the three still needed on world 0. The fixed probe also lacks a common eligible prerequisite at that successor state. The root remains robustly recoverable through a different sequence. One case explains this mechanism and cannot establish why errors are rare across new populations.

## K. Track D corrections

State validation now precedes terminal solving and certificate verification. A paid state must use declared unique operations, respect all budgets, admit a legal completion order, and carry the complete observation-equivalence class implied by paid outcomes. The explicit per-world relaxation still permits a singleton by construction. Operational optimization retains unresolved candidate status unless its unavoidable action cost is dominated by a certified incumbent. The 30 analytical workloads, 120 held-out instances and all 2,202 admission labels reproduce the historical classifications and operational objective values.

## L. Fresh structural study

The prospectively frozen factorial has 48 instances in 24 cells with {fresh['distinct_templates']} distinct measured signatures. {fresh['exact_adopted']} exact adopted solves, {fresh['exact_pi']} exact PI endpoint matches and {fresh['zero_price_certificate']} zero-price certificates were obtained. Headroom remained in controls without speculative operations. High-overlap controls in this generator had more mean headroom than low-overlap controls. This reverses the historical association and shows dependence on construction and ordinary scheduling choices. Achieved ready width is partly coupled to guard and overlap structure. The portfolio did not beat always base in serialized objective on the fresh set. Timings were gathered on a shared host and the structural conclusions use the modeled operational values.

## M. Production interpretation

The runtime archive contains {runtime['noise']['n'] if 'n' in runtime['noise'] else len(runtime['same_policy_pairs'])} same-policy repetitions grouped as timing pairs. Among {t['n']} selected-versus-protected pairs, {t['equal']['modeled_evidence_time_equal']} agree in modeled evidence time, {t['equal']['modeled_dispatches_equal']} agree in complete modeled dispatch sequence and {t['equal']['physical_charge_equal']} agree in measured charge. The selected policy is {fmt(t['answer_delta_mean_ms'])} ms slower on mean observed answer time. Its measured planning difference is {fmt(t['planning_delta_mean_ms'])} ms and the mean residual is {fmt(t['unexplained_answer_delta_mean_ms'])} ms. Physical schedule and adoption identity are unavailable for this comparison. Equal modeled evidence time alone does not establish equal charge-inclusive objective. The study establishes no physical acceleration.

## N. Real downstream evidence

The offline audit covers {sum(s['investigations'] for s in tr['by_suite'])} retained investigations across {tr['unique_examples_across_suites']} distinct official examples and 33 benchmark identifiers. The 12 two-worker investigations add 12 running cross-worker overlaps, one simultaneous enqueue-pending pair and 22 overlaps between a queued request and work in the same pool. All runs recorded zero natural action plans and zero advanced plan scheduler decisions. Queue authorization before enqueue and shared-budget contention remain unobserved. Recent logs expose 176 Serper backend starts across the three named suites, with account-level residual allowance unverified. The fixed six-plan offline preflight validates the {pre['declared_max_calls']}-dispatch cap with {pre['executed_calls']} executed calls. The active environment did not expose a working NVIDIA driver for validation. Specific fixed-plan backend permission and readiness were unestablished. No new model inference, physical tool calls or dataset downloads were issued.

## O. Literature and scope

The attached literature matrix covers strong contingent planning, stochastic-programming information value, decision-dependent discovery, flexible project scheduling and speculative serving. The INTENT comparison is an adaptation with mandatory handling and scenario-wise budget accounting. Route-aware comparison follows the established separation of route selection and sequencing. On {routes['exact_comparisons']} robust Track D instances it reduces combined policy mean relative regret from {100*routes['combined']['greedy_mean_regret']:.2f}% to {100*routes['combined']['mean_regret']:.2f}%.

## P. Scientific contribution

The scoped affordability characterization, carefully matched admission comparisons and finite-support price certificates identify different bottlenecks. The larger cases exhibit additional scheduling opportunity even when knowing the world would add zero value. The small and low-width cases more often offer limited improvement or lose after deliberation, and wider cases still need comparison against strong cheap policies. Frozen controls show effects depend on graph topology and workload.

## Q. Limitations

The historical populations are reused by this closeout. Fresh cells have two parameterizations per factor combination and deliberate coupling. The initial archive lacked byte-identical execution source for three Track A files. Their recorded hashes and nearest delivered versions are preserved. Corrected reductions have separate identities. The Track D exact operational analysis is single-worker. Natural model plans and physical acceleration remain unsupported. A previously exposed credential fragment requires owner-side rotation. The reproduction package contains no environment credentials.

## R. Reproducibility

Run the shared offline closeout CLI with the frozen inputs and a new output path to execute the study. Run the verify tier on this run for independent checkpoint, policy replay, numerical and exhibit checks. See the reproducibility document and package checklist. Final Python regression transcript reports `{test_tail}`. The independent reduction audited {validation['heldout']['proposals_checked']+validation['larger']['proposals_checked']:,} shared and policy-reachable proposals and {validation['information_closure_branch_certificates']:,} branch certificates.

## S. Future method

The roadmap preserves joint observation-adaptive allocation under shared irreversible budgets as a separate question. It starts from host-declared exposure, analytic counterexamples and exact two-declaration comparison. Strong route-aware and decomposed baselines must precede specialization.

## T. Recommendation

Proceed with a narrowly scoped empirical/modeling short paper after human author review of the factual evidence and the conference checks. The current data do not justify a new general scheduling method or a long methodology paper.
"""
    questions = [
        "The upper aggregation, state validation, exact status propagation and guarded no-speculation statistic were corrected and tested.",
        "The historical primary base classification counts were unchanged.",
        f"{h['na_exact_solver']} completed exact solves plus one equality certificate establish {h['na_exact']} exact values.",
        f"{h['joint_exact']} primary cases have both values exact, including all 220 solver-exact rows.",
        f"{l['na_exact']} larger cases have exact nonanticipative values.",
        f"{l['certificate_NEAR_OPTIMAL_CERTIFICATE']} more larger cases pass the near-optimal threshold.",
        f"{h['PROVEN_ZERO']} primary and {l['PROVEN_ZERO']} larger cases have zero-price certificates.",
        f"{h['n']-h['joint_exact']} primary and {l['n']-l['joint_exact']} larger cases retain bounded information values.",
        "The supported world set, observations, adoption, budgets, objective, renewable capacities and exact expectation match. Each lower bound is valid in its own reference class.",
        f"Mean achievable base headroom is {fmt(h['mean_achievable_headroom'])} primary and {fmt(l['mean_achievable_headroom'])} larger ms-equivalent.",
        f"Historical bounded rollout recovers {fmt(h['mean_bounded_rollout_gain'])} and {fmt(l['mean_bounded_rollout_gain'])} ms-equivalent.",
        f"Generous offline rollout recovers {fmt(h['mean_offline_gain'])} and {fmt(l['mean_offline_gain'])} ms-equivalent.",
        "The selected primary rule reduces to always rollout. On the larger set it loses to always lookahead. On fresh cases it loses to always base.",
        "The portfolio retains improvement over protected base on the reused primary and larger means with serialized costs. It remains behind the strongest constant on larger and fresh cases.",
        "The matched scenario-wise comparison preserves the safety and permissiveness finding in the fixed-obligation class.",
        "All 264 primary mandatory-only rejections were outside the summed invariant and passed mandatory bypass.",
        "The observed false-safe successor lacks the common-probe witness. The mechanism explains that case. Broader prevalence remains unknown.",
        "The tested supported state and solver-limit defects are corrected. All historical Track D values and labels conform.",
        "Fresh controls reproduce size effects and retain ordinary scheduling headroom. Overlap changes direction, and the portfolio fails against the strongest fresh constant.",
        "Some small and narrow cases benefit operationally. Many ties lose after paying planning cost.",
        "Larger and wider instances with observable scheduling choices can admit larger offline improvement. Strong cheap and serialized comparisons remain decisive.",
        "Retained model and ordinary tool trajectories, local fixed-plan fixtures and offline real-tool preflight were exercised. Natural action plan scheduling was absent.",
        "The closeout found no demonstrated physical acceleration.",
        "General rollout novelty, specialized-bound superiority, robust advantage over strong route-aware comparators and automatic end-to-end speedup remain unsupported.",
        "The strongest contribution combines exact affordability, fair policy comparison and a measured operational versus information-gap decomposition.",
        "Claim the declared fixed-obligation theorem and report finite-support certificates and negative policy results with denominators.",
        "Avoid broad novelty, natural-agent, universal safety, physical speedup and population-wide generalization claims.",
        "After submission, investigate trained or hand-declared concurrent workflows under an exact joint observation-adaptive reference and strong decomposed baselines.",
        "The enumerated publication-critical offline experiments executed with independent checks. Authorization-dependent external evidence remained unavailable.",
        "The scoped evidence is suitable to recommend a short-paper submission, subject to human review and authorship requirements.",
    ]
    summary += "\n## Mandatory questions and evidence\n\n" + "\n".join(f"{i+1}. {q}" for i,q in enumerate(questions)) + "\n"
    (run/"REPORT.md").write_text(summary)
    (ROOT/"docs/ICAPS2027_FINAL_CLOSEOUT_REPORT.md").write_text(summary)
    advisor = f"""# Internal advisor brief

The proposed four-page planning paper studies irreversible tool costs on host-declared contingent graphs. Scenario-wise admission exactly preserves fixed obligations in every supported world. On the primary dataset it accepted all 6,976 affordable matched offers and rejected all 1,602 unaffordable offers. The conservative trajectory rule still rejected 1,084 affordable speculative offers after mandatory bypass was restored.

There are 221 primary exact adopted certificates and 34 exact larger certificates. Every exact larger certificate also matches the perfect-information lower value. Larger achievable mean headroom is {fmt(l['mean_achievable_headroom'])} ms-equivalent, compared with {fmt(h['mean_achievable_headroom'])} for the primary cases. Cheap scheduling remains competitive. The frozen selector loses to the best larger constant, and combined route-aware greedy nearly eliminates average sequential recovery regret.

Center the paper on the model, the admission comparison, and the split between scheduling and information gaps. Use the fresh controls and corrected route comparison as supplementary boundary evidence. Limit practical conclusions to declared scheduling and recorded execution. The retained natural traces yield zero plans, and local fixture timing supplies no demonstrated physical speedup.

The authors should review the proof notes, scope and final artifact identities before drafting. Related value-of-information and strong planning techniques are established. The contribution is the empirical characterization in this contract.
"""
    (DOC/"ADVISOR_EVIDENCE.md").write_text(advisor)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("component", choices=("claims","report","all"))
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    if args.component in ("claims","all"):
        claims(args.run)
    if args.component in ("report","all"):
        report(args.run)
