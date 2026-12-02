# PARSEC-VL — Final ICAPS 2027 Scientific Closeout, Research Improvement, and Publication-Readiness Implementation

## Implementation specification for a new coding agent

**Project:** PARSEC-VL — Parallel Adaptive Reasoning with Speculative Execution and Constrained Tool Budgets

**Target conference:** International Conference on Automated Planning and Scheduling — ICAPS 2027

**Repository:**

```text
/home/ai5377/BITE-harness
```

**Expected branch:**

```text
icaps_27
```

**Primary research direction:**

Admission Before Optimization: Certified Headroom in Budget-Constrained Speculative Scheduling

**Assignment:** Complete the remaining mathematical corrections, experimental improvements, independent verification, structural generalization investigation, publication evidence, and reproducibility package required for the strongest scientifically defensible ICAPS 2027 submission.

---

# PART I — YOUR ROLE AND PRIMARY MISSION

## 1. Your role

Act as a senior research scientist, automated planning researcher, optimization specialist, statistical experimentalist, and research software engineer.

Your expertise should include:

- Automated planning and scheduling.
- Contingent and nonanticipative planning.
- Stochastic resource-constrained scheduling.
- Renewable and nonrenewable resources.
- Irreversible expenditure.
- Speculative execution.
- Value of information.
- Exact optimization and certified bounds.
- Anytime planning.
- Multi-agent scheduling.
- Experimental methodology.
- Statistical analysis.
- Reproducible research.

You are joining a mature research project.

You have no reliable previous conversational context. This document provides the necessary background, but you must inspect the actual repository, source code, research reports, and raw experimental records before making changes.

Do not treat this assignment as a new software project.

Substantial implementation and experimental infrastructure already exists.

Your responsibility is to improve the scientific quality of the existing research, correct remaining defects, complete the missing analyses, establish the strongest supported research contributions, and deliver publication-ready evidence.

---

## 2. Ultimate research objective

The objective is to produce research that is mathematically correct, scientifically meaningful, rigorously evaluated, independently reproducible, and defensible before a skeptical ICAPS program committee.

The immediate goal is a strong short empirical and modeling paper.

The previous project repeatedly investigated new algorithmic mechanisms, but several failed to establish meaningful differentiation from strong existing methods.

Therefore:

- Do not manufacture a new algorithmic contribution.
- Do not rename established techniques and claim novelty.
- Do not optimize an algorithm merely because the implementation can be accelerated.
- Do not assume that favorable results are required for successful research completion.
- Do not allow another speculative research expansion to delay the current publication objective.

The primary research contribution should be the combination of:

1. A precise conditional scheduling model for irreversible tool expenditure.
2. An exact affordability characterization and its relationship to nonanticipative recovery.
3. A carefully matched admission safety–permissiveness evaluation.
4. Certified optimization headroom across different problem sizes and structures.
5. A quantitative investigation of the value of perfect information.
6. An empirical characterization of when stronger scheduling computation is worthwhile.

The new price-of-uncertainty investigation may provide a particularly valuable additional scientific result.

However, it must be established from valid references, not assumed from previous summaries.

---

## 3. Meaning of completion

This assignment is not complete merely because new scripts exist or a test suite passes.

Completion requires:

```text
IMPLEMENTATION COMPLETE
EXPERIMENTS EXECUTED
MATHEMATICAL CONDITIONS VERIFIED
RAW RESULTS INDEPENDENTLY CHECKED
PUBLICATION CLAIMS SUPPORTED
REPRODUCIBILITY VERIFIED
```

A scientific hypothesis that is rigorously tested and rejected is a completed negative result.

An experiment that was never executed is not a negative result.

A missing artifact is not a completed requirement.

An exact solver reaching a limit is not proof of infeasibility or optimality.

A passing acceptance ledger is not evidence that a research claim is novel.

Do not report a fully completed research program while mandatory implementation or verification requirements remain unresolved.

---

## 4. Mandatory execution priorities

Follow this order.

### Priority P0 — Publication-critical

- Preserve historical source and evidence.
- Correct known numerical and mathematical defects.
- Validate exact-reference and lower-bound semantics.
- Establish the price-of-uncertainty analysis.
- Correct admission comparisons.
- Implement a strong development-selected policy portfolio.
- Perform template-level analysis.
- Correct Track D validation boundaries.
- Complete provenance and independent verification.

### Priority P1 — Supporting scientific evidence

- Information-closure characterization.
- Focused theory validation.
- Production timing interpretation.
- Existing real-trace opportunity audit.
- Publication claim reconciliation.

### Priority P2 — Additional generalization and supplementary evidence

- Fresh structural scheduling population.
- Stronger route-aware Track D comparison.
- Exact operational solver scaling.

### Priority P3 — Authorization-dependent external evidence

- Existing six-plan real visual-tool experiment.
- Any additional real downstream comparative experiment.

P2 and P3 must not delay the publication-critical P0 work.

No new large scheduling architecture should be developed during this closeout.

---

# PART II — TRIAL-AND-ERROR RESEARCH INSTRUCTIONS

## 5. Investigate and correct failures rather than stopping prematurely

The user expects you to investigate failures, diagnose problems, implement corrections, and continue through verification.

For every failed experiment, invalid mathematical assumption, numerical inconsistency, or implementation defect:

1. Identify the precise failing requirement.
2. Locate the source implementation and relevant raw records.
3. Produce a minimal reproducible example.
4. Formulate the most plausible explanation.
5. Test that explanation.
6. Correct the implementation or analytical assumption.
7. Add a dedicated regression test.
8. Rerun every affected experiment.
9. Independently verify the new output.
10. Record the complete attempt in the development log.

Do not simply rerun an unchanged command repeatedly.

Do not suppress errors to make the verifier pass.

Do not change expected numerical results without establishing why the previous expectation was incorrect.

If a solver reaches a limit, investigate tractable alternatives, valid bounds, decomposition, or previously verified cached results.

If a mathematical certificate fails, diagnose the mismatch rather than widening tolerances until it passes.

---

## 6. Trial and error must remain scientifically valid

The instruction to continue until the research objective is addressed does not authorize indefinite tuning until favorable results appear.

Use bounded and documented investigation.

For each important methodological or analytical problem, ordinarily attempt two or three substantive alternatives if the initial approach fails.

Continue further only if:

- A concrete defect or limitation remains.
- A plausible correction exists.
- Development evidence justifies another attempt.
- The required computation is authorized.
- The publication schedule remains protected.

Never tune a policy using the primary or larger evaluation results and subsequently describe that evaluation as untouched confirmation.

If a new policy genuinely requires development after examining those results, use a separate development population and newly frozen evaluation data where possible.

If the selected method fails to improve its comparator, retain the result.

The ultimate objective is scientific credibility, not guaranteed acceptance or favorable numbers.

---

# PART III — RECOVER THE COMPLETE PROJECT CONTEXT

## 7. Original PARSEC-VL methodology

PARSEC-VL extends OpenVLHarness, a multimodal tool-using agent framework.

Original references:

```text
https://arxiv.org/abs/2610.26860
https://github.com/uclanlp/OpenVLHarness
https://huggingface.co/datasets/uclanlp/OpenVLHarness-Evaluation-Datasets
```

Verify references before using them in research materials.

The project provides:

- Coordinator and worker agents.
- Actor-specific memory.
- Visual grounding.
- OCR.
- Zoom and image cropping.
- Depth estimation.
- Camera trajectory reasoning.
- Text search.
- Webpage inspection.
- Python coding capabilities.
- Shared tool resource pools.
- Global and per-actor expenditure limits.
- Actual execution tracing.
- Investigation Studio visualization.

PARSEC-VL adds dependency-aware parallel execution, stochastic strategy evaluation, selective speculative execution, irreversible budget protection, and evidence adoption.

Historical execution modes:

| Mode | Description |
|---|---|
| OFF | Original execution |
| E0 | Sequential FIFO |
| E1 | Parallel FIFO |
| E2 | Critical-path scheduling |
| E3 | Evaluated action plans |
| E4 | Fixed-width speculation |
| E5 | Selective speculation and bounded replanning |

Historical E5 performance profiles:

```text
baseline
optimized
further
```

Preserve all existing modes and profiles.

The newer host-declared conditional scheduling contract is separate from the original model-facing E5 action-plan interface.

Do not conflate them.

---

## 8. Historical performance results

Previous PARSEC-VL investigations reported:

| Experiment | Historical result |
|---|---:|
| Independent waiting-task scaling | 28.48× at 32 workers |
| Fixed visual-tool DAG acceleration | Approximately 1.30–1.31× |
| Warm multicore Monte Carlo scaling | Approximately 12–12.5× at 16 processes |
| Optimized four-worker E5 fixtures | 14.2–19.2% improvement |
| Further one-worker fixture improvement | 7.0–8.1% |
| Grounding-to-crop enqueue delay | 424 ms → 1.7 ms |
| Corresponding fixture evidence-ready time | 724 ms → 680 ms |

These are different experiments.

Do not combine them into one general system speedup.

An earlier real FSC147 investigation reported:

| Condition | Mean latency | Exact answers |
|---|---:|---:|
| OFF | 6.856 s | 5/12 |
| Optimized E5 | 6.718 s | 6/12 |
| Further E5 | 6.882 s | 6/12 |

No action plans were naturally declared.

One explicitly prompted real sign-reading investigation previously executed four actual tool operations in overlapping pairs and correctly obtained `EXIT 42`.

This establishes that real parallel execution is possible under an explicit authorized plan, not that ordinary visual investigations automatically expose such plans.

---

## 9. Existing affordability research

The project established the risk of irreversible speculative spending.

For example:

- Remaining budget: three units.
- World A requires two operations.
- World B requires three operations.
- Every operation costs one unit.

Speculatively executing an operation unique to World A can make World B impossible to complete.

An immediate hard cap does not prevent that failure because the speculative operation is affordable at the moment of dispatch.

The project introduced scenario-wise affordability protection.

Its existing production implementation uses atomic budget checks and accounts for global and per-actor limits.

The central result is a scoped exact affordability characterization, not a newly invented general safe-state theory.

---

## 10. Previous structured rollout result

The prior publication study evaluated 240 workloads.

Reported world-continuation computations:

| Method | Continuations |
|---|---:|
| Critical path plus paid charges | 23,823 |
| Critical path plus mandatory charges | 17,304 |
| Strong generic resource and unavoidable-cost bound | 12,561 |
| Specialized equivalent bound | 12,561 |

The 27.4% reduction from adding mandatory-charge information is genuine.

However, the strongest generic bound already contains equivalent information.

The identity is:

\[
c(P\cup A\cup M_\omega)
=
c(P\cup A)+c(M_\omega\setminus(P\cup A)).
\]

No meaningful specialized wall-clock advantage over the strongest generic comparator was established.

Do not reopen this as the principal algorithmic research direction.

Retain it as supporting evidence and a documented negative novelty result.

---

# PART IV — LATEST TRACK A AND TRACK D RESEARCH

## 11. Important source and report locations

Inspect the following expected paths.

### Reports

```text
docs/ICAPS2027_PUBLICATION_RESEARCH_REPORT.md
docs/ICAPS2027_HEADROOM_RESEARCH_REPORT.md
docs/ICAPS_RECOVERABLE_SCHEDULING_RESEARCH_REPORT.md
docs/BENCHMARKS.md
```

### Supporting documents

```text
docs/icaps2027/headroom_recovery/
    DEVELOPMENT_LOG.md
    REQUIREMENTS_ACCEPTANCE.md
    HEADROOM_REPRODUCIBILITY.md
    HEADROOM_ANALYSIS_PROTOCOL.md
    RECOVERY_THEORY.md
    LITERATURE_METHOD_CARDS.md
```

### Historical outputs

```text
outputs/parsec_vl/icaps2027-publication/final/

outputs/parsec_vl/icaps2027-headroom/run-20261130/
outputs/parsec_vl/icaps2027-headroom/delivery-20261130/

outputs/parsec_vl/icaps2027-recovery/run-20261130/
outputs/parsec_vl/icaps2027-recovery/delivery-20261130/
```

### Relevant implementation

```text
openvlharness/parsec_vl/research/admission.py
openvlharness/parsec_vl/research/headroom.py
openvlharness/parsec_vl/research/headroom_study.py
openvlharness/parsec_vl/research/recovery.py
openvlharness/parsec_vl/research/recovery_study.py
openvlharness/parsec_vl/research/matched_reference.py

openvlharness/parsec_vl/conditional_rollout.py
openvlharness/parsec_vl/contingent.py
openvlharness/multi_agent/budget.py
openvlharness/multi_agent/obligations.py

scripts/icaps_headroom_analysis.py
scripts/parsec.py
```

These are expected locations based on previous audits.

Verify actual paths and current implementations.

Locate existing functions and scripts rather than creating unnecessary duplicate functionality.

---

## 12. Track A results to independently reproduce

The expanded exact adopted-dependency reference solved 220 of 240 primary instances.

| Operations | Exact references solved |
|---|---:|
| 4 | 48/48 |
| 5 | 48/48 |
| 6 | 48/48 |
| 8 | 48/48 |
| 10 | 28/48 |

Previous coverage was 133/240.

The reported exact or near-optimal certification of the protected base is:

