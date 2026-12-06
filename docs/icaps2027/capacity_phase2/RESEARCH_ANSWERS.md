# Direct research answers (task §160–166)

All counts come from the final run
`outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3`
(`NUMBERS_FREEZE.json`), unless a different source is named.

## §160 Correctness and evidence

1. **Was the 53-vs-3 defect reproduced?** Yes. On `shared-information-0`, an
   expected query with offset −100 gave the "bound" 53, with an intermediate
   robust value of 104. A feasible policy has expected value 3. Preserved in
   `counterexamples/expected_offset_53_vs_3_pre_repair.json`.
2. **Cause.** Expected queries accepted offset and slope fields. These were
   forwarded to the intermediate robust frontier, and the shifted affine scalar
   was then read as a physical completion time.
3. **Repair.** One contract, `capacity_objective.validate`, and one evaluator.
   Expected and mean queries reject scalar fields, and lifts use only the
   canonical common robust ray. See `OBJECTIVE_CONTRACT_REPAIR.md`.
4. **Are incompatible fields rejected consistently?** Yes, in every public
   route: 7 regression corruptions and 5 fresh audit corruptions are rejected,
   and route consistency holds for all 5 modes (Audit A).
5. **Does every certificate bind the query?** Yes:
   * interval certificates (v2) bind `objective_identity`;
   * scalar certificates bind the objective, the level and the model
     fingerprint.

   Audit H rejects certificates issued for another objective, level or model.
6. **Historical exact values independently known.** 295 known optimal values
   in total:
   * 251 re-verified by the exact original reference;
   * 36 supported by a matching replayed interval;
   * 8 supported by archive provenance only.
7. **Stored intervals with equal endpoints.** 291 of 348; the other 57 have
   positive width.
8. **Attaining policies recovered.** 102, by exact re-derivation plus
   independent replay.
9. **Provenance-limited claims.** 8 known values rest on archive provenance
   only. Four of them still have positive-width stored intervals:
   `pub-heldout-010`, `-036`, `-078` and `-156`.
10. **Does the strengthened audit detect the earlier defects?** Yes.
    * Audit A rejects the 53-vs-3 query pattern.
    * Audit B checks that the exactness flag equals the endpoint arithmetic.
      This is the 95-mismatch class.
    * Audit C includes the five-job witness.
    * Audit H includes the cross-objective certificate.

## §161 Complete energetic reasoning

11. **Five-job witness reproduced?** Yes. The overload is 1 on `[8, 12)`, with
    energy 17 against capacity 16. The task's interval `[15/2, 12)` has excess
    exactly 0; this is recorded as a correction.
12. **Why the old search missed it.** Phase 1 enumerated endpoint pairs only.
    The maximizer's left end, 8, lies on BLN's antidiagonal family
    `O(t) = e + q + p − t`.
13. **Is the new separator complete?** Yes, for classical energetic
    inequalities with rational data (Lemma C).
14. **Proof.** Lemma R reduces the supremum to arrangement vertices. Lemma C
    shows a maximizer has `a ∈ O1` or `b ∈ O2`, and the other coordinate comes
    from an exact one-dimensional sweep. See `INTERVAL_COMPLETENESS_PROOF.md`.
15. **Equivalent literature.** Baptiste, Le Pape and Nuijten (1999/2001), and
    the refinement by Derrien and Petit (CP 2014). The characterization is
    established mathematics.
16. **Independent exact reference.** Enumeration of every vertex of the
    arrangement of `9n + 1` lines, in O(n³) (`capacity_energy.reference`).
17. **Finite interval domain.** Anchors in `O1 = {e, e+p, q}` or
    `O2 = {q, e+p, q+p}`, with the opposite endpoint at a sweep breakpoint. The
    breakpoints include `O(t)`.
18. **Rational and degenerate cases.** All arithmetic is exact `Fraction`.
    Degenerate windows (`q = e`) and zero-width intervals are handled by the
    `max(0, ·)` clamp and the requirement `a < b`. Population B has a rational
    kind.
