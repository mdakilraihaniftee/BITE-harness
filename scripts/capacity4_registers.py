"""Authoritative Phase 4 registers (theorem ledger, correction ledger, assumptions,
semantics, proof obligations, prohibitions).  One source of truth: this script
writes the machine-readable JSON into the run directory and the Markdown
tables into docs/icaps2027/capacity_phase4/.  Edit this file, not the outputs.

Usage: python scripts/capacity4_registers.py --out RUN
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DOCS = ROOT / "docs/icaps2027/capacity_phase4"
HR = "HUMAN_REVIEW_PENDING"

# ---------------------------------------------------------------- theorems
THEOREMS = [
    dict(id="NF", previous=["NF (progressive P2/P3)", "N1-N4", "commit-late"],
         statement="Observe-early, commit-late normal form: under the capacity-free timed contract (ample renewable capacity, "
                   "mandatory predecessor-closed start-independent backbone, invariant residual data, noninformative "
                   "discretionary identities, guard-consistent obligations) every feasible policy pi has a normalized policy "
                   "with T_w^NF <= T_w^pi and P_w^NF subset of P_w^pi in every world.",
         assumptions="A1-A6 of FINAL_ASSUMPTION_LEDGER plus ample capacity (N-cap)",
         proof="FINAL_THEORY.md#nf (reaudited); progressive_phase2/NORMAL_FORM_PROOF.md",
         depends=[], objectives="every monotone function of evidence-ready completion and nonnegative irreversible charge",
         semantics="TIMED; INFORMATION_EVENT for the early half only (observable release clocks)", resources="AMPLE ONLY",
         complexity="-", counterexamples="unit-pool 10 -> 11 witness (fails under shared finite capacity); guarded informative "
         "action 5 -> 11/2; strict local replay 11 vs 23/2", validation="materialized emulations (progressive P2), replay checks",
         implementation="normalform_model / tree_deadline (capacity-free engines)", prior_art="R1 PLAUSIBLY_DIFFERENTIATED "
         "(earliest-start policies: Moehring-Radermacher-Weiss 1984; CSTN earliest execution)",
         disposition="PRINCIPAL_PAPER_THEOREM", failure_point="the emulation step moves backbone observations earlier while "
         "keeping original residual starts; under shared finite capacity the earlier observation can occupy a pool the "
         "residual schedule uses (unit-pool witness), so the normal form is NOT a capacity-constrained normalization"),
    dict(id="T1", previous=["T1 (progressive P3)", "greatest table"],
         statement="Greatest deadline table: q_{v,o}(D) = min over worlds w with o in M_w and D_w - l_w(o) < delta(w,v) of "
                   "D_w - l_w(o) (empty minimum = +inf) is the componentwise greatest start table of the normalized "
                   "residual problem meeting D; every finite entry is a necessary presence; the table meets D iff D "
                   "dominates the release floor (equality allowed).",
         assumptions="NF assumptions; strict-time ordering; observation at equality selects the child",
         proof="FINAL_THEORY.md#t1; progressive_phase3/TREE_DEADLINE_AND_FLOOR_PROOFS.md", depends=["NF"],
         objectives="deadline feasibility", semantics="TIMED", resources="AMPLE", complexity="linear in tree size",
         counterexamples="-", validation="exhaustive starts, direct oracle, 360 floor comparisons",
         implementation="tree_deadline.py", prior_art="R2 USEFUL_METHODOLOGICAL_INTEGRATION (closed form of CSTN latest-start "
         "propagation for always-present nodes; Comin-Rizzi 2015 Lemma 1)", disposition="PRINCIPAL_PAPER_THEOREM"),
    dict(id="LA", previous=["least acquisitions (progressive P3)"],
         statement="Least acquisitions: for every policy pi meeting D, P_v^D subset of P_v^pi where P_v^D = M_v union "
                   "{o : q_{v,o}(D) < inf}.", assumptions="NF + T1; nonnegative charges",
         proof="FINAL_THEORY.md#la", depends=["NF", "T1"], objectives="any objective monotone in paid sets",
         semantics="TIMED", resources="AMPLE (necessary direction transfers to finite capacity via C2)",
         complexity="linear", counterexamples="-", validation="exact paid sets on 24 expected cases; replay",
         implementation="tree_deadline.py", prior_art="R3 PLAUSIBLY_DIFFERENTIATED", disposition="PRINCIPAL_PAPER_THEOREM"),
    dict(id="MB", previous=["minimum budgets (progressive P3)"],
         statement="Minimum sufficient budgets: B_j^min(D) = max_v c_j(P_v^D) coordinatewise; every coordinate is attained "
                   "simultaneously by the greatest-table policy (coordinates need not share a maximizing world).",
         assumptions="LA; nonnegative vector charges; per-world irreversible budgets", proof="FINAL_THEORY.md#mb",
         depends=["LA"], objectives="budget feasibility", semantics="TIMED", resources="AMPLE", complexity="linear",
         counterexamples="-", validation="vector-budget regressions", implementation="tree_deadline.py",
         prior_art="R3 PLAUSIBLY_DIFFERENTIATED", disposition="PRINCIPAL_PAPER_THEOREM"),
    dict(id="C2", previous=["C2 (capacity phase 1)", "original start transfer"],
         statement="Original start transfer: if the normalized residual table at D has a finite entry q_{v,o}(D) then every "
                   "ORIGINAL policy meeting D (with finite renewable capacity and possibly delayed observations) acquires o "
                   "in v and starts it no later than q_{v,o}(D).",
         assumptions="A1-A7; finite capacity only relaxes (the capacity-free problem is a relaxation of the physical one)",
         proof="FINAL_THEORY.md#c2", depends=["NF", "T1"], objectives="necessary conditions only",
         semantics="TIMED, LOCAL_COMPLETION_EVENT (subset)", resources="FINITE (necessary direction only)",
         complexity="-", counterexamples="-", validation="W01, W03 original replays; fixed-deadline charge reference",
         implementation="capacity_windows.py, capacity_conditioned.py (MANDATORY/DEADLINE/FORCE)",
         prior_art="R4 KNOWN_SPECIALIZATION (necessary condition of a relaxation stays necessary)",
         disposition="SUPPORTING_LEMMA"),
    dict(id="T3.1", previous=["T3.1"], statement="Resource-order deduction (detectable precedence on necessary windows).",
         assumptions="A1-A7 (A7 positive durations required)", proof="capacity_phase3/RESOURCE_ORDER_PROOF.md",
         depends=["C2"], objectives="-", semantics="TIMED", resources="FINITE", complexity="O(N^2 m) per round",
         counterexamples="-", validation="checker re-derivation; V11 UNSAT", implementation="ORDER rule",
         prior_art="ESTABLISHED (Vilim 2004; Baptiste-Le Pape-Nuijten 2001)", disposition="SUPPORTING_LEMMA"),
    dict(id="T3.2", previous=["T3.2"],
         statement="Conditioned separation: for every original policy meeting D, delta^pi(w,v) >= min over distinguishing "
                   "backbone h of max(E_wh, E_vh) + min(p_w(h), p_v(h)); strict when all chosen earliest facts are strict; "
                   "+inf when no backbone observation distinguishes.",
         assumptions="A1-A5, A7 (positive durations; the zero-duration discussion of the Phase 3 proof is removed)",
         proof="FINAL_THEORY.md#t32", depends=["C2", "T3.1"], objectives="-", semantics="TIMED, LOCAL (subset), "
         "INFORMATION_EVENT (subset; Outcome B)", resources="FINITE", complexity="O(m^2 |H|)", counterexamples="omitted-channel "
         "control SAT (all channels needed)", validation="V13 UNSAT bounded; W01 1 -> 3", implementation="SEP_BASE, SEP_CLOSURE",
         prior_art="R5 PLAUSIBLY_DIFFERENTIATED (difference sets: Comin-Rizzi; indistinguishability: Goel-Grossmann)",
         disposition="PRINCIPAL_PAPER_THEOREM"),
    dict(id="T3.4", previous=["T3.4"],
         statement="Resource-induced acquisition forcing: if o is necessarily present in v with s_{v,o} <= x and "
                   "delta(w,v) >= d with x < d (x <= d only with a strict separation premise), then every original policy "
                   "meeting D executes o in w with s_{w,o} <= x; if o is illegal in w no policy meets D.",
         assumptions="A1-A7; the source presence may be MANDATORY or a previously proved necessary presence",
         proof="FINAL_THEORY.md#t34", depends=["T3.2", "C2"], objectives="-", semantics="TIMED (+subsets)",
         resources="FINITE", complexity="-", counterexamples="equality-sensitive control (Phase 4) SAT: q <= d is false",
         validation="V14/V15 UNSAT bounded; Phase 4 equality control", implementation="FORCE, FORCED_ILLEGAL",
         prior_art="R6 PLAUSIBLY_DIFFERENTIATED (follows from Goel-Grossmann conditional NAC once a delta lower bound exists)",
         disposition="PRINCIPAL_PAPER_THEOREM"),
    dict(id="T3.5", previous=["T3.5"],
         statement="Iterative soundness: every fact accepted by the REPAIRED checker (rules of CERTIFICATE_PROOF_OBLIGATIONS.md, "
                   "DEADLINE restricted to M_w) holds for every original policy meeting the conditioning deadlines.",
         assumptions="A1-A7", proof="FINAL_THEORY.md#t35", depends=["T3.1", "T3.2", "T3.4", "C2"], objectives="-",
         semantics="TIMED (+subsets)", resources="FINITE", complexity="-",
         counterexamples="W03 forged DEADLINE (accepted by the Phase 3 checker; repaired C-13)",
         validation="10 DEADLINE controls; 88 corruption records; V16 repaired encoding", implementation="capacity_conditioned_check",
         prior_art="standard constraint-propagation soundness", disposition="SUPERSEDED_OR_REPAIRED"),
    dict(id="T3.6", previous=["T3.6"],
         statement="RESTRICTED: the presence and order components change monotonically and at most N m and N^2 m times; the "
                   "engine terminates by its round cap with a sound fact set (T3.5). Numeric fixpoint convergence on all data "
                   "(late releases, infinite deadlines, infinite separations, SHAVE values) is NOT claimed.",
         assumptions="A1", proof="FINAL_THEORY.md#t36", depends=["T3.5"], objectives="-", semantics="-", resources="-",
         complexity="-", counterexamples="convergence gap identified by the independent planner (unbounded value lattice)",
         validation="max observed rounds 6 < cap 20", implementation="Engine.run rounds", prior_art="standard",
         disposition="SUPERSEDED_OR_REPAIRED"),
    dict(id="T3.7", previous=["T3.7"],
         statement="Parametric implications and conflicts hold on the certified interval of their proof cone (strict right "
                   "endpoint unless closed is proved; point-only energetic steps only at t = 0).",
         assumptions="A1-A7; positive ray directions", proof="FINAL_THEORY.md#t37; capacity_phase3/JOINT_DEADLINE_CHARGE_THEORY.md",
         depends=["T3.5"], objectives="-", semantics="TIMED", resources="FINITE", complexity="-",
         counterexamples="-", validation="strict-boundary regression; 479 cut validations", implementation="holds(), cone_interval",
         prior_art="R7 USEFUL_METHODOLOGICAL_INTEGRATION (logic-based Benders/nogoods)", disposition="SUPPORTING_LEMMA"),
    dict(id="T3.8", previous=["T3.8"],
         statement="Expected master validity: every original feasible policy maps to a master point (T_w, z_w) feasible for all "
                   "VALID conflicts and implications (converted only from PRESENT/INFEASIBLE certificates) with master "
                   "objective <= original expected objective; hence X7, X8, X9 <= OPT.",
         assumptions="A1-A7; nonnegative charges; converter restricted (C-14)", proof="FINAL_THEORY.md#t38", depends=["T3.7", "LA"],
         objectives="expected E[T + lambda c], robust max T", semantics="TIMED (+subsets)", resources="FINITE",
         complexity="exponential in m (candidate thresholds)", counterexamples="13/2 > 11/2 with a converted EARLIEST "
         "certificate (Phase 3 converter; repaired C-14)", validation="0 violations; 636 strict-below SMT",
         implementation="capacity_joint_master.solve/from_certificate", prior_art="NONE FOUND as a class",
         disposition="PRINCIPAL_PAPER_THEOREM"),
    dict(id="T3.9", previous=["T3.9"], statement="Scenario-group packing X10 <= OPT (baseline-subtracted form).",
         assumptions="A1, A6, A9", proof="capacity_phase3/SCENARIO_GROUP_BOUNDS.md", depends=[], objectives="expected",
         semantics="reference scope", resources="FINITE", complexity="exponential", counterexamples="-",
         validation="V19 UNSAT m = 3, 4 (not m = 2)", implementation="group_bound, packing_lp",
         prior_art="R10 ESTABLISHED_PRIOR_ART (Sandikci et al. 2013; Ryan et al. 2020)", disposition="ALGORITHMIC_SUPPORT"),
    dict(id="T3.10-11", previous=["T3.10", "T3.11"], statement="W01 analytical witness: X6 = 6 < OPT = 19/3 = LD = LE; "
         "OPT(lambda) = min(11/3 + 3 lambda, 4 + 7/3 lambda), transition at lambda = 1/2.", assumptions="W01",
         proof="capacity_phase3/ANALYTICAL_WITNESSES.md", depends=["T3.4"], objectives="expected", semantics="TIMED",
         resources="FINITE (one pool, capacity 2)", complexity="-", counterexamples="-", validation="exact reference, "
         "lambda sweep 10/10, replay", implementation="witness W01", prior_art="new witness",
         disposition="PRINCIPAL_PAPER_THEOREM"),
    dict(id="T4.1", previous=["T3.12 (narrowed)"], statement="Checker soundness (narrowed T3.12): see FINAL_CERTIFICATE_SOUNDNESS.md "
         "obligations O1-O4.", assumptions="A1-A7; trusted base of CERTIFICATE_TRUST_BOUNDARY.md",
         proof="FINAL_CERTIFICATE_SOUNDNESS.md", depends=["T3.5", "T3.7"], objectives="-", semantics="TIMED (+subsets)",
         resources="FINITE", complexity="linear in proof size", counterexamples="W03 forged DEADLINE (pre-repair)",
         validation="conversion matrix; 10 DEADLINE controls; corruption suite", implementation="capacity_conditioned_check",
         prior_art="proof logging (cumulative) exists; format new", disposition="SUPPORTING_LEMMA"),
    dict(id="T4.2", previous=["T3.12 (narrowed)"], statement="Converter soundness: only PRESENT -> implication and INFEASIBLE -> "
         "conflict conversions are accepted, after scope, query, core and target validation (obligation O5).",
         assumptions="T4.1", proof="FINAL_CERTIFICATE_SOUNDNESS.md", depends=["T4.1"], objectives="-", semantics="-",
         resources="-", complexity="-", counterexamples="13/2 master (pre-repair)", validation="45-row conversion matrix",
         implementation="from_certificate", prior_art="-", disposition="SUPPORTING_LEMMA"),
    dict(id="T4.3", previous=["T3.8 (precise)"], statement="Master lower-bound soundness (obligation O6): X7/X8/X9 <= OPT for the "
         "declared objective; master optimum != original optimum.", assumptions="T4.2, T3.8", proof="FINAL_CERTIFICATE_SOUNDNESS.md",
         depends=["T4.2", "T3.8"], objectives="expected, robust", semantics="TIMED", resources="FINITE", complexity="-",
         counterexamples="-", validation="0 violations; 636 SMT", implementation="solve", prior_art="-",
         disposition="SUPPORTING_LEMMA"),
    dict(id="P", previous=["P1-P4, P-H, P-W, P-C (Phase 2)"], statement="Theorem P: finite candidate set {t0} u Theta u Omega u Z "
         "and root attainment for the normalized windows relaxation with heterogeneous positive rays; param-063 root 88/21.",
         assumptions="Phase 2 contract", proof="capacity_phase2/PARAMETRIC_CANDIDATE_PROOF.md", depends=["C2"],
         objectives="robust scalar, weighted, lexicographic (relaxation)", semantics="TIMED", resources="FINITE (relaxation)",
         complexity="horizon-independent polynomial", counterexamples="forged 13/3 certificate (C-1) rejected",
         validation="120/120 scalar certificates; 604 mutations", implementation="capacity_parametric.py",
         prior_art="R9 PLAUSIBLY_DIFFERENTIATED (generalizes Carlier-Jouglet-Sahli 2024 uniform shift)",
         disposition="SUPPLEMENTARY_THEOREM"),
    dict(id="CX", previous=["complexity (progressive/capacity)"], statement="Complexity: loose-budget expected optimization by "
         "closure; fixed-world binding-budget XP; strong hardness; chance-deadline; optional-information strong NP-completeness; "
         "compact information trees; parametric rational complexity; Phase 3 master exponential in m.",
         assumptions="as stated in each source", proof="progressive_phase2/OBJECTIVE_COMPLEXITY.md; progressive_phase3/"
         "END_TO_END_COMPLEXITY.md; capacity_phase2/PARAMETRIC_COMPLEXITY.md; capacity_phase3/COMPLEXITY.md", depends=[],
         objectives="various", semantics="TIMED", resources="AMPLE unless stated", complexity="-", counterexamples="-",
         validation="re-read in Phase 4; no new defect found; not re-proved", implementation="-", prior_art="standard reductions",
         disposition="SUPPORTING_COMPLEXITY_RESULT"),
    dict(id="CL", previous=["closedness question"], statement="Closedness of the multidimensional deadline relaxation region.",
         assumptions="-", proof="none", depends=[], objectives="-", semantics="-", resources="-", complexity="-",
         counterexamples="-", validation="brackets keep CERTIFIED_RATIONAL_BRACKET status", implementation="-", prior_art="-",
         disposition="UNSUPPORTED_OR_OPEN"),
    dict(id="N3.x", previous=["N3.1-N3.5", "O3.1"], statement="Negative boundary results: W02 (delay without acquisition), W24 "
         "(pair coupling insufficient), W22 (strict local event), W25 (packing), W23/W23b (ambiguous order); LE not exact (O3.1).",
         assumptions="witness models", proof="capacity_phase3/ANALYTICAL_WITNESSES.md", depends=[], objectives="expected",
         semantics="TIMED/LOCAL", resources="FINITE", complexity="-", counterexamples="-", validation="exact references",
         implementation="witnesses", prior_art="-", disposition="NEGATIVE_BOUNDARY_RESULT"),
    dict(id="CJ", previous=["CJ3.1", "CJ3.2", "C-W4", "C-X5"], statement="Conjectures (conditioned-root candidates; "
         "nonpreemptive capacity cut; W4 dominance; X5 exactness condition).", assumptions="-", proof="none", depends=[],
         objectives="-", semantics="-", resources="-", complexity="-", counterexamples="-", validation="none",
         implementation="-", prior_art="-", disposition="UNSUPPORTED_OR_OPEN"),
]

# ---------------------------------------------------------- corrections
_C = ("id", "phase", "behavior", "counterexample", "mechanism", "implementation", "claims", "repair", "regression",
      "verification", "impact", "disposition", "limitation")
CORRECTIONS = [dict(zip(_C, x)) for x in [
    ("C-1", "Phase 2 (found P3)", "scalar checker accepted forged root 13/3 for param-063", "param-063 (true 88/21)",
     "sampled exclusion inside a forcing regime", "capacity_scalar_certificate", "Theorem P certificates",
     "sufficient argument per coverage item", "test_false_13_3_scalar_certificate_rejected_and_88_21_root_certified",
     "Phase 4 repair_scalar 120/120; checks", "none on values", "REPAIRED", "-"),
    ("C-2", "Phase 2", "scalar certificate did not bind model/query", "cross-objective query", "incomplete binding",
     "capacity_scalar_certificate", "scalar certificates", "v2 binds every field", "corruption NON_SCALAR_QUERY_SCOPE",
     "Phase 4 corruption stage", "none", "REPAIRED", "-"),
    ("C-3", "Phase 2", "local-event reference enumerated only required identities", "W22: 12 vs 11", "optional work creates "
     "dispatch epochs", "capacity_joint_reference", "local-event optima", "ALL_LEGAL for LOCAL_COMPLETION_EVENT",
     "test_strict_local_event_optional_action_counterexample; Phase 4 reference_controls 30i", "W22 = 11 (Phase 4)",
     "no retained value changed", "REPAIRED", "-"),
    ("C-4", "Phase 2", "affine/lex objectives minimized per subtree", "W28 34/3 vs 32/3; (10,4/3) vs (10,2/3)",
     "bottleneck coupling", "capacity_joint_reference", "affine/lex optima", "frontier-based exact optima",
     "Phase 4 reference_controls 31", "32/3 and (10,2/3) reproduced", "none headline", "REPAIRED", "-"),
    ("C-5", "Phase 2", "X5 EXACT_CLOSURE after epsilon nudge", "183 fresh", "bracket != equality", "capacity_expected",
     "X5 exactness", "exact ray root; bracket statuses", "test_x5_exactness_status_correction", "repair_fresh",
     "status relabels", "REPAIRED", "-"),
    ("C-6", "Phase 2", "coordinate set to +inf after finite horizon test", "-", "finite != infinite infeasibility",
     "capacity_expected", "X5", "explicit infinite test", "test_x5_finite_to_infinite_inference_controls", "repair_fresh",
     "0 fired", "REPAIRED", "-"),
    ("C-7", "Phase 2", "X6 EXACT_CELLS with stalled inner X5", "-", "enumeration != exact optimization", "capacity_expected",
     "X6 exactness", "CELLS_ENUMERATED + X6_exact", "X5 test", "repair_fresh", "labels", "REPAIRED", "-"),
    ("C-8", "Phase 2", "historical verifier accepted forged exact interval", "pub-heldout-010", "L > known optimum",
     "capacity_history", "historical exactness", "L = max of recorded sources; L <= O <= U", "test_historical_false_exactness_rejected",
     "repair_history 348/348", "none", "REPAIRED", "archival provenance of 8 values unchanged"),
    ("C-9", "Phase 2", "correct root with false exclusion reason accepted", "corruption", "reason unchecked",
     "capacity_scalar_certificate", "scalar certificates", "reason re-checked", "corruption CORRECT_ROOT_FALSE_EXCLUSION_PROOF",
     "corruption stage", "none", "REPAIRED", "-"),
    ("C-10", "Phase 2 (found P3)", "X6 read stale inner status", "broad-terminal-078 (pilot)", "stale status", "capacity_expected",
     "X6", "INNER_BUDGET fallback", "audit C-10", "repair_fresh", "0 affected", "REPAIRED", "-"),
    ("C-11", "Phase 3", "exact reference checked its time limit only between nodes", "group reference > 30 min at 10 s nominal",
     "one node enumerates all subsets", "capacity_joint_reference, capacity_joint_master, capacity_runner", "X10 completeness, "
     "runtime claims", "cooperative monotonic Budget inside batch/subset/frontier/basis/master loops; propagated remaining "
     "budgets; partial preservation; process-level per-task budget as defense in depth", "test_budget_regression (7 rows)",
     "Phase 4 historical/scaling reruns", "previously limited records re-attempted (see benchmark reconciliation)",
     "REPAIRED", "external library calls (OR-Tools, z3) are not interruptible; no hard real-time guarantee"),
    ("C-12", "Phase 3", "Fraction compared with JSON rational string", "j3013_6, j3029_8 (4 overlays)", "string ingestion",
     "capacity_phase3_study.psplib_job", "PSPLIB rows", "capacity_numeric.exact at the parsing boundary",
     "test_numeric_regression (19 rows)", "Phase 4 psplib stage", "4 rows recovered", "REPAIRED", "-"),
    ("C-13", "Phase 3 (independent audit)", "checker accepted DEADLINE on a non-mandatory identity", "W03, D = (3,2): forged "
     "EMPTY_WINDOW infeasibility while a policy meets D (completion (3,2))", "D_w bounds only completion of M_w; optional "
     "work may continue past D_w", "capacity_conditioned_check (producer never emitted it)", "T3.5, T3.12, every certificate "
     "claim", "require o in M_w (DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP)", "test_deadline_controls (10)",
     "symbolic defect check SAT (K in B past D_B)", "no retained certificate used it (producer emits DEADLINE only on M_w)",
     "REPAIRED", "-"),
    ("C-14", "Phase 3 (independent audit)", "converter turned any verified non-INFEASIBLE target into an acquisition implication",
     "W03 penalty 4: EARLIEST certificate -> unconditional z_{B,K} = 1 -> master 13/2 > OPT 11/2", "timing fact conditional on "
     "execution is not presence", "capacity_joint_master.from_certificate", "T3.8, X7-X9 validity", "only PRESENT/INFEASIBLE, "
     "scope + query + core + target validation", "test_conversion_matrix (45 rows), test_master_13_over_2_regression",
     "SMT: a policy below 13/2 exists, none below 11/2", "pipeline only converted PRESENT/INFEASIBLE; no retained bound affected",
     "REPAIRED", "-"),
    ("C-15", "Phase 3 (independent audit)", "reference returned INFEASIBLE_PROVEN for query-required optional identities",
     "H(2, mandatory) + X(1, optional, charge 1), require X, D = 2", "REQUIRED_UNION action universe; done() ignored query "
     "requirements", "capacity_joint_reference.search", "fixed-deadline charge reference, implication validation",
     "ALL_LEGAL when require leaves M_w; done() demands launched query-required identities; require = acquisition",
     "test_reference_controls (16)", "SMT SAT for the counterexample", "validate_cut uses forbid (not require); no retained "
     "verdict affected", "REPAIRED", "require means acquisition, not completion"),
    ("C-16", "Phase 3 (documentation)", "A7 described as unenforced", "zero duration -> INVALID_WORLD_FIELDS", "ledger error",
     "ASSUMPTION_LEDGER", "assumption ledger", "ledger corrected; independent require_positive_durations at engine, checker, "
     "reference, master; ORDER-local assertion", "test_semantic_controls", "-", "none", "REPAIRED", "-"),
    ("C-17", "Phase 3 (independent audit)", "INFORMATION_EVENT documented unsupported but accepted by engine/checker",
     "three_op INFORMATION_EVENT certificate verified", "undocumented scope", "capacity_conditioned(_check), docs",
     "scope statements", "Outcome B: INFORMATION_EVENT policies are TIMED policies -> necessary deductions valid; exact and "
     "flexible references reject; capability ledger capacity_semantics.CAPABILITIES", "test_semantic_controls; "
     "test_capability_ledger_consistent", "same proof under both contracts", "none", "REPAIRED (documented and enforced)", "-"),
    ("C-18", "Phase 3 (planner concern, reproduced in Phase 4)", "V16 symbolic encoding took min over ALL candidate forcing "
     "sources", "V16-S1/S2 three/four-world structures: frozen encoding SAT (an original policy violates the round-2 bound)",
     "inactive source with smaller latest start", "capacity_phase3_symbolic.P3.rules(rounds=2)", "V16 bounded evidence for "
     "T3.5/T3.6", "active-source encoding P4; V16 rerun on all 24 records", "symbolic4 stage; v16_rerun stage",
     "repaired encoding UNSAT on the targeted structures", "engine and checker were never affected (per-source FORCE)",
     "REPAIRED (symbolic evidence regenerated)", "Phase 3 V16 UNSAT results are superseded"),
    ("C-19", "Phase 3 (documentation)", "symbolic counts and domains misdescribed", "201 UNSAT / 48 SAT controls / 1 UNSAT "
     "control / 20 vacuous; durations [1/2,6], deadlines [0,40], releases fixed", "report error", "PARAMETER_SYMBOLIC_VERIFICATION",
     "symbolic claims", "FINAL_SYMBOLIC_VERIFICATION.md recounts from raw rows", "audit group E", "-", "none",
     "CORRECTED", "-"),
    ("C-20", "Phase 3 (independent audit)", "T3.12 claimed certificate soundness too broadly", "C-13, C-14", "verifier and "
     "converter obligations conflated", "CERTIFICATE_SOUNDNESS", "T3.12", "narrowed to T4.1-T4.3 with obligations O1-O6",
     "-", "-", "none", "NARROWED", "general certificate soundness beyond the documented rule set is not claimed"),
    ("C-21", "Phase 3 (independent audit)", "T3.6 convergence argument ignored late releases / infinite values", "-",
     "unbounded value lattice", "INFORMATION_CAPACITY_FEEDBACK", "T3.6", "restricted (boolean components; round cap)",
     "-", "-", "none", "RESTRICTED", "numeric fixpoint convergence open"),
    ("C-22", "Phase 4 (final campaign, self-detected)", "legacy_certificates stage labelled the r2 W01 certificate file "
     "REJECTED_INVALID_MATHEMATICAL_PROOF", "r2 certificates/W01_implication_D34.json: checker raised 'too many values to "
     "unpack'", "file written with the display serializer (jsonable: '(2+1t)') instead of the checker wire form (dump)",
     "capacity_phase4_study.legacy_certificates_job (frozen); scripts/capacity3_manifests.py (Phase 3 writer)",
     "legacy certificate classification only", "scripts/capacity4_legacy_normalize.py: strict display->wire parser; the "
     "normalized content verifies (CONDITIONED_ACQUISITION_NECESSITY_VERIFIED) and equals the Phase 4 re-issue field by "
     "field; frozen stage row retained, superseded for reporting", "legacy_certificates/normalized.json",
     "-", "no bound or verdict affected; the stored file is not, as stored, machine-checkable",
     "RECLASSIFIED (VALID_LEGACY_CONTENT_DISPLAY_SERIALIZATION)", "future exhibit writers must use dump()"),
]]

ASSUMPTIONS = [
    ("A1", "finite world support, positive rational masses, rational data", "all", "validate(); Fraction arithmetic"),
    ("A2", "only backbone identities informative", "T3.2-T3.5", "UNSUPPORTED_INFORMATIVE_DISCRETIONARY"),
    ("A3", "start-independent backbone durations and outcomes", "T3.2, T3.4", "UNSUPPORTED_START_DEPENDENT_OBSERVATION"),
    ("A4", "world-invariant backbone releases; no public releases", "T3.2, T3.3", "engine/checker/reference reject"),
    ("A5", "TIMED dispatch with observation-before-dispatch; LOCAL_COMPLETION_EVENT and INFORMATION_EVENT policies are "
           "TIMED policies (necessary deductions only); exact references support TIMED and LOCAL_COMPLETION_EVENT",
     "T3.2, T3.4, references", "capacity_semantics.CAPABILITIES (C-17)"),
    ("A6", "constant renewable capacities; nonnegative demands and charges; irreversible budgets; regular objectives",
     "T3.1, T3.7-T3.9", "validate(); capacity_objective.validate"),
    ("A7", "every duration is positive", "T3.1, T3.2", "ENFORCED: BackboneModel.errors() (INVALID_WORLD_FIELDS) through "
     "validate(); plus independent require_positive_durations at engine, checker, reference and master (C-16)"),
    ("A8", "symbolic checks bounded to enumerated structures and boxes (durations [1/2,6], deadlines [0,40]; releases, "
           "demands, capacities, charges fixed)", "V-checks", "BOUNDED_VERIFICATION"),
    ("A9", "exact references exact only within their state/time budgets and contract", "X10, B4, OPT", "LIMIT rows excluded"),
    ("A10", "DEADLINE deductions only for identities in M_w (evidence-ready completion)", "T3.5, T4.1", "checker (C-13)"),
]

PROHIBITIONS = [
    "General finite-capacity exact scheduling.", "General expected-objective exact optimization.",
    "Universal solver superiority.", "Universal speedup (exact search is as fast or faster on tiny models).",
    "Broad production VLM acceleration.", "Broad natural-agent adoption.",
    "Definitively novel resource-dependent information (prior-art review partly abstract-only).",
    "Universally complete propagation (LE is not exact; 7 substantive gaps unchanged).",
    "318 structurally distinct mathematical graphs (313 numeric configurations, 183 labeled signatures).",
    "All 88 corrupted certificates rejected (88 = 70 rejected corruptions + 18 controls).",
    "All 88/106 improvements attributable solely to the new mechanism (generic scenario grouping contributes).",
    "General human-reviewed mathematical correctness (HUMAN_REVIEW_PENDING).", "Guaranteed ICAPS acceptance.",
    "Certificate soundness beyond the documented rule set and the PRESENT/INFEASIBLE conversions.",
    "Finite convergence of numeric propagation values (T3.6 restricted).",
    "Closedness of the multidimensional deadline relaxation (open).",
    "V16 Phase 3 symbolic results as evidence (superseded by the repaired encoding).",
    "External superiority over the strongest retained Phase 2 PSPLIB bounds (0/96 improvements).",
    "Hard real-time budget guarantees (external solver calls are not interruptible).",
    "Twelve distinct structural families solved (all 12 mechanism closures are in the deep family).",
]


def md_table(rows, cols, head=None):
    head = head or cols
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")).replace("|", "/").replace("\n", " ") for c in cols) + " |")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    from openvlharness.parsec_vl.research.capacity_semantics import CAPABILITIES, INTERFACES

    for t in THEOREMS:
        t["human_review"] = HR
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "FINAL_THEOREMS.json").write_text(json.dumps({"schema": "capacity-phase4-theorems-v1", "theorems": THEOREMS},
                                                          indent=1) + "\n")
    (a.out / "correction-ledger.json").write_text(json.dumps(CORRECTIONS, indent=1) + "\n")
    (a.out / "capabilities.json").write_text(json.dumps(CAPABILITIES, indent=1) + "\n")
    DOCS.mkdir(parents=True, exist_ok=True)
    note = "Generated by `scripts/capacity4_registers.py` (edit the script, not this file). No entry has had human " \
           "mathematical review (status HUMAN_REVIEW_PENDING).\n\n"
    (DOCS / "FINAL_THEOREM_REGISTER.md").write_text(
        "# Final theorem register and ledger (authoritative; supersedes earlier registers)\n\n" + note +
        md_table(THEOREMS, ["id", "previous", "statement", "assumptions", "proof", "depends", "semantics", "resources",
                            "counterexamples", "validation", "prior_art", "disposition"]) +
        "\n\n## Detail fields\n\n" + "\n\n".join(
            f"### {t['id']}\n\n" + "\n".join(f"- **{k}**: {v}" for k, v in t.items() if k != "id") for t in THEOREMS) + "\n")
    (DOCS / "FINAL_CORRECTNESS_REPAIRS.md").write_text(
        "# Final correction ledger (C-1 ... C-22)\n\n" + note.replace("No entry has had human mathematical review "
                                                                      "(status HUMAN_REVIEW_PENDING).", "") +
        "Identifiers C-1 ... C-12 are unchanged from Phases 2-3; C-13 ... C-22 are new in Phase 4. PD-1 (Phase 3 "
        "external per-task budget) remains a protocol deviation record, now superseded by the C-11 repair.\n\n" +
        md_table(CORRECTIONS, list(_C)) + "\n")
    (DOCS / "FINAL_ASSUMPTION_LEDGER.md").write_text(
        "# Final assumption ledger\n\n" + md_table([dict(zip(("id", "assumption", "used", "enforcement"), x))
                                                    for x in ASSUMPTIONS], ["id", "assumption", "used", "enforcement"]) +
        "\n\nOutside scope: multi-mode work, preemption, time-varying capacity, continuous distributions, informative "
        "discretionary identities, start-dependent observations, public or world-dependent backbone releases (rejected).\n")
    caps = [dict(feature=k, **{i: v.get(i, "-") for i in INTERFACES}) for k, v in CAPABILITIES.items()]
    (DOCS / "FINAL_SEMANTICS_CAPABILITIES.md").write_text(
        "# Machine-readable capability declarations (capacity_semantics.CAPABILITIES)\n\n" +
        md_table(caps, ["feature"] + list(INTERFACES)) + "\n")
    (a.out / "prohibitions.json").write_text(json.dumps(PROHIBITIONS, indent=1) + "\n")
    print("registers written:", len(THEOREMS), "theorems,", len(CORRECTIONS), "corrections")
    return 0


if __name__ == "__main__":
    sys.exit(main())
