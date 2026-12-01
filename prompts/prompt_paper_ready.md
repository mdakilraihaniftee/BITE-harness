# PARSEC-VL — Final Research Completion, Obligation-Aware Bounded Rollout, Confirmatory Evaluation, and ICAPS 2027 Publication-Readiness Specification

## Project

**PARSEC-VL — Parallel Adaptive Reasoning with Speculative Execution and Constrained Tool Budgets**

## Final research direction

**Obligation-Aware Bounded Rollout for Speculative Scheduling under Irreversible Budgets**

## Provisional paper title

**Obligation-Aware Bounded Rollout for Speculative Scheduling under Irreversible Budgets**

## Target conference

International Conference on Automated Planning and Scheduling — ICAPS 2027.

## Repository

```text
/home/ai5377/BITE-harness
```

Expected research branch:

```text
icaps_27
```

Historical parallel computing branch:

```text
proj654
```

Verify the actual repository state before proceeding.

---

# PART I — YOUR ROLE AND FINAL MISSION

## 1. Your role

Act as a senior researcher and research software engineer specializing in:

- Automated planning and scheduling.
- Stochastic optimization.
- Resource-constrained project scheduling.
- Rollout algorithms.
- Branch-and-bound optimization.
- Speculative execution.
- Parallel computing.
- Experimental methodology.
- Statistical evaluation.
- Reproducible research.

You are continuing a mature research project.

Do not approach this assignment as a new software project.

Substantial implementations, theoretical analyses, exact solvers, experimental frameworks, production integrations, and historical results already exist.

Your responsibility is to complete the remaining scientific work, resolve the independent review findings, strengthen the methodological contribution, and deliver a publication-quality research implementation and evidence package.

---

## 2. Overall objective

The previous implementation established that structured shielded rollout can reduce planning computation while preserving conventional rollout decisions.

However, the independent review identified incomplete mandatory experiments, missing documentation, insufficient baseline comparisons, weak deadline behavior, incomplete statistical safeguards, and limitations in the claimed originality.

Your mission is to:

1. Close every outstanding mandatory requirement from the previous specification.
2. Independently verify the latest reviewer findings.
3. Establish the specific computational contribution of scenario-dependent mandatory-operation costs.
4. Strengthen the method against stronger generic and literature-derived competitors.
5. Develop a principled selective or anytime planning mechanism where evidence supports it.
6. Improve or characterize performance on larger workloads.
7. Complete a genuinely preregistered confirmatory evaluation.
8. Evaluate the selected methodology through the existing production runtime.
9. Complete all statistical, theoretical, literature, and reproducibility deliverables.
10. Deliver an almost paper-ready scientific evidence package for ICAPS 2027.

This is a completion phase.

Do not return another report that declares the core implementation successful while leaving mandatory offline experiments or documentation unfinished.

---

## 3. Definition of full completion

Full completion means that every mandatory offline requirement in this specification has:

- An implementation or completed research analysis.
- An executed verification procedure.
- Recorded results.
- A traceable artifact.
- An appropriate scientific interpretation.
- A corresponding entry in the final acceptance ledger.

A completed experiment may produce a negative result.

A completed theoretical investigation may establish that a proposed claim is false.

A completed literature investigation may establish that a proposed mechanism is already known.

These are legitimate completed scientific outcomes.

They are different from an unexecuted experiment or missing deliverable.

Do not confuse:

```text
IMPLEMENTED
EXECUTED
VERIFIED
SCIENTIFICALLY SUPPORTED
```

These are separate statuses.

For example, a policy can be implemented, executed, and verified while its claimed performance improvement remains unsupported.

---

## 4. Separate implementation completion from publication success

You must report three distinct outcomes.

### Outcome A — Offline research completion

Has every mandatory offline requirement been completed and verified?

### Outcome B — Scientific contribution

Did the research establish:

- A differentiated algorithmic contribution?
- A meaningful empirical characterization?
- Only an engineering optimization?
- An unsupported research hypothesis?

### Outcome C — Publication readiness

Does the completed evidence support a focused ICAPS short paper, a long methodology paper, a workshop paper, or further research?

Do not automatically declare the research scientifically successful merely because all implementation tasks pass.

Conversely, do not label a completed negative experiment incomplete simply because its result is unfavorable.

---

## 5. External-resource exception

Actual OCR, grounding, Zoom, GPU, or model-service execution requires an authorized service allocation.

The offline study must not depend on unauthorized external resources.

If authorization is unavailable, complete:

- Real-tool manifest validation.
- Router preflight.
- Call-cap enforcement tests.
- Execution scripts.
- Result-analysis scripts.
- Expected artifact definitions.
- Documentation.

Record actual real-tool execution separately as:

```text
NOT EXECUTED — EXTERNAL AUTHORIZATION REQUIRED
```

Do not classify it as an executed experiment.

The optional absence of external real-tool execution must not excuse incomplete offline research.

---

# PART II — UNDERSTAND THE EXISTING RESEARCH

## 6. Original PARSEC-VL methodology

PARSEC-VL is built on OpenVLHarness.

It supports visual reasoning using:

- Visual grounding.
- OCR.
- Zoom and image cropping.
- Depth estimation.
- Other existing visual tools.
- Multiple actors.
- Actor-specific memory.
- Shared computational resources.
- Global tool budgets.
- Per-actor budgets.

The original methodology introduced:

1. Dependency-aware parallel scheduling.
2. Critical-path prioritization.
3. Monte Carlo evaluation of execution strategies.
4. Selective speculative execution.
5. Isolated speculative evidence.
6. Valid adoption of reusable results.
7. Budget-aware scheduling.

These mechanisms must remain the architectural foundation.

Do not introduce a new foundation model, reinforcement-learning framework, general-purpose agent system, or replacement execution runtime.

---

## 7. Existing execution policies

The historical execution policies include:

| Mode | Purpose |
|---|---|
| OFF | Original harness execution |
| E0 | Sequential FIFO |
| E1 | Parallel FIFO |
| E2 | Critical-path scheduling |
| E3 | Evaluated action plans |
| E4 | Fixed-width speculation |
| E5 | Selective speculation and bounded replanning |

Historical E5 performance profiles include:

```text
baseline
optimized
further
```

The research branch additionally supports a host-declared finite conditional execution contract.

The new conditional executor is not equivalent to the historical model-facing E5 protocol.

Preserve historical behavior and all historical experiment identities.

New improvements must remain opt-in.

---

## 8. Important historical scientific findings

Earlier PARSEC-VL investigations established:

- Approximately 28.48× concurrency acceleration at 32 workers for independent waiting tasks.
- Approximately 1.30–1.31× fixed visual-tool DAG acceleration.
- Approximately 12–12.5× warm multicore Monte Carlo acceleration at 16 processes.
- Reduced overhead in historical E5.
- No established broad real-agent latency improvement.
- Weak natural adoption of the declared action-plan interface.

The first ICAPS investigation found that historical E5 already reached the exact operational objective on all 24 matched single-fallback cases.

It also established that inaccurate outcome priors can create substantially more regret than finite Monte Carlo sampling.

The subsequent contingent scheduling investigation established:

- Irreversible speculative charges can destroy future mandatory affordability.
- Scenario-wise admission protects declared obligations.
- Multiple progressive observations create adaptive scheduling opportunities.
- Strong protected fixed policies can remain competitive.
- Private dependency access changes the achievable scheduling decision space.

The latest methodology introduced matched exact references and structured shielded rollout.

Do not repeat the complete historical research program.

Use these findings as motivation and regression evidence.

---

# PART III — LATEST IMPLEMENTATION AND VERIFIED RESULTS

## 9. Latest delivery identity

The most recent completed implementation is associated with:

```text
outputs/parsec_vl/icaps2027-last-stand/
```

Important source files reportedly include:

```text
openvlharness/parsec_vl/conditional_rollout.py
openvlharness/parsec_vl/contingent.py
openvlharness/parsec_vl/contingent_decision.py
openvlharness/parsec_vl/research/matched_reference.py
openvlharness/parsec_vl/research/final_study.py
openvlharness/parsec_vl/research/final_cases.py
openvlharness/multi_agent/budget.py
openvlharness/multi_agent/obligations.py
```

Important scripts include:

```text
scripts/run_icaps_final.sh
scripts/verify_icaps_final.sh
scripts/icaps_final_demo.sh
scripts/conditional_batch_audit.py
scripts/icaps_final_e5.py
scripts/package_icaps_final.py
scripts/icaps_real_visual.py
```

Important documents include:

```text
docs/ICAPS2027_FINAL_RESEARCH_REPORT.md
docs/icaps2027/final/REPRODUCIBILITY.md
docs/icaps2027/final/SEMANTIC_CONFORMANCE.md
docs/icaps2027/final/NOVELTY_MATRIX.md
docs/icaps2027/final/AFFORDABILITY_AND_ROLLOUT.md
docs/icaps2027/final/CONFERENCE.md
```

Verify actual paths and interfaces.

---

## 10. Independently confirmed latest results

The independent reviewer recomputed the principal numbers from raw result files.

| Result | Confirmed evidence |
|---|---|
| Frozen cases | 96 |
| Structured vs conventional objective | Identical on all 96 |
| Conventional mean root decision time | 18.12 ms |
| Structured mean root decision time | 11.96 ms |
| Root computation reduction | Approximately 34% |
| Protected-base objective improvement | 88.75 ms |
| Protected-base wins/ties/losses | 35/61/0 |
| Exact reference solved | 61/96 |
| Mean instance-level gap on solved subset | 0.23% |
| Independent decision-equivalence audit | 776 states |
| Protected robust completion | 96/96 |
| Legacy-inspired robust completion | 81/96 |
| Production rollout completion | 36/36 |
| Production legacy-inspired completion | 33/36 |
| Full test log | 908 tests and 451 subtests |

The reviewer confirmed archive checksums, frozen source fingerprints, shared decision implementation, reference ordering, and targeted tests.

A separate independent audit also ran 49 targeted tests and reproduced the 776-state equivalence audit.

Do not claim that either independent reviewer reran the entire repository test suite.

---

## 11. Latest operational results

The reported weighted objective uses:

\[
J(\pi)=\mathbb E[T_\pi]+\lambda\mathbb E[C_\pi]
\]

with a primary abstract cost weight of 250 ms per charged unit.

| Policy | Robust cases | Mean objective |
|---|---:|---:|
| Serial | 96/96 | 7854.78 ms |
| Protected early-start | 96/96 | 5308.60 ms |
| Summed obligations | 96/96 | 5035.86 ms |
| Protected fixed priority | 96/96 | 5128.18 ms |
| Historical deferral | 96/96 | 5057.47 ms |
| Protected base | 96/96 | 4987.09 ms |
| Evaluated best fixed-list reference | 96/96 | 5049.08 ms |
| Conventional shielded rollout | 96/96 | 4898.33 ms |
| Structured rollout | 96/96 | 4898.33 ms |

The structured method's improvement over conventional rollout is computational.

It does not improve the operational objective over conventional rollout.

The improvement over the protected base comes from the stronger rollout policy, not uniquely from the structured computational optimizations.

---

## 12. Important unfavorable results

The final executive summary must not omit these findings.

### Deliberation overhead

When measured planning costs are charged serially in the model:

- Mean saving over the protected base: 75.38 ms.
- Median saving: −1.66 ms.
- Rollout loses in 65 of 96 instances.

A minority of difficult instances produces sufficiently large savings to outweigh overhead incurred in many easier cases.

### Ordinary scheduling contribution

The no-speculation negative-control family accounts for approximately 51.6% of the aggregate objective improvement against the protected base.

The mean family improvements were:

| Family | Mean objective saving |
|---|---:|
| Ordinary scheduling controls | 183.21 ms |
| Low reuse | 93.83 ms |
| Shared prefixes | 48.51 ms |
| Three observations | 29.46 ms |

The entire 88.75 ms improvement cannot be attributed to adaptive speculation.

### Production fixtures

| Policy | Completion | Mean evidence-ready time | Mean calls |
|---|---:|---:|---:|
| Legacy-inspired | 33/36 | 188.04 ms among successes | 3.50 |
| Protected base | 36/36 | 191.50 ms | 3.50 |
| Historical lookahead | 36/36 | 188.10 ms | 3.17 |
| Structured rollout | 36/36 | 196.65 ms | 3.17 |

The inexpensive historical lookahead is faster than rollout on the measured means and consumes the same number of calls.

The new method has no established production latency advantage.

### Larger workloads

On the latest 36 larger graphs:

- Rollout is robust on 36/36.
- Improvement over its base is approximately 109.58 ms.
- Improvement over protected fixed priority is only 4.19 ms.
- The paired uncertainty interval spans approximately −99 to +99 ms.
- The 12 ms planning deadline triggered 169 fallbacks.

These limitations must motivate the final research investigation.

---

# PART IV — INDEPENDENT AUDIT FINDINGS THAT CHANGE THE FINAL PLAN

## 13. Computational ablation finding

A subsequent independent experiment evaluated all 96 frozen roots, three repetitions, and four configurations, producing 1,152 planning executions.

The reported mean root decision times were:

| Configuration | Mean time |
|---|---:|
| Conventional generation, no bound | 13.5363 ms |
| Structured generation, no bound | 13.4570 ms |
| Conventional generation, with bound | 10.5952 ms |
| Structured generation, with bound | 10.5557 ms |

The complete method was approximately 22% faster in that independent environment.

However, nearly all the small-instance computation saving came from objective-bound pruning.

Incremental candidate generation alone did not establish a reliable timing advantage on those roots.

All selected decisions and selected scores matched across the 288 paired instance-repetitions.

Treat this as exploratory historical evidence.

Reproduce it using a permanent supported ablation interface.

---

## 14. Most important new research opportunity: mandatory-charge union bounds

An additional independent root-level experiment compared the following bounds.

| Bound configuration | World continuation evaluations |
|---|---:|
| No objective bound | 5258 |
| Paid charges only | 4958 |
| Mandatory charge union only | 4885 |
| Critical path + paid charges | 4008 |
| Critical path + mandatory charge union | 3149 |

All configurations selected the same root batches and selected continuation scores on all 96 roots.

The full obligation-aware bound reduced continuation evaluations by approximately:

- 40.1% relative to no objective bound.
- 21.4% relative to critical path plus paid charges.

This is the most specific potential methodological contribution currently identified.

It suggests that declared scenario-specific mandatory operations provide useful objective-bound information beyond ordinary scheduling-time bounds.

However:

- The experiment was post-hoc.
- It used already examined instances.
- Temporary diagnostic modifications were used.
- Individual bound timing benefits were not established.
- Originality relative to constrained stochastic optimization remains unresolved.

Your principal research task is to establish this result properly.

---

## 15. Wide candidate-generation opportunity

Historical high-width tight-budget profiles reported:

| Ready operations | Conventional generation | Structured generation |
|---:|---:|---:|
| 9 | 0.726 ms | 0.018 ms |
| 17 | 32.896 ms | 0.043 ms |
| 25 | 94.463 ms | 0.023 ms |
| 31 | 284.777 ms | 0.027 ms |

The most constrained width-31 profile had:

```text
Conventional subsets examined: 206,367
Structured partial proposals: 61
Feasible batches: 1
```

A loose width-31 profile produced 108,231 feasible batches.

This indicates three computational regimes:

1. Small problems where continuation bounds dominate savings.
2. Wide, tightly constrained problems where feasibility pruning is highly useful.
3. Wide, loosely constrained problems where the feasible action space remains expensive.

Characterize these regimes scientifically.

Do not claim that the underlying combinatorial problem has become polynomial.

Do not treat subset counts and partial search-node counts as identical units of work.

---

## 16. Fixed-list reference coverage

The latest best-fixed comparison is exhaustive on only 48 of 96 instances.

For the other 48, it evaluates a predefined six-list portfolio.

Independent subgroup analysis reported:

| Reference type | Cases | Mean rollout saving | Wins/ties/losses |
|---|---:|---:|---:|
| Exhaustive fixed class | 48 | 226.91 ms | 23/25/0 |
| Six-list portfolio | 48 | 74.58 ms | 25/20/3 |

Preserve this distinction.

Use explicit labels:

```text
EXHAUSTIVE_FIXED_REFERENCE
FIXED_LIST_PORTFOLIO
```

Do not describe a finite heuristic portfolio as the optimal fixed policy class.

---

# PART V — MANDATORY REVIEWER FINDINGS TO CLOSE

## 17. Create a requirements acceptance ledger before implementation

Create:

```text
docs/icaps2027/final/REQUIREMENTS_ACCEPTANCE.md
docs/icaps2027/final/requirements_acceptance.json
```

The ledger must cross-reference:

- Every outstanding requirement from the previous 146-section specification.
- Every new requirement in this specification.
- Every independent reviewer finding.
- Every promised final deliverable.

Each entry must contain:

```text
Requirement ID
Original specification section
Description
Mandatory or optional
Starting status
Implementation location
Experiment or verification command
Expected output
Actual output
Evidence path
Evidence checksum
Acceptance criterion
Final status
Explanation
```

Allowed final statuses:

```text
PASS
FAIL
NOT EXECUTED
BLOCKED
NOT APPLICABLE — JUSTIFIED
OPTIONAL — DEFERRED
```

A mandatory requirement cannot be marked PASS based solely on a report statement.

Require the relevant artifact and verification evidence.

Do not silently narrow or reinterpret an existing requirement to make it pass.

---

## 18. Mandatory outstanding items

The independent reviewer identified the following deficiencies.

Every row must be addressed.

| Previous section | Outstanding requirement |
|---|---|
| §65 | Complete structured development log |
| §83 | Genuine hashed preregistration |
| §81 | Planned benchmark sizes and justification |
| §80 | Designed factorial or fractional-factorial experiment |
| §78, §84 | Projected future-cost admission and stronger external adaptations |
| §95 | Full planning-cost and Monte Carlo study |
| §97 | Objective sensitivity with exact and fixed-reference reoptimization |
| §98 | Complete model-error robustness experiments |
| §96 | Reevaluate previous 36 mixed workloads |
| §62, §69 | Genuine selective planning effort |
| §118 | Comprehensive targeted correctness tests |
| §128 | Complete publication-ready tables |
| §129 | Fully specified quantitative claim manifest |
| §132 | Answers to all 15 contribution questions |
| §141 | Justified ratings across all 13 research dimensions |
| §139 | Complete environment artifact and isolated advisor demonstration |
| §75 | Missing relevant literature categories |
| §146 | Complete final response template |

The previous agent's implementation did not fully satisfy these requirements.

This phase must close them.

---

## 19. Optional work that may remain deferred

The prior reviewer correctly identified the following as optional or authorization-dependent:

- Private-dependent execution in the new production contingent executor.
- General alternative-obligation complexity proof.
- New external real-tool execution without authorization.

Do not expand these into mandatory architectural redesign tasks.

Record their scope and status explicitly.

---

# PART VI — FINAL RESEARCH OBJECTIVE AND HYPOTHESES

## 20. Final central research question

The final paper should investigate:

> Can scenario-specific mandatory obligations and irreversible reusable operation costs be exploited to reduce the computational cost of stochastic rollout scheduling while preserving declared affordability and completed decision quality?

This is more specific than generic parallel execution or generic budget-aware planning.

The research must establish whether its problem structure provides an actual computational advantage.

---

## 21. Primary candidate contribution

The proposed method uses declared mandatory-operation sets in two distinct ways.

### Feasibility

Determine which candidate dispatch batches can execute without exhausting budgets required by any still-compatible mandatory continuation.

### Objective evaluation

Use unavoidable scenario-specific future charges and mandatory execution-time lower bounds to avoid unnecessary continuation evaluations.

The same obligation information may support both feasibility pruning and objective pruning.

The research must determine whether this combined use is:

- Computationally useful.
- Correct.
- Distinct from generic implementations.
- Meaningful relative to the closest literature.

Do not assume that the use of an operation-set union is inherently novel.

---

## 22. Primary research hypotheses

### H1 — Feasibility characterization

Scenario-wise affordability preserves all declared fixed mandatory continuations under the stated irreversible-cost and reuse assumptions.

### H2 — Computational specialization

The mandatory-charge union produces a stronger useful continuation lower bound than paid-cost-only and ordinary time-based bounds.

### H3 — Lossless evaluation

When exact candidate evaluation completes, the proposed certified pruning methods preserve the canonical selected action and its exact evaluated objective.

### H4 — Computational regimes

Feasibility pruning is most useful for wide, tightly constrained candidate spaces, while continuation pruning is useful when evaluating otherwise feasible candidates is expensive.

### H5 — Deliberation

A principled selective or anytime decision strategy can avoid unnecessary rollout computation on easy states and retain valuable decisions on difficult states.

### H6 — Practical behavior

Any practical advantage depends on physical tool duration, resource contention, actual planning blocking time, and the accuracy of the operational model.

These hypotheses must be evaluated rather than assumed.

---

# PART VII — PHASE 0: PRESERVATION, REPRODUCTION, AND AUDIT

## 23. Freeze the latest repository state

Before editing, record:

```bash
pwd
git status --short
git branch --show-current
git rev-parse HEAD
```

Capture:

- Git commit and branch.
- Complete relevant working-tree content fingerprints.
- Uncommitted modifications.
- Starting archive identity.
- Source archive checksums.
- Existing research settings.
- Previous experiment manifests.
- Python and dependency versions.
- CPU model and affinity.
- Available memory.
- Operating system.
- Relevant threading settings.
- Tool-service state if accessible.

Create a recoverable source archive.

Do not reset the working tree.

Do not discard user changes.

Do not overwrite historical outputs.

Do not commit or push without explicit permission.

---

## 24. Reproduce the previous delivery

Verify the latest source and evidence archive checksums.

Run the existing supported verifier.

Reproduce or verify:

- The 96 frozen objective results.
- Exact reference ordering.
- The 776-state decision audit.
- Completion and charge quantities.
- The previous production fixture records.
- Negative-14.
- Historical capability-gap decomposition.
- The current source fingerprints.

Reproduce the relevant targeted tests before modifying the implementation.

Record which historical results were:

```text
RECOMPUTED
RERUN
VERIFIED FROM ARTIFACT
SOURCE INSPECTED
NOT INDEPENDENTLY RERUN
```

These evidence classes are not interchangeable.

---

## 25. Preserve historical evidence

Retain all historical populations:

- Initial 40 development cases.
- Initial 80 held-out cases.
- Continuation 60 development cases.
- Continuation 108 held-out cases.
- Latest 40 development cases.
- Latest 96 held-out cases.
- Previous 36 mixed workloads.
- Latest 36 stress workloads.
- Historical fixture configurations.

Verify the actual available manifests.

All previously inspected populations are now historical or development evidence for the new final method.

Do not present them as untouched confirmatory data.

---

# PART VIII — PHASE 1: RESEARCH PROVENANCE AND PREREGISTRATION

## 26. Correct the missing development log

Create:

```text
docs/icaps2027/final/DEVELOPMENT_LOG.md
```

Also produce a machine-readable version.

For every substantive development attempt record:

```text
Attempt ID
Date or recorded execution interval
Research hypothesis
Observed limitation
Proposed refinement
Source identity
Configuration
Development data identity
Baseline
Correctness checks
Measured computational result
Measured operational result
Planning overhead
Failure cases
Decision: retain / modify / reject
Reason
```

Recover previous development attempts from actual logs, manifests, and source snapshots where possible.

Label recovered entries:

```text
RETROSPECTIVELY RECONSTRUCTED FROM EXISTING EVIDENCE
```

Do not invent timestamps, failed attempts, or design decisions.

The historical missing development log cannot be retroactively converted into a contemporaneous log.

For all new development, maintain the log prospectively.

---

## 27. Correct the missing preregistration

The prior evaluation's manifest and pilot selection file are not a complete research preregistration.

Do not create a document today and pretend it was written before the old 96-case results were inspected.

Instead:

1. Preserve the previous evaluation as historical evidence.
2. Document which prior freezing claims are supported by existing artifacts.
3. Explicitly identify missing historical evidence.
4. Create a new prospective preregistration for the final evaluation.

Required files:

```text
docs/icaps2027/final/PREREGISTRATION.md
preregistration.json
preregistration.sha256
```

The final preregistration must be frozen before inspecting confirmatory results.

---

## 28. Required preregistration contents

Include:

- Research questions.
- Primary hypotheses.
- Secondary hypotheses.
- Definition of the proposed contribution.
- Formal scheduling contract.
- Information structure.
- Primary objective.
- Primary metrics.
- Candidate algorithm identity.
- Baseline identities.
- Development selection procedure.
- Generator version.
- Factor definitions.
- Nominal factor levels.
- Achieved factor measurement.
- Graph-template selection.
- Development seeds.
- Confirmatory seeds.
- Planned benchmark counts.
- Exact solver limits.
- Timing repetition procedure.
- Randomization procedure.
- Statistical analysis.
- Multiple-comparison treatment.
- Exclusion rules.
- Timeout handling.
- Failure handling.
- Minimum meaningful computational effects.
- Practical performance interpretation.
- Stop criteria.

Record the relevant hashes and source identities.

Use an auditable freeze procedure.

A hash alone proves content identity, not independently trusted timing. Preserve the execution sequence and available timestamped records without overstating what they establish.

---

## 29. Prevent held-out tuning

The workflow must be:

```text
Historical reproduction
        ↓
Development experiments
        ↓
Method selection
        ↓
Freeze source and configuration
        ↓
Freeze evaluation design and manifests
        ↓
Run confirmatory evaluation
        ↓
Analyze final results
```

Do not modify the selected method after inspecting confirmatory performance.

If a correctness bug invalidates the frozen run:

- Preserve it.
- Document the bug.
- Correct the source.
- Generate a new source identity.
- Determine whether a fresh confirmatory population is required.

Do not silently overwrite or relabel the invalid evaluation.

---

# PART IX — PHASE 2: FORMAL METHODOLOGY AND THEORETICAL VALIDATION

## 30. Preserve the supported formal scheduling contract

The principal problem contains:

- Finite operation identities.
- Fixed data dependencies.
- Observable conditional guards.
- Finite supported worlds.
- Mandatory operation sets for each world.
- Nonnegative additive irreversible costs.
- Global and actor-specific budgets.
- Renewable resource capacities.
- Reusable paid operation identities.
- Event-driven nonanticipative scheduling policies.

The primary matched evaluation may continue using world-invariant durations to remove additional hidden timing information.

Timing-informative models must be investigated separately.

Do not expand the main research problem into unrestricted dynamic planning.

---

## 31. Scenario-specific affordability

Let:

- \(P\): Previously paid operation identities.
- \(M_\omega\): Fixed mandatory operation set in world \(\omega\).
- \(S\): Currently compatible supported worlds.
- \(B_j\): Budget coordinate \(j\).
- \(c_j(X)\): Total coordinate-specific cost of operation set \(X\).
- \(A\): Candidate batch of previously unpaid operations.

Define:

\[
\sigma_{\omega,j}
=
B_j-c_j(P\cup M_\omega).
\]

The candidate's additional use of contingent slack is:

\[
\Delta_{\omega,j}(A)
=
c_j(A\setminus M_\omega).
\]

The candidate preserves declared affordability exactly when:

\[
\Delta_{\omega,j}(A)
\leq
\sigma_{\omega,j}
\]

for every \(\omega\in S\) and every relevant coordinate \(j\), under the stated irreversible-charge assumptions.

Verify the existing proof and implementation.

---

## 32. Separate affordability from completion

The necessary-and-sufficient statement concerns declared affordability.

Operational completion additionally requires:

- Correct mandatory dependency closure.
- Successful required operations.
- Resolvable observable guards.
- Eventual renewable-resource availability.
- Scheduler progress.
- Valid reusable outputs.
- No unmodeled additional costs.
- No deadlines that invalidate the waiting continuation.

The production invariant also accounts for outstanding reservations and external ledger usage.

Cancellable reservations can make additional states recoverable.

Do not claim optimal cancellation, unrestricted completion, or visual-answer correctness.

---

## 33. Feasibility-pruning property

Under a fixed observable state, fixed compatible support, and nonnegative costs, adding more previously unpaid operations cannot repair a violated affordability constraint.

Therefore, if a partial candidate \(A\) violates a constraint, every superset of \(A\) also violates it.

This justifies pruning infeasible supersets during candidate construction.

The property applies to that decision state.

It does not mean the same operation remains infeasible after observations, resource release, or valid reservation cancellation.

Provide a precise proof.

Test it against independent exhaustive enumeration.

---

## 34. Obligation-aware continuation lower bound

The current proposed lower bound has the conceptual form:

\[
L_\omega(s,A)
=
\underline T_\omega(s,A)
+
\lambda c(P\cup A\cup M_\omega),
\]

where:

- \(\underline T_\omega\) is a valid optimistic completion-time bound.
- The operation-set union accounts for unavoidable paid, proposed, and mandatory charges.
- Reusable identities are counted only once.

Determine the exact implemented expression and its units.

Prove that the bound is valid for the objective it claims to bound.

If it includes absolute completion time, do not double-count elapsed time.

If it uses remaining time, ensure the incumbent and evaluated values use compatible conventions.

The charge penalty must satisfy the assumptions required for a lower bound, including nonnegative weighting.

---

## 35. Derive the specific strength of the mandatory union

Compare a paid-cost-only bound:

\[
L_{\omega,\mathrm{paid}}
=
\underline T_\omega
+
\lambda c(P\cup A)
\]

with the obligation-aware bound.

Under matched assumptions, their cost-term difference is:

\[
\lambda c(M_\omega\setminus(P\cup A)).
\]

This quantity represents mandatory future charges missing from the paid-cost-only bound.

Investigate:

- When it is zero.
- When it is large.
- How reuse affects its value.
- How different candidate batches affect the remaining charge union.
- Whether its tightness predicts continuation elimination.
- Whether it justifies computation spent calculating it.

Do not claim that this elementary relationship is independently novel.

Its research importance depends on the resulting computational specialization and prior-work comparison.

---

## 36. Validate partial-world early termination

For exact expectation evaluation, suppose some worlds have been evaluated and others remain.

A valid candidate lower bound is:

\[
L_{\mathrm{partial}}
=
\sum_{\omega\in S_{\mathrm{done}}}
p_\omega J_\omega
+
\sum_{\omega\notin S_{\mathrm{done}}}
p_\omega L_\omega.
\]

Compare this bound against the current fully evaluated incumbent.

Preserve canonical tie-breaking.

If equality permits the candidate to win under the declared tie rule, do not prune it incorrectly.

Do not extrapolate this deterministic property to ordinary sampled Monte Carlo.

Sampled estimates require a different statistical or approximate decision interpretation.

---

## 37. Prevent information leakage in continuation evaluation

The evaluation engine may condition the environment on a specific world to determine simulated transitions.

The continuation policy must not receive the world's hidden identity.

At observationally indistinguishable histories, it must make indistinguishable decisions, subject to declared policy randomness.

Ensure:

- The policy receives only allowed observations.
- Remaining duration estimates do not reveal hidden exact durations.
- Private simulation state is inaccessible to policy ranking.
- Feasibility support is not reduced through unauthorized information.
- Cached continuation values do not create future-information leakage.

Use explicit nonanticipativity tests.

---

# PART X — PHASE 3: COMPLETE THE EXACT-REFERENCE STUDY

## 38. Preserve reference classes

Maintain the following distinctions:

```text
PRIVATE_DEPENDENCY_EXACT
ADOPTED_DEPENDENCY_EXACT
ROOT_ONLY_EXACT
EXHAUSTIVE_FIXED_REFERENCE
FIXED_LIST_PORTFOLIO
CLAIRVOYANT_RELAXATION
```

Do not collapse different information or execution-capability classes.

The primary production-matched reference remains an idealized event-driven model, not an exact model of operating-system execution.

---

## 39. Address limited exact coverage

The latest adopted reference solved only 61 of 96 instances.

Twenty-two of the 24 ten-operation instances reached the configured limits.

Investigate:

- State-space growth.
- Candidate enumeration.
- Repeated transition computation.
- Symmetry.
- Memoization.
- Exact arithmetic overhead.
- Solver time and state limits.

Implement safe reference optimizations only where necessary and independently verifiable.

Do not compromise correctness to increase coverage.

Use a separate extended exact-solving tier with prespecified larger limits for a balanced subset if resources permit.

Preserve original limits and outcomes.

If a search remains incomplete, record LIMIT and any genuinely valid bound.

Do not invent an optimal value.

---

## 40. Confirm exactness and subset reporting

For every exact result record:

```text
Policy class
Model identity
Information structure
State limit
Time limit
States explored
Status
Exact value or valid bound
Solver time
```

Compute exact optimality gaps only on genuinely solved matched instances.

Report characteristics of both solved and unsolved populations.

Do not extrapolate the approximately 0.23% gap from the previous 61 solved cases to arbitrary larger instances.

---

## 41. Independent validation

Preserve the 41 previously validated analytical cases.

Add approximately 16–24 new discriminating cases focused on:

- Stronger objective bounds.
- Reusable costs.
- Zero-cost candidates.
- Heterogeneous charge vectors.
- Private versus adopted prerequisites.
- Multiple actor budgets.
- Timing information.
- Canonical tie-breaking.
- Legal waiting.
- Partial-world elimination.
- Deadline-independent completed evaluation.

Validate all small cases against independent exhaustive methods where tractable.

The independent enumerator should not merely call the optimized planner.

---

# PART XI — PHASE 4: IMPLEMENT STRONGER MATCHED BASELINES

## 42. Baseline fairness is mandatory

The current method is a computational optimization of conventional shielded rollout.

Therefore, its strongest scientific comparison is not simply against a weak heuristic.

It must be compared against other reasonable implementations of the same or closely related planning principle.

All matched computational baselines must share:

- The same feasible candidate space.
- The same observation model.
- The same operation-cost model.
- The same resource constraints.
- The same base continuation policy.
- The same objective.
- The same canonical tie-breaking.
- Comparable caching and implementation quality.

Do not intentionally weaken competing implementations.

---

## 43. Candidate-generation baselines

Implement or expose the following variants.

### G0 — Conventional capacity-limited enumeration

Generate capacity-legal combinations and apply the common feasibility filter.

### G1 — Generic incremental resource pruning

Incrementally check renewable capacities during subset construction.

Do not use special contingent budget pruning during construction.

Apply the same final affordability shield.

### G2 — Generic incremental constraint pruning

Incrementally check the common linear resource and budget constraints.

Use a competent generic representation rather than the specialized obligation representation.

### G3 — Obligation-aware incremental generation

Use the selected scenario-specific contribution representation, including any valid constraint deduplication or simplification.

Where lossless behavior is claimed, require identical feasible candidate sets across G0–G3.

If G2 and G3 are algebraically or operationally equivalent, document that finding instead of constructing artificial implementation differences.

---

## 44. Continuation-evaluation baselines

Expose at least:

```text
B0: No objective bound
B1: Elapsed time + paid/proposed charges
B2: Elapsed time + mandatory charge union
B3: Critical path + paid/proposed charges
B4: Critical path + mandatory charge union
```

Also investigate a strong generic lower bound incorporating unavoidable future expenditure if the literature or ordinary optimization practice provides one.

The proposed method must not receive novelty credit merely because a competing baseline omits an obvious valid future-cost bound.

If a stronger generic bound is equivalent to the proposed bound, acknowledge the equivalence.

---

## 45. Separate candidate elimination from partial-world elimination

For relevant bound variants compare:

1. Full candidate evaluation.
2. Candidate-level optimistic bound before continuation evaluation.
3. Partial-world early termination during continuation evaluation.
4. Both mechanisms.

Measure:

- Candidate-level eliminations.
- Partial-world eliminations.
- Number of evaluated worlds.
- Number of simulated continuation transitions.
- Bound-computation cost.
- Total decision cost.

Keep candidate generation and all other relevant components fixed.

Do not attribute an improvement from partial-world termination entirely to the mandatory-charge term.

---

## 46. Literature-derived post-decision rollout

Read the complete relevant method in:

Yu, Wang and Chen (2025):

**Efficient Rollout Algorithms for Resource-Constrained Project Scheduling with a Flexible Project Structure and Uncertain Activity Durations.**

```text
https://www.mdpi.com/2227-7390/13/9/1395
```

The current conventional baseline adapts their one-step rollout principle.

It does not reproduce the paper's complete post-rollout methodology.

Investigate whether the post-decision approach can be meaningfully adapted to the PARSEC-VL conditional scheduling contract.

Examine:

- Their state definitions.
- Post-decision state.
- Candidate transitions.
- Continuation evaluation.
- Reused computation.
- Sampling.
- Base decision rules.
- Flexible project structure.
- Stochastic durations.
- Resource assumptions.

Implement a faithful matched adaptation if it is computationally distinct and applicable.

If the current finite-support implementation already provides an equivalent computation, establish and document that equivalence.

Do not claim reproduction of the complete external method unless the relevant original method has actually been reproduced.

---

## 47. Strong generic bounded rollout

Create a strong comparator combining reasonable established techniques:

- Incremental resource-aware candidate generation.
- Valid generic budget filtering.
- Strong ordinary scheduling lower bounds.
- Continuation caching.
- Incumbent-based candidate elimination.
- Partial evaluation where applicable.

This is essential.

The new method must demonstrate whether its specific obligation-aware information provides additional benefits beyond competent standard engineering and optimization.

If the proposed specialization does not outperform this comparator, the research report must say so.

---

## 48. INTENT-style projected future-cost admission

The previous mandatory projected future-cost admission baseline was not implemented.

Complete it now.

Read the relevant full method in:

**Budget-Constrained Agentic Large Language Models: Intention-Based Planning for Costly Tool Use.**

```text
https://arxiv.org/html/2602.11541v1
```

Determine how the original method uses:

- Predicted future trajectories.
- Estimated intention success.
- Future tool expenditure.
- Risk-adjusted cost estimates.
- Admission decisions.

Construct a clearly labeled projected future-cost admission adaptation for the shared finite conditional scheduling model.

Possible adaptation choices include expected remaining expenditure or a documented risk-adjusted continuation-cost estimate, provided the relationship to the original method is justified.

Do not call this a full INTENT reproduction unless its actual learned model and planning components are reproduced.

Compare it against:

```text
Hard-cap admission
Ready-only protection
Legacy-inspired admission
Summed-obligation reservation
Scenario-wise robust admission
```

Use the same scheduling policy when isolating admission effects.

Measure both completion and permissiveness.

A projected-cost method may be less conservative but fail some supported scenarios. This is a meaningful tradeoff and must not be hidden.

---

## 49. Baseline implementation documentation

For every external adaptation create a method card containing:

```text
Paper and bibliographic reference
Original problem
Original assumptions
Original algorithm
Relevant sections or equations
Adapted component
Shared evaluation contract
Differences from original
Parameter settings
Implementation paths
Validation cases
Known limitations
```

Include these method cards in the final evidence package.

---

# PART XII — PHASE 5: CONFIRM THE OBLIGATION-AWARE CONTRIBUTION

