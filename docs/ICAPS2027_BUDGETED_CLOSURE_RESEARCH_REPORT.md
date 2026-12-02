# Exact Speculative Scheduling under Irreversible Budgets

## A. Executive verdict

A conditional scheduling problem with one mandatory fixed-time revelation, ample resources and irreversible shared budgets can be optimized exactly by choosing a union of world-specific latency thresholds. A bound on the number of explicit worlds gives polynomial enumeration. With two worlds, two independent scans handle arbitrary rational budget vectors. The inclusion-minimal optimal cut certifies exactly when the loose-budget solution is still attainable. The difference between the loose and budgeted optima is the additional value of advance information created by the shared budget.

The frozen study contains 600 graphs in six families and 72 additional stress graphs. Across 5,376 matched graph, semantic and charge-weight comparisons, exact structural results, exhaustive physical replay and single-threaded CP-SAT agreed. Dynamic event search independently agreed wherever it completed and hit its configured limit in a substantial part of the cohort. The historical model audit found no direct application of the full exact contract in 348 earlier graphs. The method and its results support a focused scheduling paper scoped to the single-revelation contract. Human proof approval and publication decisions remain pending.

## B. Previous research and model

Earlier PARSEC-VL work developed robust affordability, conditional event-policy references, admission and heuristic rollout. Several putative optimizers were matched by stronger generic methods. Attempt 1 established a precise case in which an optimal static early-dispatch policy is a maximum-weight closure. Capacity relaxation gave few practically helpful tightening results on historical instances. This study retains that evidence and addresses binding irreversible caps in the established exact subclass.

In each world the same physical operation identity can be used at most once. The model has an explicit positive rational world support, deterministic positive durations, predecessor-closed fixed required sets and an obligatory ungated reveal dispatched at time zero. Before its completion the observed history is identical in every world. An authorized gated operation may start when its predecessors allow and before the reveal. Private semantics allow a completed gated result to advance a dependent operation before the reveal. Adopted semantics require that its consumer wait for the physical reveal. A start at revelation counts as post-reveal. Advance knowledge preserves all physical releases, dependencies, and mandatory work.

A paid operation's nonnegative rational cost vector is irreversible at start. The objective is expected evidence-ready time plus a nonnegative weight times expected physical global charge. Caps are shared by all worlds and hold per realized path. A policy with actual early set $S$ pays $M_w\cup S$ in world $w$. These shared unions define the robust feasibility constraints. The exact class has ample worker and service capacity. Unsupported limits are classified separately.

## C. Threshold equivalence and tractability

For each world, the gated-tail formula is the maximum of its fully allowed physical floor and its remaining unremoved candidate release tails. Distinct useful tail heights give nested prefixes. Attaining a level requires every identity in its prefix and pays the drop to the next distinct level. A useful identity's eligible earliest start is strictly before revelation. Its gated ancestors have higher useful tails, so the union of attained prefixes retains every needed early predecessor. Dropping identities outside the union preserves all achieved levels and weakly decreases every world's paid budget coordinate. This produces an optimal canonical execution even with shared identities and rational vectors.

For $n$ operations and $m$ explicit worlds the method checks at most $(n+1)^m$ threshold tuples. Per tuple, recompute all attained levels, including incidental levels, and test all vector caps. DAG construction and exact rational arithmetic take polynomial preprocessing and bit complexity in the explicit instance. This is XP in $m$. Enumerating thresholds establishes polynomial time at fixed $m$ and makes no claim of FPT. The two-world algorithm separates both feasibility and net gain by charging each exclusive prefix against the other world's mandatory slack. Useful common identities and their gated predecessors are common and add no extra charge. After DAG processing and sorting, the scan is linear in the number of threshold incidences times the number of coordinates. The unified API also constructs a matched root flow certificate for objective bounds and information fields. Its measured full cost includes that step.

The unconstrained minimum source side is the residual-reachable one and sits inside every optimal source side. With nonnegative additive costs, if this side exceeds any original budget, every unconstrained-optimal policy exceeds a budget. If it fits, its physical replay establishes equality. At an exact tie, an arbitrary optimal source side may be larger and unaffordable. The 100-unit charge-penalty version of the three-operation example validates this failure mode.

## D. Information values, witness and frontier

Let $V_k$ denote optimal nonanticipative value, $W_k$ denote optimal value with advance knowledge, and $k\in\{0,1\}$ denote observation-gated or early-authorized execution. All four classes use the same mandatory evidence, charge model and physical reveal. When mandatory obligations fit, $V_0^B=W_0^B=V_0$ and $W_1^B=W_1$. Further, $V_1^B=V_0-\Phi_B$, where $\Phi_B$ is the constrained net gain. The removable latency $R=V_0-W_1$ leads to
$$
I_B=V_1^B-W_1^B=R-\Phi_B=(R-\Phi)+(\Phi-\Phi_B).
$$

