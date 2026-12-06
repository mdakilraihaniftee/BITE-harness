# Direct final research questions (Sections 145–153)

## Conventions

- R4 = `outputs/parsec_vl/icaps2027-capacity/additional-phase4-20261205-r1`; r2 = the frozen Phase 3 run.
- "Freeze" means `R4/FINAL_NUMBERS_FREEZE.json`; "audit" means `R4/audits/audit.json` and `R4/VERIFICATION.md` (overall PASS).
- Audit groups B–D re-execute every counterexample live against the current code.
- No result has had human mathematical review (HUMAN_REVIEW_PENDING).

## 145. Correctness

1. **Yes.** The frozen Phase 3 checker accepted the forged W03 DEADLINE certificate (`JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED`). This was reproduced twice:
   - from the r2 anonymous archive (FINAL_REPRODUCIBILITY.md, command 5);
   - from the frozen sources (`R4/counterexamples/phase3_frozen_counterexamples.json`).
2. **Yes.** It is rejected with `DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP` (audit B, live).
3. **Yes.** The checker recomputes membership of o in M_w from the model. It does not read it from the certificate. `deadline_controls` 10/10 cover mandatory, optional, missing and forged membership.
4. **Yes, where the semantics allows it.**
   - DEADLINE premises apply only to mandatory identities.
   - Optional identities may finish after the evidence-ready date, and no deadline fact is derived for them (C-13; deadline controls 10/10).
5. **Yes.** The frozen master with the converted EARLIEST certificate gave 13/2, while the exact original optimum is 11/2 (audit B).
6. **Yes.** EARLIEST and other timing-only targets are rejected with `CONVERSION_UNSUPPORTED_TARGET` (`conversion_matrix` 45/45; audit B).
7. **No.**
   - Only PRESENT→implication and INFEASIBLE→conflict conversions are accepted, after scope, query, core and target validation (T4.2).
   - A valid EARLIEST certificate remains a valid timing fact but cannot create a purchase.
8. **Yes.** The frozen reference returned INFEASIBLE_PROVEN for `require` on an optional identity; the correct value is OPTIMAL 1 (audit B).
9. **Yes.** `require` now means acquisition (C-15). When `require` leaves M_w, the reference switches to ALL_LEGAL enumeration (`reference_controls` 16/16).
10. **Yes.** `done()` demands that every query-required identity has been launched, so search cannot stop early (control 27-required-optional: OPTIMAL 1, completion 2, replayed).
11. **Yes.**
    - 120/120 scalar certificates verify under v2.
    - 604/604 mutations are rejected.
    - The forged param-063 root 13/3 is rejected live (audit A of the Phase 3 groups; audit B).
12. **Yes.** W22 = 11, ALL_LEGAL for local-event dispatch; the false 12 is not reintroduced. 35 local rows: 0 required-only differences.
13. **Yes, within the state/time budget.** Both come from the nondominated frontier (`frontier_objectives`). W28 gives 32/3 for weighted (not the false 34/3) and (10, 2/3) for lexicographic.
14. **Yes.** Fresh X5 statuses: EXACT_ATTAINED 170, CERTIFIED_RATIONAL_BRACKET 9, COVER_LIMIT 4. A bracket is never reported as equality (C-5).
15. **Yes.**
    - X6 is a valid lower bound.
    - It is labelled exact only when the cells were enumerated and every inner X5 is exact (C-7, C-10).
    - Statuses: NO_CHARGE_TERM 59, CELLS_ENUMERATED 96, CELL_LIMIT_FALLBACK 23, TIME_LIMIT_PARTIAL 5.
16. **Yes.**
    - Positive durations are checked independently at the model validator, engine, checker, reference and master (C-16).
    - The zero-duration model is rejected before any rule fires (audit B; `semantic_controls` A7-* rows).
17. **Yes (Outcome B, C-17).**
    - INFORMATION_EVENT policies are timed policies, so necessary deductions stay valid.
    - The exact and flexible references reject the query (UNSUPPORTED, live).
    - No deduction or optimization interface declares EXACT (audit D).
