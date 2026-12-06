"""Write the Additional Phase 3 run-directory manifests (task Sections 182-183).

    python scripts/capacity3_manifests.py RUN_DIR

Reads only frozen run results (NUMBERS_FREEZE.json, stage results, preregistration) and the retained Phase 2
historical records; computes nothing scientific beyond counting. Writes into RUN_DIR:

    theorem-register.json, literature-matrix.json, CLAIMS.json, REQUIREMENTS_ACCEPTANCE.json, instances/W*.json,
    source-identity.json, manifest.json, audits/historical_counts.json, certificates/W01_*.json,
    raw/INDEX.json

and renders docs/icaps2027/capacity_phase3/THEOREM_REGISTER.md and ASSUMPTION_LEDGER.md from the register so that
the JSON and the documentation cannot drift.
"""

import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
P2 = ROOT / "outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3"
DOCS = ROOT / "docs/icaps2027/capacity_phase3"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, default=str) + "\n")


def q(x):
    if x is None:
        return None
    if isinstance(x, str) and "inf" in x:
        return None
    return Q(x)


# ---------------------------------------------------------------- assumptions
ASSUMPTIONS = [
    ("A1", "Explicit finite world support with positive rational masses; rational durations, releases, demands, "
           "capacities, charges and deadlines", ["all"], "model validation; Fraction arithmetic"),
    ("A2", "Only backbone identities are informative; discretionary identities are noninformative",
     ["T3.2", "T3.3", "T3.4", "T3.5"], "engine and checker reject with UNSUPPORTED_INFORMATIVE_DISCRETIONARY"),
    ("A3", "Backbone durations and outcomes do not depend on start times", ["T3.2", "T3.4"],
     "UNSUPPORTED_START_DEPENDENT_OBSERVATION"),
    ("A4", "Backbone releases are world-invariant and there are no public releases", ["T3.2", "T3.3"],
     "UNSUPPORTED_WORLD_DEPENDENT_RELEASE / UNSUPPORTED_PUBLIC_RELEASE"),
    ("A5", "Dispatch is TIMED or LOCAL_COMPLETION_EVENT under the post-observation convention (evidence completing at t "
           "is usable at t); INFORMATION_EVENT dispatch unsupported", ["T3.2", "T3.4", "references"],
     "explicit rejection"),
    ("A6", "Constant renewable capacities; non-negative demands and charges; irreversible per-world budgets; regular "
           "objectives (expected E[T + lambda c], robust max T)", ["T3.1", "T3.7", "T3.8", "T3.9"],
     "validation; objective contract (capacity_objective.validate)"),
    ("A7", "Identities with positive demand on a pool have positive duration", ["T3.1"],
     "NOT ENFORCED by engine or checker in r2; holds in every Phase 3 population (0 violations, audit); "
     "guard is Phase 4 task P0-1"),
    ("A8", "Symbolic checks hold only on the enumerated bounded structures and parameter boxes", ["V-checks"],
     "reported as BOUNDED_VERIFICATION"),
    ("A9", "Exact original references are exact only within reference_states=400000 and reference_seconds=30 and "
           "the supported contract", ["X10", "B4", "OPT comparisons"], "LIMIT rows excluded from exact counts"),
]