Take an obligatory 100 ms probe and two 100 ms exclusive alternatives with unit charges and equiprobable worlds. A cap of two prevents early dispatch of either alternative. At zero charge weight $(V_0^B,V_1^B,W_0^B,W_1^B)=(200,200,200,100)$ ms, despite zero loose information gap. A cap of three admits both alternatives and makes both early values 100 ms. In general the zero-weight gap is positive iff the union of all useful prefixes exceeds some original world cap.

For a fixed budget the gain is convex and nonincreasing in the charge weight, and its optimizing waste weakly decreases. The information value is concave and nondecreasing. Under a cap the selected identities can change nonnestedly. With three weights (3,6,1), probe duration 400, authorized exclusive durations 400 and 150, and a permanently gated dummy world under a unit-charge cap of three, the two candidate gains are $120-0.7\lambda$ and $90-0.4\lambda$. The winner switches at 100 and the empty policy takes over at 225. For two worlds the attainable prefix lines have ordered slopes. Exact hulls and a sorted union of rational breakpoints give the full frontier.

## E. Complexity map and solver API

| Regime | Result |
|---|---|
| Loose caps and ample resources | Polynomial maximum closure |
| Two explicit worlds and rational vector caps | Polynomial independent prefix scans |
| Fixed explicit world count and rational vectors | XP enumeration in world count |
| World-disjoint useful operations and one effective scalar unit cap | Polynomial spend-indexed dynamic programming |
| Same, binary-encoded integer costs | Pseudo-polynomial DP and weak NP-completeness |
| Variable explicit worlds, shared useful identities and unit costs | Strong NP-completeness |
| Arbitrary other vector/disjoint constraints, implicit supports or progressive observations | No classification established here |

The inherited integer-cost disjoint reduction is from 0–1 knapsack. The unit-cost shared-identity reduction uses one world per graph edge and a dummy world imposing the cardinality cap, with completeness equivalent to CLIQUE. Ordinary minimum cut and knapsack structure are prior art. The source and DAG methods are listed in the [proof dossier](icaps2027/gated_tail_budgeted/THEORY.md).

The unified solver validates input and mandatory affordability, tests the canonical cut, then selects the two-world scan, capped scalar DP, bounded threshold enumeration for a small number of worlds, or CP-SAT for broader explicit support. Enumeration separately implements basic products, incremental masks, deduplication, affordability pruning and gain bounds. The exact compact CP-SAT model has one variable per useful operation and one per threshold, prefix and physical implications, and one original excess-spend row per world and coordinate. Row-local denominator LCM/GCD integerization keeps all certified expressions inside a conservative signed range. CP-SAT's exact integer objective is reconstructed from the reported assignment. Optimal termination and feasible search with a bound have separate statuses. The root-flow relaxation supplies the exact rational lower bound for limited searches, avoiding floating-point bound certification. Each recovered policy has exact costs and per-world paid identities and a separately checkable start schedule.

## F. Independent validation and achieved coverage

The 24 analytical witnesses cover actual chained starts, start at the reveal, permanent gates, adoption, higher- and lower-dimensional rational spend, global and actor constraints, common and partially shared work, the budget-created gap, nonnested optima, arbitrary-cut tie behavior and infeasibility. The frozen witness run includes 298 variant/weight checks, 286 optimal replay witnesses and 12 correct infeasibility outcomes. The separate verifier reconstructs network capacities, flow and source sides from the original input, plus schedules and objective fields. It rejects serialized corruption in tails, groups, benefits, waste, probabilities, floors, starts, payment, capacity, flow, implication arcs, residual sides and hashes.

| Cohort | Base graphs | Variant × weight checks | Strict budget loss | Base graphs with any loss |
|---|---:|---:|---:|---:|
| B2 main | 600 | 4,800 | 939 (19.56%) | 317 |
| B3 structural stress | 72 | 576 | 186 (32.29%) | 60 |
| Combined | 672 | 5,376 | 1,125 (20.93%) | 377 |

B2 has 100 graphs per family. Two-, three-, and four-world cases each account for 200 B2 graphs, and 1–3 shared coordinates cover unit, heterogeneous integral and rational costs. Both private and adopted variants were run on every B2/B3 graph. At the variant and weight level, 1,068 comparisons used a nonuniversal shared useful identity, 153 had at least two exactly filled coordinates after actual extra spend and 55 had individually beneficial removal of each of at least two coordinates. These are distinct diagnostics. They are not evidence about workload prevalence. No outcomes were excluded from the frozen cohorts.

