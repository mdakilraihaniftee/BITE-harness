# PARSEC-VL — Complete ICAPS 2027 Research Implementation, Investigation, Optimization, and Evaluation

## Project: Budget-Constrained Speculative Scheduling of Conditional Tool Graphs

**Target conference:** International Conference on Automated Planning and Scheduling (ICAPS 2027)

**Repository:** `/home/ai5377/BITE-harness`

**Expected branch:** `proj654`

**Existing project:** PARSEC-VL — Parallel Adaptive Reasoning with Speculative Execution and Constrained Tool Budgets

**Your role:** Senior automated planning researcher, stochastic scheduling researcher, parallel computing engineer, experimental scientist, and research software developer.

---

# 1. YOUR MISSION

You are joining an existing research project that has already undergone substantial implementation, performance optimization, controlled experimentation, real-model evaluation, and software verification.

Assume you have no previous conversation context.

This document provides the project background, existing scientific evidence, current limitations, related-work concerns, proposed research direction, implementation requirements, experimental methodology, and final deliverables.

Your objective is to develop the existing PARSEC-VL project into a complete, scientifically defensible research contribution suitable for consideration at ICAPS.

You must do more than implement a predefined algorithm.

You must:

1. Understand the existing implementation.
2. Identify the actual remaining planning and scheduling gaps.
3. Determine whether those gaps are theoretically and practically meaningful.
4. Establish appropriate optimal reference solutions.
5. Quantify how far current methods are from those references.
6. Investigate the causes of suboptimality.
7. Develop and test justified improvements.
8. Reject approaches that are ineffective, unsafe, unnecessarily complicated, or already covered by existing research.
9. Select the strongest supported methodological contribution.
10. Evaluate the resulting method using controlled and appropriately sized experiments.
11. Produce reproducible scripts for all research results.
12. Prepare a comprehensive final research and engineering report.

The final result should be a complete research investigation, not simply another software optimization release.

**Do not stop after identifying problems or writing a design document. Implement, experiment, analyze, refine, verify, and report.**

However, do not manufacture a novel contribution or positive result if the evidence does not support one.

---

# 2. FUNDAMENTAL RESEARCH PHILOSOPHY

The goal is not to invent a completely new research field.

A meaningful improvement to an existing method can be a valid research contribution.

Possible acceptable contributions include:

- A new specialization of an established planning algorithm.
- A more effective scheduling policy for a particular constraint structure.
- A useful theoretical characterization.
- A new admissibility condition that meaningfully improves feasible decisions.
- A tighter or cheaper planning bound.
- An algorithmic improvement that closes a measurable optimality gap.
- A rigorous empirical finding that explains an important limitation of existing methods.

However, the following are not sufficient by themselves:

- Applying a known scheduling algorithm to visual tools.
- Combining previously published techniques without demonstrating a new capability or insight.
- Introducing additional mathematical notation.
- Implementing more software features.
- Reporting a speedup only on a carefully selected favorable fixture.
- Claiming novelty without examining the closest existing papers.
- Increasing the number of Monte Carlo processes.
- Showing that hundreds of software tests pass.

The scientific question must drive the implementation.

The research contribution must follow from evidence.

---

# PART I — UNDERSTAND THE COMPLETE EXISTING PROJECT

# 3. PROJECT BACKGROUND

PARSEC-VL is built on OpenVLHarness, an existing tool-augmented visual reasoning framework.

The system supports vision-language agents that interact with external visual tools such as:

- Visual grounding.
- OCR.
- Image zooming and cropping.
- Depth estimation.
- Other existing supported visual capabilities.

The project extends this foundation with:

- A coordinator and multiple worker agents.
- Independent actor state and evidence ownership.
- Optional memory and communication.
- Shared computational resources.
- Global and actor-specific tool budgets.
- Dependency-aware parallel execution.
- Multicore Monte Carlo planning.
- Fixed and selective speculative execution.
- Live execution visualization.

The original motivation was that visual agents frequently alternate between model requests and external tool calls.

For example:

```text
Model decision
    ↓
Grounding
    ↓
Model decision
    ↓
Zoom
    ↓
Model decision
    ↓
OCR
    ↓
Model decision
    ↓
Final answer
```

Some operations are independent.

Others require outputs from preceding operations.

The original PARSEC-VL methodology attempts to expose and execute independent work efficiently while preserving dependencies and investigation semantics.

---

# 4. EXISTING PARSEC-VL METHODOLOGY

The project has three principal parallel-computing mechanisms.

## 4.1 Dependency-aware task scheduling

Visual operations are represented as dependency graphs.

Example:

```text
               Original image
                     |
          +----------+----------+
          |                     |
    Full-image OCR          Grounding
                                |
                               Zoom
                                |
                            Crop OCR
```

Full-image OCR and grounding can potentially execute concurrently.

Zoom depends on grounding.

Crop OCR depends on the actual derived crop.

The scheduler respects:

- Data dependencies.
- Available worker slots.
- Physical resource capacities.
- Budget admission.
- Artifact validity.
- Failure propagation.

Existing scheduler policies include sequential FIFO, parallel FIFO, and critical-path priority scheduling.

For an estimated duration \(\widehat d_v\), the critical-path priority uses an estimated bottom level of the form:

\[
b(v)=\widehat d_v+
\max_{u\in\operatorname{succ}(v)}b(u).
\]

Do not replace this scheduler unnecessarily.

## 4.2 Multicore Monte Carlo planning

The system evaluates alternative execution strategies by simulating their expected operational outcomes.

The evaluator supports:

- Heuristic evaluation.
- Sequential Monte Carlo.
- Process-parallel Monte Carlo.
- Adaptive rollout counts.
- Shared warm process pools.
- Planning deadlines.
- Deterministic rollout identities.
- Common random draws across candidate comparisons.

This is genuine CPU-process parallelism.

It is distinct from overlapping tool-service requests.

## 4.3 Speculative execution

The system can start an authorized alternative before its necessity is known.

For example:

```text
Primary operation:
    Full-image OCR

Conditional alternative:
    Grounding → Zoom → Crop OCR
```

If the primary operation succeeds, the speculative alternative may become unnecessary.

If the primary fails, already-completed alternative work may reduce latency.

The system currently supports:

- S0: No speculation.
- S1: Fixed-width speculation.
- S2: Selective speculation.

Speculative evidence remains isolated until valid adoption.

Already-dispatched work remains charged even when unused.

Pending work may be cancelled according to the existing reservation rules.

---

# 5. EXISTING EXECUTION MODES

Preserve all existing modes.

| Mode | Existing purpose |
|---|---|
| OFF | Original harness execution |
| E0 | Sequential FIFO |
| E1 | Parallel FIFO |
| E2 | Critical-path scheduling |
| E3 | Evaluated action plans without speculation |
| E4 | Fixed-width speculation |
| E5 | Selective budget-aware speculation and bounded replanning |

The current source also supports three E5 performance profiles:

```text
baseline
optimized
further
```

The meanings are:

- `baseline`: Original E5.
- `optimized`: First Course Phase 2 optimization.
- `further`: Final continuation optimization.

Preserve these as historical references.

The new research refinement must be an additional opt-in configuration or clearly identified experimental policy.

Do not silently change the existing baseline definitions.

---

# 6. EXISTING PROJECT RESULTS

The following results are previously reported measurements.

Verify their exact source records before using them in publication figures.

## 6.1 Scheduler performance

Historical independent waiting-task benchmark:

```text
28.48× speedup at 32 scheduler workers
Approximately 89% parallel efficiency
```

This is a waiting-task concurrency benchmark.

It is not CPU-bound computational speedup.

Historical fixed visual-tool plan:

```text
Approximately 1.30–1.31× tool-span speedup
```

The illustrative equal-duration four-operation DAG has a work/span ratio of approximately 1.33.

Pure serial chains showed approximately no parallel speedup.

## 6.2 Monte Carlo strong scaling

Historical fixed computational workload:

```text
6 candidates
50,000 rollouts per candidate
300,000 total rollouts
```

Reported warm-process scaling at 16 CPU processes repeatedly exceeded 12×.

Historical measurements include:

```text
12.26×
12.48×
12.53×
```

The final continuation verification reported approximately 12.14×.

Fixed-work numerical estimates remained reproducible across tested process counts.

Cold process startup and IPC can outweigh these gains for small decisions.

## 6.3 Speculation tradeoffs

Historical controlled scenarios showed:

- Approximately 20% latency reduction when a fallback was frequently needed.
- Approximately 9% latency reduction with substantially more tool calls when the fallback was rarely needed.
- Little benefit or worse performance under resource contention.
- Incorrect outcome priors could cause poor speculative decisions.

In a historical tight-budget scenario:

```text
No speculation completion:       60%
Wide fixed speculation:          37%
Selective headroom protection:  60%
```

These are simulated operational completion results, not visual-answer accuracy.

They are especially important for the proposed research direction.

## 6.4 Course Phase 2 optimization

Four-worker E5 latency improved by:

```text
19.2% in the first controlled experiment
14.2% in an independent repeat
```

Observed fixture answers and tool-call counts remained unchanged.

However, optimized E5 remained slower than OFF and E4 on the short-tool fallback workload.

## 6.5 Final continuation optimization

Safe early crop dispatch reduced:

```text
Grounding-to-crop enqueue wait:
424 ms → 1.7 ms

Answer-ready latency:
724 ms → 680 ms
```

The implementation preserved the required observation order, artifact identities, and budget accounting.

The further E5 profile was:

```text
7.0–8.1% faster than optimized E5
```

on the one-worker parallel fixture across two matched comparisons.

Other integrated workload improvements remained inconclusive.

## 6.6 Structural fast paths

Single-action and serial-plan paths reduced controller work.

Consistent latency improvement was not established.

Do not describe these as universal speedups.

## 6.7 Performance crossover

The final continuation completed 430 controlled fixture trials.

For the one-worker fallback workload:

| Injected model delay | OFF | E4 | Original E5 | Optimized E5 | Further E5 |
|---:|---:|---:|---:|---:|---:|
| 0 ms | 0.329 | 0.346 | 0.422 | 0.406 | 0.408 |
| 50 ms | 0.725 | 0.562 | 0.646 | 0.626 | 0.621 |
| 200 ms | 1.776 | 1.154 | 1.243 | 1.217 | 1.226 |
| 500 ms | 3.898 | 2.337 | 2.446 | 2.427 | 2.417 |
| 1,000 ms | 7.395 | 4.343 | 4.432 | 4.411 | 4.418 |

Values are mean answer-ready seconds.

Further E5 outperformed OFF when the injected model delay was sufficiently high.

However, E4 had a lower mean than E5 in every tested crossover condition among the plan modes.

This is a central research motivation.

Why does the more sophisticated selective planner fail to provide enough additional benefit to recover its planning costs?

## 6.8 Existing regression analysis

A least-squares fit of the one-worker fallback crossover gives approximately:

\[
T_{\mathrm{OFF}}(t_m)
=
0.3579+7.0476t_m
\]

\[
T_{\mathrm{E4}}(t_m)
=
0.3532+3.9863t_m
\]

\[
T_{\mathrm{further}}(t_m)
=
0.4174+4.0018t_m.
\]

Here, \(t_m\) is the injected model-request delay in seconds.

The fitted further-E5 versus OFF crossover is approximately 19.5 ms.

The fitted E4–further-E5 intercept difference is approximately 64 ms.

Important qualifications:

- The intercept contains tool execution and coordination, not only unnecessary overhead.
- The slope corresponds closely to serialized model-request counts in this particular fixture.
- Concurrent model requests and shared queues can invalidate that interpretation.
- The 64 ms difference is not an independently isolated measurement of deliberation cost.
- This model describes a controlled fixture, not actual Qwen inference.

Reproduce this analysis from the raw results where available.

Use it as motivation rather than the main contribution.

---

# 7. EXISTING REAL-MODEL EVALUATION

The project has previously demonstrated one explicitly prompted real Qwen-generated sign plan.

Reported outcome:

```text
Correct answer: EXIT 42
Physical tool calls: 4
Overlapping tool-service interval pairs: 2
```

This establishes the feasibility of real model-generated parallel tool execution.

It does not establish consistent autonomous adoption.

The final authorized evaluation used 12 distinct held-out FSC147 counting tasks.

Three matched arms produced:

| Metric | OFF | Optimized E5 | Further E5 |
|---|---:|---:|---:|
| Completed | 12/12 | 12/12 | 12/12 |
| Mean latency | 6.856 s | 6.718 s | 6.882 s |
| Exact answers | 5/12 | 6/12 | 6/12 |
| MAE | 45.250 | 47.583 | 45.083 |
| Model requests | 60 | 59 | 59 |
| Physical tools | 11 | 11 | 10 |
| Declared plans | 0 | 0 | 0 |

