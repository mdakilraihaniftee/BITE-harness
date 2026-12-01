# PARSEC-VL — ICAPS 2027 Research Continuation: Closed-Loop Contingent Scheduling, Production Integration, and Final Scientific Evaluation

## Project identity

**Project:** PARSEC-VL — Parallel Adaptive Reasoning with Speculative Execution and Constrained Tool Budgets

**Target venue:** International Conference on Automated Planning and Scheduling (ICAPS 2027)

**Repository:** `/home/ai5377/BITE-harness`

**Expected active research branch:** `icaps_27`

**Original course branch:** `proj654`

Verify the actual repository state before proceeding.

**Your role:** Senior automated planning researcher, stochastic scheduling specialist, parallel computing engineer, experimental scientist, and research software developer.

---

# PART I — YOUR MISSION

## 1. Overall objective

You are continuing an existing research project that has already undergone extensive implementation, parallel computing experiments, performance optimization, exact-reference development, and controlled scientific investigation.

The previous research phase is substantially complete as an offline investigation.

However, it did not establish a sufficiently differentiated algorithmic contribution for a competitive ICAPS long paper.

Your task is to address the remaining limitations through:

1. More expressive conditional scheduling problems.
2. Multiple unresolved observations and contingent obligations.
3. Closed-loop speculative scheduling.
4. Faithful integration into the existing production PARSEC-VL runtime.
5. Atomic global and per-actor budget protection.
6. Stronger planning baselines.
7. Exact nonanticipative reference comparisons.
8. Evidence-driven algorithmic refinement.
9. Significant controlled and practical experiments.
10. Complete reproduction scripts and final research documentation.

The provisional research direction is:

**Closed-loop, budget-feasible speculative scheduling of conditional tool graphs under irreversible resource consumption.**

The central question is:

> Can an online planner improve speculative execution decisions as partial observations arrive, while preserving the feasibility of future mandatory work under shared renewable resources and irreversible nonrenewable budgets?

The existing PARSEC-VL architecture must remain the foundation.

Do not redesign the entire project.

Do not replace the existing model, scheduler, Monte Carlo evaluator, or multi-agent organization without a scientifically necessary reason.

The final contribution should be a meaningful improvement or specialization of existing planning methodology, not a completely new research direction.

---

## 2. What counts as success

Success is not merely:

- More passing tests.
- More code.
- A larger benchmark.
- Another simulator.
- Another speculative policy name.
- A higher CPU scaling number.
- A mathematically correct but already established inequality.

Success means establishing a meaningful planning limitation, developing a justified improvement, and demonstrating that improvement against strong alternatives.

The research must establish, where supported:

- What existing methods cannot do effectively.
- Why that limitation arises.
- What our method changes.
- Why that change is scientifically meaningful.
- Whether the resulting benefit survives planning overhead.
- Whether the improvement works through the actual runtime.
- Which assumptions limit the result.
- How it differs from the closest existing research.

If the experiments do not support the proposed algorithm, reject or refine it.

Do not manufacture novelty or favorable results.

---

# PART II — UNDERSTAND THE EXISTING PROJECT

## 3. Original PARSEC-VL methodology

PARSEC-VL extends OpenVLHarness, a tool-augmented visual-language agent framework.

The system supports:

- Visual grounding.
- OCR.
- Zoom and image cropping.
- Depth estimation.
- Other existing visual tools.
- A coordinator and multiple worker agents.
- Agent-specific evidence and memory.
- Optional communication.
- Shared computational services.
- Global and actor-specific budgets.

Its three main parallel-computing mechanisms are:

### A. Dependency-aware task scheduling

Operations are represented through dependency graphs.

Independent operations may execute concurrently, while dependent operations wait for valid inputs.

### B. Multicore Monte Carlo planning

The system evaluates alternative execution policies using:

- Heuristic evaluation.
- Sequential Monte Carlo.
- Process-parallel Monte Carlo.
- Adaptive rollout counts.
- Warm process pools.
- Planning deadlines.
- Deterministic rollout identities.

### C. Speculative execution

Authorized alternative operations may start before their necessity is known.

Speculative evidence remains isolated until valid adoption.

Already-dispatched work remains charged even if its result becomes unnecessary.

These mechanisms must be preserved.

---

## 4. Existing execution modes

| Mode | Purpose |
|---|---|
| OFF | Original harness execution |
| E0 | Sequential FIFO |
| E1 | Parallel FIFO |
| E2 | Critical-path scheduling |
| E3 | Evaluated action plans without speculation |
| E4 | Fixed-width speculation |
| E5 | Selective speculation and bounded replanning |

Existing E5 performance profiles:

```text
baseline
optimized
further
```

The new research method must be opt-in.

Preserve historical execution profiles for matched comparisons.

Do not silently alter previous baseline definitions.

---

## 5. Important historical performance evidence

The earlier project established:

| Experiment | Reported result |
|---|---|
| Independent waiting-task concurrency | 28.48× at 32 workers |
| Fixed visual-tool DAG | Approximately 1.30–1.31× tool-span speedup |
| Fixed-work multicore Monte Carlo | Approximately 12–12.5× at 16 warm processes |
| First four-worker E5 optimization | 19.2% latency reduction |
| Independent repeat | 14.2% latency reduction |
| Further one-worker parallel optimization | 7.0–8.1% latency reduction |
| Grounding-to-crop enqueue wait | 424 ms → 1.7 ms |
| Associated answer-ready latency | 724 ms → 680 ms |

These results belong to different experimental conditions.

Do not combine them into a single acceleration claim.

The 28.48× result is waiting-task concurrency, not CPU-bound speedup.

The Monte Carlo result is genuine CPU-process parallelism, but it does not establish end-to-end visual-agent acceleration.

The historical real Qwen evaluation on 12 held-out counting tasks reported:

| Metric | OFF | Optimized E5 | Further E5 |
|---|---:|---:|---:|
| Completed | 12/12 | 12/12 | 12/12 |
| Mean latency | 6.856 s | 6.718 s | 6.882 s |
| Exact answers | 5/12 | 6/12 | 6/12 |
| Declared action plans | 0 | 0 | 0 |

There was no established real-task speedup.

There was no established statistical quality noninferiority.

These runs did not exercise the declared conditional-plan machinery.

Do not repeat a large counting-only experiment merely to increase the number of real tasks.

---

# PART III — UNDERSTAND THE LATEST ICAPS RESEARCH INVESTIGATION

## 6. Existing research infrastructure

The previous agent implemented a research package under:

```text
openvlharness/parsec_vl/research/
```

Important reported modules include:

```text
reference.py
independent.py
policies.py
```

Inspect the complete package and determine its actual structure.

The previous investigation also delivered:

```text
docs/ICAPS2027_RESEARCH_REPORT.md
docs/icaps2027/REPRODUCIBILITY.md
docs/icaps2027/SOURCE_AUDIT.md
docs/icaps2027/LITERATURE.md
docs/icaps2027/REAL_TOOL_PLAN.md

scripts/parsec.py
scripts/verify_icaps_research.sh
scripts/icaps_research_stress.py
```

Important existing result directories include:

```text
outputs/parsec_vl/icaps2027/
outputs/parsec_vl/icaps2027/heldout-final/
outputs/parsec_vl/icaps2027/delivery/
```

The previous delivery includes source and evidence archives.

Verify their identities and inspect actual source and raw results.

Do not rely solely on this prompt's summary.

---

## 7. Previously validated exact reference

The prior agent implemented an exact nonanticipative solver for finite conditional scheduling problems.

The reference supports:

- Finite acyclic dependency graphs.
- Fixed nonnegative dispatch costs.
- Global and per-actor budgets.
- Renewable resource pools.
- Discrete operation durations.
- Finite joint scenario distributions.
- Conditional activation.
- Speculative execution eligibility.
- Reusable paid work.
- Completion-event decision epochs.
- Answer-ready and resource-drained times.

The exact solver enumerates legal dispatch combinations at observable decision states.

It does not reveal sampled future outcomes to the policy.

It updates the compatible scenario set using observations and elapsed completion-event information.

The solver uses rational arithmetic and rejects policies that fail robust completion in the primary setting.

The independent exhaustive enumerator agreed on 21 validation cases.

All 40 development and 80 frozen instances were solved.

An independent external audit subsequently reran:

- The targeted 61-test suite.
- The smoke demonstration.
- All 40 development instances.
- All 80 frozen instances.
- Figure and table generation.

The operational results reproduced exactly.

Timing measurements varied, as expected.

The previous full verification reported:

```text
895 Python tests passed
451 subtests passed
```

The external audit did not independently rerun all 895 tests.

Preserve this distinction.

---

## 8. Existing reference limitations

The current solver is exact only within its declared finite completion-event decision class.

It does not establish unrestricted continuous-time optimality.

It currently excludes or restricts:

- Arbitrary newly generated plans.
- Unrestricted replanning.
- Physical cancellation decisions.
- Pending reservation semantics.
- Load-dependent service durations.
- Unbounded stochastic processes.
- Arbitrary conditional observation structures.
- Visual-answer correctness.

Do not remove these qualifications.

If the new research expands the reference model, establish precisely which properties remain exact.

---

## 9. Most important negative finding

The actual production E5 speculation selector was adapted to 24 matched instances.

These cases had:

- One actor.
- A fixed primary lead.
- One fallback.
- Two principal choices: speculate or wait.
- A reactive promotion rule.
- Known evaluation distributions.

All three E5 profiles selected operationally optimal decisions on all 24 cases.

The measured operational regret was zero.

This is scientifically important.

It means our original hypothesis that E5 necessarily makes significantly suboptimal decisions was not supported on that matched problem class.

Do not attempt to solve this nonexistent operational gap by adding unnecessary complexity.

---

## 10. Existing planning overhead and model-error findings

The previous investigation measured:

| Source | Reported mean effect |
|---|---:|
| Further E5 root deliberation | 27.63 ms |
| Optimized E5 root deliberation | 27.74 ms |
| Original E5 root deliberation | 58.86 ms |
| Cheap heuristic operational regret | 8.33 ms |
| Cheap heuristic root decision time | Approximately 0.06 ms |
| Reversed outcome prior | +162.29 ms operational objective |
| Shortened primary duration estimate | +39.79 ms operational objective |

The prior's effect was considerably larger than the measured root deliberation cost.

This suggests that accurately solving an incorrect operational model can be worse than approximately solving a correct one.

Additional Monte Carlo computation cannot eliminate systematic model bias.

An external exploratory audit also evaluated 720 selector decisions across ten seeds:

| Rollouts | Decisions | Suboptimal selections | Mean regret | Mean decision time |
|---:|---:|---:|---:|---:|
| 16 | 240 | 16 | 9.77 ms | 0.49 ms |
| 64 | 240 | 3 | 0.81 ms | 1.71 ms |
| 256 | 240 | 0 | 0 ms | 5.33 ms |

These are reported external exploratory measurements, not necessarily stored in the repository.

They used an in-process selector adapter rather than complete production execution.