18. **Yes, one.**
    - C-22: the r2 legacy W01 certificate file was written in display serialization, not checker wire form.
    - The frozen stage labelled it REJECTED_INVALID_MATHEMATICAL_PROOF. After normalization it verifies and equals the Phase 4 re-issue.
    - It is a reporting and serialization defect, not a mathematical one.
    - A further evidence-accounting caveat: flex-084 is a 10⁻¹⁸ float artifact (H-12).
19. **None known.**
    - Confirmatory: 0 bounds above an exact optimum.
    - Historical: 0 bounds above a verified upper bound or known optimum.
    - PSPLIB: 0 violations.
    - All known invalid lower bounds (the 13/2 master, the param-063 13/3, the forged historical interval) are rejected live.
20. **None known.**
    - Every OPTIMAL reference result passes internal replay.
    - 636/636 strict-below queries are UNSAT.
    - Forged exact intervals and wrong known optima are rejected (audit B).

## 146. Runtime and operational

21. **Yes.** The six historical records and scale3-deep-64-32-2-2 hit the external process budget in r2 (PD-1).
22. **Yes.** `Budget` is charged inside the batch-combination loop and the frontier merge (`budget_regression`: 5,001 work units, 1 state).
23. **Yes.**
    - `child()` budgets charge their parent.
    - `cut_loop` passes the remaining budget to each master solve.
    - Group bounds use per-group child budgets.
24. **Yes.**
    - The master returns MASTER_NODE_LIMIT with the valid root bound.
    - `cut_loop` keeps the last iterate.
    - Completed groups are kept.
    - Example: deep-64 returned a master node limit at 1,021 s with the root bound retained.
25. **Yes.**
    - Every stage runs the OR-Tools comparator with `cp_seconds=0`.
    - Limits produce explicit rows (`LIMIT_PROCESS_TASK_BUDGET`), never silent omission.
    - Structural components are recorded before optional comparators.
26. **Yes.** `numeric_regression` passes 19/19. PSPLIB has 96/96 rows and 0 errors.
27. **Yes.**
    - `capacity_numeric.exact` parses rational strings, integers, finite decimals and `inf`.
    - It rejects binary floats, NaN, booleans and status strings.
28. **Yes.** All six evaluate, with X11 equal to the archived lower bound (no gain).
29. **Yes.** It completes:
    - 630/630 certificates verified;
    - implications in 1,903 s;
    - master node limit with the valid root bound.
30. Remaining limits:
    - level-E oracle calls inside `cut_loop` are not interruptible (one call took 1,113 s; H-11);
    - master node limits;
    - the reference state/time budget (assumption A9);
    - X6 cell limits (23 fallbacks, 5 partial);
    - X5 cover limits (4).
31. **Yes.** No hard real-time guarantee and no speed advantage are claimed. Timing is never used as acquisition evidence.

## 147. Certificate

32. **Yes.** Every primitive rule is documented in CERTIFICATE_PROOF_OBLIGATIONS.md (rule-level matrix).
33. **Yes, for the documented rule set.**
    - Each premise kind, value and strictness is re-derived (T4.1, obligations O1–O4).
    - DEADLINE now checks membership (C-13).
34. **Yes.**
    - Conditional facts carry a condition, a direction and an interval.
    - PRESENT is distinct from EARLIEST and DEADLINE.
    - The converter accepts only PRESENT and INFEASIBLE.
35. **Yes.** Two conversions are authorized; every other target is rejected (conversion matrix 45/45).
36. **Yes.**
    - The conversion matrix includes valid certificates submitted to the wrong interface.
    - Expected-objective queries are rejected for all 120 scalar certificates.
37. **Yes.** Strict right endpoints are kept unless closedness is proved. Point-only certificates are accepted only at the point (T3.7).
38. **Yes.** The core is re-checked by the converter. Cuts are confirmed by exact-reference slack queries (479/479).
39. **Yes.** The checker requires a DAG of earlier steps, with premise kinds checked semantically.
40. **Yes.** Duplicate expenditure constraints are deduplicated by key in the master. `master_regression` passes 3/3.
41. **Yes.**
    - Expected master values are re-verified exhaustively on the witnesses (29/29).
    - Master ≤ exact original optimum on all 318 records.
