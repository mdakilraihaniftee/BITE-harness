# Direct research answers (task Sections 188–201; 260 questions)

**Conventions.**

- Evidence is run `additional-phase3-20261205-r2` unless stated otherwise.
- "Confirmatory" means the preregistered populations D (tiny, 100), F (interaction, 144) and G (broad, 74 evaluated).
  Together that is 318 models, of which 106 have a positive X6 gap.
- "Population C" is the retained Phase 2 gap set: 29 substantive gaps.
- Numbers are exact counts from `NUMBERS_FREEZE.json` or stage results.
- Where something is unknown, the answer says so.

## 188. Correctness

1. **Was the false scalar certificate reproduced?** Yes. Against the frozen Phase 2 code, v1 returned
   `GLOBAL_SCALAR_ROOT_VERIFIED` for the forged root 13/3 of `param-063` (true root 88/21). It also accepted the
   certificate for a non-scalar query (`counterexamples/phase2_frozen_reproduction.json`).
2. **Precise failure mechanism?** INFEASIBLE_WINDOW coverage items were checked only at their left end and midpoint.
   Relaxation feasibility can change inside a forcing regime: energetic zero crossings make the excess
   non-monotone in the parameter. So sampled exclusion is not exclusion.
3. **How was global interval exclusion repaired?** Every coverage item now needs a sufficient argument: FLOOR,
   piecewise-constant BUDGET, DEMAND on a threshold-free piece, RIGHT_END_MONOTONE through upward closure, or a full
   scan of the root's left neighbourhood.
   - Modes used on the 120 genuine certificates: FLOOR 120, BUDGET 11, full scan 17, RIGHT_END_MONOTONE 2.
   - All 604 mutations are rejected (C-1).
4. **Does the checker bind the original model and expected query?** Certificate v2 binds masses, budgets,
   capacities, demands, dispatch, level and ray (C-2). Scalar certificates refuse expected and mean queries.
   Regression: `test_conditioned_certificate_binds_model_fingerprint`.
5. **Are incompatible scalar queries rejected?** Yes: 120/120 expected-query presentations were rejected, plus the
   corruption class `NON_SCALAR_QUERY_SCOPE`.
6. **Was the strict local-event counterexample reproduced?** Yes: the claimed optimum was 12, a verified policy
   achieves 11, and SMT at 11 is SAT (W22).
7. **Does the corrected reference include relevant nonmandatory actions?** Yes. Under LOCAL_COMPLETION_EVENT every
   legal identity is enumerated (C-3). TIMED keeps the required union, which is justified by the removal and
   left-shift lemmas.
8. **Is event-driven dominance fully proved for the retained scope?** Partly.
   - TIMED: a written proof (Phase 2 FLEXIBLE_ORIGINAL_REFERENCE.md) recorded as "PROVED (sketch)" and not
     independently reviewed. It is cross-validated by the independent joint reference (140/140) and by Phase 2
     CP-SAT (56/56).
   - LOCAL_COMPLETION_EVENT: exact by construction, because the search branches at exactly the semantic decision
     epochs.
9. **Were the weighted-affine and lexicographic counterexamples reproduced?** Yes. Affine: 34/3 claimed, 32/3
   verified. Lex: (10, 4/3) claimed, (10, 2/3) verified.
10. **Which reference objectives remain exact?** Robust, expected and mean in both references. Affine and lex only in
    the joint reference, through the nondominated frontier; the per-subtree reference refuses them (C-4).
    `min_charge` and `slack` at fixed deadlines are exact in the joint reference.
11. **How were X5 numerical brackets relabelled?** EXACT_CLOSURE was removed (C-5). New statuses: EXACT_ATTAINED
    (Theorem-P ray root), CERTIFIED_RATIONAL_BRACKET, STALLED_WITH_VALID_LOWER_BOUND and COVER_LIMIT. On 183 fresh
    models the retained 149/12/22 became 170/9/4 (the last two are BRACKET and COVER_LIMIT).
12. **Is the multidimensional deadline relaxation closed?**
    - Along every certified ray, the infimum is attained (Theorem P). In r2 no genuinely non-attained infimum was
      identified; the 13 non-exact cases are limits.
    - A general closedness proof for the multidimensional relaxation is **not** given. That remains unknown in
      general.
13. **Was the infinity-inference concern resolved?** Yes. The infinite coordinate is tested explicitly (C-6). The
    branch fired 0 times in 183 fresh models, and no invalid bound had ever been produced.
14. **Is X6 exactness terminology accurate?** Yes after C-7/C-10: CELLS_ENUMERATED plus `X6_exact` (95/183), and
    INNER_BUDGET cells fall back to their relaxed bound.
15. **Was the forged historical record rejected?** Yes, with `LOWER_ENDPOINT_NOT_DERIVED_FROM_RECORDED_SOURCES`.
16. **Corrected historical counts?**
    - Matching intervals: 291 (Phase 1: 188; +103; 0 lost).
    - Established exact values: 299 (295 previously known + 4).
    - Newly matching known-optimum certificates: 102 (149 flags, of which 47 were already matching in Phase 1).
    - Genuinely new optima versus the Additional Phase 1 delivery: **1** (closeout-fresh-027).
    - Archive-provenance-only: 8. Without an established value: 49. Positive-width intervals: 57.