Reproduce them if needed.

Do not claim universal optimality from the absence of errors in a finite sample.

Do not tune a new policy on these previously examined instances and then present them as untouched held-out evidence.

---

# PART IV — THE PREVIOUS EXPERIMENTAL POLICY

## 11. Scenario-aware budget admission

The previous agent implemented an experimental policy that protects future mandatory work under irreversible dispatch charges.

Let:

- \(P(h)\) be the set of paid operations under observed history \(h\).
- \(A\) be a proposed dispatch batch.
- \(M(\omega)\) be the mandatory operations in compatible scenario \(\omega\).
- \(c_j(S)\) be the cost of operation set \(S\) against budget coordinate \(j\).
- \(B_j\) be the relevant global or actor budget.

The admission test requires:

\[
c_j(P(h)\cup A\cup M(\omega))\leq B_j
\]

for every compatible scenario and every budget coordinate.

Reusable paid operations count once.

The previous reference implementation exposes this logic through a function such as:

```python
ref.viable_budget(state, proposal)
```

Verify the actual implementation.

---

## 12. Analytical example

Consider a running primary operation.

Three tool-budget units remain.

Depending on its outcome:

```text
Outcome A requires:
    A1 → A2

Outcome B requires:
    B1 → B2 → B3
```

All operations cost one unit.

Starting A1 early consumes one unit.

If B becomes necessary, another three units are required.

Therefore, this dispatch can destroy future budget feasibility.

Starting B1 early is different:

- If A becomes necessary, B1 plus A1 and A2 cost three units.
- If B becomes necessary, B1 is reusable and only B2 and B3 remain.

Both outcomes remain feasible.

The previous smoke example reported:

| Policy | Completion | Operational objective |
|---|---:|---:|
| Wait/FIFO | 100% | 4,375 ms |
| Fixed speculation | 50% | Infeasible under robust requirement |
| Legacy-screen projection | 50% | Infeasible under robust requirement |
| Contingent policy | 100% | 4,000 ms |
| Exact nonanticipative | 100% | 4,000 ms |
| Clairvoyant | 100% | 3,375 ms |

The objective includes time and weighted charged cost.

It is not pure wall-clock latency.

This example demonstrates a meaningful difference between checking an immediate spending cap and preserving the feasibility of future mandatory work.

However, it does not by itself establish a novel algorithm.

---

## 13. Previous theoretical characterization

Under restricted assumptions, the prior agent established that the set-union admission test is necessary and sufficient for the existence of a robust budget-feasible continuation.

The assumptions include:

- Finite declared mandatory graphs.
- Fixed dispatch charges.
- Successful required data prerequisites.
- Observable unconditional guards.
- Feasible physical admission.
- No deadlines.
- Eventual resource release.
- Correct reuse of paid operations.

Necessity follows because every compatible scenario must accommodate both paid work and its mandatory continuation.

Sufficiency follows through waiting, observation revelation, and topological completion of required work.

This is a scoped budget-feasibility result.

It does not automatically extend to:

- Unknown future plans.
- Arbitrary retries.
- Dynamic tool costs.
- Mutable artifacts.
- Unmodeled failures.
- Cross-agent obligations that have not been declared.
- Deadlines.
- Unrestricted cancellation.
- Visual-answer correctness.

Investigate these assumptions carefully before integrating the rule into production.

---

## 14. Previous frozen evaluation

All 80 frozen instances were solved.

| Policy | Robust instances | Mean robust objective | Mean optimality gap |
|---|---:|---:|---:|
| Sequential | 80/80 | 3813.06 ms | 16.19% |
| FIFO | 80/80 | 3557.25 ms | 8.03% |
| Critical-path list | 80/80 | 3532.25 ms | 7.10% |
| Fixed width 1 | 62/80 | 3217.82 ms | 8.30% |
| Legacy-screen projection | 66/80 | 3152.35 ms | 1.46% |
| Summed reservation | 80/80 | 3414.56 ms | 3.49% |
| Further E5 matched slice | 24/24 | 1987.08 ms | 0% |
| Selected contingent policy | 80/80 | 3322.88 ms | 1.20% |
| Best fixed policy | 80/80 | 3321.69 ms | 1.11% |
| Exact nonanticipative | 80/80 | 3289.75 ms | 0% |
| Clairvoyant | 80/80 | 3015.19 ms | Not applicable |

Important:

The objective means for different robust subsets cannot be directly subtracted.

Only matched feasible comparisons support objective differences.

The strongest positive result was:

```text
Legacy-screen projection: 66/80 robust instances
Contingent policy:        80/80 robust instances
```

This is a 17.5 percentage-point improvement in the fraction of instances robust across all modeled scenarios.

Mean scenario-weighted completion probability improved from 93% to 100%.

These are two different metrics.

The policies tied exactly on operational objective in the 66 jointly robust instances.

The new policy:

- Saved 209.38 ms of objective against critical-path scheduling.
- Saved 91.69 ms against summed reservation.
- Saved 61.19 ms against fixed-order contingent admission.
- Did not outperform the best fixed reference.

The best fixed reference was better by 1.19 ms on average, with a paired interval spanning zero.

Do not describe this as a successful general performance improvement over E5.

---

# PART V — THE CURRENT RESEARCH GAPS

## 15. Gap 1: the experimental policy is not integrated into production

The previous external audit confirmed that these production files remained byte-for-byte unchanged from the frozen baseline:

```text
openvlharness/parsec_vl/controller.py
openvlharness/parsec_vl/scheduler.py
openvlharness/parsec_vl/montecarlo.py
openvlharness/parsec_vl/resources.py
openvlharness/parsec_vl/plans.py
openvlharness/multi_agent/budget.py
```

The new contingent policy exists in the research framework.

It has not been integrated into actual visual-plan execution.

The previous 18 CPU-only visual fixtures exercised existing PARSEC-VL policies.

They did not execute the new admission mechanism.

This is the most important engineering gap.

The new work must establish a genuine execution path from declared conditional plans through the new policy into the existing production scheduler, artifact system, and budget ledger.

---

## 16. Gap 2: the legacy comparison is a projection

The reported 66/80 robust completion result does not establish that actual production E5 fails on 14 of 80 real investigations.

The legacy projection reproduces one aspect of E5's budget screen inside the abstract scheduling model.

It is not the complete production controller.

The previous direct production match covered only 24 single-fallback instances.

We need:

1. A faithful mapping of production-supported conditional plans.
2. An explicit statement of semantics that cannot currently be mapped.
3. Direct runtime comparisons wherever possible.
4. A common execution framework for legacy-inspired and proposed admission variants where production cannot originally represent the new conditional obligations.

Never label a projected baseline as actual production E5.

---

## 17. Gap 3: the primary benchmark is structurally too simple

The independently inspected frozen benchmark contained:

```text
80 instances
24 deterministic instances
56 instances with exactly two scenarios
0 instances with more than two scenarios
72 single-actor instances
8 two-actor instances
0 instances with multiple unresolved guard sources
0 instances with nonunit dispatch charges
```

Graph sizes ranged from three to seven operations.

The separate larger stress collection contained 18 instances with 12, 16, or 24 operations and nonunit charges.

All 18 exact searches reached their configured limits.

Therefore, the primary benchmark does not adequately exercise:

- Progressive revelation of uncertainty.
- Several unresolved observations.
- Multiple contingent obligations.
- Heterogeneous irreversible costs.
- Complex cross-agent budget interaction.
- Delayed reactive speculation.
- Adaptive changes in action preference.

This is a central scientific limitation.

---

## 18. Gap 4: posterior-aware ranking did not outperform static ranking

The selected experimental policy used posterior-weighted speculative ranking.

On development instances, it performed slightly better than the static-prior variant.

On the 80 frozen instances, their aggregate operational objectives tied exactly.

Disabling speculation after the root caused only approximately 1.25 ms mean degradation.

This indicates that the benchmark did not provide many valuable opportunities for closed-loop adaptation.

It does not prove that posterior-aware scheduling is universally ineffective.

The next phase must determine whether meaningful adaptive policy value emerges when observations arrive progressively.

---

## 19. Gap 5: novelty is still unresolved

The scenario-aware admission rule is mathematically reasonable.

However, it resembles established safe-state admission and conditional resource-feasibility methods.

The previous literature investigation did not deliver a complete matched comparison against the closest published method.

Consequently, we cannot yet claim a new algorithm merely because it combines:

- Conditional graphs.
- Irreversible budgets.
- Speculation.
- Posterior ranking.
- Monte Carlo evaluation.

The final contribution must be established against prior work.

---

# PART VI — FINAL RESEARCH HYPOTHESIS

## 20. Proposed central hypothesis

The new investigation should test the following hypothesis:

> When several uncertain obligations remain unresolved, speculative execution decisions should depend on both the evolving feasible budget region and the evolving conditional value of alternative work. A closed-loop policy that jointly accounts for these properties may preserve completion and realize more useful parallelism than static, locally budget-aware, or unnecessarily conservative strategies.

This hypothesis must be tested.

Do not treat it as an established result.

The actual contribution may ultimately be one of:

- More effective scenario-aware admission.
- A closed-loop conditional dispatch policy.
- A useful adaptive policy-class specialization.
- A lower-cost method for computing feasible speculative choices.
- A principled interaction between budget feasibility and planning effort.
- A rigorous empirical characterization showing that simpler policies are sufficient.

Choose the smallest contribution supported by evidence.

---

## 21. Research questions

### RQ1 — Adaptive policy value

When does a genuinely adaptive execution policy outperform the best policy in a well-defined fixed or static policy class?

### RQ2 — Irreversible budget feasibility

How do partially revealed obligations, reusable work, heterogeneous costs, and shared actor budgets affect safe speculative dispatch?

### RQ3 — Production execution

Can the proposed admission and scheduling decisions be implemented faithfully through the existing PARSEC-VL runtime without violating concurrency, artifact, or budget semantics?

### RQ4 — Practical performance

Does the selected method improve operational objectives, completion, or the latency–cost frontier after including actual planning and admission overhead?

### RQ5 — Novelty

What precise improvement remains distinct from the closest published planning and scheduling methods?

---

# PART VII — PHASE 0: PRESERVATION AND REPRODUCTION

## 22. Freeze the current research state

Before editing, record:

```bash
pwd
git status --short
git branch --show-current
git rev-parse HEAD
```

Determine:

- Current branch and commit.
- Existing uncommitted changes.
- Historical baseline identities.
- Latest research source identity.
- Existing output manifests.
- Python and dependency versions.
- Available CPU allocation.
- GPU inventory and existing service state, if relevant.

Create a checksummed, recoverable snapshot of the current state.

Do not reset or discard user changes.

Do not overwrite historical experiment outputs.

Do not commit or push.

Use isolated baseline execution where necessary.

Verify the actual imports used by subprocesses and Monte Carlo workers.

Strengthen source fingerprinting to cover all relevant imported project files and configuration dependencies, not only a small manually selected research-file list.

---