# ---------------------------------------------------------------- theorems
# (id, statement, status, scope, proof, assumptions, independent evidence, prior art / novelty)
THEOREMS = [
    ("T3.1", "Resource-order deduction: if i, j are PRESENT in w, LATEST(w,i) <= q_i, EARLIEST(w,j) >= e_j and some pool "
             "has a_ir + a_jr > k_r, then q_i < e_j + p_w(j) (<= when the earliest fact is strict) implies that every "
             "original policy meeting D completes i before j starts in w (ORDER), with ORDER_EARLIEST, ORDER_LATEST "
             "and ORDER_CYCLE consequences",
     "THEOREM", "A1-A7", "RESOURCE_ORDER_PROOF.md", ["A1", "A6", "A7"],
     "checker re-derivation; regression tests (valid and invalid order)", "ESTABLISHED (detectable precedence; Vilim 2004; BLN 2001)"),
    ("T3.2", "Conditioned separation: for every original policy meeting D, the first distinction time of w and v is at "
             "least min over distinguishing backbone observations h of max(E_wh, E_vh) + min(p_w(h), p_v(h)), strict "
             "when every chosen earliest fact is strict; +infinity when no backbone observation distinguishes "
             "(permanent indistinguishability)",
     "THEOREM", "A1-A5", "CONDITIONED_SEPARATION_PROOF.md", ["A1", "A2", "A3", "A4", "A5"],
     "checker; W01 1->3; symbolic V-sep (bounded)", "SPECIALIZATION of conditional-temporal reasoning; capacity coupling not found"),
    ("T3.3", "Progressive closure SEP(w,v) >= min(SEP(w,u), SEP(u,v))", "THEOREM", "A1-A5",
     "CONDITIONED_SEPARATION_PROOF.md#4", ["A1"], "checker", "ELEMENTARY (ultrametric property of first-difference times)"),
    ("T3.4", "Resource-induced acquisition forcing: if PRESENT(v,o), LATEST(v,o) <= x and SEP(w,v) >= d with x < d "
             "(x <= d when the separation fact is strict), then every original policy meeting D executes o in w no "
             "later than x; if o is illegal in w, no policy meets D",
     "THEOREM", "A1-A6", "ACQUISITION_FORCING_PROOF.md", ["A1", "A2", "A3", "A5", "A6"],
     "fixed-deadline charge reference (W01: K forced in B at (3,4)); checker; regression", "NONE FOUND (targeted search)"),
    ("T3.5", "Soundness of iterated information-capacity propagation (inductive invariant; acyclic proof DAG)",
     "THEOREM", "A1-A7", "INFORMATION_CAPACITY_FEEDBACK.md", ["A1", "A2", "A3", "A4", "A5", "A6", "A7"],
     "circular-deduction corruption rejected; 0 cut INVALID verdicts", "framework standard (constraint propagation)"),
    ("T3.6", "Finite convergence of level-E iteration on rational data", "PROPOSITION", "A1",
     "INFORMATION_CAPACITY_FEEDBACK.md#4", ["A1"], "max observed rounds 6 < cap 20", "standard lattice argument"),
    ("T3.7", "Parametric deadline-acquisition implications and deadline-charge conflicts over the certified interval "
             "[0,hi) of a proof cone", "THEOREM", "A1-A6", "JOINT_DEADLINE_CHARGE_THEORY.md",
     ["A1", "A2", "A3", "A5", "A6"], "semantic cut validation (0 INVALID); strict-boundary regression",
     "NONE FOUND as a class (combines logic-based Benders/nogood style with information semantics)"),
    ("T3.8", "The Phase 3 expected master with valid floors, conflicts and implications is a lower bound on the "
             "original expected optimum (X7, X8, X9 <= OPT)", "THEOREM", "A1-A6", "EXPECTED_COUPLING_RELAXATION.md",
     ["A1", "A6"], "0 violations against exact optima in all populations", "NONE FOUND (expected bounds from world-subset deadline-charge cuts)"),
    ("T3.9", "Restricted-support scenario-group packing (X10 <= OPT), baseline-subtracted form", "THEOREM", "A1, A6, A9",
     "SCENARIO_GROUP_BOUNDS.md", ["A1", "A6", "A9"], "normalization and double-count regressions",
     "SPECIALIZATION of known scenario-grouping bounds (Sandikci et al. 2013; Ryan et al. 2020)"),
    ("T3.10", "Three-operation witness W01: X6 = 6 < OPT = 19/3 and LD = LE = 19/3", "THEOREM (analytical)", "W01",
     "ANALYTICAL_WITNESSES.md", ["A1"], "exact reference; replayed policies; regression", "new witness"),
    ("T3.11", "lambda-transition of W01 at lambda = 1/2 (closed-form OPT(lambda))", "THEOREM (analytical)", "W01",
     "ANALYTICAL_WITNESSES.md#2", ["A1"], "lambda sweep 10/10 agree with closed form", "new witness"),
    ("T3.12", "Certificate soundness of capacity_conditioned_check relative to T3.1-T3.7", "THEOREM (relative)",
     "A1-A7", "CERTIFICATE_SOUNDNESS.md", ["A1", "A7"], "88/88 corruptions detected", "certificate format new; method standard"),
    ("T3.13", "Polynomial cost per propagation round; pseudo-polynomial round bound", "PROPOSITION", "A1",
     "COMPLEXITY.md", ["A1"], "scaling population", "standard"),
    ("N3.1", "Observation delay does not imply additional acquisition (W02)", "COUNTEREXAMPLE", "W02",
     "ANALYTICAL_WITNESSES.md", [], "exact reference", "-"),
    ("N3.2", "Deadline-only pair coupling misses the charge coupling (W24)", "COUNTEREXAMPLE", "W24",
     "ANALYTICAL_WITNESSES.md", [], "exact reference", "-"),
    ("N3.3", "Strict local-event dispatch: optional zero-charge identities create dispatch epochs (W22)",
     "COUNTEREXAMPLE", "W22", "PHASE2_CORRECTNESS_REPAIRS.md (C-3)", [], "verified policy 11 vs claimed 12", "-"),
    ("N3.4", "Nonpreemptive packing obstruction not captured by acquisition reasoning (W25)", "COUNTEREXAMPLE", "W25",
     "ANALYTICAL_WITNESSES.md", [], "exact reference", "-"),
    ("N3.5", "Ambiguous resource order: no single deduction certifies the forced purchase (W23/W23b)",
     "COUNTEREXAMPLE", "W23, W23b", "ANALYTICAL_WITNESSES.md", [], "exact reference", "-"),
    ("O3.1", "LE is exact for the expected relaxation hierarchy", "REFUTED", "-", "GAP_DIAGNOSIS.md", [],
     "W18 needs E; W23 needs groups; 7 substantive gaps unchanged", "-"),
    ("V3.*", "Symbolic falsification checks of T3.2/T3.4/T3.7 and the group arithmetic on bounded structures",
     "BOUNDED_VERIFICATION", "A8", "PARAMETER_SYMBOLIC_VERIFICATION.md", ["A8"],
     "199 UNSAT, 17 vacuous, 0 SAT on 24 structures; V19 UNSAT for m = 3, 4; controls SAT on 48 of 49 non-vacuous "
     "instances (W23b equality control UNSAT: no power there)", "-"),
    ("CJ3.1", "Conditioned roots admit a finite candidate characterization analogous to Theorem P", "CONJECTURE",
     "-", "COMPLEXITY.md#7", [], "none (open)", "-"),
    ("CJ3.2", "A nonpreemptive capacity cut beyond energetic reasoning closes the remaining TIMED deadline-infeasible "
              "gaps (flex-034, -070, -106)", "CONJECTURE (untested)", "-", "GAP_DIAGNOSIS.md", [], "none", "-"),
    ("P.inherited", "Theorem P (Phase 2): finite scalar candidates and root attainment for the normalized windows "
                    "relaxation", "THEOREM (inherited, unchanged)", "Phase 2 contract",
     "../capacity_phase2/PARAMETRIC_CANDIDATE_PROOF.md", [], "Phase 2 evidence; certificate checker repaired (C-1)",
     "SPECIALIZATION (Carlier et al. 2025, uniform shift)"),
]