19. **Complexity.** O(n² log n) per world and resource for production, O(n³)
    vertices for the reference.
20. **How often it improves the previous method.** On Population B: 2/80
    against E3 and 14/80 against E2. Inside whole models, E3 → complete
    changes no fresh root, and E2 → complete changes 4/192.
21. **Failures to detect infeasible schedules.** The separator is a relaxation,
    so it passes some infeasible deadline vectors by design. This is the
    remaining relaxation gap: for example, robust lower < exact optimum in 6/140
    flexible models even with all bounds combined. It never wrongly reports
    infeasibility.
22. **Outside its scope.** Time-varying capacity, edge-finding, not-first and
    not-last reasoning, time-bound adjustment (W4), optional decided presence,
    multi-mode work.

## §162 Original windows and parametrics

23. **Are full transferred windows valid under shared observation capacity?**
    Yes (Fact F and Theorem W). V1 is UNSAT on 24 structures, with the
    non-vacuity controls SAT.
24. **Valid earliest bounds.** Release and precedence earliest starts, plus
    W3(c): non-speculative identities start only after their guard source is
    observed, and adoption children wait accordingly. Backbone forcing W3(a)
    and backward precedence W3(b) tighten latest starts.
25. **Do full windows dominate coarse ones?** Yes, by the nesting proof:
    `q^{W2} ≤ q^{W1}`. They are strictly stronger at the root in 6/120 models
    of Population C, and in 0 development and 0 fresh models.
26. **Do full windows improve ordinary complete energetic reasoning?** Yes.
    W1/W2 over W0 (information-derived jobs and windows over mandatory-only)
    gives 11/120 in C, 9/48 in development and 39/192 in fresh.
27. **Required acquisition regimes.** Mandatory only (W0), forced coarse (W1),
    forced transferred (W2), and W3 with backbone, precedence and guard
    tightening. The thresholds where forced identities disappear are
    essential: dropping them misses roots (P-X).
28. **Forcing transitions without paid-set removal.** The ablation found
    roots at forcing transitions that remove no paid identity, because the
    identity stays forced by another source while its latest start changes.
    The "paid-set removal only" candidate set misses 9/120 roots for this
    reason.
29. **Which affine envelope transitions matter.** Envelope breaks subdivide the
    pieces, but they are not themselves root candidates (P4). Thresholds,
    window roots and zero crossings are the candidates.
30. **Are energetic zero crossings necessary?** Yes. "Incidence thresholds
    only" misses 4/120 roots that lie at interior zero crossings.
31. **Is the scalar relaxation monotone?** Yes (P2; V6 UNSAT on 24 structures).
32. **Is the earliest feasible scalar attained?** Yes (P3). The strict
    incidence inequality is required.
33. **Common-slope theorem.** Theorem P with `b = 1`:
    `t_W ∈ {t0} ∪ Θ ∪ Ω ∪ Z`, computed exactly by S2.
34. **Is heterogeneous affine optimization exact?** Yes (Corollary P-H). It
    was tested on 90/120 heterogeneous, negative or rational rays, with
    S2 = S4 on all 240 comparisons.
35. **Complexity bound.** Polynomial in `m`, `N`, `R` and the bit length
    (Proposition P-C), with explicit counts in `PARAMETRIC_COMPLEXITY.md`.
36. **Horizon-independent?** Yes. Candidates are solutions of small linear
    systems, and no time grid is used.
37. **Rational bit complexity.** Yes. Every candidate is a 1×1 or 2×2 rational
    solve over input-derived lines. Sizes stay polynomial.
38. **Weighted scalar optimization.** Exact within the relaxation
    (Corollary P-W). 80 weighted certificates were checked in Audit A.
39. **Lexicographic optimization.** `(t_W, c(t_W))`. It is valid because charge
    does not increase in `t`.
40. **Strongest new scalar certificate.** The global coverage certificate. It
    partitions `(−∞, t_W)` into floor, budget, monotone-exclusion,
    window-empty, piece and infeasibility items, and adds a feasibility witness
    at `t_W`.