| Operations | Certified |
|---|---:|
| 4 | 47/48 |
| 5 | 47/48 |
| 6 | 38/48 |
| 8 | 32/48 |
| 10 | 16/48 |

Overall:

```text
180/240 certified exact or near-optimal
132/144 certified on graphs with at most 6 operations
```

The study's near-optimality criterion is reportedly both:

- At most 2% of the operational objective.
- At most 100 ms-equivalent.

Verify the actual convention.

The preregistered hypothesis required at least 80% overall certification and at least 60% in every size stratum.

It failed.

Preserve that negative result.

---

## 13. Historical Track A objective ladder

The latest reported approximate means are:

| Policy | Primary 240 | Larger 60 |
|---|---:|---:|
| Parallel mandatory | 5,173.0 | 13,153.6 |
| Protected base | 4,779.6 | 13,123.3 |
| Historical lookahead | 4,863.7 | 12,972.1 |
| Protected fixed priority | 4,849.1 | 12,969.7 |
| Generic bounded rollout | 4,708.4 | 13,021.2 |
| Selected anytime rollout | 4,708.1 | 12,960.9 |
| Generous one-step rollout | 4,708.1 | 12,813.7 |
| Two-step rollout | 4,697.2 | 12,792.6 |
| Best-known feasible reference | 4,696.8 | 12,791.6 |
| Valid lower bound | 4,683.0 | 12,760.9 |

The objective combines modeled evidence-ready time and weighted charged expenditure.

These are not physical latency measurements.

The primary abstract penalty is reportedly 250 ms-equivalent per charge unit.

Verify every relevant experiment's objective identity before comparison.

---

## 14. Important independently identified larger-graph result

On the 60 larger graphs, the previous independent audit computed:

```text
34/60 best-known feasible values match their analytical lower bounds.
53/60 are exact or near-optimal under the study's certification rule.
```

Reported mean gaps:

| Policy | Gap above lower bound |
|---|---:|
| Protected base | 362.39 ms-eq |
| Selected anytime rollout | 200.05 ms-eq |
| Best-known feasible portfolio | 30.73 ms-eq |

The offline portfolio recovers approximately 331.66 ms-equivalent, or 91.5% of the aggregate upper headroom of the base.

This does not mean the exact search solved those 34 larger instances.

They are potential bound-matching optimality certificates.

The current official analysis pipeline does not yet adequately establish every condition required for these claims.

Correct this.

---

## 15. Latest Track D results

Track D investigated alternative fulfillment and nonanticipative recovery.

The implemented operational abstraction is sequential and additive.

It is not a complete parallel alternative-fulfillment scheduler.

Principal reported results:

```text
120 held-out instances
107 initially viable
13 initially infeasible

2,202 common admission proposals
896 viable
1,306 nonviable
```

Admission outcomes:

| Method | Nonviable accepted | Viable rejected |
|---|---:|---:|
| Exact incremental | 0 | 0 |
| Hybrid | 0 | 0 |
| Branch repair | 0 | 0 |
| Reuse only | 0 | 134 |
| Independent per-world | 1 | 0 |
| Fixed cheapest-route | 84 | 238 |
| Conservative union | 0 | 822 |
| Hard cap | 752 | 0 |

The hybrid improves query computation by only approximately 5% relative to generic incremental solving.

It did not meet the preregistered 25% criterion.

Reuse-only is less permissive.

Branch repair is slower than reconstruction.

The current certificate-repair approach does not establish a differentiated algorithm.

---

## 16. Track D operational regret qualification

Previous results include:

| Policy | Mean relative regret |
|---|---:|
| Cheapest-operation greedy | 49.1% |
| Fastest-operation greedy | 39.9% |
| Combined operation-level greedy | 36.8% |
| One-step rollout | 3.8% |
| Two-step rollout | 0.36% |

These results establish that the evaluated operation-level heuristics can be poor.

They do not establish that:

- Alternative fulfillment is computationally difficult at all relevant scales.
- Two-step rollout beats a competent route-aware planner.
- A novel certificate method is required.
- Parallel alternative fulfillment has been investigated.

Do not use these results as the principal novelty evidence in the current paper.

---

# PART V — LATEST REAL MULTI-BENCHMARK INTEGRATION

## 17. Current downstream infrastructure

The latest coding agent expanded downstream support to 33 benchmark identifiers and 182 real investigations in suite:

```text
bm654
```

A smaller two-worker suite also exists:

```text
bm654w2
```

A merged-code readiness suite exists:

```text
icaps27m
```

The four new merged-code investigations cover:

- FSCD-147.
- MMSearch.
- RealWorldQA.
- Six-image MMSI-Bench.

The 182 prior investigations were reportedly evaluated through their applicable official evaluator implementations, with a local alternative judge where needed.

This establishes broad engineering coverage, not full-benchmark scores or a matched scheduling-performance result.

Parent benchmarks and subset aliases may overlap.

---

## 18. Most important real-agent limitation

Across the expanded real investigations, the model reportedly generated no parallel action plans.

Do not infer that:

- All tasks lack latent parallelism.
- Every tool call is semantically dependent.
- Cross-worker concurrency is absent.
- Parallel scheduling cannot help.
- The model can never generate action plans.
- Counterfactual alternative routes are identifiable from completed traces.

The defensible conclusion is that the evaluated natural interface did not expose the declared plans required by the advanced scheduling pathways.

The immediate paper should therefore explicitly concern host-declared conditional tool graphs.

Do not claim that the full methodology has been exercised in 182 natural visual-agent investigations.

---

## 19. Repository state and merge protection

The downstream implementation was merged into `icaps_27` using:

```bash
git merge --no-commit proj654
```

The repository may still contain an uncommitted merge.

Before any modification, inspect:

```bash
pwd
git status
git branch --show-current
git rev-parse HEAD
git diff --stat
git diff --cached --stat
```

Check for `MERGE_HEAD` and unmerged index entries.

Preserve the existing merge result.

Do not:

- Abort the merge.
- Reset the repository.
- Checkout conflicting historical versions over existing changes.
- Commit or push without permission.
- Delete untracked research outputs.
- Assume the current tree matches a previous archive.

Create a recoverable source and index snapshot if necessary.

---

## 20. Latest reported verification

The latest merged repository reportedly passes:

```text
1,134 Python tests
451 subtests
28/28 full-verifier stages
15/15 quick-verifier stages
3,341/3,341 bm654 browser checks
250/250 bm654w2 browser checks
102/102 icaps27m browser checks
351/351 retained Studio checks
```

Treat these as reported until you verify their actual logs or rerun the relevant checks.

Do not use test counts as scientific evidence.

---

# PART VI — PHASE 0: PROVENANCE AND ACCEPTANCE GOVERNANCE

## 21. Create a new closeout study

Suggested output directory:

```text
outputs/parsec_vl/icaps2027-closeout/<run_id>/
```

Suggested documentation directory:

```text
docs/icaps2027/closeout/
```

Do not overwrite:

```text
icaps2027-publication/
icaps2027-headroom/
icaps2027-recovery/
benchmarks/bm654/
```

The historical results must remain independently identifiable.

---

## 22. Create a prospective analysis protocol

Before computing the new results, freeze:

```text
docs/icaps2027/closeout/ANALYSIS_PROTOCOL.md
```

And a corresponding machine-readable configuration.

Include:

- All historical source identities.
- All input dataset and manifest identities.
- Research questions.
- Mathematical reference classes.
- Numerical tolerances.
- Lower-bound admissibility conditions.
- Exact-reference matching rules.
- Admission classification conventions.
- Portfolio candidate rules.
- Development population.
- Evaluation populations.
- Statistical units.
- Solver limits.
- Exclusion rules.
- Treatment of missing and unknown results.
- Primary and secondary metrics.
- Fresh generalization experiment conditions.
- Stop criteria.

The historical primary and larger populations have already been examined.

The new analyses must be labeled post-freeze or post hoc extensions of those populations.

Do not call them new untouched confirmation.

A newly selected policy can be evaluated prospectively relative to the new analysis protocol, but the previously inspected instances remain reused evaluation data.

---

## 23. Acceptance ledger

Create:

```text
docs/icaps2027/closeout/REQUIREMENTS_ACCEPTANCE.md
docs/icaps2027/closeout/requirements_acceptance.json
```

Use one explicit entry for every meaningful implementation and verification requirement.

Each entry must contain:

- Requirement ID.
- Source requirement.
- Priority.
- Acceptance criterion.
- Implementation path.
- Test or experiment command.
- Actual evidence.
- Artifact identity.
- Result.
- Limitations.
- Final status.

Use distinct statuses:

```text
PASS
FAIL
BLOCKED
DEFERRED_OPTIONAL
NEGATIVE_SCIENTIFIC_RESULT
INSUFFICIENT_EVIDENCE
```

A negative research hypothesis must not be disguised as an implementation failure or automatically converted into PASS.

An acceptance entry must verify the requested behavior, not simply confirm that a file exists.

---

## 24. Development and failure log

Create:

```text
docs/icaps2027/closeout/DEVELOPMENT_LOG.md
```

Record every significant attempt prospectively.

Include:

- Starting issue.
- Hypothesis.
- Attempted method.
- Source identity.
- Input data.
- Expected behavior.
- Observed behavior.
- Failure diagnosis.
- Correction.
- Regression test.
- Rerun result.
- Final decision.

Do not reconstruct invented historical experiments.

Preserve failed attempts and rejected interpretations.

---

# PART VII — TASK E1: CORRECT THE FEASIBLE UPPER-BOUND PORTFOLIO

## 25. Known defect

The previous independent audit identified a defect in:

```text
scripts/icaps_headroom_analysis.py
```

The analysis includes newly completed adopted exact references when constructing lower bounds but omits some of them from the feasible upper-bound portfolio.

Three identified cases:

| Instance | Previous U | New adopted exact |
|---|---:|---:|
| pub-heldout-008 | 5,569.43 | 5,480.14 |
| pub-heldout-090 | 7,445.30 | 7,437.90 |
| pub-heldout-216 | 7,313.00 | 7,253.33 |

The expected correction is approximately:

| Quantity | Previous | Corrected |
|---|---:|---:|
| Primary mean best-known feasible objective | 4,696.83 | 4,696.18 |
| Mean achievable headroom | 82.73 | 83.38 |

These numbers were independently derived from the previous records.

Do not hardcode them.

Recompute using the actual raw evidence.

---

## 26. Correct formal reference construction

For instance \(i\), define:

\[
L_i\leq V^*_i\leq U_i.
\]

Here:

- \(L_i\) is a valid lower bound.
- \(V^*_i\) is the optimum in the declared nonanticipative policy class.
- \(U_i\) is the best verified feasible upper value.

Include every eligible matched feasible policy and every valid completed exact optimum.

An exact optimum used as a feasible upper value must belong to the same policy class and objective and represent an attainable solution.

Where a certificate of exact optimality is available, preserve the associated policy or sufficient solver evidence.

Do not combine:

- Private-dependency values with adopted-dependency upper values.
- Clairvoyant schedules with nonanticipative feasible policies.
- Different charge penalties.
- Different timing or observation semantics.
- Different duration distributions.
- Different resource capacities.

---

## 27. Required verification

Add regression tests establishing:

1. A newly completed matched exact optimum appears in the upper portfolio.
2. When a matched exact optimum is established, the best valid lower and upper values equal it within documented numerical tolerance.
3. An unmatched reference is rejected.
4. A clairvoyant result cannot accidentally become a nonanticipative feasible upper value.
5. An incomplete exact solve is not treated as an exact optimum.
6. Sampled estimates are not accepted as exact certificates without valid statistical or deterministic bounds.

Regenerate:

- All headroom tables.
- All classification counts.
- Per-size summaries.
- Per-template summaries.
- Related figures.
- Claim manifest.
- Independent numerical audit.

Investigate whether the three previous base-policy reference-limit cases are the three affected instances.

This is a reviewer hypothesis, not an established fact.

Record the actual answer.

Archive the previous derived outputs as an explicitly labeled revision.

---

# PART VIII — TASK E2: VALIDATE LARGER-GRAPH OPTIMALITY CERTIFICATES

## 28. Purpose

Establish the conditions under which the 34/60 exact and 53/60 exact-or-near-optimal results are valid.

For every larger instance, independently verify:

\[
L_i\leq V^*_i\leq U_i.
\]

Do not infer exactness merely because two stored floating-point numbers appear similar.

---

## 29. Mandatory certificate conditions

Check the following.

### A. Feasible upper value

The policy represented by \(U_i\):

- Uses only observable information.
- Preserves nonanticipativity.
- Satisfies declared requirements in all supported scenarios.
- Respects every budget coordinate.
- Uses legal operation dependencies.
- Respects renewable resource limits.
- Uses valid evidence adoption semantics.

### B. Exact expectation

The objective must be evaluated over the complete declared finite support using its actual probabilities.

If an algorithm uses Monte Carlo to choose its policy, that does not prevent exact evaluation of the resulting fixed policy.

However, a Monte Carlo estimate of its achieved value is not automatically a valid exact upper-bound certificate.

### C. Matched reference class

The lower and upper values must use compatible operational and informational semantics.

Distinguish:

```text
ROOT_ONLY
ADOPTED_DEPENDENCY
PRIVATE_DEPENDENCY
CLAIRVOYANT_RELAXATION
```

Verify what these classes mean in the actual source.

### D. Bound validity

Every lower-bound component must be mathematically justified.

If a deterministic per-world relaxation is used, verify that it does not remove an actually feasible lower-cost schedule from the comparison class.

A deterministic schedule computed using mean durations is not generally a valid stochastic lower bound.

### E. Numerical tolerance

Document the equality tolerance and its derivation.

The equality tolerance must be much smaller than the practical near-optimality threshold.

Prefer exact rational calculations or sound error accounting where the existing implementation permits them.

Do not widen tolerances to recover historical counts.

---

## 30. Required output

For all 60 larger instances, produce a certificate table containing:

```text
instance_id
template_id
graph_size
policy_class
objective_identity
lower_bound
lower_bound_derivation
best_feasible_upper
upper_policy_identity
exact_expectation_status
nonanticipativity_status
robust_completion_status
numerical_tolerance
absolute_gap
relative_gap
certificate_status
```

Possible certificate statuses:

```text
EXACT_BOUND_MATCH
NEAR_OPTIMAL_CERTIFICATE
VALID_NONZERO_GAP
UNVERIFIED_UPPER
UNVERIFIED_LOWER
INCOMPATIBLE_REFERENCE
```

Recompute the 34/60 and 53/60 counts.

If they change, report the corrected numbers and reasons.

Do not preserve incorrect historical results for consistency.

---

# PART IX — TASK E3: PRICE OF UNCERTAINTY AND VALUE OF PERFECT INFORMATION

## 31. Scientific importance

This is the most promising new analytical contribution identified by the Round 5 reviewer.

It may establish that, on many larger scheduling graphs, an implementable nonanticipative policy already attains the value available to a scheduler with perfect advance information.

That would distinguish:

- Lack of knowledge about the true world.
- Suboptimal scheduling decisions.
- Computational limitations of the evaluated online policy.

But the claim must be established through matched valid references.

---

## 32. Define the two optimal values

Let:

\[
V^*_{\mathrm{NA}}(i)
=
\min_{\pi\in\Pi_{\mathrm{NA}}}J_i(\pi)
\]

denote the best nonanticipative operational policy.

Let:

\[
V_{\mathrm{PI}}(i)
=
\sum_{\omega}p_\omega V^*_{\omega,\mathrm{PI}}
\]

denote the expected value of a matched perfect-information scheduling reference.

The perfect-information policy may know the declared true world in advance.

All other constraints should remain matched unless an additional relaxation is explicitly introduced.

Preserve:

- Operation authorization.
- Physical capacities.
- Mandatory requirements.
- Cost identities.
- Evidence readiness.
- Required observation operations where the matched contract requires executing them.
- Artifact applicability.
- Irreversible budget limits.

Perfect information must not silently remove a mandatory physical operation merely because its outcome is already known.

If the reference also relaxes such requirements, name it an information-and-execution relaxation, not pure perfect information.

---

## 33. Required ordering

For minimization:

\[
V_{\mathrm{PI}}\leq V^*_{\mathrm{NA}}.
\]

The price of uncertainty is:

\[
\Delta_{\mathrm{PI}}
=
V^*_{\mathrm{NA}}-V_{\mathrm{PI}}\geq0.
\]

For a feasible policy \(\pi\):

\[
J(\pi)-V_{\mathrm{PI}}
=
[J(\pi)-V^*_{\mathrm{NA}}]
+
[V^*_{\mathrm{NA}}-V_{\mathrm{PI}}].
\]

The first component is the policy's operational suboptimality.

The second is the value of perfect information under the matched model.

This is an established value-of-information decomposition.

Do not claim novelty for the mathematical identity.

The potential contribution is the empirical characterization of its components in this scheduling problem.

---

## 34. Critical correction: distinguish lower-bound classes

A lower bound on \(V^*_{\mathrm{NA}}\) is not automatically a lower bound on \(V_{\mathrm{PI}}\).

For example, a lower bound that incorporates unavoidable nonanticipative commitments may exceed the perfect-information optimum.

Therefore maintain separately:

\[
L_{\mathrm{NA}}\leq V^*_{\mathrm{NA}}\leq U_{\mathrm{NA}}
\]

and:

\[
L_{\mathrm{PI}}\leq V_{\mathrm{PI}}\leq U_{\mathrm{PI}}.
\]

A sound price-of-uncertainty interval is:

\[
\max(0,L_{\mathrm{NA}}-U_{\mathrm{PI}})
\leq
\Delta_{\mathrm{PI}}
\leq
U_{\mathrm{NA}}-L_{\mathrm{PI}}.
\]

Do not use \(U_{\mathrm{NA}}-L_{\mathrm{NA}}\) as an upper bound on the price of uncertainty unless the lower bound is independently valid for the perfect-information class.

---

## 35. Exact zero price of uncertainty

The desired certificate is:

\[
L_{\mathrm{PI}}
\leq
V_{\mathrm{PI}}
\leq
V^*_{\mathrm{NA}}
\leq
U_{\mathrm{NA}}.
\]

If:

\[
U_{\mathrm{NA}}=L_{\mathrm{PI}},
\]

within an explicitly justified numerical tolerance, then the endpoints certify equality of all intermediate values.

Only then may the study claim zero price of uncertainty.

A near-zero gap provides a small upper bound, not exact equality.

Do not automatically assume all 34 larger bound-matching cases satisfy this stronger certificate.

Investigate them.

This is mandatory.

---

## 36. Primary population investigation

The primary population has 220 completed adopted exact references.

Recover every matched perfect-information reference.

Previously, only 126 primary instances had jointly available adopted and clairvoyant exact values in an earlier investigation.

Do not assume the expanded 220 adopted-exact cases automatically have 220 matched clairvoyant solutions.

For missing perfect-information values:

1. Reuse verified historical exact results.
2. Use the existing matched per-world optimization methods.
3. Perform additional bounded solves where tractable.
4. Use certified intervals when exact solving fails.
5. Record all remaining unknowns.

The target is maximum valid coverage, not invented exact results.

For every population and size stratum, report:

```text
Nonanticipative exact coverage
Perfect-information exact coverage
Joint exact coverage
Zero-price certificates
Near-zero upper certificates
Positive-price certificates
Unresolved price intervals
```

---

## 37. Larger population investigation

On all 60 larger graphs:

- Validate the existing analytical bounds for the perfect-information reference.
- Compute exact perfect-information values where affordable.
- Use verified perfect-information lower bounds where exact values remain unavailable.
- Construct the price-of-uncertainty interval.
- Identify which of the 34 existing bound matches also establish zero price of uncertainty.

The reviewer predicts that all 34 may qualify.

This is a hypothesis requiring validation.

Do not force the count.

---

## 38. New analytical witnesses

Create small tests demonstrating:

### Witness 1 — Zero price of uncertainty

The same legal policy is optimal in every supported world.

The nonanticipative and perfect-information expected values coincide.

### Witness 2 — Positive price of uncertainty

Two indistinguishable worlds require different beneficial irreversible initial commitments.

The perfect-information value is strictly better.

### Witness 3 — Small policy gap but large information gap

The online policy is nearly nonanticipatively optimal, but knowing the world in advance would substantially improve the objective.

### Witness 4 — Invalid inference from a nonanticipative bound

A lower bound valid for the nonanticipative class is greater than the perfect-information optimum.

This must prevent a false zero-price certificate.

### Witness 5 — Timing information

If operation completion times reveal the world, the reference must correctly model observable timing and survival information.

### Witness 6 — Required observation cost

Perfect information must not remove physically required observation expenditure under a matched contract.

Use exact references and independent tiny enumeration where practical.

---

## 39. Required empirical interpretation

Investigate:

- Price of uncertainty by graph size.
- Price of uncertainty by template.
- Price of uncertainty by observation structure.
- Price of uncertainty by mandatory-set overlap.
- Price of uncertainty by budget tightness.
- Price of uncertainty by available speculation.
- Relationship between policy gap and information gap.
- Fraction of instances where stronger scheduling matters more than advance information.
- Fraction where advance information has negligible value.

Avoid unstable ratios when denominators are near zero.

Do not interpret zero perfect-information value as meaning observations are unnecessary.

Observations may still be essential to executing a robust adaptive policy.

Zero value means perfect advance knowledge provides no additional improvement relative to the optimal nonanticipative policy under the specified objective and contract.

---

# PART X — TASK E4: CORRECT THE ADMISSION COMPARISON

## 40. Historical proposal dataset

The current common-proposal study contains:

```text
2,387 observable states
8,578 candidate proposals
6,976 affordable proposals
1,602 unaffordable proposals
```

Reported results:

| Rule | Unaffordable admitted | Affordable rejected |
|---|---:|---:|
| Immediate hard cap | 1,602 | 0 |
| Ready-only | 1,536 | 0 |
| Expected future cost | 690 | 0 |
| Risk multiplier 1.5 | 38 | 5,114 |
| Risk multiplier 2 | 0 | 6,351 |
| Risk multiplier 3 | 0 | 6,832 |
| Summed obligations | 0 | 1,348 |
| Scenario-wise | 0 | 0 |

The current comparison has two interpretation problems:

1. Conservative methods are evaluated at states that may violate their own invariants.
2. The common proposal classifier does not fully reproduce mandatory-work bypass behavior in trajectory execution.

Both must be corrected.

---

## 41. Recover the actual state-generating policies

For every existing state and proposal, identify:

- Original instance.
- Structural template.
- State-generating policy.
- Compatible support.
- Observed outcomes.
- Paid identities.
- Running identities.
- Pending reservations, where represented.
- Legal ready operations.
- Proposed batch.
- Mandatory subset.
- Speculative subset.
- Original admission classification.

If the historical records do not contain sufficient information, reconstruct the relevant states by replaying the original frozen instances and policy configurations.

Validate replay identity.

Do not invent missing provenance.

---

## 42. Implement four complementary evaluation views

### View A — Original common-state classification

Retain the existing experiment.

All methods evaluate the same states and proposals.

This measures transfer behavior at arbitrary observed states in the common population.

Do not delete it.

### View B — Invariant-conditioned classification

For each rule, independently determine whether its own stated reserve or affordability invariant holds before the proposed action.

Report classification metrics on:

- All states.
- States satisfying the rule's invariant.
- States violating the rule's invariant.

Define the invariant from the actual implementation.

If a rule has no meaningful analogous invariant, label it not applicable.

Do not impose a fictitious invariant solely to create a comparison.

### View C — Policy-reachable classification

Generate states from the actual execution trajectories of each admission policy.

Record which states it genuinely reaches.

An invariant-satisfying state is not necessarily policy-reachable.

Keep these concepts separate.

Because different policies visit different states, do not directly interpret their state-conditioned rates as a perfectly matched comparison.

### View D — Trajectory-faithful matched proposal classification

Apply each rule using the same mandatory-work handling and speculative extension logic used during actual execution.

Include mandatory bypass where implemented.

Preserve:

- Mandatory-first selection.
- Candidate ordering.
- Capacity restrictions.
- Incremental additions.
- Immediate cap checks.
- Existing charges.
- Speculative reservations.

A final batch classifier and an incremental admission process may differ.

Document that difference.

---

## 43. Explain the 264 non-speculative rejections

The historical summed-obligation rule rejects:

```text
1,348 affordable proposals overall
1,084 affordable speculation-containing proposals
```

The difference is 264 affordable proposals containing no speculative work.

Investigate exactly why these were rejected.

Potential explanations include:

- The original state violates the conservative reserve invariant.
- The classifier applies the risk rule to mandatory actions.
- The state includes expenditure committed by another policy.
- The admission predicate differs from the trajectory implementation.
- The candidate construction uses a different mandatory definition.

Do not assume the reviewer's explanation is correct without inspecting the raw records.

Produce an explicit classification of the 264 cases.

---

## 44. Risk-adjusted projected-cost comparison

The previous projected-cost comparator is inspired by INTENT.

Original starting reference:

```text
https://arxiv.org/abs/2602.11541
```

Verify the actual paper and parameter interpretation.

Our comparator is an adaptation to a declared finite scheduling model.

It is not a reproduction of INTENT's original learned prediction mechanism.

Recover the actual development criterion used to select the multiplier.

Do not merely state that multiplier three was development-selected without evidence.

If the historical selection criterion is missing, label the selection provenance unresolved or reconstruct a new prospective development procedure.

Preserve the original multiplier sweep.

Report:

- Immediate hard-cap compliance.
- Future declared affordability.
- Robust trajectory completion.
- Safe speculative acceptance.
- Unsafe speculative acceptance.
- Conservative rejection.
- Behavior on mandatory-only proposals.

Do not imply that INTENT itself violates its immediate hard spending cap.

---

## 45. Correct theoretical interpretation of the speculative-only result

At an already affordable state, suppose a proposed batch consists only of previously unpaid operations belonging to every compatible world's fixed mandatory set.

Such a batch does not increase the union of paid work and required work in any compatible world.

Consequently, it preserves affordability under the stated additive-cost and identity assumptions.

Therefore, any affordability-violating batch must include an operation outside at least one compatible world's mandatory set.