# ---------------------------------------------------------------- literature
LITERATURE = [
    ("Vilim 2004, CPAIOR, LNCS 3011, doi:10.1007/978-3-540-24664-0_23", "disjunctive reasoning", "ABSTRACT",
     "detectable precedences, not-first/not-last in O(n log n)", "T3.1 is this rule restated for conditioned queries",
     "ESTABLISHED: not claimed"),
    ("Vilim, Bartak, Cepek 2005, Constraints 10:403-425, doi:10.1007/s10601-005-2814-0", "optional activities",
     "ABSTRACT", "unary filtering extended to optional activities", "presence is decided by the solver, not revealed by "
     "observations", "related; different presence semantics"),
    ("Baptiste, Le Pape, Nuijten 1999/2001", "energetic reasoning", "SECONDARY x3",
     "relevant-interval characterization; adjustments", "energetic checks inside the engine (ENERGETIC, SHAVE)",
     "ESTABLISHED: used"),
    ("Martin, Shmoys 1996, IPCO, LNCS 1084, doi:10.1007/3-540-61310-2_29", "shaving / lower bounds", "ABSTRACT",
     "lower-bounding procedures in branch and bound; commonly cited for shaving (term not confirmed in abstract)",
     "level-E SHAVE is a shaving test", "ESTABLISHED technique"),
    ("Hooker, Ottosson 2003, Math. Prog. 96:33-60, doi:10.1007/s10107-003-0375-9", "logic-based Benders",
     "ABSTRACT", "inference-dual cuts from subproblem proofs", "the expected master with engine conflicts/implications "
     "has this architecture", "ESTABLISHED architecture: our cuts' content is the contribution"),
    ("Schutt et al. 2011 (lazy clause generation, cumulative explanations)", "nogood learning", "metadata",
     "explanations of cumulative overloads", "conflict cores are explanations over deadline coordinates of worlds",
     "analogue"),
    ("Goel, Grossmann 2006, Math. Prog. 108:355-394, doi:10.1007/s10107-006-0715-7", "decision-dependent uncertainty",
     "ABSTRACT", "disjunctive formulation; conditional nonanticipativity; Lagrangian B&B",
     "separation is decision-dependent in our model", "related; no capacity-induced forcing rule"),
    ("Sandikci, Kong, Schaefer 2013, Math. Prog. 138:253-272, doi:10.1007/s10107-012-0526-y", "scenario grouping",
     "ABSTRACT (search-verified)", "hierarchy of group-subproblem bounds", "X10 is a specialization", "EQUIVALENT in kind: not claimed"),
    ("Ryan et al. 2020, INFORMS J. Comput. 32(3):805-821, doi:10.1287/ijoc.2019.0924", "scenario grouping",
     "ABSTRACT (search-verified)", "optimization-driven grouping", "X10 / overlapping-group packing", "EQUIVALENT in kind: not claimed"),
    ("CSTN family (Tsamardinos et al. 2003; Hunsberger, Posenato 2015-2018; Cairo et al. 2016)", "conditional temporal",
     "FULL (one), others ABSTRACT", "labelled propagation and dynamic consistency", "temporal analogue of conditioned "
     "separation; no cumulative capacity or charges", "SPECIALIZATION (temporal only)"),
    ("Stork 2001 (thesis); Mohring, Stork 2000", "stochastic RCPSP policies", "FULL (thesis)",
     "Lemma 6.4.3 conflict bound valid only for preselective policies", "our bounds are valid for adaptive policies",
     "warning addressed"),
    ("Colvin, Maravelias 2008-2010", "test scheduling, endogenous outcomes", "ABSTRACT",
     "full MILP with resources", "closest application", "no relaxation theory"),
    ("Carlier, Pinson, Sahli, Jouglet 2025, RAIRO", "constructive energetic bound", "ABSTRACT + slides",
     "exact bound under uniform deadline shift", "Theorem P (inherited)", "SPECIALIZATION"),
]