## 23. Reproduce the previous research baseline

Execute the existing research smoke tier.

Verify the archived 80-instance results and provenance.

Run the targeted reference and scheduling tests.

If practical, reproduce the development and frozen evaluation using the existing source.

Compare operational quantities against archived results.

Expected timing variability is acceptable.

Unexplained differences in exact objectives, legal decisions, completion, or costs must be investigated before continuing.

Do not redesign the experimental infrastructure until the previous baseline is established.

---

## 24. Audit actual production plan semantics

Inspect:

```text
plans.py
controller.py
scheduler.py
resources.py
montecarlo.py
harness.py
multi_agent/budget.py
```

Also inspect relevant agent orchestration and artifact-management modules.

Determine precisely:

- What an alternative branch represents.
- Whether alternatives are competing ways to satisfy the same goal.
- Whether several branches can become independently mandatory.
- How fallback activation occurs.
- What the model explicitly authorizes.
- When tool arguments become available.
- Which operation identities remain reusable.
- Which branch failures trigger promotion.
- Which conditional observations are publicly available.
- When pending reservations become irreversible charges.
- What information is shared across actors.
- How replanning modifies future obligations.

This audit is critical.

The offline conditional model must not be silently imposed on production OR-style fallback semantics if the two meanings differ.

Produce a mapping table:

| Research concept | Production equivalent | Mapping status | Limitation |
|---|---|---|---|
| Mandatory operation | Actual source concept | Exact/partial/missing | Explain |
| Conditional activation | Actual source concept | Exact/partial/missing | Explain |
| Paid reusable operation | Actual source concept | Exact/partial/missing | Explain |
| Actor budget | Actual source concept | Exact/partial/missing | Explain |
| Compatible scenarios | Actual source concept | Exact/partial/missing | Explain |

The resulting mapping determines the integration strategy.

---

# PART VIII — PHASE 1: EXPAND THE EXACT RESEARCH MODEL

## 25. Preserve the existing exact solver

The current solver has been validated.

Do not rewrite it unnecessarily.

Extend its existing representation only where required to support the new research questions.

Maintain compatibility with all previous reference instances.

Existing exact results must remain reproducible.

---

## 26. Add multiple observable uncertainty sources

Create instances with at least two distinct observable outcome sources.

For example:

```text
Observation P1
Observation P2
```

Their outcomes may jointly determine which operations become necessary.

One observation can arrive while another remains unresolved.

The policy must reconsider which speculative operations are worthwhile without access to the future outcome.

Initially, use multiple unconditional probes because that structure fits the existing guard model more closely.

Conditional probes can be investigated later only if needed.

Do not immediately introduce arbitrary conditional planning semantics.

---

## 27. Add finite joint scenario distributions

Support instance families with:

- Three compatible scenarios.
- Four compatible scenarios.
- Additional scenarios where exact solving remains tractable.

Include both:

### Independent outcomes

The first observation does not change the probability of the second outcome.

### Correlated outcomes

Observing the first outcome changes the posterior distribution over the second.

For example:

| Scenario | P1 result | P2 result | Probability |
|---|---|---|---:|
| W1 | Success | Success | 0.45 |
| W2 | Success | Failure | 0.05 |
| W3 | Failure | Success | 0.10 |
| W4 | Failure | Failure | 0.40 |

The policy must derive updated probabilities from the still-compatible scenarios.

It must not access scenario identities containing hidden future outcomes.

The information available to actual policy implementations must be represented through an explicit observable-state interface.

---

## 28. Add nonunit irreversible costs

Include operations with costs such as:

```text
1
2
3
```

These costs represent declared nonrenewable budget consumption.

Do not confuse weighted experimental costs with physical tool-call counts.

If the production ledger currently charges one unit per physical call, determine whether weighted charges can be supported through a narrow compatible extension.

If not:

- Evaluate weighted costs in the abstract model.
- Keep physical production validation on its actual unit-charge semantics.
- Clearly distinguish the two.

Do not silently change real tool-budget behavior.

---

## 29. Add multiple actor obligations

Construct problems where:

- Two actors have independent uncertain continuations.
- Both share a global budget.
- Each has an individual budget.
- A speculative operation by actor A can reduce the feasible future choices of actor B.
- One actor's observation may release part of the shared obligation.

The exact reference must account for joint scenario compatibility and all budget coordinates.

Independent per-actor admission is not sufficient to protect a shared global budget.

Initially keep the number of actors small.

Increase actor counts only after measuring exact solver complexity.

---

## 30. Add reusable prefixes and overlapping obligations

Create instances in which several possible future continuations share some operations.

Examples:

```text
Branch A:
    X → A1 → A2

Branch B:
    X → B1
```

Here, X is reusable if it is the same valid authorized operation under both continuations.

More complex cases should distinguish:

- Identical operation identities.
- Different operations with identical tool names.
- Different image artifacts.
- Different actor ownership.
- Different argument versions.

Do not award reuse credit merely because two tool requests look similar.

Production reuse must obey existing artifact and evidence ownership semantics.

---

## 31. Add resource contention and waiting decisions

Create cases where immediately dispatching an eligible speculative action can delay a future mandatory operation.

For example:

```text
A long speculative action can start now.
A short mandatory action may become ready after the next observation.
Both need the same capacity-one resource.
```

The optimal policy may deliberately leave a resource unused temporarily.

Ensure the exact solver supports waiting.

Compare this with work-conserving heuristics that immediately dispatch available operations.

Do not assume maximal immediate resource utilization always minimizes the objective.

---

## 32. Exactness and computational limits

Initially target:

```text
4–8 operations
2 observation sources
3–4 scenarios
1–2 actors
1–2 renewable resource pools
Nonunit integer costs
Finite positive integer durations
```

Extend only if tractable.

Use:

- Memoization.
- Canonical observable states.
- Deterministic action ordering.
- Safe state merging.
- Explicit search limits.
- Independently verified pruning.

If larger instances reach their limits, report `LIMIT`.

Do not claim exact optimality for incomplete searches.

Preserve the completion-event policy restriction unless a stronger result is established.

---

# PART IX — PHASE 2: ESTABLISH WHETHER ADAPTIVITY ACTUALLY MATTERS

## 33. Define the adaptive policy value

Let:

\[
V^*_{\mathrm{adaptive}}
\]

be the exact optimal value within the defined nonanticipative completion-event policy class.

Let:

\[
V^*_{\mathrm{static}}
\]

be the best value achievable in a precisely defined static policy class.

Define:

\[
G_{\mathrm{adapt}}
=
V^*_{\mathrm{static}}
-
V^*_{\mathrm{adaptive}}.
\]

This measures the operational value of expanding the policy class from static to adaptive under matched constraints.

The comparison is meaningful only when:

- Both use identical information before execution.
- Both obey the same resource and budget constraints.
- Both satisfy the same completion requirement.
- The static class is a genuine subset of the adaptive class.
- Objectives are matched.

Do not assume the difference is large.

Measure its distribution across instances.

---

## 34. Define static policy classes precisely

The previous best fixed reference may include reactive promotion, even if its initial speculation decision is fixed.

Therefore, do not use the ambiguous word "static" without defining it.

Implement or evaluate distinguishable classes:

### Class S0 — No speculation

Wait for activation before dispatching alternative work.

### Class S1 — Fixed initial speculative subset

Choose an initial speculative subset using the declared prior.

After execution begins, do not add newly speculative branches.

Mandatory work can still execute when activated.

### Class S2 — Fixed-priority reactive policy

Use a fixed ordering throughout execution.

Respond to revealed conditions and perform feasibility checks, but do not adapt speculative rankings to posterior information.

### Class S3 — Posterior-aware reactive policy

Recompute speculative priorities from observed information at supported decision epochs.

### Class S4 — Exact nonanticipative policy

Choose from the full legal decision space in the declared reference model.

The classes must be described mathematically and operationally.

Where necessary, split a baseline into several variants to isolate different sources of adaptation.

Do not give the static baseline weaker budget protection merely to create an apparent advantage for adaptive ranking.

---

## 35. Separate feasibility adaptation from ranking adaptation

This is an essential experiment.

Construct a factorial comparison:

| Policy | Admission | Ranking | Post-root speculation |
|---|---|---|---|
| A | Legacy-inspired | Fixed | Allowed |
| B | Scenario-aware | Fixed | Allowed |
| C | Scenario-aware | Static-prior selective | Allowed |
| D | Scenario-aware | Posterior-selective | Allowed |
| E | Scenario-aware | Posterior-selective | Disabled |
| F | Scenario-aware | Proposed refined ranking | Allowed |

Use the same mandatory scheduling rule when isolating speculative admission and ranking.

This allows separate measurement of:

- Benefit of stronger budget protection.
- Benefit of selective ranking.
- Benefit of posterior conditioning.
- Benefit of reconsidering speculative work after observations.
- Benefit of any new decision refinement.

A policy must not receive credit for posterior ranking if its improvement actually comes from using safer budget admission.

---

## 36. Investigate the value of future information

Distinguish:

\[
V^*_{\mathrm{clairvoyant}}
\]

from the optimal nonanticipative value.

Calculate:

\[
G_{\mathrm{information}}
=
V^*_{\mathrm{adaptive}}
-
V^*_{\mathrm{clairvoyant}}.
\]

This is the value of unavailable future information under matched assumptions.

Do not interpret this gap as something a better online planner must close.

The planner cannot acquire future tool outcomes simply by performing more Monte Carlo rollouts.

Compare:

```text
Static-policy restriction
Adaptive selection error
Unavailable information advantage
Deliberation overhead
```

These are different limitations.

---

## 37. Construct minimal diagnostic counterexamples

Develop hand-verifiable instances illustrating:

1. Static and adaptive policies tie.
2. Adaptive ranking strictly improves the objective.
3. A second observation changes the best speculative action.
4. Early speculation is useful but unsafe.
5. A different speculative branch is safe because of reuse.
6. Shared actor budgets invalidate locally safe decisions.
7. Summed reservation rejects a useful feasible dispatch.
8. Incorrect priors reduce decision quality without violating budget safety.
9. Waiting preserves a resource for future necessary work.
10. Additional planning costs more than the improvement it produces.

These are analytical diagnostics, not representative workload performance evidence.

Keep them separate from the frozen evaluation.

---

## 38. Development decision checkpoint

After completing the expanded development study, determine:

- Is the adaptive-versus-static gap meaningful?
- Does scenario-aware admission remain effective?
- Does the posterior-aware policy recover adaptive value?
- Are its remaining gaps caused by ranking, candidate coverage, or estimation?
- Is additional deliberation justified?
- Can the promising decision rule be integrated into production?

If adaptive and fixed policies continue to tie, do not force adaptive planning as the contribution.

Instead, investigate a narrower empirically supported refinement or conclude that the hypothesis is not established.

---

# PART X — PHASE 3: DEVELOP THE SMALLEST JUSTIFIED ALGORITHM

## 39. Candidate organization

The proposed production policy should conceptually perform:

```text
Authorized conditional plan
        ↓
Observe current execution state
        ↓
Update compatible scenarios
        ↓
Calculate feasible future obligations
        ↓
Identify safe speculative dispatches
        ↓
Rank safe candidates
        ↓
Choose inexpensive or Monte Carlo evaluation
        ↓
Atomically admit work
        ↓
Execute using existing scheduler
        ↓
Observe results, adopt, prune, reconsider
```

This is an architectural starting point.

Do not implement every component as a new module.

Reuse existing controller, scheduler, Monte Carlo, and ledger capabilities.

---

## 40. Research option A: better closed-loop ranking

The existing policy uses a relatively inexpensive latency-minus-waste proxy.

Inspect its assumptions.

Investigate whether a more informative score can estimate:

- Expected hidden execution time.
- Probability of future reuse.
- Remaining dependency-chain duration.
- Irreversible cost.
- Opportunity cost of consuming scarce budget.
- Resource interference with necessary work.
- Value of waiting for the next observation.

A possible decision quantity is:

\[
\widehat{\Delta}(a\mid h)
=
\widehat{J}_{\mathrm{wait}}(h)
-
\widehat{J}_{\mathrm{dispatch}\ a}(h).
\]

The policy considers only feasible candidate actions.

A positive score is useful only if the approximation predicts meaningful operational benefit.

Do not claim this formula itself is novel.

Potential novelty must come from a justified specialization that improves decisions on the studied constraint structure.

Compare against:

- Existing latency-minus-waste ranking.
- Fixed ordering.
- Static-prior ranking.
- Posterior ranking.
- Existing E5 Monte Carlo evaluation.
- Exact candidate evaluation where tractable.

---

## 41. Research option B: preserve the contingent budget frontier

A speculative dispatch can be robustly feasible but still consume budget that would be useful for future speculation.

Therefore, binary safe/unsafe admission may not fully characterize the decision value.

Investigate the residual budget vector for each compatible scenario:

\[
r_j(\omega,h)
=
B_j-c_j(P(h)\cup M(\omega)).
\]

This describes the remaining slack against budget coordinate \(j\) in scenario \(\omega\).

For a proposed action batch, examine how the residual slack changes.

A candidate that consumes valuable shared slack may reduce useful future scheduling options even though robust mandatory completion remains feasible.

Investigate whether this structure supports:

- A cheap dominance rule.
- Better speculative candidate ordering.
- Removal of clearly inferior candidates.
- A small useful analytical bound.
- An efficient representation of contingent obligations.

Do not assume all such dominance relations are valid.

Search for counterexamples with the exact reference.

If a proposed rule changes resource or future-policy possibilities, comparing only residual budget vectors may be insufficient.

Retain the refinement only if it is theoretically justified or empirically useful and honestly scoped.

---

## 42. Research option C: improve candidate-policy coverage

If the exact adaptive reference substantially outperforms the existing reactive policy, inspect the optimal policy traces.

Determine what decisions are missing.

Possible missing behaviors include:

- Waiting before speculating.
- Launching a different branch after partial information.
- Selecting more than one safe speculative operation.
- Preserving a resource for a likely future obligation.
- Reordering speculative prefixes across agents.

Add only the smallest missing policy structure.

Do not replace E5 with an unrestricted exact planner.

Use the exact solver as an offline diagnostic and preserve Monte Carlo as an available production backend.

---

## 43. Research option D: reduce planning effort

The earlier study established that simple matched decisions were operationally optimal but relatively expensive to evaluate.

After expanding the workload, investigate whether planning complexity can be matched to decision difficulty.

Potential refinements:

- Analytical evaluation of simple candidate structures.
- A low-cost feasible heuristic.
- Adaptive paired candidate elimination.
- Candidate-specific rollout allocation.
- Existing Monte Carlo for difficult unresolved decisions.

Evaluate at least:

```text
Heuristic only
16 rollouts
64 rollouts
256 rollouts
Existing adaptive evaluator
Existing further E5
Proposed decision-effort policy
```

These rollout counts are exploratory settings, not predetermined production parameters.

Use multiple independent planner seeds.

Measure selection error, operational regret, and total objective including planning overhead.

Do not declare that 256 rollouts guarantee optimal selection.

---

## 44. Research option E: robustness to model error

Because incorrect outcome priors previously caused much larger regret than finite sampling, include operational-model uncertainty.

Keep feasibility support separate from probability estimates.

In particular:

- Incorrect probabilities must not remove still-possible mandatory continuations from robust admission.
- A predicted probability of zero does not justify removing an actually possible branch unless the support model establishes impossibility.
- Updating rankings must not silently weaken safety guarantees.

Investigate controlled errors in:

- Outcome probabilities.
- Duration estimates.
- Correlation assumptions.
- Service occupancy predictions.

Possible minimal refinements include probability smoothing, conservative sensitivity analysis, or a cheap robustness-aware decision rule.

Do not introduce a new learned prediction model unless there is compelling evidence that the existing methodology cannot address the relevant issue.

Training a new VLM is outside scope.

---

## 45. Method selection

Conduct bounded development iterations.

For each attempted refinement record:

```text
Hypothesis
Confirmed limitation
Method
Source identity
Development manifest
Baseline
Measured objective
Completion
Planning cost
Failure cases
Closest prior work
Decision: accept / refine / reject
```

Initially investigate no more than three major candidate refinements.

Retain one coherent final method.

A combination is acceptable only when the mechanisms solve a common identified problem and the ablations demonstrate their individual roles.

Do not keep tuning until a favorable result appears.

---

# PART XI — PHASE 4: PRODUCTION INTEGRATION

## 46. Mandatory objective

The final selected policy must execute through the actual PARSEC-VL runtime for a supported finite class of declared conditional investigations.

Do not deliver another disconnected offline simulator and describe it as production improvement.

The implementation should use:

- Existing plan validation.
- Existing tool authorization.
- Existing DAG scheduler.
- Existing resource pools.
- Existing shared budget ledger.
- Existing artifact registry.
- Existing evidence isolation.
- Existing event tracing.
- Existing controller lifecycle.

Do not build a second general-purpose runtime.

---

## 47. Preserve production semantics

The existing plan representation may express competing alternatives rather than arbitrary combinations of mandatory scenario obligations.

If the current representation is insufficient, add a narrowly scoped optional execution contract for declared conditional obligations.

The contract may specify:

```text
Plan identity
Authorized operation identities
Actor assignments
Data dependencies
Observable activation conditions
Required continuations
Speculative eligibility
Declared costs
Reusable operation identities
Artifact ownership
Supported failure behavior
```

This is a possible extension, not a required exact schema.

Design it according to actual repository conventions.

Prefer deterministic expansion into existing plan and task structures.

Do not require a different model-facing interface for ordinary E5 use.

Preserve ordinary production alternatives.

Unsupported plans should follow the historical behavior or a documented conservative path without claiming the new guarantee.

---

## 48. Establish scenario support without future leakage

The policy may know the authorized possible outcomes of a declared plan.

It may not know which outcome will occur.

For fixture experiments:

- The harness or test transport may possess the sampled scenario.
- The production policy must not.
- The policy receives only declared distributions and observable events.

For real-tool execution:

- Activation predicates must depend on observable tool results.
- A success/failure condition must have explicit semantics.
- Actual future tool results must not be exposed through the scenario representation.

Add tests confirming that policies choose identical actions under histories that are observationally indistinguishable.

Do not pass an entire sampled scenario object into the runtime policy.

---

## 49. Atomic budget admission

This is a critical correctness requirement.

A feasibility check based on an old budget snapshot is not sufficient when several actors can reserve or dispatch concurrently.

For example:

```text
Actor A reads remaining budget.
Actor B reads the same remaining budget.
Both decisions appear individually safe.
Both dispatch.
Future mandatory obligations no longer fit.
```

The production implementation must ensure that the final admission decision is consistent with current global and actor-specific ledger state.

Use the existing ledger's synchronization and transaction mechanisms where possible.

Possible approaches include:

- Atomic check-and-reserve.
- A shared admission transaction.
- Versioned budget snapshots with revalidation.
- Compare-and-reserve semantics.

Choose the approach based on the actual implementation.

Do not hold a global ledger lock during expensive Monte Carlo planning or tool execution.

Plan outside the critical section.

Revalidate the proposal against current state before reservation or dispatch.

Record stale-decision rejections and their overhead.

---

## 50. Reservations versus irreversible charges

Distinguish all lifecycle states.

| State | Required treatment |
|---|---|
| Unsubmitted candidate | No physical charge |
| Pending reserved action | Reservation according to ledger rules |
| Dispatched action | Irreversible charge according to existing semantics |
| Running speculative action | Charge remains |
| Completed reusable action | Reuse credit only for valid identity |
| Completed unused action | Charge remains |
| Cancelled pending action | Release only its valid reservation |
| Cancelled running action | Do not refund irreversible charge |
| Failed action | Apply existing failure and cost contract |

The admission calculation must not double-count:

- Paid operations.
- Pending reservations.
- Proposed batches.
- Reusable operations.
- Mandatory remaining work.

The previous theorem excludes pending reservations.

You must extend the correctness reasoning to the supported production reservation model or clearly restrict the guarantee.

Do not copy the abstract set-union inequality directly into production without examining these semantics.

---

## 51. Shared future obligations

For a cross-actor guarantee, the production system needs sufficient information about all relevant declared obligations.

Do not claim protection of another actor's unknown future work.

Determine whether the supported joint investigation can register obligations before speculative dispatch begins.

If future obligations are added later:

- Revalidate the affected feasibility contract.
- Distinguish old guarantees from newly authorized work.
- Prevent unsupported expansion from being presented as an original guarantee.

Investigate whether a coordinator-level declaration or a shared obligation registry is sufficient.

Keep the extension minimal.

If such registration is incompatible with arbitrary autonomous agent execution, limit the research method to finite explicitly declared conditional investigations.

That restriction is acceptable if it is scientifically clear.

---

## 52. Artifact and evidence correctness

The new policy must preserve:

- Actual source-image identity.
- Crop identity and geometry.
- Coordinate-frame provenance.
- Actor ownership.
- Dependency readiness.
- Speculative isolation.
- Adoption semantics.
- Required observation publication.
- Failure propagation.

A completed speculative operation cannot automatically become an authoritative observation.

Only adopt it when the relevant authorization and activation conditions hold.

Do not credit a failed or invalid artifact as reusable completed work.

Do not reuse one actor's evidence for another unless existing permissions and semantics allow it.

---

## 53. Production fallback behavior

Define what happens when:

- The conditional contract is incomplete.
- A tool result falls outside the modeled support.
- A declared cost is unavailable or changes.
- An operation cannot be reused.
- A required artifact fails validation.
- Budget state changes during planning.
- The controller performs additional replanning.

Possible safe behavior includes:

- Disable additional speculation.
- Return to ordinary E5.
- Return control to the model.
- Reject an invalid declaration.
- Complete the currently supported mandatory work.

The actual choice must respect existing semantics.