The paired uncertainty interval for further-minus-optimized latency crossed zero substantially.

No comparative real-task speedup was established.

No statistical quality noninferiority was established.

The action-plan machinery was not exercised because no plans were generated.

The observed tasks contained relatively few tool calls.

Therefore, zero plan adoption does not prove that substantial useful parallelism was available and ignored.

Do not interpret these results as proving that the proposed scheduler is ineffective on every real visual investigation.

Do not interpret them as evidence of real-world acceleration.

For the new research direction, these historical results are application context and a scoped limitation.

---

# 8. CURRENT SOFTWARE VERIFICATION

The final continuation reportedly passed:

```text
871 Python tests
451 subtests
351 browser checks
27 full-verifier stages
Zero failures
Zero skips
```

Packaging, offline installation, and source identity checks also passed.

The latest verification used identity-checked checkpoint resumption.

Do not describe it as one uninterrupted process.

Do not remove existing tests or weaken their assertions.

The new research implementation should preserve this foundation and add targeted tests for the exact solver and selected methodological refinement.

---

# 9. IMPORTANT SOURCE MATERIALS

Before changing code, inspect the actual repository.

Relevant files reportedly include:

```text
README.md
docs/REPORT.md
docs/PERFORMANCE_OPTIMIZATION.md
docs/models.md

openvlharness/parsec_vl/dag.py
openvlharness/parsec_vl/scheduler.py
openvlharness/parsec_vl/resources.py
openvlharness/parsec_vl/harness.py
openvlharness/parsec_vl/plans.py
openvlharness/parsec_vl/controller.py
openvlharness/parsec_vl/montecarlo.py
openvlharness/parsec_vl/profiling.py
openvlharness/parsec_vl/experiments.py
openvlharness/parsec_vl/performance.py
openvlharness/parsec_vl/workloads.py
openvlharness/parsec_vl/report.py

scripts/parsec.py
scripts/verify_parsec.sh
scripts/advisor_demo.sh
```

Verify paths rather than assuming they are unchanged.

Historical experiment directories:

```text
outputs/parsec_vl/performance/20261127T183844Z_26bab0ba/

outputs/parsec_vl/performance/20261127T185018Z_13452187/

outputs/parsec_vl/performance/20261127T185443Z_ee69dae4/

outputs/parsec_vl/phase2_continuation_delivery_20261127/

outputs/parsec_vl/phase2_continuation_start_rZEgMymg/
    real-evaluation-design/
```

The source archive may exclude local generated experiment outputs.

If an artifact is unavailable, record that limitation.

Do not recreate missing historical measurements using guessed numbers.

---

# PART II — FINAL RESEARCH DIRECTION

# 10. CENTRAL RESEARCH PROBLEM

The new research investigation is:

**Irreversible speculative dispatch under nonrenewable budgets in conditional tool graphs.**

The central question is:

> When should a planner start speculative operations before their necessity is known, when actions have uncertain durations and outcomes, share limited renewable resources, consume irreversible nonrenewable budget, and require costly deliberation?

The visual-agent application remains the existing PARSEC-VL system.

However, the central contribution should be understandable as an automated planning and scheduling problem independently of the language model.

We are not proposing a new foundation model, reasoning architecture, or model-training method.

---

# 11. WHY THIS PROBLEM IS INTERESTING

Consider two different resource types.

## Renewable resources

Examples:

- GPU execution slots.
- CPU worker slots.
- Shared service capacity.

These resources can become available again after an operation finishes.

Successfully stopping a speculative operation may release its renewable resource.

## Nonrenewable resources

Examples:

- Charged tool-call budgets.
- Irreversible API expenditure.
- Authorized computation credits.

Already-dispatched work remains charged.

Cancelling the result does not necessarily recover the budget.

This creates a different problem from merely preventing speculative tasks from occupying currently needed GPU slots.

A speculative operation may satisfy the immediate spending cap while making a later mandatory investigation impossible.

The problem becomes more interesting when:

- Future mandatory actions depend on unresolved outcomes.
- Some branches are mutually exclusive.
- Completed speculative work may be reused.
- Multiple agents share a global budget.
- Actors have their own individual limits.
- Planning itself consumes time.

Investigate this interaction rather than simply restating conventional critical-path scheduling.

---

# 12. RESEARCH QUESTIONS

The final project should answer four principal questions.

## RQ1 — Optimality

How close are the existing speculative execution policies to the best achievable nonanticipative policy under a clearly specified conditional scheduling model?

## RQ2 — Diagnosis

What causes the difference between current E5 and the best achievable policy?

Possible causes include:

- Insufficient candidate-policy coverage.
- Candidate-selection error.
- Inaccurate operational models.
- Excessive deliberation.
- Unsafe or excessively conservative budget protection.

## RQ3 — Methodological improvement

Can a targeted refinement of the existing E5 methodology close a meaningful portion of that gap while preserving required completion and resource constraints?

## RQ4 — Generalization and tradeoffs

Under which resource, budget, duration, uncertainty, and workload conditions does the refinement remain effective?

These questions determine the final evaluation.

Do not introduce unrelated research questions merely to enlarge the paper.

---

# PART III — LITERATURE AND NOVELTY INVESTIGATION

# 13. MANDATORY RELATED-WORK AUDIT

Before asserting originality, compare the proposed method with the actual algorithms and claims in existing research.

Do not compare only paper titles or abstracts.

Read complete accessible papers, including relevant appendices, algorithm descriptions, formal assumptions, and experimental methodology.

Prior reviews identified the following important research directions.

## Modern agent planning and execution

1. LLMCompiler — An LLM Compiler for Parallel Function Calling.
2. Agent JIT Compilation for Latency-Optimizing Web Agent Planning and Scheduling.
3. Speculative Actions — A Lossless Framework for Faster Agentic Systems.
4. Dynamic Speculative Agent Planning.
5. PASTE and relevant budget-aware extensions.
6. TomasuLLM.
7. AsyncFC.
8. Sherlock.
9. INTENT.
10. DynTaskMAS.
11. SpecEyes.

## Classical planning and scheduling

1. Allocation and Scheduling of Conditional Task Graphs.
2. Speculative scheduling of control-flow-intensive designs.
3. Stochastic resource-constrained project scheduling.
4. Stochastic scheduling policies and elementary decision policies.
5. Conditional temporal networks and contingent planning.
6. Planning and Acting While the Clock Ticks.
7. A Formal Metareasoning Model of Concurrent Planning and Execution.
8. Metareasoning for Planning Under Uncertainty.
9. Information-relaxation methods and nonanticipative bounds.
10. Safe-state resource admission and nonrenewable-resource scheduling.

Verify all titles, authors, versions, publication venues, and dates.

Some names above identify research directions or previously reported candidate papers. Do not assume every bibliographic detail has already been verified.

---

# 14. CLOSEST KNOWN OVERLAPS

The previous research reviews concluded that:

- LLMCompiler already supports parallel function calling and dependency dispatch.
- Agent JIT already compares serial, parallel, and hedged execution using Monte Carlo.
- Speculative Actions already develops selective speculation and latency–cost analysis.
- PASTE already exploits recurring tool sequences and predicts useful future operations.
- TomasuLLM already investigates out-of-order speculative execution and validated commitment.
- Concurrent planning and execution is an established planning research direction.
- Conditional task graphs and stochastic resource-constrained scheduling have extensive classical precedent.

Consequently, none of the following should be the sole novelty claim:

```text
Parallel DAG scheduling
Monte Carlo strategy selection
Selective speculation
Safe artifact forwarding
Conditional task graphs
Planning while executing
Worst-case budget reservation
```

Potential novelty must come from a more specific improvement.

The proposed interaction between irreversible nonrenewable costs, uncertain contingent continuations, shared resources, and deliberation remains a hypothesis requiring validation.

---

# 15. REQUIRED LITERATURE COMPARISON MATRIX

For every closest work, create a structured comparison containing:

| Field | Required investigation |
|---|---|
| Actual problem | What does the paper formally solve? |
| Decision epochs | When can decisions occur? |
| Information available | What future outcomes are unknown? |
| Conditional branches | Are uncertain continuations represented? |
| Renewable resources | Are capacities and contention modeled? |
| Nonrenewable costs | Are irreversible charges modeled? |
| Speculative actions | Can execution precede branch activation? |
| Budget feasibility | Is future mandatory completion protected? |
| Partial reuse | Can completed speculative prefixes reduce future cost? |
| Multiple actors | Are budgets shared across investigations? |
| Deliberation cost | Does the method include planning time? |
| Guarantees | What is actually proven? |
| Baselines | What is the method compared against? |
| Limitations | What assumptions restrict applicability? |
| Distinction | What would the proposed PARSEC-VL method improve? |

Record exact page, section, theorem, or algorithm references for important comparisons.

If a complete paper is inaccessible, mark it as inaccessible rather than claiming that it does not address the proposed problem.

Do not perform a literature search designed only to confirm novelty.

Actively search for papers that could invalidate the proposed contribution.

---

# 16. NOVELTY DECISION RULE

If an existing paper already implements the proposed mechanism, do not merely rename it.

Instead:

1. Identify a substantive limitation of the prior method.
2. Determine whether the current project can remove or reduce that limitation.
3. Implement a justified improvement or faithful specialization.
4. Compare against the relevant prior approach under matched assumptions.
5. Demonstrate a meaningful difference.

If no meaningful distinction survives the literature audit, report that finding.

A rigorous empirical paper may still be possible.

Do not claim to be the first system without strong evidence.

---

# PART IV — PHASE 0: BASELINE PRESERVATION AND SOURCE AUDIT

# 17. FREEZE THE EXISTING REPOSITORY

Before editing:

```bash
pwd
git status --short
git branch --show-current
git rev-parse HEAD
```

Record:

- Source identity.
- Existing uncommitted changes.
- Configuration identities.
- Relevant dependencies.
- Python version.
- CPU allocation.
- GPU inventory, if available.
- Existing service configuration.
- Benchmark manifests.
- Historical result identities.

Create a recoverable checksummed baseline snapshot.

Preserve the current `baseline`, `optimized`, and `further` E5 configurations.

Verify that baseline subprocesses import the intended snapshot.

This is especially important for:

- Editable Python installations.
- Spawned Monte Carlo processes.
- Benchmark subprocesses.
- Test subprocesses.

A frozen source directory is not sufficient proof of isolated execution.

Do not reset, overwrite, or discard existing user changes.

Do not commit or push.

---

# 18. AUDIT THE ACTUAL E5 IMPLEMENTATION

Inspect the existing controller, scheduler, plan representation, budget ledger, and Monte Carlo simulator.

Document the exact semantics of:

1. Candidate generation.
2. Candidate evaluation.
3. Heuristic selection.
4. Monte Carlo selection.
5. Adaptive rollout termination.
6. Planning backend selection.
7. Conditional branch activation.
8. Speculative admission.
9. Global budget reservation.
10. Actor-specific budget reservation.
11. Physical dispatch charges.
12. Cancellation and refunds.
13. Branch adoption.
14. Failure propagation.
15. Bounded replanning.

Produce a source-level audit before designing the new algorithm.

For every important claim, provide exact file locations and relevant functions.

Determine whether the existing candidate set is:

- A collection of static schedules.
- A collection of fixed-width strategies.
- A collection of conditional policies.
- A combination of initial decisions and subsequent reactive rules.
- Something else.

This distinction determines the correct optimality-gap analysis.

Do not assume E5 is an open-loop planner if the code implements closed-loop behavior.

---

# 19. AUDIT EXISTING BUDGET PROTECTION

This is particularly important.

The existing project already claims to protect necessary work from speculative budget consumption.

Determine whether it currently reserves:

- Immediately ready mandatory work.
- All mandatory operations.
- The sum of all possible future branches.
- The maximum cost among mutually exclusive branches.
- Expected future mandatory cost.
- Some combination of these.

Inspect the interaction between global and actor-specific budgets.

Determine whether one actor's speculative execution can consume budget needed by another actor's mandatory future work.

Create small deterministic counterexamples for any confirmed limitation.

If the current controller already implements an equivalent robust contingent reservation rule, do not implement it again as a new research contribution.

The novelty investigation must begin with the actual source.

---

# PART V — PHASE 1: FORMAL REFERENCE PROBLEM

# 20. DEFINE A FINITE CONDITIONAL SCHEDULING MODEL

Use the following notation as a starting point:

\[
\mathcal I=(G,\mathcal R,B,\Omega,\mathcal O).
\]

Where:

- \(G\): Conditional operation graph.
- \(\mathcal R\): Renewable resource capacities.
- \(B\): Global and actor-specific nonrenewable budgets.
- \(\Omega\): Joint probability distribution of modeled durations and outcomes.
- \(\mathcal O\): Rules specifying when information becomes observable.