CLAIM_VERDICTS = [
    ("T3.1 resource orders", "EQUIVALENT (established)", "We restate classical detectable precedence for the conditioned semantics."),
    ("T3.2 conditioned separation", "SPECIALIZATION (temporal) / NONE FOUND (with capacity)",
     "Capacity contention can delay observations; we bound the physical separation of every policy meeting a deadline vector."),
    ("T3.4 acquisition forcing", "NONE FOUND (targeted, not exhaustive)",
     "Delayed observations force additional irreversible acquisitions; certified per world."),
    ("T3.7 joint deadline-charge conflicts", "NONE FOUND as a class; Benders/nogood architecture established",
     "Parametric implications and conflicts linking deadlines of world subsets to forced charges."),
    ("T3.8 expected master", "NONE FOUND", "Expected lower bounds valid for adaptive policies from these cuts."),
    ("T3.9 group packing (X10)", "EQUIVALENT in kind (scenario grouping)", "Used as a comparator only."),
    ("Certificates", "NONE FOUND for this structure", "Independently checkable conditioned certificates."),
]


def historical_counts():
    path = P2 / "historical-reconciliation/results.json"
    rec = json.loads(path.read_text())["rows"]
    by = lambda k: [r["id"] for r in rec if r.get(k)]  # noqa: E731
    p1, p2 = set(by("phase1_stored_interval_exact")), set(by("stored_interval_exact"))
    newc = set(by("new_certificate_of_known_optimum"))
    newly = by("newly_established_optimum")
    return {
        "source": str(path.relative_to(ROOT)), "source_sha256": sha(path),
        "records": len(rec), "by_population": dict(Counter(r["population"] for r in rec)),
        "phase1_matching_intervals": len(p1), "phase2_matching_intervals": len(p2),
        "matching_increase": len(p2 - p1), "matching_lost": len(p1 - p2),
        "new_certificate_flags": len(newc), "new_certificate_already_matching_phase1": len(newc & p1),
        "new_certificate_newly_matching": len(newc - p1),
        "newly_established_vs_older_baseline": sorted(newly),
        "newly_established_not_exact_in_phase1": sorted(set(newly) - p1),
        "previously_known": len(by("previously_known_optimum")),
        "known_value_classifications": len(by("previously_known_optimum")) + len(newly),
        "archive_provenance_only": sorted(r["id"] for r in rec
                                          if r.get("known_optimum_verification_status") == "ARCHIVE_PROVENANCE_ONLY"),
        "without_known_value_field": sum(1 for r in rec if r.get("known_optimal_value") is None),
        "without_established_exact_value": len(rec) - len(by("previously_known_optimum")) - len(newly),
        "positive_width": sorted(r["id"] for r in rec if not r.get("stored_interval_exact")),
        "lower_from_exact_reference": sorted(r["id"] for r in rec
                                             if r.get("lower_after_reconciliation_provenance") == "EXACT_ORIGINAL_REFERENCE"),
        "larger_matching": f"{sum(1 for r in rec if r['population'] == 'larger' and r.get('stored_interval_exact'))}/"
                           f"{sum(1 for r in rec if r['population'] == 'larger')}",
    }


def load_rows(out, name):
    p = out / name / "results.json"
    return json.loads(p.read_text())["rows"] if p.exists() else []


