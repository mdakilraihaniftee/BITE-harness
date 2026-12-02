# Research questions and recorded answers

These answers refer to the final r4 freeze. Percentages distinguish base layouts from matched semantics, charge choices, repeated calls and policy classes.

## Mathematics

1. The original loose-budget gated-tail theorem remains valid under its original assumptions.
2. Static policy sufficiency extends to binding caps because advancing pre-reveal starts preserves each world's charged identity union.
3. T1 proves threshold-union completeness by retaining the deepest actually attained prefix per world.
4. The proof applies to physical identities required in several worlds and charges each identity once per realized world.
5. Arbitrary finite-dimensional nonnegative rational additive cost vectors are supported. Coordinate zero supplies the objective charge.
6. DAG processing and threshold construction are polynomial. There are at most $(n+1)^m$ prefix tuples, each costing polynomial input-bit time to evaluate, including all caps and incidental levels.
7. The direct worst-case enumeration is XP in the number of explicit worlds.
8. Two-world budgets and gain separate over the two exclusive prefixes.
9. Useful universal gated identities and their gated ancestors are common, start early legally and incur no extra charge. Unused permissions can be removed from a recovered policy.
10. After tail construction and sorting, incremental scans take $O((n+k_1+k_2)d)$ rational operations. The routed implementation additionally builds and certifies the matched root closure.
11. The minimal optimum is affordable iff the budgeted and unconstrained objectives coincide. The test on an arbitrary tied optimum is only sufficient.
12. When mandatory work fits, the two observation-gated classes stay unchanged and equal, the known-world authorized optimum stays unchanged, and the nonanticipative authorized value equals $V_0-\Phi_B$.
13. Yes. The three-operation cap-two witness has 100 ms information value at zero charge penalty and zero loose gap.
14. At zero penalty the information value vanishes iff all positive threshold benefits can be attained jointly under every world's vector cap. Test the union of their prefixes.
15. Budgeted gain stays convex, piecewise affine and nonincreasing in penalty. Optimal waste weakly decreases with penalty. Information value stays concave, piecewise affine and nondecreasing.
16. Yes. The unique optimal identity is a at zero and b at 150, with a tie at 100 under the cap of three.
17. Yes. Each ordered prefix hull and their combined rational breakpoints give a complete two-world frontier. The audit checked 1,788 rational probes against physical enumeration.
18. Fixed-world FPT, unrestricted rational disjoint budgets, implicit world models, progressive observation and general dynamic obligations are beyond the results established here.

## Algorithms and timing

19. Exact integral closure, two-world scans and frontier, retained scalar DP, five threshold-union search variants and compact CP-SAT are implemented.
20. Validate the model and mandatory budget, use the minimal-cut affordability test, then route to a specialized method or CP-SAT based on world count and scalar applicability.
21. All reported feasible outcomes pass original release, dependency, identity and budget replay. Deliberate malformed declarations and mandatory infeasibility produce typed results.
22. Yes. Optimal objectives have point intervals. Bounded searches retain the known incumbent and the matched closure lower bound, including the DP spend guard. Dynamic references preserve limits separately.
23. All model arithmetic and objective verification uses exact rationals or Python integers. CP-SAT receives integers with exact scaling.
24. OR-Tools CP-SAT 9.14.6206, with one solver worker, explicit integer objectives and budget rows.
25. Rowwise LCM and GCD normalization and a conservative signed expression limit reject unsafe scaling. The backend's displayed floating bound is excluded from certification.
26. The tied-affordability analytical witness is verified in both dependency semantics. The R3 diagnostic occurred zero times in the sampled primary and stress comparisons.
27. 341,888 static permission subsets reduced to 57,297 threshold tuples at the zero-weight ablation. Optimized search evaluated 9,828 leaves.
28. Basic and incremental mask variants each evaluate all 57,297 leaves. Deduplication reduces to 21,481, budget pruning to 10,098 and gain-bound pruning to 9,828. Individual timing reflects bookkeeping and differs by layout.
29. On the exact, matched timing layouts, the specialized method is faster end to end on 64 of 68. The median CP-SAT/specialized ratio is 1.45 at two worlds.
30. CP-SAT is faster end to end on four exact matched layouts. It also completes the four variable-world layouts on which bounded enumeration reaches its cap.
31. 5,000 physical operations, two worlds and up to three budget coordinates.
32. 100 physical operations, four explicit worlds with shared identities.
33. The cut avoids constrained search in 4,251 of 5,376 primary measurements, including 2,835 where the conservative check fails.

## Benchmarks, information and generalization