41. **Can the checker verify every excluded region?** Yes. Each item is
    re-derived from the problem through `independent_rows`. Results: 351/351
    certificates verified, 604/604 mutations rejected.
42. **Mathematical counterexamples found.**
    * five-job witness: an omitted antidiagonal;
    * 53-vs-3: an objective-contract defect;
    * the task's `[15/2, 12)` claim: excess 0;
    * smaller candidate sets: 9 and 4 misses;
    * a W3 certificate accepted at W0: an implementation defect, fixed.

## §163 Expected objective

43. **Is the robust-to-expected lift valid under the repaired contract?** Yes
    (X2). It uses only the canonical robust ray.
44. **Can world-specific conflicts be extracted?** Yes. Subset roots `t*_C`
    along `(t on C, +∞ off C)` give strict cuts `OR_{w∈C} T_w > U_w`.
45. **Are the cores mathematically necessary?** Each core is *sufficient*: its
    root alone proves the conflict. Minimality is not claimed. X3 picks the
    best subset, not a minimal one.
46. **Can conflict sets be reduced safely?** Yes. Removing deadlines outside
    `C` is valid by X-M and X-T. V9 is UNSAT on 44 (structure, subset) pairs.
47. **Can multiple conflicts be combined without double counting?** Yes. X4 is
    an exact cover minimum, and one world's delay satisfies every conflict
    containing it.
48. **Does subset reasoning improve the previous lift?** Yes:
    * X3 > X2 in 22/183 fresh models and 5/48 development models;
    * X6 > Phase 1 expected bound in 41/183 fresh models (32 of them sampled);
    * tight on exact optima: 101/140 for X6 against 90/140 for X1.
49. **Direct small-world expected relaxation?** Yes. X5 solves
    `inf{Σ p D : D ∈ closure(F)}` by cut generation. It was exact in 161/183
    fresh models (149 attained, 12 closure) and stalled in 22.
50. **Expected expenditure.** Yes. X6 adds the least expected charge per
    threshold cell, with a valid weaker fallback beyond 256 cells.
51. **Computational classification.** X2/X3 are polynomial per subset
    (Theorem P), with exponentially many subsets, which are enumerated only for
    `m ≤ 6`. X4 is a set-cover-type branch-and-bound, exponential in the worst
    case. X5/X6 are not shown polynomial; binding expected objectives were hard
    in earlier phases.
52. **Strict inequalities and unattained infima.** Cuts are strict, and
    masters optimize the closure. `EXACT_CLOSURE` is reported as an infimum,
    never as an attained value.
53. **Historical objectives.** X6 > Phase 1 combined in 20/348, but it improves
    the reconciled lower bound in **0**. This is a negative result.
54. **Strongest unresolved limitation.** There is no polynomial or
    certificate-backed exact expected relaxation: 22 models stalled, and there
    is no packaged expected certificate. The relaxation gap to the exact
    expected optimum remains in 39/140 flexible models.

## §164 Independent physical references

55. **Flexible observation starts?** Yes. Reference D decides observation
    launches.
56. **Shared observation resources?** Yes. All 140 models in Population D share
    the observation pool.
57. **How is nonanticipativity established?** The support splits only at
    simulated physical events, and one launch batch is common to the whole
    compatible support.
58. **How is circular leakage prevented?** Separation dates are never inputs.
    Information exists only after the simulated completion.
59. **Survival and timing information?** Yes. Worlds split on outcome
    differences and on completion-time differences (durations revealed at the
    shorter completion).
60. **Guards and adoption.** Yes, through the Phase 1 eligibility rule
    (speculative and non-speculative launches, adoption honoured).
61. **Dispatch contracts.** TIMED and LOCAL_COMPLETION_EVENT. INFORMATION_EVENT
    is rejected, as are public and world-dependent releases (Audit G).
62. **Exact original optima established.**
    * Reference D: 280 (140 robust + 140 expected) on Population D;
    * 38 on development (19 + 19) and 54 on fresh (27 + 27).
    All were replayed by the independent verifier.