def claims(out, N):
    H = N.get("headline", {})
    A = N.get("attribution", {})
    G = A.get("gaps", {})
    pooled = A.get("confirmatory_pooled", {})
    gap = H.get("positive_X6_gap") or 0

    def cm(d):
        return (d or {}).get("CLOSED", 0) + (d or {}).get("MATERIAL", 0)

    hist = N.get("historical") or {}
    ps = N.get("psplib") or {}
    sy = N.get("symbolic") or {}
    base = {"information_contract": "A1-A5", "resource_contract": "A6-A7 (renewable pools, per-world budgets)",
            "objective": "expected E[T + lambda c]", "publication_disposition": "MAIN"}
    C = []

    def add(cid, statement, status, proof, independent, population, result, magnitude, cost, counterexamples,
            limitations, raw, verification, prior, disposition=None, **kw):
        row = dict(base)
        row.update({"id": cid, "statement": statement, "mathematical_status": status, "proof": proof,
                    "independent_reference": independent, "population": population, "result_count": result,
                    "improvement_magnitude": magnitude, "computational_cost": cost, "counterexamples": counterexamples,
                    "limitations": limitations, "raw_evidence": raw, "verification_status": verification,
                    "prior_art_status": prior})
        row.update(kw)
        if disposition:
            row["publication_disposition"] = disposition
        C.append(row)

    add("repairs_P0", "All ten Phase 2 defects C-1..C-10 are reproduced, repaired or scope-restricted, with permanent regressions",
        "VERIFIED (engineering + proofs of repaired checks)", "PHASE2_CORRECTNESS_REPAIRS.md",
        "frozen diagnostics archive re-run; corruption suite", "Phase 2 retained evidence",
        f"scalar {N.get('scalar', {}).get('verified')}/120; mutations {N.get('scalar', {}).get('mutations_rejected')}/"
        f"{N.get('scalar', {}).get('mutations')}; history {N.get('history', {}).get('verified')}/348; "
        f"corruptions {N.get('corruption', {}).get('detected')}/{N.get('corruption', {}).get('rows')}",
        "0 published Phase 2 values invalidated; 3 X6 values decreased (weaker procedure, no invalidity evidence)",
        "minutes", "frozen counterexamples (counterexamples/phase2_frozen_reproduction.json)",
        "A7 not enforced (P0-1)", "repair_*/results.json; corruption/results.json", "VERIFIED", "n/a",
        disposition="SUPPLEMENT (correctness appendix)", objective="robust, expected, scalar")
    add("W01", "Three-operation witness: X6 = 6 < OPT = 19/3; LD = LE = 19/3; lambda transition at 1/2",
        "THEOREM (analytical)", "ANALYTICAL_WITNESSES.md", "joint reference; replay; lambda sweep 10/10",
        "Population A", "1 analytical + 10 lambda values", "closes 1/3 gap", "< 1 s", "-", "hand-designed",
        "witness/results.json; lambda/results.json", "VERIFIED", "new witness")
    add("forcing_mechanism", "Capacity-conditioned separation forces additional irreversible acquisitions (T3.2-T3.4) "
        "and the resulting deadline-acquisition implications close expected gaps (X7)", "THEOREM",
        "CONDITIONED_SEPARATION_PROOF.md; ACQUISITION_FORCING_PROOF.md; JOINT_DEADLINE_CHARGE_THEORY.md",
        "fixed-deadline charge reference; semantic cut validation", "C, D, F, G",
        f"Population C: 12/29 substantive gaps CLOSED with X7 as first improving arm; confirmatory: X7 alone closes or "
        f"materially reduces {cm(pooled.get('structural_X7'))}/{gap}",
        "exact closures", "see T14", "W02 (delay without acquisition), W25 (packing)",
        "single-point forcing; misses packing and ambiguous orders; the 12 Population C closures all come from one "
        "Phase 2 topology family (deep)", "gaps/, tiny/, interaction/, broad/",
        "VERIFIED (certificates + references)", "NONE FOUND (targeted)", population_counts=G.get("structural_X7"))
    add("expected_hierarchy", "X9 = LE (relaxation-only) and X11 = max(X6, X9, X10) are valid expected lower bounds",
        "THEOREM (validity)", "EXPECTED_COUPLING_RELAXATION.md; SCENARIO_GROUP_BOUNDS.md",
        "exact original optima on every evaluated model", "D, F, G (confirmatory, preregistered)",
        f"X11 closes or materially reduces {H.get('closed_or_material')}/{gap} positive X6 gaps "
        f"({H.get('closed_or_material_share')}); relaxation-only X9: {cm(pooled.get('relaxation_only_X9'))}/{gap}",
        f"closed {H.get('closed')}, material {H.get('material_not_closed')}", "seconds to minutes per model (T14)",
        "7 Population C gaps unchanged", "X10 needs exact group optimization (m <= 4); not scalable",
        "tiny/, interaction/, broad/", f"violations {H.get('violations')}; certificates rejected {H.get('certificates_rejected')}; "
        f"cuts invalid {H.get('cuts_invalid')}", "X9 NONE FOUND; X10 EQUIVALENT in kind (scenario grouping)")
    add("retrospective_target", "At least 10 of the 29 substantive Phase 2 gaps are closed or materially reduced",
        "EMPIRICAL (preregistered rule)", "GAP_DIAGNOSIS.md", "exact optima", "Population C (29)",
        f"X11: {cm(G.get('X11'))}/29; structural X7 only: {cm(G.get('structural_X7'))}/29; relaxation-only: "
        f"{cm(G.get('relaxation_only_X9'))}/29", "12 exact closures by the new mechanism (one topology family: deep); "
        "8 by generic groups",
        "-", "-", "flex-084 counted MATERIAL by rule but closed by the C-5 repair", "gaps/results.json", "VERIFIED",
        "-")
    add("ordinary_baselines", "LE strictly exceeds ordinary resource reasoning (LB) and deadline-only pair coupling (B4)",
        "EMPIRICAL", "-", "-", "D, F, G",
        f"LE>LB {sum((N.get(n) or {}).get('LE_above_LB', 0) for n in ('tiny', 'interaction', 'broad'))}; "
        f"LE>B4 {sum((N.get(n) or {}).get('LE_above_B4', 0) for n in ('tiny', 'interaction', 'broad'))} of "
        f"{H.get('evaluated')} evaluated", "-", "-", "W24", "B4 equals full problem when m = 2 (noncomparable rows flagged)",
        "tiny/, interaction/, broad/", "VERIFIED", "-")
    add("historical", "Phase 3 bounds on the 57 positive-width historical intervals", "EMPIRICAL", "-",
        "reconciled lower bounds", "Population H (57)",
        f"improves lower {len(hist.get('improves_lower', []))}; closes {len(hist.get('closes_interval', []))}; "
        f"violations {len(hist.get('violations', []))}; evaluated {hist.get('evaluated')}; "
        f"budget-limited {len(hist.get('limited', []))} (C-11/PD-1)", "-", "fast mode", "-",
        "saturated population; 6 larger models not evaluated (C-11)",
        "historical/results.json", "VERIFIED" if hist else "PENDING", "-", disposition="SUPPLEMENT")
    add("psplib", "Verified conflict iteration on PSPLIB overlays", "EMPIRICAL", "-", "Phase 2 lower bounds",
        "Population I", f"improves Phase 2 {ps.get('improves_phase2')}; E beyond B {ps.get('E_beyond_B')}; "
        f"violations {len(ps.get('violations', []) or [])}; stage errors {len(ps.get('stage_errors', []) or [])} "
        f"(C-12, supplement rows {(ps.get('supplement_C12') or {}).get('rows')})", "-", "-", "-",
        "overlay is synthetic information",
        "psplib/results.json", "VERIFIED" if ps else "PENDING", "-", disposition="SUPPLEMENT (negative)")
    add("symbolic", "Bounded symbolic falsification of the Phase 3 rules", "BOUNDED_VERIFICATION",
        "PARAMETER_SYMBOLIC_VERIFICATION.md", "z3", "Population J",
        json.dumps(sy.get("by_property")) if sy else None, "-", "-", "-", "bounded boxes only",
        "symbolic/results.json", "VERIFIED" if sy else "PENDING", "-", disposition="SUPPLEMENT")
    add("icaps_acceptance", "ICAPS acceptance", "NOT_CLAIMED", "-", "-", "-", "-", "-", "-", "-", "-", "-",
        "NOT_CLAIMED", "-", disposition="NONE")
    add("human_review", "Independent human mathematical review", "NOT_PERFORMED", "-", "-", "-", "-", "-", "-", "-",
        "-", "-", "NOT_PERFORMED", "-", disposition="NONE")
    return C