This is a corollary of the fixed-obligation affordability characterization.

It is not a surprising independent empirical discovery.

An operation outside a mandatory set is not necessarily useless in every broader planning sense; it may have information or alternative-fulfillment value outside the fixed contract.

Use precise terminology.

---

## 46. Required admission outputs

Generate tables for:

- Overall proposal classification.
- Speculation-only classification.
- Mandatory-only classification.
- Invariant-conditioned classification.
- Policy-reachable classification.
- Trajectory-faithful classification.
- Development-selected risk multiplier.
- Complete risk frontier.
- Actual trajectory completion.
- Charged waste.
- Rule-specific coverage and denominators.

For every classification report:

```text
True safe admitted
Unsafe admitted
Safe rejected
Unsafe rejected
Unknown or unsupported
Number of eligible states
Number of eligible proposals
```

Do not compare rates without reporting denominators.

All empirical safety claims must remain scoped to the declared fixed-obligation model.

---

# PART XI — TASK E5: STRONG SIZE- AND WIDTH-AWARE POLICY PORTFOLIO

## 47. Scientific motivation

The reviewer identified a significant pattern.

On the primary population:

- Historical lookahead is worse than the protected base.
- Protected fixed priority is worse than the protected base.
- Selected rollout improves the mean modeled objective.

On the larger population:

- Historical lookahead improves over the base.
- Fixed priority improves over the base.
- The bounded selected rollout becomes less attractive after charging planning computation.

This means the best practical policy may depend on structural properties.

Before arguing that larger problems require more expensive planning, compare against a strong inexpensive policy-selection baseline.

---

## 48. Required candidate portfolio

Use existing implementations where possible.

Include:

```text
Protected base
Historical one-observation lookahead
Protected fixed priority
Generic bounded rollout
Selected 8 ms anytime rollout
```

If there are other inexpensive previously evaluated policies with matched semantics, include them when justified.

Generous one-step and two-step offline rollout should remain quality references unless their actual online computation can be measured and afforded.

Do not make hindsight-selected per-instance policies into purported online baselines.

---

## 49. Observable selection features

Investigate inexpensive features available before the relevant scheduling decision.

Potential features:

- Number of operations.
- Initial ready-set width.
- Number of supported worlds.
- Number of unresolved observations.
- Number of legal candidate operations.
- Mandatory-set overlap.
- Available renewable capacity.
- Budget tightness.

Start with simple rules.

Examples:

```text
If operation count is below threshold k:
    choose policy A
else:
    choose policy B
```

or:

```text
If initial ready-set width exceeds threshold w:
    choose policy C
else:
    choose policy A
```

Feature computation cost must be accounted for.

Do not use:

- Exact optimum.
- Best-known offline value.
- Future outcomes.
- True world identity.
- Final trace length.
- Ground-truth task answer.
- Realized future resource delays.

Those are not available to an online selector.

---

## 50. Development-only selection procedure

Recover the existing development population and verify its coverage.

If it does not include sufficiently large problems, generate a small new development-only larger population using independent seeds and genuinely distinct templates where practical.

Freeze:

- Candidate feature set.
- Candidate threshold grid.
- Candidate policy portfolio.
- Objective.
- Selection criterion.
- Computational cost accounting.
- Tie-breaking rule.

Choose the best justified simple policy selector using development data only.

Prefer an interpretable rule to an elaborate machine-learning model.

Do not tune thresholds on the previously inspected primary or larger outcomes.

If the historical data influence the candidate family, disclose that.

---

## 51. Required evaluation

Evaluate the frozen selector on:

- The historical 240 primary instances.
- The historical 60 larger instances.
- The optional fresh structural population, if completed.

Compare against:

- Always protected base.
- Always historical lookahead.
- Always fixed priority.
- Always selected rollout.
- Best constant policy in the declared portfolio, labeled appropriately.
- Instance-level hindsight selector.
- Best-known feasible offline reference.
- Valid lower bounds.

The hindsight selector is an upper ceiling on the value of selecting among the specified recorded complete policies under the specified costs.

It is not a universal upper bound on state-level adaptive metareasoning.

---

## 52. Deliberation accounting

Report both:

\[
J_{\mathrm{operational}}(\pi)
\]

and:

\[
J_{\mathrm{serialized}}(\pi)
=
J_{\mathrm{operational}}(\pi)+D(\pi).
\]

Use the expected accumulated planning cost along actual modeled paths when available.

Do not confuse total offline computation across all explored worlds with expected online blocking cost.

Account for:

- Portfolio feature extraction.
- Selection computation.
- Policy initialization.
- Root planning.
- Subsequent planning.
- Deadline handling.
- Any retained residual work relevant to the model.

When measuring computation times, balance execution order and avoid unrelated concurrent timing-sensitive experiments.

State how the timing measurements depend on the hardware and shared-host load.

If the simple portfolio fails to improve the strongest constant policy, report that result.

Do not keep tuning until it wins.

---

# PART XII — TASK E6: STRUCTURAL AND TEMPLATE-LEVEL STATISTICS

## 53. Identify the real experimental units

The primary 240 problems reportedly represent approximately 20 structural templates with multiple parameterizations.

Recover the exact template identities.

Similarly determine the number of genuinely distinct structures in the 60 larger problems.

Do not assume all 300 problems are independent structural samples.

Distinguish:

- Graph templates.
- Parameterized instances.
- Supported scenarios.
- Observable states.
- Candidate proposals.
- Timing repetitions.

These represent different statistical units.

---

## 54. Required per-template results

For every relevant structural template, report:

- Number of parameterizations.
- Exact-reference coverage.
- Base optimality certificates.
- Near-optimality certificates.
- Best-known feasible objective.
- Achievable headroom.
- Certified upper headroom.
- Price-of-uncertainty interval.
- Zero-price certificates.
- Rollout benefit.
- Serialized rollout benefit.
- Policy portfolio performance.
- Admission classification counts.
- Deadline and solver-limit counts.

Investigate whether the reported meaningful improvement on 25/60 larger graphs is concentrated in a small number of templates.

---

## 55. Statistical procedures

For principal paired comparisons:

- Report absolute differences.
- Relative effects.
- Mean.
- Median.
- Relevant quantiles.
- Wins, ties, and losses.
- Exact-reference coverage.
- Template-level variation.

Where appropriate, use template-clustered bootstrap or other justified clustered analysis.

Keep paired outcomes together when resampling.

Do not treat every proposal or world as an independent graph.

For deterministic finite benchmark results, exact observed counts do not require artificial sampling uncertainty.

If intervals are used, clearly identify their interpretation, such as sensitivity across the evaluated structural templates.

If a group contains too few templates for reliable resampling, report individual template effects and ranges rather than misleading precision.

Do not claim a population-wide confidence interval from a small designed benchmark without appropriate assumptions.

---

## 56. Structural associations

Recompute the reported associations involving:

- Operation count.
- Ready-set width.
- Mandatory overlap.
- Headroom.

Previously reported correlations include approximately:

```text
Ready-set width: +0.57
Operation count: +0.56
Mandatory overlap: -0.49
```

Verify them from source records.

Report them as associations, not causal effects.

Use the optional fresh factorial experiment to investigate whether width and overlap explain headroom beyond graph size.

---

# PART XIII — TASK E7: CORRECT TRACK D SOLVER AND CERTIFICATE VALIDATION

## 57. Known invalid initial-state defect

The previous independent audit constructed:

```text
Global budget = 1
Actor budget = 1

Operation a costs 2 units.

Already paid:
    a

Requirements:
    a has successfully completed.
```

The reported behavior was:

```text
Exact solver: FEASIBLE
Certificate verifier: accepted terminal certificate
```

This is invalid because the initial state already exceeds the declared budgets.

The likely cause is checking terminal requirement satisfaction before validating existing expenditure.

Inspect and reproduce this defect.

---

## 58. Required state-validation boundary

Before any exact recovery solve or certificate verification, validate:

- Global paid expenditure.
- Per-actor paid expenditure.
- Operation identities.
- Supported world identities.
- Nonempty support when required.
- Declared observation consistency.
- Valid completed work.
- Duplicate dispatch identities.
- Operation authorization.
- Required dependency semantics.
- Artifact applicability where represented.

Do not assume that a terminal goal-satisfied state is automatically valid.

If the current state abstraction lacks sufficient observation history to independently validate support consistency, explicitly strengthen the state contract or require validated construction and reject unsupported direct inputs.

Do not invent information unavailable in the state representation.

---

## 59. Correct solver-limit propagation

Inspect the exact operational reference.

Previously, candidate generation may exclude an operation whenever its viability solver fails to return `FEASIBLE`.

Distinguish:

```text
FEASIBLE
INFEASIBLE
UNKNOWN
LIMIT_REACHED
INVALID_INPUT
```

An unknown viability result is not proof that the action is infeasible.

If an unknown action could improve the objective, an otherwise incomplete operational optimization cannot be reported as an exact optimum.

Exactness may still be established if a sound independent bound proves every unresolved candidate cannot improve the incumbent.

Implement correct status propagation.

Add dedicated regression tests where:

- A feasible action receives an internal solver limit.
- An unknown candidate could be optimal.
- An unknown candidate is provably dominated.
- Initial paid state is over budget.
- A terminal state has inconsistent support.
- A duplicate operation identity is proposed.

---

## 60. Historical conformance

After correcting the defects:

- Rerun all 30 analytical witnesses.
- Rerun the 120 held-out Track D problems if tractable.
- Recompute all 2,202 historical admission labels.
- Verify whether any historical operational values change.
- Preserve the original results.
- Explain all differences.

The reported benchmark states were constructed through controlled valid transitions, so the expectation is that the principal results remain unchanged.

Verify rather than assume.

---

# PART XIV — TASK E8: INFORMATION-CLOSURE CHARACTERIZATION

## 61. Fixed-obligation theorem

Reconstruct the existing exact affordability characterization.

Let:

- \(P\) denote already-paid identities.
- \(A\) denote proposed unpaid operations.
- \(M_\omega\) denote fixed mandatory identities in world \(\omega\).
- \(S\) denote compatible supported worlds.
- \(c_j\) denote additive nonnegative cost in coordinate \(j\).
- \(B_j\) denote the coordinate budget.

Define:

\[
\sigma_{\omega,j}
=
B_j-c_j(P\cup M_\omega).
\]

A batch preserves affordability exactly when:

\[
c_j(A\setminus M_\omega)
\leq
\sigma_{\omega,j}
\]

for every supported world and coordinate.

Equivalent form:

\[
c_j(P\cup A\cup M_\omega)\leq B_j.
\]

State the required assumptions.

The characterization is least restrictive for declared affordability among eligible batches under those assumptions.

It is not automatically the least restrictive safe operational controller under arbitrary failures, deadlines, alternative fulfillments, resource deadlock, or unmodeled information requirements.

---

## 62. Corollary: mandatory-only proposals

Prove the following scoped corollary.

If the initial state satisfies the fixed-obligation affordability invariant and every proposed operation is already contained in every compatible world's mandatory set, then the batch preserves affordability.

Independently validate the corollary against small exhaustive examples.

Verify that any apparent violation in raw records results from a different state, cost, or mandatory-operation convention.

---

## 63. Alternative fulfillment and information feasibility

The previous Track D investigation established that independent per-world affordability does not generally imply robust nonanticipative recovery.

Use the mandatory witness:

```text
Budget: 2

Worlds: A and B

Operations a, b, q each cost 1.

q reveals the world and requires a or b.

World A requires a and q.
World B requires b and q.
```

Each world independently has an affordable fulfillment route.

But no common initial decision guarantees both worlds can be completed.

The exact recovery solver must reject the initial state.

---

## 64. Formal information-closed witness

Investigate a sufficient recovery condition.

At an observable valid state, suppose there exists:

1. A common legal observation-acquisition continuation that can execute without knowing the hidden world.
2. Sufficient observations to distinguish the relevant supported worlds or fulfillment-equivalence classes.
3. Valid affordable fulfillment continuations for every resulting observable branch.
4. Appropriate dependency, artifact, resource, and progress conditions.
5. Budget accounting covering all paid work, the information-acquisition continuation, and branch-specific fulfillment.

Then concatenating the common information continuation with the appropriate observed branch continuation constructs a valid nonanticipative recovery policy.

This is a sufficient condition.

Do not claim it is necessary.

Adaptive multi-stage information acquisition can succeed without one common full-revelation prefix.

---

## 65. Verify the information-closure proposition

A collection of operations is not automatically an executable information continuation.

Verify:

- Legal execution order.
- Alternative prerequisites.
- Required guards.
- Applicability in all compatible worlds.
- Supported completion outcomes.
- Observation partitioning.
- Global and actor budgets.
- Progress and termination.

If the proposed condition assumes all probes are unguarded, state that restriction.

If the condition is generalized to observation-equivalent world groups, ensure the same branch continuation works for every world remaining in that group.

Do not use hidden world identity to choose a fulfillment route before it becomes observable.

---

## 66. Track D empirical closure analysis

Analyze the 120 existing held-out Track D problems and relevant observable states.

For each designated state or post-proposal successor, classify:

```text
INFORMATION_CLOSED_WITNESS_FOUND
PROVEN_NO_WITNESS_IN_DEFINED_CLASS
UNKNOWN
NOT_APPLICABLE
```