63. **Exact deadline-feasibility queries.** 280 from Reference A: SAT at each
    robust optimum vector and UNSAT at `(v − 1/1000)·1`, for 140 models.
64. **Reference brackets remaining.** None among attempted models. 165 fresh
    and 29 development models were *not attempted* (outside `m ≤ 3, N ≤ 7` or
    relaxation-infeasible). They remain bound-only.
65. **SAT models that passed physical replay.** Reference A SAT models are used
    as answers; they are not extracted and replayed. Reference D's 372
    optimal policies (280 + 38 + 54) each passed independent replay, with an
    equality assertion.
66. **References that reached limits.** 0. The largest flexible search took
    0.67 s and 17,364 states.
67. **Merely fixed-backbone comparisons?** The Phase 1 CP comparator is fixed
    backbone. It is used only on 56 dedicated models (Audit F), where it agrees
    56/56 with Reference D. None of the shared-pool results depends on it.
68. **Original lower-bound violations?** None in any population.

## §165 Historical and empirical

69. **Strict historical interval improvements over the strongest previous
    evidence:** 7.
70. **Lower endpoints improved:** 0.
71. **Upper endpoints improved:** 7. They are pub-heldout-036, 083, 091, 099,
    203, 211 and 219, all from guided realization.
72. **Genuinely new optima:** 4. They come from reconciliation's exact
    re-derivation, not from the Phase 2 bound methods.
73. **New certificates of already-known optima:** 149.
74. **Matching physical policies recovered:** 102.
75. **Improvements from information-derived windows.**
    * Fresh robust lower bound: 8 strict improvements, all W3-root driven.
    * Flexible: W3 > Phase 1 in 12/140.
    * Historical: 0 over the reconciled lower bound.
76. **Improvements from complete energetic reasoning alone.** Population B:
    2 over E3. Whole models: 0 fresh roots over E3, 4 over E2.
77. **Improvements from generic capacity floors.** These belong to Phase 1
    (X1 and the combined bound) and are carried forward; they are not re-counted
    as Phase 2 gains.
78. **Improvements from conflict-guided construction.**
    * 7 historical upper endpoints;
    * fresh: robust better 5 / worse 14, expected better 17 / worse 24, against
      the matched baseline.
79. **Larger-cohort interval distribution.** Unchanged from Phase 1: 35/60
    exact, with no Phase 2 improvement. Across all 57 open historical records,
    the relative gap is 0.0023% to 24.1%, with median 2.27%.
80. **Previously unresolved larger cases that improve:** 0.
81. **Does the mechanism improve the old PSPLIB overlays?** Barely: W3 >
    Phase 1 on 1/48 and the gap reduced on 1/48, with 22 closed before and
    after.
82. **New shared-resource overlays.** Same pattern: 1/48 improved, 22 closed.
    These overlays are non-dedicated, so Phase 1 CP does not apply to them.
83. **Do gains survive removing the constructed witness families?** Yes:
    * fresh robust: 8/8 improvements are from sampled families;
    * fresh expected: 32/41 are from sampled families;
    * development is mostly structured (7/9 expected).
84. **Families with no improvement.** The historical larger cohort, the
    historical lower bound, the PSPLIB overlays (essentially none), and W3 over
    W2 outside the fresh population.
85. **Computationally difficult families.**
    * The expected hierarchy beyond 6 worlds: full subset enumeration stops at
      `m ≤ 6` (at 4 in the scaling study), and threshold cells are capped at
      256.
    * Reference D beyond `m = 3`, `N = 7`.
    * The 22 X5-stalled fresh models.
86. **Overhead.** Fresh medians: Phase 1 bounds 0.022 s, W3 root 0.005 s,
    X-hierarchy 0.05 s (max 13.7 s), whole row 0.22 s (max 25 s). Scaling to
    64 worlds: root ≤ 0.133 s, hierarchy ≤ 0.61 s.
