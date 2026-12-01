# PARSEC-VL — Certified Optimization Headroom and Certificate-Guided Recoverable Speculative Scheduling

## Complete Research Implementation, Investigation, Trial-and-Error Development, Experimental Evaluation, and Publication-Readiness Specification

**Project:** PARSEC-VL — Parallel Adaptive Reasoning with Speculative Execution and Constrained Tool Budgets

**Research domain:** Automated planning and scheduling, contingent execution, stochastic optimization, speculative scheduling, irreversible resource budgets, nonanticipative planning, recoverable robustness, and parallel computing.

**Target conference:** International Conference on Automated Planning and Scheduling — ICAPS 2027.

**Repository:**

```text
/home/ai5377/BITE-harness
```

Expected current research branch:

```text
icaps_27
```

Historical parallel computing branch:

```text
proj654
```

Verify the actual repository location, branch, working-tree state, and available artifacts before editing anything.

---

# PART I — YOUR ROLE, MISSION, AND WORKING PRINCIPLES

## 1. Your role

Act as a senior research scientist and research software engineer specializing in:

- Automated planning and scheduling.
- Contingent and partially observable planning.
- Stochastic resource-constrained project scheduling.
- Recoverable robust optimization.
- Nonanticipative policies.
- Constraint programming and mathematical optimization.
- AND–OR search and policy verification.
- Rollout and approximate dynamic programming.
- Speculative execution.
- Parallel computing.
- Multi-agent resource coordination.
- Experimental methodology.
- Research reproducibility.

You are joining an existing, mature research project.

Assume that you have no reliable previous conversational context. This specification provides the essential background, but you must inspect the actual repository, documents, archived experiments, and source implementations to reconstruct the precise current state.

Do not treat this assignment as a greenfield software project.

Substantial infrastructure already exists, including exact solvers, conditional scheduling, budget protection, rollout algorithms, production integration, experimental runners, and publication evidence.

Your responsibility is to identify and complete the next meaningful scientific contribution while preserving everything already established.

---

## 2. Overall research mission

The previous research established a technically mature conditional speculative scheduling framework.

However, the intended algorithmic contribution concerning obligation-aware rollout bounds was not supported against the strongest generic comparator.

The latest independent research review identified two important opportunities.

### Track A — Immediate ICAPS empirical contribution

Investigate and establish the achievable and certified optimization headroom of inexpensive protected scheduling policies.

The central question is:

> Once irreversible future affordability is protected, how much useful scheduling improvement remains, and when is additional planning computation worthwhile?

This investigation must complete the remaining scientific audit of the existing fixed-obligation methodology.

### Track D — Differentiated future methodology

Extend the problem from fixed mandatory obligations to alternative fulfillment routes and eventually multiple concurrent declarations sharing irreversible budgets.

The central question is:

> Can reusable, observation-consistent recovery certificates preserve robust nonanticipative viability during repeated irreversible speculative admission, without solving the entire recovery-planning problem after every decision?

Track D is the preferred candidate for a stronger algorithmic contribution.

However, its novelty, correctness, and practical value are research hypotheses that must be tested.

---

## 3. Final provisional research titles

### Immediate empirical paper

**Feasibility, Headroom, and Deliberation in Budget-Constrained Speculative Scheduling**

If low optimization headroom is conclusively established, an alternative title is:

**Admission Before Optimization: Speculative Scheduling of Conditional Tool Graphs under Irreversible Budgets**

### New methodology paper

**Certificate-Guided Recoverable Speculative Scheduling with Alternative Fulfillment and Shared Irreversible Budgets**

These are provisional research directions.

Do not force the final results to match either title if the evidence supports a different conclusion.

---

## 4. Mandatory execution order

Follow this order.

### Stage 0

Recover project context, preserve source, verify historical evidence, and create acceptance and development ledgers.

### Stage 1

Complete Track A's certified headroom and scientific validity audit.

### Stage 2

Produce an immutable, reproducible publication evidence snapshot for the existing empirical research.

### Stage 3

Investigate Track D's closest literature and mathematical feasibility.

### Stage 4

Implement and validate the smallest alternative-fulfillment extension.

### Stage 5

Investigate progressive nonanticipative recovery certificates.

### Stage 6

Investigate multiple concurrent declarations and shared budgets if the preceding stages establish sufficient value.

### Stage 7

Select one coherent differentiated method, freeze a new evaluation, and complete confirmatory experiments.

### Stage 8

Complete integration, verification, reports, reproducibility scripts, and publication evidence.

Track A and Track D must remain scientifically distinguishable.

Do not overwrite or destabilize the completed fixed-obligation research while developing the new methodology.

---

## 5. Meaning of full completion

For each mandatory research requirement, distinguish:

```text
IMPLEMENTED
EXECUTED
VERIFIED
SCIENTIFICALLY SUPPORTED
```

These are different states.

A proposed method may be correctly implemented and fully evaluated but fail to improve the strongest comparator.

That is a completed negative scientific result.

It is not permission to invent improvements or hide unfavorable evidence.

Full completion requires:

- Completed implementations where required.
- Executed experiments.
- Verified raw results.
- Correct mathematical interpretation.
- Traceable evidence.
- Reproducibility commands.
- Explicit acceptance status.
- A final report.

An unexecuted experiment is not a negative finding.

A missing document is not a completed requirement.

A passing test suite is not proof of novelty.

A positive mean is not proof of practical usefulness.

---

## 6. Trial-and-error research requirement

Do not stop after the first implementation attempt.

The objective is to investigate the research problem seriously, identify why approaches succeed or fail, correct errors, and develop the strongest scientifically defensible method.

For every significant attempt:

1. Identify the observed limitation.
2. Formulate a specific hypothesis.
3. Implement the smallest relevant change.
4. Validate mathematical and implementation correctness.
5. Execute controlled development experiments.
6. Inspect failures and counterexamples.
7. Compare against the strongest appropriate baseline.
8. Determine whether the result reflects a real algorithmic improvement, ordinary implementation optimization, or measurement noise.
9. Retain, modify, or reject the approach.
10. Record the complete outcome.

If an implementation fails:

- Diagnose the root cause.
- Produce a minimal reproducer.
- Correct the error.
- Add a regression test.
- Rerun the affected experiments.
- Verify the correction independently.

Do not repeatedly rerun an unchanged failing command without investigating its failure.

Do not weaken correctness requirements merely to obtain passing tests.

Do not remove difficult benchmark cases merely because the method performs poorly.

---

## 7. Limits on trial and error

The instruction to investigate until the research objective is addressed does not authorize indefinite experimentation or tuning on final evaluation data.

Use bounded research iterations.

For each major methodological candidate, begin with approximately two or three substantive development attempts.

Continue beyond that only when:

- A concrete limitation has been identified.
- A plausible correction exists.
- Development evidence justifies the additional effort.
- The investigation remains within authorized computational resources.

If a proposed contribution is already known, mathematically equivalent to a strong baseline, or repeatedly ineffective, document that result and move to a better justified candidate.

If every reasonable candidate fails, complete the scientific report explaining why.

Never manufacture a novel contribution by renaming existing methods.

---

# PART II — COMPLETE PARSEC-VL BACKGROUND

## 8. Original project

PARSEC-VL extends OpenVLHarness.

The original system supports tool-augmented visual-language investigations involving:

- Coordinator and worker agents.
- Actor-specific memory.
- Visual grounding.
- OCR.
- Zoom and image cropping.
- Depth estimation.
- Shared computational resources.
- Global tool-call budgets.
- Per-actor budgets.

The original research investigated three main mechanisms.

### Dependency-aware parallel execution

Authorized operations are represented using dependency graphs.

Independent operations can execute concurrently.

Dependent operations wait until their required inputs are available.

### Stochastic strategy evaluation

Alternative execution plans are evaluated using:

- Monte Carlo simulation.
- Sequential evaluation.
- Multicore evaluation.
- Persistent process pools.
- Adaptive rollout counts.
- Planning deadlines.
- Heuristic planning gates.

### Selective speculative execution

Some authorized operations may execute before the system knows whether their results will be needed.

Speculative evidence remains isolated until valid adoption.

Reusable completed operations can be adopted without another physical invocation.

Operations that have physically started retain their irreversible charge, even if their results are subsequently discarded.

These mechanisms should remain the foundation of PARSEC-VL.

---

## 9. Historical execution modes

| Mode | Description |
|---|---|
| OFF | Original harness execution |
| E0 | Sequential FIFO scheduling |
| E1 | Parallel FIFO scheduling |
| E2 | Critical-path scheduling |
| E3 | Evaluated action plans |
| E4 | Fixed-width speculative execution |
| E5 | Selective speculation and bounded replanning |

Historical E5 performance profiles include:

```text
baseline
optimized
further
```

The newer ICAPS research adds a host-declared conditional execution contract.

This conditional executor is not identical to the original model-facing E5 protocol.

Preserve this distinction in source code, experiments, documentation, and claims.

---

## 10. Important historical performance findings

Previous investigations reported approximately:

| Experiment | Result |
|---|---:|
| Independent waiting-task concurrency | 28.48× at 32 workers |
| Fixed visual-tool DAG acceleration | 1.30–1.31× |
| Warm multicore Monte Carlo scaling | 12–12.5× at 16 processes |
| Optimized four-worker E5 fixtures | 14.2–19.2% improvement |
| Further one-worker fixture improvement | 7.0–8.1% |
| Grounding-to-crop enqueue delay | 424 ms → 1.7 ms |
| Associated evidence-ready time | 724 ms → 680 ms |

These results come from different controlled experiments.

Do not combine them into a single overall speedup.

Do not interpret waiting-task concurrency as CPU computation acceleration.

Do not interpret Monte Carlo scaling as end-to-end visual-agent acceleration.

---

## 11. Historical actual visual-model results

A previously explicitly prompted Qwen investigation correctly answered `EXIT 42` and performed four actual visual-tool operations, with overlapping execution intervals.

However, natural adoption of the declared planning interface remained weak.

A matched 12-task counting investigation reported approximately:

| Metric | OFF | Optimized E5 | Further E5 |
|---|---:|---:|---:|
| Mean latency | 6.856 s | 6.718 s | 6.882 s |
| Exact answers | 5/12 | 6/12 | 6/12 |
| Declared action plans | 0 | 0 | 0 |

There was no established broad real-agent latency improvement.

The current scheduling research concerns already-authorized conditional investigations.

It does not solve natural model generation of correct conditional plans.

Preserve this claim boundary.

---

# PART III — PREVIOUS ICAPS RESEARCH AND ITS LIMITATIONS

## 12. Exact nonanticipative scheduling

The first ICAPS investigation introduced exact reference solvers for finite conditional scheduling problems.

The model includes:

- Finite operation DAGs.
- Explicit supported worlds.
- Observable conditional guards.
- Renewable resource capacities.
- Nonrenewable irreversible costs.
- Shared and actor-specific budgets.
- Reusable operation identities.
- Completion-event decision epochs.

A significant negative finding was that historical E5 reached the exact operational objective on all 24 matched simple fixed-lead fallback problems.

Its initial planning decision cost approximately 27.63 ms.

Reversing its outcome prior increased mean operational objective by approximately 162.29 ms.

This showed that:

- Some scheduling classes are already easy for inexpensive existing policies.
- Better optimization does not automatically improve already-optimal decisions.
- Probability model error may dominate residual search error.

These findings motivate the new headroom investigation.

---

## 13. Conditional affordability

The project subsequently established that an immediate budget cap can permit speculative work that makes future mandatory obligations unaffordable.

Consider three remaining budget units.

Two possible worlds have the following mandatory work:

```text
World A:
    A1 → A2

World B:
    B1 → B2 → B3
```

Each operation costs one unit.

Starting A1 speculatively can make World B impossible to complete within budget.

Starting B1 early remains affordable in both worlds:

- In World A, B1 is unnecessary, but A1 and A2 still fit.
- In World B, B1 is reusable, so only B2 and B3 remain.

The project introduced scenario-wise affordability protection.

Historical robust-completion results included:

| Study | Legacy-inspired | Protected |
|---|---:|---:|
| First held-out population | 66/80 | 80/80 |
| Continuation population | 73/108 | 108/108 |
| Later 96-case population | 81/96 | 96/96 |
| Final 240-case population | 208/240 | 240/240 |

These are results from designed experimental populations, not real-world prevalence estimates.

---

## 14. Existing affordability characterization

Let:

- \(P\) be already-paid operation identities.
- \(A\) be a proposed batch of previously unpaid operations.
- \(M_\omega\) be the mandatory operation set for possible world \(\omega\).
- \(S\) be the currently compatible supported worlds.
- \(B_j\) be budget coordinate \(j\).
- \(c_j(X)\) be the additive cost of an operation set against coordinate \(j\).

Define:

\[
\sigma_{\omega,j}
=
B_j-c_j(P\cup M_\omega)
\]

and:

\[
\Delta_{\omega,j}(A)
=
c_j(A\setminus M_\omega).
\]

The proposed batch preserves declared affordability exactly when:

\[
\Delta_{\omega,j}(A)
\leq
\sigma_{\omega,j}
\]

for every compatible world and every budget coordinate.

The equivalent direct form is:

\[
c_j(P\cup A\cup M_\omega)
\leq B_j.
\]

This characterization assumes:

- Fixed mandatory sets.
- Nonnegative additive costs.
- Valid operation identity and reuse.
- Irreversible expenditure.
- Correct supported worlds.
- Previously unpaid candidate operations.

The production ledger additionally handles pending reservations and external usage.

---

## 15. Affordability is not automatically completion

A previous independent reviewer identified an important formal distinction.

Affordability concerns whether declared required costs fit.

Robust operational completion additionally requires:

- Information closure.
- Dependency closure.
- Legal observation acquisition.
- Progress.
- Valid artifact availability.
- Eventual resource availability.
- Successful required operations under the supported execution semantics.
- No omitted mandatory expenditure.
- Appropriate termination conditions.

The existing production executor reportedly requires:

- All declared worlds to specify probe outcomes.
- Probe operations to be unguarded.
- Conditional guards to reference declared probes.
- Required operations to include their dependencies.

Consequently, the current production contract already prevents some information-closure failures.

Verify that behavior directly.

Do not silently assume that all synthetic and exact-reference models enforce equivalent conditions.

---

## 16. Structured shielded rollout

The project next implemented conventional and computationally structured rollout.

The method:

1. Constructs feasible dispatch batches.
2. Protects scenario-specific affordability.
3. Establishes a protected base continuation.
4. Uses valid lower bounds to eliminate unpromising candidates.
5. Uses partial-world termination.
6. Revalidates the selected batch atomically.
7. Retains completed improving incumbents at planning deadlines.

On the previous 96-case study:

- Conventional and structured rollout obtained identical operational objectives.
- Mean root planning time decreased from approximately 18.12 to 11.96 ms.
- The reported reduction was approximately 34%.
- Independent interleaved timing measured approximately 22% reduction.
- An independent audit checked 776 policy-reachable decision states.

However, the stronger subsequent publication study demonstrated that the specific obligation-aware bound is algebraically equivalent to a competent generic future-cost bound.

This equivalence is central to the current research decision.

---

# PART IV — LATEST COMPLETED PUBLICATION STUDY

## 17. Existing artifact locations

Inspect the latest research delivery.

Expected result directory:

```text
outputs/parsec_vl/icaps2027-publication/final/
```

Important documents:

```text
docs/ICAPS2027_PUBLICATION_RESEARCH_REPORT.md

docs/icaps2027/final/REQUIREMENTS_ACCEPTANCE.md
docs/icaps2027/final/requirements_acceptance.json
docs/icaps2027/final/PREREGISTRATION.md
docs/icaps2027/final/DEVELOPMENT_LOG.md
docs/icaps2027/final/PUBLICATION_REPRODUCIBILITY.md
docs/icaps2027/final/PUBLICATION_METHOD_CARDS.md
```

Important evidence:

```text
outputs/parsec_vl/icaps2027-publication/final/preregistration.json
outputs/parsec_vl/icaps2027-publication/final/independent-audit.json
outputs/parsec_vl/icaps2027-publication/final/state-equivalence.json
outputs/parsec_vl/icaps2027-publication/final/publication/TABLES.md
```

Delivery:

```text
delivery/source.zip
delivery/research-evidence.tar.gz
delivery/review-evidence.zip
delivery/SHA256SUMS
delivery/environment.json
```