34. Six generated graph families.
35. 600 B2 plus 72 structural stress graphs, 24 analytical cases, 72 scaling layouts, 12 workflows and 12 capacity layouts. Each cohort is identified separately. The 100 dynamic graphs are a subset of B2/B3. The independent engineering population has 72 additional layouts and B6 is archival.
36. B2/B3 have 1,344 base graph × dependency variants and 5,376 variant × weight comparisons.
37. B2 has 939 strict losses of 4,800 comparisons, 19.56%. B3 has 186 of 576, 32.29%. Across the two, 377 of 672 base graphs exhibit loss under at least one paired condition.
38. 1,068 of 5,376 evaluations involve at least one useful identity shared by some and fewer than all worlds.
39. 153 of 5,376 comparisons have two or more budget coordinates exactly filled after spending beyond mandatory. In 55 comparisons each of at least two coordinate removals strictly improves the optimum.
40. All 5,376 objective comparisons based on exhaustive physical permission replay completed. They reuse 341,888 physical subset enumerations across the weights.
41. The dynamic reference completes 282 of 800 budgeted nonanticipative comparisons, 593 observation-gated nonanticipative, 628 perfect-information gated and 498 perfect-information authorized results. All completed references agree. Each class includes the configured limits in its denominator.
42. Zero unexplained objective, feasibility or replay discrepancies remain. Adapter and serialization failures are preserved in the revision logs.
43. All 28 registered unsupported-model and invalid-input controls returned a typed disposition. B7 contains an additional progressive workflow routed to fallback.
44. In B2 for 2/3/4 worlds, mean information value is 60.00/48.21/55.02 ms-equivalent. These strata contain different layouts.
45. The B2 mean is highest for incidence (85.64), followed by independent (83.60), co-critical (60.08), chain (58.87), reconvergence (30.16) and common/permanent (8.09).
46. B2 means across shared slack 0, 1/4, 1/2, 1 are 61.45, 55.56, 54.63 and 45.80 ms-equivalent. Across paired budget changes, loosening the cap never increases total information value.
47. At zero weight, 734 of 1,344 comparisons have positive value created by the budget. Within B2 the count is 617 of 1,200.
48. 99 historical no-early cases have structural zero speculation. The certificate establishes an exact zero even though literal endpoints remain unresolved in 39. A separate count of singleton supports is 75.
49. None of 348 historical instances passed all exact-model requirements. Workers alone invalidate the conservative ample certificate in all 348.
50. 40 of 72 matched-capacity comparisons certify exactness from feasible replay, including 16 whose conservative ample check rejects.
51. OCR/document understanding, counting/detection, grounding, spatial/depth, multi-image evidence, and sequential/progressive controls.
52. The exact contract spans these 11 supported declared graphs, with both budgets and dependency semantics checked. An existing host-declared runtime fixture tests scripted tool overlap and artifact provenance independently.
53. Real service timing, unplanned agent trajectories, visual answer-quality gains, future progressive observations, and general live workload applicability remain outside this evidence.

## Contribution and paper

54. Actual early threshold-union sufficiency with robust irreversible vector budgets, linked to the budget-induced information decomposition, is the central theorem.
55. Two independent vector scans for two worlds, together with a certificate that avoids constrained solving when the minimal closure fits, provide the clearest algorithmic leverage.
56. Maximum closure, residual minimal cuts, scalar constrained closure, knapsack methods and supporting envelope mathematics are standard optimization. T2 and T3 specialize these ideas to the scheduling structure.
57. Deriving exact thresholds from legally timed physical acquisitions, robust opposite-world penalties, the four-class decomposition and the exact zero-charge affordability boundary are plausibly differentiated as a combination.
58. Radivojević and Brewer for exact control-dependent scheduling, Goldschmidt–Nehme–Yu and Samphaiboon–Yamada for budgeted static selection, and Cai–Xue for cut-based speculation.
59. Yes. The closest branch-speculation and conditional-scheduling priority comparisons still need a human reading. No firstness claim is included.
60. Yes, as a focused ICAPS short paper, subject to human proof and novelty review.
61. The present evidence establishes a narrow mathematical contribution and does not justify a broader methodology or deployment paper.
62. Explicit-world and single-reveal restrictions, unresolved dynamic searches, exact-contract absence in historical graphs, CP-SAT wins, nonnested constrained selections and synthetic workflow timing.
63. Start with the exact scheduling restriction and physical threshold union. Present the two-world/default affine cases, then the irreversible-budget value-of-information theorem and exact example. Use the benchmark to establish correctness and scope.
64. Human proof and closest-prior-art review, independent final closeout, short manuscript assembly and submission checks.
65. A major new implementation phase is unnecessary for the scoped claims. A broadened production or progressive-observation study would be a separate research project.