## 189. Gap diagnosis

17. **Positive expected gaps after correction?** 29 among the 140 retained flexible models; the residual group
    falls to 0.
18. **Numerical residuals?** 10, all removed by the C-5 ray root.
19. **Substantive gaps?** 29.
20. **How many relaxed deadline vectors are already original-feasible?** 18 of 29. Nine are infeasible; 2 are
    undiagnosed (X5 COVER_LIMIT).
21. **How many fail only under strict local-event execution?** 4 (feasible under TIMED dispatch).
22. **How many involve ordinary resource packing?** 4 genuine TIMED packing obstructions (flex-034, -070, -106,
    -113). flex-084 is the infeasible upper end of a bracket.
23. **Cross-world deadline infeasibility?** All 9 infeasible points: 4 local-event, 4 packing, 1 bracket end.
24. **Additional compulsory acquisition?** 15.
25. **Joint time–charge trade-off?** 3 (POINT_ACHIEVABLE_TRADEOFF_ELSEWHERE).
26. **Unresolved?** 7 unchanged: flex-003, -027, -034, -043, -070, -083 and -106. Also flex-079 (reduced only).
27. **Does the diagnosis support the original pairwise-only proposal?** No.
    - Deadline-only pair coupling (B4) exceeds X6 on 11 substantive gaps. But 18 of the 29 are two-world models,
      where the "pair" is the whole problem.
    - With `m > 2`, B4 closes 6 of 11.
    - The dominant cause is acquisition (15), which deadline-only coupling cannot see (N3.2 / W24).

## 190. Conditioned separation

28. **Strongest theorem?** T3.2: for every original policy meeting `D`,
    `δ^π(w,v) ≥ min_{h ∈ H_wv} [max(E_wh, E_vh) + min(p_w(h), p_v(h))]`. It is strict when the chosen earliest facts
    are strict, and `+∞` when `H_wv = ∅`.
29. **Channels covered?** Every backbone observation whose duration or outcome differs between `w` and `v`. This
    covers outcome, completion timing and survival (non-completion). Releases must be world-invariant (A4).
30. **Common causal launch?** Launches before the first distinction are common by nonanticipativity. The
    distinguishing observation was launched at the same time `s` in both worlds, and `s` satisfies both worlds'
    earliest facts.
31. **Alternative distinguishing observations?** The bound is the minimum over all of `H_wv`, so an undelayed
    alternative caps it (W08 stays at 2; W07 rises from 2 to 3).
32. **Timing and survival?** Duration differences reveal at `s + min(p_w, p_v)` (proof step 4).
33. **Can resource ordering strengthen observation earliest starts?** Yes: T3.1 + ORDER_EARLIEST. W01 at (3,4):
    `E(H) ≥ 2`, so the separation moves from 1 to 3. At the X5 point of confirmatory models, orders strengthen an
    earliest start in 153 of 318.
34. **Simplest certificate?** A cone of RELEASE/PRECEDENCE, DEADLINE/BACKWARD (latest), ORDER, ORDER_EARLIEST and
    SEP_BASE steps. W01 needs 11 steps (`certificates/W01_implication_D34.json` contains it inside the forcing cone).
35. **Can group resource conflicts strengthen the bound?** Yes. The energetic SHAVE at level E does (W18). In the
    confirmatory populations `LE > LD` on 16 models.
36. **Is the strengthened pairwise relation safe?** Yes, for policies meeting `D` (T3.2 plus T3.5). It is not a
    claim about the normalized information tree.
37. **Max–min closure?** Yes (T3.3). In r2 it never raised a value beyond level D; it appears in 5 certificates
    where an alternative proof exists.
38. **Compact representation?** An `m × m` matrix of rational lower bounds with strictness flags. Closure is `O(m³)`.
39. **Valid lower-bound interpretation?** Yes. It bounds the physical first distinction of every policy meeting
    `D`. It is not exact.
40. **Counterexamples that define its scope?**
    - W23b: ambiguous order, so nothing is derived.
    - W02: delay without acquisition.
    - W25: packing.
    - Unsupported contracts: public or world-dependent releases, informative discretionary identities.

## 191. Additional acquisition

41. **Is forcing proved?** Yes, T3.4 (written proof; no human review).
42. **Exact strict inequality?** `LATEST(v,o) ≤ x` and `SEP(w,v) ≥ d` with `x < d`, or `x ≤ d` when the separation
    fact is strict.
43. **At equality?** Under the post-observation convention, evidence completing at `d` is usable at `d`, so a launch
    at `x = d` can be conditioned on it. No forcing. Regression: `test_equality_boundary_and_permanent_indistinguishability`;
    symbolic control `CONTROL_EQUALITY_PRE_OBSERVATION`.
44. **Physical predecessors?** A forced identity forces its must-succeed predecessors in turn (MANDATORY/PRECEDENCE
    closure). The latest start propagates backward (BACKWARD).