42. **Yes.** T4.3 states that the master optimum is not the original optimum. Original optimality needs the exact reference, replay and strict-below SMT.
43. Shared components:
    - only the floor recomputation (`capacity_scalar_certificate._floors`, `capacity_expected.floors_of` over `capacity_windows.prepare`);
    - plus model validation, fingerprinting and `Fraction`.

    The checker has its own `Val`, `distinguishing`, `legal` and `overloaded`.
44. Trusted base:
    - `Fraction` and the interpreter;
    - model validation;
    - fingerprint;
    - `fits`;
    - the floor recomputation.

    Everything else is checked. Original optimality and X10 values are outside the certificate boundary (CERTIFICATE_TRUST_BOUNDARY.md).
45. Limitations the paper must state:
    - soundness is relative to the documented rules and the two conversions;
    - FLOOR trusts the shared floor code;
    - ENERGETIC and SHAVE steps are point-only;
    - certificates certify necessary conditions, not optimality;
    - there has been no human review.

## 148. Mathematical

46. **Complete as written, reaudited against `NORMAL_FORM_PROOF.md`. Not human-reviewed.** The assumptions are:
    - ample capacity;
    - a predecessor-closed, start-independent backbone;
    - invariant residual data;
    - noninformative discretionary identities.
47. **Complete as written.** T1 is presented as the closed form of the known DC latest-start propagation, extended to chosen presence. Equality in the release-floor test is allowed.
48. **Yes.** LA is proved from NF and T1 (capacity-free).
49. **Yes.** MB attains every coordinate simultaneously with the greatest-table policy (capacity-free).
50. **Yes, as a lemma.** C2 is relaxation monotonicity: necessary conditions transfer to finite capacity. Disposition: SUPPORTING_LEMMA, KNOWN_SPECIALIZATION.
51. **Yes, under the final assumptions** (A7 positive durations, observation at completion, the stated distinguishing channels). Bounded symbolic check: V13 24 UNSAT. Not human-reviewed.
52. **Yes.** T3.4 requires x < d, or x ≤ d only when the separation fact is strict. V14 is UNSAT on 21 structures; 3 are VACUOUS.
53. **Yes, within the model.** The channels are a duration difference observed at completion and an outcome difference observed at completion. The omitted-channel control (V13) is SAT on 2 structures, which shows that both channels are needed.
54. **Yes.**
    - With a non-strict premise, launching exactly at the distinction date is legal.
    - The weakened premise is SAT, the strict V14 is UNSAT, and the equality control is SAT on 20 structures.
    - One control is UNSAT (non-informative on W23b-ambiguous-two-world) and 3 are VACUOUS.
55. **Yes, for the repaired checker** (T3.5; DEADLINE restricted to M_w).
56. **Restricted** (T3.6, C-21).
    - Boolean presence and order components change monotonically.
    - Termination is by the round cap with a sound partial state.
    - General numeric convergence is not proved (H-10).
57. **Yes, as necessary implications** (T3.7, T4.2). Only PRESENT and INFEASIBLE convert, on the certified interval.
58. **Yes.** T3.8: every original feasible policy maps to a feasible master point, so X7, X8 and X9 are ≤ OPT (T4.3).
59. **Yes.** It is scoped to the normalized windows relaxation with heterogeneous positive rays. It is supplementary and not a finite-capacity exactness claim. The forged 13/3 is rejected.
60. **No.** Multidimensional closedness is open (CL, UNSUPPORTED_OR_OPEN).
61. **Yes, as supporting results (CX).** They are standard reductions and were not re-proved in Phase 4. Polynomial fixed-query propagation is not polynomial expected optimization.
62. Narrowed statements:
    - T3.12 → T4.1–T4.3;
    - T3.5 (DEADLINE membership);
    - T3.6 (restricted);
    - C2 (lemma);
    - T1 (closed form of known propagation);
    - INFORMATION_EVENT scope (C-17);
    - V16 encoding (C-18).