The numerical audit independently replayed 341,888 authorized permission sets across the matched dependency configurations, reused across the four weights since physical actions and costs are fixed. It reconciled 19,264 optimization arm records. A 100-graph subset generated 800 dynamic configurations, each with four separately tracked value classes. Exact counts were 593 for V0, 282 for V1, 628 for W0 and 498 for W1. Remaining comparisons hit a fixed time or state cap. Every completed reference matched. This is 2,001 completed class results and 1,199 unresolved ones in the recorded execution. These bounds and limits should travel with the claim. The main exhaustive replay and CP-SAT comparison were complete.

## G. Binding regimes and sensitivity

The canonical cut settled 4,251 of 5,376 exact comparisons (79.07%). In 2,835 comparisons, the conservative criterion that every authorized identity fits failed while the optimum still fit. B2 contributed 3,861 affordable optima, and B3 contributed 390. R3, an optimal tied over-budget selection with a feasible canonical cut, appears in the analytical witness. It did not appear in the sampled main and stress comparisons under the recorded diagnostic. R5 mandatory infeasibility and R6 unsupported semantics appear in explicit controls. R7 limits appear in the scaling arms, with incumbents and bounds retained.

At zero charge weight, 617 of 1,200 B2 measurements and 117 of 144 B3 measurements had positive information value created entirely by shared caps. A fixed 48-graph intervention sampled four shared caps on both matched variants, giving 384 results. Relaxing those caps never increased the budgeted objective. Loosening B2 to (alpha=1) removed the budget-induced term by construction. Positive weight may still leave loose information value because the worlds differ in their mandatory identities.

| B2 family | Positive information value out of 800 | Mean information gap (ms-equivalent) |
|---|---:|---:|
| Independent branches | 768 | 83.60 |
| Co-critical forks and joins | 744 | 60.08 |
| Conditional chains | 685 | 58.87 |
| Shared prefixes and reconvergence | 348 | 30.16 |
| Common and permanent work | 250 | 8.09 |
| Budget-stress incidence | 732 | 85.64 |

B2 means by supported world count 2, 3 and 4 were 60.00, 48.21 and 55.02 ms-equivalent. By (alpha) 0, 1/4, 1/2 and 1 they were 61.45, 55.56, 54.63 and 45.80. These strata have different graphs. The 48-graph intervention is the paired evidence for budget sensitivity. The four-weight means 33.34, 56.26, 63.40 and 64.63 reflect a nondecreasing total information value with charge weight, while the budget-induced component is a different quantity.

## H. Scaling and exact optimizer comparison

B5 used 72 layouts in 18 cells with three balanced arm orders per layout. Two-world sizes reached 5,000 operations and three budget coordinates. Shared fixed-world cases reached 100 operations. Variable-world scaling reached sixteen worlds and 200 operations. All 216 CP-SAT calls reached OPTIMAL, including all S1 layouts. Specialized finite enumeration reached its cap in selected variable-world cells. The raw result has its feasible selection and operational interval. Scalar DP is only available for equivalent scalar constraints, and its cap is a guard on spend-indexed resource use. Report layout medians, method positions, timing components and bounded outcomes from the run's tables. Matched end-to-end measurement includes both preparation and replay verification. Solver-only measurements distinguish integer solve, integer model construction and structural optimization. Process peak RSS is a high-water process reading and may include earlier jobs.

The 1,344 zero-weight ablation cases generated 57,297 threshold tuples compared with 341,888 static permission subsets. Deduplication reduced completed candidate evaluations to 21,481. Adding budget pruning reduced them to 10,098, and the bound check reduced them to 9,828. Incremental masks alone evaluated the same leaves and visited more internal nodes than the basic product. The bound checks cut work and had their own overhead. Timing depends on cohort, preparation and exact solver. The specialized method was faster end to end on 64 of 68 matched exact layouts. For two worlds the median paired CP-SAT/specialized ratio was 1.45 end to end and 13.14 for raw solver time. CP-SAT won four matched end-to-end layouts and proved optimality in four variable-world layouts that bounded enumeration could not finish.

## I. Historical compatibility and capacity