45. **Artifact adoption?** If a forced identity is illegal in `w` (guard or adoption mismatch, never released,
    failed parent), the query is infeasible (FORCED_ILLEGAL).
46. **Can forced purchases break a previously sufficient budget?** Yes. The BUDGET rule makes a point infeasible:
    13 confirmatory X5 points are infeasible by BUDGET at level E, and BUDGET appears in 13 LE certificates.
47. **Expected acquisition expenditure?** Yes.
    - At the X5 point, level E adds necessary acquisitions on 34 confirmatory models: 53 identities in total, extra
      expected charge 1/7 to 4.
    - On Population C, level E captures 24 of the 80/3 pooled fixed-deadline acquisition gap (90%), and the whole
      gap on 12 of 15 rows.
48. **Do several rounds reveal more?** Yes, on some models: W18 needs two rounds, and `LE > LD` on 16 confirmatory
    models. The maximum observed round count is 6.
49. **Circular reasoning?** Every fact cites premises with smaller ids, so the proof cones are acyclic. The checker
    re-derives each step and rejects cycles. Corruption `CIRCULAR_DEDUCTION` is detected.
50. **Finite convergence?** Yes, T3.6 (PROPOSITION) for rational data: the values lie on a lattice and improve
    monotonically. The implementation also caps at 20 rounds.
51. **Complexity of one round?** Polynomial: `O(m·n²·R + m³ + n·m²)` plus energetic checks (COMPLEXITY.md §2).
52. **Strongest propagation guarantee?** Soundness of every fact (T3.5) and finite convergence (T3.6). Completeness
    is **not** guaranteed (O3.1 is refuted).

## 192. Joint optimization

53. **Valid implications?** For every policy, if `T_w < D_w + hi` for all `w` in the core (`≤` when closed), then
    `o ∈ P_v` (T3.7).
54. **Aggregate deadline–charge conflicts?** Yes: `∃ w ∈ core: T_w ≥ D_w + hi`, where BUDGET and charge forcing
    produce the contradiction. The master combines implications and conflicts.
55. **Minimal or sufficient subsets?** Sufficient. The core is the set of deadline coordinates the proof cone
    reads. It is not minimized beyond that.
56. **Can core reduction be verified?** Yes. The checker re-derives the cone using only the core coordinates
    (others at `+∞`); the semantic validator rechecks with the exact reference.
57. **Double-counted expenditure?** The master's `z` indicator counts each (world, identity) charge once, however
    many implications force it. Regression: `test_multiple_conflict_charge_accounting`.
58. **Overlapping deadline conflicts?** Each conflict is a disjunction on thresholds, and the master picks one
    candidate per world, so a delay is counted once per world.
59. **Does the master preserve every feasible original policy?** Yes. Every cut is valid for every original policy
    (T3.7, T3.8).
60. **Necessary relaxation?** Yes (T3.8).
61. **Exact master results?** The branch and bound is exact for its cut set (MASTER_OPTIMUM on every row). It
    returns an infimum, with an `attained` flag.
62. **Lower bounds or brackets only?** The cut loop (incomplete), X5 brackets, COVER_LIMIT rows, and X10 groups that
    hit limits.
63. **Joint optimization of completion and expenditure?** Yes. The master minimizes `Σ p_w (T_w + λ c_w)` subject to
    the cuts.
64. **Is the incompatibility represented?** Yes. W01: finishing A before 4 forces K in B. The master trades
    `T_A ≥ 4` against charge `2/3`.
65. **Does conditioned forcing improve X6?** Yes. X7 (implications only) exceeds X6 on 29 confirmatory models and
    closes 12 Population C gaps.
66. **Does joint deadline–charge reasoning improve on forcing alone?** Yes. LD > X7 on 34 confirmatory models;
    LE > X6 on 77 versus X7 on 29.
67. **Exact 19/3 on W01?** Yes: X7 = LD = LE = 19/3 = OPT.
68. **Analytical frontier of W01?** Yes. `OPT(λ)` in closed form; 10/10 sweep values agree (T3.11).
69. **At which weights do optimal policies change?** At `λ = 1/2` for W01.
70. **Exact transition weights?** Yes, analytically (ANALYTICAL_WITNESSES.md §2).
71. **New parametric deadline–charge characterization?** Only interval certificates (T3.7). No finite candidate
    theorem (CJ3.1 open).
72. **Limitations?** Exponential master (product of candidate lists); an incomplete cut loop; single-point forcing;
    no packing reasoning; X10 is reference-dependent.

## 193. Pairwise and scenario groups

73. **Is pairwise shared-prefix feasibility stronger than the deadline relaxation?**
    - With `m > 2`: B4 > LE on 14 of 165 confirmatory models, and LE > B4 on 28.
    - With `m = 2`, B4 is the full problem: it equals OPT on 123 of 153 confirmatory two-world models, and its
      reference hits limits on the rest.