63. Unresolved:
    - multidimensional closedness;
    - general numeric convergence;
    - the conjectures CJ;
    - the novelty of MB, T3.2, T3.4 and T3.8 against Colvin & Maravelias (B5, full text not read).
64. The deepest result is the capacity-free exact acquisition structure, NF → LA → MB: least paid sets and minimum vector budgets attained simultaneously.
65. For the paper: the exact capacity-free structure (NF, T1, LA, MB), together with the resource-conditioned cross-world purchase deduction (T3.2 → T3.4) and its sound use in the expected master (T3.8).

## 149. Independent validation

66. **Yes.** 318/318 expected values are identical to r2.
67. **Yes.** 318/318 robust values are identical.
68. **636 / 636** strict-below queries are UNSAT (318 expected + 318 robust).
69. **No** SAT counterexamples were found.
70. **All of them.** Every OPTIMAL reference result runs an internal independent replay that raises an error on mismatch. This covers the 636 confirmatory optima plus the witness, gap, flexible and historical stages.
71. **Yes.** 479/479 are confirmed; 0 invalid, 0 limit.
72. **Yes.** 1,157 verified; 0 rejected.
73. **Yes, and more.** 727/727 verified: the 97 in r2 plus 630 from the deep-64 layout that r2 lost.
74. **No.**
75. **No.** 0 field differences across 324 records.
76. **Yes.** Aggregates were regenerated from raw rows and are identical (audit G).
77. **Yes.**
    - The frozen encoding is SAT on S1 and S2, so the defect is reproduced.
    - The repaired active-source encoding is UNSAT on all 24 records.
    - The engine and checker were never affected (C-18).
78. **Yes** (C-19):
    - durations [1/2, 6];
    - deadlines [0, 40];
    - releases fixed;
    - 26 configurations (24 records + 2 group-packing), 18 structure keys.
79. 270 symbolic rows in total:
    - 218 theorem-property rows (201 UNSAT, 17 VACUOUS);
    - 52 control rows (48 SAT, 1 UNSAT, 3 VACUOUS).
80. Ineffective symbolic results:
    - 17 VACUOUS theorem rows (V11 8, V14 3, V15 3, V20 3), where the premises are unsatisfiable on those structures;
    - 3 VACUOUS controls;
    - 1 non-informative UNSAT control on W23b.

    All symbolic checks are bounded and are not proofs.

## 150. Experimental

81. **318** supported and evaluated out of 324 attempted.
82. **313** distinct numerical configurations.
83. **183** labelled structural signatures.
84. **106** previous X6 gaps.
85. **24** are closed by X7 (29 are closed or material).
86. **68** are closed or materially reduced by X9 (50 closed).
87. **88** are closed or materially reduced by X11 (74 closed).
88. **20** (88 − 68) need generic scenario grouping.
89. Attribution:
    - X7 (pure conditioned forcing) is responsible for 29 closed or material, 24 closed;
    - X9 adds the certified relaxation cuts (68).

    The isolated mechanism therefore accounts for 24 of 106 closures.
90. Sampled cohort: 124 records, 13 gaps. All 13 are closed by X9 and X11; X7 closes 10.
91. Structured cohort: 194 records, 93 gaps.
    - X11: 61 closed, 75 closed or material.
    - X9: 55 closed or material.
    - X7: 14 closed.
92. See FINAL_BENCHMARK_RECONCILIATION.md §3.
    - Gaps occur in 15 structured families plus the broad `terminal` topology. competing_chains and 10 broad topologies have none.
    - forced_purchase is 5/5 closed; terminal is 5/5 closed.
93. **Weakly.** The sampled generator yields few gaps (13/124), so the evidence rests mainly on designed families.
94. **12** close with X7 as the first improving arm. X11 closes 20 in total; 7 of those need grouping (X10) and 1 comes from LB.
95. **Yes.** All 12 mechanism-first closures lie in the `deep` generator family (flexible IDs ≡ 4 mod 12).
96. Robust gaps:
    - confirmatory: 38 old robust gaps, 13 closed;
    - retrospective: 6 robust gaps, 1 closed, 1 reduced.