REQUIREMENTS = [
    # (id, requirement, status, evidence)
    ("Gate A", "Existing correctness repairs (13/3 rejected; 88/21 verified; binding; cross-objective rejection; "
               "Reference D local-event; affine/lex; X5 statuses; historical forgery; counts)",
     "PASS", "PHASE2_CORRECTNESS_REPAIRS.md; repair_* stages; tests"),
    ("Gate B", "Conditioned-separation theory", "PASS (scope A1-A5)", "CONDITIONED_SEPARATION_PROOF.md; checker"),
    ("Gate C", "Additional acquisition forcing", "PASS", "ACQUISITION_FORCING_PROOF.md; 12 Population C closures"),
    ("Gate D", "Joint deadline-charge optimization", "PASS (validity; no general exactness claimed)",
     "JOINT_DEADLINE_CHARGE_THEORY.md; EXPECTED_COUPLING_RELAXATION.md"),
    ("Gate E", "Independent original reference", "PASS (within limits A9)", "REFERENCE_EXACTNESS_CONTRACT.md"),
    ("Gate F", "Scientific generalization", "PASS (completed; hypotheses partly supported)", "REPORT sections M-R"),
    ("Gate G", "Originality", "PARTIAL (targeted search; no human review)", "LITERATURE_MATRIX.md"),
    ("Gate H", "Reproducibility", "PASS (see delivery/ verification)", "REPRODUCIBILITY.md; delivery/VERIFICATION"),
    ("S165", "Minimum useful outcome", "ACHIEVED", "all eight items"),
    ("S166", "Target outcome", "LARGELY ACHIEVED (no material historical/external gain; 1 historical interval narrowed by 1%)", "REPORT section V"),
    ("S167", "Retrospective target >= 10/29", "ACHIEVED (12 by the new mechanism alone)", "GAP_DIAGNOSIS.md"),
    ("S168", "Strong outcome", "PARTIAL (no exactness class; no material historical or external gain)", "REPORT section V"),
    ("S169", "Hard stopping rule", "APPLIED", "FINAL_STOP_DECISION.md"),
    ("S181", "Documentation structure", "DONE", "docs/icaps2027/capacity_phase3/"),
    ("S182", "Versioned run directory", "DONE", "this run"),
    ("S183", "Claim manifest", "DONE", "CLAIMS.json"),
    ("S184", "Delivery archives", "DONE after packaging", "delivery/"),
    ("S185", "Permanent regression tests", "DONE", "tests/parsec_vl/test_capacity_phase3.py"),
    ("S188-201", "Direct research answers", "DONE", "RESEARCH_ANSWERS.md"),
    ("S203", "Structured summary", "DONE", "report section 203"),
    ("S215", "Stop classification", "DONE", "FINAL_STOP_DECISION.md"),
    ("S217-218", "Phase 4 handoff", "DONE", "PHASE4_HANDOFF.md"),
]