74. **Actual or normalized separation?** Actual. The pair reference is the exact original two-world subproblem.
75. **Irreversible acquisitions?** B4 is deadline-only (slack cuts), so it does not retain charges. X10 does.
76. **Completion–charge incompatibility?** B4 does not (W24, N3.2). X10 does, inside groups.
77. **Running operations crossing the boundary?** The pair reference simulates actual execution, so running
    operations continue across the information boundary.
78. **Are restricted-support subproblems valid relaxations?** Yes: restriction lemma with renormalized masses
    (T3.9).
79. **Probability mass?** Masses are renormalized inside the group, `p_w/p(C)`, and the value is multiplied back by
    `p(C)`. Regression: `test_scenario_group_probability_normalization`.
80. **Disjoint groups?** Yes, by summing.
81. **Overlapping groups?** Yes, through the fractional packing LP with weights `α_C`. Every world is covered at
    most once. Regression: `test_overlapping_group_double_count_prevention`; symbolic V19 UNSAT for m = 3, 4.
82. **Does baseline-subtracted aggregation help?** Yes. It adds only the group *excess* over the world floors, so
    groups never lose to singletons.
83. **Overhead?** Median 0.14 s; 90th percentile 0.81 s; maximum 8.35 s (`m ≤ 4`, `Σ_{k<m} C(m,k)` reference
    calls).
84. **Structural method versus generic grouping?** Mixed. On the 165 `m ≥ 3` confirmatory models, X10 > LE on 30
    and LE > X10 on 20.
85. **Does the combination add strength?** Yes. X11 exceeds `max(X6, X10)` on 14 of the 165, and X10 adds closures
    for `m ≥ 3`.
86. **How many improvements need the entire original problem?** None of the X11 improvements: X10 uses *proper*
    subsets only. B4 with `m = 2` does, which is why it is excluded from X11 and flagged noncomparable.
87. **Meaningful beyond two worlds?** Yes. All 41 (m = 3) and 23 (m = 4) confirmatory gaps are closed or material
    under X11. Relaxation-only, it is 25/41 and 19/23.
88. **Established prior art?** Restriction and grouping bounds (Sandıkçı et al. 2013; Ryan et al. 2020).
89. **Differentiated aspects?** Only the use of the original capacity model inside the groups. No novelty is claimed
    for X10.

## 194. Independent references

90. **Flexible mandatory observation launches?** Yes.
91. **Shared renewable contention?** Yes: all pools, with non-unit demands.
92. **Actual information availability?** Yes. World supports split exactly when histories differ.
93. **Multiple distinguishing observations?** Yes.
94. **Survival information?** Yes. Non-completion at a time splits supports.
95. **Optional noninformative dispatch-enabling operations?** Yes, under local-event dispatch (C-3).
96. **Contracts supported exactly?** TIMED and LOCAL_COMPLETION_EVENT under A1–A6. INFORMATION_EVENT is rejected.
97. **Objective modes?** Robust, expected and mean (both references). Affine and lex via the frontier.
    `min_charge` and `slack` at fixed deadlines.
98. **Fixed-deadline minimum expenditure, independently?** Yes (`search(..., "min_charge", deadlines=D)`).
99. **Presence and absence constraints?** Yes (`forbid=`, `require=`).
100. **Verify an alleged observation delay?** Indirectly. `forbid` and deadlines test the implied acquisition; the
     delay itself is checked symbolically (V12/V13).
101. **Verify a lower bound on actual separation?** Symbolically (V13, UNSAT; the omitted-channel control is SAT).
     The operational reference checks its consequences.
102. **Reject the negation of a joint conflict?** Yes. `slack` at the conflict thresholds must be ≥ 0: 479
     confirmatory cuts CONFIRMED, 0 INVALID, 0 LIMIT.
103. **Strict objective-below queries proved UNSAT?** Yes, on all 24 symbolic witnesses (V18): no original policy has expected objective strictly below the witness's X11, checked with the independent exact-real physical SMT model (concrete durations; each query < 0.02 s). These are instance-level checks, not a proof over a parameter box.
104. **SAT assignments passing physical replay?** Every reference optimum is replayed (ORIGINAL_POLICY_FEASIBILITY_VERIFIED).
     Symbolic SAT controls are witnesses of satisfiable *negated* properties and are not policies.
105. **Bracketed or time-limited reference results?** 0 reference LIMIT rows in the evaluated populations. Engine
     side: X5 brackets and cover limits (EXPECTED_EXACTNESS_STATUS.md).
106. **Discrepancies between operational and symbolic references?** None found (V18 agrees with the master/X11 value on all 24 symbolic witnesses; the reference and the symbolic model agree on every witness optimum checked).
107. **Circular nonanticipativity encodings?** None. The distinction time is defined from backbone launches only.
108. **Remaining limitation of the strongest reference?** Exponential state space. It is exact only within 400k
     states and 30 s, and only for A1–A6.

## 195. Experimental

109. **Distinct fresh structures?** 318 confirmatory, distinct by name-stripped exact fingerprint (100 + 144 + 74),
     in 16 interaction kinds and 11 topology families plus the tiny generator. Isomorphism was not computed.