A bounded search failing to find a witness is not proof of nonexistence.

Locate the single false-safe independent per-world proposal.

Produce a minimal explanation of:

- Its starting state.
- Candidate proposal.
- Supported worlds.
- Individually affordable routes.
- Required information.
- Incompatible commitments.
- Why no valid robust recovery exists.

Check whether it lacks an information-closed witness.

If the proposed condition does not explain the observed rarity of false-safe admission, withdraw that explanatory claim.

Do not manufacture supporting cases.

Report actual denominators and scope.

---

# PART XV — TASK E9: SOURCE PROVENANCE AND REPRODUCIBILITY REPAIR

## 67. Known provenance issue

Three historical Track A source fingerprints reportedly differ from the final delivered source because of post-run lint corrections:

```text
openvlharness/parsec_vl/research/admission.py
openvlharness/parsec_vl/research/headroom.py
openvlharness/parsec_vl/research/headroom_study.py
```

The coding agent must preserve the distinction between:

```text
ORIGINAL EXECUTION SOURCE
HISTORICAL DELIVERY SOURCE
FINAL CORRECTED SOURCE
```

Do not rewrite historical fingerprints.

---

## 68. Recover original execution identities

Inspect:

- Historical source archives.
- Frozen run manifests.
- Source fingerprints.
- Development logs.
- Archived verification logs.
- Original preregistration.
- Original checkpoint identities.

Recover the exact original execution source where available.

If some original source bytes cannot be recovered:

- Preserve their recorded hashes.
- State that the original bytes are unavailable.
- Record the nearest recoverable version.
- Reproduce affected calculations under the corrected source.
- Keep the reproduction separate.

Do not fabricate a source archive matching a historical identity.

---

## 69. Complete Track D evidence recovery

The previous independent audit did not receive the complete original Track D run directories.

Recover and package:

- Original preregistration.
- Development records.
- Held-out manifest.
- Original 120 held-out checkpoints.
- Stress results.
- Timing measurements.
- Source identities.
- Acceptance records.
- Verification transcripts.
- Figures and tables.

Verify artifact bytes against existing fingerprints where available.

Do not claim that rerunning the same source proves the original freeze chronology.

---

## 70. Independent numerical audit

Implement or update an independent numerical checker.

It must reconstruct principal results without importing the same report aggregation routines that produced them.

Verify:

- Upper-bound inclusion.
- Lower-bound ordering.
- Exact-reference coverage.
- Optimality certificate validity.
- Price-of-uncertainty intervals.
- Zero-price certificate counts.
- Admission classification.
- Invariant-stratified counts.
- Policy reachability.
- Portfolio selection identity.
- Serialized planning costs.
- Template-level aggregation.
- Information-closure labels.

The previous independent checker repeated the same upper-bound omission as the main aggregation.

Avoid this.

Add deliberately corrupted records to verify that the checker detects incorrect values and invalid reference classes.

---

# PART XVI — CORRECT PRODUCTION TIMING INTERPRETATION

## 71. Existing timing findings

The previous study reports:

```text
270 identical-policy timing pairs

Median absolute difference: 1.38 ms
95th percentile:            21.0 ms
Maximum:                    42.2 ms
```

The abstract model predicts equal operational timing objectives for the examined comparator pairs.

The selected rollout is approximately 16–17 ms slower than the protected base in local runtime fixtures.

Shared-host load averages were reportedly approximately 22–27.

No general physical speedup has been established.

---

## 72. Required correction

Do not interpret equal modeled objective values as proof that:

- Every action decision is identical.
- Every physical schedule is identical.
- The model perfectly predicts physical timing.
- There is no remaining exact optimization headroom.

Check:

- Initial dispatch equality.
- Complete dispatch sequence equality.
- Adopted operation identities.
- Physical charge equality.
- Logical completion.
- Actual resource contention.
- Evidence-ready time.
- Planning computation.
- Queue delay.
- Dispatch overhead.

Where actual decisions are identical, report that explicitly.

Where only the objective is equal, distinguish objective equivalence from policy equivalence.

Do not assign the entire observed slowdown to planning computation unless the evidence supports that attribution.

Report any unexplained residual.

---

## 73. Publication interpretation

The defensible result should be framed around:

- Logical and charge behavior under the declared model.
- Equal modeled operational objective for the evaluated comparator pairs.
- Additional measured runtime cost of stronger scheduling.
- Measurement variability and host load.
- Absence of demonstrated production acceleration.

Do not launch another broad runtime optimization campaign.

This task concerns correcting interpretation and completing the evidence.

---

# PART XVII — TASK E10: FRESH STRUCTURAL GENERALIZATION

## 74. Purpose

The existing empirical results are based on designed structural templates.

The user wants future evaluations to be more diverse and generalizable.

The most valuable immediate improvement is a newly frozen structural scheduling benchmark that separates graph size from other explanatory factors.

Do not simply generate more parameterizations of existing templates.

---

## 75. Proposed factorial design

Use the following initial design:

| Factor | Levels |
|---|---|
| Graph size | 6, 10, 16 operations |
| Ready-set width | Narrow, wide |
| Mandatory-set overlap | Low, high |
| Speculation | Available, unavailable control |

This yields:

```text
3 × 2 × 2 × 2 = 24 cells
```

Generate two genuinely distinct instances per cell:

```text
48 fresh scheduling instances
```

The proposed 48-instance target is a starting design, not a guarantee of statistical adequacy.

If a different design is more valid or computationally feasible, justify it before freezing.

---

## 76. Factor construction and validation

Do not merely assign labels such as `wide` or `low_overlap`.

Measure actual achieved properties.

Define:

- Ready-set width.
- Maximum and initial ready width.
- Mandatory-set overlap.
- Speculative candidate availability.
- Observation depth.
- Budget tightness.
- Renewable resource occupancy.
- Critical-path length.

Use controls that retain meaningful ordinary scheduling choices even when speculation is unavailable.

A no-speculation problem does not necessarily have zero scheduling headroom.

If certain factor combinations are structurally impossible or strongly coupled, document that and use a valid blocked or partial factorial design.

Do not silently claim independent factorial variation.

---

## 77. New structural diversity

Include genuinely different graph topologies:

- Independent branches.
- Shared prefixes.
- Fork–join structures.
- Multiple progressive observations.
- Resource-constrained alternatives.
- Narrow chains.
- Wide ready sets.
- High-overlap mandatory continuations.
- Low-overlap mandatory continuations.
- Ordinary scheduling negative controls.

Where possible, use balanced changes that isolate the intended explanatory factor.

Do not generate a benchmark designed solely to make rollout look favorable.

Include structures favoring cheap policies and cases where speculation is unnecessary.

---

## 78. Freeze the confirmatory protocol

Before generating or evaluating the fresh population, record:

- Research hypotheses.
- Generator implementation.
- Structural factor definitions.
- Template selection.
- Seeds.
- Policy portfolio identity.
- Reference class.
- Charge penalty.
- Planning deadlines.
- Exact solver limits.
- Statistical procedures.
- Exclusion rules.

Freeze the portfolio selector before inspecting fresh evaluation results.

Do not modify the method after seeing unfavorable results.

If a genuine bug is discovered, preserve the original run and explain whether a new confirmatory population is required.

---

## 79. Required policies

Evaluate all relevant matched policies on every fresh instance:

- Protected base.
- Historical lookahead.
- Protected fixed priority.
- Current selected anytime rollout.
- Development-selected portfolio.
- Generously bounded offline rollout.
- Best-known feasible policy.
- Matched exact reference where tractable.
- Valid lower bounds.
- Perfect-information reference or bounds where tractable.

Use several prespecified planning allowances if feasible, for example:

```text
2 ms
8 ms
32 ms
Generous offline
```

The same policy and allowance combinations should apply consistently.

Preserve coverage and record all incomplete solves.

---

## 80. Generalization questions

Investigate:

1. Does ready-set width explain headroom beyond operation count?
2. Does high mandatory overlap reduce the value of speculative optimization?
3. Does ordinary scheduling retain headroom without speculation?
4. Does the portfolio selector generalize to new structural templates?
5. Does planning expenditure erase gains in narrow or small graphs?
6. Does more generous planning recover useful improvement on wider graphs?
7. Does the price of uncertainty remain small in identifiable regimes?
8. Do the admission safety–permissiveness findings survive the new population?

This experiment should strengthen the paper's scientific generalization.

It is conditional on completing the mandatory closeout tasks.

If resources prevent completion, retain the frozen design and clearly report what was executed.

Do not allow this optional experiment to delay the numbers freeze.

---

# PART XVIII — TASK E11: TRACK D SUPPLEMENTARY ROUTE-AWARE COMPARISON

## 81. Purpose

The previous Track D regret comparison primarily uses operation-level greedy policies.

A stronger route-aware baseline is needed before drawing conclusions about the difficulty of alternative fulfillment.

This task belongs in supporting evidence.

Do not make a full parallel alternative-fulfillment production extension part of this closeout.

---

## 82. Strong route-aware baseline

Investigate the relevant flexible-project scheduling method in:

Yu, Wang and Chen, Efficient Rollout Algorithms for Resource-Constrained Project Scheduling with a Flexible Project Structure and Uncertain Activity Durations.

```text
https://www.mdpi.com/2227-7390/13/9/1395
```

Verify its actual formulation and selection/sequencing mechanisms.

Adapt a competent complete-route policy to the existing sequential recovery contract.

It should account for:

- Remaining route costs.
- Remaining route duration.
- Dependency closure.
- Already-completed reusable work.
- Supported fulfillment applicability.
- Multiple requirements.
- Necessary information acquisition.
- Remaining global and actor budget.

Place the proposed route decision under the exact viability filter.

Do not use a hidden-world-specific cheapest route before the world becomes observable.

Document which aspects are literature-derived and which are adaptations.

---

## 83. Required comparison

Compare:

- Cheapest-operation greedy.
- Fastest-operation greedy.
- Combined operation-level greedy.
- Complete-route cheapest.
- Complete-route fastest.
- A combined route-aware selection/sequencing policy.
- One-step rollout.
- Two-step rollout.
- Exact operational optimum.

Report:

- Objective.
- Exact relative regret.
- Computation.
- Robust completion.
- Route selection behavior.
- Scaling by operation count, route count, and support size.

If route-aware policies recover most of the previously reported regret, emphasize that result.

It would indicate that the earlier improvement was largely against weak myopic baselines.

Do not introduce artificial complexity merely to maintain a larger rollout advantage.

---

## 84. Exact operational solver scaling

Distinguish:

- Feasibility-query time.
- Full viability solve time.
- Exact operational optimization time.
- Certificate verification time.
- Initialization and maintenance time.

The previous certificate microbenchmark excludes some maintenance costs.

Report complete sequence-level computation where relevant.

Determine whether exact operational optimization becomes expensive at the evaluated sizes.

Do not use the problem's general combinatorial complexity as a substitute for measured difficulty.

This is a supplementary investigation and must not delay the main publication closeout.

---

# PART XIX — EXISTING REAL-TRACE OPPORTUNITY AUDIT

## 85. Purpose

The downstream expansion contains 182 real investigations, but no naturally declared parallel action plans.

Before any future joint scheduling methodology, quantify the scheduling opportunities that were actually exposed.

This should be an offline analysis of existing traces.

Do not require new model inference for the initial audit.

---

## 86. Three opportunity categories

### Exposed opportunity

Operations already authorized and pending at the same observable time.

Examples:

- Independent ready operations from different workers.
- Simultaneously available tool requests.
- Authorized work waiting for a shared service.
- Multiple authorized operations competing for the same budget.

This is the most defensible directly measurable opportunity.

### Retrospective opportunity

Operations from a completed trace that might have been reordered under reconstructed data-flow dependencies.

This is an optimistic diagnostic.

Data-flow independence does not prove semantic independence.

### Counterfactual opportunity

Operations or alternative routes that were never executed or authorized.

These are not directly identifiable from existing traces.

Do not estimate them as if they were observed facts.

Keep all three categories separate.

---

## 87. Required existing-trace analysis

For `bm654`, `bm654w2`, and `icaps27m`, as available, record:

- Number of investigations.
- Number of unique official examples.
- Number of model decisions.
- Eligible planning decisions.
- Tool-bearing decisions.
- Tool-free investigations.
- Physical tool calls.
- Logical tool calls.
- Multi-step trajectories.
- Worker count.
- Observed cross-worker overlap.
- Simultaneously pending authorized requests.
- Shared resource contention.
- Shared budget contention.
- Plan proposals.
- Valid plans.
- Invalid plans.
- Advanced scheduler decisions actually exercised.

Report by task domain and benchmark.

Do not count parent/subset duplicate examples as independent generalization evidence.

If the trace format cannot reconstruct authorized pending intervals accurately, report the missing instrumentation.

Do not convert an unobservable quantity into zero.

---

## 88. Interpretation and future decision

If multiple investigations frequently have concurrent authorized requests that compete for shared resources or budgets, this may ground future multi-declaration scheduling research.

If such exposure is rare, future claims should remain restricted to host-declared workflows unless the action interface changes.

The absence of natural action plans does not invalidate a host-declared scheduling paper.

However, it limits deployment claims.