Do not silently continue using an invalid robust-feasibility guarantee.

Log the reason.

---

## 54. Preserve historical profiles

Add an explicit opt-in research configuration.

For example, a new performance profile or conditional execution option may be appropriate.

Do not change:

```text
OFF
E0–E4
E5 baseline
E5 optimized
E5 further
```

unless a correctness bug requires an independently documented fix.

The final report must identify:

- Historical baseline.
- Common extended execution contract.
- Legacy-inspired admission on the common contract.
- Proposed admission on the common contract.
- Directly comparable actual historical production cases.

Do not conflate these categories.

---

# PART XII — PHASE 5: THEORY AND CORRECTNESS

## 55. Refine the previous feasibility characterization

The previous proposition is useful but restricted.

Investigate which parts remain valid after introducing:

- Multiple observations.
- Multiple actors.
- Nonunit costs.
- Reusable prefixes.
- Shared obligation declarations.
- Pending reservations.
- Atomic concurrent admission.

A meaningful theoretical result might characterize:

- When the contingent feasible region is preserved.
- How observation revelation releases obligations.
- When an additional speculative dispatch remains admissible.
- Which classes of operations can be reused safely.
- Whether a proposed pruning or dominance rule preserves the relevant decision space.

Do not claim a new theorem if it is equivalent to an established result.

---

## 56. Robust completion versus budget feasibility

Keep these concepts separate.

The budget-admission rule may establish that every modeled mandatory continuation fits the nonrenewable budget.

Actual operational completion additionally depends on:

- Available valid prerequisites.
- Successful required operations.
- Eventual resource release.
- Progress of the scheduler.
- Supported observation semantics.
- Absence of unmodeled deadlocks or deadlines.

State clearly which property is proven.

Do not use "guaranteed completion" when only budget feasibility has been established.

---

## 57. Independent exhaustive validation

Extend the independent enumerator and analytical tests.

Required new cases include:

- Two independent uncertain observations.
- Two correlated uncertain observations.
- Multiple observation arrival orders.
- Three or four compatible scenarios.
- Partially revealed obligations.
- Several reusable prefixes.
- Different operation costs.
- Shared global and actor budgets.
- Joint versus local admission.
- Safe and unsafe speculative batches.
- Waiting versus dispatching.
- Equal observed histories with different hidden futures.

For the supported finite exact model, verify the theoretical characterization over reachable states where practical.

Do not validate the new reference only against its own transition code.

---

## 58. Concurrency correctness tests

Add deterministic and stress tests for:

- Two actors attempting conflicting reservations.
- Simultaneous budget admissions.
- Reservation cancellation.
- Dispatch after stale planning.
- Failed dispatch.
- Duplicate adoption.
- Multiple completion events.
- Simultaneous observation revelation.
- No refund of dispatched work.
- No unauthorized artifact reuse.
- Releasing resolved contingent obligations.
- Deadlock avoidance.
- Correct behavior under unsupported plans.

Use barriers or controlled synchronization to reliably exercise races.

Do not rely only on random stress runs that may never produce the problematic interleaving.

---

# PART XIII — PHASE 6: BENCHMARK DESIGN

## 59. Create a new research benchmark version

The previous 80-instance frozen collection has been examined extensively.

It is now historical evaluation data.

Do not reuse it as the untouched final evaluation for a new policy.

Create a new generator version with new seeds and new instance structures.

Preserve the old collection for backward compatibility and regression testing.

---

## 60. Required workload families

### Family 1 — Simple controls

Independent operations, serial chains, and uncomplicated fork–join graphs.

### Family 2 — Single-fallback controls

Preserve the previously near-optimal E5 problem class.

### Family 3 — Multiple unresolved observations

At least two uncertain probes whose outcomes arrive at different times.

### Family 4 — Correlated conditional obligations

Partial observation changes the relative probability of unresolved continuations.

### Family 5 — Shared reusable prefixes

Several possible continuations share authorized work.

### Family 6 — Heterogeneous irreversible costs

Operations consume different budget amounts.

### Family 7 — Shared-budget competing actors

Several investigations compete for a common irreversible budget.

### Family 8 — Shared-resource contention

Speculative work can delay future mandatory operations.

### Family 9 — Mixed adaptive scheduling

Multiple uncertainty sources, reuse, heterogeneous costs, and resource constraints interact.

### Family 10 — Model-error and unfavorable controls

Incorrect priors, incorrect durations, no useful speculation, and near-optimal simple baselines.

Do not generate only instances deliberately favorable to the proposed method.

Use hand-constructed examples for diagnostics, and separately generated populations for evaluation.

---

## 61. Proposed benchmark sizes

Use staged experiments.

| Collection | Suggested target |
|---|---:|
| New analytical validation | 20–30 cases |
| New development instances | 50–80 cases |
| Frozen exact-reference evaluation | 100–160 cases |
| Larger scalability instances | 30–60 cases |
| Production fixture plans | 12–24 distinct plans |
| Real-tool fixed plans | 6–12, if authorized |

These are planning targets, not mandatory numbers that justify sacrificing correctness.

Estimate actual solver runtime using the development collection.

If the full target is impractical, freeze a balanced smaller evaluation before inspecting its results.

Every important workload family must be represented.

---

## 62. Measure benchmark expressiveness

Report the actual characteristics of each generated collection:

- Number of operations.
- Number of edges.
- Number of actors.
- Number of distinct observation sources.
- Number of simultaneously unresolved observations.
- Number of compatible scenarios.
- Number of resource pools.
- Number of nonunit costs.
- Budget tightness.
- Number of reusable prefixes.
- Number of reachable decision states.

Also report whether the benchmark actually exercises closed-loop decisions.

Measure:

- Number of speculative dispatches after the root.
- Number of posterior changes before uncertainty fully resolves.
- Number of feasible-set changes after observations.
- Number of policy decision changes.
- Number of instances with positive exact adaptive value.

Merely adding another observation variable does not demonstrate that adaptation matters.

---

## 63. Prevent benchmark selection bias

Freeze the generator, instance distribution, and acceptance criteria before final evaluation.

It is acceptable to define a diagnostic class where adaptive decisions are structurally possible.

It is not acceptable to select the held-out instances only because the proposed method outperforms the baselines.

Report:

- The complete generated population.
- Intrinsically infeasible instances.
- Rejected malformed instances.
- Exact-solver timeouts.
- All valid attempted instances.
- All evaluated subsets.
- Predefined subset-selection rules.

Do not remove hard cases because exact solving is slow.

Where references are unavailable, report appropriate best-known comparisons without exact gaps.

---

# PART XIV — PHASE 7: REQUIRED BASELINES

## 64. Internal baselines

Use relevant combinations of:

- Sequential execution.
- Parallel FIFO.
- Critical-path list scheduling.
- No speculation.
- Fixed-width speculation.
- Hard-cap-only admission.
- Immediate mandatory-work protection.
- Summed reservation.
- Existing legacy-screen projection.
- Existing scenario-aware fixed ordering.
- Existing static-prior ranking.
- Existing posterior ranking.
- Further E5 production selector.
- Best fixed reference.
- Exact nonanticipative reference.
- Clairvoyant reference.
- Proposed method.

The final paper does not need every baseline in every table.

Select the strongest appropriate references for each scientific claim.

---

## 65. Direct production comparisons

Use three distinct comparison categories.

### Category A — Historical production-compatible plans

Compare actual further E5 and the new opt-in policy on plans supported by both.

### Category B — Common extended conditional contract

Run legacy-inspired and proposed admission or ranking policies through the same actual runtime and declared conditional plan.

Clearly label the baseline as a legacy-inspired policy on the new contract if it is not historical E5.

### Category C — Abstract reference comparisons

Compare the exact solver, projected policies, and selected method within the formal scheduling model.

Do not merge Category A, B, and C results.

For the 14 historical starvation cases, determine which can be faithfully translated into production.

Report the ones that cannot be translated and why.

---

## 66. Strong literature-derived baseline

This is mandatory for a strong methodology claim.

Complete the relevant literature comparison before selecting the external baseline.

Potential areas include:

- Conditional task graph scheduling.
- Stochastic resource-constrained project scheduling.
- Irreversible resource admission.
- Budget-constrained tool planning.
- Selective speculative execution.
- Metareasoning and adaptive computation.

Implement the closest relevant published algorithm or a faithfully described component under the shared problem model.

If adaptation is necessary, document:

- Original assumptions.
- Original algorithm.
- Implemented behavior.
- Removed or added assumptions.
- Parameter settings.
- Validation cases.
- Differences from the published system.

Do not call an approximate adaptation a faithful reproduction of the complete published method.

If a meaningful external comparison cannot be completed, clearly state that the novelty evaluation remains incomplete.

---

# PART XV — PHASE 8: FULL-PAPER LITERATURE AUDIT

## 67. Read actual relevant papers

The previous research identified important overlap with:

- LLMCompiler.
- Agent JIT Compilation.
- Speculative Actions.
- Dynamic Speculative Agent Planning.
- PASTE and budget-aware extensions.
- TomasuLLM.
- AsyncFC.
- INTENT.
- Sherlock.
- DynTaskMAS.
- Classical conditional task graph scheduling.
- Stochastic project scheduling.
- Conditional temporal planning.
- Concurrent planning and execution.
- Metareasoning.
- Safe-state resource admission.
- Information-relaxation methods.

Verify the bibliographic details and access complete papers where possible.

Do not rely on their names or abstracts.

Read:

- Formal problem definitions.
- Algorithm sections.
- Theorems.
- Relevant appendices.
- Information assumptions.
- Budget semantics.
- Evaluation methods.
- Limitations.

Search for work that specifically addresses several conditional obligations and nonrenewable resource consumption.

---

## 68. Novelty comparison matrix

For each closest paper, document:

| Dimension | Required comparison |
|---|---|
| Conditional uncertainty | Which outcomes are unresolved? |
| Observation structure | When is information available? |
| Policy adaptivity | Can dispatch decisions change after observations? |
| Renewable resources | Are capacities and contention modeled? |
| Nonrenewable resources | Are irreversible costs modeled? |
| Shared obligations | Are multiple agents protected jointly? |
| Speculation | Can work start before activation? |
| Reuse | Can paid speculative prefixes satisfy later obligations? |
| Completion | Is future mandatory feasibility protected? |
| Deliberation | Is planning computation included? |
| Guarantee | What exactly is proven? |
| Computational method | What policy is actually implemented? |
| Difference | What does our selected method improve? |

Cite exact sections, pages, algorithms, or propositions in the research notes.

Mark inaccessible papers as unresolved.

Do not infer the absence of a capability merely because it was not mentioned in an abstract.

---

## 69. Final novelty acceptance rule

A contribution can be a meaningful specialization of existing work.

However, one of the following must be established:

1. A capability not adequately provided by the closest method.
2. A meaningful restriction removed from an established method.
3. A more efficient way to solve a relevant existing problem.
4. A demonstrably better operational tradeoff.
5. A significant empirical insight not established previously.