110. **Shared observation contention?** 257 of 318 (61 use dedicated observation capacity).
111. **Positive acquisition weight?** 263 of 318.
112. **Does ordinary resource reasoning strengthen earliest starts?** In 153 of 318 at the X5 point (ORDER facts in
     230). **But LB never raises the master above X6** (0 of 318).
113. **Conditioned separation above normalized?** In 138 of 318 at the X5 point (level C).
114. **Size of separation improvements?** Maximum gain per model: median 2, 75th percentile 3, maximum 10.
115. **Additional necessary identities?** 53 identities on 34 models at the X5 point (level E). At the LE point:
     41 on 34 models.
116. **Do they raise the expected expenditure bound?** On all 34 (extra expected charge 1/7 to 4 at the X5 point).
117. **New global-budget infeasibility?** 13 X5 points are infeasible by BUDGET at level E (none at level A).
118. **Actor-budget infeasibility?** Not separated in the counts. The `actor_budget` interaction kind has 5 gaps,
     4 closed or material. Actor budgets use the same BUDGET rule per budget coordinate.
119. **Do multiple rounds add deductions?** Level E uses ≥ 3 rounds on 98 models. `LE > LD` on 16.
120. **Improvement over the strongest Phase 2 bound?** X11 > X6 on 91 of 318. Of the 106 gaps, 74 are closed and 14
     material (83%).
121. **Over ordinary resource-window propagation?** LE > LB on 77 of 318. LB = X6 everywhere.
122. **Over deadline-only pair coupling?** LE > B4 on 28 of 165 (`m > 2`). B4 > LE on 14.
123. **Over generic scenario groups?** LE > X10 on 20 of 165.
124. **Improvement distribution?** Residual gap fraction `g_new/g_old` over the 106 gaps: median 0, 75th percentile
     0.25. `(X11 − X6)/OPT` on improved models: median 6.8%, maximum 15%.
125. **Do the gains survive excluding witnesses?** Yes. The confirmatory populations contain no hand-designed
     witnesses.
126. **Strongest families?** Every gap closed or material in cost magnitude (5/5), forced purchase (5/5),
     high-demand mandatory (5/5), common commitment (3/3), optional dispatch (3/3) and timing dependent (2/2). Nearly
     all in blocked observation (5/6). broad: terminal 5/5.
127. **No improvement?** Families with no gap at all: competing chains; and every broad family except terminal.
     Weakest: shared vs dedicated (1/2) and overlapping private (4/8).
128. **Negative controls?** W02, W15, W23b, W26 and W27 behave as specified (88/88 witness checks). Models with
     dedicated capacity show no gap (0/61).
129. **Sound but incomplete?** On 15 of 106 confirmatory gaps nothing changes (UNCHANGED), and 3 are only reduced.
130. **Cost per level?** Median seconds: LA 0.001, LB 0.002, LC 0.002, X7 0.002, LD 0.002, LE 0.008. 90th
     percentile of LE: 0.056; maximum 30.5 (one TIME_LIMIT).
131. **Is the overhead justified?** Yes on these sizes. LE costs milliseconds against an exact reference median of
     6 ms. Its value is certification and scalability relative to the reference (Population K).
132. **Useful beyond tiny models?** Only as certified propagation. On scaling models up to 64 worlds and 128 identities the engine runs in at most 60 s and every certificate verifies (97/97), but no exact reference exists at those sizes, so bound quality is unmeasured there. One 64-world model hit the external 1,800 s budget.

## 196. Substantive expected gaps

133. **Gaps remaining after the repairs?** 29 (the repairs changed only flex-084 and flex-131).
134. **Closed exactly by the new mechanism?** 12 (X7 first arm and closing). All 12 come from one topology family
     (`deep`).
135. **Materially reduced?** 1 (flex-084, a residue of the C-5 repair).
136. **Improved only by generic grouping?** 9 in total.
     - X10 closes 8 and reduces flex-079.
     - On flex-131, LB first reduces the gap (5/12 → 1/3) before X10 closes it.
137. **Improved only by complete original optimization?** 0. X10 uses proper subsets only.
138. **Mainly additional unavoidable acquisition?** 15.
139. **Mainly strict local-event restrictions?** 4.
140. **Mainly nonpreemptive packing?** 4 (flex-034, -070, -106, -113).
141. **Need stronger shared-prefix consistency?** 3 trade-off cases (flex-023 and -119 are closed by groups;
     flex-083 is not).
142. **Mixed causes?** 16 rows carry two classes:
     - 12 with acquisition underestimation plus forcing recovery;
     - 4 with deadline infeasibility plus a local-event restriction.
143. **Unexplained?** 2 undiagnosed (X5 COVER_LIMIT): flex-043 (unchanged) and flex-131 (closed).
144. **Target of ten reached?** Yes: 21/29 under X11.
145. **Without tiny numerical residuals?** Yes. The 10 residuals are excluded, and flex-084 can also be excluded:
     20/29.
146. **Without treating complete original optimization as a scalable relaxation?** Yes. The new mechanism alone
     gives 12/29; relaxation-only (X9) gives 13/29 closed or material.