97. **No.**
    - Phase 4 per-record time is 2–3× Phase 3.
    - One scaling cut loop took 1,174 s.
98. Stronger conventional methods:
    - generic scenario grouping X10 beats LE on 30 of 165 models (LE beats X10 on 20);
    - B4 beats LE on 14 of 165;
    - on PSPLIB the retained Phase 2 bounds are never improved.
99. **0 / 96** PSPLIB improvements over the strongest retained Phase 2 lower bound. Historical: 1 non-material improvement and 0 closures.
100. Claims E1–E3 for the main paper:
     - X11 closes or materially reduces 88 of 106 gaps;
     - grouping contributes 20 of these;
     - X7 alone closes 24;
     - 0 bounds exceed an exact optimum.

## 151. Historical and external

101. **Yes.** 348/348 records have the original policy replayed.
102. **295** records have a known optimal value.
103. **291** stored intervals match.
104. **8** are supported by archive provenance only.
105. **49** remain unresolved (no exact value; 53 records have no known value).
106. **Yes.** 57/57 open intervals were attempted, with 0 process limits.
107. All **57** evaluated records are retained. 0 violations.
108. **1** improves the strongest historical lower bound: closeout-fresh-031, 35449/7 → 35494/7.
109. **0** improvements are material (≈ 1.0% of the width).
110. **0** original intervals are newly closed.
111. **0** genuinely new optima.
112. **Yes.** 96/96 overlays are accounted for, with 0 errors.
113. **0.**
114. The defensible external claim:
     - the certified deductions are valid on PSPLIB j30 overlays (0 violations);
     - level E strengthens the uncapacitated root on 22 of 96;
     - they do not improve the strongest retained Phase 2 bounds.
115. **No.** There is no basis for a production acceleration claim.

## 152. Originality

116. Earliest-start (ES) policies (Möhring–Radermacher–Weiss) and CSTN earliest execution strategies. Neither gives simultaneous time and paid-set dominance.
117. **Not found.** Paid-set dominance does not appear in the CSTN family (presence is label-fixed) or in ES policies. B5 is unresolved.
118. Relaxation monotonicity. It is a known specialization and is presented as a lemma.
119. Separately:
     - difference sets and DC propagation (Comin–Rizzi; Hunsberger–Posenato–Combi);
     - detectable precedence (Vilím);
     - indistinguishability (Goel–Grossmann).

     Their combination into a resource-conditioned distinction bound was not found.
120. **No direct equivalent was found.** CSTNUR "resources" are agents, not cumulative capacity, and DC checking does not price presence. B5 remains the main unresolved risk.
121. **Partially.** T3.4 follows from the conditional NAC once a lower bound on δ exists. The novelty rests on the resource-conditioned bound T3.2, not on the logical step.
122. **Not found as a class.** The LBBD scheme is known; this cut family was not found.
123. Inherited from ordinary resource propagation:
     - disjunctive ordering, detectable precedence and energetic reasoning (T3.1);
     - the fixpoint propagation loop.
124. Inherited from logic-based Benders decomposition:
     - the master/subproblem cut-generation scheme;
     - the use of nogoods.
125. Inherited from scenario grouping: X10 entirely (Sandıkçı et al. 2013; Ryan et al. 2020).
126. What remains differentiated:
     - simultaneous least paid sets and minimum vector budgets under progressive information (NF, LA, MB);
     - the resource-conditioned cross-world purchase deduction (T3.2 → T3.4) and its certified use in an expected master (T3.7, T3.8);
     - Theorem P with heterogeneous rays (supplementary).
127. Narrowed originality claims:
     - T1 (closed form of known propagation);
     - C2 (lemma);
     - T3.4 (immediate from NAC given T3.2);
     - T3.5 (standard propagation);
     - X10 (used, not contributed);
     - "new decomposition" and "new propagation framework" (withdrawn).
128. Literature-unresolved:
     - MB, T3.2, T3.4 and T3.8 against Colvin & Maravelias 2008/2010/2011;
     - P against Carlier–Jouglet–Sahli 2024 (full text);
     - the Menon–Fukasawa 2026 multistage batch paper.