Each operation should have:

- Unique identity.
- Actor identity.
- Required data dependencies.
- Conditional activation rules.
- Resource requirements.
- Duration distribution.
- Nonrenewable dispatch cost.
- Speculation eligibility.
- Adoption rules.
- Cancellation rules.
- Failure behavior.

The exact model must initially use a finite authorized investigation.

Disable unrestricted replanning within this reference problem.

If bounded replanning is later included, specify its finite action space and budget allowance explicitly.

Do not claim a guarantee that covers undeclared future actions.

---

# 21. OBSERVABILITY AND NONANTICIPATIVITY

The scheduler must not use future outcomes that have not been revealed.

For example, the policy may know:

```text
OCR failure probability: 0.4
```

It must not know:

```text
This particular OCR execution will fail.
```

until the appropriate observation event occurs.

Likewise, when tool durations are stochastic, a policy must not observe the sampled remaining duration unless the runtime actually provides that information.

A running task's elapsed duration may be observable.

Its future completion time generally is not.

The reference solver must use an observable state or belief state sufficient for correct conditional transitions.

If scenarios are correlated, observations must update the appropriate posterior over still-compatible scenarios.

Do not silently assume independent durations or outcomes.

For the first implementation, independence may be an explicitly declared simplifying assumption, but the scope must be recorded.

---

# 22. DECISION EPOCHS

The exact solver needs a tractable, precisely defined decision space.

Start with:

- Time zero.
- Dispatch decisions.
- Operation completion events.
- Outcome revelation events.
- Required adoption or pruning decisions.

Consider whether additional waiting intervals are needed.

With uncertain non-memoryless durations, observing that an operation has not yet completed can provide useful information.

Therefore, restricting decisions to completion events is not automatically equivalent to unrestricted continuous-time optimal control.

Choose one of the following approaches.

## Approach A — Exact event-driven reference

Restrict the policy class explicitly.

Describe the result as:

```text
Exact optimum within the declared event-driven policy class.
```

## Approach B — Finite time-grid reference

Discretize time using integer ticks.

Allow decisions at each permitted tick and incorporate the information provided by elapsed time without completion.

Describe exactness relative to that finite discretization.

## Approach C — Stronger theoretical result

Establish conditions under which the chosen event-driven decision restriction is lossless.

Only make this claim if the assumptions and proof support it.

Prioritize a correct, tractable restricted reference over an ambitious but invalid optimality claim.

---

# 23. OBJECTIVE FUNCTION

Inspect the actual E5 objective.

The existing implementation reportedly uses a score of the form:

\[
J(\pi)=
\lambda\mathbb E_\pi[T]
+
\mu\mathbb E_\pi[C].
\]

Where:

- \(T\) represents the declared operational completion latency.
- \(C\) represents charged tool cost.
- \(\lambda\) and \(\mu\) are configurable weights.

Verify their exact meaning and effective values.

The primary comparison must use matched objective definitions.

Do not change the objective to favor a new method.

## 23.1 Completion feasibility

A policy must not appear superior merely because it terminates without completing required work.

Use the following primary setting:

- The initial instance has at least one feasible mandatory completion policy.
- The required continuation is defined for every modeled scenario in scope.
- Only policies preserving the required completion condition are eligible for the primary optimality comparison.

For the robust setting, require completion under every positive-probability modeled scenario, excluding intrinsic impossibility only through predefined instance eligibility rules.

Do not exclude failures after seeing the policy's results.

Distinguish:

- Intrinsic tool failure.
- Initially infeasible instance.
- Policy-induced budget starvation.
- Policy-induced resource deadlock.
- Successful mandatory completion.

Report infeasible policies separately.

For broader risk-tolerant comparisons, predefine an explicit completion-risk constraint or failure penalty.

Do not compare an unconstrained low-completion policy directly against a robust-completion optimum and call the difference an optimality gap.

---

# PART VI — PHASE 2: BUILD THE EXACT OPTIMAL REFERENCE

# 24. THREE REFERENCE TYPES

Implement or evaluate the following references.

## Reference A — Best fixed policy

Enumerate a predefined set of implementable fixed strategies.

Examples:

- No speculation.
- Fixed width one.
- Fixed width two.
- Different legal initial speculative subsets.
- Fixed priority rules.

Select the policy with the lowest expected objective under the declared model.

This is the best policy within that fixed class.

It is not necessarily the globally optimal online policy.

## Reference B — Exact nonanticipative policy

This is the central reference.

At every observable decision state, enumerate legal scheduling actions.

Future decisions may depend on observations actually revealed by previous operations.

The policy cannot depend on hidden outcomes.

## Reference C — Clairvoyant oracle

Compute an optimistic reference that can know future outcomes and durations.

This is useful for measuring the value of information.

It is not an implementable policy.

Do not use a scenario-wise best action as if it were the optimal nonanticipative policy.

Under matched feasibility and objective assumptions:

\[
V_{\mathrm{clairvoyant}}
\leq
V_{\mathrm{nonanticipative}}
\leq
V_{\mathrm{best\ fixed}}.
\]

Validate this relationship on supported instances.

If a comparison changes constraints or information availability, the inequality may not be applicable.

---

# 25. EXACT SOLVER STATE

Use a sufficient observable state such as:

\[
s=(t,D,I,O,b,r,\theta).
\]

Where:

- \(t\): Current modeled time.
- \(D\): Completed and available operation results.
- \(I\): Running operations and observable elapsed times.
- \(O\): Revealed branch outcomes.
- \(b\): Remaining global and actor budgets.
- \(r\): Resource occupancy.
- \(\theta\): Conditional distribution or belief over compatible scenarios.

Also represent, as required:

- Adopted and unadopted speculative work.
- Already-charged operations.
- Pending reservations.
- Pruned branches.
- Ineligible or failed dependencies.
- Observation-commitment restrictions.

Two states may be merged only when they have equivalent future transition distributions, legal decisions, and remaining objective.

Do not merge states merely because their completed-operation sets match.

---

# 26. EXACT SOLVER ACTION SPACE

At each decision state, consider:

- Dispatch eligible mandatory actions.
- Dispatch eligible speculative actions.
- Dispatch compatible sets of actions.
- Wait.
- Adopt eligible completed speculative work.
- Prune alternatives when permitted.

Do not require all ready operations to start immediately.

Waiting can be beneficial when a soon-to-be-revealed outcome may activate higher-value mandatory work using the same resource.

Allowing the empty dispatch action is therefore important.

However, avoid infinite zero-time loops.

Define a finite progression rule, deadlock semantics, and terminal conditions.

Handle simultaneous completion events consistently.

If dispatches at one epoch are modeled as an atomic set, enforce resource and budget admission over the entire set.

If they are sequential decisions within the same epoch, verify that ordering does not introduce hidden information or duplicate equivalent branches unnecessarily.

---

# 27. DYNAMIC PROGRAMMING REFERENCE

Implement a memoized exact solver or another independently verifiable exhaustive method.

Conceptually:

\[
V^*(s)=
\min_{a\in A(s)}
\left[
c(s,a)+
\sum_{s'}P(s'|s,a)V^*(s')
\right].
\]

The implementation must charge tool cost once at the appropriate dispatch event and count elapsed time once per transition.

Do not charge the same overlapping duration separately for every running action.

If the objective uses answer-ready latency, define the terminal event accordingly.

Track residual speculative work and drain latency separately.

If residual work influences later investigations, it may also require explicit modeling in selected multi-agent instances.

For every solved instance, save:

- Optimal expected objective.
- Expected completion latency.
- Expected charged cost.
- Completion probability.
- Selected initial decision.
- Observable-state policy mapping, where practical.
- Number of expanded states.
- Cache statistics.
- Solver runtime.
- Exactness assumptions.
- Termination status.

Do not label timed-out or partially solved instances exact.

---

# 28. KEEP THE SOLVER PRACTICAL

Start with small instances:

```text
3–6 operations
1–2 resource pools
1–2 unresolved branch points
Deterministic durations or 2-point distributions
Small integer tool costs
One or two actors
```

Extend to seven or eight operations only after measuring state-space growth.

Ten-operation exact instances are optional.

Do not sacrifice correctness to reach a predetermined graph size.

Possible engineering techniques include:

- Memoization.
- Canonical observable-state representation.
- Deterministic action ordering.
- Removing duplicate equivalent dispatch decisions.
- Exact rational arithmetic for tiny validation cases.
- Safe branch-and-bound pruning.
- Explicit maximum state and runtime limits.

Every pruning rule must preserve the claimed exactness.

Approximate solutions and best-known feasible references must be labeled accordingly.

The exact solver is offline research infrastructure.

It must not replace the production Monte Carlo planner.

---

# 29. INDEPENDENT SOLVER VALIDATION

Create a rigorous test suite before using the solver for research conclusions.

At minimum:

## Deterministic cases

1. One operation.
2. Two independent operations.
3. Two dependent operations.
4. Three-operation fork.
5. Fork–join graph.
6. Resource capacity one.
7. Multiple resource pools.
8. Multiple actor budgets.

## Stochastic cases

9. A single Bernoulli branch.
10. Mutually exclusive alternative branches.
11. A duration distribution with two outcomes.
12. Information gained from an observed completion.
13. A case where waiting is optimal.
14. A case where immediate speculation is optimal.
15. A case where clairvoyance has a strict advantage.
16. A case where nonanticipative decisions must agree across indistinguishable scenarios.

## Budget cases

17. Exact budget fit.
18. Budget exhausted before mandatory work.
19. Already-dispatched speculative charge.
20. Pending reservation released safely.
21. Adopted speculative result credited once.
22. Global budget starvation across actors.
23. Initially infeasible instance.
24. Partial branch reuse.

## Execution cases

25. Simultaneous completions.
26. Failed dependency.
27. Unavailable input artifact.
28. Cancellation without budget refund.
29. Terminal answer with residual speculative work.
30. Deadlock and termination handling.

For tiny instances, build an independent exhaustive decision-tree enumerator or use hand-derived analytical solutions.

Do not validate the solver solely against its own transition functions.

Also compare selected deterministic cases against exhaustive feasible schedules or an independent exact optimization formulation where practical.

---

# 30. REQUIRED ANALYTICAL DIAGNOSTIC CASE

Include a small case specifically designed to demonstrate the irreversible-budget issue.

Suppose:

- A primary operation is running and has already been charged.
- Three global budget units remain.
- Outcome A requires two unit-cost operations, A1 and A2.
- Outcome B requires three unit-cost operations, B1, B2, and B3.
- Exactly one continuation is mandatory.
- Both first alternative operations can potentially be started before the outcome is known.
- Resource capacity permits an eligible speculative dispatch.

Investigate these choices:

```text
Wait for the primary result.
Start A1 early.
Start B1 early.
```

Starting A1 is unsafe under robust completion if outcome B subsequently requires all three remaining calls.

Starting B1 can be budget-feasible under either outcome:

- If A is required, B1 plus A1 and A2 consume three units.
- If B is required, the completed or running B1 can be reused, leaving B2 and B3.

Whether starting B1 improves the objective depends on durations, probabilities, and resource contention.

This example demonstrates that safe speculative admission can depend on branch-specific remaining cost, not simply the total number of speculative operations.

Use it as a correctness test and research illustration.

Do not assume the existing E5 implementation fails this test.

Measure it.

---

# PART VII — PHASE 3: OPTIMALITY-GAP DIAGNOSIS

# 31. THE CENTRAL RESEARCH EXPERIMENT

Once the exact reference is independently validated, measure how far current E5 is from it.

Do not modify E5's production policy yet.

Define:

\[
V^*=
\text{optimal nonanticipative reference objective}.
\]

Let:

\[
J^*_{\mathcal C}
=
\min_{\pi\in\mathcal C_{\mathrm{E5}}}J(\pi)
\]

represent the best implementable policy within the actual E5 candidate class.

Let:

\[
J^0_{\mathrm{chosen}}
\]

represent the objective of E5's selected execution policy when deliberation delays are removed.

Let:

\[
J^H_{\mathrm{chosen}}
\]

represent its measured or faithfully modeled objective with deliberation included.

Then investigate:

\[
\begin{aligned}
J^H_{\mathrm{chosen}}-V^*
={}&
(J^*_{\mathcal C}-V^*)\\
&+
(J^0_{\mathrm{chosen}}-J^*_{\mathcal C})\\
&+
(J^H_{\mathrm{chosen}}-J^0_{\mathrm{chosen}}).
\end{aligned}
\]

Interpret the components as:

1. Policy-class restriction.
2. Candidate-selection error.
3. Net deliberation effect.

---

# 32. IMPLEMENT THE DECOMPOSITION CAREFULLY

The identity is algebraically straightforward.

The scientific difficulty lies in making the quantities comparable.

## 32.1 Policy-class restriction

Determine the best policy that E5 could actually represent and execute.

Do not select a different best candidate for each hidden future outcome.

That would give a clairvoyant reference rather than a best implementable candidate.

When E5 replans or reacts to observations, represent its complete candidate policy and subsequent decision rules.

If full enumeration of this class is impractical, use a precisely restricted class or best-known reference and label the result accordingly.

## 32.2 Selection error

Evaluate E5's actual candidate choice against the best candidate using the same independent evaluation distribution.

Separate where possible:

- Finite-rollout estimation error.
- Incorrect outcome priors.
- Incorrect duration estimates.
- Heuristic approximation error.
- Candidate ranking instability.

Use common scenarios across policies.

Do not evaluate a policy using the same noisy Monte Carlo samples that selected it and then treat that score as an unbiased estimate of performance.

## 32.3 Deliberation effect

The planner may overlap useful execution.

It may also change which information becomes available before dispatch.

Therefore, total planning busy time is not automatically added end-to-end latency.

For the first diagnostic, use a clean setting in which deliberation blocks dispatch and the cost can be isolated.

For more realistic cases, use matched timed and zero-delay replay.

Distinguish:

- Measured planner CPU work.
- Planner wall time.
- Critical-path blocking time.
- Net change in execution objective.
- Changes in decisions caused by different observation timing.

If holding the selected policy fixed while removing delays is not possible without changing semantics, disclose the limitation and report the corresponding counterfactual as a net timing-and-policy effect.

Do not force every estimated component to be positive.

## 32.4 Model-estimation error

The simulator used for planning may differ from the evaluation distribution.

Run a known-model experiment first.

Then deliberately perturb the planning model while retaining a fixed independent evaluation distribution.

Report model-estimation error separately where meaningful.

Do not confuse poor priors with insufficient Monte Carlo computation.

---

# 33. MEASURE OPTIMALITY GAP AND GAP CLOSURE

For feasible policies with a positive reference objective:

\[
g(\pi)
=
\frac{J(\pi)-V^*}{V^*}.
\]

For a proposed method:

\[
\operatorname{Closure}
=
\frac{J(\mathrm{E5})-J(\mathrm{new})}
{J(\mathrm{E5})-V^*}.
\]

Only report gap closure where the original gap is positive and the reference problem is matched.

For near-zero original gaps, report absolute differences instead of unstable percentages.

If the proposed method is worse, report negative gap closure.

Report both:

- Operational objective without deliberation, for decision-quality analysis.
- Total objective including relevant deliberation cost, for practical effectiveness.

The exact solver's offline computational time should be reported, but it should not be charged to the execution objective of the ideal reference policy.

This makes the oracle nature of the reference explicit.

---

# 34. REQUIRED DIAGNOSTIC OUTPUT

Produce a report answering:

1. Is E5 meaningfully suboptimal?
2. In which workload families?
3. How large is the recoverable gap?
4. How much gap is attributable to missing candidate policies?
5. How much is attributable to incorrect selection?
6. How much is attributable to deliberation?
7. Does the budget screen admit unsafe speculation?
8. Does it reject safe useful speculation?
9. Does fixed-width E4 approach the optimum in some conditions?
10. Do heuristic-only policies approach the optimum?
11. How much of the apparent advantage comes only from clairvoyant information?
12. Is there a practical research opportunity that survives the literature comparison?

Produce distributions across instances, not only a single favorable example.

Use these results to select the next algorithmic refinement.

---

# PART VIII — PHASE 4: EVIDENCE-DRIVEN ALGORITHM DEVELOPMENT

# 35. DO NOT PRESELECT THE FINAL ALGORITHM

The final methodological contribution must depend on the diagnostic results.

Investigate the following branches.

Choose the smallest meaningful improvement.

Do not integrate every branch merely because it is mentioned in this prompt.

## Decision logic

| Confirmed limitation | Candidate research refinement |
|---|---|
| Unsafe future budget consumption | Contingent-feasibility-aware admission |
| Excessively conservative reservation | Scenario-aware budget reservation |
| Missing useful reactive decisions | Conditional policy-class refinement |
| Good candidates selected incorrectly | Improved candidate evaluation or selection |
| Deliberation dominates recoverable gap | Cost-aware planning termination |
| Poor operational priors dominate | Robustness or sensitivity-aware evaluation |
| Existing E5 is already near-optimal | Empirical characterization rather than an artificial new algorithm |

You may investigate several alternatives during development.

The final proposed method should contain one coherent primary contribution unless evidence establishes that two tightly related refinements are necessary to solve the same problem.

---

# 36. RESEARCH OPTION A — CONTINGENT BUDGET FEASIBILITY

Investigate this option if the source audit and exact-reference experiments establish unsafe or unnecessarily conservative existing budget protection.

## 36.1 Core concept

Let \(h\) represent the observed execution history.

Let \(\Omega(h)\) contain scenarios still compatible with the observations.

Let \(R_\omega(h,a)\) denote a conservative remaining mandatory cost after candidate speculative action \(a\), under scenario \(\omega\).

A possible robust admission condition is:

\[
B_{\mathrm{spent}}
+
B_{\mathrm{outstanding}}
+
C(a)
+
\max_{\omega\in\Omega(h)}
R_\omega(h,a)
\leq B_{\mathrm{total}}.
\]

This is only a conceptual starting point.

Define terms precisely.

Avoid double-counting:

- Already-spent costs.
- Running charged actions.
- Pending reservations.
- Candidate action costs.
- Reusable branch work.
- Remaining mandatory work.

For multiple actors, the constraints must hold jointly.

Independent per-actor checks may not protect the shared global budget.

If the same action can be reused by multiple declared continuations, account for its actual execution semantics rather than charging or crediting it arbitrarily.

## 36.2 Important novelty limitation

This condition resembles classical safe-state reasoning and worst-case reservation.

The inequality is not itself sufficient as a novel contribution.

Investigate whether a specific refinement provides a meaningful improvement over:

- The existing PARSEC-VL controller.
- Immediate-necessity protection.
- Summed-branch reservation.
- Robust worst-case reservation.
- Relevant published contingent resource-admission methods.

Potentially valuable distinctions include:

- Exploiting mutually exclusive branches without sacrificing completion.
- Preserving future feasibility across shared agent budgets.
- Reusing partially completed speculative branches.
- Releasing unnecessary reservations after observations.
- Efficiently representing scenario-dependent resource obligations.

## 36.3 Required comparisons

Implement the following as diagnostic policy variants where supported:

```text
A0: Hard cap only
A1: Immediate mandatory-work protection
A2: Conservative summed-branch reservation
A3: Robust scenario-aware reservation
A4: Current E5 protection
A5: Proposed improved protection
```

A risk-tolerant variant may be evaluated as secondary work.

Do not implement chance-constrained planning as another large algorithm unless the core result requires it.

## 36.4 Required correctness argument

If the selected method claims robust feasibility, specify and justify:

- Which contingencies are represented.
- Which costs are deterministic or conservatively bounded.
- Which running work may legitimately be reused.
- How reservations evolve.
- Why future mandatory work remains feasible.
- Which outcome or failure assumptions are required.

Verify the claimed invariant exhaustively on small supported instances.

A proof that only preserves the immediate spending cap is not enough.

Budget feasibility also does not guarantee successful visual reasoning or protection against arbitrary undeclared replanning.

---

# 37. RESEARCH OPTION B — IMPROVED CONDITIONAL POLICY COVERAGE

Investigate this option if policy-class restriction accounts for a substantial recoverable gap.

The existing candidate class may omit useful reactive strategies.

For example:

```text
Speculate one alternative.
Wait for the next observation.
If outcome uncertainty changes:
    Reconsider the remaining alternative.
```

This may outperform choosing a fixed speculative width once at the beginning.

Potential refinements include:

- Adding a minimal event-conditioned candidate.
- Introducing a bounded contingent dispatch rule.
- Reusing existing replanning machinery more effectively.
- Expanding only the missing policy structure identified by the exact reference.

Do not construct a completely new planner.

Reuse the existing action graph, simulator, scheduler, and budget ledger.

The research contribution should explain:

1. Which useful policy is absent from the original candidate class.
2. Under what conditions it matters.
3. Why the proposed candidate structure captures it.
4. How much additional evaluation cost is introduced.
5. Whether the resulting total objective improves.

An increased candidate count is not automatically beneficial.

Measure both decision value and computation.

---

# 38. RESEARCH OPTION C — IMPROVED CANDIDATE SELECTION

Investigate this option if the existing candidate class contains good policies but E5 chooses them incorrectly.

Possible refinements include:

- Analytical expected-cost evaluation for simple structures.
- More efficient rollout allocation.
- Common-random-number paired comparisons.
- Better use of the existing adaptive evaluator.
- Candidate elimination using justified bounds.
- Robust evaluation when outcome priors are uncertain.

Inspect the existing implementation first because several of these mechanisms may already be present.

Do not present an existing capability as new.

Evaluate:

- Best-candidate identification.
- Expected regret.
- Selection error under small rollout budgets.
- Selection error under misestimated models.
- Additional CPU work.
- End-to-end operational objective.

Separate variance reduction from model-bias reduction.

More rollouts cannot correct a systematically incorrect probability model.

---

# 39. RESEARCH OPTION D — COST-AWARE DELIBERATION

Investigate this option if current E5 already makes good execution decisions but spends too much time reaching them.

The previous proposal considered:

\[
U(s)-L(s)\leq H_{\min}(s),
\]

where:

- \(U(s)\) is the cost of a cheap feasible policy.
- \(L(s)\) is a valid optimistic lower bound.
- \(H_{\min}(s)\) is an unavoidable additional planning cost.

If the maximum possible improvement is smaller than the minimum additional deliberation cost, further planning cannot improve the modeled total objective.

However, there is an important limitation.

A clairvoyant lower bound includes the value of future information.

Monte Carlo planning cannot reveal future tool outcomes.

Therefore, a clairvoyant bound may be valid but too loose to make the gate useful.

## 39.1 Revised research approach

First investigate the maximum improvement available within the actual nonanticipative candidate class.

For a finite candidate class:

\[
\Delta_{\mathcal C}(s)
=
J(\pi_{\mathrm{cheap}})
-
\min_{\pi\in\mathcal C}J(\pi).
\]

Determine whether inexpensive analytical costs or candidate-specific bounds can estimate this value.

The new gate must cost less than the deliberation it avoids.

Do not introduce expensive information-relaxation techniques without evidence that they are required.

## 39.2 Required gate evaluation

Compare:

- Heuristic-only selection.
- Existing fixed-cost gate.
- Existing measured-cost gate.
- Fixed Monte Carlo.
- Adaptive Monte Carlo.
- Proposed bound-based or analytical gate.

Measure:

- Incorrect early stops.
- Unnecessary continued evaluations.
- Planning computation.
- Candidate selection regret.
- Net operational improvement.
- Deadline behavior.
- Performance when planning overlaps execution.

Do not claim a rigorous stopping certificate if the proposed quantities are empirical estimates rather than valid mathematical bounds.

If the mechanism is heuristic, call it a heuristic.

---

# 40. CONTROLLED TRIAL-AND-ERROR RESEARCH LOOP

You have permission to investigate, implement, and reject alternative research mechanisms during development.

Use the following procedure.

## Step 1 — Form a specific hypothesis

Example:

```text
Current E5 overreserves mutually exclusive future work,
preventing beneficial speculative dispatch.
```

## Step 2 — Identify supporting evidence

Use the source audit and exact-reference instances.

Construct a minimal counterexample.

## Step 3 — Define the proposed improvement

Describe:

- The changed decision rule.
- Its assumptions.
- Expected benefit.
- Potential failure cases.
- What remains unchanged.

## Step 4 — Implement the smallest prototype

Use feature flags.

Preserve baseline behavior.

## Step 5 — Run focused validation

Check:

- Budget correctness.
- Resource correctness.
- Dependency correctness.
- Nonanticipativity.
- Required completion.
- Decision quality.
- Planning overhead.

## Step 6 — Evaluate on development instances

Compare against the strongest existing policy and exact reference.

Include negative controls and unfavorable cases.

## Step 7 — Decide

Use one of:

```text
ACCEPT
REFINE
REJECT
INSUFFICIENT EVIDENCE
```

## Step 8 — Record the result

Maintain an experiment ledger containing:

```text
Hypothesis
Implementation version
Source identity
Development instances
Evaluation configuration
Measured results
Failures
Interpretation
Decision
Reason for decision
```

Continue for a bounded number of well-justified iterations.

Initially target no more than three major candidate refinements and a small number of tuning iterations per refinement.

Do not continue endlessly until a positive result appears.

Do not delete unsuccessful experiments.

Do not use the final held-out instance set for trial-and-error development.

The final method must be selected before opening its held-out evaluation results.

If the final evaluation fails, report that outcome. Any subsequent revision requires a new untouched evaluation collection.

---

# PART IX — PHASE 5: BENCHMARK CONSTRUCTION

# 41. CREATE A CONDITIONAL SCHEDULING INSTANCE GENERATOR

Reuse the existing workload and simulation infrastructure.

Do not build another unrelated benchmark framework.

The generator should produce reproducible instances with explicit:

```text
Instance ID
Graph structure
Actor assignment
Resource capacities
Operation duration distributions
Dispatch costs
Outcome probabilities
Conditional activation rules
Observation rules
Speculation eligibility
Global budget
Actor budgets
Expected initial feasibility
Random seed
```

Store instances in a readable, versioned format such as JSON.

Each instance must be reconstructable from its manifest.

Include graph validation and consistency checks.

---

# 42. REQUIRED WORKLOAD FAMILIES

## Family 1 — Independent operations

Tests ordinary parallel scheduling without speculative uncertainty.

Negative control for unnecessary deliberation.

## Family 2 — Serial chains

Tests unavoidable dependencies.

Negative control for speculative overhead.

## Family 3 — Fork–join DAGs

Tests mixed independent and dependent operations.

## Family 4 — Conditional fallback graphs

Tests speculative execution before outcome revelation.

## Family 5 — Mutually exclusive continuations

Tests reservation across alternative future mandatory workloads.

## Family 6 — Shared-resource contention

Tests whether speculation delays necessary work.

## Family 7 — Shared-budget multi-agent investigations

Tests whether one actor consumes budget needed by another actor.

## Family 8 — Reusable partial speculative work

Tests the effect of completed or running branch prefixes.

## Family 9 — Misestimated outcomes or durations

Tests robustness under imperfect operational models.

## Family 10 — Trivial and unfavorable cases

Tests whether the proposed policy avoids unnecessary computation when no improvement is available.

Ensure all families are represented.

Do not construct only instances where the new method is expected to win.

---

# 43. EXPERIMENTAL FACTORS

Consider:

| Factor | Candidate settings |
|---|---|
| Exact graph size | 3–8 operations |
| Larger graph size | 12–24 operations, optional |
| Branch count | 1–3 |
| Actor count | 1–2 initially |
| Resource capacity | 1, 2, 4 |
| Budget pressure | Tight, moderate, generous |
| Primary success probability | 0.1–0.9 |
| Alternative duration | Short, medium, long |
| Alternative cost | Low, high |
| Duration uncertainty | Deterministic, discrete stochastic |
| Outcome estimation | Correct, underestimated, overestimated |
| Planning overhead | Low, measured, high |

Do not execute a complete Cartesian product.

Use a balanced staged or fractional-factorial design.

Prioritize interactions that explain the selected research contribution.

---

# 44. DATASET AND INSTANCE SPLITS

Create separate collections.

## Collection A — Analytical validation

Approximately 12–30 small hand-verifiable instances.

Purpose:

- Solver validation.
- Correctness.
- Theoretical examples.

These cases may be repeatedly inspected.

## Collection B — Development

Approximately 30–50 diverse conditional scheduling instances initially.

Purpose:

- Optimality-gap diagnosis.
- Algorithm development.
- Parameter selection.
- Trial and error.

## Collection C — Frozen exact-reference evaluation

Initially target 60–100 distinct instances, subject to solver tractability.

Purpose:

- Primary final research evaluation.

The final method must be frozen before evaluation.

## Collection D — Larger stress instances

Approximately 30–60 instances if resources permit.

Purpose:

- Scalability.
- Practical decision performance.
- Larger graphs where exact solving may be unavailable.

Do not claim optimality gaps for instances lacking valid exact references.

Use best-known reference values or bounds with appropriate labels.

## Collection E — Real-tool fixed plans

A small, independently selected collection of real visual-tool investigations, if services and authorization permit.

Purpose:

- Validate the application-domain runtime and service behavior.

---

# 45. MINIMUM SIGNIFICANT EVALUATION REQUIREMENT

It may be impractical to run every proposed instance, dataset, policy, and repetition within the available time.

Therefore, implement three tiers.

## Smoke tier

A small set of analytical cases.

Purpose:

- Detect implementation defects.
- Verify commands.
- Confirm solver and policy integration.

Smoke-tier results are not sufficient for a paper.

## Research pilot tier

A diverse development collection with the major policy baselines and exact references.

Purpose:

- Establish whether the research hypothesis is promising.
- Determine computational requirements.
- Estimate variability.
- Select the final method.

## Publication evaluation tier

The frozen held-out collection.

Purpose:

- Support the final quantitative claims.

If the complete publication tier cannot be executed, run the largest scientifically meaningful balanced subset that is feasible.

Freeze the subset-selection rule before observing its results.

Include every relevant workload family.

Do not select only completed or favorable cases after execution.

Report:

```text
Planned instances
Attempted instances
Completed instances
Exact-solved instances
Timed-out instances
Failed instances
Unexecuted instances
Reasons for incomplete execution
```

Provide scripts that can reproduce the completed subset and run the remaining manifest later.

A meaningful partial evaluation is acceptable if accurately scoped.

It must not be described as a completed full evaluation.

---

# PART X — PHASE 6: BASELINES AND FAIR COMPARISON

# 46. REQUIRED BASELINES

Use the strongest relevant comparisons for each research question.

| Baseline | Purpose |
|---|---|
| Sequential no speculation | Minimum-complexity execution |
| Parallel FIFO | Established scheduler |
| Critical-path priority | Established scheduling heuristic |
| S0 | No speculation |
| S1 / E4 | Fixed-width speculation |
| Heuristic selective | Low-cost adaptive policy |
| Original E5 | Original methodology |
| Optimized E5 | First optimized implementation |
| Further E5 | Latest verified implementation |
| Best fixed policy | Best static strategy reference |
| Exact nonanticipative policy | Optimal reference |
| Clairvoyant oracle | Optimistic information bound |
| Proposed refinement | New research contribution |

Not every baseline is required for every experiment.

For example, sequential FIFO is useful for ordinary scheduling but does not necessarily answer a conditional-speculation question.

Do not overload the primary paper with irrelevant baseline comparisons.

---

# 47. EXTERNAL OR LITERATURE-DERIVED BASELINE

Select at least one strong relevant published approach after completing the related-work audit.

It could be:

- A selective-speculation rule.
- A conditional resource-scheduling heuristic.
- A Monte Carlo execution-strategy selector.
- A metareasoning or value-of-computation policy.
- Another directly relevant method.

Implement the closest relevant component faithfully under the shared reference problem.

Record:

- Original paper algorithm.
- Assumptions.
- Implemented features.
- Adaptations.
- Omitted features.
- Parameter choices.
- Verification cases.

Do not claim a simplified adaptation is equivalent to an entire published system.

Do not compare published speedup numbers obtained on different hardware and tasks as though they were matched experiments.

If a faithful external baseline cannot be completed, explicitly disclose that limitation and explain which claims remain unsupported.

---

# 48. FAIR EXPERIMENTAL CONDITIONS

For primary policy comparisons, preserve:

- Conditional graph.
- Mandatory operations.
- Outcome distributions.
- Resource capacities.
- Budget semantics.
- Objective weights.
- Observation structure.
- Speculation eligibility.
- Cancellation behavior.
- Initial conditions.

If a policy changes the action space, describe that as the contribution being evaluated.

Use the same exogenous random scenario across corresponding policies wherever valid.

Generate random outcomes from stable operation, scenario, and attempt identities so that different dispatch order does not accidentally change the underlying random workload.

When runtime contention changes durations, represent that effect consistently rather than pretending durations remain fixed.

Avoid giving the proposed method extra execution capacity or larger budgets without explicit disclosure.

---

# PART XI — PHASE 7: FINAL RESEARCH EXPERIMENTS

# 49. EXPERIMENT GROUP E1 — EXACT SOLVER VALIDATION

Required outputs:

- Analytical expected values.
- Exact solver values.
- Independent exhaustive values.
- Agreement table.
- Nonanticipativity tests.
- Budget and resource tests.
- State-space growth.
- Solver runtime.
- Exactness limitations.

Do not proceed with optimality claims if validation fails.

---

# 50. EXPERIMENT GROUP E2 — BASELINE OPTIMALITY GAP

Compare existing E5 and simpler policies against the exact nonanticipative reference.

Produce:

- Mean and median instance-level gaps.
- Gap distributions.
- Family-specific results.
- Feasibility rates.
- Completion probabilities.
- Best-fixed-policy comparison.
- Clairvoyant versus nonanticipative difference.
- Examples of near-optimal behavior.
- Examples of substantial suboptimality.

Determine whether an algorithmic opportunity actually exists.

---

# 51. EXPERIMENT GROUP E3 — GAP DECOMPOSITION

Measure:

```text
Policy-class restriction
Candidate-selection error
Net deliberation effect
```

Where possible, additionally separate:

```text
Operational-model error
Finite-sampling error
```

Show the dominant limitation by workload family.

Do not report only global averages.

The selected refinement should follow from this analysis.

---

# 52. EXPERIMENT GROUP E4 — SELECTED NEW METHOD

Evaluate the final research refinement against:

- Current further E5.
- E4.
- Heuristic selective policy.
- Best fixed policy.
- Exact nonanticipative reference.
- Relevant literature-derived baseline.

Report:

- Objective improvement.
- Optimality-gap closure.
- Completion feasibility.
- Physical computation.
- Planning overhead.
- Resource-drained latency.
- Speculative waste.

Include the cases where the method is worse.

The new method must improve the declared primary objective or provide a clearly justified improvement in the completion–latency–cost frontier.

---

# 53. EXPERIMENT GROUP E5 — BUDGET AND RESOURCE FRONTIER

Investigate how performance changes as the available budget increases.

Compare policies under:

```text
Tight budget
Moderate budget
Generous budget
```

Measure:

- Probability of mandatory completion.
- Expected answer-ready latency.
- Charged cost.
- Unused speculative work.
- Necessary-work delays.
- Unsafe speculative admission.
- Rejected beneficial speculation.

Construct latency–cost–completion frontiers.

If comparing robust and risk-tolerant methods, do so at matched completion-risk conditions where possible.

A policy with lower latency but substantially worse completion must not be described as unconditionally better.

---

# 54. EXPERIMENT GROUP E6 — DELIBERATION VALUE

Measure the value of planning under varying decision complexity and planning costs.

Investigate:

- Small candidate sets.
- Larger candidate sets.
- Clear candidate winners.
- Nearly tied candidates.
- Short execution durations.
- Long execution durations.
- Cold process pools.
- Warm process pools.
- Shared CPU contention.

Report:

- Candidate-selection regret.
- Decision computation.
- Net operational cost.
- Decision-flip frequency.
- Cases where planning improves selection.
- Cases where additional planning provides no benefit.
- Cases where planning is worse than an inexpensive heuristic.

This connects the existing Monte Carlo mechanism to an ICAPS-relevant planning question.

---

# 55. EXPERIMENT GROUP E7 — ROBUSTNESS

Evaluate the final method under inaccurate operational models.

Examples:

- Overestimated fallback probability.
- Underestimated fallback probability.
- Incorrect duration estimates.
- Changed resource occupancy.
- Distribution shift between development and evaluation.
- Alternative branches more expensive than expected.

Keep hard actual budget admission separate from uncertain predictions.

An uncertain model should not permit violation of a known hard constraint.

Measure:

- Decision regret.
- Completion.
- Latency.
- Waste.
- Sensitivity to estimation error.

Do not tune against the held-out robustness conditions.

---

# 56. EXPERIMENT GROUP E8 — ABLATION AND NEGATIVE CONTROLS

For the selected refinement, remove or disable its individual components where meaningful.

Examples:

- New admission rule without optional deliberation refinement.
- New candidate structure with original selection.
- Original candidate structure with improved selection.
- Proposed gate without its new bound.
- Same method with no speculation.
- Same method using the existing heuristic backend.

The exact ablation depends on the final algorithm.

Do not create meaningless ablations for components that cannot be separated without changing the research problem.

Include:

- Serial-chain controls.
- No useful speculation.
- Extremely cheap tool operations.
- Uncontended independent work.
- Initially near-optimal baseline cases.

A strong method should avoid material unnecessary overhead in situations where no improvement is available.

---

# 57. EXPERIMENT GROUP E9 — SCALABILITY

If time permits, evaluate larger instances.

Potential graph sizes:

```text
12
16
24 operations
```

Increase only after measuring runtime.

The exact solver may not finish these instances.

That is acceptable.

Compare implementable policies and valid best-known reference bounds.

Measure:

- Policy decision time.
- Simulator work.
- Memory consumption.
- Number of evaluated candidates.
- Overall operational objective.
- Completion.
- Planning deadline behavior.

Preserve the existing fixed-work multicore Monte Carlo strong-scaling result as supporting evidence.

Do not spend the main research budget trying to increase the historical 12× scaling figure.

---

# PART XII — REAL SYSTEM AND DATASET VALIDATION

# 58. PRESERVE HISTORICAL REAL EVALUATION

The existing 12-task FSC147 evaluation remains valid historical evidence.

Do not alter its answers, timing results, or interpretation.

It did not exercise the conditional-plan machinery because no plans were generated.

The new research paper should therefore distinguish:

1. Optimality and decision quality on specified conditional scheduling problems.
2. Actual implementation performance on controlled harness executions.
3. Behavior of the real visual-language model.

Do not collapse these into one performance claim.

---

# 59. REAL-TOOL FIXED-PLAN VALIDATION

This is the preferred practical application validation for the new scheduling paper.

It does not depend on natural Qwen plan adoption.

If authorized services are available, use existing declared visual plans involving:

- Grounding.
- OCR.
- Zoom.
- Crop inspection.
- Independent region operations.
- Conditional alternatives.

Use matched authorized operations and input artifacts.

Evaluate current E5, the selected new policy, and appropriate reference execution strategies.

Select approximately 6–12 distinct real-tool-backed plan instances initially.

Use several repetitions per important comparison, depending on actual cost.

This is a proposed minimum practical target, not a claim of statistical power.

Include both:

- Useful speculation cases.
- Cases where speculation is wasteful or resource-constrained.

## Important restrictions

Do not fabricate a tool failure or successful result and label it real.

A workload using actual tools but scripted activation conditions must be labeled accordingly.

A real tool result that determines actual branch activation should be distinguished from a controlled injected condition.

Verify output equivalence and artifact provenance where the workload is fixed.

Do not assume two nondeterministic backend responses are identical.

The purpose is to determine whether the operational advantages observed in the scheduling model survive actual runtime overhead and service behavior.

---

# 60. MODEL FIDELITY

An important reviewer objection would be:

```text
The exact solver and Monte Carlo planner use the same simulator,
so the new policy only appears better inside its own model.
```

Address this directly.

Compare modeled predictions with actual harness execution.

Where possible, use:

- Measured tool duration distributions.
- Measured queue waiting.
- Actual service capacities.
- Recorded contention effects.
- Trace-derived operation structures.

Historical SAM3 measurements showed substantial degradation at concurrency four.

Do not use a fixed-duration exact model to claim realistic optimality under load-dependent service times unless that assumption is validated.

For the exact reference, it is acceptable to restrict the model to stable-duration resources or explicitly controlled workloads.

For broader runtime experiments, include load-dependent behavior and report the difference.

Evaluate whether policy rankings agree between:

```text
Exact model
Independent simulation
Actual fixture execution
Real-tool execution, if available
```

Do not hide disagreement.

Model fidelity is itself an important scientific result.

---

# 61. RESOURCE AND AUTHORIZATION RESTRICTIONS

Before starting any expensive inference or tool-service experiment:

- Inspect the current service configuration.
- Check existing listeners and health.
- Check GPU occupancy and ownership.
- Determine whether required cached models and datasets are available.
- Estimate the run count and resource requirement.

Do not:

- Restart unrelated services.
- Terminate other users' jobs.
- Download large models or datasets automatically.
- Launch unauthorized GPU workloads.
- Run hundreds of model requests without a resource cap.

This prompt authorizes the offline research implementation, CPU-based reference solving, controlled synthetic experiments, and fixture experiments within the available assigned resources.

It does not independently authorize new GPU inference or real-service resource consumption beyond existing explicit user authorization.

Prepare a bounded real-tool evaluation manifest and request authorization if required.

If services are unavailable or authorization is missing, complete the offline work and prepare runnable commands.

Do not stop the entire research project because one optional real-service experiment is blocked.

---

# PART XIII — STATISTICAL AND SCIENTIFIC REQUIREMENTS

# 62. CLASSIFY ALL EVIDENCE

Use these labels consistently.

## SYNTHETIC

Exact or simulated scheduling problems with declared distributions.

## FIXTURE

Actual harness execution with scripted model decisions, controlled tool transports, or injected delays.

## REAL-TOOL

Actual visual-tool execution with a specified or scripted plan.

## REAL-AGENT

Actual language-model-driven investigations.

This expands the previous REAL classification to avoid ambiguity.

Do not describe real-tool fixed-plan execution as autonomous real-agent planning.

---

# 63. EXACT EXPECTATIONS VERSUS SAMPLED RESULTS

When an expected objective is calculated exactly:

- Report the exact expected value or numerical precision.
- Report across-instance variability.
- Do not fabricate Monte Carlo standard deviations.

When a policy is evaluated by simulation:

- Use independent evaluation seeds.
- Use common scenarios across corresponding policies.
- Record repetitions.
- Report dispersion.
- Use paired uncertainty analysis where appropriate.

For actual wall-clock benchmarks:

- Interleave or randomize execution order.
- Record hardware and pool state.
- Preserve all raw trials.
- Report mean and median.
- Report sample standard deviation.
- Report paired differences and confidence intervals for important comparisons.
- Report tail latency only with adequate sample sizes.

Do not treat multiple repetitions of one instance as independent evidence about a population of scheduling problems.

Use the instance as the primary unit for across-workload conclusions.

---

# 64. AVOID EVALUATION BIAS

Before evaluating the final method, freeze:

- Source identity.
- Algorithm configuration.
- Candidate parameters.
- Primary objective.
- Completion requirement.
- Held-out instance manifest.
- Primary baseline.
- Statistical analysis.
- Failure treatment.
- Stopping criteria.

Do not:

- Remove unfavorable instances.
- Change the objective weights after seeing results.
- Select a favorable speculation width using the held-out data.
- Modify the evaluation dataset to increase reported improvement.
- Rerun only slow baseline trials.
- Hide failed or interrupted executions.
- Claim statistical significance from overlapping or isolated point estimates.

If a post-evaluation correction is necessary for a correctness bug, record the original result, document the correction, and perform a scientifically appropriate fresh evaluation.

---

# 65. PROPOSED RESEARCH SUCCESS CRITERIA

These are engineering and research-management thresholds, not conference acceptance requirements.

Agree on them before using the final evaluation data.

## Initial algorithmic opportunity

A promising development result might include:

- At least approximately 5% recoverable gap on a meaningful fraction of eligible instances.
- A provisional threshold of 25% of the development collection.
- A clear cause of the gap.
- A plausible improvement distinct from existing methods.

These thresholds should not replace scientific judgment.

A smaller numerical gap may still reveal a significant theoretical or practical result.

## Final method target

Aim to:

- Close a substantial portion of the original positive gap, provisionally 30% or more.
- Preserve required completion under the primary setting.
- Avoid hard budget violations.
- Avoid material regression on negative controls.
- Demonstrate improvement on the frozen evaluation, not only development instances.
- Show that the improvement remains after relevant planning costs are included.

Do not alter these thresholds to declare success after observing results.

If the method fails to meet them, report that honestly.

A strong negative finding may support a different empirical research contribution.

---

# PART XIV — PHASE 8: THEORY AND CORRECTNESS

# 66. DEVELOP ONE USEFUL THEORETICAL RESULT

The final paper should have a precise mathematical characterization appropriate to the selected refinement.

Possible directions include:

- A contingent-feasibility property.
- A characterization of when an irreversible speculative admission is safe.
- A policy-class dominance or sufficiency result.
- A valid bound on recoverable decision improvement.
- A condition under which inexpensive planning is sufficient.
- A counterexample showing a limitation of existing speculation policies.

Select the theoretical result after identifying the actual methodological opportunity.

Do not force a theorem onto an empirical algorithm.

Do not claim novelty for routine mathematical facts such as:

```text
A budget cap is preserved if every action checks the budget cap.
```

Instead, explain a meaningful relationship between the research constraints and execution decisions.

---

# 67. THEORY VALIDATION

For every claimed proposition:

1. State assumptions.
2. Define variables.
3. State the conclusion precisely.
4. Provide a proof or rigorous argument.
5. Identify cases outside the theorem's scope.
6. Construct boundary-condition examples.
7. Search for counterexamples using the exact solver.
8. Compare with equivalent known results in the literature.

Finite exhaustive testing does not constitute a general mathematical proof.

If no proof is established, describe the property as an empirical observation or conjecture.

Do not fabricate guarantees.

---

# 68. IMPORTANT LIMITATIONS TO PRESERVE

A robust budget-feasibility guarantee for a finite conditional graph does not necessarily cover:

- Arbitrary newly generated model actions.
- Unbounded replanning.
- Unknown future tool costs.
- Timing-dependent failures outside the model.
- Mutable artifact dependencies.
- Unmodeled external resource interference.
- Semantic correctness of visual evidence.
- Correctness of the final language-model answer.

State the scope explicitly.

---

# PART XV — CODE IMPLEMENTATION AND INTEGRATION

# 69. PRESERVE THE EXISTING METHODOLOGY

Keep:

- Existing OpenVLHarness foundation.
- Existing coordinator and worker organization.
- Existing pretrained models.
- Existing tool capabilities.
- Existing `Execute_Action_Plan` interface.
- Existing DAG representation where possible.
- Existing scheduler.
- Existing Monte Carlo simulator.
- Existing speculative branch controller.
- Existing budget ledger.
- Existing memory and artifact ownership.
- Existing Investigation Studio.

Add only what is required for the selected research contribution.

Do not introduce:

- A new VLM.
- Model fine-tuning.
- Reinforcement learning.
- A learned scheduler.
- A separate distributed framework.
- A new general-purpose agent runtime.
- Another visualization application.
- Dataset-specific hardcoded solutions.

---

# 70. SUGGESTED CODE ORGANIZATION

Use the existing source structure.

Potential additions:

```text
openvlharness/parsec_vl/
    exact_reference.py
    conditional_instances.py
    policy_analysis.py
    research_experiments.py
```

These filenames are suggestions.

Prefer fewer modules if the existing implementation supports clean integration.

The production policy refinement should remain near the existing controller and planning modules.

The exact reference and independent validation implementation should be sufficiently separate to expose errors rather than merely reproducing the same implementation bug.

Do not duplicate the entire scheduler.

Do not create a second production budget system.

---

# 71. REQUIRED FEATURE ISOLATION

The new policy must be selectable independently.

For example, an additional research-policy option or performance profile may be appropriate.

Use actual repository conventions.

Ensure:

```text
OFF unchanged
E0–E4 unchanged
Original E5 unchanged
Optimized E5 unchanged
Further E5 unchanged
New research refinement opt-in
```

Add explicit effective-configuration recording.

Every result must identify the actual policy and source version.

---

# 72. AUTOMATED TESTING

Add tests for:

## Exact reference

- Independent analytical agreement.
- Observable-state correctness.
- Nonanticipativity.
- Resource admission.
- Budget admission.
- Conditional outcomes.
- Waiting.
- Exactness restrictions.
- Timeout and incomplete-result labeling.

## Benchmark generator

- Reproducibility.
- Graph validity.
- Probability normalization.
- Correct activation semantics.
- Initial feasibility.
- Split disjointness.
- Stable instance identities.

## Gap decomposition

- Consistent objectives.
- Correct candidate-class references.
- Correct deliberation attribution.
- Infeasible-policy treatment.
- Zero-gap behavior.
- Missing-reference behavior.

## Selected new method

- Hard budget correctness.
- Required completion where guaranteed.
- Resource constraints.
- Speculative branch isolation.
- No double charging.
- No unsupported refunds.
- Correct adoption.
- Correct pruning.
- Deterministic behavior under fixed inputs.

## Existing runtime

- Existing E0–E5 behavior.
- Plan execution.
- Artifact ownership.
- Image identities.
- Memory.
- Communication.
- Replay.

Do not modify tests merely to make a broken implementation pass.

---

# PART XVI — COMPLETE REPRODUCTION SCRIPTS

# 73. PROVIDE ONE COHERENT RESEARCH ENTRY POINT

Extend the existing `scripts/parsec.py` interface or create a narrowly scoped research runner.

Avoid creating dozens of inconsistent standalone scripts.

The final interface must provide equivalent functionality to:

```bash
python scripts/parsec.py research --help
```

These are proposed commands.

Implement the actual interface and verify every documented flag.

Possible sections:

```text
audit
reference-validation
diagnosis
budget
candidate-selection
deliberation
development
evaluation
ablation
robustness
scaling
real-tools
figures
report
```

Support reproducible seed, output directory, instance manifest, and policy-selection options.

---

# 74. REQUIRED TOP-LEVEL SCRIPTS

Provide a small set of executable scripts for the user and paper reviewers.

Suggested names:

```text
scripts/run_icaps_research.sh
scripts/verify_icaps_research.sh
scripts/reproduce_icaps_results.sh
scripts/build_icaps_figures.sh
scripts/icaps_demo.sh
```

Reuse existing repository scripts where appropriate.

Do not create these exact names if a cleaner existing entry point already provides equivalent functionality.

The final report must identify the actual names.

## Script A — Research smoke test

Should:

- Validate environment.
- Run analytical reference cases.
- Execute a small matched policy comparison.
- Validate the result artifacts.
- Finish without GPU inference.

## Script B — Development investigation

Should:

- Run the exact-reference development instances.
- Evaluate current baselines.
- Produce the optimality-gap decomposition.
- Evaluate selected development refinements.

## Script C — Frozen research evaluation

Should:

- Load the frozen manifest.
- Verify source and configuration identities.
- Run the selected method and baselines.
- Generate raw results.
- Resume incomplete stages safely.

## Script D — Figure and table reproduction

Should:

- Read recorded results.
- Verify result identities.
- Recreate every quantitative paper figure and table.
- Require no new inference.
- Fail clearly if required raw records are missing.

## Script E — Verification

Should:

- Run targeted research tests.
- Run existing relevant PARSEC tests.
- Validate exact-reference results.
- Audit budget and resource invariants.
- Check reproducibility and package integrity.

## Script F — Advisor demonstration

Should provide a short CPU-only demonstration showing:

1. A conditional scheduling instance.
2. Why irreversible speculative dispatch matters.
3. Current E5 decisions.
4. The exact nonanticipative reference.
5. The measured optimality gap.
6. The selected new policy.
7. The resulting performance and completion tradeoff.

Do not make the demonstration depend on loading a large VLM.

---

# 75. QUICK, PILOT, AND FULL EXECUTION TIERS

The final scripts must support manageable execution tiers.

Conceptually:

```bash
bash scripts/run_icaps_research.sh --smoke

bash scripts/run_icaps_research.sh --pilot

bash scripts/run_icaps_research.sh --full
```

The smoke tier should be small.

The pilot tier should execute a meaningful subset covering the main scientific questions.

The full tier should reproduce the declared publication evaluation.

Do not claim these commands work until you have implemented and executed the relevant commands.

The final script documentation must state:

- Prerequisites.
- Hardware requirements.
- Measured execution time on the actual environment.
- Which experiments run.
- Which experiments are skipped.
- Expected output locations.
- How to resume.
- How to detect failure.
- Whether real tools or model inference are used.

Provide a practical command sequence the user can execute without manually reconstructing the research environment.

---

# 76. RESUMABLE EXPERIMENT EXECUTION

Exact solving and larger evaluation runs may be interrupted.

Use identity-checked checkpoint resumption.

Each completed group should record:

```text
Experiment ID
Instance manifest hash
Source hash
Configuration hash
Policy identity
Seed
Command
Start and end time
Exit status
Raw artifact hash
Completion status
```

Resume only when the relevant identities match.

Preserve interrupted and failed records.

If a full sweep cannot complete, allow the remaining groups to be resumed in their original predetermined order.

Do not silently substitute earlier results produced from a different source configuration.

---

# 77. EXPERIMENT OUTPUT STRUCTURE

Use unique Git-ignored directories.

Suggested structure:

```text
outputs/parsec_vl/icaps2027/
    <research-run-id>/
        manifest.json
        effective_config.json
        source_identity.json
        environment.json

        literature/
        baseline_audit/
        reference_validation/
        development/
        candidate_experiments/
        frozen_evaluation/
        ablations/
        robustness/
        scalability/
        real_tools/

        raw/
        traces/
        logs/
        figures/
        tables/

        results.json
        REPORT.md
        REPRODUCIBILITY.md
```

Adapt this to existing project conventions.

Do not overwrite historical PARSEC-VL results.

Do not include credentials, tokens, private service secrets, or unnecessary private data in the research package.

---

# PART XVII — PUBLICATION-QUALITY FIGURES AND TABLES

# 78. REQUIRED FIGURES

Generate figures from actual results.

Use readable academic styling, consistent fonts, accessible colors, clear axes, and evidence labels.

Provide vector PDF or SVG versions where practical, along with PNG previews.

## Figure 1 — Conditional speculative scheduling example

Explain:

- Primary operation.
- Uncertain continuation.
- Renewable resource capacity.
- Irreversible tool budget.
- Safe versus unsafe early dispatch.

This may be a clearly labeled conceptual diagram.

## Figure 2 — Exact-reference validation and scalability

Show:

- Agreement with analytical and exhaustive results.
- Exact solver runtime.
- State-space growth by graph size.

## Figure 3 — Existing policy optimality gaps

Compare:

- E4.
- Heuristic selective.
- Existing E5 variants.
- Best fixed policy.
- Exact nonanticipative reference.

Use distributions rather than only aggregate means.

## Figure 4 — Optimality-gap decomposition

Show:

- Policy-class restriction.
- Selection error.
- Deliberation effect.

Break down the results by relevant workload family.

## Figure 5 — Final proposed method

Compare current E5 and the selected refinement.

Show:

- Expected objective.
- Optimality gap.
- Gap closure.
- Completion.

## Figure 6 — Latency–cost–completion frontier

Show the actual tradeoff across budget or resource conditions.

## Figure 7 — Deliberation value

Show how planning computation affects decision regret and total operational cost.

## Figure 8 — Robustness and uncertainty

Show performance under incorrect outcome or duration models.

## Figure 9 — Ablation

Show which part of the final method provides the benefit.

## Figure 10 — Runtime or real-tool validation

Use measured fixture or real-tool results.

If real-tool validation is unavailable, do not generate a fictional empirical plot.

## Optional figures

- Larger-instance scalability.
- Shared-budget multi-agent starvation.
- Exact policy decision map.
- Existing PARSEC-VL architecture.
- Existing Monte Carlo strong scaling.
- Historical real-agent limitations.

Select the most relevant figures for the actual paper.

Do not create ten primary figures merely because they are listed here.

---

# 79. REQUIRED TABLES

Prepare machine-readable CSV or JSON and publication-oriented LaTeX tables for:

1. Problem and workload characteristics.
2. Literature comparison.
3. Exact solver validation.
4. Exact solver scalability.
5. Existing E5 optimality gaps.
6. Gap decomposition.
7. Final method versus baselines.
8. Completion feasibility.
9. Resource and budget sensitivity.
10. Deliberation costs.
11. Robustness.
12. Ablations.
13. Real-tool results, if available.
14. Historical real-agent results.
15. Final software verification.

Every table must be regenerated from recorded results.

Do not manually insert expected or invented measurements.

Keep a mapping between table rows and source artifact identities.

---

# 80. FIGURE AND TABLE CLAIM AUDIT

Create a publication evidence manifest.

For every proposed quantitative claim, record:

```text
Claim ID
Exact numerical statement
Evidence category
Experiment ID
Instance collection
Policy configuration
Raw source file
Aggregation procedure
Figure or table ID
Uncertainty information
Limitations
```

Example:

```text
Claim: Method X closes Y% of current E5's positive gap.
Evidence: SYNTHETIC exact-reference experiment.
Population: Frozen eligible conditional instances.
Baseline: Further E5.
Objective: Matched latency–cost score.
Limitations: Exact event-driven policy class.
```

The final user should be able to trace every number intended for the paper to its actual research artifact.

---

# PART XVIII — RESEARCH REPORT AND PAPER SUPPORT

# 81. REQUIRED FINAL ENGINEERING AND SCIENTIFIC REPORT

After completing implementation and evaluation, produce a comprehensive report.

Suggested file:

```text
docs/ICAPS2027_RESEARCH_REPORT.md
```

Also save a run-specific copy under the final experiment output directory.

The report should contain the following sections.

## A. Starting state

- Repository identity.
- Frozen baselines.
- Environment.
- Existing verification status.
- Available services.
- Available historical data.

## B. Existing methodology

Explain the actual current E5 algorithm and assumptions.

## C. Related-work audit

Explain the closest papers and what they already contribute.

Identify what remains potentially distinct.

State inaccessible or incomplete literature evidence.

## D. Formal research problem

Define the conditional scheduling model, objective, information structure, resource constraints, budget semantics, and completion conditions.

## E. Exact reference

Describe the solver.

Explain its exactness scope, decision epochs, and nonanticipative information constraints.

## F. Reference validation

Provide analytical and exhaustive comparison results.

Report all failures and corrections.

## G. Current E5 optimality gaps

Show distributions and family-specific results.

Distinguish best-fixed and clairvoyant references.

## H. Gap decomposition

Identify the relative contributions of policy restriction, selection error, and deliberation.

Explain uncertainties or approximation limitations.

## I. Budget audit

State what existing budget protection actually does.

Provide source-level evidence and counterexamples where relevant.

## J. Development attempts

For every attempted refinement:

```text
Hypothesis
Method
Experimental result
Benefits
Failures
Correctness considerations
Decision to retain or reject
```

Do not hide failed approaches.

## K. Final selected contribution

Explain:

- What changed.
- Why the change addresses the measured gap.
- What remains unchanged.
- Why the method is distinct from the closest verified existing methods.
- What properties are proven or empirically supported.

## L. Final algorithm

Provide precise pseudocode and mathematical definitions.

## M. Final frozen evaluation

Present all primary results.

Include uncertainty, completion, latency, cost, and gap closure.

## N. Ablations

Identify the actual mechanism responsible for improvement.

## O. Robustness and limitations

Show where the method fails or loses its advantage.

## P. Practical validation

Report actual fixture and real-tool evidence.

Keep historical real-agent evidence separate.

## Q. Research contributions

State only contributions supported by implementation and experiments.

Distinguish original methodological findings from inherited components.

## R. Verification

Report:

- Test counts.
- Failures.
- Skips.
- Interrupted stages.
- Source identity.
- Reproducibility checks.
- Exact-reference validation.
- Packaging.

## S. Reproduction commands

Provide every verified command required to reproduce the experiments, figures, tables, and demonstration.

## T. Publication readiness

Provide a critical assessment of whether the final evidence is sufficient for:

- An ICAPS long paper.
- A focused ICAPS short paper.
- A workshop paper.
- A later research cycle.

Do not promise acceptance.

## U. Remaining work

Identify genuinely unresolved issues.

Distinguish required future work from optional extensions.

---

# 82. RESEARCH PAPER SUPPORT MATERIALS

Prepare materials that help the human authors write the paper.

Include:

- Verified problem formulation.
- Algorithm pseudocode.
- Mathematical derivations.
- Theoretical assumptions and proof notes.
- Literature comparison matrix.
- Research-question-to-evidence mapping.
- Publication figures.
- Reproducible tables.
- Claim audit.
- Limitations.
- Suggested paper organization.
- Experiment methodology notes.

The target conference has specific policies concerning AI-assisted manuscript writing.

Verify the current ICAPS 2027 and applicable AAAI author policies.

Use the coding agent for implementation, analysis, mathematical investigation, experiment documentation, and artifact preparation.

Do not generate a submission-ready manuscript in violation of the conference's authorship rules.

The actual submitted research paper remains the responsibility of the human authors.

---

# 83. PROVISIONAL PAPER ORGANIZATION

The eventual manuscript should focus on research rather than the project's complete software-development history.

Suggested organization:

1. Introduction and motivation.
2. Related work.
3. Conditional scheduling problem formulation.
4. Exact nonanticipative reference.
5. Optimality-gap analysis.
6. Selected methodological refinement.
7. Theoretical characterization.
8. Experimental methodology.
9. Results.
10. Ablations and robustness.
11. Application validation.
12. Limitations and conclusion.

Most historical engineering details, Studio screenshots, and full test logs belong in supplementary material.

The central paper must establish a planning or scheduling contribution.

---

# PART XIX — ICAPS DEADLINE AND RESEARCH DECISION GATES

# 84. DEADLINE CONTEXT

The previously verified ICAPS 2027 schedule lists:

```text
Abstract deadline: December 7, 2026
Paper deadline: December 14, 2026
```

Verify the current official conference information before making submission decisions.

The target is a focused research project, not an indefinitely expanding implementation.

Use the following priorities.

## Priority 0 — Mandatory foundation

- Baseline preservation.
- Source audit.
- Exact reference formulation.
- Independent solver validation.
- Literature differentiation.

## Priority 1 — Mandatory scientific diagnosis

- Current E5 optimality gaps.
- Budget audit.
- Gap decomposition.
- Selection of one research refinement.

## Priority 2 — Mandatory method evaluation

- Implement selected refinement.
- Development experiments.
- Frozen exact-reference evaluation.
- Strong baselines.
- Negative controls.
- Main ablations.

## Priority 3 — Supporting evidence

- Larger stress instances.
- Real-tool fixed-plan validation.
- Extended model-fidelity analysis.
- Additional theory where justified.

Do not delay Priority 0 and Priority 1 to implement optional features.

---

# 85. GO/NO-GO CHECKPOINT

The original research plan establishes December 5 as an important decision checkpoint.

A long-paper methodology effort should proceed only if:

1. The exact reference is validated.
2. The current method has a meaningful recoverable limitation.
3. The literature audit supports a specific research distinction.
4. A practical refinement is available.
5. Development evidence is promising.
6. There is sufficient time for frozen evaluation and human manuscript review.

If these conditions are not met:

- Consider a narrower empirical paper if the finding is substantial.
- Consider a workshop submission.
- Preserve the work for a later research cycle.

Do not rush an unsupported novelty claim to meet a conference deadline.

Do not continue implementing unrelated mechanisms to make an incomplete contribution appear larger.

---

# 86. EXECUTION WHEN TIME OR COMPUTE IS LIMITED

If the available environment cannot complete the entire plan, prioritize in this order:

1. Correct exact-reference solver.
2. Source and budget audit.
3. Reproducible development instance collection.
4. Existing E5 gap decomposition.
5. One justified methodological refinement.
6. Focused correctness tests.
7. Meaningful frozen evaluation subset.
8. Strong baseline comparison.
9. Primary figures and tables.
10. Reproduction scripts.
11. Final report.
12. Optional additional experiments.

Do not return only an implementation design if meaningful execution is possible.

Run at least a significant controlled evaluation covering the central research hypothesis.

If the full evaluation remains incomplete, provide the exact commands and manifest required to complete it.

State clearly which findings are preliminary.

---

# PART XX — FINAL DELIVERABLES

# 87. DELIVERABLE 1 — IMPLEMENTED RESEARCH CODE

Deliver:

- Exact reference solver.
- Independent reference validation.
- Conditional workload generator.
- Optimality-gap analysis.
- Selected improved E5 policy, if supported.
- Experimental integration.
- Configuration and provenance handling.
- Regression tests.

Preserve all important existing functionality.

---

# 88. DELIVERABLE 2 — VERIFIED EXPERIMENTS

Deliver actual executed results for:

- Exact reference validation.
- Existing E5 diagnosis.
- Budget-feasibility investigation.
- Selected refinement development.
- Final controlled evaluation.
- Strong baselines.
- Negative controls.
- Ablations.
- Robustness.

Provide real-tool results only where actually authorized and completed.

---

# 89. DELIVERABLE 3 — REPRODUCTION PACKAGE

Deliver:

```text
Source snapshot or archive
Source checksum
Environment specification
Frozen instance manifests
Raw measurements
Experiment scripts
Verification scripts
Figure-generation scripts
Table-generation scripts
Advisor demonstration
Detailed reproduction instructions
```

The package should support:

- A quick demonstration.
- A meaningful pilot.
- Full research evaluation.
- Regeneration from saved data.
- Identity-checked resumption.

If anonymization is needed for submission, create a separate anonymized export rather than destructively changing the working repository.

Remove identifying machine paths, personal information, credentials, and author metadata from that export as appropriate.

---

# 90. DELIVERABLE 4 — FINAL RESEARCH REPORT

Provide the comprehensive A–U report described above.

Also include a concise executive summary answering:

1. What was the actual performance problem?
2. How was it established?
3. What did the exact solver reveal?
4. Which component caused the largest recoverable optimality gap?
5. Which alternative methods were attempted?
6. Which were rejected?
7. What is the final selected method?
8. How does it differ from prior work?
9. What theoretical properties are established?
10. What actual experimental improvements were achieved?
11. Were completion and budget constraints preserved?
12. Does the method improve total performance after including planning cost?
13. Where does it fail?
14. How much of the planned evaluation was completed?
15. What remains unresolved?
16. How can every result be reproduced?

---

# 91. DELIVERABLE 5 — MASTER RESULTS TABLE

Create a consolidated table resembling:

| Policy | Objective | Optimality gap | Completion | Latency | Charged cost | Planning time |
|---|---:|---:|---:|---:|---:|---:|
| No speculation | Measured | Measured | Measured | Measured | Measured | Measured |
| Fixed speculation | Measured | Measured | Measured | Measured | Measured | Measured |
| Heuristic selective | Measured | Measured | Measured | Measured | Measured | Measured |
| Original E5 | Measured | Measured | Measured | Measured | Measured | Measured |
| Further E5 | Measured | Measured | Measured | Measured | Measured | Measured |
| Literature-derived baseline | Measured | Measured | Measured | Measured | Measured | Measured |
| Proposed method | Measured | Measured | Measured | Measured | Measured | Measured |
| Exact reference | Reference | 0% | Reference | Reference | Reference | Offline solver time separately |

Populate it only with actual results.

If a quantity is not applicable or unavailable, state that.

Provide family-specific breakdowns and uncertainty alongside the aggregate table.

---

# 92. DELIVERABLE 6 — CRITICAL NOVELTY ASSESSMENT

At the end, explicitly evaluate the final contribution using the following structure.

## Existing knowledge

What already existed in previous research?

## Identified gap

What meaningful problem remains insufficiently addressed under the chosen formulation?

## Actual proposed improvement

What precisely did this project add?

## Evidence of improvement

What analytical, controlled, and practical results support it?

## Closest competing method

What is the closest existing published algorithm, and how does the final method differ?

## Remaining originality uncertainty

What previous research could not be fully verified?

## Contribution strength

Rate separately:

```text
Planning relevance
Problem formulation
Algorithmic originality
Theoretical support
Baseline strength
Experimental rigor
Practical effectiveness
Reproducibility
Overall research readiness
```

Use a 1–10 scale with explanations.

These ratings are qualitative assessments, not acceptance probabilities.

Do not inflate the ratings merely because the code is complete.

---

# 93. FINAL RESPONSE FORMAT

Your final response to the user must begin with the actual outcome.

Example structure:

```text
Overall outcome:
    COMPLETED / PARTIALLY COMPLETED / BLOCKED

Selected research contribution:
    ...

Reference solver:
    ...

Most important discovered gap:
    ...

Implemented refinement:
    ...

Best measured improvement:
    ...

Completion and budget behavior:
    ...

Novelty evidence:
    ...

Final evaluation coverage:
    ...

Remaining limitations:
    ...
```

Then provide:

1. A readable research explanation.
2. Main quantitative results.
3. Theoretical findings.
4. Significant negative results.
5. Final source and report paths.
6. Important figure paths.
7. Exact reproduction commands.
8. Verification summary.
9. Remaining work.
10. Research-readiness assessment.

Do not provide only a long list of changed files.

The user needs to understand the scientific contribution and its supporting evidence.

---

# 94. NON-NEGOTIABLE SCIENTIFIC RESTRICTIONS

Do not:

- Invent benchmark results.
- Invent experiments.
- Invent literature references.
- Invent statistical significance.
- Invent theoretical guarantees.
- Claim novelty without comparing relevant prior work.
- Present a clairvoyant policy as an implementable online policy.
- Label an approximate or timed-out solver exact.
- Expose sampled future durations to nonanticipative policies.
- Ignore informative elapsed time without declaring the restriction.
- Compare different objectives as matched optimality gaps.
- Compare policies with different completion constraints unfairly.
- Treat failed investigations as successful low-cost executions.
- Refund already-dispatched irreversible work.
- Double-count reusable speculative results.
- Ignore shared global budget constraints.
- Claim arbitrary replanning is covered by a finite-plan guarantee.
- Treat all planner busy time as critical-path delay.
- Double-count overlapping operation durations.
- Use the held-out evaluation set for method development.
- Remove unfavorable instances.
- Hide failed or rejected algorithms.
- Claim simulation results establish real-agent acceleration.
- Claim real tool overlap proves simultaneous GPU computation.
- Describe scripted plans as naturally generated model plans.
- Claim statistical quality preservation from identical small-sample results.
- Claim a new scheduling algorithm merely because its name is different.
- Change the foundation model.
- Replace the existing project architecture.
- Launch unauthorized real inference.
- Overwrite historical results.
- Reset or discard existing work.
- Commit or push changes without permission.

---

# 95. FINAL RESEARCH ACCEPTANCE CHECKLIST

## Research foundation

- [ ] Existing project understood.
- [ ] Current baseline frozen.
- [ ] Relevant source code audited.
- [ ] Existing E5 budget behavior established.
- [ ] Closest prior work examined.
- [ ] Research problem formally specified.

## Optimal reference

- [ ] Exact reference implemented.
- [ ] Information structure correct.
- [ ] Decision epochs documented.
- [ ] Nonanticipativity verified.
- [ ] Independent analytical cases passed.
- [ ] Exhaustive tiny-instance comparisons passed.
- [ ] Resource and budget constraints validated.
- [ ] Exactness scope correctly stated.

## Research diagnosis

- [ ] Current E5 evaluated against reference.
- [ ] Best-fixed-policy comparison completed.
- [ ] Clairvoyant reference separated.
- [ ] Gap decomposition completed.
- [ ] Budget starvation investigated.
- [ ] Excessive reservation investigated.
- [ ] Dominant recoverable limitation identified.

## Methodological refinement

- [ ] Proposed mechanism follows from measured evidence.
- [ ] Closest prior-work distinction checked.
- [ ] Development alternatives tested.
- [ ] Failed alternatives recorded.
- [ ] Final method selected before held-out evaluation.
- [ ] Existing architecture preserved.
- [ ] Relevant theoretical properties examined.

## Evaluation

- [ ] Development collection recorded.
- [ ] Held-out instance manifest frozen.
- [ ] Strong baselines executed.
- [ ] Significant controlled evaluation completed.
- [ ] Completion and cost reported.
- [ ] Optimality-gap closure reported.
- [ ] Deliberation cost included.
- [ ] Negative controls included.
- [ ] Ablations completed.
- [ ] Robustness evaluated.
- [ ] Incomplete experiments identified.
- [ ] Practical validation completed where authorized.

## Reproducibility

- [ ] Research scripts implemented.
- [ ] Smoke tier executed.
- [ ] Pilot tier executed.
- [ ] Full or meaningful frozen subset executed.
- [ ] Resumption verified.
- [ ] Figures generated from recorded data.
- [ ] Tables generated from recorded data.
- [ ] Advisor demonstration executed.
- [ ] Source and artifact checksums recorded.
- [ ] Final verification performed.

## Research communication

- [ ] Complete final report generated.
- [ ] Positive and negative findings retained.
- [ ] Novelty assessment grounded in evidence.
- [ ] Paper-support materials prepared.
- [ ] Reproduction commands verified.
- [ ] Publication limitations disclosed.
- [ ] No unsupported claims made.

---

# FINAL INSTRUCTION

You are not simply optimizing a parallel scheduler.

You are investigating a planning problem in which an agent must make irreversible speculative execution decisions before uncertain future requirements become known.

The existing PARSEC-VL project already demonstrates:

- Efficient parallel execution of declared work.
- Strong multicore Monte Carlo scaling.
- Budget-aware speculative execution.
- Repeatable controlled performance improvement.
- Safe dependency-ready visual-tool execution.
- Extensive automated verification.

The unresolved question is whether its planning decisions are actually close to the best feasible online decisions.

Begin there.

Build and validate the exact nonanticipative reference.

Measure the current E5 optimality gap.

Separate candidate limitations, selection error, model error, and deliberation effects.

Investigate irreversible budget starvation and unnecessarily conservative reservation.

Then use those findings to develop the smallest meaningful improvement.

Experiment rigorously. Perform bounded trial and error. Reject unsuccessful or redundant mechanisms. Preserve the historical baselines.

Evaluate the final selected contribution on a frozen, diverse instance collection with strong baselines and an appropriate exact reference.

Where practical and authorized, validate the execution mechanism using the existing real visual-tool system.

Deliver working code, measured results, scientific analysis, verified reproduction scripts, figures, tables, an advisor demonstration, and a complete final research report.

The objective is a research contribution that can withstand critical examination by automated planning and scheduling researchers.

**Do not optimize for impressive-looking numbers. Optimize for scientifically valid evidence, meaningful methodological improvement, and reproducibility.**

If the results support a novel algorithmic contribution, explain exactly what it is and why it matters.

If they support a rigorous empirical contribution instead, explain that honestly.

If the evidence remains insufficient, state what is missing.

Complete as much of the scientifically meaningful implementation and evaluation as the available resources permit, and make all remaining work reproducible.

Do not stop at a proposed plan.

**Implement, investigate, measure, improve, verify, and report.**