147. **Does it improve the acquisition estimates at feasible X5 vectors?** Yes, on 12 of 15 underestimated rows.
148. **Fraction of the fixed-deadline acquisition gap captured?** 90% pooled (24 of 80/3).
149. **Useful when acquisition weight is zero?** Rarely. 55 confirmatory models have `λ = 0`: 6 gaps, 3 closed or
     material.
150. **Stronger as expenditure matters more?** Yes. The W01 sweep: no gap at `λ = 0`, and LD = OPT for every `λ > 0`
     tested. With `λ > 0`: 85 of 100 gaps closed or material.
151. **Strongest remaining obstruction?** Nonpreemptive packing that the energetic reasoning misses (flex-034, -070,
     -106), plus forcing that needs reasoning across deadline vectors (flex-003, -027).

## 197. Historical and external applicability

152. **All 348 records preserved and reconciled?** Yes. 348/348 re-verify under the repaired verifier, and the
     Phase 2 run is unchanged.
153. **Exact optimal values established?** 299.
154. **Matching endpoints?** 291.
155. **Positive-width intervals remaining?** 57 before Phase 3. 57 after Phase 3: none closed. One (closeout-fresh-031) is narrowed by about 1% of its width. Six larger-cohort models were not evaluated because of C-11 (PHASE3_DEFECTS_AND_DEVIATIONS.md).
156. **Archive-provenance-only values?** 8.
157. **Historical lower bounds improved against the strongest Phase 2 evidence?** 1 of 51 evaluated: closeout-fresh-031, from 35449/7 to 35494/7 (+45/7; width 642.6 → 636.1, 1.0%). Not material. Six models were not evaluated (C-11).
158. **…because of conditioned forcing?** 1 (the same model): one forced acquisition at level D, with expected charge 4/7; X7 = LD = LE.
159. **…because of ordinary resource propagation?** 0. LB equals X6 on every evaluated model.
160. **…because of grouping?** 0. X10 obtained no value on any of the 18 evaluated three- or four-world models (every group reference hit its 10 s limit), and the 6 largest models were not evaluated (C-11).
161. **…because of stronger reference search?** 0. No reference search was run on historical instances in Phase 3.
162. **Original feasible upper bounds improved?** 0. Phase 3 computes lower bounds only. No new policies were
     searched.
163. **New matching original-policy certificates?** 0 (no interval closed)
164. **Already-known optimal values?** 8 of the 57 positive-width records carry a known optimum equal to their lower endpoint; the interval is open because the verified policy upper bound is larger. No Phase 3 bound exceeds a known optimum; 4 reach it (closeout-fresh-029, -045, -047 and pub-heldout-151, where X6 already does), and 4 stay below it.
165. **Genuinely previously unresolved optima established?** 0
166. **The 25 unresolved larger-cohort intervals?** 19 evaluated, 0 improved, 0 closed. 6 not evaluated under the external per-task budget (C-11/PD-1): pub-larger-006, -017, -019, -028, -041, -052.
167. **Any larger instance improved?** No.
168. **The 48 dedicated-resource PSPLIB overlays?** 46 evaluated in the stage, plus 2 in the C-12 supplement. The level-E loop lifts the W3 root on 11, and level E exceeds level B on 4 (j305_10, j3033_6, j3037_4, j3045_10). Equal to the Phase 2 lower bound on 35, below it on 13, **above it on 0**. No violation.
169. **The 48 shared-resource overlays?** Identical counts to the dedicated overlays: 11 root lifts, 4 with E > B, 0 above the Phase 2 lower bound, no violation.
170. **Is the mechanism active on external graphs?** Yes, partially. Verified conflicts lift the robust root on 22 of 96 overlays (48 level-E certificates, all verified), and conditioned reasoning beats ordinary resource reasoning on 8. It never beats the retained Phase 2 lower bound.
171. **Why the lack of historical or external improvement?** There is one non-material historical gain
     (closeout-fresh-031, about 1% of its width). Otherwise the historical intervals are already tight, or their gaps
     come from search, not information–capacity coupling. The six largest models were not evaluated (C-11). PSPLIB overlays have synthetic two-world information with
     few discretionary identities, so there is little to force.
172. **Stronger practical applicability claim?** No.
173. **Unsupported practical claims?** Any production benefit; improvement on real external workloads; scalability
     of X10/B4.

## 198. Complexity and scalability

174. **One resource-order deduction?** `O(R)`.
175. **One propagation round?** Polynomial: `O(m·n²·R + m²·|B| + m³ + n·m²)` plus `O(m·R·n³)` energetic checks;
     level E adds shaving.
176. **Identity-presence changes?** At most `m·n`.
177. **Finite convergence proved?** Yes (T3.6, PROPOSITION), for rational data.
178. **Bounded-computation guarantee?** Pseudo-polynomial round count; the implementation caps at 20.
179. **Can rational timing values grow?** Only additively. Values are sums of input data, so bit size grows linearly
     with derivation depth.