Do not modify benchmark prompts or request additional action plans during this offline audit.

---

# PART XX — OPTIONAL REAL VISUAL-TOOL VALIDATION

## 89. Existing authorized-plan study

The existing six-plan fixed visual-tool study has:

```text
Maximum physical dispatches: 72
Policies: legacy, protected, rollout
Retries: disabled
```

Its previous preflight made zero external service calls.

Expected manifest:

```text
docs/icaps2027/REAL_VISUAL_CONTINUATION.json
```

Existing runner:

```text
scripts/icaps_real_visual.py
```

Verify actual current commands and selection identities.

---

## 90. Actual execution requirements

Execute only if:

- The necessary tool-router authorization is explicitly established.
- The actual backend configuration is healthy.
- The GPU allocation is permitted.
- The physical dispatch cap can be enforced.
- The experiment cannot delay the publication-critical closeout.

A GPU allocation alone is not authorization to contact or restart an external or shared service.

Record:

- Plan identity.
- Policy.
- Actual OCR and grounding observations.
- Realized branch.
- Physical charges.
- Required evidence completion.
- Tool failure.
- Actual overlap.
- Answer/evidence readiness.
- Drain time.
- Planning and dispatch computation.

Do not describe this as natural real-agent evaluation.

It is fixed-plan real-tool validation.

---

## 91. Broader future real downstream comparison

If the existing trace audit establishes meaningful action exposure, prepare a resource-conscious fresh real evaluation.

Suggested starting population:

```text
24–40 new examples
8–12 benchmark identifiers
All four main task domains
```

Possible domains and examples:

| Domain | Suggested benchmark diversity |
|---|---|
| Grounded perception | FSC147, CountQA, FSCD-147, ODinW |
| Search and research | MMSearch, RealXBench, FVQA, BrowseComp-VL |
| General visual QA | RealWorldQA, SimpleVQA, FREAK, VStar |
| Spatial reasoning | MMSI-Bench, ERQA, EmbSpatialBench, SparBench tiny |

This is a selection pool, not a requirement to execute every listed benchmark.

Preserve official task questions and grouped evaluator semantics.

Choose samples using public task features and development-only evidence.

Include:

- Independent image evidence opportunities.
- Multiple images.
- Tool-intensive examples.
- Inherently sequential examples.
- Tool-free negative controls.
- Different answer formats.
- Different tool-resource profiles.

Do not begin a large comparative run merely to increase benchmark counts.

The current paper can be scientifically defensible without this additional real-agent experiment.

Defer it if the action-exposure gate is not satisfied.

---

# PART XXI — OPERATIONAL AUTHORIZATION AND SYSTEM SAFETY

## 92. GPU and service constraints

The latest authorized suite configuration is:

```text
Qwen: GPU 2
OCR, SAM3, depth: GPU 3
```

GPUs 0 and 1 must not be used while occupied by another user's workloads.

The existing long-lived router on port 18101 may be reused only under applicable authorization and after readiness verification.

Inspect current allocation before any launch.

Do not:

- Kill unrelated processes.
- Restart another user's services.
- Move workloads onto unapproved GPUs.
- Launch uncontrolled GPU sweeps.
- Assume a healthy router implies all backend capabilities are healthy.

---

## 93. Environment configuration

The previous coding agent reported that `.env` still contains:

```text
QWEN_GPUS=0,1
```

and that the environment-loading script may override shell settings.

Correct the nonsecret GPU configuration using a method that does not expose environment credentials.

Verify the effective service launch configuration without starting unauthorized services.

A malformed environment entry reportedly exposed part of a Hugging Face credential in local tool output.

Do not:

- Print the `.env` file.
- Source a malformed file in a way that emits credentials.
- Reproduce secret values in logs.
- Include `.env` in research archives.
- Rotate credentials without the account owner's authorization.

Report the required owner-side credential rotation separately.

---

## 94. Paid services and downloads

The previous suite authorization includes:

- A total Serper search cap of 1,500 calls.
- Approximately 7 GB of official benchmark dataset downloads.
- No reverse image search.
- No full SparBench or OmniSpatial download.

The 1,500-call allowance is not a newly available balance.

Determine prior usage from actual records.

Obtain approval before exceeding the remaining authorized amount.

The official dataset release was pinned to:

```text
112b13bb35ae8c792b4252395a569711573ff09c
```

Do not perform new large or gated downloads without approval.

Do not bypass expired TLS certificates.

Do not prepare all 124 inherited loaders as part of this closeout.

The existing 33 benchmark integrations are sufficient infrastructure for the present research.

---

## 95. Storage protection

The previous investigation experienced a full `/home` filesystem.

Check available space before:

- Generating archives.
- Running exact-search checkpoints.
- Installing dependencies.
- Copying dataset caches.
- Creating isolated reproduction environments.

Use authorized temporary or root-filesystem locations where appropriate.

Do not delete unrelated data to obtain storage.

Do not duplicate large datasets into every research archive.

---

# PART XXII — LITERATURE AND THEORETICAL POSITIONING

## 96. Focused literature verification

Do not begin another enormous broad literature survey.

Instead, verify the closest references required to support the final paper's actual claims.

Relevant areas:

- Conditional task graphs.
- Stochastic project scheduling.
- Strong contingent planning.
- Nonrenewable resource constraints.
- Safe-state resource admission.
- Stochastic programming and value of perfect information.
- Speculative tool execution.
- Budget-constrained agents.
- Flexible project structures.
- Rollout and policy improvement.

Potential starting papers:

```text
LLMCompiler:
https://arxiv.org/abs/2312.04511

INTENT:
https://arxiv.org/abs/2602.11541

Speculative Actions:
https://arxiv.org/abs/2510.04371

PASTE:
https://arxiv.org/abs/2603.18897

Agent JIT:
https://arxiv.org/abs/2605.21470

TomasuLLM:
https://arxiv.org/abs/2609.38201

Yu, Wang and Chen:
https://www.mdpi.com/2227-7390/13/9/1395

Vayanos, Georghiou and Yu:
https://doi.org/10.1287/mnsc.2021.00160
```

Verify actual bibliographic identities, versions, problem formulations, and relevant assumptions.

Do not cite a paper as fully reviewed if only its abstract or introduction was available.

---

## 97. Literature claim matrix

For each principal paper, record:

- Exact supported citation.
- Access status.
- Problem formulation.
- Relevant method.
- Information structure.
- Resource semantics.
- Budget guarantees.
- Speculation behavior.
- Relevance to the present study.
- Direct methodological overlap.
- Important differences.
- Claims that the reference supports.
- Claims it does not support.

The paper should explicitly acknowledge established concepts.

Do not claim that all aspects of the PARSEC-VL formulation are absent from prior literature.

The proposed contribution is a particular rigorously investigated formulation and empirical characterization, not necessarily a new general planning framework.

---

## 98. Anytime incumbent retention

The previous research retained fully evaluated improving candidates when a planning deadline occurred.

Verify its scoped property.

If:

- The base policy is a feasible fallback.
- Candidate continuation values are evaluated exactly under the same model.
- Only fully evaluated improving candidates replace the incumbent.
- Subsequent policy behavior is consistent with the improvement argument.

Then retained operational choices need not be worse than the matched base under the relevant policy-improvement conditions.

Do not claim this for:

- Arbitrary sampled score estimates.
- Incorrect continuation models.
- Changed runtime states.
- Uncharged planning time.
- End-to-end physical latency.

This is established anytime and policy-improvement reasoning, not a novel theorem.

---

# PART XXIII — REQUIRED PUBLICATION EVIDENCE

## 99. Principal paper narrative

The recommended provisional title is:

**Admission Before Optimization: Certified Headroom in Budget-Constrained Speculative Scheduling**

The central thesis should remain conditional on the completed evidence:

Future affordability protection is an important prerequisite for irreversible speculative scheduling. Once affordability is preserved, the benefit of stronger scheduling varies substantially with graph structure, problem size, information, and computational allowance.

Do not force a conclusion that admission is universally more important than scheduling optimization.

Report which regimes support the thesis.

---

## 100. Contribution evidence map

Prepare evidence supporting three principal contributions.

### Contribution C1 — Formal model

Precisely define:

- Conditional tool graphs.
- Observation semantics.
- Nonanticipativity.
- Renewable capacities.
- Irreversible budget coordinates.
- Reusable operation identities.
- Operational objective.

Clearly state the host-declared scope.

### Contribution C2 — Admission characterization

Include:

- Exact fixed-obligation affordability lemma.
- Mandatory-only corollary.
- Sufficient information-closure proposition.
- Nonanticipativity counterexample.
- Fair admission safety–permissiveness frontier.
- Trajectory-level outcomes.

### Contribution C3 — Certified empirical headroom

Include:

- Exact-reference coverage.
- Valid lower and feasible upper bounds.
- Small versus larger graph comparisons.
- Best cheap-policy portfolio.
- Online versus offline headroom recovered.
- Price-of-uncertainty results.
- Model-error findings.
- Computation and production limitations.
- Fresh structural generalization, if completed.

No new algorithmic superiority claim should appear without new valid evidence.

---

## 101. Required primary figures

Generate publication-quality figures directly from verified raw or corrected derived records.

### Figure 1 — Budget starvation witness

A small explanatory conditional graph showing:

- Two supported worlds.
- Irreversible speculative cost.
- Immediate-cap admission failure.
- Scenario-wise affordability protection.

### Figure 2 — Fair safety–permissiveness frontier

Include:

- Hard cap.
- Expected projected cost.
- Risk-adjusted sweep.
- Summed obligations.
- Exact scenario-wise protection.

The primary figure should use the most scientifically defensible matched classification.

Provide alternative invariant-stratified and trajectory-faithful versions in the supplement.

### Figure 3 — Certified headroom by population

Show:

- Base gap.
- Best cheap-policy improvement.
- Selected bounded rollout.
- Development-selected portfolio.
- Best-known offline policy.
- Remaining certified interval.

### Figure 4 — Price of uncertainty

Show:

- Exact policy gap.
- Exact or bounded information gap.
- Zero-price certificates.
- Unresolved intervals.

Distinguish exact values from upper bounds.

### Figure 5 — Generalization and structural factors

If the fresh experiment is completed, show the effects of size, ready width, mandatory overlap, and speculation.

Only the most important figures need appear in the four-page main paper.

---

## 102. Required publication tables

Produce:

1. Benchmark and template characteristics.
2. Exact-reference coverage by size.
3. Base and rollout certification counts.
4. Larger-instance certificate validity.
5. Price-of-uncertainty coverage and distributions.
6. Admission confusion counts.
7. Invariant-conditioned admission comparison.
8. Trajectory-faithful admission comparison.
9. Strong policy portfolio comparison.
10. Headroom recovered by policy and population.
11. Planning computation and serialized objectives.
12. Template-level results.
13. Matched model-error results.
14. Production timing limitations.
15. Fresh factorial results, if completed.
16. Track D supplementary results.
17. Literature comparison.
18. Verification and reproducibility.

Generate machine-readable CSV or JSON and publication-ready LaTeX table fragments where appropriate.

Do not manually enter empirical numbers into the tables.

Use the same verified data source for text, tables, and figures.

---

## 103. Figure quality

Use:

- Readable typography.
- Consistent policy naming.
- Clearly labeled axes.
- Appropriate units.
- Colorblind-friendly distinctions.
- Vector PDF or SVG output.
- PNG previews.
- Explicit denominators.
- Uncertainty or bound intervals where appropriate.

Do not:

- Truncate axes misleadingly.
- Hide negative effects.
- Confuse weighted objective with physical latency.
- Present solver limits as completed exact values.
- Use percentages without explaining denominators.

---

# PART XXIV — PUBLICATION CLAIM MANIFEST

## 104. Create a strict claim manifest

Produce:

```text
CLAIMS.json
```

For every principal claim include:

```json
{
  "claim_id": "...",
  "claim_text": "...",
  "status": "...",
  "evidence_category": "...",
  "population": "...",
  "policy_class": "...",
  "objective": "...",
  "baseline": "...",
  "effect_size": {},
  "uncertainty_or_bound": {},
  "coverage": {},
  "source_identity": "...",
  "manifest_identity": "...",
  "raw_evidence": [],
  "verification": [],
  "assumptions": [],
  "limitations": []
}
```

Use statuses:

```text
ESTABLISHED_WITHIN_DECLARED_SCOPE
SUPPORTED_EMPIRICAL_RESULT
EXPLORATORY
NEGATIVE_RESULT
UNSUPPORTED
PENDING
```

Evidence categories:

```text
ANALYTICAL
SYNTHETIC_EXACT
SYNTHETIC_BOUNDED
SYNTHETIC_SAMPLED
LOCAL_FIXTURE
REAL_TOOL
REAL_AGENT
HISTORICAL
```

Reject claims with missing evidence, incompatible classes, or incorrect units.

---

## 105. Mandatory claim checks

The verifier must detect:

- A zero-price-of-uncertainty claim using only an invalid nonanticipative lower bound.
- A sampled policy value described as an exact certificate.
- A failed preregistered hypothesis described as supported.
- A conservative rejection rate without its relevant denominator.
- An invariant-conditioned state described as necessarily policy-reachable.
- A natural real-agent speedup claimed from fixed-plan execution.
- A generalization claim based only on benchmark integration.
- A physical latency claim using weighted objective values.
- An exact-reference claim after unresolved solver limits.
- A novelty claim contradicted by documented prior-art equivalence.