def render_requirements():
    lines = ["# Requirements acceptance (Additional Phase 3)", "",
             "Generated from `REQUIREMENTS_ACCEPTANCE.json` by `scripts/capacity3_manifests.py`. Gate criteria are "
             "task Sections 157-169; deliverables Sections 181-218. 'PASS' means the stated criterion was evaluated "
             "and met for the stated scope; it does not mean human approval.", "",
             "| id | requirement | status | evidence |", "|---|---|---|---|"]
    for r in REQUIREMENTS:
        lines.append("| " + " | ".join(r) + " |")
    (DOCS / "REQUIREMENTS_ACCEPTANCE.md").write_text("\n".join(lines) + "\n")


def render_docs(reg):
    lines = ["# Theorem register (Additional Phase 3)", "",
             "Generated from `theorem-register.json` by `scripts/capacity3_manifests.py`; edit the script, not this file.",
             "", "Status vocabulary: THEOREM (complete written proof), PROPOSITION (complete proof, narrower), "
             "BOUNDED_VERIFICATION, CONJECTURE, REFUTED, COUNTEREXAMPLE. **No result has had independent human "
             "mathematical review.**", "",
             "| id | statement | status | scope | proof | independent evidence | prior art / novelty |",
             "|---|---|---|---|---|---|---|"]
    for t in reg["theorems"]:
        lines.append(f"| {t['id']} | {t['statement']} | {t['status']} | {t['scope']} | {t['proof']} | "
                     f"{t['independent_evidence']} | {t['prior_art']} |")
    (DOCS / "THEOREM_REGISTER.md").write_text("\n".join(lines) + "\n")
    lines = ["# Assumption ledger (Additional Phase 3)", "",
             "Generated from `theorem-register.json` by `scripts/capacity3_manifests.py`.", "",
             "| id | assumption | used by | enforcement |", "|---|---|---|---|"]
    for a in reg["assumptions"]:
        lines.append(f"| {a['id']} | {a['meaning']} | {', '.join(a['used_by'])} | {a['enforced']} |")
    lines += ["", "## Explicitly outside scope", "",
              "- INFORMATION_EVENT dispatch; public or world-dependent backbone releases; informative discretionary "
              "identities; start-dependent observations (all rejected as UNSUPPORTED).",
              "- Multi-mode work, preemption, time-varying capacity, continuous distributions.",
              "- Exact general expected optimization: every Phase 3 bound is a relaxation; exactness is stated only "
              "where an exact original reference or an attained verified policy matches."]
    (DOCS / "ASSUMPTION_LEDGER.md").write_text("\n".join(lines) + "\n")