180. **Certificate size bound?** `O(F + n·#energetic steps)`, where F is the number of facts.
181. **Verification complexity?** Polynomial per non-energetic step; one separator call per energetic step.
182. **Pairwise separation storage?** An `m × m` rational matrix.
183. **Benefit of max–min closure?** Mathematical completeness of the pairwise bounds. No observed value gain in r2.
184. **New finite scalar candidate characterization?** No.
185. **Is Theorem P valid without modification?** Yes. It concerns the normalized relaxation, which is unchanged.
186. **Extensions needing a different parametric proof?** The T3.7 interval certificates, which carry their own proof.
187. **Earlier NP-hardness boundaries preserved?** Yes. The master contains the Phase 2 relaxation, and the original
     problem keeps the earlier hardness.
188. **Polynomial restricted cases?** One propagation round. The master with `m` fixed is polynomial in the number of
     thresholds.
189. **Restricted cases with exact optimization?** None is claimed as a class.
190. **Exponential or output-sensitive algorithms?** The master (product of candidate lists), X10, B4 and both
     references.
191. **Largest independently verified scale?** Certificates: 64 worlds × 128 identities (scale3-balanced-64-128-1-1 and scale3-blocks-64-128-4-2), all certificates verified. Exact original references: the confirmatory sizes only (up to 4 worlds and the tiny/interaction/broad operation counts).
192. **Does it improve end-to-end verified computation?** On tiny models the exact reference is already fast (median
     6 ms), so no. The engine and certificates scale where the reference does not (Population K).
193. **Bottlenecks?** The energetic separator inside SHAVE, the master's candidate product, and group references.

## 199. Symbolic verification and certificates

194. **Symbolic durations and deadlines?** Yes. QF_LRA with symbolic durations, deadlines and releases inside
     bounded boxes.
195. **Distinct symbolic structures?** 24 witness structures (18 distinct structure keys) plus 2 group-arithmetic structures (m = 3, 4)
196. **Theorem-property queries?** 218: 216 structure queries (V11–V18, V20 over 24 structures) and 2 arithmetic V19 queries; plus 52 controls (270 in total).
197. **UNSAT?** 201 of 218 theorem-property queries (the remaining 17 are VACUOUS: the rule has no instance). One control (the W23b equality boundary) is also UNSAT; see Q198.
198. **SAT?** 0 theorem-property queries. 48 of 52 controls are SAT as expected (48 of 49 non-vacuous). One control (W23b equality boundary) is UNSAT and three are VACUOUS, so the equality control has power on 20 of 21 non-vacuous structures.
199. **UNKNOWN or TIMEOUT?** 0. The slowest structure query took 0.05 s; the slowest arithmetic query (m = 4 overweight control, 1,024 vertices) 14.6 s.
200. **SAT witnesses replayed?** No theorem-property query is SAT, so there is no counterexample to replay. The SAT controls are expected and are not replayed as policies; the V19 overweight witness (weight 2 on one group) is reported in the row.
201. **Alternative distinguishing observations included?** Yes. V13 has an omitted-channel control (SAT expected).
202. **Strict separation equalities tested?** Yes (`CONTROL_EQUALITY_PRE_OBSERVATION`).
203. **Circular deduction challenged?** Yes: the corruption class `CIRCULAR_DEDUCTION` and the regression test.
204. **Resource-order implications validated independently?** V11, the checker and the regression (valid and invalid
     order).
205. **Separation bounds validated?** V13 and the checker.
206. **Acquisition necessities validated?** V14/V15, the checker, and the `forbid` reference.
207. **Joint implications validated?** V17, the slack reference (479 CONFIRMED) and the checker.
208. **Semantic corruptions rejected?** 88/88 detected (48 classes, 18 controls accepted).
209. **Did an intentionally invalid claim get a certificate?** No.
210. **Does the checker verify every dependency?** Yes. Every step's premises are re-derived, and energetic steps are
     recomputed.
211. **Circular dependencies rejected?** Yes.
212. **External objective and conditioning query bound?** Yes. The model fingerprint and the query are in the
     certificate.
213. **Are lower bound, relaxation optimum and original optimum separated?** Yes, in statuses and in
     EXPECTED_EXACTNESS_STATUS.md.
214. **Remaining verification limitations?** A7 is not checked. The checker shares model and separator code with
     the engine. Symbolic results are bounded. No human review.

## 200. Contribution and originality

215. **Strongest new theorem?** T3.4 combined with T3.2: capacity-conditioned separation forces irreversible
     acquisitions. T3.7 is its parametric form for the expected master.
216. **Exact statement?** See THEOREM_REGISTER.md (T3.2, T3.4, T3.7).
217. **Essential assumptions?** A2 (noninformative discretionary identities), A3 (start-independent observations),
     A4 (world-invariant releases), A5 (dispatch semantics), and A7 for T3.1.
218. **Assumptions that could be weakened?** A4: world-dependent releases could be treated as observation channels.
     INFORMATION_EVENT dispatch might be supportable. Both are untested.
219. **Strongest counterexample outside scope?** W23b (ambiguous order) and W25 (packing).
220. **Extension of observe-early/commit-late?** It replaces the normalized separation in the commit-late table with
     a physical lower bound, so strictly more identities become compulsory.