If the selected policy is mathematically equivalent to an existing method, do not rename it and claim invention.

If only empirical evidence remains distinctive, accurately frame the contribution as empirical.

---

# PART XVI — PHASE 9: REQUIRED RESEARCH EXPERIMENTS

## 70. Experiment R1 — Expanded exact reference

Evaluate the new small-instance problem class.

Report:

- Exact solver success rate.
- Search-state counts.
- Runtime.
- Independent validation.
- Nonanticipativity.
- Robust feasibility.
- Static-reference values.
- Adaptive-reference values.
- Clairvoyant values.

Determine the limits of exact solving.

---

## 71. Experiment R2 — Value of adaptivity

Compare the best defined static reference against the exact adaptive reference.

Report:

- Fraction of instances with a positive adaptive gap.
- Mean and median adaptive gap.
- Family-specific adaptive value.
- Maximum and typical observed gaps.
- Which observations create valuable decision changes.
- Negative controls.

If the adaptive gap is negligible across the intended workload population, do not claim adaptive execution is the primary contribution.

---

## 72. Experiment R3 — Budget-feasibility frontier

Compare:

- Hard-cap admission.
- Immediate protection.
- Summed reservation.
- Legacy-inspired admission.
- Existing contingent admission.
- Selected improved policy.

Vary:

- Global budget.
- Individual budgets.
- Operation costs.
- Reusable prefixes.
- Number of unresolved obligations.
- Actor count.

Measure:

- Robust instance completion.
- Scenario-weighted completion.
- Unsafe speculative admissions.
- Rejected feasible speculative actions.
- Budget consumed.
- Wasted charges.
- Operational objective on matched feasible instances.

Distinguish feasibility improvement from objective improvement.

---

## 73. Experiment R4 — Ranking and reactive decisions

Hold admission semantics constant.

Compare:

- Fixed ordering.
- Static-prior selective ranking.
- Posterior-selective ranking.
- Post-root speculation disabled.
- Proposed refined ranking.
- Exact reference.

Measure which decisions change and whether those changes improve the objective.

Do not infer adaptive benefit merely from a larger number of decisions.

---

## 74. Experiment R5 — Production execution

Run actual harness fixtures with the selected research policy enabled.

Each experiment must record:

- Policy identity.
- Declared conditional contract.
- Actual operation dispatches.
- Actual observed conditions.
- Budget reservations.
- Irreversible charges.
- Admission decisions.
- Resource occupancy.
- Artifact provenance.
- Speculative adoption.
- Final completion.
- Answer-ready latency.
- Drain latency.

The event trace must demonstrate that the new policy actually affected execution.

A fixture that exercises only the old controller does not satisfy this experiment.

---

## 75. Experiment R6 — Exact-model versus runtime agreement

Map supported finite instances into controlled harness executions.

Compare:

1. Exact reference.
2. Independent simulation.
3. Experimental policy.
4. Production execution trace.

Where feasible, verify exact operational decisions and costs.

Actual wall-clock times need not equal modeled integer durations.

Separate:

- Expected modeled time.
- Injected delay.
- Controller overhead.
- Scheduler overhead.
- Transport overhead.
- Actual elapsed execution.

If policy rankings differ between simulation and production, investigate the cause.

Do not hide model-fidelity failures.

---

## 76. Experiment R7 — Planning cost

Measure actual decision time with:

- Existing E5.
- Existing cheap heuristic.
- Selected research policy.
- Several Monte Carlo rollout budgets.
- Existing adaptive evaluator.

Include:

- Warm pools.
- Cold pools where relevant.
- Several planning seeds.
- Small easy decisions.
- More difficult conditional decisions.
- Candidate count.
- Actual blocking time.

Do not add all planner busy time directly to answer-ready latency when planning overlaps other work.

Report blocking cost and total runtime separately.

---

## 77. Experiment R8 — Prior and duration robustness

Use a fixed evaluation distribution while changing only the planner's estimated model.

Test:

- Correct model.
- Mild probability error.
- Severe probability error.
- Reversed priors.
- Incorrect duration estimates.
- Incorrect correlation assumptions.

Measure:

- Operational regret.
- Completion.
- Budget feasibility.
- Unused speculation.
- Planning effort.

Preserve the declared feasible scenario support unless explicitly evaluating a support-model failure.

Do not allow inaccurate ranking probabilities to silently weaken a robust admission rule.

---

## 78. Experiment R9 — Larger mixed workloads

Evaluate larger conditional graphs where exact solving may be unavailable.

Suggested initial sizes:

```text
10
12
16
24 operations
```

Measure:

- Admission computation time.
- Decision computation time.
- Memory consumption.
- Completion.
- Latency–cost objective.
- Resource drain.
- Scalability with scenario count.
- Scalability with actor count.

Do not claim exact optimality gaps without valid references.

Use best-known policy comparisons or rigorously established bounds.

---

## 79. Experiment R10 — Negative controls

Include cases where:

- No useful speculative work exists.
- The current policy is already optimal.
- A serial chain dominates.
- Admission is trivial.
- The budget is generous.
- The resource is severely contended.
- The alternative is rarely needed.
- The planning cost outweighs possible benefit.

The proposed method should not introduce substantial unnecessary overhead in these conditions.

If it does, characterize the limitation.

---

# PART XVII — REAL VISUAL-TOOL VALIDATION

## 80. Preferred practical experiment

The project's final research contribution should be evaluated through the actual PARSEC-VL visual-tool system when authorized resources are available.

Use specified plans involving:

- Grounding.
- OCR.
- Zoom.
- Multiple regions.
- Conditional fallbacks.
- Reusable visual artifacts.

The plans should exercise the new policy.

Prefer cases where different observable outcomes produce different declared required continuations.

Do not invent tool success or failure events and label them real.

Distinguish:

### REAL-TOOL with scripted activation

Actual tools execute, while branch conditions are experimentally controlled.

### REAL-TOOL with actual-result activation

Actual observed tool results determine which declared continuation becomes necessary.

### REAL-AGENT

An actual VLM generates investigation decisions.

These evidence types answer different questions.

---

## 81. Suggested practical evaluation

Initially target 6–12 distinct fixed visual plans.

Include:

- At least one useful safe speculation case.
- At least one irreversible-budget pressure case.
- At least one reusable artifact case.
- At least one shared-resource contention case.
- At least one negative control.

Use several matched repetitions where affordable.

Compare the actual production policies under the same:

- Input images.
- Authorized operations.
- Tool backends.
- Resource limits.
- Budget limits.
- Effective configuration.

If the policies change which speculative operations run, report the physical computation differences rather than treating the workloads as fixed work.

Do not claim broad visual-agent speedup from a small fixed-plan experiment.

---

## 82. Resource authorization

Before running new real tools or model inference:

- Check available services.
- Inspect GPU occupancy and ownership.
- Identify existing model and dataset caches.
- Determine expected number of calls.
- Estimate the workload.
- Establish explicit execution caps.

Do not terminate unrelated jobs.

Do not restart unrelated services.

Do not automatically download large models or datasets.

Do not launch unauthorized GPU workloads.

This task authorizes offline implementation, CPU-based exact solving, controlled simulations, and fixture experiments within allocated resources.

It does not independently authorize new GPU inference or real-service consumption beyond existing explicit user authorization.

If real-tool execution is blocked, continue all offline work and prepare a bounded runnable manifest and verified command interface.

Do not label unexecuted real experiments complete.

---

# PART XVIII — METRICS AND SCIENTIFIC RIGOR

## 83. Primary metrics

The final evaluation must include:

| Metric | Meaning |
|---|---|
| Robust completion | Completion in every modeled possible scenario |
| Mean completion probability | Scenario-weighted operational completion |
| Operational objective | Declared weighted execution time and charged cost |
| Answer-ready latency | Actual or modeled time until required result |
| Drain latency | Time until residual physical work finishes |
| Charged cost | Irreversible nonrenewable expenditure |
| Speculative waste | Charged work not used by the realized continuation |
| Unsafe admission rate | Loss of future modeled feasibility |
| Rejected useful speculation | Opportunity lost through conservative admission |
| Exact optimality gap | Difference from matched nonanticipative reference |
| Adaptive policy value | Advantage of exact adaptive over defined static class |
| Planning wall time | Actual decision computation |
| Blocking time | Planning delay on the relevant execution path |
| Selection regret | Objective lost by choosing an inferior available policy |
| Admission overhead | Cost of calculating and committing feasibility decisions |

Do not report only mean latency.

---

## 84. Preserve objective units

The previous primary research objective was:

\[
J(\pi)=
\mathbb E[T_\pi]
+
0.25\mathbb E[C_\pi],
\]

with time in seconds and an equivalent weight of 0.25 seconds per charge.

Verify the actual configuration.

The weighted objective can be expressed in milliseconds-equivalent units.

It is not physical measured latency.

Report separately:

- Actual or modeled answer-ready time.
- Charged cost.
- Weighted operational objective.

Preserve the historical weighting for primary comparisons.

If additional weights are useful, freeze them as sensitivity-analysis settings.

Do not select objective weights after seeing which produces the largest proposed-method advantage.

---

## 85. Optimality gaps

For matched feasible policies with positive reference value:

\[
g(\pi)
=
\frac{J(\pi)-V^*}{V^*}.
\]

For an original baseline with positive gap:

\[
\operatorname{Closure}
=
\frac{J(\pi_{\mathrm{base}})-J(\pi_{\mathrm{new}})}
{J(\pi_{\mathrm{base}})-V^*}.
\]

Do not compute unstable gap closure when the denominator is near zero.

Do not compute robust-policy optimality gaps for infeasible policies under a different completion requirement.

Report completion separately.

Use both instance-level statistics and aggregate absolute differences.

---

## 86. Statistical requirements

For exact expected objectives:

- Report exact expectations or numerical precision.
- Report across-instance variation.
- Do not invent Monte Carlo sampling uncertainty.

For sampled policy evaluation:

- Use independent evaluation scenarios.
- Use common random outcomes across corresponding policies.
- Record seeds.
- Report dispersion.
- Report paired uncertainty intervals.

For wall-clock experiments:

- Interleave or randomize policy execution order.
- Record service and process-pool state.
- Preserve raw trials.
- Report mean, median, and dispersion.
- Use paired analysis where appropriate.
- Avoid unsupported tail-latency claims from very small samples.

Repeated timing measurements of one plan are not independent scheduling problems.

Use the instance or plan as the main unit for population-level conclusions.

---

## 87. Frozen evaluation protocol

Before final evaluation, record:

```text
Selected method
Source identity
Policy parameters
Primary objective
Completion requirement
Development manifest
Held-out manifest
Baseline definitions
Evaluation seeds
Statistical procedure
Failure handling
Stopping criteria
```

The final held-out collection must remain untouched during method development.

If a correctness bug requires a correction after evaluation, preserve the original results, document the change, and use an appropriate new evaluation collection where necessary.

Do not silently tune on the final dataset.

---