Verify actual file locations.

If a historical artifact cannot be recovered, explicitly record that limitation.

---

## 18. Important source files

Expected relevant modules include:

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

Existing scripts include:

```text
scripts/run_icaps_publication.sh
scripts/accept_icaps_publication.py
scripts/icaps_publication_state_audit.py
scripts/render_icaps_publication_tables.py
scripts/package_icaps_publication.py
scripts/reproduce_icaps_publication.sh
scripts/icaps_publication_demo.py
scripts/icaps_real_visual.py
```

Locate any additional publication-study modules and generated experiment files.

Do not create duplicate functionality before understanding what already exists.

---

## 19. Latest research completion status

The latest implementation reported:

```text
Mandatory offline ledger entries: 164
Passing ledger entries:           164
Optional deferred capability:       1
External experiment pending:        1
```

The full regression transcript reports:

```text
922 passing tests
451 passing subtests
```

An independent audit verified:

- Five delivery checksums.
- 154 preregistered source fingerprints.
- 12 manifest hashes.
- Original development result identity.
- The complete archived 12-tier verifier.
- Central results from raw records.
- 44 targeted tests.
- State-equivalence verification.
- A fresh smoke reproduction.

Important qualification:

The acceptance ledger groups numerous requirements under shared evidence artifacts. Some PASS entries establish artifact presence rather than independently testing each scientific requirement.

Do not use the ledger count as scientific evidence.

---

## 20. Latest benchmark populations

| Population | Count |
|---|---:|
| Historical analytical validation | 41 |
| New analytical validation | 20 |
| Development | 60 |
| Primary frozen evaluation | 240 |
| Larger workloads | 60 |
| Candidate-generation profiles | 48 |
| Timing-information diagnostics | 24 |
| Robustness | 48 |
| Objective sensitivity | 48 |
| Monte Carlo study | 144 recorded runs |
| Earlier larger-workload cohorts | 36 + 36 |

The 240 primary instances represent approximately 20 structural templates with 12 parameterizations per template, according to an independent signature analysis.

The primary production evaluation contains 18 configurations representing 12 declared graph signatures.

A separate six-graph supplement expands identified structural coverage to 18.

Preserve these distinctions.

---

## 21. Latest computational results

| Bound | World continuation evaluations |
|---|---:|
| No objective bound | 31,596 |
| Paid charges only | 29,421 |
| Mandatory charges only | 28,902 |
| Critical path + paid charges | 23,823 |
| Critical path + mandatory charges | 17,304 |
| Strong generic resource + unavoidable costs | 12,561 |
| Specialized resource + unavoidable costs | 12,561 |

Adding mandatory-charge information to a critical-path-plus-paid-charge bound reduced continuation work by 27.4%.

Across 720 repeated root comparisons, the completed selected batches and scores matched.

However, the generic and specialized strongest bounds are algebraically equivalent:

\[
c(P\cup A\cup M_\omega)
=
c(P\cup A)
+
c(M_\omega\setminus(P\cup A)).
\]

Mean recorded root times:

| Method | Computation |
|---|---:|
| Critical path + paid charges | 10.821 ms |
| Critical path + mandatory charges | 8.575 ms |
| Strong generic bound | 6.156 ms |
| Specialized equivalent bound | 6.691 ms |

There is no established wall-clock advantage of the specialized method over the strongest generic comparator.

**Do not continue treating this bound as the principal algorithmic novelty.**

---

## 22. Latest admission results

| Admission method | Robust completion |
|---|---:|
| Hard cap | 208/240 |
| Ready-only protection | 208/240 |
| Projected future-cost adaptation | 215/240 |
| Summed obligations | 240/240 |
| Scenario-wise protection | 240/240 |

Proposal-level historical counts:

| Method | Unsafe admissions | Affordable rejections |
|---|---:|---:|
| Hard cap | 65 | 0 |
| Ready-only | 65 | 0 |
| Projected future cost | 35 | 0 |
| Summed obligations | 0 | 85 |
| Scenario-wise protection | 0 | 0 |

These proposal counts were collected along the different policies' own trajectories.

They are not yet a common matched proposal-classification experiment.

The projected-cost comparator is inspired by INTENT. It is not a reproduction of the original learned INTENT framework.

Track A must strengthen this comparison.

---

## 23. Latest operational results

| Metric | Protected base | Selected rollout |
|---|---:|---:|
| Robust completion | 240/240 | 240/240 |
| Mean operational objective | 4,779.561 ms | 4,708.110 ms |
| Operational improvement | — | 71.45 ms |
| Wins | — | 74 |
| Ties | — | 166 |
| Losses | — | 0 |

The primary abstract objective is:

\[
J(\pi)
=
\mathbb E[T_{\mathrm{evidence}}]
+
\lambda\mathbb E[C].
\]

The primary abstract charge penalty is 250 ms per charged unit.

Production fixtures use a separate matched penalty of 15 ms per physical call.

A weighted objective is not physical latency.

---

## 24. Latest deliberation results

After accounting for measured decision computation serially along modeled execution paths:

```text
Mean rollout improvement: 64.03 ms
Median improvement:       −1.96 ms
Wins:                           67
Losses:                        173
```

The previous independent analysis established:

- All 166 operational ties become losses.
- Seven previously beneficial cases also become losses.
- Approximately 96% of deliberation-inclusive losses originate from operational ties.

Mean serialized planning costs:

| Policy | Cost |
|---|---:|
| Protected base | 0.306 ms |
| Selected rollout | 7.728 ms |
| Additional rollout cost | 7.421 ms |

This suggests that the principal issue is often insufficient useful scheduling improvement, not large absolute planning expenditure.

---

## 25. Important new headroom result

A previous independent audit computed an instance-level hindsight selector.

For each workload, the selector chooses the better recorded deliberation-inclusive result between:

- Protected base.
- Selected rollout.

The observed mean improvements over base were:

| Method | Improvement |
|---|---:|
| Always selected rollout | 64.03 ms |
| Perfect hindsight policy selector | 66.98 ms |

The additional value of perfect instance-level switching between these two complete policies is only approximately:

```text
2.95 ms per workload
```

This is approximately 0.063% of the selected operational objective.

Reproduce this result from raw evidence.

Do not interpret it as a universal upper bound on decision-level adaptive metareasoning.

It bounds only the specified hindsight selection between two recorded complete policies.

---

## 26. Gain concentration

The previous audit also found:

| Highest-benefit fraction | Share of total operational improvement |
|---|---:|
| Top 10% of workloads | 68.43% |
| Top 20% | 93.07% |
| Top 30% | 99.98% |

Reproduce and investigate this concentration.

The important scientific question is which graph and information structures create the useful optimization opportunity.

---

## 27. Latest exact references

| Reference | Solved |
|---|---:|
| Root-only exact | 171/240 |
| Adopted-dependency exact | 133/240 |
| Private-dependency exact | 130/240 |
| Clairvoyant relaxation | 127/240 |

Adopted-reference coverage:

| Operations | Solved |
|---|---:|
| 4 | 48/48 |
| 5 | 48/48 |
| 6 | 32/48 |
| 8 | 5/48 |
| 10 | 0/48 |

The approximately 0.0385% selected rollout gap applies only to the 133 exact-solved adopted-reference instances.

Independent analysis of that same subset reported:

| Policy | Exactly optimal | Mean relative gap | Mean absolute gap |
|---|---:|---:|---:|
| Protected base | 117/133 | 0.520% | 19.83 ms |
| Historical lookahead | 103/133 | 0.934% | 35.59 ms |
| Evaluated fixed-list reference | 101/133 | 0.903% | 33.92 ms |
| Selected rollout | 131/133 | 0.0385% | 1.49 ms |

The cheap protected base is already optimal on approximately 88% of the exact-solved population.

However, that population is strongly selected toward smaller graphs.

The existing evidence does not establish that the cheap base is optimal on most of the complete 240-instance population.

The previous audit identified 118 primary cases with base optimality certificates when including one additional matching clairvoyant bound.

Verify this count.

---

## 28. Important warning about clairvoyant bounds

On 126 primary problems with both adopted nonanticipative and clairvoyant exact values, the previous audit reported:

```text
Mean adopted-minus-clairvoyant difference: 217.61 ms
Mean instance-relative difference:            5.81%
```

A perfectly solved clairvoyant relaxation may therefore be too loose to establish a small remaining nonanticipative optimization gap.

This matters for Track A.

Do not assume that solving per-world deterministic schedules automatically certifies negligible headroom.

---

## 29. Larger-workload results

The latest 60 larger workloads reported:

| Method | Mean operational objective |
|---|---:|
| Protected base | 13,123.27 ms |
| Generic bounded rollout | 13,021.21 ms |
| Protected fixed priority | 12,969.67 ms |
| Ungated anytime rollout | 12,968.24 ms |
| Selected method | 12,960.93 ms |

The selected method's mean serialized objective was 13,009.73 ms.

Its 8 ms planning cap produced:

- 217 base fallbacks.
- 66 retained improving incumbents.

All 60 completed robustly.

The remaining question is whether these problems are genuinely easy for the cheap policy or whether the planning deadline prevents discovery of better decisions.

Track A must resolve this as far as computationally possible.

---

## 30. Latest production results

The primary actual runtime fixtures reported:

| Policy | Completion | Evidence-ready mean |
|---|---:|---:|
| Legacy-inspired | 48/54 | Success-only timing requires separate treatment |
| Protected base | 54/54 | 246.27 ms |
| Historical lookahead | 54/54 | 247.01 ms |
| Structured rollout | 54/54 | 259.37 ms |
| Selected rollout | 54/54 | 261.88 ms |
| Conventional rollout | 54/54 | 266.06 ms |
| Wait/no speculation | 54/54 | 291.65 ms |

Historical lookahead and selected rollout use the same mean physical call count, approximately 3.67.

Selected rollout is 14.87 ms slower than historical lookahead, with a reported slowdown interval of 3.28–27.04 ms.

There is no established production latency acceleration.

---

## 31. Model-to-runtime fidelity

Previously reported:

| Metric | Result |
|---|---:|
| Completion agreement | 216/216 |
| Charge agreement | 215/216 |
| Initial dispatch agreement | 213/216 |
| Absolute evidence-time prediction error | 43.86 ms |
| Paired-difference absolute error | 25.58 ms |
| Direction/tie agreement | 5.6% |

The 5.6% result uses a 2 ms tie threshold.

A previous reviewer suggested this may largely reflect an inappropriate tie threshold relative to runtime variability.

That is a hypothesis, not an established fact.

Track A must measure identical-policy test–retest variability and recalibrate the fidelity analysis.

---

# PART V — INDEPENDENT REVIEW AND FINAL STRATEGIC DECISION

## 32. Previous proposed directions

The project considered:

### Direction A

Empirical analysis of affordability, scheduling, bounds, and deliberation.

### Direction B

Deliberation-aware contingent scheduling.

### Direction C

Additional structural computational pruning.

The latest review recommended a fourth direction.

### Direction D

Recoverable-robust speculative scheduling with alternative fulfillment and multiple shared-budget declarations.

---

## 33. Final decision

The research team has selected the following roadmap.

### Direction A

Proceed immediately.

Establish certified and achievable optimization headroom.

Complete the existing empirical paper investigation.

### Direction B

Suspend as a principal implementation objective.

Reconsider only if the new headroom audit establishes a meaningful optimization opportunity that current bounded planning cannot exploit.

### Direction C

Do not pursue generic computational pruning as a principal contribution.

Useful techniques may support other methods, but ordinary redundancy elimination, memoization, branch-and-bound, and symmetry reduction are not automatically novel.

### Direction D

Investigate as the preferred next algorithmic research direction.

However, revise the previous reviewer's proposed independent per-world witness method.

The stronger method must preserve nonanticipative recovery viability under progressive observations.

---

# PART VI — PHASE 0: PRESERVATION AND RESEARCH GOVERNANCE

## 34. Recover repository state

Before modifications, record:

```bash
pwd
git status --short
git branch --show-current
git rev-parse HEAD
```

Record:

- Source identity.
- Working-tree modifications.
- Historical archive identities.
- Python version.
- Dependencies.
- CPU architecture and affinity.
- Available memory.
- Process configuration.
- Relevant timing environment.
- Available external-service authorization.

Create a recoverable source snapshot.

Do not reset the repository.

Do not discard existing modifications.

Do not overwrite previous experiment outputs.

Do not commit or push without explicit permission.

---

## 35. Preserve the existing publication evidence

Verify the previous delivery using the documented commands, including where applicable:

```bash
bash scripts/run_icaps_publication.sh --verify \
    outputs/parsec_vl/icaps2027-publication/final
```

Reproduce the important headroom computations from raw records.

Do not rerun every expensive historical experiment unnecessarily.

Distinguish:

```text
DIRECTLY RERUN
RECOMPUTED FROM RAW RECORDS
VERIFIED FROM ARCHIVED ARTIFACTS
SOURCE INSPECTED
REPORTED ONLY
```

---

## 36. Create a substantive acceptance ledger

Create a new ledger for this investigation.

Suggested location:

```text
docs/icaps2027/headroom_recovery/REQUIREMENTS_ACCEPTANCE.md
docs/icaps2027/headroom_recovery/requirements_acceptance.json
```

Each requirement must include:

- Requirement ID.
- Research track.
- Description.
- Mandatory or conditional status.
- Implementation path.
- Verification command.
- Expected behavioral result.
- Actual result.
- Evidence path.
- Evidence hash.
- Acceptance criterion.
- Final disposition.

Do not automatically assign PASS merely because a related file exists.

Distinguish:

```text
ARTIFACT CHECK
BEHAVIORAL TEST
NUMERICAL VERIFICATION
MATHEMATICAL VALIDATION
EXPERIMENT COMPLETED
SCIENTIFIC HYPOTHESIS SUPPORTED
```

Use substantive checks for scientific and behavioral requirements.

---

## 37. Maintain a prospective development log

Create:

```text
docs/icaps2027/headroom_recovery/DEVELOPMENT_LOG.md
```

Record every significant new attempt prospectively.

Include:

- Attempt identifier.
- Research hypothesis.
- Starting limitation.
- Source identity.
- Experimental configuration.
- Development population.
- Baselines.
- Correctness results.
- Performance results.
- Negative cases.
- Retain/modify/reject decision.
- Reason.

Historical records reconstructed from existing evidence must be labeled as reconstructed.

Do not invent previous development activity.

---

# PART VII — TRACK A: CERTIFIED OPTIMIZATION HEADROOM

## 38. Track A research objective

The purpose is to determine whether the fixed-obligation scheduling problem has substantial remaining optimization opportunity.

We need to distinguish:

1. Cheap policies already being optimal.
2. Cheap policies being nearly optimal.
3. Existing rollout failing to discover available improvements.
4. Planning computation erasing available improvements.
5. Model error dominating residual optimization improvements.
6. Weak reference bounds preventing a reliable conclusion.

These outcomes require different future research directions.

---

## 39. Formal headroom definitions

Let:

\[
V^*(i)
=
\min_{\pi\in\Pi_{\mathrm{NA}}}J_i(\pi)
\]

be the optimal operational objective on problem \(i\), within the declared nonanticipative policy class.

For a feasible reference policy \(\pi_c\), define true headroom:

\[
H^*(i,\pi_c)
=
J_i(\pi_c)-V^*(i).
\]

When the exact optimum is unknown, use:

- \(L_i\): valid lower bound on \(V^*(i)\).
- \(U_i\): best verified feasible nonanticipative policy value.

Require:

\[
L_i
\leq
V^*(i)
\leq
U_i
\leq
J_i(\pi_c).
\]

The final inequality can be ensured by including \(\pi_c\) in the feasible policy portfolio.

Define:

\[
H_{\mathrm{achievable}}
=
J_i(\pi_c)-U_i
\]

and:

\[
H_{\mathrm{certified\ upper}}
=
J_i(\pi_c)-L_i.
\]

Then:

\[
H_{\mathrm{achievable}}
\leq
H^*
\leq
H_{\mathrm{certified\ upper}}.
\]

These quantities must remain separate throughout the research.

---

## 40. Do not confuse no discovered improvement with optimality

If an additional heuristic fails to improve a policy, that establishes only:

```text
No additional improvement was discovered by the evaluated methods.
```