221. **Extension of start-window transfer?** It is the converse feedback: capacity flows back into information
     timing and acquisition.
222. **Difference from Theorem P?** Theorem P characterizes the normalized relaxation's root. T3.x strengthens the
     relaxation itself by physical feedback.
223. **Genuine feedback between resources and information?** Yes: ORDER → EARLIEST → SEP → FORCE → charge, with
     iteration.
224. **More than direct disjunctive scheduling?** The ORDER step is classical. The SEP and FORCE steps, and their
     coupling into expected charges, are not disjunctive reasoning.
225. **New characterization of acquisition necessity?** A sufficient certified condition, not a characterization:
     forcing is incomplete.
226. **New joint deadline–charge result?** T3.7 as a class of valid parametric cuts.
227. **Recognizable exactness subclass?** No.
228. **Parametric frontier theorem?** Only the analytical W01 frontier.
229. **Established machinery applied?** Detectable precedence, energetic reasoning and shaving, the logic-based
     Benders architecture, and scenario grouping.
230. **Methodological integration?** Certified engine + master + exact reference validation.
231. **Plausibly differentiated theory?** T3.2 (with capacity), T3.4 and T3.7.
232. **Did any novelty claim collapse into prior art?** Yes. X10 is scenario grouping, and T3.1 is detectable
     precedence. Neither is claimed.
233. **Relation to decision-dependent information?** Same phenomenon (decisions change information timing). There
     the treatment is MILP or Lagrangian; here it is resource-induced forcing rules.
234. **Relation to conditional temporal networks?** The temporal analogue, without capacity or charges.
235. **Relation to contingent resource scheduling?** Rintanen 2013 is unary and complexity-only; no bounds.
236. **Relation to optimization-driven grouping?** X10 is an instance of it.
237. **Defensible theorem-level difference?** Forcing from capacity-delayed observations, and its certified
     parametric deadline–charge cuts, valid for adaptive policies.
238. **Has an equivalent mechanism been found?** No, in a targeted, non-exhaustive search.
239. **Unresolved originality questions?** Dynamic controllability with cumulative resources; robust and stochastic
     job-shop bound literature.
240. **Results needing human review?** T3.2, T3.4, T3.5, T3.7, T3.8, and the Phase 2 event-driven dominance proof.

## 201. Final direction

241. **Substantial new contribution?** A narrow but real one: a sound, certified mechanism that closes most expected
     gaps on fresh sampled models. It is not a broad theory.
242. **Stronger than the parametric relaxation?** It complements it. Empirically, it addresses the coupling weakness
     that Theorem P did not.
243. **Mathematical, algorithmic or empirical?** Mathematical (T3.4/T3.7), backed by empirical confirmation.
244. **Coherent principal long-paper contribution?** Yes, if the paper is narrowed (FINAL_STOP_DECISION.md).
245. **Four contributions for the main paper?**
     1. The model and observe-early/commit-late normal form.
     2. Capacity-conditioned separation and acquisition forcing (T3.2/T3.4).
     3. Certified deadline–charge cuts and the expected master (T3.7/T3.8).
     4. Repaired certificates with independent validation and evaluation.
246. **Move to supplementary material?** Theorem P details, X10/B4 comparators, historical and PSPLIB results,
     scaling, the symbolic checks, and the Phase 2 repairs log.
247. **Unsuccessful methods to exclude?** The guided-realization heuristic, SEP_CLOSURE as a contribution, and the
     robust path.
248. **Negative findings to keep visible?** LB never helps; the packing gaps; X10 dominates on some `m ≥ 3` models;
     historical saturation; the 12 retrospective closures come from one family.
249. **Finite-capacity applicability objection?** Partly addressed: the gains are on shared-capacity models
     (0 gaps with dedicated capacity).
250. **Optional-information limitation?** Accurately scoped. Optional informative identities remain unsupported
     (A2).
251. **Completion–charge coupling weakness?** Materially addressed: 88/106 confirmatory gaps closed or material
     (68/106 relaxation-only).
252. **Originality concern?** Reduced, not removed (Gate G PARTIAL).
253. **Practical applicability concern?** Not reduced.
254. **Certificate reliability?** Materially improved: C-1…C-10 repaired, 88/88 corruptions detected, 0 invalid
     cuts.
255. **Further broad development justified?** No.
256. **Hard stopping criterion reached?** Yes. Classification: STOP_NEW_METHODS_REPAIR_AND_VERIFY_ONLY
     (FINAL_STOP_DECISION.md).
257. **Phase 4 priorities?** The A7 guard, human proof review, a manuscript, and a reproduction package.
258. **What Phase 4 should avoid?** New relaxations, new populations chosen for favourable results, and widening
     novelty claims.
259. **Needed before ICAPS submission?** Human review of T3.2/T3.4/T3.7; the A7 guard with a re-run; a narrowed
     paper; a literature check of dynamic controllability with resources.
260. **Strongest publication risk?** Reviewers may judge the mechanism to be a specialization of decision-dependent
     or conditional-temporal reasoning plus logic-based Benders. Also, the evidence is on small synthetic models.