## 50. Reproduce the historical 96-root ablations

Permanently implement supported experiment commands reproducing:

- The four-way generation/bound timing ablation.
- The five-way continuation-bound ablation.

Use the historical 96 instances as regression evidence.

Do not present the results as new untouched confirmation.

Confirm or explain differences from:

```text
No bound:                    5258 world evaluations
Paid charges:                4958
Mandatory union:             4885
Critical path + paid:        4008
Critical path + union:       3149
```

Differences caused by changed caching, ordering, tie handling, or candidate implementation must be investigated.

---

## 51. Primary computational ablation

On new development and frozen populations, perform matched comparisons varying:

- Candidate generator.
- Bound strength.
- Candidate ordering.
- World ordering.
- Partial-world termination.
- Continuation caching.

Use a factorial or efficiently structured ablation.

Avoid an unnecessarily huge Cartesian product if a smaller orthogonal comparison isolates the relevant effects.

At minimum establish:

1. The effect of incremental renewable-resource pruning.
2. The additional effect of contingent affordability pruning.
3. The effect of ordinary time-based objective bounds.
4. The additional effect of unavoidable mandatory charges.
5. The effect of partial-world evaluation.
6. The complete method's computational cost.

---

## 52. Measure the actual work

For every candidate-generation and evaluation experiment report:

- Eligible operation count.
- Ready-set width.
- Theoretical subsets under worker capacity.
- Partial search nodes visited.
- Complete candidate batches generated.
- Renewable-infeasible branches.
- Budget-infeasible branches.
- Feasible candidates.
- Bound-pruned candidates.
- World continuations evaluated.
- Continuation state transitions.
- Cache hits.
- Bound calculations.
- Generation time.
- Bound time.
- Continuation time.
- Total decision time.
- Peak memory under a declared measurement scope.

Different counters must be described accurately.

Do not compare partial nodes and complete subsets as if they were identical operations.

---

## 53. Investigate obligation structure more deeply

If the initial ablation establishes a useful opportunity, investigate at most a few narrowly scoped refinements.

Possible refinements include:

### Constraint simplification

Remove duplicate scenario-coordinate constraints.

Investigate whether a constraint is redundant under a provable dominance relation.

### Residual charge representation

Maintain mandatory-charge unions incrementally across candidate construction and world evaluation.

### Incumbent ordering

Evaluate promising candidates earlier to obtain a tighter incumbent.

### World ordering

Evaluate worlds likely to provide a useful certified partial bound earlier.

### Continuation caching

Reuse equivalent observable continuation states without violating nonanticipativity.

Do not label generic caching or branch-and-bound ordering as novel.

Retain only refinements whose additional value is measured against appropriate strong baselines.

---

## 54. Correctness acceptance for certified variants

For every lossless optimization:

- Establish a valid mathematical argument.
- Test independent feasible-set equality.
- Test selected-action equality.
- Test selected-score equality.
- Test canonical tie behavior.
- Audit full reachable state graphs on small instances where tractable.
- Audit policy-reachable histories on larger instances.

Distinguish:

```text
ALL POLICY-REACHABLE STATES
ALL STATES REACHABLE UNDER THE EVALUATED POLICY
SAMPLED REACHABLE STATES
```

The previous 776-state audit covered states reached along evaluated policy histories, not all possible policy histories.

Do not overstate its coverage.

---

# PART XIII — PHASE 6: COMPLETE SELECTIVE AND ANYTIME PLANNING

## 55. Why this phase is mandatory

The previous `selective_effort` configuration was essentially a shorter 10 ms planning deadline.

That is not a genuine selective planning-effort method.

The latest research also showed that 65 of 96 instances lose after serial accounting of deliberation.

Therefore, the research must investigate a principled way to avoid unnecessary computation.

---

## 56. Establish certified fast paths

Investigate supported cases such as:

- Exactly one admissible decision.
- A known candidate set for which the base action is certified best.
- No remaining alternative that can improve the evaluated incumbent.
- Structural cases admitting direct exact evaluation.
- Equivalent candidates under a justified equivalence relation.

Distinguish:

- Proving an action is optimal.
- Proving an action matches completed rollout.
- Estimating that further planning is unlikely to help.

These are different properties.

Do not claim that a deterministic problem or no-speculation problem is automatically solved optimally by the base policy.

---

## 57. Recoverable-improvement bounds

If a fully evaluated feasible incumbent has value \(U\), and all competing actions have valid lower bounds, define an upper bound on the improvement that additional evaluation could recover.

For example:

\[
G_{\max}
=
\max(0,U-\min_a L(a)).
\]

Specify the exact set of actions and continuation objective to which this bound applies.

Investigate whether this information supports:

- Certified termination.
- Prioritizing further evaluation.
- A decision-effort gate.
- Selecting an appropriate evaluation backend.

If the incumbent evaluation itself is expensive, measure that cost.

Do not pretend the incumbent value is available without computation.

---

## 58. Deliberation-aware gating

The practical question is whether obtaining a potentially better scheduling decision is worth the additional computation.

Investigate an inexpensive gate using features such as:

- Feasible candidate count.
- Bound spread.
- Supported world count.
- Ready-set width.
- Remaining mandatory execution time.
- Budget tightness.
- Estimated evaluation cost.
- Resource occupancy.
- Whether planning would block actual dispatch.

A heuristic gate may estimate that expected gain does not justify computation.

It must remain separate from certified pruning.

Measure its decision regret and failure cases.

Do not tune a gate on frozen data.

---

## 59. Anytime incumbent retention

The existing implementation reportedly falls back to the protected base when the planning deadline expires.

Investigate preserving useful completed search work.

A possible anytime method:

1. Establish a protected base decision.
2. Evaluate a valid base continuation.
3. Maintain the best fully evaluated feasible candidate.
4. Order remaining candidates meaningfully.
5. Stop when the planning budget expires.
6. Return the best valid completed incumbent.
7. Revalidate it against the actual ledger and observable state.

For exact expectation, a fully evaluated candidate may have an established improvement over the base continuation.

Do not return a partially evaluated candidate merely because its optimistic bound is attractive.

For sampled Monte Carlo, distinguish estimated improvement from certified improvement.

Handle a deadline occurring before incumbent evaluation completes.

---

## 60. Production stale-state handling

Planning may occur while:

- A tool completes.
- Scenario support changes.
- Another actor reserves budget.
- A resource becomes occupied.
- A prerequisite becomes available.

Do not execute a stale candidate without revalidation.

The production sequence must remain:

```text
Capture observable snapshot
        ↓
Plan outside the ledger lock
        ↓
Check current eligibility and support
        ↓
Atomically revalidate and reserve
        ↓
Execute or safely reconsider
```

If a stale incumbent is no longer legal, use a documented safe alternative.

Add deterministic tests for these races.

---

## 61. Selective-planning experiment

Compare:

```text
Protected base
Historical one-observation heuristic
Conventional rollout
Complete structured rollout
Certified fast paths
Short-deadline rollout
Anytime incumbent rollout
Heuristic selective rollout
Selected final policy
```

Not every variant must become part of the final algorithm.

Measure:

- Decisions skipped.
- Decisions fully evaluated.
- Deadline fallbacks.
- Completed incumbent improvements.
- Operational regret.
- Planner computation.
- Actual blocking time.
- Mean and median total improvement.
- Wins/ties/losses.
- Performance on easy and difficult cases.

Use multiple seeds for stochastic variants.

A useful result would reduce unnecessary easy-case overhead while preserving meaningful difficult-case gains.

If that objective cannot be achieved, complete the experiment and report the negative finding.

---

# PART XIV — PHASE 7: BOUNDED TRIAL AND ERROR

## 62. Mandatory development workflow

The agent must not simply implement the first proposed idea and immediately run the final experiment.

Use evidence-driven iterations.

For every major development attempt:

1. Establish the limitation.
2. Select a targeted hypothesis.
3. Implement the smallest relevant change.
4. Validate correctness.
5. Run a development comparison.
6. Measure operational and computational effects.
7. Inspect negative cases.
8. Record the result.
9. Retain, modify, or reject the change.

Preserve all attempts in the development log.

---

## 63. Required development sequence

### Iteration A — Baseline strengthening

Complete generic and literature-derived comparators.

Determine whether the original computational advantage survives.

### Iteration B — Bound-specific investigation

Isolate the mandatory-charge union contribution.

Investigate computational counts and actual timing.

### Iteration C — Wide candidate spaces

Establish where budget pruning provides value beyond ordinary incremental resource pruning.

### Iteration D — Selective and anytime planning

Address unnecessary deliberation and deadline fallbacks.

### Iteration E — Larger-workload failure diagnosis

Determine whether remaining poor behavior comes from candidate growth, expensive continuation evaluation, resource interference, or weak base-policy ordering.

Implement only justified refinements.

---

## 64. Alternative refinement if the main hypothesis fails

If the obligation-aware bound is equivalent to a standard method or provides no meaningful additional benefit, do not manufacture novelty.

Investigate a limited alternative based on the diagnosed limitation, such as:

- More efficient representation of scenario-coordinate constraints.
- Valid state-equivalence or redundancy elimination.
- Better exploitation of shared mandatory prefixes.
- Bound-directed candidate generation.
- More effective anytime evaluation.
- A theoretically valid decision-effort specialization.

These are research opportunities, not predetermined contributions.

Investigate at most two major alternative methodological directions.

Do not restart the entire research project.

---

## 65. Stop criteria

Before freezing the final evaluation, select one coherent method.

Stop development when:

- The target limitation is adequately addressed.
- Further refinements do not produce useful benefits.
- A proposed refinement is equivalent to existing methods without meaningful added value.
- Added complexity weakens scientific clarity.
- Remaining effort is needed for confirmatory evaluation.

Do not tune indefinitely.

The objective is a complete, defensible study, not endless attempts to obtain favorable numbers.

---

# PART XV — PHASE 8: COMPLETE THE BENCHMARK DESIGN

## 66. Benchmark populations

The previous study used fewer instances than originally requested without a sufficient written justification.

The new primary target is:

| Collection | Required target |
|---|---:|
| Previous analytical regression | All 41 existing cases |
| New analytical validation | 16–24 cases |
| New development instances | 60 cases |
| New frozen primary instances | 240 cases |
| New larger rollout instances | 60 cases |
| Dedicated candidate-generation profiles | 48 cases |
| Timing-information diagnostics | At least 24 cases |
| Model-error robustness cohort | At least 48 cases |
| Objective-weight sensitivity cohort | At least 48 cases |
| Production fixture plan structures | At least 18 distinct plans |

The central 240-case target falls within the previous 180–300 requirement.

The 60-case development and larger populations fall within the previous specified ranges.

Additional diagnostic cohorts are separate unless a documented prespecified sampling design intentionally shares instances.

If exact solving reaches computational limits, retain the instance and record its status.

Do not reduce the number of frozen scheduling-policy evaluations merely because an exact reference does not finish.

---

## 67. Resource feasibility before freezing

Estimate actual computation using development runs.

Choose:

- Parallel experiment allocation.
- Per-solver state limits.
- Per-solver time limits.
- Planner deadlines.
- Maximum memory.
- Checkpointing strategy.

Use CPU affinity and available resources responsibly.

If an essential experiment cannot reach its specified target within available resources, report the shortfall as an explicit blocking acceptance issue.

Do not silently reduce counts after inspecting results.

Any justified pre-freeze revision must be documented before the final population is examined.

---

## 68. Designed factorial or fractional-factorial study

The previous benchmark recorded achieved factors but did not establish a proper designed-factor investigation.

Construct a deliberate experimental design.

Primary factors should include:

### Budget slack

Suggested levels:

```text
tight
intermediate
loose
```

Define them through measurable mandatory-cost-to-budget ratios and residual slack.

### Ready-set width

Use small, medium, and wider candidate spaces.

### Mandatory-set overlap

Use low, intermediate, and high reuse opportunity.

Define an actual overlap statistic, preferably one that can account for weighted operation costs.

### Number of supported worlds

For example:

```text
2
4
8
```

Larger support may be appropriate for rollout-only profiles.

### Resource contention

Low and high contention.

### Charge structure

Unit and heterogeneous charges.

### Observation structure

Early informative, late informative, and uninformative observations.

Do not require every possible combination if the factors are structurally dependent.

Use a balanced fractional-factorial, stratified, or other explicitly justified design.

Record the exact design matrix.

---

## 69. Measure achieved factors

For each instance record:

- Nominal factor cell.
- Actual graph size.
- Ready-set width.
- Number of worlds.
- Actor count.
- Budget vector.
- Binding budget coordinates.
- Actual residual slack.
- Mandatory-set overlap.
- Cost heterogeneity.
- Renewable capacities.
- Contention statistics.
- Observation timing.
- Information structure.

If a nominal cell cannot be realized exactly, document the discrepancy.

Do not claim a fully orthogonal factorial experiment if the realized factors remain correlated.

---

## 70. Preserve representative and unfavorable cases

Include:

- Simple serial controls.
- Parallel mandatory scheduling controls.
- Single-fallback controls.
- Multiple progressive observations.
- Correlated outcomes.
- Reusable prefixes.
- Tight actor budgets.
- Generous budgets.
- Severe contention.
- Rarely useful speculation.
- Large feasible candidate spaces.
- Cases where the existing base is already excellent.
- Cases where a lower bound eliminates nothing.

Do not select instances based on whether the proposed method wins.

---

# PART XVI — PHASE 9: COMPLETE TIMING-INFORMATION INVESTIGATION

## 71. Correct the missing timing-informative population

The prior main evaluation used world-invariant durations.

That is appropriate for its matched primary comparison.

However, the previous research specification also required timing-informative investigations.

Complete a separate timing-information cohort.

Include:

- Completion durations correlated with hidden outcomes.
- Completion order revealing information.
- Survival or noncompletion providing information at supported event epochs.
- Timing that is deliberately uninformative.
- Explicit tool outcomes providing the same information.
- Cases where timing changes the best decision.
- Cases where timing does not matter.

---

## 72. Information-structure correctness

Do not assume that removing elapsed time from a state key produces a correct outcome-only policy class.

Completion order and running-operation state can themselves reveal information.

Define:

- Environment state.
- Allowed observable history.
- Belief or compatible-support update.
- Feasibility-support update.
- Decision epochs.

If a valid exact outcome-restricted reference is tractable, implement and independently validate it.

If not, use valid comparisons such as:

- Timing-aware exact reference.
- Explicitly restricted implementable policy.
- World-invariant matched control.
- A separately labeled information relaxation or bound.

Do not claim an exact optimum for a policy class whose nonanticipativity constraints are not correctly represented.

---

# PART XVII — PHASE 10: COMPLETE ALL REQUIRED RESEARCH EXPERIMENTS

## 73. Experiment E1 — Historical reproduction and conformance

Complete:

- Previous 96-case verification.
- Previous 776-state audit.
- Historical dependency-capability results.
- Negative-14.
- Shared decision-policy verification.
- Objective normalization.
- Production eligibility and admission checks.

Deliver a corrected semantic conformance matrix.

---

## 74. Experiment E2 — Admission and affordability

Compare all required admission baselines, including the newly implemented projected future-cost adaptation.

Hold ranking constant where isolating admission.

Measure:

- Robust completion.
- Scenario-weighted completion.
- Unsafe admissions.
- Rejected feasible actions.
- Budget-induced failure.
- Charged waste.
- Unused budget.
- Objective on mutually robust populations.

Investigate how admission behavior changes with:

- Global slack.
- Actor slack.
- Number of worlds.
- Mandatory-set overlap.
- Heterogeneous costs.

Do not credit structured rollout with completion advantages caused by a shared shield.

---

## 75. Experiment E3 — Ordinary scheduling versus speculation

Complete a controlled decomposition of rollout benefits.

Use a common protected base and feasible execution contract.

Compare:

1. Base mandatory scheduling without speculation.
2. Rollout mandatory scheduling without speculation.
3. Base mandatory scheduling with speculative choices.
4. Rollout over speculative choices while holding the mandatory rule fixed where representable.
5. Full rollout over legal scheduling decisions.

Define the action classes precisely.

Where independent separation is not possible, report the interaction explicitly.

Do not assume the effects are additive.

The objective is to determine how much improvement is attributable to:

- Ordinary resource-constrained ordering.
- Speculative decisions.
- Interaction between the two.

---

## 76. Experiment E4 — Obligation-aware bound ablation

Run the complete bound-specific experiment.

Primary comparison:

```text
Critical path + paid charges
versus
Critical path + unavoidable mandatory-charge union
```

Use identical:

- Candidate generator.
- Candidate ordering.
- Base policy.
- Tie rule.
- Caching.
- World evaluation ordering.
- Deadline configuration.

Primary endpoints:

- Number of world continuations.
- Number of continuation transitions.
- Actual interleaved decision time.

Require exact selected-decision preservation for completed certified evaluations.

This is a central paper experiment.

---

## 77. Experiment E5 — Candidate-generation scalability

Use the 48 dedicated profiles and relevant larger scheduling instances.

Vary:

- Ready-set width.
- Worker capacity.
- Budget slack.
- World count.
- Actor count.
- Resource contention.
- Charge heterogeneity.

Compare conventional enumeration, incremental resource pruning, generic incremental constraints, and obligation-aware generation.

Characterize the regime where feasibility pruning is valuable.

If generic incremental methods produce the same savings, state that clearly.

---

## 78. Experiment E6 — Strong rollout baseline comparison

Compare:

- Protected base.
- Historical one-observation.
- Conventional one-step rollout.
- Generic bounded rollout.
- Post-decision rollout adaptation or documented equivalent.
- Obligation-aware bounded rollout.
- Selected selective or anytime variant.

Report both:

- Operational decision quality.
- Computation required to obtain that quality.

A method may be scientifically useful because it preserves decisions while reducing computation.

Do not require it to produce a better objective than the conventional rollout whose decisions it preserves.

---

## 79. Experiment E7 — Complete Monte Carlo and planning-cost study

The previous specification required 16, 64, 256, and 1024 rollouts.

The latest work used only 16, 128, and 1024 with zero or two worker processes on tiny cases.

Complete the required study.

Use rollout counts:

```text
16
64
256
1024
```

Include 128 as a historical comparison if useful.

Use multiple planner seeds.

Investigate process counts such as:

```text
sequential in-process
1 worker process
2 worker processes
4 worker processes
8 worker processes
```

Use 16 only if the measured work and allocation justify it.

Vary:

- Small, medium, and larger graphs.
- Small and larger world support.
- Candidate count.
- Contention.
- Warm and cold pools.
- Planning deadlines.

Suggested deadline levels include:

```text
10 ms
25 ms
100 ms
120 ms
Generous completion-oriented deadline
```

Use a justified fractional design rather than automatically multiplying every factor.

The study must genuinely exercise each required factor.

Record:

- Sampled world count.
- Unique world continuations.
- Cache reuse.
- Selection error.
- Operational regret.
- Decision disagreement.
- Planning time.
- Pool startup.
- Deadline overrun.
- Blocking time.
- Detached work.
- Resource drain.

Identify the actual parallel evaluation crossover, if any.

A negative crossover result is acceptable if the full investigation is completed.

---

## 80. Experiment E8 — Selective and anytime deliberation

Complete the evaluation described in Part XIII.

The primary practical objective is to determine whether the planner can avoid losses on easy instances while preserving valuable rollout decisions on harder instances.

Report both aggregate and distributional effects.

Mean improvement alone is insufficient.

Include:

- Median.
- Wins/ties/losses.
- Quantiles.
- Easy-case results.
- Difficult-case results.
- Deadline behavior.

---

## 81. Experiment E9 — Previous and new larger workloads

Reevaluate all previous 36 mixed workloads, as required by the original specification.

Also reevaluate the latest 36 stress workloads.

Generate and evaluate the new 60-instance larger population.

Use clearly separated historical and new cohorts.

Investigate graph sizes around:

```text
12
16
20
24
30 operations
```

Extend further only where scientifically useful.

Compare the final method against the strongest protected fixed and rollout alternatives.

Measure:

- Operational objective.
- Planning computation.
- Deadline fallbacks.
- Useful incumbent retention.
- Candidate counts.
- Memory.
- Completion.
- Actual or modeled total performance.

Do not report exact optimality gaps without valid exact results.

---

## 82. Experiment E10 — Complete objective sensitivity

The previous experiment omitted the 50 ms weight and did not reoptimize the exact and best-fixed references.

Complete the following weights:

```text
0
50
125
250
500
1000 ms per charge unit
```

For every weight:

- Rerun each principal policy.
- Reoptimize relevant exact references.
- Recompute the exhaustive fixed reference where tractable.
- Recompute the fixed portfolio separately where necessary.
- Preserve timeout statuses.
- Report time and cost separately.

Use the preregistered sensitivity population.

Choose a tractable exact-reference subset prospectively, spanning the intended factors.

Do not select only cases whose exact solver happened to finish favorably.

Produce latency–cost Pareto plots.

Do not treat reweighting historical trajectories as a substitute for policy reoptimization.

---

## 83. Experiment E11 — Complete model-error robustness

The previous robustness study was incomplete.

Use at least the following perturbations:

### Probability model

- Correct prior.
- Mild prior perturbation.
- Moderate prior perturbation.
- Flat prior.
- Reversed prior.
- Incorrect correlation assumptions.

### Duration model

- Correct durations.
- Half-duration estimates.
- Double-duration estimates.
- Historical 0.65 multiplier.
- Historical 1.65 multiplier.

The historical multipliers may be secondary comparisons.

Evaluate relevant combined errors where preregistered.

Keep the true evaluation distribution fixed.

Apply perturbations only to the planning model.

Do not silently remove possible worlds from the robust feasibility support because their estimated probability becomes zero.

Handle zero compatible estimated mass explicitly.

---

## 84. Support misspecification

Create a separate set of meaningful support-error diagnostics.

Include:

- An unexpected outcome.
- A missing mandatory continuation.
- Incorrect reusable identity assumptions.
- An unsupported failure mode.

Verify documented production behavior.

The correct response may be:

- Abort the unsupported contract.
- Disable further speculation.
- Return control according to existing semantics.
- Preserve already-incurred irreversible charges.

The affordability guarantee does not protect worlds omitted from the declared support.

Do not misrepresent this as a probability-estimation failure.

---

# PART XVIII — PHASE 11: PRODUCTION PERFORMANCE AND PRACTICAL VALIDATION

## 85. Strongest cheap production baseline

The latest report compared rollout principally against the protected base.

However, historical one-observation deferral was faster in the production fixtures and used the same mean physical calls as rollout.

The final production evaluation must include that comparator.

Use:

```text
Legacy-inspired admission
Wait / no speculation
Protected critical-path base
Historical one-observation
Conventional rollout
Structured rollout
Selected selective or anytime method
```

Use an appropriate subset for each matched question.

Do not omit the strongest cheap heuristic.

---

## 86. Actual runtime execution

The final selected method must execute through:

- Existing contingent executor.
- Existing scheduler.
- Existing capability lifecycle.
- Shared resource pools.
- Atomic budget ledger.
- Existing artifact registry.
- Actor-local evidence.
- Valid speculative adoption.

Do not implement another disconnected simulator as the final method.

The same authoritative decision implementation must be used by abstract and production adapters wherever the contract permits.

---

## 87. Production fixture design

Use at least 18 distinct supported plan structures.

Include:

- Tight-budget starvation.
- Reusable speculative outputs.
- Multiple progressive observations.
- Shared actor budgets.
- Shared physical resources.
- Mandatory resource interference.
- No-speculation controls.
- Cheap-tool controls.
- Long-tool controls.
- Unsupported outcome handling.

Use at least three interleaved matched repetitions per primary runtime comparison, with more repetitions where timing variability requires them.

Do not treat repetitions as independent plan structures.

---

## 88. Tool-duration and overhead crossover

The historical model-to-runtime timing study showed that small modeled improvements do not reliably transfer.

Use controlled local fixture durations across a meaningful range.

For example:

```text
Short tool operations
Moderate tool operations
Long tool operations
```

Freeze concrete durations after development profiling.

Include both:

- Capacity-one contention.
- Multiple available resource slots.

Investigate whether structured or selective rollout becomes worthwhile when actual tool work is sufficiently expensive.

Measure:

- Evidence-ready time.
- Host-return time.
- Drain time.
- Physical call count.
- Weighted objective.
- Actual planner blocking.
- Planner busy time.
- Admission overhead.
- Resource occupancy.

These are controlled production fixture experiments, not real-tool evidence.

---

## 89. Improve model-to-runtime fidelity evaluation

The latest model predicted a 6.67 ms rollout advantage, while actual rollout was 5.15 ms slower.

Direction or tie agreement was approximately 19.4%.

Reevaluate paired-difference fidelity.

For policies A and B calculate:

\[
e_{AB}
=
(T_A^{\mathrm{runtime}}-T_B^{\mathrm{runtime}})
-
(T_A^{\mathrm{model}}-T_B^{\mathrm{model}}).
\]

Report:

- Absolute timing error.
- Paired-difference error.
- Prediction bias.
- Rank agreement.
- Decision agreement.
- Charge agreement.
- Completion agreement.

Where possible, attribute timing discrepancies to measured causes.

Do not claim practical runtime gains from simulated objectives.

---

## 90. Real-tool study

Inspect and preserve:

```text
docs/icaps2027/REAL_VISUAL_CONTINUATION.json
scripts/icaps_real_visual.py
```

The existing six-plan study has a combined cap of 72 physical dispatches across three policies.

It has previously passed offline validation with zero external calls.

Update the preflight to validate the final supported policy configuration.

If an authorized router is available, execute the approved bounded study.

If additional arms or repetitions require a larger call cap, obtain separate authorization before executing them.

Disable transport retries where needed to enforce the cap.

Do not:

- Start unauthorized GPU workloads.
- Restart unrelated services.
- Terminate other users' jobs.
- Download large models without permission.
- Claim preflight is actual inference.

---

# PART XIX — PHASE 12: COMPLETE LITERATURE AND NOVELTY WORK

## 91. Narrow the literature question

The central novelty question is now:

> Have prior constrained stochastic scheduling or rollout methods exploited scenario-specific mandatory-operation identity unions to construct feasible speculative batches and bound expected continuation costs under irreversible reusable expenditures?

Do not perform only a broad search for combinations of the words "rollout," "budget," and "speculation."

Search for mathematical and algorithmic equivalence.

---

## 92. Mandatory closest papers

Read the actual relevant full papers where accessible.

At minimum review:

### Stochastic rollout

- Yu, Wang and Chen, flexible project scheduling and efficient rollout.
- Li and Womer, closed-loop stochastic project scheduling and approximate dynamic programming.
- Relevant constrained rollout and branch-and-bound rollout methods.

### Speculative execution

- Speculative Actions, published ICLR 2026 version.
- TomasuLLM.
- Relevant agent speculative execution and continuation-value methods.

### Tool-budget planning

- INTENT.
- Related budget-aware agent planning and future-cost admission.

### Classical scheduling and resource feasibility

- Conditional task graph scheduling.
- Stochastic resource-constrained project scheduling.
- Nonrenewable-resource scheduling.
- Multi-mode project scheduling.
- Flexible project networks.
- GERT and probabilistic project networks.
- Safe-state admission.
- Banker's algorithm.
- Supervisory control.

### Planning under costly deliberation

- Metareasoning.
- Value of computation.
- Planning while acting.
- Anytime planning.
- Information-relaxation methods.

Verify actual bibliographic identities.

Do not invent references or infer capabilities from titles.

---

## 93. Close previously missing literature categories

The reviewer specifically identified missing coverage of:

- GERT.
- Multi-mode resource-constrained scheduling.
- Supervisory control.

Complete relevant literature investigations for these categories.

Determine whether they contain:

- Conditional future obligations.
- Nonrenewable budget constraints.
- Reusable operation identities.
- Feasibility-preserving admission.
- Scenario-dependent continuation bounds.
- Equivalent state-space or branch-and-bound constructions.

If an area is not directly relevant to the final claim, explain why after examining appropriate foundational or closest work.

Do not include irrelevant papers merely to expand the bibliography.

---

## 94. Full-paper review standard

For the closest works, examine:

- Problem formulation.
- Exact assumptions.
- Algorithm.
- Theorems.
- Lower bounds.
- Candidate-generation methods.
- Evaluation.
- Appendices where relevant.
- Limitations.

Provide precise section, equation, theorem, or page references.

Mark inaccessible texts as:

```text
FULL TEXT UNAVAILABLE
```

Distinguish full-text review from abstract-only inspection.

Do not claim novelty merely because a paper does not use PARSEC-VL's terminology.

---

## 95. Novelty decision

At the end of the literature study, explicitly determine:

1. Is the affordability characterization already implied by known safe-state admission?
2. Is the mandatory-charge union already a standard unavoidable-cost bound?
3. Is its combination with critical-path bounds established in related scheduling work?
4. Is partial-world termination already known for stochastic rollout?
5. Is the proposed candidate representation computationally distinct?
6. Does the method improve an existing approach under a meaningful constraint structure?
7. Is the strongest result algorithmic, theoretical, empirical, or engineering?

If the proposed method is equivalent to an existing method, do not rename it and claim invention.

A meaningful specialization can still be publishable if it establishes a useful capability or empirical result beyond an ordinary application.

That must be argued from actual evidence.

---

# PART XX — PHASE 13: STATISTICAL METHODOLOGY

## 96. Distinguish deterministic and randomized results

Exact expected objective values do not have Monte Carlo sampling error.

They may still vary across generated instances.

For exact comparisons report:

- Per-instance values.
- Paired differences.
- Across-instance dispersion.
- Family and factor effects.

For sampled policy evaluation report:

- Planner seeds.
- Evaluation seeds.
- Common random numbers.
- Sampling dispersion.
- Selection disagreement.
- Operational regret.

For runtime measurements report:

- Repetition order.
- Warm-up.
- CPU allocation.
- Interleaving.
- Timing variability.
- Appropriate paired intervals.

---

## 97. Independent unit of analysis

Repeated executions of a single plan are not independent planning problems.

If graph templates are shared, account for their relationship.

Define whether the intended generalization is over:

- Generated graph instances.
- Graph-template families.
- Fixed design cells.
- Production plan structures.
- Operational worlds.

Use stratified or clustered analysis when justified by the design.

Do not indiscriminately bootstrap every repetition as an independent observation.

---

## 98. Primary effect reporting

For every central comparison provide:

- Absolute difference.
- Relative difference.
- Mean.
- Median.
- Dispersion.
- Confidence interval where appropriate.
- Wins/ties/losses.
- Relevant workload characteristics.

For computational improvements, report both counts and wall-clock time.

A reduction in world continuation counts does not automatically establish reduced planner wall time.

---

## 99. Multiple comparisons

Declare the primary comparisons in preregistration.

Examples:

1. Obligation-aware bound versus critical path plus paid charges.
2. Complete method versus strong generic bounded rollout.
3. Selected selective policy versus full structured rollout.
4. Candidate-generation efficiency under tight versus loose budget regimes.

Treat additional factor interactions and exploratory analyses accordingly.

Use a justified multiple-comparison procedure where necessary.

Do not report whichever of dozens of comparisons happens to favor the proposed method as the sole primary finding.

---

## 100. Research significance criteria

Before final evaluation, define meaningful effect criteria.

Suggested development targets include:

- Material additional continuation-work reduction attributable to mandatory-charge information.
- Reproducible planning-time improvement against a competent bounded baseline.
- Identical completed decision quality for certified variants.
- Reduced unnecessary deliberation on easy cases.
- Useful performance on larger instances.

Values such as a 15–20% computation reduction may be useful development targets.

They are not universal publication standards.

Do not change targets after inspecting final results.

If an improvement is small but scientifically informative, explain why.

If a statistically supported result is practically negligible, say so.

---

# PART XXI — PHASE 14: COMPREHENSIVE CORRECTNESS TESTING

## 101. Correct the inadequate targeted-test coverage

The previous implementation added only seven new tests covering approximately 121 lines.

A small test count is not automatically inadequate, but the reviewer identified missing behavioral categories.

Complete a structured requirement-to-test mapping.

Do not use test count as the only measure of verification quality.

---

## 102. Reference and information tests

Add dedicated tests for:

- Exact-reference agreement.
- Nested policy classes.
- Non-nested comparison rejection.
- Hidden-world equivalence.
- World-invariant timing.
- Informative timing.
- Uninformative timing.
- Multiple completion events.
- Legal waiting.
- Proper termination.
- Solver limits.
- Exact expected objectives.

---

## 103. Budget and identity tests

Add dedicated tests for:

- Global budget constraints.
- Actor-specific constraints.
- Joint budget constraints.
- Reusable operation identity.
- Duplicate identities.
- Duplicate candidate identities.
- Zero-cost operations.
- Heterogeneous costs.
- Invalid negative costs.
- Safe batches.
- Unsafe batches.
- Pending reservations.
- Pending cancellation.
- Irreversible charges.
- External ledger usage.
- Unsupported conditional contracts.

Test the actual production unit-charge contract separately from weighted synthetic costs.

---

## 104. Candidate-generator tests

Require:

- Exhaustive feasible-set equality.
- No missing legal wait action.
- No duplicate batches.
- Correct renewable-resource limits.
- Correct worker capacity.
- Correct mandatory-set membership.
- Tight and loose budgets.
- Binding global and actor coordinates.
- Constraint deduplication correctness if implemented.
- No invalid pruning of supersets.

Use independently constructed small states and generated property tests where appropriate.

---

## 105. Bound correctness tests

Verify:

- Paid-cost-only lower bounds.
- Mandatory-charge union bounds.
- Critical-path lower bounds.
- Combined lower bounds.
- Absolute versus remaining time conventions.
- Partial-world bounds.
- Zero-probability ranking cases.
- Equality and canonical tie-breaking.
- Reusable identities.
- Infeasible candidate handling.

For small cases compare every relevant bound against completed candidate evaluation.

Search systematically for counterexamples.

If a claimed bound overestimates the quantity it is supposed to lower-bound, block its certified use.

---

## 106. Rollout and selective-effort tests

Add:

- Base action inclusion.
- Nonanticipative continuation.
- Exact-expectation evaluation.
- Sample reproducibility.
- Common random numbers.
- Sequential and parallel sample equivalence.
- Certified skipping.
- Heuristic gate behavior.
- Deadline fallback.
- Deadline before base evaluation.
- Deadline after an improved incumbent.
- No adoption of partial estimates as certified scores.
- Legal waiting under planning deadlines.
- Empty candidate handling.

---

## 107. Production concurrency tests

Add deterministic tests for:

- Simultaneous actor admission.
- Stale budget snapshots.
- Observation arrival during planning.
- Resource occupancy change.
- Invalidated candidate.
- Atomic reservation.
- Cancellation before dispatch.
- No refund after physical start.
- Artifact ownership.
- Speculative isolation.
- Valid adoption.
- Duplicate physical invocation prevention.
- Unsupported-world behavior.

Use synchronization barriers or controlled events where needed.

Do not rely exclusively on probabilistic stress tests to expose races.

---

## 108. Full verification suite

Run:

1. Historical regression verification.
2. New independent analytical reference tests.
3. Candidate generator tests.
4. Lower-bound tests.
5. Rollout tests.
6. Deadline and anytime tests.
7. Production integration tests.
8. Budget and concurrency tests.
9. Full retained Python test suite.
10. Python lint.
11. Relevant shell syntax checks.
12. Relevant frontend checks if changed.
13. Packaging validation.
14. Isolated import verification.
15. Artifact provenance verification.
16. Figure and table regeneration.
17. Isolated smoke reproduction.
18. Isolated advisor demonstration.

Record actual command outputs, including failures and warnings.

Do not weaken historical tests merely to obtain a passing suite.

---

# PART XXII — PHASE 15: COMPLETE THE REPRODUCIBILITY INFRASTRUCTURE

## 109. One coherent research command interface

Reuse the existing research CLI.

The user must be able to run all principal experiments individually and together.

Required command capabilities include:

```text
Historical verification
Analytical reference validation
Development experiments
Preregistration freeze
Confirmatory benchmark generation
Confirmatory evaluation
Admission comparison
Bound ablation
Candidate generation
Strong baseline comparison
Selective and anytime planning
Monte Carlo and planning cost
Previous mixed workloads
Larger workloads
Timing-information study
Objective sensitivity
Model robustness
Production fixtures
Real-tool preflight
Authorized real-tool execution
Figures
Tables
Final report
Verification
Packaging
```

Do not provide undocumented manual procedures where a reproducible command can be implemented.

---

## 110. Suggested command launchers

Reuse or extend the existing scripts.

Possible final launchers:

```text
scripts/run_icaps_final.sh
scripts/verify_icaps_final.sh
scripts/reproduce_icaps_publication.sh
scripts/icaps_final_demo.sh
scripts/package_icaps_final.py
```

The actual names should follow repository conventions.

Provide supported execution tiers equivalent to:

```text
--smoke
--pilot
--full
--verify
```

Also provide section-specific commands.

Verify every documented command.

Do not invent CLI flags in the final report.

---

## 111. Full launcher requirements

The full offline launcher must execute or verify the complete mandatory research study.

It must not silently skip:

- Larger workloads.
- Historical stress replay.
- Sensitivity sweeps.
- Robustness.
- External baseline adaptations.
- Required ablations.
- Production fixtures.
- Statistical analysis.
- Claim manifest generation.
- Publication table generation.

A verifier must check expected coverage against the frozen preregistration and requirements ledger.

A missing required artifact must cause an explicit verification failure.

---

## 112. Checkpointing and resumption

Every experiment group must record:

```text
Experiment identity
Source fingerprint
Environment identity
Manifest identity
Policy configuration
Objective definition
Seeds
Command
Start and finish times
Status
Raw artifact hashes
```

Resume only when the relevant identities match.

Preserve incomplete and superseded runs.

Do not combine results generated under incompatible source versions without explicit classification.

---

## 113. New output organization

Use a new unique Git-ignored output directory, for example:

```text
outputs/parsec_vl/icaps2027-publication/
    <run_id>/
        source_identity.json
        environment.json
        preregistration.json
        preregistration.sha256
        effective_config.json
        requirements_acceptance.json

        historical/
        analytical/
        development/
        reference_validation/
        admission/
        timing_information/
        candidate_generation/
        bound_ablation/
        strong_baselines/
        selective_effort/
        anytime/
        planning_cost/
        historical_mixed/
        larger_workloads/
        heldout/
        objective_sensitivity/
        robustness/
        production/
        real_tools/

        literature/
        theory/
        raw/
        manifests/
        traces/
        logs/
        figures/
        tables/
        publication/

        REPORT.md
        REPRODUCIBILITY.md
        VERIFICATION.md
        CLAIMS.json
        DELIVERY/
```

Adapt to actual project conventions.

Do not overwrite `icaps2027-last-stand` or previous results.

---

# PART XXIII — PHASE 16: COMPLETE PUBLICATION DELIVERABLES

## 114. Publication-ready tables