The publication should be auditable at the level of individual claims.

---

# PART XXV — REPRODUCTION COMMANDS AND DELIVERY

## 106. Common command interface

Extend the existing research CLI where appropriate.

Suggested launcher scripts:

```text
scripts/run_icaps_closeout.sh
scripts/verify_icaps_closeout.sh
scripts/reproduce_icaps_closeout.sh
scripts/package_icaps_closeout.py
scripts/render_icaps_closeout.py
scripts/icaps_closeout_demo.py
```

Names may follow existing repository conventions.

Provide supported execution tiers:

```text
smoke
pilot
mandatory
full
verify
```

The mandatory tier should complete the publication-critical experiments without depending on optional external services.

The full tier should additionally include authorized and prospectively enabled optional experiments.

Do not present suggested command syntax as implemented until actually tested.

---

## 107. Individually runnable research components

Provide commands for:

- Historical evidence verification.
- Upper-bound correction.
- Certificate validation.
- Perfect-information reference calculation.
- Price-of-uncertainty analysis.
- Admission state recovery.
- Invariant-conditioned evaluation.
- Trajectory-faithful evaluation.
- Portfolio development.
- Portfolio freeze.
- Portfolio evaluation.
- Template-level analysis.
- Track D validation.
- Information-closure analysis.
- Existing real-trace opportunity audit.
- Fresh structural benchmark.
- Route-aware supplementary study.
- Independent numerical audit.
- Figures and tables.
- Final report.
- Packaging.

Each component should write structured results and support compatible checkpoint resumption where needed.

---

## 108. Output organization

Suggested output structure:

```text
outputs/parsec_vl/icaps2027-closeout/<run_id>/
    environment.json
    source_identity.json
    analysis_protocol.json
    requirements_acceptance.json

    historical/
    corrected_headroom/
    certificates/
    perfect_information/
    admission/
    portfolio/
    templates/
    recovery_validation/
    information_closure/
    real_trace_audit/

    structural_generalization/
    supplementary_route_study/
    real_tools/

    raw/
    figures/
    tables/

    independent-audit.json
    CLAIMS.json
    NUMBERS_FREEZE.json
    REPORT.md
    REPRODUCIBILITY.md
    VERIFICATION.md

    delivery/
```

Retain clear distinctions between mandatory, optional, and unavailable experiments.

---

## 109. Checkpoint and identity verification

Every experimental stage must record:

- Run identity.
- Source identity.
- Effective configuration.
- Input manifest identity.
- Policy identity.
- Reference class.
- Seeds.
- Solver limits.
- Start and finish timestamps.
- Artifact hashes.
- Final status.

Resume only compatible checkpoints.

Reject mismatched source or configuration identities.

Do not overwrite old run fingerprints.

---

## 110. Deliver complete reproduction packages

Produce:

```text
source.zip
research-evidence.tar.gz
review-evidence.zip
SHA256SUMS
environment.json
```

Include:

- Corrected source.
- Tests.
- Original and corrected identities.
- Raw and derived research records.
- Frozen protocols.
- Development log.
- Acceptance ledger.
- Claim manifest.
- Mathematical validation.
- Literature method cards.
- Figures.
- Tables.
- Reproduction scripts.
- Final report.

Exclude:

- Secrets.
- `.env` files.
- Private credentials.
- Unnecessary large model weights.
- Unauthorized dataset contents.
- Unrelated historical data.

---

## 111. Anonymous submission supplement

Prepare a separate anonymous research evidence bundle for the authors.

The official ICAPS supplementary material limit is currently 100 MB; recheck the official call.

Remove identifying information from the anonymous export, including:

- Account usernames.
- Absolute personal filesystem paths.
- Author names.
- Affiliation information.
- Private remote URLs.
- Credentials.
- Identifying acknowledgments.
- Personal metadata in figures or generated documents.

Preserve an unmodified internal archive separately.

Do not change scientific results when anonymizing.

Ensure that the anonymous package can reproduce its principal included evidence using relative paths.

Reviewers are not required to read supplementary material, so the main paper's key claims must be supportable without relying on hidden essential assumptions.

---

# PART XXVI — FULL VERIFICATION

## 112. Required tests

Add targeted behavioral tests covering:

### Bound portfolio

- Newly solved exact value inclusion.
- Correct lower and upper equality.
- Reference class mismatch.
- Objective mismatch.
- Unknown exact status.

### Certificates

- Valid exact bound match.
- Invalid sampled certificate.
- Wrong scenario weights.
- Nonanticipative versus clairvoyant mismatch.
- Invalid lower bound.
- Numerical tolerance.

### Price of uncertainty

- Exact zero.
- Strictly positive.
- Interval calculation.
- Invalid use of a nonanticipative lower bound.
- Required observation expenditure.
- Timing information.

### Admission

- Initial invariant validation.
- Mandatory-only corollary.
- Speculative-only proposals.
- Mandatory bypass.
- Conservative rejection outside its invariant.
- Invariant-satisfying but unreachable state.
- Policy-reachable reconstruction.

### Portfolio

- Development-only selection.
- Deterministic rule freeze.
- Observable features.
- Feature overhead.
- Invalid hidden-information features.
- Matched objective.

### Track D

- Invalid initial expenditure.
- Invalid support.
- Unknown identities.
- Duplicate dispatch.
- Solver-limit propagation.
- Information-closure witness.
- Nonanticipativity counterexample.

### Provenance

- Archived fingerprint preservation.
- Incompatible checkpoint rejection.
- Source difference reporting.
- Corrupted evidence rejection.
- Anonymous package verification.

Do not merely test that scripts return successful exit codes.

---

## 113. Full repository regression

Run the full retained repository regression suite.

The latest reported baseline is:

```text
1,134 tests
451 subtests
```

Report actual new totals.

Run applicable:

- Mathematical validation.
- Targeted research tests.
- Full Python tests.
- Lint.
- Shell syntax checks.
- Research CLI verification.
- Existing experiment compatibility checks.
- Figure and table regeneration.
- Packaging verification.
- Parent and worker process import checks.

Since this closeout should not substantially modify the Studio or downstream integration, reuse existing browser evidence where justified.

If relevant UI or benchmark code changes, rerun affected browser tests.

Do not waste GPU resources on an unrelated complete downstream suite rerun.

---

## 114. Isolated reproduction

Extract the final source and evidence into a new authorized directory.

Verify:

- Correct extracted source imports.
- Worker-process import identity.
- Local dependency compatibility.
- Smoke tier.
- Mathematical tests.
- Independent numerical audit.
- Regenerated tables.
- Regenerated figures.
- Advisor demonstration.
- Anonymous evidence verification.

Record actual transcripts.

A successful archive extraction alone does not count as isolated reproduction.

---

# PART XXVII — FINAL NUMBERS FREEZE AND ADVISOR PACKAGE

## 115. Publication schedule

The official ICAPS 2027 deadlines previously verified are:

```text
Abstract: December 7, 2026, 11:59 PM UTC−12
Paper:    December 14, 2026, 11:59 PM UTC−12
```

Verify the official call:

```text
https://icaps27.icaps-conference.org/calls/cfp/
```

Target internal research schedule:

### December 2

- Correct upper portfolio.
- Validate larger certificates.
- Establish price-of-uncertainty pipeline.
- Correct Track D input validation.
- Begin provenance recovery.

### December 3

- Correct admission comparisons.
- Freeze and evaluate policy portfolio.
- Complete template statistics.
- Complete information-closure investigation.

### December 4

- Finish mandatory verification.
- Complete evidence reconciliation.
- Run fresh structural study only if mandatory work is complete.
- Complete supplementary route-aware analysis if feasible.
- Freeze publication numbers.

### December 5

- Generate final exhibits.
- Complete advisor evidence package.
- Conduct scientific go/no-go assessment.

The schedule is a target allocation, not authorization to skip correctness checks.

If a task cannot finish, identify the limitation immediately and protect the quality of completed claims.

---

## 116. Numbers freeze

Create:

```text
NUMBERS_FREEZE.json
```

Record:

- Frozen source identity.
- Frozen analysis identity.
- Raw evidence digests.
- Principal result tables.
- Figure identities.
- Verified claims.
- Remaining limitations.
- Optional experiments excluded from the main paper.
- Timestamp.
- Validation transcript.

After the freeze, do not introduce new policy mechanisms or modify primary statistical procedures.

If a genuine error is discovered:

1. Preserve the original freeze.
2. Document the defect.
3. Correct and rerun affected calculations.
4. Produce a new explicit revision.
5. Update every affected claim and exhibit.

Do not silently change frozen publication numbers.

---

## 117. Advisor evidence package

Create a concise internal evidence package answering:

- What exactly is the paper's research problem?
- Why does it matter to automated planning?
- What formal statements are established?
- Which statements are standard prior art?
- What new empirical findings are established?
- Which hypotheses failed?
- How much optimization headroom exists?
- How much of that headroom is recoverable?
- What is the price of uncertainty?
- Which admission comparisons are fair?
- What role does planning computation play?
- Does the method improve physical latency?
- What are the real-agent limitations?
- Why is the work scientifically meaningful despite no new algorithmic claim?

Include the strongest positive and strongest negative results.

The advisor must be able to evaluate significance without reading all previous development reports.

---

## 118. Paper organization support

Prepare research facts, mathematical statements, proof notes, figure captions as technical descriptions, numerical tables, and verified references for the human authors.

Suggested main-paper structure:

1. Introduction and research problem.
2. Formal conditional scheduling model.
3. Affordability and information closure.
4. Experimental methodology.
5. Admission and certified headroom results.
6. Price of uncertainty and deliberation.
7. Related work and limitations.

The target short-paper format is four main pages plus references.

Verify current author-kit requirements.

The authors must retain responsibility for the manuscript and comply with current conference and publisher AI-use policies.

Do not submit anything on the authors' behalf.

Do not fabricate a human-written manuscript provenance.

---

## 119. Submission readiness checklist

Record the verified official requirements for:

- Main-track eligibility.
- Short-paper classification.
- Page limits.
- Author kit.
- Double-blind anonymity.
- Abstract registration.
- Reciprocal-reviewing nomination or exemption.
- Supplementary material size.
- Reproducibility disclosures.
- Hardware and software details.
- Dataset selection.
- Model configuration where relevant.
- Human-author responsibilities.

Do not assume a paper is acceptable merely because it meets formatting requirements.

Scientific significance remains the principal decision.

---

# PART XXVIII — LONGER-TERM RESEARCH ROADMAP

## 120. Preserve, but do not implement, the future methodology

The latest reviewer recommends investigating:

**Joint observation-adaptive allocation for concurrent contingent investigations with alternative fulfillment routes under shared irreversible budgets.**

This remains a potential longer-term research direction.

It is not a prerequisite for the current paper.

Do not implement a complete new multi-declaration scheduler during this closeout.

Instead, preserve a separate future research specification and its evidence requirements.

---

## 121. Corrected motivating example

Two investigations share a budget of six units.

### Investigation A

Observation:

```text
Cost: 1
Duration: 100 ms
```

It reveals one of two equiprobable worlds.

Low-cost continuation:

```text
Cost: 1
Duration: 100 ms
```

High-cost continuation:

```text
Cost: 4
Duration: 100 ms
```

### Investigation B

Fast route:

```text
Cost: 2
Duration: 200 ms
```

Slow route:

```text
Cost: 1
Duration: 1,000 ms
```

Static fast commitment is not robustly affordable.

Compare:

| Policy | Expected evidence-ready makespan | Expected cost |
|---|---:|---:|
| Static slow | 1,000 ms | 4.5 |
| Observe then choose | 700 ms | 5.0 |
| Hedge, then add fast when affordable | 650 ms | 5.5 |

For the hedged policy, the fast route must be able to run while the already-started slow route remains in flight.

State the resource-capacity assumption explicitly.

The evidence-ready and resource-drained makespans may differ.

At a charge penalty \(\lambda=250\):

```text
Static slow: 2,125 ms-eq
Observe then choose: 1,950 ms-eq
Hedge: 2,025 ms-eq
```

Under the stated assumptions:

- Hedging is preferable for sufficiently small charge penalties.
- Waiting for information is preferable for intermediate penalties.
- Static slow execution is preferable for sufficiently large penalties.

Verify the breakpoints analytically.

This example is captured by generic contingent planning and one-step rollout with a suitable base continuation.

Do not present it as proof of a novel algorithm.

---

## 122. Strongest generic defeater

Before future methodology development, name the strongest applicable existing comparator.

Potential defeaters include:

- Exact nonanticipative AND–OR search.
- Generic route-aware rollout.
- Stochastic flexible-project scheduling.
- Dynamic stochastic multi-project scheduling.
- Optimized static budget allocation.
- Observation-adaptive decomposed allocation.
- K-adaptability.
- Standard price-based resource coordination.

If generic methods recover nearly all available improvement, do not proceed with a large specialization campaign without a new mathematical reason.

---

## 123. Future structural research question

For disjoint operations, fixed obligations, additive costs, and Cartesian-product compatible supports:

\[
\max_{\omega}
\sum_k r_k(\omega_k)
=
\sum_k\max_{\omega_k}r_k(\omega_k).
\]

This is a standard separability result.

Correlated compatible supports can make joint worst-case remaining cost smaller than summed local worst cases, although strict improvement is not guaranteed in every correlated instance.

Alternative fulfillment can introduce additional allocation coupling even when world supports are independent.

Renewable capacities and shared artifacts can also couple scheduling decisions.

Do not generalize the simple fixed-obligation decomposition to those broader settings without proof.

The future research opportunity is to identify useful structure supporting efficient joint, nonanticipative, observation-adaptive scheduling.

This remains unestablished.

---

## 124. Future implementation gates

Preserve the following roadmap.

### Gate 0 — Real grounding

Use the existing trace audit to establish whether concurrent authorized requests compete for shared services or budgets.

If not, restrict future research to host-declared workflows.

### Gate 1 — Analytical witnesses

Evaluate:

- Static versus observation-adaptive allocation.
- Hedging.
- Correlated supported outcomes.
- Shared artifacts.
- Alternative fulfillment.

Compare exact search and generic rollout.

### Gate 2 — Small exact parallel reference

Introduce two declarations and a limited number of operations.

Compare:

- Optimized static budget split.
- Adaptive reallocation after observations.
- Route-aware list scheduling.
- Exact viability.
- Generic one-step rollout.
- Exact joint operational planning.

### Gate 3 — Larger-scale opportunity

Investigate approximately 12–40 operations and 2–4 declarations using diverse independent and correlated supports.

Determine whether meaningful improvement remains over strong decomposed and route-aware policies.

A provisional research threshold is approximately 3% operational headroom over strong cheap comparators, with absolute effects also reported.

This is not a conference requirement.

### Gate 4 — Differentiated method

Only after meaningful opportunity and computational difficulty are established should the project investigate a specialized joint scheduling algorithm.

Do not preselect an algorithm solely because it sounds novel.

### Gate 5 — Broader real evaluation

If the intended pathway is exercised, use newly selected examples across several downstream task domains.

Separate natural exposure, structured plan exposure, fixed-plan execution, and scheduler-only comparisons.

The current closeout should deliver this roadmap, not claim these future stages have been implemented.

---

# PART XXIX — FINAL RESEARCH REPORT

## 125. Required final report

Produce:

```text
docs/ICAPS2027_FINAL_CLOSEOUT_REPORT.md
```

The report must contain:

### A. Executive verdict

Overall research status and supported publication contribution.

### B. Previous research context

The relevant PARSEC-VL methodology and negative algorithmic findings.

### C. Known defects and corrections

Every identified mathematical, numerical, or implementation defect and its correction.

### D. Exact-reference validity

Reference classes, coverage, ordering, and validation.

### E. Certified larger-graph results

Exact and near-optimal certificates with independently established conditions.

### F. Price of uncertainty

Matched perfect-information references, decomposition, intervals, and zero-price findings.

### G. Fair admission comparison

Common-state, invariant-conditioned, policy-reachable, and trajectory-faithful results.

### H. Strong policy portfolio

Development selection, frozen rule, evaluation, computation, and hindsight ceiling.

### I. Structural and template analysis

Generalization limits, size effects, ready width, and overlap.

### J. Information closure

Formal statement, assumptions, counterexamples, and empirical characterization.

### K. Track D corrections

State validation, unknown propagation, and historical conformance.

### L. Fresh structural study

If completed, report all outcomes, including negative results.

### M. Production interpretation

Timing, logical behavior, actual overhead, and limitations.

### N. Real downstream scope

Existing 33 benchmark identifiers, natural plan exposure, and trace opportunity results.

### O. Literature positioning

Established concepts and the actual contribution.

### P. Research significance

Why the final findings matter to planning and scheduling.

### Q. Publication limitations

Remaining uncertainties and claims that must not be made.

### R. Reproducibility

Commands, identities, archives, and verification.

### S. Future methodology

The gated joint scheduling roadmap.

### T. Final ICAPS recommendation

Scientific suitability, scope, and remaining author decisions.

---

## 126. Final mandatory questions

Answer every question explicitly.

1. Were all previously identified numerical defects corrected?
2. Did the correction change any primary certification counts?
3. How many primary problems have valid exact nonanticipative solutions?
4. How many also have exact matched perfect-information references?
5. How many larger instances are exactly certified?
6. How many are near-optimally certified?
7. How many have proven zero price of uncertainty?
8. How many have only bounded price of uncertainty?
9. Under which mathematical conditions are those certificates valid?
10. How much headroom remains for inexpensive policies?
11. How much improvement does bounded rollout recover?
12. How much improvement does generous offline scheduling recover?
13. Does the simple policy portfolio improve the strongest relevant baseline?
14. Does its benefit survive computation cost?
15. Do corrected admission comparisons preserve the previous safety–permissiveness conclusion?
16. Why were mandatory-only proposals rejected by conservative classifiers?
17. Does the information-closure proposition explain the observed per-world recovery failures?
18. Are all Track D invalid-state and unknown-status defects corrected?
19. Do structural results generalize to fresh templates?
20. Is additional planning worthwhile on small or narrow graphs?
21. Where does stronger scheduling remain useful?
22. What real execution pathways were actually exercised?
23. Does the project establish a physical speedup?
24. Which earlier novelty hypotheses were rejected?
25. What is the strongest final scientific contribution?
26. What should the authors claim?
27. What should the authors explicitly avoid claiming?
28. Which future methodology is worth investigating after submission?
29. Are all mandatory publication-critical experiments complete?
30. Is the evidence sufficient to recommend an ICAPS short-paper submission?

Do not use generic promotional answers.

Ground each answer in actual evidence.

---

# PART XXX — FINAL ACCEPTANCE REQUIREMENTS

## 127. Mandatory completion gate

The publication-critical closeout is complete only when:

- The upper-bound aggregation defect is corrected.
- Every affected classification is regenerated.
- Larger certificate validity is independently established.
- Price-of-uncertainty bounds are mathematically valid.
- Exact and bounded information values are distinguished.
- Admission comparisons are corrected.
- A strong development-selected portfolio is evaluated.
- Template-level analyses are complete.
- Track D state validation is corrected.
- Unknown solver statuses propagate correctly.
- Information-closure assumptions are explicit.
- Historical provenance is preserved.
- Principal numerical results are independently verified.
- Final figures and tables are generated.
- Claim manifest passes substantive checks.
- Reproduction commands are verified.
- Final reports and evidence packages are delivered.

The failure of a scientific hypothesis does not prevent completion if the experiment is valid and fully documented.

An unresolved correctness defect affecting a primary claim does prevent that claim from being considered publication-ready.

---

## 128. Publication significance gate

Before recommending submission, determine whether the evidence establishes a complete and meaningful scientific contribution beyond applying established methods to additional instances.

Consider:

- Is the formulation sufficiently precise and motivated?
- Does the admission study reveal an important tradeoff?
- Are the reference comparisons mathematically valid?
- Is size-dependent headroom informative and sufficiently supported?
- Is the price-of-uncertainty finding valid and useful?
- Does the portfolio comparison strengthen the interpretation?
- Are structural limitations acknowledged?
- Are the practical runtime limitations stated?
- Is prior-art overlap honestly represented?

Do not guarantee acceptance.

Recommend short paper, workshop, or further research based on the actual evidence.

---

## 129. Independent final self-review

Before finalizing, review your own work as a skeptical ICAPS reviewer.

For every headline claim ask:

```text
What precisely is being claimed?
What evidence supports it?
Is the policy class matched?
Is the objective matched?
Is the lower bound valid for that claim?
Is the upper value attainable?
Was future information leaked?
Was the comparator implemented fairly?
Are the denominators correct?
Are the structural populations sufficiently diverse?
Were the experiments selected prospectively?
Are negative outcomes retained?
Can the claim be reproduced independently?
Is the claimed novelty actually established?
```

Correct every genuine issue that can be addressed.

If a claim cannot be defended, narrow or remove it.

Do not add new experiments merely to hide an unfavorable finding.

---

# PART XXXI — REQUIRED FINAL RESPONSE

## 130. Final response format

Return the following template with actual results.

```text
OVERALL ICAPS CLOSEOUT OUTCOME:
    COMPLETED / NOT COMPLETED

PUBLICATION-CRITICAL REQUIREMENTS:
    Total:
    Passed:
    Failed:
    Blocked:

OPTIONAL EXPERIMENTS:
    Completed:
    Deferred:
    Not authorized:

E1 — UPPER-BOUND CORRECTION:
    ...

E2 — LARGER-GRAPH CERTIFICATES:
    ...

E3 — PRICE OF UNCERTAINTY:
    Joint exact coverage:
    Proven zero:
    Near-zero upper bound:
    Positive lower bound:
    Unresolved:
    ...

E4 — FAIR ADMISSION COMPARISON:
    Common-state result:
    Invariant-conditioned result:
    Policy-reachable result:
    Trajectory-faithful result:
    Mandatory-only rejection explanation:

E5 — POLICY PORTFOLIO:
    Selected rule:
    Development population:
    Primary evaluation:
    Larger evaluation:
    Serialized computation:
    Strongest comparator:
    Hindsight ceiling:

E6 — TEMPLATE STATISTICS:
    ...

E7 — TRACK D VALIDATION:
    ...

E8 — INFORMATION CLOSURE:
    ...

E9 — PROVENANCE:
    ...

E10 — FRESH STRUCTURAL GENERALIZATION:
    ...

E11 — ROUTE-AWARE SUPPLEMENT:
    ...

E12 — PUBLICATION EXHIBITS:
    ...

E13 — REAL VISUAL-TOOL EXECUTION:
    ...

EXISTING REAL-TRACE OPPORTUNITY:
    ...

STRONGEST NEW SCIENTIFIC FINDING:
    ...

FORMAL GUARANTEES:
    ...

FAILED SCIENTIFIC HYPOTHESES:
    ...

NEGATIVE RESULTS:
    ...

SUPPORTED NOVEL CONTRIBUTION:
    ...

UNSUPPORTED NOVELTY CLAIMS:
    ...

VERIFICATION:
    ...

NUMBERS FREEZE:
    ...

SOURCE AND EVIDENCE DELIVERY:
    ...

ICAPS SHORT-PAPER RECOMMENDATION:
    ...

ICAPS LONG-METHODOLOGY RECOMMENDATION:
    ...

REMAINING LIMITATIONS:
    ...

FUTURE RESEARCH ROADMAP:
    ...
```

---

## 131. Required accompanying details

Provide:

- Exact implementation changes.
- Mathematical corrections.
- Principal numerical results.
- Before-and-after differences.
- Independent audit findings.
- Failed development attempts.
- Regression tests.
- Experiment coverage.
- Solver limits.
- Strong baseline comparisons.
- Publication figures.
- Publication tables.
- Claim manifest.
- Final report.
- Exact reproduction commands.
- Source archive.
- Research evidence archive.
- Anonymous submission supplement.
- Checksums.
- Final limitations.

Do not return only a short changed-file summary.

---

# FINAL EXECUTION INSTRUCTION

You are continuing a mature planning and scheduling research project.

The previous research established useful affordability and certified optimization-headroom findings, while several proposed algorithmic novelty claims were rejected by strong generic comparisons.

The immediate objective is to convert the strongest established results into a complete, rigorously verified scientific contribution.

Your most important tasks are:

1. Correct the feasible upper-bound portfolio.
2. Independently validate larger-graph optimality certificates.
3. Establish a mathematically valid price-of-uncertainty investigation.
4. Correct the conservative admission comparison.
5. Introduce a strong development-selected inexpensive scheduling portfolio.
6. Establish appropriate template-level analysis.
7. Correct Track D validation and solver-limit handling.
8. Validate the sufficient information-closure proposition.
9. Complete provenance and independent numerical verification.
10. Generate a fresh structural generalization study if the mandatory work is complete.
11. Deliver publication-ready evidence and reproducibility artifacts.

Investigate failures seriously.

If the implementation is wrong, fix it.

If a test fails, diagnose it and add a regression test.

If a certificate is invalid, correct the reference or withdraw the claim.

If a comparison is unfair, redesign it using matched semantics.

If an analytical hypothesis is rejected, preserve the result.

If a proposed contribution is already established prior art, acknowledge it and focus on the new scientific insight.

Continue through the required trial-and-error investigation until the mandatory implementation and experimental objectives have been genuinely addressed.

Do not stop at a superficial implementation, smoke test, favorable summary, or passing artifact checklist.

However, do not continue indefinitely seeking positive results.

Do not fabricate novelty or guarantee conference acceptance.

The immediate paper should be strengthened through mathematical validity, careful comparative evaluation, meaningful empirical insight, structural generalization, and independently verifiable evidence.

Preserve the original PARSEC-VL methodology.

Preserve all prior evidence.

Respect the resource and authorization constraints.

Complete the scientific investigation before the publication freeze.

Keep the larger joint alternative-fulfillment scheduling methodology separate until the current publication cycle is protected.

**The final objective is not more code. It is a complete, defensible research contribution that a skeptical ICAPS reviewer can understand, verify, and evaluate on its scientific merits.**