def main(out):
    out = Path(out)
    N = json.loads((out / "NUMBERS_FREEZE.json").read_text())
    reg = {"schema": "capacity-phase3-theorem-register-v1", "human_review": "NONE",
           "theorems": [dict(zip(("id", "statement", "status", "scope", "proof", "assumptions",
                                  "independent_evidence", "prior_art"), t)) for t in THEOREMS],
           "assumptions": [dict(zip(("id", "meaning", "used_by", "enforced"), a)) for a in ASSUMPTIONS]}
    dump(out / "theorem-register.json", reg)
    render_docs(reg)
    render_requirements()
    dump(out / "literature-matrix.json", {
        "schema": "capacity-phase3-literature-v1",
        "note": "targeted, not exhaustive; access levels as stated; no access control circumvented",
        "rows": [dict(zip(("work", "area", "access", "result", "overlap", "difference"), r)) for r in LITERATURE],
        "verdicts": [dict(zip(("claim", "verdict", "wording"), v)) for v in CLAIM_VERDICTS]})
    hc = historical_counts()
    dump(out / "audits/historical_counts.json", hc)
    dump(out / "CLAIMS.json", {"schema": "capacity-phase3-claims-v1", "claims": claims(out, N)})
    dump(out / "REQUIREMENTS_ACCEPTANCE.json", {
        "schema": "capacity-phase3-requirements-v1",
        "requirements": [dict(zip(("id", "requirement", "status", "evidence"), r)) for r in REQUIREMENTS]})
    pre = json.loads((out / "preregistration.json").read_text())
    research = ROOT / "openvlharness/parsec_vl/research"
    current = {k: sha(research / k) for k in pre["source_identity"]}
    drift = {k: (pre["source_identity"][k], current[k]) for k in current if current[k] != pre["source_identity"][k]}
    scripts = {f"scripts/{n}": sha(ROOT / "scripts" / n) for n in (
        "capacity3_cli.py", "capacity3_audit.py", "capacity3_exhibits.py", "capacity3_demo.py",
        "capacity3_manifests.py", "package_icaps_capacity_phase3.py", "run_icaps_capacity_phase3.sh", "parsec.py")}
    dump(out / "source-identity.json", {
        "schema": "capacity-phase3-source-identity-v1", "frozen_research_modules": pre["source_identity"],
        "post_run_drift": drift, "drift_verdict": "NONE" if not drift else "DRIFT (see post_run_drift)",
        "scripts": scripts,
        "tests": {"tests/parsec_vl/test_capacity_phase3.py": sha(ROOT / "tests/parsec_vl/test_capacity_phase3.py")},
        "note": "scripts are reporting and packaging tools outside the frozen identity; they only read results"})
    # W01 certificate example (re-derived from the frozen engine; deterministic)
    try:
        from openvlharness.parsec_vl.research.capacity_conditioned import implications
        from openvlharness.parsec_vl.research.capacity_conditioned_check import verify
        from openvlharness.parsec_vl.research.capacity_phase2_study import jsonable
        from openvlharness.parsec_vl.research.capacity_phase3_cases import witnesses

        w01 = next(w for w in witnesses() if w["id"].startswith("W01"))
        prob = w01["problem"]
        res = implications(prob, (Q(3), Q(4)), level="E", certify=True)
        cert = next((c for c in res.get("implications", [])
                     if (c["world"], c["identity"]) == (1, 2) and c.get("certificate")), None)
        if cert:
            verdict = verify(prob, cert["certificate"])
            dump(out / "certificates/W01_implication_D34.json",
                 {"witness": w01["id"], "deadlines": ["3", "4"], "level": "E", "world": "B", "identity": "K", "verdict": str(verdict),
                  "implication": jsonable(cert)})
    except Exception as e:  # recorded, never hidden
        dump(out / "certificates/W01_implication_D34.json", {"status": "NOT_WRITTEN", "reason": repr(e)})
    # run-directory copies of the principal documents (Section 182)
    for name in ("REPRODUCIBILITY.md", "PHASE4_HANDOFF.md", "FINAL_STOP_DECISION.md"):
        if (DOCS / name).is_file():
            (out / name).write_text((DOCS / name).read_text())
    report = ROOT / "docs/ICAPS2027_CAPACITY_PHASE3_RESEARCH_REPORT.md"
    if report.is_file():
        (out / "REPORT.md").write_text(report.read_text())
    # single-instance files for the CLI instance actions (engine, implications, certify, check, bounds, reference)
    for case in json.loads((out / "populations/witness.json").read_text()):
        dump(out / "instances" / f"{case['id']}.json", {"id": case["id"], "problem": case["problem"]})
    files = sorted(p for p in out.rglob("*") if p.is_file() and "delivery" not in p.parts and "checkpoints" not in p.parts)
    dump(out / "raw/INDEX.json", {"schema": "capacity-phase3-raw-index-v1",
                                  "stage_results": sorted(str(p.relative_to(out)) for p in files if p.name == "results.json")})
    files = sorted(p for p in out.rglob("*") if p.is_file() and "delivery" not in p.parts and "checkpoints" not in p.parts
                   and p.name != "manifest.json")
    dump(out / "manifest.json", {"schema": "capacity-phase3-manifest-v1",
                                 "files": {str(p.relative_to(out)): sha(p) for p in files},
                                 "checkpoint_files": sum(1 for p in out.rglob("checkpoints/*") if p.is_file())})
    print("manifests written; drift:", drift or "none", "; historical:", {k: v for k, v in hc.items()
                                                                          if isinstance(v, int)})


if __name__ == "__main__":
    main(sys.argv[1])