The previous delivery mostly provided CSV outputs and omitted several requested publication tables.

Create both:

- Machine-readable tables.
- Human-readable publication-ready tables, preferably Markdown and LaTeX table fragments where appropriate.

Required tables:

1. Benchmark characteristics and factor design.
2. Exact-reference validation.
3. Exact-reference coverage.
4. Semantic conformance.
5. Admission comparison.
6. Ordinary scheduling versus speculation.
7. Bound-specific ablation.
8. Candidate-generation ablation.
9. Strong rollout baseline comparison.
10. Selective and anytime planning.
11. Monte Carlo and planning computation.
12. Larger-workload results.
13. Objective sensitivity.
14. Robustness.
15. Timing-information results.
16. Production runtime.
17. Model-to-runtime fidelity.
18. Real-tool results or pending status.
19. Literature comparison.
20. Development attempts.
21. Verification.
22. Outstanding optional or blocked work.

Generate numerical tables from raw records.

Do not manually maintain inconsistent copies of empirical values.

---

## 115. Publication-quality figures

Generate vector PDF or SVG where appropriate, with PNG previews.

At minimum produce:

### Figure 1 — Problem and formal insight

Illustrate irreversible budget starvation and scenario-specific obligations.

### Figure 2 — Obligation-aware rollout

Illustrate feasibility and objective pruning.

### Figure 3 — Bound ablation

Show the additional contribution of mandatory-charge information beyond critical-path-plus-paid-charge bounds.

### Figure 4 — Candidate-generation regimes

Show how width and budget slack affect enumeration.

### Figure 5 — Planning computation versus decision quality

Compare the strong planning alternatives.

### Figure 6 — Selective and anytime behavior

Show easy-case overhead, difficult-case gain, and deadline behavior.

### Figure 7 — Larger workloads

Show scaling and operational quality under time limits.

### Figure 8 — Objective sensitivity

Show latency–cost Pareto relationships.

### Figure 9 — Robustness

Show model-error effects.

### Figure 10 — Actual runtime

Show measured timing, calls, and planning overhead.

### Figure 11 — Timing and capability information

Show appropriate matched reference differences.

### Figure 12 — Main confirmatory result

Summarize the strongest supported scientific finding.

Every empirical figure must be generated from traceable raw evidence.

Do not include hypothetical numbers in empirical figures.

---

## 116. Complete quantitative claim manifest

The previous claim manifest contained 13 entries without the requested evidence and interpretation fields.

Replace or extend it with a validated schema.

Every claim must contain:

```json
{
  "claim_id": "...",
  "claim_text": "...",
  "status": "...",
  "evidence_category": "...",
  "experiment_id": "...",
  "source_identity": "...",
  "manifest_identity": "...",
  "population": "...",
  "baseline": "...",
  "objective": "...",
  "aggregation": "...",
  "effect_size": {},
  "uncertainty": {},
  "raw_evidence": [],
  "figure_or_table": [],
  "assumptions": [],
  "limitations": [],
  "verification": {}
}
```

Use appropriate claim statuses:

```text
ESTABLISHED
SUPPORTED WITH LIMITATIONS
EXPLORATORY
NEGATIVE RESULT
UNSUPPORTED
PENDING
```

Evidence categories:

```text
ANALYTICAL
SYNTHETIC-EXACT
SYNTHETIC-SAMPLED
FIXTURE
REAL-TOOL
REAL-AGENT
HISTORICAL
```

Use null with an explanation when an uncertainty field is not applicable.

The verifier must reject malformed or unsupported claim records.

---

## 117. Paper claim boundaries

Explicitly prevent the following misleading claims:

- A planner-computation reduction is a visual-agent speedup.
- A lossless rollout implementation improves operational decisions over the same completed rollout.
- Robust affordability implies correct visual answers.
- A fixture proves actual external-tool performance.
- Exact results on small solved cases establish arbitrary large-graph optimality.
- A portfolio is an exhaustive fixed-policy optimum.
- One-step rollout is a complete reproduction of Yu et al.
- Generic branch-and-bound is a novel invention.
- Historical exploratory results are fresh confirmatory evidence.

Each principal paper claim should have an auditable evidence record.

---

# PART XXIV — PHASE 17: COMPLETE THE RESEARCH REPORT

## 118. Final report files

Produce:

```text
docs/ICAPS2027_PUBLICATION_RESEARCH_REPORT.md
```

Also create an identical run-specific report.

The report should be complete enough for an independent researcher to reconstruct the scientific investigation.

Required sections:

### A. Executive outcome

Report implementation completion, scientific outcome, and publication readiness separately.

### B. Starting state and previous review

Document the prior implementation and every reviewer deficiency.

### C. Requirement closure

Provide the final acceptance table.

### D. Formal research problem

Define conditional scheduling, costs, resources, information, and reuse.

### E. Prior work

Present actual full-paper comparisons.

### F. Theory

Affordability, reservation invariant, bound validity, pruning, and rollout properties.

### G. Matched reference validation

Reference classes, independent checks, limits, and exact coverage.

### H. Development

All attempted refinements and decisions.

### I. Final selected methodology

Precise algorithm, pseudocode, assumptions, and implementation.

### J. Experimental design

Preregistration, populations, factor levels, seeds, and statistics.

### K. Admission findings

Feasibility, completion, permissiveness, and projected-cost comparison.

### L. Operational scheduling findings

Separate ordinary scheduling from speculative decisions.

### M. Main computational contribution

Mandatory-charge bound, candidate generation, and matched strong baselines.

### N. Deliberation

Selective and anytime performance.

### O. Larger workloads

Scaling, deadlines, memory, and limitations.

### P. Objective sensitivity

Reoptimized policy and reference comparisons.

### Q. Model robustness

Probability, correlation, duration, and support errors.

### R. Information structure

Timing-information and capability findings.

### S. Production validation

Actual local runtime behavior and fidelity.

### T. Real-tool status

Executed evidence or explicit external authorization blocker.

### U. Negative results

All important unfavorable findings.

### V. Novelty assessment

Specific distinction from closest prior work.

### W. Verification

Tests, logs, source hashes, and provenance.

### X. Reproduction

Exact verified commands.

### Y. Paper evidence

Figures, tables, claims, proofs, and bibliography.

### Z. Final scientific assessment

Whether a complete differentiated contribution has been established.

---

## 119. Mandatory contribution questionnaire

The previous specification required explicit answers to 15 questions.

The final report must answer all of them.

1. What exact research problem did we investigate?
2. Why is the problem scientifically important?
3. What do the closest previous papers already establish?
4. What limitation remained unresolved?
5. Which new method did we implement?
6. Which components are established prior art?
7. Which component is our specific specialization?
8. What theoretical properties are established?
9. Which experiments support the contribution?
10. Does it outperform an appropriate strong baseline?
11. Does the benefit survive deliberation cost?
12. Does it work through the production runtime?
13. Under which conditions does it fail?
14. Which claims remain unsupported?
15. Is the contribution sufficiently differentiated for a planning paper?

Do not replace these with a short qualitative conclusion.

---

## 120. Mandatory final research-readiness ratings

Provide justified ratings from 1 to 10 for all 13 dimensions:

| Dimension |
|---|
| Planning relevance |
| Formal problem quality |
| Theoretical originality |
| Algorithmic originality |
| Exact-reference validity |
| Benchmark expressiveness |
| External baseline strength |
| Experimental rigor |
| Production integration |
| Practical performance |
| Reproducibility |
| Overall short-paper readiness |
| Overall long-paper readiness |

These are qualitative research judgments.

Do not present them as acceptance probabilities.

Every rating must have a justification based on the completed evidence.

---

# PART XXV — PHASE 18: COMPLETE DELIVERY AND ISOLATED REPRODUCTION

## 121. Required delivery artifacts

Provide:

```text
source.zip
research-evidence.tar.gz
review-evidence.zip
SHA256SUMS
environment.json
```

Also include:

- Preregistration.
- Development log.
- Requirements acceptance ledger.
- Complete raw data.
- Frozen manifests.
- Tests.
- Reproduction scripts.
- Statistical analysis code.
- Figure builders.
- Publication-ready tables.
- Proof notes.
- Literature method cards.
- Quantitative claim manifest.
- Final report.
- Advisor demonstration.

The environment artifact was missing from the previous delivery.

Verify its presence explicitly.

---

## 122. Environment specification

The environment file must contain relevant reproducibility information, including:

- Python version.
- Dependency versions.
- Operating system.
- Architecture.
- CPU model.
- Logical CPU count.
- CPU affinity or allocation.
- Relevant threading settings.
- Available memory.
- Process start method.
- GPU/service state where relevant.
- Git/source identities.
- Experiment configuration identities.

Do not include private credentials or unauthorized endpoint secrets.

---

## 123. Isolated source reproduction

Extract the source archive into a fresh isolated directory.

Restore complementary evidence where required.

Install or configure the documented Python environment.

Verify that imports resolve to the extracted source, including child processes.

Run:

1. Smoke tier.
2. Targeted mathematical and rollout verification.
3. Advisor demonstration.
4. Figure/table regeneration on a supported evidence subset.
5. Artifact verification.

The previous isolated log showed only the smoke tier.

This time the advisor demonstration must actually execute from the extracted archive.

Record complete transcripts.

---

## 124. Advisor demonstration

Provide a CPU-only demonstration covering:

1. Irreversible budget starvation.
2. Scenario-wise affordability.
3. Private versus adopted reference distinction.
4. Conventional rollout.
5. Obligation-aware bound pruning.
6. Identical completed decisions.
7. Wide tight-budget candidate pruning.
8. Selective or anytime behavior.
9. Actual production scheduler execution.
10. Strongest confirmatory result.
11. Important negative control.

The demonstration must be reproducible.

Do not select only favorable examples and imply that they represent the whole population.

---

## 125. Anonymized review export

Produce an appropriate review archive.

Remove or sanitize unnecessary identifying information according to the conference's anonymity requirements.

Check:

- Absolute local paths.
- Usernames.
- Repository author metadata.
- Personal information.
- Private endpoints.
- Credentials.
- Embedded identifying document metadata.

Do not remove scientific provenance needed for verification.

Use a reproducible anonymization process.

---

# PART XXVI — FINAL PAPER OBJECTIVE

## 126. Intended research contribution

The final paper should center on one coherent contribution:

**Exploiting declared scenario-specific irreversible obligations to reduce the computation required for safe speculative scheduling decisions.**

The candidate contribution consists of:

1. A scoped affordability characterization.
2. Obligation-aware feasible candidate construction.
3. Obligation-aware continuation bounds.
4. Efficient completed rollout evaluation.
5. An empirical characterization of when these mechanisms are useful.
6. Selective or anytime decision effort, if supported.

Do not present six unrelated algorithmic inventions.

The strongest final paper should explain why the same obligation structure matters for both feasibility and computation.

---

## 127. Paper-oriented scientific questions

The final evidence should answer:

### Question 1

Which speculative actions preserve declared future affordability?

### Question 2

How much computational structure does that feasibility model expose?

### Question 3

Does mandatory future-cost information strengthen ordinary continuation bounds?

### Question 4

Can the resulting planner preserve conventional rollout decisions with less computation?

### Question 5

Under what problem structures does the advantage disappear?

### Question 6

When does the improvement survive actual planning overhead?

### Question 7

How does the selected method differ from existing scheduling and rollout approaches?

These should guide the final paper figures and results.

---

## 128. Proposed manuscript structure

Prepare verified evidence suitable for a focused planning paper organized around:

```text
1. Motivation and problem
2. Formal conditional scheduling model
3. Affordability and obligation-aware structure
4. Bounded rollout methodology
5. Computational and operational evaluation
6. Limitations and discussion
```

Move secondary material into supplementary evidence:

- Historical PARSEC-VL development.
- Extensive previous parallel scaling.
- Complete correctness proofs.
- Full experimental matrices.
- Additional runtime details.
- Reproduction instructions.

The core paper should not become a software implementation history.

---

## 129. Conference compliance

Verify the current official ICAPS 2027 call for papers.

Previously reported deadlines were:

```text
Abstract: December 7, 2026
Paper: December 14, 2026
```

Previously reported deadline timezone:

```text
11:59 PM UTC−12
```

Verify current details.

Check:

- Main-track suitability.
- Short and long paper standards.
- Author-kit requirements.
- Anonymity.
- Supplementary materials.
- Reproducibility.
- Authorship and AI-use policies.

Prepare scientific evidence, pseudocode, mathematical notes, figures, tables, and verified claims for the human authors.

Do not produce submission prose in violation of applicable conference policies.

---

# PART XXVII — FINAL SCIENTIFIC ACCEPTANCE GATES

## 130. Gate 1 — Requirements completion

Every mandatory offline requirement must have:

- An implementation or completed analysis.
- An executed verification.
- Evidence.
- A final acceptance status.

All reviewer deficiencies must be explicitly closed or, if genuinely impossible, reported as blockers.

A missing document is not acceptable when it can be completed from existing evidence.

---

## 131. Gate 2 — Scientific validity

Require:

- No unexplained semantic mismatches.
- No hidden-world leakage.
- Correct objective definitions.
- Valid exact-reference interpretation.
- Correct budget semantics.
- Valid lower bounds.
- Correct candidate-set equivalence.
- Appropriate deadline behavior.
- Genuine prospective preregistration.

Do not proceed to superiority claims before this gate passes.

---

## 132. Gate 3 — Strong comparison

Require comparison against:

- The strongest appropriate protected cheap heuristic.
- Conventional shielded rollout.
- Strong generic bounded rollout.
- Generic incremental candidate generation.
- Applicable literature-derived post-decision rollout or a documented equivalence result.
- Projected future-cost admission.
- Relevant exact and fixed-policy references.

Do not claim a differentiated contribution against only a weak unbounded implementation.

---

## 133. Gate 4 — Obligation-specific evidence

Establish whether mandatory-operation information contributes useful computational savings beyond ordinary scheduling bounds.

Require:

- A direct controlled ablation.
- New frozen evidence.
- Actual timing measurements.
- Work-count measurements.
- Correctness verification.
- Negative-case characterization.

If the additional bound does not help, report that finding.

Do not replace it with a broader claim about generic pruning.

---

## 134. Gate 5 — Deliberation and scalability

Complete the selective or anytime investigation.

Evaluate:

- Easy-state overhead.
- Difficult-state benefit.
- Larger candidate spaces.
- Deadline behavior.
- Median performance.
- Distributional performance.
- Model error.
- Actual runtime overhead.

A positive mean alone is insufficient for a claim of broadly effective deliberation.

---

## 135. Gate 6 — Confirmatory evidence

The final research must include:

- New frozen evaluation.
- Documented source and configuration freeze.
- Prespecified analysis.
- All required populations.
- All relevant attempted results.
- Correct timeout handling.
- No hidden held-out tuning.

Independent numerical recomputation must be possible from delivered raw data.

---

## 136. Gate 7 — Publication contribution

Classify the final research honestly.

### Outcome A — Differentiated algorithmic contribution

The obligation-aware specialization provides meaningful validated computational or operational improvement beyond competent existing alternatives.

### Outcome B — Significant empirical contribution

The study establishes nontrivial, useful findings concerning the computational and operational value of obligations, affordability, adaptivity, and deliberation.

### Outcome C — Established engineering improvement

The implementation is effective but largely equivalent to known techniques, with insufficient differentiated scientific evidence.

### Outcome D — Research hypothesis unsupported

The proposed contribution does not survive stronger comparisons or theoretical scrutiny.

Full implementation completion is possible under any of these scientific outcomes.

Do not force Outcome A merely because it is the desired result.

---

# PART XXVIII — FINAL INDEPENDENT COMPLETION AUDIT

## 137. Perform a reviewer-style self-audit

Before declaring completion, audit the entire specification as though another independent coding agent will inspect the delivery.

For every mandatory requirement check:

- Does the file exist?
- Is the implementation actually called?
- Did the experiment execute?
- Is the population complete?
- Are the recorded metrics correct?
- Is the source identity compatible?
- Are raw results available?
- Are unfavorable results included?
- Is the documented command reproducible?
- Does the claim match the evidence?

Do not rely solely on the report generator.

---

## 138. Independently recompute principal findings

Write or extend an independent numerical audit that reconstructs principal results from raw data without merely importing the report's aggregation function.

Verify:

- Robust completion.
- Operational objectives.
- Matched subsets.
- Exact gaps.
- Wins/ties/losses.
- Planning-time reductions.
- Bound-pruning counts.
- Candidate-set equality.
- Deadline counts.
- Runtime comparisons.
- Statistical intervals where reproducible.

Cross-check the generated tables and claim manifest.

Record discrepancies.

Fix genuine errors and rerun affected verification.

---

## 139. Audit the executive summary

The final executive summary must include:

- Strongest positive computational result.
- Strongest operational result.
- Relevant exact coverage.
- Mean and median deliberation outcome.
- Wins/ties/losses where relevant.
- Strongest unfavorable baseline.
- Larger-workload limitations.
- Actual runtime behavior.
- Real-tool status.
- Novelty limitations.

Do not repeat the previous problem of highlighting favorable means while omitting unfavorable distributions and stronger cheap competitors.

---

## 140. Completion lock

Do not label the offline research COMPLETED while any mandatory offline ledger entry remains unresolved.

The final verifier should check required artifacts and coverage.

If a requirement genuinely cannot be completed, distinguish:

- External authorization blocker.
- Computational-resource blocker.
- Incorrect or infeasible scientific assumption.
- Missing historical evidence.
- Implementation failure.

A negative scientific finding is not a missing requirement if the corresponding investigation is complete.

Do not disguise a skipped task as a negative finding.

---

# PART XXIX — FINAL EXECUTION PRIORITIES

## 141. Priority order

### Priority 0 — Validity and completion tracking

- Freeze source.
- Reproduce previous results.
- Create acceptance ledger.
- Correct development documentation.
- Preserve historical preregistration limitations.

### Priority 1 — Scientific contribution

- Strong generic baselines.
- Published-method adaptations.
- Projected future-cost admission.
- Obligation-specific bound validation.
- Component ablations.

### Priority 2 — Performance refinement

- Certified skipping.
- Anytime incumbent retention.
- Selective planning.
- Larger-workload diagnostics.
- Bounded trial and error.

### Priority 3 — Confirmatory evaluation

- Freeze selected method.
- Freeze preregistration.
- Execute complete new populations.
- Complete robustness, sensitivity, timing, and planning-cost studies.

### Priority 4 — Production validation

- Actual local runtime.
- Strongest cheap comparator.
- Comparative fidelity.
- Real-tool preflight and authorized execution where available.

### Priority 5 — Publication package

- Complete figures and tables.
- Theory notes.
- Literature matrix.
- Claim manifest.
- Final report.
- Full verification.
- Isolated reproduction.
- Independent completion audit.

Do not spend the first half of the task on optional architecture development.

---

## 142. Deadline-aware execution

The intended target is ICAPS 2027.

Verify the current official dates and available project resources.

Run independent CPU experiment groups concurrently where this does not contaminate timing measurements.

Use separate controlled allocations for benchmark timing.

Use checkpointed execution so long experiments can resume safely.

Do not claim that scientific work will necessarily succeed within a specific time.

If the deadline is incompatible with scientifically valid completion, report that honestly rather than reducing standards or manipulating evidence.

---

# PART XXX — NON-NEGOTIABLE RESTRICTIONS

## 143. Do not repeat previous failures

Do not:

- Skip mandatory documentation.
- Treat a pilot selection file as complete preregistration.
- Backdate reconstructed research logs.
- Silently reduce benchmark populations.
- Omit a required baseline.
- Use a shorter deadline as the sole selective-planning mechanism.
- Report objective sensitivity without reoptimization where required.
- Omit previous mixed-workload replay.
- Ignore larger-workload deadline failures.
- Omit unfavorable runtime comparisons.
- Produce a claim manifest missing required fields.
- Package source without the environment specification.
- Claim isolated advisor reproduction without running it.
- Mark the study complete based on a passing core algorithm.

---

## 144. Scientific restrictions

Do not:

- Invent results.
- Invent statistical significance.
- Invent literature claims.
- Invent proofs.
- Treat an established optimization principle as an original invention.
- Hide equivalence to a published method.
- Deliberately weaken baselines.
- Confuse weighted objectives with physical latency.
- Confuse computational savings with operational savings.
- Compare different action spaces as though identical.
- Use hidden future information.
- Claim losslessness under arbitrary deadline interruptions.
- Treat a fixed portfolio as an exhaustive reference.
- Claim exact values for incomplete searches.
- Attribute ordinary mandatory scheduling gains entirely to speculation.
- Treat synthetic fixture execution as real-tool inference.
- Claim a completion guarantee outside the declared supported obligations.
- Select a confirmatory population based on favorable method outcomes.
- Tune on final held-out data.

---

## 145. Engineering and resource restrictions

Do not:

- Replace the existing scheduler unnecessarily.
- Replace the model architecture.
- Introduce unrelated learning methods.
- Develop unnecessary Studio features.
- Create a new disconnected runtime.
- Refund irreversible physical charges.
- Expose private evidence before valid adoption.
- Perform expensive planning under the ledger lock.
- Execute stale decisions without revalidation.
- Launch unauthorized GPU or tool-service workloads.
- Discard existing user work.
- Overwrite historical evidence.
- Commit or push without explicit permission.

---

# PART XXXI — REQUIRED FINAL RESPONSE

## 146. Final response format

At the end, return the following explicitly.

```text
OFFLINE IMPLEMENTATION AND RESEARCH COMPLETION:
    COMPLETED / NOT COMPLETED

MANDATORY REQUIREMENTS:
    Total:
    Passed:
    Failed:
    Blocked:

SCIENTIFIC CONTRIBUTION:
    Algorithmic / Empirical / Engineering / Unsupported

FINAL SELECTED METHOD:
    ...

STRONGEST DIFFERENTIATED CONTRIBUTION:
    ...

OBLIGATION-SPECIFIC BOUND RESULT:
    ...

STRONGEST GENERIC BASELINE COMPARISON:
    ...

STRONGEST LITERATURE-DERIVED COMPARISON:
    ...

AFFORDABILITY AND CORRECTNESS:
    ...

EXACT-REFERENCE COVERAGE:
    ...

COMPUTATIONAL PERFORMANCE:
    ...

OPERATIONAL PERFORMANCE:
    ...

DELIBERATION-INCLUDED PERFORMANCE:
    ...

SELECTIVE AND ANYTIME PERFORMANCE:
    ...

LARGER-WORKLOAD PERFORMANCE:
    ...

PRODUCTION RUNTIME:
    ...

NEGATIVE RESULTS:
    ...

REAL-TOOL EXECUTION:
    ...

NOVELTY ASSESSMENT:
    ...

ICAPS SHORT-PAPER READINESS:
    ...

ICAPS LONG-PAPER READINESS:
    ...

REMAINING EXTERNAL BLOCKERS:
    ...
```

Follow this with:

1. Complete explanation of what was implemented.
2. Final scientific contribution.
3. All important results.
4. All significant negative results.
5. Development attempts and rejected methods.
6. Strongest prior-work comparisons.
7. Mathematical guarantees and limitations.
8. Statistical results.
9. Production evidence.
10. All mandatory requirement statuses.
11. Verification results.
12. Exact commands to reproduce every principal experiment.
13. Final report location.
14. Publication figure and table locations.
15. Source and evidence archive locations.
16. Archive checksums.
17. Final publication-readiness recommendation.

Do not provide only changed-file names.

---

# FINAL EXECUTION INSTRUCTION

The previous implementation made important progress.

It established that structured rollout can preserve conventional shielded rollout decisions while reducing computation. However, it left multiple mandatory research and delivery requirements incomplete.

Independent investigation further established that:

1. Small-case planning improvements primarily originate from continuation-bound pruning.
2. Incremental feasibility pruning is particularly valuable in wide, tightly constrained candidate spaces.
3. Scenario-specific mandatory-charge unions appear to provide useful additional pruning beyond critical-path-plus-paid-charge bounds.
4. Ordinary scheduling accounts for a substantial portion of the operational rollout improvement.
5. Planning overhead still makes many easy instances slower.
6. The strongest inexpensive historical heuristic remains competitive in actual fixtures.
7. Larger workloads frequently encounter planning deadlines.
8. A stronger generic and published-method comparison is necessary.
9. Existing historical preregistration and development documentation cannot support every previously claimed safeguard.
10. The complete publication evidence package has not yet been delivered.

Your mission is to resolve these issues.

Start by preserving the current implementation and constructing the mandatory requirements ledger.

Then establish stronger matched baselines.

Verify the specific contribution of obligation-aware mandatory-charge bounds.

Investigate certified skipping, selective planning, and anytime incumbent retention.

Conduct bounded, scientifically justified trial and error.

Retain only methods supported by development evidence.

Freeze a new genuinely preregistered evaluation.

Execute all mandatory confirmatory experiments.

Complete the missing historical replay, timing-information investigation, objective sensitivity, robustness, Monte Carlo study, and larger-workload evaluation.

Validate the method through the actual production scheduler and shared budget ledger.

Complete every required test, document, figure, table, script, claim record, environment artifact, and source archive.

Perform the final independent numerical audit.

Execute the isolated advisor demonstration.

Verify the complete acceptance ledger before declaring the offline study complete.

The final goal is a coherent research contribution suitable for serious consideration at ICAPS, not another collection of optimizations.

The central claim should concern whether declared irreversible conditional obligations provide meaningful computational structure for bounded stochastic rollout.

If the claim is supported, demonstrate exactly how, where, and why.

If stronger comparisons reveal that the method is equivalent to existing techniques, identify the remaining empirical or theoretical contribution.

If the desired novelty is not supported, finish the full investigation and report that conclusion.

Do not stop after implementing the core algorithm.

Do not stop after passing the test suite.

Do not stop after obtaining one favorable result.

**Complete the implementation, complete the experiments, complete the scientific analysis, complete the verification, and complete the publication evidence package.**

**The final delivered research must be auditable, reproducible, scientifically honest, and defensible before a skeptical ICAPS program committee.**