It does not establish optimality.

A policy may be certified optimal when:

\[
J_i(\pi_c)=L_i
\]

within an explicitly justified numerical tolerance.

A policy may be certified near-optimal when its certified gap is below a prespecified meaningful threshold.

Report:

```text
EXACTLY CERTIFIED
NEAR-OPTIMAL CERTIFICATE
IMPROVEMENT DEMONSTRATED
NO IMPROVEMENT FOUND
REFERENCE TOO LOOSE
REFERENCE LIMIT REACHED
```

Do not merge these categories.

---

## 41. Correct deliberation ceilings

Let:

\[
D_i(\pi)
=
J_{i,\mathrm{ser}}(\pi)-J_i(\pi).
\]

This measures the serialized deliberation cost of the policy itself.

Distinguish it from the additional cost relative to another policy.

Under a matched operational model where any execution-and-deliberation policy is bounded below by the zero-deliberation optimum, a valid upper bound on possible improvement over the current serialized policy is:

\[
D_i(\pi)+J_i(\pi)-L_i.
\]

Do not use the mean exact gap on a solved subset to certify this quantity for unsolved cases.

Do not apply the ceiling to actual asynchronous runtime without establishing compatible information, timing, and execution semantics.

Planning may overlap physical execution, and computational actions may affect decision trajectories.

State the required assumptions explicitly.

---

## 42. Track A analysis protocol

Before computing new audit outcomes, freeze a separate analysis protocol.

Include:

- Existing source and data identities.
- Research questions.
- Planned comparisons.
- Definitions of meaningful headroom.
- Exact-reference matching rules.
- Lower-bound solver limits.
- Stronger offline policy limits.
- Exclusion rules.
- Treatment of solver limits.
- Statistical procedures.
- Negative controls.
- Interpretation rules.

The historical 240-instance population has already been inspected.

Do not describe it as new untouched confirmatory data.

The additional analysis can be prospectively specified relative to the new measurements, but it remains an extension of previously examined populations.

If fresh confirmatory problems are generated later, freeze them separately.

---

## 43. Suggested hypotheses

Investigate the following without assuming they are true.

### H-A1

Inexpensive protected policies have small certified or demonstrated optimization headroom on tractable fixed-obligation problems.

### H-A2

Meaningful improvement is concentrated in identifiable graph and information structures.

### H-A3

Larger workloads may reveal additional headroom when planning deadlines are relaxed.

### H-A4

Model-error regret may exceed residual search improvement on matched problems.

### H-A5

Many previously measured deliberation-related losses arise from operational ties rather than large planning expenditure.

### H-A6

The previous low comparative timing agreement may be partly explained by physical timing variability.

Prespecify meaningful thresholds using development evidence.

Suggested initial thresholds include:

- Certified headroom within 2% of the operational objective.
- Meaningful larger-workload improvement of approximately 3%.
- Explicit absolute millisecond-equivalent thresholds in addition to percentages.

These are research design suggestions, not ICAPS acceptance standards.

---

# PART VIII — TRACK A, EXPERIMENT 1: EXISTING-DATA HEADROOM ANALYSIS

## 44. Recover all principal raw records

Recover:

- 240 primary instances.
- 60 larger instances.
- Historical 96 and 108 populations.
- Both previous 36-case larger cohorts.
- Robustness population.
- Relevant production traces.

Verify source and manifest compatibility.

Do not combine objectives from different weights or capability classes.

---

## 45. Reproduce the independent findings

Recompute:

- 166 operational ties becoming losses.
- Seven operational wins becoming losses.
- 7.728 ms selected serialized decision cost.
- 0.306 ms base cost.
- 7.421 ms additional cost.
- 2.95 ms instance-level hindsight switching advantage.
- Gain concentration at top 10%, 20%, and 30%.
- Exact-solved cheap-policy gaps.
- Exactly optimal policy counts.
- 126-case adopted-versus-clairvoyant gap.

Explain any discrepancies using actual source, aggregation, tolerance, and record identities.

---

## 46. Compute a complete value ladder

For each eligible instance, compare:

```text
Serial mandatory scheduling
Parallel mandatory scheduling
Protected cheap scheduling
Protected speculation
Historical one-observation
Protected fixed priority
Conventional rollout
Strong generic bounded rollout
Selected anytime rollout
Best-known feasible offline policy
Matched exact optimum, where available
Valid lower bound
```

Not every historical record will contain every arm.

Use matched subsets and explicitly report coverage.

The ladder should separate:

- Value of ordinary parallelism.
- Value of speculation.
- Value of adaptivity.
- Value of stronger scheduling.
- Value of additional deliberation.
- Remaining unknown improvement.

Do not assume these effects are independent or additive.

---

## 47. Structural headroom analysis

Investigate relationships between scheduling improvement and:

- Graph size.
- Ready-set width.
- Number of compatible worlds.
- Actor count.
- Observation timing.
- Mandatory-set overlap.
- Shared prefixes.
- Renewable resource contention.
- Budget tightness.
- Number of feasible batches.
- Speculation opportunities.
- Critical-path structure.
- Operation-duration variability.

Use actual measured factor values.

Report results by:

- Workload.
- Template.
- Family.
- Graph-size stratum.

Do not train a complicated prediction system merely to explain the current benchmark.

Begin with interpretable summaries and controlled comparisons.

If regression or a small predictive model is useful, use development-only fitting and appropriate grouped validation.

---

## 48. Hindsight selector references

Compute separate hindsight references for:

1. Protected base versus selected rollout.
2. All designated cheap protected policies.
3. All available matched recorded policies.

Include each policy's own deliberation cost when evaluating total objectives.

Label them:

```text
INSTANCE-LEVEL HINDSIGHT SELECTOR
```

These are not implementable online policies.

Do not use them as evidence that a practical gate achieves the same results.

---

# PART IX — TRACK A, EXPERIMENT 2: CERTIFIED LOWER BOUNDS

## 49. Required coverage

Produce a valid lower-bound record for every one of:

```text
240 primary instances
60 larger instances
```

A valid analytical lower bound is acceptable where stronger solvers reach their limits.

However, record the tightness and limitations.

Do not silently omit unresolved instances.

---

## 50. Reference hierarchy

Use the following hierarchy.

### Level 1 — Analytical bounds

Reuse and validate existing:

- Critical-path lower bounds.
- Renewable resource-work lower bounds.
- Unavoidable charge bounds.
- Other valid existing scheduling relaxations.

### Level 2 — Clairvoyant deterministic optimization

For each supported world, relax nonanticipativity and solve a matched or explicitly relaxed deterministic scheduling problem.

### Level 3 — Partial-information relaxation

If necessary, retain selected shared decisions across indistinguishable worlds while relaxing later nonanticipativity.

### Level 4 — Exact nonanticipative references

Reuse the completed exact values and perform additional bounded solves where scientifically justified.

Do not begin a broad exact-solver optimization project.

---

## 51. Deterministic per-world scheduling model

Construct a valid deterministic reference using a suitable available solver.

Potential choices include:

- Constraint programming.
- CP-SAT.
- Mixed-integer linear programming.
- Independently validated exact enumeration for small instances.

Model:

- Required operation identities.
- Relevant precedence constraints.
- Renewable resource capacities.
- Worker capacity where applicable.
- Irreversible costs.
- Initial paid operations.
- Existing running work if analyzing non-root states.
- Evidence-ready objective.
- Valid operation reuse.

Document which restrictions are preserved and which are relaxed.

If a constraint is removed, demonstrate that removing it cannot raise the minimization optimum.

The reference must not inadvertently exclude valid nonanticipative schedules.

---

## 52. Solver-bound correctness

For minimization:

- A completed optimum is both a lower and upper bound.
- A best feasible schedule from an interrupted search is generally an upper bound on that subproblem's optimum.
- A solver-certified lower bound may be used as a lower bound.
- A timeout does not establish exact optimality.

If integer time scaling is needed, document how it affects the bound.

Do not round durations upward and then interpret the resulting objective automatically as a lower bound on the original problem.

Use sound conservative scaling or account explicitly for discretization error.

For stochastic durations, a deterministic problem evaluated at mean durations is not automatically a valid lower bound.

Use the existing deterministic world-duration semantics or a correctly justified stochastic relaxation.

---

## 53. Expected clairvoyant lower bound

For finite worlds with probabilities \(p_\omega\), form:

\[
L_{\mathrm{clairvoyant}}
=
\sum_{\omega\in S}p_\omega L_\omega,
\]

where every \(L_\omega\) is a valid lower bound on the corresponding relaxed deterministic optimum.

Require the same charge weighting and evidence-time convention.

The lower bound is valid because the relaxation grants additional information or removes constraints.

It does not establish that the clairvoyant policy is executable.

---

## 54. Validate every bound

Compare all new bounds against existing exact nonanticipative solutions.

Require:

\[
L_i\leq V^*(i).
\]

A violation must block use of that bound.

Investigate:

- Missing operations.
- Excess mandatory work.
- Incorrect observation assumptions.
- Duration rounding.
- Resource capacity mismatch.
- Wrong cost identities.
- Incorrect elapsed-time accounting.
- Private/adopted dependency mismatch.
- Objective mismatch.

Create dedicated analytical witnesses for every important bound construction.

Do not merely test that the solver returns a number.

---

## 55. Investigate information-relaxation looseness

The existing clairvoyant gap is approximately 5.81% on the jointly solved subset.

If that looseness prevents useful conclusions, investigate one targeted stronger relaxation.

For example:

- Require all scenarios sharing the same initial observation history to use a common initial decision.
- Relax future nonanticipativity after a specified event.
- Retain a bounded observation-prefix policy tree.

The resulting problem must remain a relaxation of the full nonanticipative policy class.

Validate its ordering against exact references.

If stronger relaxations are computationally impractical, retain the valid weaker bound and report that headroom remains uncertain.

Do not force a conclusion of low headroom.

---

# PART X — TRACK A, EXPERIMENT 3: STRONGER OFFLINE POLICIES

## 56. Purpose

Determine whether the current 8 ms deadline prevents the planner from discovering materially better schedules.

This is essential for the larger 60-instance population.

---

## 57. Required offline comparisons

Evaluate:

- Protected base.
- Historical lookahead.
- Protected fixed priority.
- Current selected anytime policy.
- Generously bounded one-step rollout.
- Completed one-step rollout where tractable.
- Stronger two-step rollout where tractable.

Include the existing cheap policies in the best-known feasible portfolio.

---

## 58. Two-step rollout correctness

A two-step rollout must not use hidden world identity when selecting future actions.

At observationally indistinguishable future states, decisions must be consistent.

Distinguish:

```text
NONANTICIPATIVE TWO-STEP ROLLOUT
CLAIRVOYANT LOOKAHEAD RELAXATION
```

Do not interpret the second as an achievable online policy.

Use independently checked small examples.

---

## 59. Tractability pilot

Before running larger workloads, conduct a small balanced pilot.

Measure:

- Candidate counts.
- Continuation state counts.
- Memory.
- Evaluation time.
- Incremental improvement.
- Timeout behavior.

Choose explicit computational limits.

Use checkpointing.

If unlimited evaluation is impractical, use a documented bounded version that always retains a verified feasible incumbent.

The best-known feasible result remains useful even when search is incomplete.

Do not claim completed exhaustive rollout when a limit was reached.

---

## 60. Interpret the outcome

### Small certified upper headroom

If valid lower bounds closely match cheap policies, further planning is unlikely to be useful in that regime.

### Large achievable headroom

If stronger feasible policies obtain meaningful improvement, identify the structural regime and investigate why the current planner misses it.

### Small achievable but large certified upper headroom

The experiment is inconclusive about true residual opportunity.

Report that distinction.

Do not automatically interpret failed search as a simple problem.

---

# PART XI — TRACK A, EXPERIMENT 4: MODEL ERROR VERSUS SEARCH BENEFIT

## 61. Matched comparison

The previous report compared:

- 71.45 ms mean rollout benefit on the primary population.
- 100.15 ms combined model-error regret on a robustness population.

Those aggregates come from different populations.

Perform a matched analysis on the same problems.

For instance \(i\), define:

\[
G_{\mathrm{search}}(i)
=
J_i(\pi_{\mathrm{base,correct}})
-
J_i(\pi_{\mathrm{strong,correct}})
\]

and:

\[
R_{\mathrm{model}}(i)
=
J_i(\pi_{\mathrm{strong,wrong}})
-
J_i(\pi_{\mathrm{strong,correct}}).
\]

Evaluate every policy using the same true environment distribution.

Perturb only its planning model.

---

## 62. Required model-error conditions

Reuse the existing robustness conditions, including:

- Correct prior.
- Mild prior perturbation.
- Moderate perturbation.
- Flat prior.
- Reversed prior.
- Incorrect correlations.
- Half-duration estimates.
- Double-duration estimates.
- Combined errors.

Preserve the true supported worlds when testing probability-model error.

Support omission is a different failure category.

Report:

- Paired search improvement.
- Paired model-error regret.
- Frequency of model-error regret exceeding search gain.
- Cheap-policy sensitivity.
- Strong-policy sensitivity.
- Operational objective distributions.
- Relevant safety outcomes.

Do not rely solely on ratios because search improvement may be zero.

---

## 63. Scientific implication

Investigate whether improvements in model quality would be more valuable than additional search in the evaluated regimes.

If supported, this strengthens the empirical research contribution.

Do not launch a new model-training project during Track A.

---

# PART XII — TRACK A, EXPERIMENT 5: FAIR ADMISSION COMPARISON

## 64. Closest projected-cost work

Review the relevant original INTENT paper:

**Budget-Constrained Agentic Large Language Models: Intention-Based Planning for Costly Tool Use**

```text
https://arxiv.org/html/2602.11541v1
```

Verify the actual method and risk-parameter semantics.

The original method contains a risk adjustment and learned intention-related predictions.

Our finite conditional scheduling comparator is an adaptation.

Do not claim that INTENT itself violates its hard spending cap.

The research question concerns preservation of every declared future mandatory continuation, which is stronger than immediate hard-cap compliance.

---

## 65. Required admission variants

Compare:

```text
Immediate hard cap
Ready-only protection
Expected future-cost admission
Risk-adjusted projected future-cost admission
Summed-obligation reservation
Exact scenario-wise affordability
```

Where possible, isolate admission differences by holding scheduling ranking constant.

---

## 66. Risk-parameter sweep

Investigate a prespecified parameter grid, for example:

```text
0.5
0.75
1.0
1.5
2.0
3.0
```

Verify the actual interpretation of the parameter before implementation.

Apply risk adjustment consistently to the documented remaining projected cost, not blindly to already-sunk expenditure.

Retain immediate-cap protection.

Select any preferred parameter using development evidence only.

Report the complete safety–permissiveness frontier.

Do not select the worst-performing parameter to make the proposed method appear superior.

---

## 67. Common matched proposal dataset

The historical proposal counts came from different execution trajectories.

Construct one common dataset of observable states and legal candidate proposals.

Include:

- States reached under cheap protected policies.
- States reached under stronger protected policies.
- Tight and loose budget regimes.
- Relevant actor-specific budget constraints.
- Different support sizes.
- High and low reuse.
- Valid waiting decisions where applicable.
- Both clearly safe and clearly unsafe candidates.

For small instances, enumerate candidate batches exhaustively when feasible.

For larger instances, prespecify a reproducible proposal-sampling procedure.

Every admission method must evaluate the same proposal at the same state.

Use the exact declared affordability condition as the ground truth for fixed-obligation affordability.

Do not confuse affordability labels with general nonanticipative viability labels in Track D.

---

## 68. Admission metrics

Measure:

- True safe admissions.
- Unsafe admissions.
- Safe proposals rejected.
- Rejection of genuinely unsafe proposals.
- Admission computation.
- Remaining scenario-specific slack.
- Trajectory-level robust completion.
- Scenario-weighted completion.
- Charged waste.
- Operational objective on mutually comparable completed populations.

An expectation-based rule may be more permissive but unsafe for some supported worlds.

A conservative rule may remain safe but reject useful work.

The exact scenario-wise rule should be evaluated against both dimensions.

---

## 69. Information closure validation

Verify the current abstract and production contracts enforce the information assumptions required for completion.

Construct the following counterexample:

```text
Budget: 1

World A requires a, cost 1.
World B requires b, cost 1.

Observation q costs 1 and is required to distinguish the worlds.
q is omitted from both mandatory sets.
```

Both declared obligation sets appear individually affordable.

But a robust execution cannot necessarily complete.

The current supported contract should either:

- Reject the malformed declaration.
- Include the observation operation in the obligations.
- Explicitly classify the result as affordability-only without a completion guarantee.

Add regression tests.

Verify dependency closure and progress separately.

---

# PART XIII — TRACK A, EXPERIMENT 6: RUNTIME REPEATABILITY AND FIDELITY

## 70. Purpose

Determine whether the previous 5.6% comparative timing agreement is a useful scientific finding or mainly a measurement artifact.

Do not assume that the existing paired-difference prediction error is identical to random timing noise.

---

## 71. Identical-policy test–retest

Use actual local runtime fixtures.

For each primary configuration:

- Execute the same policy in independently interleaved repetitions.
- Balance run order.
- Control warm-up.
- Preserve equivalent resource settings.
- Record CPU allocation.
- Avoid unrelated concurrent experiments during timing.

A reasonable starting design is five matched pairs per primary configuration.

Adjust based on observed repeatability using a documented development protocol.

The repeated fixture structure, not each repetition, is the principal independent structural unit.

---

## 72. Estimate the timing noise floor

Measure:

- Absolute paired differences.
- Signed paired differences.
- Median variability.
- Relevant upper quantiles.
- Warm-up drift.
- Order effects.
- Configuration-specific heterogeneity.

Prespecify how a practical tie tolerance will be determined.

Do not enlarge the tolerance after inspecting comparative agreement merely to improve the metric.

Where variability differs substantially between configurations, report both global and configuration-aware analyses.

---

## 73. Reevaluate timing fidelity

Compare:

- Original 2 ms threshold.
- Prespecified calibrated threshold.
- Directional agreement on resolvable differences.
- Fraction of cases classified as resolvable.
- Logical completion agreement.
- Charge agreement.
- Dispatch agreement.
- Systematic timing bias.
- Absolute and relative timing error.

If no meaningful comparative timing differences can be resolved, report that.

If systematic model bias remains, identify it as a limitation.

---

# PART XIV — TRACK A: VALIDATION, STATISTICS, AND DECISION

## 74. Required negative controls

Use valid controls.

### Single legal action

A problem with exactly one feasible decision at every state provides a genuine no-choice witness.

### No-speculation scheduling

A problem with several mandatory scheduling alternatives and no speculation can still have optimization headroom.

Do not expect zero rollout improvement automatically.

### Loose budgets

Admission rules should agree only when all relevant authorized proposals and reserved continuations fit under the tested definitions.

### Single deterministic world

A correctly matched clairvoyant reference should agree with the corresponding deterministic optimum.

### Identical-policy timing

Balanced same-policy repetitions should reveal the actual repeatability distribution.

Do not force a zero-noise assumption.

---

## 75. Statistical reporting

For every principal comparison report:

- Mean.
- Median.
- Quantiles.
- Absolute effect.
- Relative effect.
- Wins, ties, and losses.
- Coverage.
- Solver-limit counts.
- Relevant paired uncertainty.

Distinguish deterministic expected values from randomized timing measurements.

For the 240-instance population, account for the approximately 20 structural templates.

Use template-level or appropriately clustered sensitivity analyses.

Do not treat repeated parameterizations as unrelated graph samples when making structural generalization claims.

Do not claim prevalence in real deployments from designed synthetic populations.

---

## 76. Optional fresh explanatory benchmark

If Track A reveals a specific structural explanation, generate a small new population to test it.

Suggested design:

- Approximately 4–8 new structural templates.
- Approximately 48 parameterized instances.
- Deliberate variation of the hypothesized headroom driver.
- Matched negative controls.

Freeze the generator, hypotheses, policies, and analysis before inspecting results.

Do not generate additional cases merely to obtain a larger favorable sample.

---

## 77. Track A final decision categories

### Outcome A1 — Certified low headroom

Cheap policies are demonstrably optimal or near-optimal across a meaningful part of the evaluated class.

Proceed toward an admission-and-headroom empirical paper.

### Outcome A2 — Meaningful headroom at scale

Stronger offline methods discover useful improvements on larger problems.

Characterize that regime.

Reconsider deliberation-aware methods only if computation actually limits attainment of that improvement.

### Outcome A3 — Bounds too loose

The evaluated stronger policies find little improvement, but valid lower bounds do not rule out substantial residual opportunity.

Report limited demonstrated headroom rather than certified low headroom.

### Outcome A4 — Validity failure

Correct the reference, information, or admission problem before publication.

A scientifically meaningful empirical paper may emerge from any of A1–A3.

The research must not be designed to force A1.

---

# PART XV — TRACK A DELIVERABLES AND PUBLICATION SNAPSHOT

## 78. Required Track A outputs

Produce:

```text
docs/ICAPS2027_HEADROOM_RESEARCH_REPORT.md
docs/icaps2027/headroom_recovery/HEADROOM_REPRODUCIBILITY.md
docs/icaps2027/headroom_recovery/HEADROOM_ANALYSIS_PROTOCOL.md
```

Use a new output directory such as:

```text
outputs/parsec_vl/icaps2027-headroom/<run_id>/
```

Include:

- Source identity.
- Environment.
- Analysis protocol.
- Historical recomputation.
- Lower-bound records.
- Stronger offline policy records.
- Exact-subset comparisons.
- Matched model-error study.
- Admission risk sweep.
- Common proposal dataset.
- Runtime repeatability.
- Fidelity analysis.
- Structural analysis.
- Figures and tables.
- Raw records.
- Verification.
- Claim manifest.

---

## 79. Required Track A figures

Produce publication-quality figures showing:

1. Budget-starvation witness.
2. Certified versus achievable headroom intervals.
3. Cheap-policy quality on exact-solved cases.
4. Headroom distribution by graph size and template.
5. Concentration of scheduling improvement.
6. Planning cost versus useful operational gain.
7. Hindsight selector opportunity.
8. Model-error regret versus search improvement.
9. Admission safety–permissiveness frontier.
10. Runtime repeatability and comparative timing fidelity.

Generate figures directly from raw results.

Use appropriate units.

Do not label weighted objectives as milliseconds of physical latency.

---

## 80. Track A acceptance gate

Before beginning substantial Track D development:

- Complete the mandatory Track A analyses and experiments.
- Verify every mathematical bound used in its claims.
- Record remaining solver limits.
- Produce the final Track A report.
- Freeze a recoverable source-and-evidence package.
- Determine the empirical paper's supported scientific claims.
- Preserve all negative findings.

Track D must not alter this snapshot.

---

# PART XVI — TRACK D: THE NEW METHODOLOGICAL RESEARCH PROBLEM

## 81. Motivation

The existing fixed-obligation contract specifies one mandatory operation set for every possible world.

Once the world is known, the required work is largely predetermined.

That makes affordability computationally tractable and may explain why inexpensive policies perform well on many cases.

Real investigations, however, may admit alternative ways to satisfy a requirement.

For example, a valid sign-reading requirement might be fulfilled by:

```text
Route A:
    Full-image OCR

Route B:
    Grounding → Zoom → Crop OCR

Route C:
    Reuse validated existing crop → Enhanced OCR
```

These alternatives are illustrative.

A tool route must satisfy explicit evidence and applicability conditions.

Different tool outputs must not automatically be treated as interchangeable.

---

## 82. Core research question

The new problem asks:

> How can irreversible speculative expenditure be admitted while preserving an affordable, valid, observation-respecting recovery policy when future requirements admit alternative fulfillment routes?

The challenge is no longer merely calculating the cost of a predetermined mandatory set.

The scheduler must preserve enough future flexibility to choose a valid fulfillment route after appropriate observations become available.

The resulting problem may require nontrivial feasibility search.

---

## 83. Required staged expansion

Develop Track D in three stages.

### D1 — Alternative fulfillment after protected revelation

Single declaration.

Relevant world fully revealed before incompatible world-specific route choices are required.

### D2 — Progressive nonanticipative recoverability

Single declaration.

Observations arrive in stages, potentially after route-related choices.

Recovery certificates must encode common decisions across indistinguishable worlds.

### D3 — Multiple concurrent declarations

Multiple actor investigations.

Shared irreversible global budget, actor-specific constraints, and potentially correlated supported outcomes.

Do not implement all three simultaneously.

Each stage must have separate semantics, exact references, validation, baselines, and acceptance gates.

---

# PART XVII — TRACK D: LITERATURE AND NOVELTY GATE

## 84. Literature first

The previous research failed to establish algorithmic differentiation because a strong generic comparator was introduced too late.

Do not repeat this mistake.

Before substantial Track D implementation, investigate the closest actual formulations and algorithms.

The research contribution must not simply be:

- Strong contingent planning under a new name.
- Ordinary recoverable robustness.
- Generic solver warm starts.
- A conventional scenario-tree feasibility model.
- Standard policy-tree reuse.
- Incremental SAT solving without a meaningful specialization.
- Multi-mode scheduling with renamed resources.

---

## 85. Required literature areas

Investigate:

### Recoverable robust optimization

- Liebchen, Lübbecke, Möhring and Stiller, the concept of recoverable robustness.
- Büsing, Koster and Kutschka, recoverable robust knapsack with discrete scenarios.
- Relevant recoverable robust scheduling methods.

### Strong and contingent planning

- Strong planning under partial observability.
- AND–OR policy search.
- Strong versus strong-cyclic guarantees.
- Belief-state planning with resource constraints.
- Resource-constrained contingent planning.

### Multistage robust optimization

- Nonanticipative scenario-tree decisions.
- Adjustable robustness.
- Decision-dependent information discovery.
- Endogenous uncertainty.
- Progressive observation and adaptive recovery.

### Project scheduling

- Multi-mode resource-constrained project scheduling.
- Alternative activity chains.
- Flexible project structures.
- Renewable and nonrenewable resource combinations.
- Closed-loop stochastic scheduling.

### Incremental feasibility and safety

- Supervisory control.
- Safe-state admission.
- Viability-preserving controllers.
- Incremental SAT/SMT.
- Constraint reoptimization.
- Solver assumptions and reusable infeasibility certificates.
- Dynamic and incremental planning.

### Multi-agent planning

- Shared-resource coordination.
- Robust multi-agent task scheduling.
- Distributed or compositional resource guarantees.
- Reusable shared work.

---

## 86. Previously identified closest papers

Investigate the relevant full methods in:

### Yu, Wang and Chen

**Efficient Rollout Algorithms for Resource-Constrained Project Scheduling with a Flexible Project Structure and Uncertain Activity Durations**

```text
https://www.mdpi.com/2227-7390/13/9/1395
```

### INTENT

```text
https://arxiv.org/html/2602.11541v1
```

### TomasuLLM

```text
https://arxiv.org/html/2609.38201
```

### Speculative Actions

Locate and verify the relevant published version.

Also identify the closest classical and modern work involving decision-dependent information discovery and budgeted strong contingent planning.

Verify bibliographic identities.

Do not rely on a title or abstract to conclude that a capability is absent.

---

## 87. Literature method cards

For every principal comparison record:

- Bibliographic reference.
- Full-text access status.
- Problem formulation.
- Information structure.
- Renewable and nonrenewable resources.
- Alternative fulfillment semantics.
- Nonanticipativity constraints.
- Recovery representation.
- Incremental reuse.
- Safety guarantee.
- Computational complexity.
- Relevant algorithm.
- Relevant theorem or equation.
- Differences from PARSEC-VL.
- Possible mathematical equivalence.

Classify:

```text
FULL TEXT REVIEWED
PARTIAL TEXT REVIEWED
FULL TEXT UNAVAILABLE
UNRESOLVED OVERLAP
```

Do not claim exhaustive novelty from a limited search.

---

## 88. Novelty decision before development

Determine whether the proposed recovery-certificate mechanism is:

1. Already directly established.
2. A standard method applicable without modification.
3. A meaningful computational specialization.
4. A novel combination with nontrivial theoretical consequences.
5. An empirical research opportunity without algorithmic originality.

If an exact equivalent exists, use it as a baseline or revise the candidate contribution.

Do not hide the equivalence.

Track D may still be worth investigating because the new problem can contain meaningful scheduling headroom even when its basic feasibility machinery is established.

---

# PART XVIII — TRACK D: FORMAL ALTERNATIVE-FULFILLMENT MODEL

## 89. Formal problem components

Define the new model precisely.

Include:

- Finite operation identities \(V\).
- Legal operation prerequisites.
- Optional alternative prerequisite structures if supported.
- Renewable resources and capacities.
- Global and actor-specific nonrenewable budgets.
- Supported worlds \(\Omega\).
- Observation outcomes.
- Observable histories.
- Evidence requirements.
- Alternative fulfillment families.
- Valid artifact identities.
- Irreversible charges.
- Pending reservations.
- Running and completed operations.
- Authorized speculation.
- Termination conditions.

Separate model-level operation identity from physical artifact validity.

A paid operation is not necessarily successful or reusable.

---

## 90. Alternative fulfillment semantics

Let \(R_\omega\) denote the evidence requirements in world \(\omega\).

Define a family of valid fulfillment sets:

\[
\mathcal F_\omega
=
\{F_{\omega,1},F_{\omega,2},\ldots\}.
\]

The existing fixed-obligation model is the special case:

\[
\mathcal F_\omega=\{M_\omega\}.
\]

For practical representation, avoid requiring every complete fulfillment set to be explicitly materialized if that creates exponential input.

Investigate compact representations such as:

- Requirement-to-route lists.
- AND–OR requirement graphs.
- Alternative activity chains.
- Boolean constraints.
- Decision diagrams where justified.

Keep the initial implementation finite and acyclic.

Document the exact meaning of satisfying one requirement and satisfying the complete declaration.

---

## 91. Identity and reuse

A reusable operation must have a stable semantic identity.

Reuse must require relevant matching properties, including where applicable:

- Tool capability.
- Authorized input artifact.
- Image identity and coordinate frame.
- Tool arguments.
- Dependency provenance.
- Successful result status.
- Ownership or authorized sharing.
- Output validity.
- Conditional applicability.

Do not deduplicate two physically different operations merely because they have similar names.

Do not treat failed operations as successful recovery work.

Do not expose private evidence before valid adoption.

The cost ledger and artifact lifecycle must remain consistent.

---

## 92. Budget semantics

Maintain separate concepts for:

```text
AVAILABLE BUDGET
PENDING RESERVATION
IRREVERSIBLY PAID COST
SUCCESSFULLY COMPLETED REUSABLE WORK
FAILED OR UNUSABLE PAID WORK
```

A pending reservation may be cancellable.

An already-started physical operation retains its irreversible charge.

A failed paid operation may consume budget without satisfying any requirement.

Recovery certificates must account for these distinctions.

The initial formal experiments may assume deterministic successful operations with declared observation outcomes.

If failures are later included, they must become explicit supported transitions.

Do not claim protection against arbitrary unmodeled failures.

---

# PART XIX — TRACK D: THE MOST IMPORTANT MATHEMATICAL REQUIREMENT

## 93. Per-world affordability is not sufficient

A previous reviewer proposed admitting speculative work whenever every compatible world retained an affordable fulfillment witness.

That condition is:

\[
\forall\omega\in S,\quad
\exists F_\omega\in\mathcal F_\omega:
\]

\[
c_j(P\cup A\cup F_\omega)
\leq B_j
\]

for all budget coordinates.

This establishes independent per-world affordability.

It does not generally establish robust nonanticipative completion.

The problem is that different witnesses may require incompatible choices before the scheduler can distinguish the relevant worlds.

The correct general requirement is the existence of a single observation-respecting recovery policy:

\[
\exists\pi\in\Pi_{\mathrm{NA}},\quad
\forall\omega\in S:
\]

the policy completes the requirements and respects every budget coordinate.

Do not confuse these two conditions.

---

## 94. Mandatory nonanticipativity counterexample

Implement the following analytical witness.

```text
Compatible worlds:
    A and B

Remaining budget:
    2 units

Operations:
    a, cost 1
    b, cost 1
    q, cost 1

Observation:
    q reveals the actual world.

Prerequisite:
    q may execute after either a or b.

World A:
    Requires a and q.

World B:
    Requires b and q.
```

Each world individually has an affordable fulfillment:

```text
World A: a → q
World B: b → q
```

Each costs two units.

However:

- Choosing a first exhausts the budget after q in World B.
- Choosing b first exhausts the budget after q in World A.
- Executing both before q leaves no budget for the observation.

There is no robust nonanticipative recovery policy.

The independent per-world witness checker should return that per-world affordability exists.

The exact nonanticipative viability reference must reject the overall state.

This witness is mandatory.

---

## 95. Additional counterexample categories

Construct additional witnesses involving:

- Different world-specific routes sharing an observation prefix.
- A common route that is more expensive than every clairvoyant route.
- Several progressive observations.
- Route choices that alter future information availability.
- Shared reusable prefixes.
- Global affordability but actor-specific infeasibility.
- Individually feasible actor plans that cannot compose globally.
- Paid but failed operations.
- Cancellable reservations.
- Resource deadlock.
- Invalid reuse.
- Stale certificate snapshots.

These examples must distinguish the necessary and sufficient conditions of the model.

---

## 96. Independent per-world feasibility as a relaxation

A correctly formulated per-world recovery test can provide a useful necessary condition for robust viability.

If some world has no possible affordable completion even under clairvoyance, a robust nonanticipative policy cannot exist.

However:

```text
Every world individually affordable
```

does not imply:

```text
A robust nonanticipative policy exists
```

The independent per-world solver may therefore be used as:

- A cheap rejection test.
- An information relaxation.
- A lower-complexity baseline.
- An exact reference within an explicitly justified restricted revelation model.

It must not be used as a general safe-admission certificate.

---

# PART XX — TRACK D1: ALTERNATIVE FULFILLMENT WITH PROTECTED REVELATION

## 97. Restricted starting problem

Begin with a single declaration.

Restrict the model so that:

- A common protected observation continuation is available.
- That continuation reveals all information necessary for world-specific route selection.
- Its costs are included in the certificate.
- Before full revelation, no incompatible route commitment is necessary.
- Future chosen routes satisfy all dependencies.
- Supported execution and resource assumptions guarantee progress.
- No unmodeled costs invalidate the recovery.

Under these conditions, independent per-world fulfillment witnesses may be sufficient.

But prove the exact sufficient conditions.

Do not assume that the presence of a probe alone establishes them.

---

## 98. Exact D1 feasibility solver

Implement an exact alternative-fulfillment feasibility reference.

Potential implementations:

- Exhaustive enumeration for tiny problems.
- CP-SAT.
- MILP.
- SAT/SMT or pseudo-Boolean constraints.
- A justified multidimensional dynamic program.

Model:

- Requirement coverage.
- Alternative route selection.
- Shared operation identities.
- Dependency closure.
- Required observation prefix.
- Actor-specific and global budgets.
- Already-paid valid reusable work.
- Proposed additional expenditure.

Return:

```text
FEASIBLE
INFEASIBLE
UNKNOWN OR LIMIT
```

Provide explicit feasible witnesses.

A solver limit must not be treated as proven infeasibility.

---

## 99. D1 complexity investigation

Validate the known restricted complexity landscape.

### Disjoint alternatives, one budget coordinate

Choosing the least-cost alternative for each independent requirement is polynomial.

### Disjoint alternatives, multiple budget coordinates

Investigate the standard PARTITION reduction using alternatives:

\[
(a_i,0)
\quad\text{or}\quad
(0,a_i).
\]

### Shared operations satisfying multiple requirements

Investigate the standard Hitting Set reduction.

Selecting a bounded number of shared unit-cost operations to cover all requirements is NP-hard.

State the precise decision problems and input representation.

Do not claim new complexity results merely because known reductions apply.

The purpose is to identify where meaningful recovery-search difficulty begins.

---

## 100. D1 candidate certificate

Maintain:

- A common protected revelation continuation.
- A valid post-revelation fulfillment witness for each compatible world.
- Paid and reserved operation identities.
- Required budget coordinates.
- Valid artifact dependencies.
- Certificate source-state identity.

Check whether proposed expenditure preserves all branches.

If so, reuse the existing witnesses.

If not, attempt bounded repair.

If repair fails, use a stronger feasibility solver if allowed.

Reject or defer the proposal if it cannot be certified.

---

# PART XXI — TRACK D2: PROGRESSIVE NONANTICIPATIVE RECOVERY

## 101. D2 observable state

Define a sufficient observable state.

It may include:

\[
s=(t,D,I,O,P,Q,R,S,\ldots),
\]

where relevant components represent:

- Current time or event epoch.
- Completed valid work.
- Running operations.
- Observed outcomes.
- Paid identities.
- Pending reservations.
- Available resources.
- Compatible supported worlds.
- Remaining requirements.
- Artifact ownership and visibility.

The exact state representation must be justified.

No policy decision may receive hidden actual world identity.

World-conditioned simulation may use hidden state internally to generate transitions, but the policy interface must remain observationally valid.

---

## 102. Define exact robust viability

Let \(\mathrm{Legal}(s)\) denote available legal decisions.

Let \(\mathrm{Succ}(s,a)\) denote every supported successor state resulting from action \(a\).

For a finite terminating model, define:

\[
\mathrm{Viable}(s)
=
\exists a\in\mathrm{Legal}(s):
\forall s'\in\mathrm{Succ}(s,a),
\mathrm{Viable}(s').
\]

Successful terminal states are viable.

States with violated budgets, impossible requirements, or no valid terminating continuation are not viable.

This is standard strong contingent planning structure.

Do not claim originality for the AND–OR recursion itself.

The research objective is efficient repeated preservation of this property during online speculative scheduling.

---

## 103. Termination and progress

A viability solver must not declare a state viable merely because it can wait indefinitely without violating a budget.

Define:

- Successful termination.
- Failure termination.
- Legal wait actions.
- Event progression.
- Finite operation lifecycle.
- Cycle handling.
- Supported execution outcomes.

For the initial acyclic model, use a valid finite progress argument.

If cycles or retries are supported later, distinguish strong completion from strong-cyclic behavior.

Do not rely on fairness or eventual success unless those assumptions are explicitly part of the contract.

---

## 104. Exact D2 reference

Implement a small exact nonanticipative viability solver.

Potential approaches:

- Explicit AND–OR search.
- Memoized belief-state recursion.
- Scenario-tree feasibility.
- An independently validated constraint encoding.

The solver must:

- Respect observable histories.
- Evaluate every supported successor.
- Check global and actor budgets.
- Track already-paid work.
- Respect artifact validity.
- Handle legal waiting.
- Verify route fulfillment.
- Return a recovery policy when feasible.
- Return exact infeasibility only when proven.
- Record limits otherwise.

Validate against an independent exhaustive policy enumerator on tiny cases.

The exact reference is required before claiming safe admission.

---

## 105. Nonanticipative recovery certificates

A certificate should represent one explicit recovery policy or another independently checkable structure proving equivalent robust viability.

Possible representations:

- Finite policy tree.
- Policy DAG.
- Observation-partitioned recovery graph.
- Compact verified recovery strategy.
- Common-prefix policy with branch-specific continuations.

Each certificate must specify:

- The observable state where it applies.
- The supported worlds it covers.
- Its legal decision or continuation.
- Supported observation branches.
- Budget accounting.
- Artifact requirements.
- Resource assumptions.
- Successful termination conditions.

All worlds sharing an observable decision history must receive the same decision.

A list of unrelated clairvoyant per-world plans is not a valid general D2 certificate.

---

## 106. Independent certificate verifier

Implement a certificate verifier distinct from the certificate-construction heuristic.

It must check:

1. Model and state identity.
2. Root applicability.
3. Supported-world coverage.
4. Nonanticipative decisions.
5. Legal operations.
6. Dependencies.
7. Observation semantics.
8. Global and actor-specific costs.
9. Paid-operation reuse.
10. Reservation consistency.
11. Artifact validity.
12. Terminal satisfaction.
13. Progress and termination.

For finite supported worlds, replaying every supported world through a deterministic certificate policy is a useful validation method, provided identical observable histories are checked for consistent decisions.

If the model includes additional nondeterministic events, verify all declared branches.

Measure verification cost.

A certificate that is expensive to verify may eliminate the value of incremental repair.

---

# PART XXII — THE PROPOSED CERTIFICATE-GUIDED ALGORITHM

## 107. Central candidate contribution

The candidate method maintains a valid recovery certificate and attempts to reuse or repair it after each new speculative proposal and each observation event.

The research hypothesis is:

> Repeated online admission queries share substantial recovery structure, and the irreversible-cost and observation semantics may allow efficient certificate reuse and localized repair while preserving nonanticipative viability.

This is a hypothesis.

Ordinary plan reuse and incremental solving already exist.

The method must be compared against strong generic incremental alternatives.

---

## 108. Conceptual algorithm

A possible high-level algorithm is:

```text
Input:
    Observable state s
    Current valid certificate K
    Proposed speculative batch A
    Admission computation allowance

1. Validate candidate authorization and immediate capacity.

2. Construct the hypothetical post-admission state.

3. Attempt to transform the existing certificate so that
   it covers every supported successor of A.

4. Independently verify the transformed certificate.

5. If verified:
       return CERTIFIED_ADMISSIBLE

6. Otherwise:
       identify invalidated requirements, branches,
       dependencies, budgets, and artifacts.

7. Attempt bounded local certificate repair.

8. Verify each repaired candidate.

9. If a valid repair is found:
       return CERTIFIED_ADMISSIBLE

10. Otherwise:
       invoke a strong bounded generic or exact solver
       when the allocated computation permits.

11. If a valid recovery policy is found:
       verify it and return CERTIFIED_ADMISSIBLE

12. If infeasibility is proven:
       return PROVEN_INADMISSIBLE

13. Otherwise:
       return NOT_CERTIFIED
```

The result must be revalidated against the actual production state before reservation and dispatch.

The hypothetical state must account for all declared possible successors, not merely a favorable predicted outcome.

---

## 109. Three-valued admission outcomes

Use explicit outcomes:

```text
CERTIFIED_ADMISSIBLE
PROVEN_INADMISSIBLE
NOT_CERTIFIED
```

Interpretation:

### Certified admissible

A valid recovery certificate exists and has passed verification.

### Proven inadmissible

A sound exact or analytical test proves that no valid robust continuation exists.

### Not certified

The method failed to establish viability within its computational allowance.

The third result does not establish actual infeasibility.

A conservative controller may reject the candidate, but the rejection should be classified as uncertain rather than proven necessary.

---

## 110. Safe fallback

The scheduler must maintain a known valid fallback continuation.

If no proposed speculative batch can be certified, execute an action permitted by the maintained recovery certificate, or safely wait according to that certificate.

Do not fall back to an ordinary cheap policy unless its chosen action is certified viable under the new alternative-fulfillment model.

The existing fixed-obligation base is not automatically a valid general D2 fallback.

---

## 111. Certificate reuse after spending

Investigate conditions under which a certificate remains valid after an additional irreversible expenditure.

Relevant conditions include:

- Remaining affordability in every certificate branch.
- Whether the newly dispatched work already belongs to a branch's recovery.
- Whether its result is valid and reusable.
- Whether it changes dependency eligibility.
- Whether it affects observation availability.
- Whether it changes resource occupancy.
- Whether future actions remain legal.
- Whether the same progress argument remains valid.

Do not assume that a certificate remains valid merely because its total cost fits.

A new operation can change resource timing, available observations, or artifact state.

Initially, prove reuse under restricted conditions and reject unsupported cases.

---

## 112. Certificate reuse after observations

When an observation arrives, incompatible worlds may be removed.

A valid policy certificate may be restricted to the observed branch.

However, verify:

- The actual observable successor matches the certificate branch.
- Running and completed work remain consistent.
- Paid and reserved costs are updated.
- The expected observation outcome is actually observed.
- Artifact availability matches.
- No external ledger usage invalidates the continuation.

Do not reuse cached objective values automatically after support changes.

A recovery policy may remain valid while its expected objective changes.

Feasibility certificate reuse and value-function reuse are different research problems.

---

## 113. Localized repair

Investigate repair strategies such as:

### Route substitution

Replace an invalidated fulfillment route with another authorized route.

### Shared-prefix retention

Preserve valid already-executed work and unchanged observation prefixes.

### Branch-local repair

Repair only affected policy branches where common-prefix decisions remain valid.

### Budget-vector repair

Select alternative remaining routes compatible with residual global and actor-specific budgets.

### Unsatisfied-requirement repair

Focus on requirements whose current fulfillment witness became invalid.

### Generic solver-assisted repair

Use existing valid decisions as hints, assumptions, or partial assignments for a competent solver.

For every strategy, measure the difference between:

- Rechecking.
- Repairing.
- Solving from scratch.
- Generic incremental reoptimization.

Do not claim that generic repair or warm starting is novel.

---

## 114. Soundness property to establish

Prove a scoped property of the following form.

Assume:

1. The initial state has a verified robust recovery certificate.
2. Every executed action preserves a verified certificate for all supported successors.
3. Actual execution remains within the declared transition semantics.
4. Budget reservations and certificate changes are applied atomically.
5. Valid progress or terminating recovery remains guaranteed.

Then every reachable state preserves certified viability, and the controller can complete the declared requirements under the supported execution assumptions.

The proof is likely inductive.

The originality question concerns the certificate representation and efficient preservation mechanism, not induction itself.

---

## 115. Incompleteness and permissiveness

A bounded repair method may fail to find an existing valid recovery certificate.

Measure this explicitly.

For exact-labeled candidate proposals, define:

- False-safe admissions.
- Correct certified admissions.
- Viable proposals rejected as not certified.
- Proven infeasible proposals.
- Unknown solver labels.

Require zero false-safe admissions for any claimed sound certificate method within the tested contract.

Do not count unknown exact labels as infeasible.

A conservative method can be safe but operationally ineffective if it rejects too much.

The research must characterize that tradeoff.

---

# PART XXIII — TRACK D3: MULTIPLE CONCURRENT DECLARATIONS

## 116. Motivation

The original PARSEC-VL architecture is multi-agent.

The current conditional executor reportedly supports a limited declaration arrangement rather than arbitrary concurrent independent contingent contracts on one ledger.

Multiple declarations introduce additional coordination.

One actor's speculative expenditure can starve another actor's future requirements.

This motivates a shared-budget recovery problem.

---

## 117. Restricted independent-declaration case

Begin with:

- Disjoint operation identities.
- Independent actor outcome supports forming a Cartesian product.
- Fixed mandatory obligations.
- Shared global budget.
- Actor-specific local budgets.
- No cross-actor artifact dependencies.

For fixed disjoint remaining costs, the worst-case global requirement can decompose:

\[
R_{\mathrm{global}}
=
\sum_k \max_{\omega_k}r_k(\omega_k).
\]

Validate all assumptions.

This is a useful regression case, not a novel theorem.

---

## 118. Correlated supported outcomes

For correlated declarations, the sum of individual worst cases may be overly conservative.

The valid joint calculation uses the declared supported joint worlds.

Investigate:

- Explicit joint support.
- Compact independent-factor representations.
- Correlated outcome constraints.
- Observations that update several declarations.

Do not infer independence merely because the declarations belong to different actors.

---

## 119. Alternative fulfillment under shared budgets

When declarations admit alternative routes, independently affordable choices may not compose into a globally affordable joint recovery.

Construct examples where:

- Each declaration has a feasible local route.
- The independently selected routes exceed the shared global allowance.
- A different combination of routes is jointly feasible.
- A conservative fixed allocation rejects a valid coordinated recovery.

The shared-budget method must reason about the combined future commitments.

---

## 120. Candidate compositional certificates

Investigate representations such as:

- Explicit joint recovery certificate.
- Per-declaration recovery policies with verified budget allocations.
- Nondominated remaining cost-vector sets.
- Compatible recovery-frontier combinations.
- Shared operation identity accounting.

Be careful: cost-vector compatibility alone does not necessarily establish nonanticipative policy composition.

Cross-declaration observations, shared renewable resources, and artifact dependencies may couple the policies.

Define when decomposition is valid.

For unsupported interactions, fall back to a joint certificate or reject the contract.

---

## 121. Cross-actor reuse

Treat cross-actor reuse as optional advanced capability.

Only support it when:

- Authorization permits sharing.
- Artifact identity is valid.
- Ownership and visibility rules are satisfied.
- Reuse does not alter required evidence semantics.
- Shared operation costs are counted once.
- Recovery certificates remain consistent.

Do not introduce cross-actor sharing merely to increase apparent computational savings.

The initial D3 study may use disjoint identities if that produces a cleaner scientific comparison.

---

# PART XXIV — STRONG TRACK D BASELINES

## 122. Baseline principle

The strongest generic baseline must exist before claiming the proposed method is better.

Do not compare only against a solver that unnecessarily restarts from scratch.

Use comparable implementation quality, information, constraints, and computational allowances.

---

## 123. Mandatory feasibility baselines

For the relevant D1, D2, and D3 stages, include:

| Baseline | Scientific role |
|---|---|
| Immediate hard cap | Exposes unsupported future commitments |
| Fixed-route reservation | Measures conservatism of early recovery commitment |
| Conservative obligation reservation | Measures safe but potentially excessive reservation |
| Independent per-world exact feasibility | Measures the information-relaxation gap |
| Exact nonanticipative viability | Ground truth on tractable progressive-observation problems |
| Generic constraint-based recovery | Strong standard formulation |
| Generic incremental solver | Strong practical repeated-query comparison |
| Proposed certificate reuse and repair | Candidate specialization |

Unsafe baselines may be evaluated offline or in controlled fixtures.

Do not permit them to violate actual authorized hard budgets.

---

## 124. Generic incremental solver fairness

Investigate competent solver reuse.

Depending on the backend, this may include:

- Persistent constraints.
- Incremental assumptions.
- Reused variable encodings.
- Warm-start hints.
- Previous feasible assignments.
- Incremental SAT/SMT solving.
- Cached subproblem results.
- Established constraint simplifications.

Be precise about what the selected solver actually supports.

A solution hint in a fresh CP-SAT solve is not equivalent to a fully persistent incremental SAT solver.

If true incrementality is unavailable, disclose that limitation and select another appropriate comparator where feasible.

Do not attribute a generic warm-start advantage to a novel certificate mechanism.

---

## 125. Operational scheduling baselines

When evaluating the scheduling consequences of alternative fulfillment, include appropriate versions of:

- Protected cheap route selection.
- Fixed cheapest-route policy.
- Fixed fastest-route policy.
- Protected historical lookahead.
- Generic rollout.
- Exact operational reference on small tractable problems.
- Strong best-known feasible offline policy.
- Proposed certificate-guided scheduling.

Isolate the value of:

1. Alternative fulfillment itself.
2. Speculation.
3. Robust admission.
4. Certificate reuse.
5. Incremental repair.
6. Stronger scheduling decisions.

A method may improve safety or admission computation without changing the selected schedule.

Report the correct source of each benefit.

---

# PART XXV — TRACK D TRIAL-AND-ERROR DEVELOPMENT PROGRAM

## 126. Development attempt 1 — Establish that the new problem has real headroom

Before optimizing certificate computation, determine whether alternative fulfillment actually creates meaningful decision opportunities.

Compare:

- Fixed mandatory route.
- Cheapest valid alternative.
- Fastest valid alternative.
- Protected adaptive route selection.
- Exact small-instance optimum.
- Strong offline policy.

Measure:

- Operational improvement.
- Cost reduction.
- Robust completion.
- Decision variability.
- Alternative-route reuse value.

If every cheap policy is already effectively optimal, reconsider the proposed workload or research hypothesis.

Do not repeat the fixed-obligation mistake of optimizing a problem with no useful decision opportunity.

---

## 127. Development attempt 2 — Establish the feasibility bottleneck

Measure how repeated admission queries behave as:

- Requirements increase.
- Alternatives increase.
- Budget coordinates increase.
- Shared identities increase.
- Supported worlds increase.
- Observation stages increase.

Compare exact and generic incremental recovery.

Determine whether solving recovery feasibility is actually expensive.

If generic incremental solving is already inexpensive, the proposed certificate specialization may have limited value.

---

## 128. Development attempt 3 — Certificate reuse without repair

Implement the simplest valid certificate-preservation method.

Measure:

- Fraction of candidate proposals preserving the current certificate.
- Verification cost.
- False-safe admissions.
- Actually viable proposals rejected because the certificate is too restrictive.
- Operational effects.

This establishes a minimal baseline for more sophisticated repair.

---

## 129. Development attempt 4 — Local repair

Implement one justified repair mechanism.

Compare against:

- Certificate-only reuse.
- Complete recovery reconstruction.
- Generic incremental reoptimization.

Analyze:

- Which certificate portions invalidate.
- Which repairs succeed.
- Repair computation.
- Permissiveness improvement.
- Whether repair overhead exceeds a fresh solve.

Retain the mechanism only if evidence justifies it.

---

## 130. Development attempt 5 — Progressive observation structure

Investigate whether progressive observation histories enable useful reuse beyond ordinary solver reuse.

Possible opportunities include:

- Restricting an existing verified policy DAG.
- Reusing valid common prefixes.
- Reusing unaffected subtrees.
- Repairing a small set of coupled branches.
- Preserving observation-consistent decisions.

Validate nonanticipativity after every transformation.

If the representation offers no advantage over a competent generic scenario-tree method, document that conclusion.

---

## 131. Development attempt 6 — Shared-budget decomposition

Only after D1 and D2 correctness and opportunity are established, investigate D3.

Determine whether the shared-budget structure permits:

- Valid compositional certificates.
- Compact cost-frontier coordination.
- Reduced joint scenario expansion.
- Efficient local repair after another actor spends budget.

Prove the assumptions underlying any decomposition.

If correlation or cross-actor interactions break the decomposition, explicitly restrict its use.

---

## 132. Alternative method candidates

If the initial certificate-repair method fails, investigate at most two major alternative mechanisms, chosen from actual diagnosed limitations.

Potential directions:

### A. Reusable recovery policy DAGs

Reduce repeated policy-tree structure while preserving observation-consistent decisions.

### B. Budget-frontier certificates

Maintain compact compatible remaining cost choices for alternative fulfillments.

### C. Conflict-guided recovery

Use previously proven infeasibility information to avoid repeated impossible recovery choices.

### D. Selective joint reconstruction

Retain decomposed certificates and reconstruct only when new expenditure introduces coupling.

### E. Observation-consistent shared-prefix repair

Reuse common decisions across supported worlds and repair only genuinely affected continuations.

These are not predetermined novel algorithms.

Select the most promising based on development evidence and closest prior work.

---

## 133. Failure diagnosis requirements

For each rejected candidate, determine whether the problem is:

- Invalid mathematics.
- Nonanticipativity violation.
- Incorrect certificate semantics.
- Excessive verification cost.
- Poor repair success.
- Excessive conservative rejection.
- Weak operational scheduling.
- Generic solver equivalence.
- Insufficient benchmark opportunity.
- Implementation overhead.
- Inappropriate problem formulation.

Record actual counterexamples and performance failures.

Do not merely state that an optimization was unsuccessful.

---

## 134. Final method selection

Select one coherent method before confirmatory evaluation.

Avoid combining every implemented optimization.

The selected method should have:

- Precise semantics.
- Clear correctness properties.
- An independently checkable certificate.
- A defensible relationship to closest prior work.
- Useful development evidence.
- A strong matched baseline.
- A feasible production integration.

A simpler method with a clear contribution is preferable to a complicated collection of weakly motivated mechanisms.

---

# PART XXVI — TRACK D BENCHMARK DESIGN

## 135. Analytical validation population

Create approximately 30–50 small discriminating analytical cases.

Include:

- Fixed-obligation regression.
- D1 full-revelation sufficiency.
- D2 incompatible per-world witnesses.
- Shared alternative prerequisites.
- Common observation prefixes.
- Multiple requirements.
- Shared reusable work.
- Heterogeneous charges.
- Binding global budgets.
- Binding actor budgets.
- Correlated worlds.
- Legal waits.
- Progress failures.
- Invalid certificates.
- Unsupported observations.
- Pending reservations.
- Paid failed operations.
- Exact infeasibility.
- Conservative repair failure.
- Solver limits.

Every important theoretical distinction must have at least one explicit witness.

---

## 136. Development population

Suggested starting design:

| Population | Initial target |
|---|---:|
| D1 development | 40–60 |
| D2 development | 40–60 |
| D3 development, if reached | 30–50 |
| Dedicated repeated-admission profiles | 24–48 |

These are initial research-design targets.

Adjust prospectively using computational feasibility and structural coverage.

Do not change them silently after inspecting favorable or unfavorable results.

---

## 137. Confirmatory population

After method selection, target approximately:

| Population | Suggested target |
|---|---:|
| D1 exact-labeled and moderate problems | 80–120 |
| D2 progressive-observation problems | 80–120 |
| D3 shared-budget problems, if selected | 60–100 |
| Larger recovery stress profiles | 36–60 |
| Production fixture structures | 12–24 |

A strong paper does not require all three stages to reach the same scale.

If the strongest contribution emerges from D1 or D2, prioritize a complete evaluation of that contribution.

D3 must not be declared complete if it was deferred.

Before freezing, use pilots to determine the actual tractable study size.

---

## 138. Structural diversity

Vary meaningful structural factors.

### Requirements

Number of evidence requirements.

### Alternatives

Number of fulfillment choices per requirement.

### Reuse

Extent of shared operation identities across routes.

### Information

Number and timing of progressive observations.

### Route commitment

Whether some choices must occur before full revelation.

### Budgets

Tight, intermediate, and loose residual global and actor-specific budgets.

### Resources

Renewable capacity and contention.

### Actors

Number of concurrent declarations.

### Support

Independent and correlated joint worlds.

### Repair opportunity

Fraction of repeated proposals that preserve or invalidate existing certificates.

### Model error

Wrong ranking probabilities or durations with correct supported transitions, followed separately by unsupported-transition diagnostics.

Use explicit design matrices.

Measure achieved factor values.

Do not claim independent factorial variation where graph construction creates correlations.

---

## 139. Fresh template families

Avoid generating hundreds of parameterizations from only a few repeated structural templates.

Include multiple genuinely distinct graph and requirement structures.

Possible families:

- Independent disjoint routes.
- Shared-prefix routes.
- Shared-subproblem fulfillment.
- Early incompatible commitments.
- Progressive observation trees.
- Nested requirements.
- Tight multi-coordinate allocation.
- Multi-actor competition.
- Correlated actor outcomes.
- High certificate-reuse workloads.
- Repeated certificate-invalidation workloads.
- Cases favoring generic solvers.

Preserve negative cases.

A benchmark specifically constructed to favor certificate reuse is useful as a mechanism witness but insufficient as the sole confirmatory population.

---

# PART XXVII — TRACK D CONFIRMATORY EXPERIMENTS

## 140. Experiment D-E1 — Exact reference and certificate validity

Compare:

- Independent exhaustive enumeration.
- Exact per-world fulfillment.
- Exact nonanticipative viability.
- Certificate verifier.
- Generic constraint formulation.

Require agreement where the methods have matched semantics.

Demonstrate counterexamples where independent per-world affordability fails to establish nonanticipative viability.

Record:

- Valid witnesses.
- Invalid certificates.
- Solver limits.
- Reference coverage.
- Counterexample structure.

---

## 141. Experiment D-E2 — Safety and permissiveness

Use common observable states and candidate proposals.

Compare all admission methods.

Measure:

- False-safe admissions.
- Viable proposals accepted.
- Viable proposals rejected.
- Proven infeasible proposals.
- Unknown labels.
- Admission computation.
- Memory.

Use exact labels where tractable.

For larger instances without exact labels, report verified certificates and independently justified bounds.

Do not estimate false-negative rates from unlabeled unknown cases as though the truth were known.

---

## 142. Experiment D-E3 — Repeated admission computation

Construct realistic repeated-query sequences.

For example:

```text
Initial valid recovery
    ↓
Candidate speculative proposal
    ↓
Accept, reject, or defer
    ↓
Observe a result
    ↓
Update compatible worlds
    ↓
New speculative proposal
```

Compare:

- Fresh solving.
- Strong incremental solving.
- Certificate reuse.
- Certificate reuse plus repair.
- Selected complete method.

Measure:

- Total admission computation over the sequence.
- Per-query computation.
- Verification overhead.
- Repair success.
- Number of solver calls.
- Reused certificate structure.
- Invalidated structure.
- Memory.
- Tail latency.

Use identical proposal sequences for computational isolation where semantically possible.

Separately evaluate actual policy-induced sequences.

Do not conflate those two experiment types.

---

## 143. Experiment D-E4 — Information structure

Vary:

- Full revelation before route selection.
- Progressive revelation.
- Observation-dependent route availability.
- Early irreversible commitment.
- Uninformative observations.
- Correlated outcomes.

Compare independent per-world recovery and nonanticipative recovery.

Quantify the information-relaxation gap.

Investigate when D1-style independent witnesses are sufficient and when they fail.

This experiment is essential to the theoretical contribution.

---

## 144. Experiment D-E5 — Alternative fulfillment value

Compare fixed-route and alternative-route scheduling under matched budgets.

Measure:

- Robust completion.
- Evidence-ready time.
- Charged work.
- Operational weighted objective.
- Reuse benefit.
- Value of preserving route flexibility.
- Benefit of adaptive route selection.

Determine whether alternative fulfillment creates meaningful headroom.

Use exact or best-known feasible references.

---

## 145. Experiment D-E6 — Scalability

Vary:

- Operation count.
- Requirement count.
- Alternatives.
- World count.
- Observation depth.
- Actors.
- Budget coordinates.
- Reuse overlap.

Report:

- Exact-reference coverage.
- Certificate size.
- Verification complexity.
- Repair computation.
- Generic solver computation.
- Admission throughput.
- Permissiveness.
- Memory.
- Timeouts.

Do not claim general polynomial scalability unless proven.

---

## 146. Experiment D-E7 — Shared-budget coordination

If D3 is reached, compare:

- Independent fixed allocations.
- Sum of individual worst-case budgets.
- Joint supported-scenario feasibility.
- Generic joint recovery solver.
- Proposed compositional recovery certificate.
- Full joint certificate.

Include both independent and correlated declarations.

Measure global and actor-specific safety.

Identify when decomposition is exact, conservative, or invalid.

---

## 147. Experiment D-E8 — Method ablation

Ablate the selected components individually.

Possible arms:

- No reuse.
- Reuse only.
- Reuse plus verification.
- Reuse plus local repair.
- Generic solver-assisted repair.
- Observation-based certificate restriction.
- Budget-frontier representation, if selected.
- Complete method.

Hold the underlying scheduling policy fixed when measuring admission computation.

Do not attribute all benefits to the proposed structural representation if ordinary caching or solver hints explain them.

---

## 148. Experiment D-E9 — Robustness

Investigate:

- Incorrect planning probabilities.
- Incorrect duration estimates.
- Different physical execution scales.
- Invalid reuse assumptions.
- Unsupported observations.
- Additional required work.
- Solver interruption.
- Changing external ledger usage.

Separate errors that affect operational ranking from violations of the declared recovery contract.

A certificate cannot guarantee completion under arbitrary undeclared outcomes or costs.

On unsupported transitions, the controller must follow documented fail-closed or recovery behavior.

Do not preserve an invalid guarantee after support misspecification.

---

## 149. Experiment D-E10 — End-to-end scheduling

Evaluate the selected method through actual local production fixtures.

Measure:

- Evidence-ready time.
- Host-return time.
- Resource-drained time.
- Physical calls.
- Admission computation.
- Planning computation.
- Blocking.
- Reservation behavior.
- Reused artifacts.
- Weighted objective.
- Completion.

Use matched short, moderate, and longer tool-duration regimes.

The goal is to establish whether improved admission permissiveness or computation produces useful actual scheduling behavior.

A synthetic feasibility improvement is not automatically an end-to-end speedup.

---

# PART XXVIII — TRACK D SCIENTIFIC SUCCESS CRITERIA

## 150. Correctness gate

Before superiority claims, require:

- Valid formal contract.
- No hidden-world leakage.
- Correct nonanticipativity.
- Verified budget accounting.
- Independent certificate validation.
- Exact-reference agreement on analytical cases.
- Correct progress and termination.
- No false-safe admissions in exact-labeled tests.
- Correct treatment of unknown outcomes.

Any discovered false-safe admission must block certified use of the method until corrected.

---

## 151. Opportunity gate

Establish that the new scheduling problem has meaningful opportunity beyond cheap protected methods.

This can come from:

- Alternative-route flexibility.
- Shared work.
- Progressive observations.
- Multi-coordinate constraints.
- Cross-declaration coordination.
- Avoiding unnecessarily conservative recovery commitments.

Do not proceed solely because the problem is theoretically NP-hard.

The evaluated problem must contain useful decisions to improve.

---

## 152. Differentiated method gate

The strongest candidate contribution should establish at least one of:

### Computational advantage

Meaningfully lower repeated-admission computation than strong generic incremental solving at comparable safety and permissiveness.

### Permissiveness advantage

More viable admissions than equally safe conservative methods at a useful computational cost.

### Structural theoretical advantage

A valid nontrivial reuse, decomposition, or repair property not already established by the closest applicable method.

### Operational advantage

A meaningful scheduling improvement attributable to preserving recovery flexibility, under strong matched comparisons.

A paper does not need to establish every category.

Select the strongest supported contribution.

---

## 153. Meaningful effects

Use development evidence to specify confirmatory effect thresholds.

Potential targets might include:

- A material reduction in cumulative repeated-query computation.
- A substantial decrease in viable-proposal rejection.
- A meaningful reduction in total scheduling objective.
- Higher safe admission throughput under matched computation.
- A demonstrable regime where generic reconstruction becomes expensive but certificate reuse remains useful.

Do not treat suggested percentage targets as official conference standards.

Report absolute effects and uncertainty.

A large relative improvement from a negligible baseline may not be practically important.

---

## 154. If the strongest generic solver wins

Do not hide the result.

Investigate whether:

- Verification is too expensive.
- Certificates are too large.
- Reuse rates are low.
- Repair is too conservative.
- Generic incrementality already exploits the same structure.
- The proposed representation is algebraically equivalent.
- The scheduling problem lacks useful headroom.

If a concrete correction exists, attempt a bounded development refinement.

If no meaningful distinction remains, report the method as established engineering or empirical research rather than a novel algorithm.

---

# PART XXIX — PRODUCTION INTEGRATION

## 155. Preserve the current runtime

The new method must build upon:

- Existing scheduler.
- Existing capability system.
- Shared resource pools.
- Atomic budget ledger.
- Actor-local memory.
- Artifact registry.
- Existing speculative isolation and adoption.

Do not create a disconnected replacement runtime merely because it is easier to implement.

A simulator is appropriate for formal experiments, but selected production-supported capabilities must use the real execution infrastructure.

---

## 156. Opt-in behavior

Introduce a separate research feature flag or explicitly versioned contract.

Preserve:

- OFF.
- E0–E5.
- Historical performance profiles.
- Existing fixed-obligation conditional execution.
- Archived experiment reproducibility.

The default behavior must remain unchanged unless the user explicitly chooses the new method.

---

## 157. Atomic certificate and ledger consistency

The production sequence should conceptually be:

```text
Capture observable state and ledger version
    ↓
Evaluate candidate and recovery certificate outside lock
    ↓
Prepare verified admission proposal
    ↓
Acquire required synchronization
    ↓
Recheck state version, support, resources and ledger
    ↓
Atomically reserve budget and install consistent certificate
    ↓
Release lock
    ↓
Dispatch authorized work
```

If the state changes during planning, the candidate must be revalidated.

Do not perform expensive solver calls while holding the central ledger lock.

Avoid introducing deadlocks through inconsistent lock ordering.

---

## 158. Observation and external usage handling

The certificate may become stale when:

- A physical tool completes.
- An observation changes compatible worlds.
- Another actor reserves budget.
- A reservation is cancelled.
- An artifact becomes unavailable.
- A failure consumes paid budget.
- A resource changes occupancy.
- An external authorized operation changes ledger usage.

Revalidate or update the certificate appropriately.

If the new state is unsupported, do not continue claiming certified viability.

---

## 159. Production race testing

Add deterministic race tests using controlled barriers or events.

Test:

- Concurrent proposals.
- Stale certificate versions.
- Simultaneous reservations.
- Observation arrival during repair.
- External usage during solver evaluation.
- Candidate invalidation.
- Pending cancellation.
- No refund after physical start.
- Duplicate invocation prevention.
- Unauthorized artifact sharing.
- Safe fallback.

Do not rely exclusively on probabilistic stress tests.

---

# PART XXX — COMPLETE CORRECTNESS TESTING

## 160. Required test categories

Create a requirement-to-test mapping.

Cover:

### Existing functionality

- Historical execution modes.
- Existing fixed-obligation admission.
- Existing exact references.
- Existing rollout behavior.
- Existing production fixtures.

### Alternative fulfillment

- Single requirement.
- Multiple requirements.
- Independent alternatives.
- Shared operations.
- Alternative dependencies.
- Valid route selection.
- Impossible route combinations.
- Correct operation identity.

### Information and nonanticipativity

- Full revelation.
- Progressive observations.
- Observationally indistinguishable worlds.
- Illegal world-specific early commitments.
- Legal waiting.
- Noncompletion information where supported.
- Unsupported outcome handling.

### Recovery certificates

- Correct certificate.
- Missing branch.
- Invalid observation branch.
- Hidden-world-dependent decision.
- Incorrect cost.
- Invalid reuse.
- Missing dependency.
- Nonterminating continuation.
- State mismatch.
- Valid restriction.
- Invalid restriction.
- Successful repair.
- Conservative repair failure.

### Budgets

- Global limits.
- Actor limits.
- Joint limits.
- Pending reservations.
- Irreversible expenditure.
- Paid failures.
- Duplicate charging.
- External usage.
- Budget-vector composition.

### Solvers

- Exact agreement.
- Infeasibility.
- Feasibility witness.
- Limits.
- Unknown status.
- Correct lower and upper bounds.
- Incremental versus fresh consistency.

### Production

- Actual scheduler integration.
- Artifact lifecycle.
- Atomic admission.
- Stale state.
- Multi-actor races.
- Safe fallback.

---

## 161. Property-based and exhaustive validation

For small generated instances:

- Enumerate legal actions independently.
- Enumerate feasible route selections.
- Verify every supported world.
- Compare exact viability and certificate verification.
- Check rejected and admitted candidate batches.
- Search for counterexamples automatically.

Do not validate the proposed algorithm only by calling its own implementation twice.

Independent verification logic is mandatory for principal correctness claims.

---

## 162. Full regression verification

Run the full retained repository test suite.

The previous baseline reported 922 tests and 451 subtests.

Record the new actual totals.

Also run:

- Targeted mathematical tests.
- Solver validation.
- Certificate tests.
- Production integration tests.
- Lint.
- Shell syntax checks.
- Packaging verification.
- Isolated import verification.
- Figure/table regeneration.
- Archived result compatibility checks.

Investigate genuine failures.

Preserve existing tests and semantics.

---

# PART XXXI — EXPERIMENTAL GOVERNANCE AND PREREGISTRATION

## 163. Separate development from confirmation

Use:

```text
Development benchmark
    ↓
Method investigation
    ↓
Strong baseline validation
    ↓
Final method selection
    ↓
Source and configuration freeze
    ↓
New confirmatory manifest freeze
    ↓
Execution
    ↓
Analysis
```

Track D's confirmatory population must be genuinely new.

Do not reuse the existing 240-case study as untouched confirmation of a new method.

---

## 164. Required preregistration

Create a prospective preregistration containing:

- Research question.
- Exact formal contract.
- Selected method.
- Strongest baselines.
- Primary comparisons.
- Primary metrics.
- Meaningful effect thresholds.
- Development selection process.
- Population sizes.
- Factor design.
- Seeds.
- Solver limits.
- Timing repetitions.
- Exclusion rules.
- Unknown-label treatment.
- Statistical procedures.
- Multiple-comparison handling.
- Negative controls.
- Stop criteria.

Hash the relevant source, configuration, and manifests.

Preserve the execution chronology.

Do not claim that a local hash independently proves historical timing.

---

## 165. Correct statistical units

Depending on the experiment, distinguish:

- Graph templates.
- Parameterized instances.
- Observable states.
- Candidate proposals.
- Repeated admission sequences.
- Physical fixture structures.
- Timing repetitions.
- Supported worlds.

Thousands of proposals from the same graph are not thousands of independent scheduling problems.

Use appropriate paired and clustered analysis.

Report the population over which any generalization is intended.

---

## 166. Handling confirmatory bugs

If a genuine bug is discovered after freezing:

- Preserve the affected run.
- Record the defect.
- Add a regression test.
- Correct the implementation.
- Generate a new source identity.
- Determine whether the original outcomes remain valid.
- Rerun affected experiments.
- Generate fresh confirmation where tuning or changed semantics invalidates the previous population.

Do not overwrite unfavorable or invalidated evidence.

---

# PART XXXII — COMPUTATIONAL RESOURCES AND EXPERIMENT EXECUTION

## 167. Resource-aware execution

The repository historically ran on a substantial CPU/GPU research environment, but actual resources must be checked.

Use available CPU parallelism for independent experiments where appropriate.

Separate throughput experiments from timing-sensitive experiments.

Do not run many unrelated CPU-intensive processes while collecting primary single-decision timing measurements.

Implement bounded:

- Solver time.
- Solver memory.
- Worker count.
- Experiment concurrency.
- Checkpoint intervals.

Record actual resource settings.

---

## 168. Execution tiers

Provide supported tiers:

```text
smoke
pilot
full
verify
```

The smoke tier should validate basic functionality quickly.

The pilot tier should establish computational feasibility and support development.

The full tier should execute the frozen mandatory experiment specification.

The verify tier should validate required coverage and evidence.

Do not present a smoke result as a completed full experiment.

---

## 169. If full populations are computationally difficult

Before freezing, estimate tractability using pilots.

If necessary:

- Reduce exact-solving scope prospectively.
- Preserve all heuristic and admission evaluations.
- Use valid solver bounds.
- Choose a balanced prespecified exact subset.
- Record incomplete exact references.
- Introduce checkpointed continuation.
- Use a staged benchmark size.

The user requires substantial executed evidence, not only an implementation with untested scripts.

If computational limits prevent a complete planned experiment, deliver:

- Completed balanced subset.
- Attempted counts.
- Completed counts.
- Timeout counts.
- Valid partial results.
- Unexecuted configurations.
- Exact reproduction commands.
- Explanation of scientific limitations.

Do not silently mark the full investigation complete.

---

## 170. External visual-tool resources

The existing six-plan actual visual-tool study has a 72-dispatch cap and previously completed preflight with zero actual calls.

Preserve it.

Actual OCR, grounding, Zoom, or model-service execution requires explicit authorization.

Do not:

- Launch unauthorized GPU workloads.
- Restart unrelated services.
- Terminate other users' jobs.
- Download large models without permission.
- Expose endpoint secrets.
- Exceed authorized call caps.

If authorization remains unavailable, complete offline fixture evidence and preflight.

Label actual external execution accurately:

```text
NOT EXECUTED — EXTERNAL AUTHORIZATION REQUIRED
```

Track A and the formal Track D research must not depend on unavailable external services.

---

# PART XXXIII — REPRODUCIBILITY AND USER-RUNNABLE SCRIPTS

## 171. Required command interface

Reuse the existing research CLI where practical.

Provide commands for:

### Track A

- Historical verification.
- Headroom recomputation.
- Lower-bound construction.
- Stronger offline policy evaluation.
- Matched model-error analysis.
- Admission parameter sweep.
- Common proposal classification.
- Runtime repeatability.
- Fidelity analysis.
- Report generation.
- Verification.

### Track D

- Literature and model audit records.
- Analytical validation.
- D1 feasibility experiments.
- D2 exact viability.
- Certificate verification.
- Repair experiments.
- Generic incremental comparison.
- D3 shared-budget study.
- Development.
- Freeze.
- Confirmatory evaluation.
- Robustness.
- Scalability.
- Production fixtures.
- Figures and tables.
- Report generation.
- Verification.

Verify actual command syntax.

Do not provide imaginary CLI options.

---

## 172. Suggested launcher scripts

Create or extend scripts equivalent to:

```text
scripts/run_icaps_headroom.sh
scripts/verify_icaps_headroom.sh

scripts/run_icaps_recovery.sh
scripts/verify_icaps_recovery.sh

scripts/reproduce_icaps_headroom.sh
scripts/reproduce_icaps_recovery.sh

scripts/icaps_recovery_demo.py
scripts/package_icaps_recovery.py
```

Names may follow repository conventions.

Provide complete commands for each supported tier.

The user should be able to run individual experiments and the complete offline study without manually editing source files.

---

## 173. Checkpointing

Every experiment must record:

- Run identity.
- Source identity.
- Model identity.
- Manifest identity.
- Effective configuration.
- Policy identity.
- Seeds.
- Solver limits.
- Start and finish times.
- Status.
- Raw artifact hashes.

Resume only compatible checkpoints.

Reject or separate incompatible source/configuration combinations.

Preserve interrupted runs.

---

## 174. Output organization

Suggested structure:

```text
outputs/parsec_vl/
    icaps2027-headroom/
        <run_id>/
            environment.json
            source_identity.json
            analysis_protocol.json
            historical/
            bounds/
            offline_policies/
            model_error/
            admission/
            fidelity/
            raw/
            figures/
            tables/
            REPORT.md
            REPRODUCIBILITY.md
            VERIFICATION.md
            CLAIMS.json
            delivery/

    icaps2027-recovery/
        <run_id>/
            environment.json
            source_identity.json
            preregistration.json
            requirements_acceptance.json
            literature/
            theory/
            analytical/
            d1/
            d2/
            d3/
            development/
            exact_reference/
            certificates/
            repeated_admission/
            strong_baselines/
            scalability/
            robustness/
            production/
            heldout/
            raw/
            traces/
            figures/
            tables/
            REPORT.md
            REPRODUCIBILITY.md
            VERIFICATION.md
            CLAIMS.json
            delivery/
```

Do not overwrite historical `icaps2027-publication` outputs.

---

# PART XXXIV — PUBLICATION EVIDENCE

## 175. Required Track D figures

Produce publication-ready figures for the selected contribution.

At minimum include:

1. Fixed obligations versus alternative fulfillment.
2. Per-world affordability failing nonanticipative viability.
3. Recovery-certificate structure.
4. Certificate reuse and repair.
5. Safety–permissiveness comparison.
6. Repeated admission computation.
7. Strong generic incremental comparison.
8. Information structure and viability gap.
9. Alternative-fulfillment scheduling value.
10. Scalability and exact coverage.
11. Shared-budget coordination, if implemented.
12. Runtime results.
13. Ablations and negative cases.

Use vector PDF or SVG where appropriate.

Generate PNG previews.

Every empirical figure must derive from raw results.

---

## 176. Required tables

Produce machine-readable and publication-ready tables.

Include:

- Benchmark characteristics.
- Formal contract comparison.
- Literature comparison.
- Exact-reference coverage.
- Analytical validation.
- Certificate correctness.
- Admission confusion matrix.
- Permissiveness.
- Repeated-query computation.
- Repair success.
- Generic incremental comparison.
- Operational scheduling.
- Scalability.
- Robustness.
- Production fixtures.
- Development attempts.
- Rejected approaches.
- Verification.
- Remaining limitations.

Generate numerical tables programmatically.

---

## 177. Claim manifest

For each principal claim record:

```json
{
  "claim_id": "...",
  "claim_text": "...",
  "research_track": "...",
  "status": "...",
  "evidence_category": "...",
  "source_identity": "...",
  "manifest_identity": "...",
  "population": "...",
  "policy_class": "...",
  "information_structure": "...",
  "baseline": "...",
  "objective": "...",
  "effect_size": {},
  "uncertainty": {},
  "raw_evidence": [],
  "assumptions": [],
  "limitations": [],
  "verification": {}
}
```

Use claim statuses:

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

Reject malformed or unsupported claim records.

---

## 178. Independent numerical audit

Implement an audit that reconstructs the principal numerical results without simply importing the report aggregation functions.

Verify:

- Headroom intervals.
- Exact-optimality certificates.
- Hindsight selector values.
- Model-error comparisons.
- Robust completion.
- False-safe admission counts.
- Viable-proposal rejection.
- Unknown labels.
- Repeated-query work.
- Runtime comparisons.
- Deadline and timeout counts.
- Statistical aggregation.

Cross-check final tables and claim records.

Record and correct discrepancies.

---

# PART XXXV — FINAL RESEARCH REPORTS

## 179. Track A final report

Produce a complete report with:

1. Executive outcome.
2. Historical research background.
3. Independent review findings.
4. Corrected headroom definitions.
5. Existing-data recomputation.
6. Exact-reference and lower-bound validity.
7. Cheap-policy headroom.
8. Stronger offline policy findings.
9. Gain concentration and structural explanation.
10. Model-error versus search value.
11. Admission safety and permissiveness.
12. Runtime repeatability and fidelity.
13. Negative findings.
14. Scientific interpretation.
15. ICAPS short-paper recommendation.
16. Reproduction commands.
17. Verification.

Explicitly distinguish certified low headroom from merely failing to find improvement.

---

## 180. Track D final report

Produce:

```text
docs/ICAPS_RECOVERABLE_SCHEDULING_RESEARCH_REPORT.md
```

Include:

### A. Executive outcome

What is completed, what is scientifically established, and what remains unresolved.

### B. Research gap

Why the new problem is worth investigating.

### C. Prior work

Closest formulations and algorithmic differences.

### D. Formal problem

Alternative fulfillment, information, budgets, operations, and reuse.

### E. Theoretical analysis

Affordability, robust viability, certificates, soundness, progress, and complexity.

### F. Counterexamples

Especially independent per-world witnesses versus nonanticipative recovery.

### G. Exact references

Correctness, coverage, and limitations.

### H. Development process

All attempted and rejected methods.

### I. Selected methodology

Precise algorithm, pseudocode, and assumptions.

### J. Experimental design

Preregistration, populations, metrics, and statistics.

### K. Safety and permissiveness

Exact-labeled candidate comparisons.

### L. Repeated admission computation

Strong incremental solver comparison.

### M. Alternative fulfillment

Operational opportunity and scheduling improvement.

### N. Progressive observations

Nonanticipativity and certificate reuse.

### O. Shared budgets

D3 results if implemented.

### P. Scalability and robustness

Computational limitations and failure regimes.

### Q. Production integration

Actual runtime behavior.

### R. Novelty assessment

What is established prior art and what is genuinely differentiated.

### S. Negative results

All meaningful unfavorable findings.

### T. Verification and reproduction

Commands, tests, fingerprints, and artifacts.

### U. Publication strategy

Short empirical paper, differentiated methodology paper, workshop, or further research.

---

## 181. Mandatory scientific questions

The final report must answer:

1. What exact research problem was investigated?
2. Why does it matter?
3. What did Track A establish about remaining fixed-obligation headroom?
4. What previously unsupported hypothesis was corrected?
5. Why is alternative fulfillment necessary?
6. When are per-world recovery witnesses sufficient?
7. When do they fail?
8. What does the recovery certificate prove?
9. How is nonanticipativity preserved?
10. Which parts of the method are established prior art?
11. What is the proposed differentiated mechanism?
12. Does it outperform a competent generic incremental solver?
13. Does it preserve safety?
14. How much conservative rejection remains?
15. Does it improve actual scheduling decisions?
16. Does the benefit survive computation costs?
17. Which problem structures produce the benefit?
18. Which structures defeat the method?
19. What is the exact-reference coverage?
20. What is the strongest scientifically defensible paper claim?

Do not answer using generic promotional statements.

---

# PART XXXVI — DELIVERY AND ISOLATED REPRODUCTION

## 182. Delivery artifacts

For each completed research track provide:

```text
source.zip
research-evidence.tar.gz
review-evidence.zip
SHA256SUMS
environment.json
```

Include:

- Source.
- Tests.
- Raw records.
- Manifests.
- Preregistration or analysis protocol.
- Development log.
- Acceptance ledger.
- Claim manifest.
- Verification logs.
- Literature notes.
- Mathematical notes.
- Figures.
- Tables.
- Reproduction scripts.
- Final report.

---

## 183. Isolated reproduction

Extract the delivered source into a fresh directory.

Verify imports resolve to the extracted source, including worker processes.

Run:

- Smoke study.
- Mathematical validation.
- Targeted correctness tests.
- Certificate verification.
- Relevant numerical audit.
- Figure/table regeneration.
- Advisor demonstration.

Verify archive checksums.

Record actual execution transcripts.

Do not claim isolated reproduction merely because archive extraction succeeded.

---

## 184. Advisor demonstration

Produce a CPU-only reproducible demonstration.

It should explain:

1. Existing fixed-obligation budget starvation.
2. Scenario-wise protection.
3. Certified versus achievable headroom.
4. Alternative fulfillment.
5. The nonanticipativity counterexample.
6. Exact viability.
7. A verified recovery certificate.
8. Safe speculative admission.
9. Certificate reuse.
10. Certificate repair.
11. Conservative rejection.
12. Generic incremental comparison.
13. Actual runtime integration.
14. Strongest positive result.
15. Important negative result.

The demonstration must use actual verified implementations and data.

Do not show hypothetical empirical improvements as measured outcomes.

---

# PART XXXVII — CONFERENCE OBJECTIVE AND TIMELINE

## 185. ICAPS 2027 objective

Previously verified official deadlines were:

```text
Abstract submission: December 7, 2026
Paper submission:    December 14, 2026
Deadline timezone:   UTC−12
```

Verify the current official call:

```text
https://icaps27.icaps-conference.org/calls/cfp/
```

Previously reported formats were:

```text
Short paper: 4 main pages
Long paper:  8 main pages
```

Verify current author-kit, supplementary material, anonymity, reviewer nomination, and AI-use requirements.

Do not assume that short papers require less scientific significance.

Prepare verified research evidence for human authors in accordance with the applicable conference policy.

---

## 186. Immediate submission priority

The immediate objective is to complete Track A efficiently enough to make a well-supported ICAPS 2027 decision.

A reasonable proposed sequence is:

```text
First:
    Historical audit and headroom recomputation

Second:
    Lower bounds and stronger offline policies

Third:
    Admission fairness, model-error comparison,
    runtime repeatability and fidelity

Fourth:
    Scientific interpretation and publication snapshot

Fifth:
    Advisor and human-author submission decision
```

Do not delay an otherwise valid empirical paper solely because the new alternative-fulfillment methodology remains under investigation.

---

## 187. Longer-term methodology objective

Track D is the preferred stronger algorithmic research direction.

It may require a substantially longer research cycle than the immediate submission period.

If rigorous Track D evidence can be obtained within the available time, evaluate its suitability separately.

Do not rush an unvalidated certificate mechanism into the existing manuscript.

Do not promise that a novel long paper can be completed by the current deadline.

A later scientifically stronger methodology submission is preferable to an immediate unsupported novelty claim.

---

# PART XXXVIII — NON-NEGOTIABLE RESEARCH RESTRICTIONS

## 188. Scientific restrictions

Do not:

- Invent experimental results.
- Invent proofs.
- Invent literature claims.
- Invent statistical significance.
- Hide equivalence to existing methods.
- Intentionally weaken generic comparators.
- Treat a timeout as exact infeasibility.
- Treat a feasible interrupted minimization result as a lower bound.
- Treat per-world affordability as general nonanticipative viability.
- Treat paid work as automatically successful or reusable.
- Use hidden-world information.
- Claim robust completion under undeclared outcomes.
- Claim no headroom merely because a heuristic fails to improve.
- Generalize exact-solved subset results to unsolved populations.
- Confuse weighted objectives with latency.
- Confuse computation reduction with execution acceleration.
- Tune on final evaluation results.
- Omit important negative findings.
- Describe an incomplete investigation as completed.

---

## 189. Engineering restrictions

Do not:

- Replace the existing scheduler unnecessarily.
- Redesign the foundation model.
- Introduce unrelated training systems.
- Develop unnecessary Studio features.
- Overwrite historical experiments.
- Discard user changes.
- Break historical execution modes.
- Refund irreversible physical charges.
- Leak speculative private evidence.
- Deduplicate invalid operation identities.
- Dispatch stale decisions.
- Perform expensive solving under ledger locks.
- Launch unauthorized GPU or external-service work.
- Commit or push without permission.

---

# PART XXXIX — FINAL ACCEPTANCE AND COMPLETION AUDIT

## 190. Track A mandatory acceptance

Track A is complete only when:

- Historical headroom results are recomputed.
- Valid lower bounds exist for the full designated abstract population.
- Lower-bound correctness is independently checked.
- Stronger offline search is evaluated within declared limits.
- Certified and achievable headroom are separately reported.
- Matched model-error analysis is complete.
- Admission risk sweep is complete.
- Common proposal comparisons are complete.
- Information closure is validated.
- Runtime repeatability is measured.
- Fidelity is recalibrated.
- The report and reproduction package are delivered.
- All scientific limitations are stated.

A loose but valid lower bound may be a legitimate completed result.

It must not be presented as a tight certificate.

---

## 191. Track D stage acceptance

### D1 acceptance

- Valid restricted full-revelation contract.
- Independent exact feasibility solver.
- Correct alternative fulfillment.
- Verified per-world witnesses under proved assumptions.
- Strong generic comparator.
- Meaningful opportunity analysis.

### D2 acceptance

- Exact nonanticipative viability reference.
- Mandatory incompatibility counterexamples.
- Independent certificate verifier.
- Correct robust recovery semantics.
- Verified reuse and repair.
- Strong incremental comparison.
- Completed development and confirmatory evaluation for the selected contribution.

### D3 acceptance

- Correct shared-budget model.
- Valid handling of joint supported worlds.
- Exact or verified shared-budget recovery.
- Atomic multi-declaration production semantics where claimed.
- Strong matched coordination baseline.
- Appropriate computational and operational evaluation.

Do not mark D2 or D3 complete if their prerequisites were not established.

---

## 192. Final independent self-review

Before delivery, act as a skeptical independent reviewer.

For every principal claim ask:

- What precisely is the claim?
- Which policy class does it concern?
- What information is available?
- Is the reference matched?
- Is the comparison strong?
- Is the method mathematically valid?
- Is the effect meaningful?
- Does the source actually execute the claimed mechanism?
- Are unfavorable outcomes retained?
- Can another researcher reproduce the result?
- Is the novelty already established elsewhere?
- Does the evidence justify the proposed paper?

Correct genuine errors before finalizing.

---

# PART XL — REQUIRED FINAL RESPONSE

## 193. Final response template

Return the following explicitly.

```text
OVERALL RESEARCH OUTCOME:
    ...

TRACK A — HEADROOM AUDIT:
    COMPLETED / NOT COMPLETED

TRACK A — SCIENTIFIC FINDING:
    Certified low headroom /
    Meaningful headroom at scale /
    Insufficiently informative bounds /
    Other justified result

TRACK A — EMPIRICAL PAPER READINESS:
    ...

TRACK D1 — ALTERNATIVE FULFILLMENT:
    COMPLETED / NOT COMPLETED / DEFERRED

TRACK D2 — NONANTICIPATIVE RECOVERY:
    COMPLETED / NOT COMPLETED / DEFERRED

TRACK D3 — SHARED-BUDGET DECLARATIONS:
    COMPLETED / NOT COMPLETED / DEFERRED

FINAL SELECTED METHODOLOGY:
    ...

EXISTING PRIOR-ART EQUIVALENCES:
    ...

STRONGEST DIFFERENTIATED CONTRIBUTION:
    ...

THEORETICAL GUARANTEE:
    ...

EXACT-REFERENCE VALIDITY:
    ...

CERTIFIED HEADROOM:
    ...

ACHIEVABLE HEADROOM:
    ...

SAFETY:
    ...

PERMISSIVENESS:
    ...

CERTIFICATE REUSE:
    ...

CERTIFICATE REPAIR:
    ...

STRONG GENERIC SOLVER COMPARISON:
    ...

OPERATIONAL SCHEDULING:
    ...

COMPUTATIONAL PERFORMANCE:
    ...

PRODUCTION RUNTIME:
    ...

SCALABILITY:
    ...

MODEL-ERROR FINDINGS:
    ...

NEGATIVE RESULTS:
    ...

MANDATORY REQUIREMENTS:
    Total:
    Passed:
    Failed:
    Blocked:
    Conditional or deferred:

VERIFICATION:
    ...

REAL-TOOL EXECUTION:
    ...

ICAPS 2027 RECOMMENDATION:
    ...

LONGER-TERM METHODOLOGY RECOMMENDATION:
    ...
```

---

## 194. Required accompanying explanation

Follow the template with:

1. A complete description of what was implemented.
2. Which historical findings were independently reproduced.
3. Track A's final headroom conclusions.
4. Track D's selected problem and method.
5. All major development attempts.
6. Rejected approaches and reasons.
7. Mathematical guarantees.
8. Closest prior-work comparisons.
9. Strongest baseline results.
10. Statistical evidence.
11. Safety and permissiveness.
12. Runtime evidence.
13. Negative results.
14. Completed and incomplete requirements.
15. Exact reproduction commands.
16. Final report locations.
17. Figure and table locations.
18. Source and evidence archive locations.
19. Archive checksums.
20. Publication recommendation.

Do not return only changed-file names or a short implementation summary.

---

# FINAL EXECUTION INSTRUCTION

You are continuing a mature research project with an extensive scientific history.

The existing work established:

- Dependency-aware parallel execution.
- Selective speculative execution.
- Irreversible budget accounting.
- Scenario-wise affordability.
- Exact nonanticipative references.
- Shielded rollout.
- Strong generic computational baselines.
- Anytime incumbent retention.
- Extensive offline verification.
- Reproducible experimental infrastructure.

The previous research also discovered important limitations:

1. The strongest specialized rollout bound is algebraically equivalent to a competent generic future-cost bound.
2. Cheap protected policies are already optimal on most exact-solved small problems.
3. Many deliberation-inclusive losses originate from operational ties.
4. A perfect instance-level switch between the existing base and rollout offers only approximately 2.95 ms additional mean improvement on the primary population.
5. The true remaining opportunity on larger problems has not been fully certified.
6. Actual local production rollout remains slower than the inexpensive historical lookahead comparator.
7. Additional generic computational pruning is unlikely to be a sufficient novel research direction.

Your first mission is therefore to complete the certified headroom investigation.

Reconstruct and verify the existing results.

Establish valid lower bounds.

Measure achievable improvement using stronger feasible policies.

Determine where useful scheduling opportunity remains.

Complete the fair admission comparison, information-closure verification, matched model-error analysis, and timing-fidelity correction.

Deliver an immutable empirical publication evidence package.

Your second mission is to investigate a more expressive research problem in which requirements admit alternative fulfillment routes.

Do not simply implement independent per-world recovery witnesses and call them safe.

Under progressive observations, such witnesses can require incompatible decisions before the relevant world is known.

The new methodology must preserve a single valid nonanticipative recovery policy across supported outcomes.

Begin with a restricted alternative-fulfillment model where protected revelation makes the semantics tractable.

Then investigate progressive nonanticipative certificates.

Only introduce simultaneous declarations and shared-budget composition after the earlier stages establish correctness and meaningful opportunity.

Implement strong generic and literature-derived comparators early.

Investigate certificate verification, reuse, local repair, and computational limitations.

Use structured trial and error.

If a method fails, diagnose why.

Correct implementation defects.

Produce counterexamples for invalid assumptions.

Improve the method when the evidence supports an improvement.

Reject mechanisms that merely reproduce established algorithms without meaningful value.

Do not stop after a passing unit test.

Do not stop after implementing the first proposed algorithm.

Do not stop after obtaining one favorable benchmark.

Complete the relevant development investigation, select the strongest supported method, freeze a confirmatory evaluation, execute substantial experiments, analyze the failures, and verify the final evidence.

The ultimate research objective is not to produce a large quantity of code.

It is to determine whether meaningful future recovery alternatives can be preserved efficiently during irreversible speculative scheduling, and whether the resulting method provides a differentiated scientific contribution to automated planning and scheduling.

If the evidence establishes that contribution, demonstrate precisely how, where, and why.

If the strongest generic methods already solve the problem adequately, report that honestly and identify the remaining empirical insight.

Preserve the original PARSEC-VL methodology throughout.

Deliver research that is mathematically correct, experimentally rigorous, independently verifiable, reproducible, and defensible before a skeptical ICAPS program committee.

**Complete the scientific investigation, not merely the implementation.**