## 88. Proposed research success criteria

These are development and project-management targets, not ICAPS acceptance standards.

### Scientific opportunity

Aim to establish a meaningful adaptive or recoverable policy gap on a nontrivial development subset.

A provisional diagnostic target is:

```text
At least 5% gap on approximately 25% of eligible development instances.
```

Smaller gaps can still matter if the theoretical or practical insight is significant.

### Methodological value

Aim to demonstrate:

- Substantial closure of the identified positive gap.
- Improvement over an appropriate strong baseline.
- Required modeled feasibility preservation.
- No hard budget violations.
- Relevant practical runtime benefits.
- Limited unnecessary overhead on negative controls.

A provisional gap-closure target is 30% of the positive baseline gap.

If the method cannot outperform the best fixed reference, investigate whether it achieves comparable quality with materially less decision computation, or a different useful feasibility–cost tradeoff.

Do not declare success by changing the original criteria after observing results.

### Novelty

A defensible distinction from the closest existing method is mandatory for a strong algorithmic contribution.

---

# PART XIX — SOFTWARE VERIFICATION

## 89. Required regression testing

Preserve all existing tests.

Add targeted tests for:

### Reference model

- Multiple unresolved observations.
- Correlated scenarios.
- Nonanticipativity.
- Nonunit costs.
- Multiple budgets.
- Reusable prefixes.
- State-space and timeout handling.

### Research policies

- Observable-state access.
- Safe admission.
- Unsafe admission rejection.
- Static versus adaptive policy definitions.
- Correct scenario filtering.
- Correct posterior updates.
- Correct reuse accounting.

### Production integration

- New policy activation.
- Historical profile preservation.
- Conditional contract validation.
- Atomic reservations.
- Concurrent admission.
- Stale-state revalidation.
- Cancellation.
- Failure.
- Artifact isolation.
- Adoption.
- Pruning.
- Shared actor budgets.
- Unsupported-plan behavior.

### Experiment infrastructure

- Stable manifest identities.
- Split disjointness.
- Source hashes.
- Result provenance.
- Checkpoint verification.
- Figure and table regeneration.

Do not weaken existing assertions to accommodate a broken new implementation.

---

## 90. Verification stages

Run:

1. Targeted new reference tests.
2. Independent enumerator comparisons.
3. Targeted new runtime integration tests.
4. Existing PARSEC tests.
5. Relevant budget and multi-agent tests.
6. Full retained Python suite.
7. Python lint.
8. JavaScript syntax if frontend files change.
9. Relevant browser regression tests.
10. Packaging and isolated import verification.
11. Experiment provenance verification.
12. Reproduction from the final source archive.

If the full verifier cannot complete, preserve partial logs and identify exactly which stages remain unexecuted.

Do not aggregate unrelated successful stages and describe them as one uninterrupted successful run.

---

# PART XX — REPRODUCTION INFRASTRUCTURE

## 91. Reuse existing research commands

The previous project supports commands such as:

```bash
.venv/bin/python scripts/parsec.py research run --tier smoke
```

and:

```bash
bash scripts/verify_icaps_research.sh \
    outputs/parsec_vl/icaps2027/heldout-final
```

Inspect and extend the actual research CLI.

Preserve backward compatibility with historical result reproduction.

Do not create a completely unrelated experimental command structure.

---

## 92. Required final command capabilities

Provide one coherent entry point supporting:

```text
Baseline verification
Expanded reference validation
Benchmark generation
Adaptive-value diagnosis
Development experiments
Production integration experiments
Frozen evaluation
Ablations
Robustness
Planning-cost evaluation
Scalability
Real-tool validation
Figure generation
Table generation
Final report generation
```

The exact CLI design is your responsibility.

Use repository conventions.

Verify every documented command by executing the relevant supported tier.

Do not invent flags in the documentation.

---

## 93. Suggested user-facing scripts

Provide a small set of practical launchers or equivalent existing commands:

```text
scripts/run_icaps_research.sh
scripts/verify_icaps_research.sh
scripts/reproduce_icaps_results.sh
scripts/build_icaps_figures.sh
scripts/icaps_demo.sh
```

Use actual existing names where appropriate.

The user should be able to run:

```bash
bash scripts/run_icaps_research.sh --smoke
bash scripts/run_icaps_research.sh --pilot
bash scripts/run_icaps_research.sh --full
```

These names and flags are suggested, not assumed to exist.

Document the final verified equivalents.

---

## 94. Execution tiers

### Smoke tier

CPU-only.

Include:

- Analytical multi-observation examples.
- Exact solver validation.
- A budget-starvation case.
- A production policy execution test.
- Result validation.

### Pilot tier

Include a scientifically meaningful balanced subset.

Exercise:

- Multiple observations.
- Reactive decisions.
- Shared budgets.
- Heterogeneous costs.
- Strong baselines.
- Actual production fixtures.
- Negative controls.

### Full tier

Include the final frozen evaluation, ablations, robustness, planning-cost study, and supporting figures.

Real-tool execution should remain a separately identified opt-in section if authorization is required.

---

## 95. Resumable execution

Use identity-checked checkpoints.

Each completed experiment group should record:

```text
Experiment ID
Source hash
Effective configuration hash
Manifest hash
Policy identity
Seed
Command
Start time
End time
Status
Raw artifact hashes
```

Resume only compatible groups.

Preserve failed and interrupted records.

Do not substitute results from another source version without explicit labeling.

---

## 96. Output organization

Use a new unique Git-ignored output directory.

For example:

```text
outputs/parsec_vl/icaps2027/
    continuation_<run_id>/
        source_identity.json
        manifest.json
        environment.json
        effective_config.json

        baseline/
        literature/
        reference_validation/
        development/
        adaptive_value/
        candidate_experiments/
        production_mapping/
        production_fixtures/
        frozen_evaluation/
        ablations/
        robustness/
        planning_cost/
        scalability/
        real_tools/

        raw/
        logs/
        traces/
        figures/
        tables/

        results.json
        REPORT.md
        REPRODUCIBILITY.md
        claims.json
```

Adapt to actual repository conventions.

Do not overwrite `heldout-final` or earlier research outputs.

---

# PART XXI — PUBLICATION FIGURES AND TABLES

## 97. Required scientific figures

Generate publication-quality figures from recorded results.

### Figure 1 — Conditional scheduling problem

Illustrate multiple observations, conditional obligations, reusable work, and irreversible budgets.

### Figure 2 — Value of adaptivity

Show best static versus exact adaptive objective across workload families.

### Figure 3 — Budget-feasibility frontier

Show completion and charged cost under different budget pressures.

### Figure 4 — Conditional decision timeline

Show how a real observed event changes feasible or preferred speculative execution.

### Figure 5 — Method versus strong baselines

Show matched operational objectives and exact gaps where available.

### Figure 6 — Production execution comparison

Show actual dispatch intervals, observations, reservations, charges, and adoption.

### Figure 7 — Planning cost and decision quality

Show operational regret, decision time, and total objective.

### Figure 8 — Ablation

Isolate admission, ranking, posterior conditioning, and post-root decisions.

### Figure 9 — Robustness

Show behavior under incorrect priors or durations.

### Figure 10 — Practical visual-tool validation

Generate only if actual authorized experiments were executed.

Provide PDF or SVG vector output where practical, plus PNG previews.

Do not use hypothetical numbers in empirical figures.

---

## 98. Required tables

Create reproducible machine-readable and publication-oriented tables for:

- Benchmark characteristics.
- Exact solver validation.
- Adaptive-value results.
- Budget feasibility.
- Policy comparisons.
- Operational objectives.
- Completion.
- Production runtime results.
- Planning overhead.
- Robustness.
- Ablations.
- Literature comparison.
- Historical versus new contribution.
- Software verification.
- Incomplete experiments.

Each table must link to its raw source records.

---

## 99. Quantitative claim manifest

For every intended research claim, record:

```text
Claim ID
Exact statement
Evidence classification
Experiment ID
Source identity
Population
Baseline
Objective
Aggregation procedure
Uncertainty
Raw source
Figure/table
Limitations
```

Use evidence categories:

```text
ANALYTICAL
SYNTHETIC-EXACT
SYNTHETIC-SAMPLED
FIXTURE
REAL-TOOL-SCRIPTED
REAL-TOOL-OBSERVED
REAL-AGENT
HISTORICAL
```

Do not collapse different evidence categories into one acceleration result.

---

# PART XXII — ADVISOR DEMONSTRATION

## 100. Create a short research demonstration

Provide a CPU-only demonstration suitable for an advisor meeting.

It should illustrate:

### Demonstration 1 — Irreversible budget starvation

Show a conditional investigation where one speculative decision destroys future feasibility but another preserves it.

### Demonstration 2 — Progressive observation

Show an investigation with multiple unresolved outcomes.

Display how the current compatible scenarios change after an observation.

Show whether the preferred speculative decision changes.

### Demonstration 3 — Exact comparison

Display:

- Best static value.
- Exact adaptive value.
- Existing policy value.
- Proposed policy value.
- Charged costs.
- Completion.

### Demonstration 4 — Actual runtime integration

Execute a controlled visual-plan fixture using the new policy.

Show the actual scheduler and budget events.

### Demonstration 5 — Research summary

Display the strongest final measured result and its limitations.

The demonstration must not require loading a large VLM.

Do not select only a favorable demonstration and imply that it represents the entire evaluation.

Include a negative control if practical.

---

# PART XXIII — FINAL RESEARCH REPORT

## 101. Required final report

Produce:

```text
docs/ICAPS2027_CONTINUATION_REPORT.md
```

and a run-specific copy under the new output directory.

The report should contain the following sections.

### A. Starting state

Repository identity, baseline preservation, dependencies, hardware, and previous research results.

### B. Previous unresolved limitations

Explain the missing production integration, projected baseline, restricted uncertainty structure, and lack of adaptive-ranking benefit.

### C. Source and semantic audit

Document the actual production mapping and unsupported cases.

### D. Expanded formal problem

Define observations, scenarios, obligations, resources, budgets, costs, and completion.

### E. Exact reference extension

Explain implementation, exactness scope, independent validation, and computational limits.

### F. Benchmark characteristics

Describe the actual new collection, not only intended design.

### G. Adaptive-value diagnosis

Show whether and when adaptive policies provide recoverable value.

### H. Budget-feasibility investigation

Present starvation cases, overly conservative reservations, and reuse effects.

### I. Development alternatives

Report each attempted refinement and why it was retained or rejected.

### J. Final methodology

Describe the selected algorithm precisely.

### K. Theoretical properties

State assumptions, conclusions, proof arguments, and limitations.

### L. Production integration

Explain actual runtime paths, plan contracts, atomic admission, and evidence semantics.

### M. External baseline

Document the closest implemented method and comparison limitations.

### N. Frozen evaluation

Present all primary results.

### O. Ablations

Identify which mechanism produces the observed benefit.

### P. Robustness

Report model-error and unfavorable cases.

### Q. Practical execution