129. **No.** No direct theorem-level equivalence was discovered.
130. Use the conservative recommended statement in FINAL_NOVELTY_STATEMENT.md. The "first work" variant is usable only after B5 has been read in full, and still with "to our knowledge".

## 153. Publication

131. The three contributions:
     - (C1) the exact capacity-free acquisition structure (NF, T1, LA, MB);
     - (C2) the transfer to finite capacity as necessary conditions (C2 lemma);
     - (C3) capacity-conditioned separation and forcing (T3.2, T3.4), used through certified deadline-charge implications in an expected master (T3.7, T3.8, T4.1–T4.3).
132. Main paper: NF, T1, LA, MB, T3.2, T3.4, T3.8, plus the W01 witness (T3.10–11).
133. Supplement:
     - C2 proof, T3.5, T3.6 (restricted), T3.7;
     - T4.1–T4.3;
     - Theorem P;
     - complexity (CX);
     - the negative boundary results N3.x.
134. Main paper:
     - Table 1: headline arms;
     - Table 2: cohorts and baselines;
     - Table 3: retrospective gaps;
     - the W01 figure.
135. Negative findings that must remain visible:
     - 0/96 PSPLIB improvements;
     - 1 non-material historical improvement;
     - X10 stronger on 30/165;
     - 7 unchanged substantive gaps;
     - deep-family concentration;
     - no speed advantage;
     - LE not exact;
     - the oracle is not interruptible.
136. Recommended title: "When Contention Delays Information: Exact Acquisition Structure and Certified Purchase Deductions for Deadline-Constrained Scheduling under Progressive Information" (MANUSCRIPT_DRAFT.md). The final choice belongs to the authors (H-4).
137. **Yes.** Three abstract variants exist (ABSTRACT_DRAFTS.md), including a conservative one, and each was checked against the claim register.
138. **Yes, as automated review judges it.** The exact and finite-capacity regimes are separated, and every number is bound to the freeze. Human review is pending.
139. **Yes.** The master optimum is never presented as the original optimum. Exactness is limited to the capacity-free regime and the references.
140. **Yes.** It reports the 0/96 PSPLIB result, 1 non-material historical improvement and 0 closures.
141. **Yes.** `scripts/capacity4_claims.py` refuses to write if any claim-bound number disagrees with the freeze (audit H).
142. **Yes, subject to the human upload decision (H-9).** The evidence is `delivery/anonymous-review.zip` with its anonymity scan; see FINAL_REPRODUCIBILITY.md and `delivery/extraction_verification.json`.
143. **Yes.** Mode A runs from `standalone-core.zip` with the standard library in about 5 s.
144. **Yes.** Mode B is `scripts/run_icaps_capacity_phase4.sh full` (about 45 min with 12 workers). OR-Tools, z3 (system library) and the public PSPLIB j30 archive are needed.
145. **No.**
146. Still needed for author approval:
     - human proof review of the main-paper results (H-1);
     - B5 full-text reading (H-2);
     - citation verification (H-3);
     - compilation in the official kit (H-4);
     - authorship decisions (H-5).
147. Mathematical correctness: **9.0 / 10** (FINAL_STOP_DECISION.md).
148. Theoretical contribution: **8.9 / 10**.
149. Originality: **8.1 / 10** (unchanged; B5 is unresolved).
150. ICAPS short-paper readiness (research material): **9.4 / 10**.
151. ICAPS long-paper readiness (research material): **8.8 / 10**. The manuscript itself is not ready: it is uncompiled and the citations are unverified.
152. Largest risk: Colvin & Maravelias (B5) may already contain a resource-conditioned distinction or forced-acquisition result. That would narrow C3, and C3 is the paper's main finite-capacity novelty.
153. **No.** The remaining risks are review, prior art and manuscript, not methods.
154. **Yes.**
155. Remaining actions for the human authors: H-1 to H-13 in FINAL_AUTHOR_HANDOFF.md, with the P0 items H-1 to H-6 first.