87. **Strength against the best standard baselines.**
    * Against the Phase 1 best (normalized, relaxation, combined, CP floors):
      robust strict improvements in 8/192 fresh, expected in 41/183.
    * Against exact optima, robust tightness on flexible models: 124 → 134 of
      140.

## §166 Scientific contribution

88. **Strongest newly proved theorem.** Theorem P with P-H and P-W: an exact,
    horizon-independent finite-candidate characterization of the
    information-induced scalar energetic relaxation, with heterogeneous slopes
    and budgets.
89. **Strongest new exact algorithm.** S2 piece following, with global coverage
    certificates.
90. **Most differentiated result.** Expected-objective bounds from world-subset
    deadline conflicts (X3–X6) that are valid for adaptive policies. No
    equivalent was found; the search was not exhaustive.
91. **Established mathematics applied to our model.** ω, the BLN interval
    families, Lemma C's characterization, left-shift dominance (Lemma D) and
    AND-OR search.
92. **Did any originality claim collapse into prior art?** Yes. The "complete
    separator" is BLN. The parametric claim is narrowed by Carlier et al. 2025
    (uniform shift).
93. **Does the parametric result materially strengthen start transfer?** Yes,
    moderately. It turns Phase 1's fixed-query transfer into an exact
    optimization over deadline rays, with certificates. The empirical gain over
    Phase 1 S0 is 10/120.
94. **Is the expected-conflict result substantial?** Moderately. The proofs are
    short (X-T/X-M/X-C), but it is the first bound family here to use
    world-subset structure, and it avoids Stork's trap.
95. **Has finite-capacity applicability improved?** Yes on shared observation
    pools: there is now an exact reference, and Phase 2 bounds are tight on
    134/140 robust and 101/140 expected. Not historically.
96. **Recognizable exactness class?** Only a sufficient condition: the W3 root
    is attained by a verified policy. Observed in 134/140 flexible models when
    combined with Phase 1. There is no structural characterization.
97. **Strongest remaining relaxation-gap obstruction.** Sequencing interactions
    that energetic reasoning cannot see, such as disjunctive pairs and
    precedence-induced idle time. In 6/140 flexible models (robust) and 39/140
    (expected), all bounds stay below the exact optimum.
98. **Has mathematical depth increased?** Modestly. Theorem P's zero-crossing
    analysis and the X hierarchy are new; the separator is not.
99. **Has theoretical contribution increased?** Yes, modestly: exact
    parametric optimization, X-conflict theory, certificates.
100. **Has differentiated originality increased?** Slightly. X3–X6 is
     differentiated; the separator claim collapsed; parametrics are narrowed.
101. **Principal paper contributions.**
     * the start-transfer windows (Phase 1) with the W-hierarchy validity;
     * Theorem P with certificates;
     * world-subset expected conflicts X3–X6;
     * the flexible exact reference as the validation instrument.
102. **Supplementary.** The complete separator repair (BLN), W3(a–c), guided
     realization, the symbolic checks, PSPLIB overlays, historical
     reconciliation.
103. **Exclude.** Any claim that the separator is novel, any claim that guided
     realization is a better heuristic, and any historical lower-bound
     improvement claim.
104. **Largest remaining weakness.** Practical impact on archived and external
     instances is small: 0 historical lower-bound gains and 1/48 PSPLIB. The
     gains are concentrated on generated shared-pool models.
105. **What Phase 3 should investigate.** A packaged, certified exact expected
     relaxation, or a characterization of when X5 stalls. Alternatively, W4
     (capacity-aware tightening of transferred windows) aimed at the 6 robust
     and 39 expected flexible gaps. See `PHASE3_HANDOFF.md`.
106. **What Phase 3 should avoid.** More separator or interval work, more
     historical lower-bound attempts, and heuristic dispatch tuning.
107. **Is further major mathematical development justified?** Only narrowly:
     one targeted direction, closing the expected gap with certificates or W4,
     with a hard stop criterion. Broad new theory is unlikely to change the
     paper's historical or external evidence.