Present fixture and authorized real-tool measurements separately.

### R. Scientific contribution

Explain what is genuinely new relative to previous work.

### S. Verification

Provide test results, failures, skips, interrupted stages, and provenance.

### T. Reproduction

Provide exact verified commands.

### U. Publication readiness

Critically assess whether the evidence supports:

- ICAPS long methodology paper.
- ICAPS short empirical or methodology paper.
- Workshop paper.
- Later submission cycle.

### V. Remaining work

Clearly distinguish mandatory unresolved work from optional improvements.

---

## 102. Required final master results table

Create a table containing appropriate rows for:

| Policy | Completion | Objective | Exact gap | Planning time | Charged cost | Actual runtime |
|---|---:|---:|---:|---:|---:|---:|
| No speculation | Measured | Measured | Measured | Measured | Measured | If available |
| Fixed policy | Measured | Measured | Measured | Measured | Measured | If available |
| Legacy-inspired | Measured | Measured | Measured | Measured | Measured | If available |
| Further E5 | Measured | Measured | Measured | Measured | Measured | If available |
| Existing contingent policy | Measured | Measured | Measured | Measured | Measured | If available |
| External baseline | Measured | Measured | Measured | Measured | Measured | If available |
| Proposed method | Measured | Measured | Measured | Measured | Measured | If available |
| Best static reference | Reference | Reference | Reference | Separate | Reference | Not required |
| Exact adaptive reference | Reference | Reference | 0% | Separate | Reference | Not required |

Do not combine incompatible benchmark populations into a misleading aggregate table.

Separate tables are required where actual production matching and abstract comparisons differ.

---

## 103. Required novelty statement

At the end, answer these questions explicitly:

1. What is the precise research problem?
2. What did existing research already establish?
3. What limitation did we independently discover?
4. What exact algorithmic improvement did we implement?
5. Why is that improvement not merely a renamed known method?
6. What is the closest competing approach?
7. What theoretical properties are established?
8. Which experiments demonstrate the improvement?
9. Does the actual production runtime exercise the method?
10. Does the improvement survive relevant overhead?
11. Which cases do not benefit?
12. What claims remain unsupported?

If a strong novelty statement cannot be justified, say so.

---

# PART XXIV — ICAPS SUBMISSION READINESS

## 104. Deadline awareness

The previously verified ICAPS 2027 deadlines were:

```text
Abstract: December 7, 2026
Paper: December 14, 2026
```

Verify current official information.

Time is limited.

Do not expand the project indefinitely.

Prioritize:

1. Production semantic mapping.
2. Expanded exact-reference diagnostics.
3. Evidence of adaptive or contingent decision value.
4. One justified production-integrated refinement.
5. Strong matched baselines.
6. Frozen evaluation.
7. Research report and reproducibility.
8. Optional larger or real-tool experiments.

The actual manuscript must comply with conference authorship and AI-use policies.

Prepare research evidence, mathematical notes, pseudocode, tables, and figures for the human authors.

Do not generate a submission-ready paper in violation of the applicable conference rules.

---

## 105. Long-paper decision gate

A long methodology paper should proceed only if the evidence establishes:

- A meaningful and specific planning limitation.
- A clearly identified contribution relative to previous work.
- A validated method.
- Strong reference comparisons.
- Sufficient experimental breadth.
- Correctly scoped theoretical or empirical findings.
- Meaningful performance or feasibility improvement.
- Transparent limitations.

Production integration and practical validation are additionally important if the paper claims an improvement to PARSEC-VL itself.

If the central claim is instead a general scheduling contribution, clearly explain its application scope.

A short paper still requires a complete significant contribution.

Do not treat it as a lower-standard fallback for incomplete research.

---

# PART XXV — FINAL DELIVERABLES

## 106. Deliver the following

### Deliverable 1 — Working implementation

- Expanded exact reference.
- Independent validation.
- New conditional instance generator.
- Adaptive-value analysis.
- Selected justified policy.
- Actual production integration.
- Atomic budget admission.
- Regression tests.
- Trace and provenance support.

### Deliverable 2 — Scientific results

- Baseline reproduction.
- New reference validation.
- Adaptive-policy gap.
- Budget-feasibility results.
- Development attempts.
- Frozen evaluation.
- Strong baseline comparisons.
- Ablations.
- Robustness.
- Actual production fixture results.
- Real-tool results where authorized.

### Deliverable 3 — Reproduction package

- Source archive.
- Source checksum.
- Environment specification.
- Frozen manifests.
- Raw results.
- Execution scripts.
- Verification scripts.
- Figure and table builders.
- Advisor demonstration.
- Reproduction documentation.

### Deliverable 4 — Final research report

The complete A–V report.

### Deliverable 5 — Publication evidence package

- Literature matrix.
- Formal problem definitions.
- Algorithm pseudocode.
- Theory notes.
- Publication figures.
- Reproducible tables.
- Quantitative claim manifest.
- Limitations.
- Anonymized export where appropriate.

### Deliverable 6 — Critical research assessment

Rate separately:

```text
Planning relevance
Problem formulation
Algorithmic originality
Theoretical support
Exact-reference validity
Benchmark expressiveness
Baseline strength
Production integration
Practical performance
Experimental rigor
Reproducibility
Overall ICAPS readiness
```

Use qualitative 1–10 ratings with justification.

Do not present these ratings as acceptance probabilities.

---

# PART XXVI — NON-NEGOTIABLE RESTRICTIONS

## 107. Do not make these mistakes

Do not:

- Invent experimental results.
- Invent statistical significance.
- Invent literature references.
- Invent theoretical guarantees.
- Rename an established algorithm and claim novelty.
- Use sampled future outcomes in an online policy.
- Treat a clairvoyant reference as implementable.
- Claim unrestricted exactness from completion-event solving.
- Label timed-out reference searches exact.
- Treat different robust subsets as matched objective comparisons.
- Confuse weighted objectives with physical latency.
- Treat budget feasibility as visual-answer correctness.
- Double-count reusable paid work.
- Refund irreversible dispatched costs.
- Admit concurrent speculation using stale budget checks.
- Claim protection of undeclared future obligations.
- Expose speculative evidence before valid adoption.
- Silently reinterpret production fallback semantics.
- Label a projected baseline actual E5.
- Label existing-runtime fixtures new-policy validation.
- Reuse examined held-out instances as untouched evaluation data.
- Remove unfavorable cases.
- Hide failed development approaches.
- Change objective weights to create favorable results.
- Claim simulation establishes real-agent acceleration.
- Claim real tool overlap establishes simultaneous GPU computation.
- Introduce a new foundation model.
- Replace the existing scheduler unnecessarily.
- Build another disconnected production runtime.
- Launch unauthorized GPU inference.
- Download large resources without authorization.
- Discard existing user changes.
- Overwrite historical research.
- Commit or push without permission.

---

# PART XXVII — EXECUTION PRIORITIES WHEN RESOURCES ARE LIMITED

## 108. Minimum scientifically useful outcome

If time or compute is limited, complete the work in this order:

### Priority 0

- Preserve and reproduce the current research baseline.
- Audit production conditional-plan semantics.
- Validate the expanded exact reference.

### Priority 1

- Investigate multiple unresolved observations.
- Measure genuine adaptive policy value.
- Identify the dominant recoverable limitation.
- Check novelty against the closest methods.

### Priority 2

- Implement one evidence-supported refinement.
- Integrate it with the actual production scheduler and ledger.
- Verify concurrency and artifact correctness.

### Priority 3

- Run meaningful frozen evaluations.
- Execute strong baselines and ablations.
- Measure actual runtime effects.

### Priority 4

- Complete optional real-tool and larger-scale evaluations.
- Produce extended figures.
- Finalize the publication evidence package.

Do not return only a design document when implementation and meaningful experiments are possible.

If complete evaluation is infeasible, deliver:

- The completed significant subset.
- Exact unexecuted manifests.
- Verified commands for remaining experiments.
- Honest reasons for incomplete execution.

Do not mark the full research evaluation complete.

---

# PART XXVIII — FINAL RESPONSE TO THE USER

## 109. Required final response format

Begin with:

```text
Overall outcome:
    COMPLETED / PARTIALLY COMPLETED / BLOCKED

Final selected research contribution:
    ...

Most important discovered limitation:
    ...

Expanded exact reference:
    ...

Evidence of adaptive policy value:
    ...

Production integration:
    ...

Strongest measured result:
    ...

Completion and budget guarantees:
    ...

Comparison against strongest baseline:
    ...

Novelty evidence:
    ...

Remaining limitations:
    ...
```

Then provide:

1. Clear explanation of the complete research story.
2. Important mathematical findings.
3. Main measured results.
4. Failed or rejected approaches.
5. Production integration details.
6. Exact and practical validation.
7. Figure and report locations.
8. Source and evidence archive locations.
9. Exact verified commands to run every experiment.
10. Software verification results.
11. Publication readiness assessment.
12. Required remaining work.

Do not provide only changed-file names.

The user needs to understand what the research contributes and what supports that contribution.

---

# FINAL INSTRUCTION

The previous investigation established three important facts:

First, existing E5 is already operationally optimal on the restricted matched single-fallback problem class.

Second, irreversible speculative dispatch can destroy future mandatory budget feasibility under a legacy-inspired admission rule.

Third, the selected experimental policy has not yet demonstrated an adaptive performance advantage over the best fixed reference, and it is not integrated into the production runtime.

Your mission is to determine whether these limitations can be resolved through a meaningful extension of the existing planning methodology.

Begin with multiple unresolved observations, shared contingent obligations, heterogeneous costs, reusable prefixes, and realistic resource constraints.

Measure the actual value of closed-loop decisions.

Do not assume that adaptivity is beneficial.

Use exact references to determine whether recoverable gaps exist.

Use source audits to determine whether the proposed decisions are compatible with production semantics.

Develop only the smallest algorithmic refinement justified by evidence.

Integrate it through the existing PARSEC-VL scheduler, resource system, budget ledger, artifact management, and speculative execution lifecycle.

Validate atomic admission under concurrent actors.

Compare against strong implementable policies, carefully defined fixed references, exact nonanticipative solutions, and the closest relevant literature method.

Run significant new frozen experiments.

Execute actual production fixtures with the new policy enabled.

Perform real-tool validation where authorized and available.

Account for planning overhead and operational-model error.

Produce complete reproducible scripts, figures, tables, tests, source archives, and a comprehensive final research report.

The objective is not simply to show that a scenario-aware budget inequality works.

The objective is to establish whether that feasibility principle enables a demonstrably better planning or scheduling method under conditions that matter to automated planning research.

If the strongest evidence supports an algorithmic contribution, explain it precisely.

If it supports an empirical contribution instead, report that honestly.

If the current direction does not survive strong comparisons, investigate a bounded alternative refinement or conclude that the evidence remains insufficient.

**Implement, investigate, compare, refine, integrate, evaluate, verify, and report. Do not stop at another disconnected offline prototype.**

The final research must be scientifically defensible even if its findings are negative.