The audit independently decoded all prior 348 instances and checked their explicit early flags, singleton status and original conformance. There were 99 no-authorized-early instances, 60 heldout, 15 larger and 24 fresh. Policy class equality certifies a zero speculation difference in all 99. In 39 cases, one or both of the literal values $V_0,V_1$ remained unresolved. The certificate resolves only the difference. Seventy-five singleton supports retain their structural zero information value. The historical reference intervals, matched feasible evidence and newly inferred differences have separate provenance. In the 60 larger archive graphs, the original portfolio had 331.66 ms-equivalent mean achievable headroom and the replay-verified portfolio had 324.66. Ten per-instance rows differ under the replay convention. Use the replay-verified value when making a feasible portfolio comparison. Primary means are 83.38 under either convention and all 240 primary values agree. No historical graph passed the supported exact model checks, and the earlier general root bound evidence is preserved.

In the matched-capacity cohort, 12 base graphs each ran at three capacity settings and in two dependency semantics. The reveal has its own reserved pool, and the original contract other than renewable capacities is fixed. Forty of the 72 combinations replayed the relaxed optimum within all original capacity constraints, including 16 that the conservative ample check rejects. Independent event search finished all 72, confirming each certified value. The 32 failures retain only a relaxed lower bound. Capacity feasibility of a policy and affordability of the unconstrained-budget cut have different hypotheses.

## J. Workflows and unsupported cases

Twelve declared offline graphs cover OCR and documents, counting, grounding, spatial and depth reasoning, multi-image evidence, and sequential/progressive controls. Eleven exact-supported cases have tight and loose results for both semantics, independent physical replay, four matched policy values and CP-SAT. The progressive workflow is unsupported and remains on the existing fallback path. B8 further exercises 28 explicit unsupported or invalid model controls, including time-informative durations, optional probes, unknown identities, changing obligations, hidden failures, alternative routes, nonadditive costs, contended capacities and unsafe rational integerization. The B7 workflow timings are synthetic. The branch verifier separately exercises an existing host-declared local-runtime fixture under controlled transport. No external tool was called for these studies, and no visual task accuracy or deployment speed was measured.

## K. Publications and generalization

The closest classical scheduling prior art is exact control-dependent scheduling by Radivojević and Brewer. Shared-cost selection and ordinary maximum closure are direct optimization precedents. Set-union and precedence-constrained knapsack are direct antecedents for the static optimization formulation. Exact minimum-cut speculation appears in Cai and Xue's compiler work. The scheduling correspondence to actual starts and the matched information decomposition are the most plausibly differentiated claims. Fixed-world and two-world optimization are useful structural specializations. The primary [literature matrix](icaps2027/gated_tail_budgeted/LITERATURE_MATRIX.md) gives the formulations, access status and remaining priority checks. [Exact control-dependent scheduling](https://bears.ece.ucsb.edu/class/ece253/papers/ivan96.pdf) · [Set-union knapsack](https://doi.org/10.1002/1520-6750%28199410%2941%3A6%3C833%3A%3AAID-NAV3220410611%3E3.0.CO%3B2-Q) · [Speculative expression placement](https://cgi.cse.unsw.edu.au/~jingling/papers/cgo03.pdf)

The focused paper should establish the physical threshold correspondence, classify the solvable budgeted regimes, and give the matched information theorem and 100 ms witness before presenting experimental validation. A long methodology paper would need broader relevance or a stronger linkage to declared runtime contracts. The evidence supports neither a firstness claim across all speculative scheduling nor general production acceleration, and unrestricted progressive observations remain outside the exact class. Human authors should check the formal model, read the closest prior art, and approve the claims before submission. The 100 MB anonymous supplement is independently reproducible and should accompany a self-contained short paper. [ICAPS 2027 call for papers](https://icaps27.icaps-conference.org/calls/cfp/)

## L. Evidence and final closeout

The [theorem register](icaps2027/gated_tail_budgeted/THEOREM_REGISTER.md), [benchmark specification](icaps2027/gated_tail_budgeted/BENCHMARK_SPECIFICATION.md), [numerical answers](icaps2027/gated_tail_budgeted/RESEARCH_ANSWERS.md) and [reproduction instructions](icaps2027/gated_tail_budgeted/REPRODUCIBILITY.md) accompany this report. The final run is `outputs/parsec_vl/icaps2027-closure/attempt2-20261202-r4`. Its checksummed delivery contains original results and prospective manifests, 14 vector figures, 29 table categories, the standalone benchmark, the source archive, the full evidence archive and the anonymous supplement. Stage logs and the verification summary record the exact tested code, packaged evidence and reproduction outcome.

For final closeout, request co-author review of T1, T3 and T5–T6, confirm the narrative against the closest formulation, review the benchmark's practical scope, and prepare the short manuscript and submission metadata. The penultimate scope calls for no additional broad implementation phase.
