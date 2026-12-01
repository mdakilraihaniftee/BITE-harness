# PARSEC-VL — Final ICAPS 2027 Research Implementation, Methodological Development, Experimental Evaluation, and Reproducibility

## Research project

**PARSEC-VL: Parallel Adaptive Reasoning with Speculative Execution and Constrained Tool Budgets**

## Final provisional research direction

**Budget-Structured Adaptive Speculation in Conditional Tool Graphs under Irreversible Resource Constraints**

## Provisional paper title

**Speculative Scheduling under Irreversible Budgets: Feasibility, Adaptivity, and Deliberation in Conditional Tool Graphs**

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

Historical course branch:

```text
proj654
```

Verify the actual repository, branch, working tree, source identity, and experiment artifacts before beginning.

---

# PART I — YOUR ROLE AND RESEARCH MISSION

## 1. Your role

Act simultaneously as:

- A senior automated planning and scheduling researcher.
- A stochastic optimization researcher.
- A resource-constrained scheduling specialist.
- A parallel computing engineer.
- A research software developer.
- An experimental methodology specialist.
- A critical scientific reviewer.

You are responsible for implementing, investigating, testing, refining, and evaluating the proposed research methodology.

This is not an ordinary software development assignment.

The primary objective is not to maximize the number of implemented features.

The primary objective is to establish a scientifically defensible research contribution suitable for a competitive automated planning and scheduling venue.

---

## 2. Overall objective

The PARSEC-VL project has already undergone several substantial implementation and research phases.

The latest independent review concluded that the project has:

- Strong engineering infrastructure.
- A validated exact nonanticipative reference.
- A useful conditional scheduling formulation.
- A production-integrated contingent budget protection mechanism.
- Evidence that irreversible speculative dispatch can destroy future affordability.
- Evidence that adaptive scheduling decisions can improve operational objectives.
- A promising but currently weak inexpensive one-observation heuristic.
- Several unresolved comparison mismatches.
- Insufficiently established algorithmic originality.

Your mission is to resolve those remaining scientific issues.

The final research should answer:

> How can a scheduler exploit uncertainty, progressive observations, reusable speculative work, and scenario-specific budget structure to make safe and computationally worthwhile execution decisions?

More specifically:

1. Characterize the feasible speculative decision space under irreversible budgets.
2. Establish the actual value of adaptivity, information, and private dependency access.
3. Develop a strong shielded rollout policy using the existing PARSEC-VL Monte Carlo infrastructure.
4. Investigate whether the structure of contingent budget constraints permits substantially more efficient candidate generation and evaluation.
5. Determine when additional planning computation is worth performing.
6. Demonstrate the selected methodology through the actual PARSEC-VL runtime.
7. Establish a defensible contribution relative to the closest previous research.

The scientific direction is characterization-first, with a specific methodological opportunity.

Do not assume that the proposed algorithm will necessarily succeed.

Investigate it.

---

## 3. What is meant by a novel research contribution

The user does not require an entirely new research field.

A meaningful contribution can improve an existing planning or scheduling approach through:

- A useful new specialization.
- A less restrictive feasibility condition.
- A more efficient algorithm.
- A stronger theoretical characterization.
- A meaningful improvement in a latency–cost–completion tradeoff.
- An experimentally established insight not adequately characterized in previous work.
- A principled exploitation of a particular problem structure.

However, combining established mechanisms does not automatically establish novelty.

The following ideas already have substantial prior work:

- Parallel tool DAG scheduling.
- Critical-path scheduling.
- Monte Carlo planning.
- Rollout.
- Speculative execution.
- Private speculative state.
- Conditional scheduling.
- Nonanticipative policies.
- Safe-state admission.
- Value of information.
- Metareasoning.
- Branch-and-bound.
- Constraint-based candidate pruning.

Do not present any of these generic mechanisms as an independent invention.

The contribution must arise from a demonstrated, meaningful improvement or characterization within the particular PARSEC-VL scheduling problem.

---

## 4. Research integrity requirements

You must implement and evaluate the proposed ideas through bounded trial and error.

If an initial method fails:

1. Identify the cause.
2. Determine whether the failure is due to an implementation error, weak model, inadequate candidate coverage, insufficient planning budget, incorrect assumptions, or a genuine algorithmic limitation.
3. Design a targeted diagnostic.
4. Implement the smallest justified refinement.
5. Evaluate it on development data.
6. Retain it only if supported by the evidence.

Do not repeatedly tune until a favorable held-out result appears.

Do not change the research objective after observing unfavorable final results.

Do not manufacture novel terminology for established methods.

If the evidence ultimately supports an empirical characterization rather than a novel algorithm, report that accurately.

If neither contribution is sufficiently established, report that the paper is not ready.

Scientific validity takes priority over submission pressure.

---

# PART II — UNDERSTAND THE EXISTING PARSEC-VL PROJECT

## 5. Original methodology

PARSEC-VL extends OpenVLHarness, a tool-augmented visual-language agent framework.

The existing system includes:

- A coordinator.
- Multiple worker agents.
- Actor-specific memory.
- Optional peer communication.
- Visual grounding.
- OCR.
- Image cropping and Zoom.
- Depth estimation.
- Other existing visual capabilities.
- Shared computational resources.
- Global tool-call budgets.
- Per-actor budgets.

The original PARSEC-VL research introduced three principal parallel execution mechanisms.

### A. Dependency-aware scheduling

Tool operations form dependency graphs.

Independent operations may execute concurrently.

Dependent operations must wait until their required artifacts and observations become available.

### B. Multicore Monte Carlo planning

The existing planner evaluates alternative execution strategies through:

- Heuristic evaluation.
- Sequential Monte Carlo.
- Parallel Monte Carlo.
- Process pools.
- Adaptive rollout counts.
- Planning deadlines.
- Deterministic rollout identities.
- Measured planning gates.

### C. Selective speculative execution

Authorized alternative operations may execute before their necessity has been established.

Speculative results remain isolated.

A valid speculative result can be adopted instead of repeating the corresponding physical tool call.

Already-dispatched work remains charged even when its result becomes unnecessary.

The final research must preserve these central ideas.

---

## 6. Historical execution modes

The repository supports historical modes including:

| Mode | Purpose |
|---|---|
| OFF | Original harness execution |
| E0 | Sequential FIFO |
| E1 | Parallel FIFO |
| E2 | Critical-path list scheduling |
| E3 | Evaluated plans without speculation |
| E4 | Fixed-width speculation |
| E5 | Selective speculation and bounded replanning |

Historical E5 performance profiles include:

```text
baseline
optimized
further
```

The newer research executor supports host-declared conditional plans.

Preserve all historical policies.

Do not silently modify the definition of a previous baseline.

New experimental policies must remain opt-in.

---

## 7. Important historical performance measurements

Previous PARSEC-VL investigations reported:

| Experiment | Historical result |
|---|---:|
| Independent waiting-task concurrency | 28.48× at 32 workers |
| Fixed visual-tool DAG | Approximately 1.30–1.31× tool-span acceleration |
| Fixed-work CPU Monte Carlo | Approximately 12–12.5× at 16 warm processes |
| Four-worker optimized E5 | 19.2% fixture latency reduction |
| Independent repeat | 14.2% fixture latency reduction |
| Further one-worker parallel optimization | 7.0–8.1% fixture latency reduction |
| Grounding-to-crop enqueue wait | 424 ms → 1.7 ms |
| Associated answer-ready latency | 724 ms → 680 ms |

These measurements belong to different experimental conditions.

They must not be combined into one overall speedup claim.

Waiting-task concurrency is not CPU-bound acceleration.

Monte Carlo strong scaling does not establish end-to-end visual-agent speedup.

These results provide engineering context and motivation, not the principal novelty of the ICAPS paper.

---

## 8. Historical real-model evidence

A previous explicitly prompted real Qwen investigation:

- Correctly answered `EXIT 42`.
- Executed four physical tool operations.
- Produced two overlapping tool-service interval pairs.

However, natural model adoption of the declared plan interface remained weak.

A previous 12-task real counting evaluation reported:

| Metric | OFF | Optimized E5 | Further E5 |
|---|---:|---:|---:|
| Completed | 12/12 | 12/12 | 12/12 |
| Mean latency | 6.856 s | 6.718 s | 6.882 s |
| Exact answers | 5/12 | 6/12 | 6/12 |
| Declared plans | 0 | 0 | 0 |

No real-task acceleration was established.

The conditional scheduling machinery was not exercised by those natural model-generated investigations.

Do not attempt to solve natural VLM plan adoption as part of this research phase.

The paper's principal problem is scheduling already-authorized conditional investigations.

---

# PART III — EXISTING RESEARCH RESULTS THAT MUST BE PRESERVED

## 9. First exact-reference investigation

The earlier research phase implemented an exact nonanticipative reference for finite conditional scheduling problems.

Important files include:

```text
openvlharness/parsec_vl/research/reference.py
openvlharness/parsec_vl/research/independent.py
openvlharness/parsec_vl/research/policies.py
```

Inspect the complete actual research package.

The reference supports:

- Finite operation DAGs.
- Conditional activation.
- Finite supported worlds.
- Discrete stochastic durations.
- Renewable resource capacities.
- Irreversible nonrenewable costs.
- Global and actor-specific budgets.
- Reusable paid operations.
- Nonanticipative decisions.
- Completion-event decision epochs.

The independent exhaustive enumerator agreed with the original reference on 21 validation cases.

All 40 development and 80 frozen instances were solved and reproduced.

The reference is exact only within its declared model and decision-event class.

It does not establish unrestricted continuous-time optimality.

---

## 10. Important negative finding concerning E5

Actual historical E5 selectors were evaluated on 24 production-matched single-fallback instances.

These cases contained:

- One actor.
- A fixed primary lead.
- A single fallback.
- Restricted speculative choices.
- Known operational distributions.

All three historical E5 profiles reached the exact operational objective on all 24 cases.

Therefore, the hypothesis that E5 necessarily makes poor decisions was not supported in this restricted class.

Historical measured effects included:

| Source | Mean effect |
|---|---:|
| Further E5 root deliberation | 27.63 ms |
| Original E5 root deliberation | 58.86 ms |
| Cheap heuristic operational regret | 8.33 ms |
| Reversed outcome prior | +162.29 ms |
| Shortened primary duration estimate | +39.79 ms |

An additional exploratory audit used ten planner seeds:

| Rollouts | Decisions | Suboptimal selections | Mean regret | Mean decision time |
|---:|---:|---:|---:|---:|
| 16 | 240 | 16 | 9.77 ms | 0.49 ms |
| 64 | 240 | 3 | 0.81 ms | 1.71 ms |
| 256 | 240 | 0 | 0 ms | 5.33 ms |

These additional measurements were in-process selector experiments.

They were not whole-runtime comparisons.

Their scientific implication is that a planner can spend considerable computation selecting a decision that is already easy, while errors in its operational model may create substantially greater regret.

This is an important motivation for selective planning effort.

---

## 11. Irreversible budget starvation

The initial research investigation established that an immediate spending cap is insufficient to preserve future mandatory obligations.

Consider a pending observation and three remaining budget units.

```text
World A requires:
    A1 → A2

World B requires:
    B1 → B2 → B3
```

All operations cost one unit.

Starting A1 early can exhaust budget needed by world B.

Starting B1 early can remain feasible in both worlds because:

- In A, B1 is unnecessary but A1 and A2 still fit.
- In B, B1 is reusable and only B2 and B3 remain.

The two prospective speculative operations have equal immediate cost but different effects on future feasibility.

This phenomenon is central to the research.

The previous 80-instance investigation reported:

| Policy | Robust instances |
|---|---:|
| Legacy-inspired admission projection | 66/80 |
| Scenario-aware admission | 80/80 |

The policies tied in operational objective on the 66 jointly robust instances.

The new experimental policy did not outperform the strongest fixed reference.

The earlier research established a useful feasibility finding, not a general scheduling improvement.

---

# PART IV — LATEST PRODUCTION-INTEGRATED RESEARCH CONTINUATION

## 12. Latest implementation

The most recent continuation integrated the new conditional policy through the actual production scheduler.

Important source files include:

```text
openvlharness/parsec_vl/contingent.py
openvlharness/parsec_vl/contingent_decision.py
openvlharness/multi_agent/obligations.py
openvlharness/multi_agent/budget.py
tests/parsec_vl/test_contingent.py
```

The entry point is reportedly:

```python
execute_contingent_plan(...)
```

Verify its actual interface.

The implementation uses:

- Existing scheduler.
- Existing resource pools.
- Existing capability lifecycle.
- Existing shared budget ledger.
- Existing actor memory.
- Conditional obligation registration.
- Atomic admission.
- Speculative result isolation and adoption.

This is a host-declared finite conditional execution contract.

It is not equivalent to the original model-facing E5 alternative-plan protocol.

Current restrictions include:

- One active declaration per ledger.
- Unit physical tool charges.
- Actor-local dependencies.
- Explicit finite supported outcomes.
- Fixed declared mandatory operation sets.
- No arbitrary new obligations discovered during execution.

Do not silently remove or reinterpret these restrictions.

---

## 13. Latest exact-reference and benchmark results

The continuation reported:

| Collection | Size |
|---|---:|
| Analytical validation | 24 |
| Development pilot | 60 |
| Frozen held-out evaluation | 108 |
| Budget frontier | 48 |
| Larger mixed workloads | 36 |
| Production fixture configurations | 18 |

All 108 frozen instances solved exactly.

The principal instances contain four to six operations and three or four supported worlds.

The six workload families are:

1. Independent observations.
2. Correlated observations.
3. Actor-tight budgets.
4. Shared reusable prefixes.
5. Survival or timing information.
6. Negative controls.

The exact adaptive reference improved upon:

| Reference | Improved cases | Mean objective saving |
|---|---:|---:|
| Root-only speculation | 71/108 | Approximately 280.0 ms |
| Best fixed priority list | 31/108 | Approximately 42.5 ms |

These are operational objectives, excluding additional planning overhead.

The best fixed list is an instance-specific offline reference over a restricted policy class.

It reacts to revealed activation but uses a fixed priority ordering.

Do not describe it as a zero-cost deployable online policy.

---

## 14. Latest master results

The previous primary objective was:

\[
J(\pi)=\mathbb{E}[T_{\mathrm{answer}}]+\lambda\mathbb{E}[C]
\]

with:

\[
\lambda=250\text{ ms per charged unit}.
\]

The reported objective is expressed in milliseconds-equivalent units.

| Policy | Robust cases | Mean objective | Mean exact gap |
|---|---:|---:|---:|
| Serial | 108/108 | 6131.79 ms | 55.01% |
| Early-start | 108/108 | 4509.77 ms | 15.49% |
| Legacy-inspired | 73/108 | 4033.39 ms | 3.74% |
| Ready-only | 73/108 | 4033.39 ms | 3.74% |
| Joint priority | 108/108 | 4024.55 ms | 2.69% |
| Scenario-selective | 108/108 | 3974.26 ms | 1.21% |
| Summed obligations | 108/108 | 4044.18 ms | 3.19% |
| Static-prior | 108/108 | 4062.25 ms | 3.62% |
| Posterior-greedy | 108/108 | 4030.96 ms | 2.64% |
| One-observation deferral | 108/108 | 4001.86 ms | 1.83% |
| Best fixed list | 108/108 | 3973.68 ms | 1.20% |
| Root-only | 108/108 | 4211.16 ms | 7.48% |
| Exact adaptive | 108/108 | 3931.20 ms | 0% |

Important:

The legacy and ready-only objectives are evaluated over their robust subsets.

Do not directly compare those means against full-population objectives.

The selected one-observation method improved on posterior-greedy by 29.1 ms.

It lost to the original best fixed reference by approximately 28.2 ms.

It lost to scenario-selective by approximately 27.6 ms.

The original comparison did not establish algorithmic superiority.

---

## 15. Latest completion results

The protected policy completed every supported scenario in 108/108 instances.

Legacy-inspired admission did so in 73/108.

Removing protection from the selected ranking resulted in 84/108.

Mean scenario-weighted completion was approximately:

```text
Legacy-inspired:            89.0%
Ready-only:                 89.4%
New ranking, unprotected:   94.9%
Protected policies:        100.0%
```

All fully protected alternatives also achieved 108/108.

The completion result supports the importance of protecting future obligations.

It does not uniquely support the selected ranking heuristic.

Furthermore, robust completion is expected under the abstract model when the invariant holds and required work succeeds.

The experimental contribution should quantify the usefulness, permissiveness, costs, and limits of different admission approaches rather than merely demonstrate the expected guarantee.

---

## 16. Latest production fixtures

The new executor ran through the actual production scheduler and ledger using synthetic local visual-tool transports.

Reported results:

| Policy | Completed | Mean evidence-ready time | Mean physical calls |
|---|---:|---:|---:|
| Legacy-inspired | 33/36 | 187.2 ms on completing runs | 3.50 |
| Wait for guards | 36/36 | 249.0 ms | 2.67 |
| Static ranking | 36/36 | 189.6 ms | 3.50 |
| Posterior-greedy | 36/36 | 193.4 ms | 3.50 |
| One-observation deferral | 36/36 | 190.6 ms | 3.17 |

The legacy failure involved an irreversible charge for an unnecessary crop, leaving insufficient budget for a subsequently required crop.

The failure was reproduced across three repetitions of one distinct configuration.

The selected method's mean host-return time was approximately 216.0 ms, compared with its 190.6 ms evidence-ready time.

These are distinct completion measurements.

The existing fixture evidence supports runtime integration and budget protection.

It does not establish broad practical acceleration.

---

## 17. Larger mixed workloads

The previous selected method completed all 36 larger mixed workloads robustly.

However, it was:

- 53.3 ms worse on average than early-start.
- 18.2 ms worse on average than posterior-greedy.

These instances include mandatory work competing with speculative operations for resources.

This suggests that the current local speculation score may inadequately account for resource interference and downstream mandatory work.

The final research should investigate this weakness through stronger rollout and matched diagnostics.

Do not merely retune speculation probabilities.

---

# PART V — IMPORTANT INDEPENDENT AUDIT FINDINGS

The following findings came from previous source inspections, independent reproductions, and an external research review.

They must be independently checked in the actual repository before becoming publication claims.

## 18. Dependency-access mismatch

The new production contingent executor reportedly requires:

```python
all(
    parent in self.visible
    for parent in item.action.depends_on
)
```

Therefore, dependent operations wait for their prerequisites to become adopted or otherwise authoritative.

The broader research reference and some stronger baselines permit dependent speculative execution from successfully completed private prerequisites.

This creates different permitted action spaces.

The original comparison mixes:

- Scheduling-policy quality.
- Execution capability.

A post-hoc dependency-matched reference experiment reportedly found:

| Policy | Original objective | Adopted-dependency objective |
|---|---:|---:|
| Exact adaptive | 3931.20 ms | 3984.08 ms |
| Best fixed list | 3973.68 ms | 4026.39 ms |
| Scenario-selective | 3974.26 ms | 4026.97 ms |
| One-observation deferral | 4001.86 ms | 4001.86 ms |

Under that single-constraint matching:

- Deferral improved on best fixed by approximately 24.52 ms.
- Deferral improved on scenario-selective by approximately 25.11 ms.
- Mean instance-level exact gap fell from approximately 1.83% to 0.52%.

The exploratory decomposition was:

```text
Total gap against private-dependency optimum: 70.66 ms
Dependency-access component:                 52.88 ms
Remaining restricted policy gap:             17.78 ms
```

Approximately 74.8% of that aggregate historical gap was associated with the dependency restriction.

Do not present this percentage as a general property of conditional scheduling.

It is dependent on the historical workload mixture.

The analysis was post-hoc and requires independent validation.

---

## 19. Historical E5 already supports private dependent execution

Previous source inspection identified that historical E5 uses isolated alternative contexts, with behavior resembling:

```python
self.runtime.context(isolated=i > 0)
```

and dependency checks against:

```python
run.ctx.results
```

This reportedly permits authorized dependent operations to execute using branch-local results before authoritative adoption.

Therefore, private dependent execution may already exist in the historical architecture.

The new host-declared contingent executor appears more restrictive.

Your task is to verify:

- Exactly how the historical speculative branch executes dependent steps.
- Whether private artifacts can be used safely before adoption.
- How operation identities and branch ownership are maintained.
- Whether the old mechanism is reusable under the new obligation contract.

Do not create another independent speculative artifact system if the existing architecture can be reused.

Do not claim private dependent execution as a novel mechanism.

---

## 20. Information mismatch

The exact reference reportedly groups possible worlds according to:

```python
(time, tuple(observed))
```

This permits inference from completion timing and event order.

The production contingent executor reportedly filters worlds using explicit observed outcomes, resembling:

```python
world.outcomes[key] == value
```

This difference can affect:

- Belief updates.
- Scenario support.
- Budget reservations.
- Candidate eligibility.
- Speculative priorities.

The previous dependency-matched reference still does not necessarily match the production information structure.

This must be corrected.

Do not assume that removing time from a state variable is sufficient.

Completion order, running-operation identities, and elapsed time can also reveal hidden information.

---

## 21. Negative-control discrepancy

The report incorrectly stated that all eighteen negative controls tied the exact reference.

The archived case:

```text
v2-heldout-negative-14
```

reportedly contains:

| Policy | Initial dispatch | Modeled time | Objective |
|---|---|---:|---:|
| Exact | 0, 1, 3 | 2925 ms | 3925 ms |
| Early-start | 0, 1, 3 | 2925 ms | 3925 ms |
| One-observation | 0, 1, 2 | 3375 ms | 4375 ms |
| Posterior-greedy | 0, 1, 2 | 3375 ms | 4375 ms |
| Best fixed list | 0, 1, 2 | 3375 ms | 4375 ms |

All consume four charges.

The entire difference comes from ordinary execution order.

Historical early-start uses critical-path priority.

The newer contingent heuristic uses a different mandatory ordering.

This must be reproduced and explained.

Do not force every deterministic or no-speculation scheduling policy to equal the exact optimum.

Such an invariant would be false.

---

## 22. Objective-weight mismatch

The previous abstract evaluation reportedly uses:

```text
250 ms per charged unit
```

while the production fixtures use:

```python
call_penalty=0.015
```

equivalent to 15 ms per charged unit when runtime durations are expressed in seconds.

The difference may be intentional time scaling.

Nevertheless, model-to-runtime comparisons require either:

- Matched objective units and weights.
- An explicitly justified scaling transformation.

Investigate and document the actual configuration.

Do not compare different optimization preferences as if they were identical.

---

## 23. Offline versus production decision mismatch

The abstract heuristic reportedly checks candidate feasibility before ranking.

The production executor can consider otherwise eligible candidates before the final atomic ledger rejects an unaffordable proposal.

This does not necessarily violate safety.

However, an infeasible high-scoring candidate may influence:

- Ranking.
- Deferral.
- Waiting.
- Choice of another candidate.

There may also be differences concerning:

- Candidate batching.
- Mandatory operation order.
- Resource occupancy.
- Reservations.
- Completion processing.
- Adoption.
- Decision epochs.

The final research needs one authoritative implementation of the selected decision policy.

Its behavior should be shared between the formal evaluation and the production executor through explicit state and feasibility adapters.

---

# PART VI — FINAL RESEARCH HYPOTHESES

## 24. Primary scientific hypothesis

The value of speculative scheduling under irreversible budgets is determined by interacting factors:

- Budget slack.
- Conditional obligations.
- Observation timing.
- Reusable operation structure.
- Renewable resource contention.
- Private dependency access.
- Information availability.
- Planning computation.

A useful research characterization should identify the conditions under which these factors materially affect scheduling decisions.

Do not merely calculate an overall average improvement.

Explain why particular workload structures benefit or fail to benefit.

---

## 25. Primary methodological hypothesis

The scenario-specific affordability structure may permit more efficient stochastic rollout planning.

In particular:

1. Infeasible dispatch batches may be eliminated during candidate construction.
2. Some feasible candidates may be eliminated using valid inexpensive objective bounds.
3. Trivial decisions may not require expensive rollout.
4. Difficult decisions may justify additional exact or Monte Carlo evaluation.
5. Parallel Monte Carlo may be useful only beyond a measurable computational crossover.

The candidate method is provisionally called:

**Budget-Structured Rollout.**

This is a working research label.

Do not present it as an established new algorithm until the methodological and literature comparisons support that claim.

---

## 26. Research questions

### RQ1 — Feasibility

What is the least-restrictive affordability-preserving admission condition for finite fixed conditional obligations under irreversible costs?

### RQ2 — Available scheduling value

How much operational value is attributable to:

- Parallel mandatory execution?
- Speculative execution?
- Admission permissiveness?
- Private dependencies?
- Information?
- Adaptive decisions?

### RQ3 — Strong planning policy

How effectively can shielded rollout recover available adaptive scheduling value compared with protected low-cost heuristics?

### RQ4 — Methodological efficiency

Can contingent-budget structure reduce candidate-generation and rollout computation while preserving decision quality?

### RQ5 — Practical usefulness

Do the resulting benefits survive:

- Planning overhead?
- Runtime admission overhead?
- Resource contention?
- Model error?
- Larger problem sizes?
- Actual execution semantics?

### RQ6 — Originality

Which precise findings or methodological improvements are distinct from the closest previous research?

---

# PART VII — PHASE 0: PRESERVE AND REPRODUCE

## 27. Freeze the starting repository

Before modifying anything, record:

```bash
pwd
git status --short
git branch --show-current
git rev-parse HEAD
```

Record:

- Current source identity.
- Uncommitted modifications.
- Existing experiment manifests.
- Historical baseline identities.
- Dependency versions.
- Python version.
- Hardware.
- CPU affinity.
- Available memory.
- GPU inventory if relevant.
- Current tool-service state.

Create a recoverable, checksummed source snapshot.

Do not discard user changes.

Do not reset the repository.

Do not overwrite historical outputs.

Do not commit or push without explicit permission.

Use source-content fingerprints where an uncommitted research working tree cannot be uniquely described by a Git commit.

---

## 28. Inspect existing deliverables

Important previous reports include:

```text
docs/ICAPS2027_RESEARCH_REPORT.md
docs/ICAPS2027_CONTINUATION_REPORT.md

docs/icaps2027/REPRODUCIBILITY.md
docs/icaps2027/CONTINUATION_REPRODUCIBILITY.md
docs/icaps2027/CONTINUATION_LITERATURE.md
docs/icaps2027/REAL_VISUAL_CONTINUATION.json
```

Important scripts reportedly include:

```text
scripts/parsec.py
scripts/verify_icaps_research.sh
scripts/run_icaps_continuation.sh
scripts/icaps_continuation_supplement.py
scripts/icaps_continuation_diagnostics.py
scripts/icaps_continuation_demo.sh
scripts/icaps_real_visual.py
scripts/package_icaps_continuation.py
```

Existing result directories include:

```text
outputs/parsec_vl/icaps2027/
outputs/parsec_vl/icaps2027/heldout-final/
outputs/parsec_vl/icaps2027-continuation/
```

Verify actual names and paths.

Read the complete latest research report, previous literature audit, reproduction documentation, raw manifests, and source.

The previous research reported 901 Python tests and 451 subtests passing.

The prior external audit independently ran 31 targeted tests and reproduced the 108-instance evaluation.

Do not assume that every earlier result remains reproducible after new edits.

---

## 29. Reproduce historical results

Execute existing supported smoke and verification commands, such as:

```bash
bash scripts/run_icaps_continuation.sh --smoke
```

Verify the frozen historical records.

Where practical, reproduce the complete historical 108-instance operational results before editing.

Specifically verify:

- Completion.
- Charged costs.
- Exact objective.
- Reference ordering.
- Policy decisions.
- Negative-14.
- Historical fixture behavior.

Timing variation is acceptable.

Unexplained deterministic differences must be investigated.

Create a starting-state report.

---

# PART VIII — PHASE 1: SEMANTIC CONFORMANCE AND EXPERIMENTAL VALIDITY

This phase is mandatory.

Do not begin developing a new rollout optimization until the primary comparison semantics are understood.

## 30. Build a complete semantic conformance matrix

Create:

```text
docs/icaps2027/final/SEMANTIC_CONFORMANCE.md
```

For every relevant formal model, research policy, and production executor, document:

| Dimension | Required investigation |
|---|---|
| Dependency access | Private completed vs adopted prerequisite |
| Observable outcomes | Which outcomes are visible and when |
| Timing information | Whether elapsed time reveals scenario information |
| Event order | Whether completion order reveals information |
| Candidate eligibility | Which operations may be considered |
| Mandatory ordering | How required operations are prioritized |
| Batch admission | Atomic dispatch batch vs sequential admission |
| Reservations | When pending work consumes allowance |
| Physical charges | When expenditure becomes irreversible |
| Cancellation | Which work can be cancelled and refunded |
| Resource occupancy | Queued vs running operations |
| Decision epochs | Completion, admission, adoption, or other events |
| Speculative adoption | When private results become authoritative |
| Artifact dependencies | Whether private outputs may be consumed |
| Objective | Time definition and charged-cost weight |
| Termination | Evidence-ready, host-return, or resource-drained |

For each dimension provide:

```text
MATCHED
UNMATCHED
NOT APPLICABLE
UNRESOLVED
```

Include:

- Source locations.
- Existing tests.
- New conformance tests where necessary.
- Scientific consequences.

Do not claim full production matching while material discrepancies remain.

Where exact matching is impossible, define a narrower explicitly matched evaluation class.

---

## 31. Use one decision-policy implementation

The final method should not have an independently coded abstract version and production version whose behavior can diverge.

Prefer a shared decision implementation consuming an immutable observable state.

Conceptual interface:

```python
decision = policy.select(
    observable_state,
    admissibility_interface,
    planning_configuration,
)
```

The same policy should be callable from:

- Controlled research simulator.
- Exact-policy evaluation framework where appropriate.
- Production contingent executor.

Use adapters for different environments.

The policy must not receive:

- Actual hidden world identity.
- Future sampled outcomes.
- Hidden future operation durations.
- Evaluation-only ground truth.

The simulator may know the realized world.

The policy may know only the declared model and currently permitted observations.

Maintain independent reference validation.

Sharing a policy implementation must not mean that the independent exhaustive enumerator becomes a duplicate call to the same search algorithm.

---

## 32. Correct pre-screening and atomic admission

Before ranking a prospective action, determine whether it is feasible under the observable budget snapshot.

Use the same underlying affordability semantics in research and production.

However, planning-time feasibility is not sufficient for final execution.

A concurrent actor may change the budget state while planning occurs.

Required lifecycle:

```text
Obtain observable snapshot
        ↓
Generate feasible candidates
        ↓
Perform planning outside the ledger lock
        ↓
Revalidate against current state
        ↓
Atomically reserve or reject
        ↓
Execute
```

Do not hold the shared ledger lock during expensive planning or tool execution.

Instrument:

- Snapshot generation.
- Dry-run feasibility checks.
- Final atomic admission.
- Stale proposal rejections.
- Replanning after rejection.

Test deterministic conflicting concurrent admissions.

---

## 33. Investigate the negative-14 case

Reproduce the case from raw historical records.

Determine:

- Exact graph.
- Resource capacities.
- Mandatory operations.
- Why operations 2 and 3 compete.
- Why critical-path ordering selects the better combination.
- Whether the current policy unnecessarily weakens mandatory scheduling.

Create isolated comparison arms:

```text
Historical mandatory ordering + historical speculation
Critical-path mandatory ordering + historical speculation
Historical mandatory ordering + rollout
Critical-path mandatory ordering + rollout
Exact reference
```

Use this case to distinguish ordinary scheduling quality from speculative planning quality.

Preserve the historical record.

Correct inaccurate report statements.

---

## 34. Correct objective consistency

Confirm the actual primary objective:

\[
J=\mathbb E[T]+\lambda\mathbb E[C].
\]

Define:

- Time unit.
- Charge unit.
- Whether \(C\) is total cost or a particular global budget coordinate.
- Whether planning delay is excluded or included.
- Whether the time endpoint is evidence-ready or host-return.

For abstract-to-runtime matching, use consistent objective preferences.

If fixture operation durations are scaled by a constant, scale the time-valued charge penalty consistently or explicitly justify another configuration.

Record the effective objective in every experiment manifest.

---

# PART IX — PHASE 2: VALIDATED MATCHED EXACT REFERENCES

## 35. Preserve the existing exact solver

The existing exact reference has substantial validation.

Do not rewrite it unnecessarily.

Extend its configuration and state semantics only where required.

Preserve historical results and backward compatibility.

---

## 36. Define dependency capability classes

### Class P — Private dependencies

A dependent authorized speculative operation may execute using a valid completed private prerequisite.

The resulting work remains isolated until appropriate adoption.

### Class A — Adopted dependencies

A dependent operation may execute only once its prerequisite has become authoritative under the modeled adoption contract.

The remaining assumptions must match when isolating this restriction.

Validate that the adopted-dependency action class is genuinely a restriction of the private-dependency class.

If other transitions differ, do not treat the difference as an isolated capability effect.

---

## 37. Define information structures carefully

### Timing-aware information

Policies may condition on the explicitly modeled timing observations, event order, and revealed outcomes.

### Outcome-restricted information

Policies may use only the specified observable history and cannot exploit hidden scenario distinctions through internal simulator state.

A full outcome-restricted reference may require grouping states by observational equivalence.

Do not implement a superficially restricted belief update while still allowing a policy to infer the hidden world through exact simulated time or completion state.

### Initial tractable matching strategy

Create a subset of instances with durations that are world-invariant for every operation identity and matched execution history.

This removes additional timing information associated with world-dependent durations.

Use this subset for clean initial dependency and policy comparisons.

For genuinely timing-informative instances:

- Define the observation channel explicitly.
- Implement a valid restricted-information reference if tractable.
- Otherwise retain the timing-aware reference as a separately labeled information bound.

Do not claim a full outcome-only exact optimum if its information restrictions cannot be enforced.

---

## 38. Define reference variants

Where valid and computationally practical, provide:

```text
Exact private / timing-aware
Exact private / outcome-restricted
Exact adopted / timing-aware
Exact adopted / outcome-restricted
Exact production-contract reference
Exact root-only
Best protected fixed priority list
Clairvoyant reference
```

The production-contract reference should match the supported formal abstraction of:

- Eligibility.
- Observation.
- Dependency access.
- Admission.
- Mandatory scheduling choices.
- Decision epochs.
- Relevant charge semantics.

It need not model operating-system jitter to be scientifically useful.

But explicitly state what remains idealized.

Do not claim exactness for actual wall-clock production behavior.

---

## 39. Validate the reference hierarchy

For genuinely nested classes and identical objectives, verify expected inequalities such as:

\[
V_{\mathrm{clair}}
\leq
V^*_{\mathrm{private}}
\leq
V^*_{\mathrm{adopted}}.
\]

Similarly, if the production-contract policy class is a subset of another reference class:

\[
V^*_{\mathrm{broader}}
\leq
V^*_{\mathrm{production}}.
\]

These inequalities require actual class inclusion.

Sequential admission, additional decision epochs, and different observation channels do not automatically create nested classes.

Document the relevant relationship.

Perform per-instance checks.

Any unexplained violation must block the affected scientific comparison.

Do not force numerical ordering by deleting difficult instances.

---

## 40. Independent reference validation

Extend the independent exhaustive enumerator.

Validate at least the previous 24 analytical cases and approximately 12–20 new discriminating cases.

Include:

- Private prerequisite changes the optimal schedule.
- Adopted-only execution is optimal.
- Timing observation changes the optimal decision.
- Timing observation is uninformative.
- Multiple progressively revealed observations.
- Equal observed histories with different hidden worlds.
- Different actor budgets.
- Reusable speculative prefixes.
- Legal waiting.
- Mandatory resource interference.
- Safe and unsafe dispatch batches.
- Pending-reservation behavior where modeled.

Use independently implemented transitions and legality checks where practical.

If the two solvers share a model component, clearly state which aspects of correctness their agreement verifies.

Record:

- Exact expected objective.
- State-space size.
- Number of evaluated actions.
- Solver time.
- Search limits.
- Validation outcome.

---

## 41. Reproduce the exploratory capability-gap result

Using the new validated reference configuration, rerun the previous 108 instances.

Recompute:

\[
J_{\mathrm{method}}-V^*_{\mathrm{private}}
=
(V^*_{\mathrm{adopted}}-V^*_{\mathrm{private}})
+
(J_{\mathrm{method}}-V^*_{\mathrm{adopted}}).
\]

Only interpret the two terms as isolated capability and policy gaps when the relevant assumptions match.

Report:

- Overall means.
- Per-instance values.
- Per-family values.
- Wins, ties, losses.
- Exact gap distribution.
- Which private dependency chains cause differences.

Verify whether the approximately 52.9 ms historical capability difference is concentrated in reusable-prefix cases.

Do not assume the historical 74.8% share will generalize.

The old collection is now development and regression evidence.

---

# PART X — PHASE 3: FORMAL AFFORDABILITY CHARACTERIZATION

## 42. Formal problem definition

Define an instance using:

- Operation set \(V\).
- Dependency relation \(E\).
- Finite supported world set \(\Omega\).
- Prior distribution over worlds.
- Mandatory operation set \(M_\omega\) for each world.
- Activation predicates.
- Observation model.
- Renewable resource capacities.
- Fixed nonnegative irreversible cost vectors.
- Global and actor-specific budget vector \(B\).
- Valid reuse semantics.
- Decision-event policy class.

A policy selects authorized dispatch decisions or legal waiting decisions.

It must be nonanticipative.

The primary optimization objective is expected completion time plus weighted charged cost, subject to robust declared feasibility.

---

## 43. Scenario-specific budget slack

In the simplified irreversible-charge model, define:

\[
\sigma_{\omega,j}
=
B_j-c_j(P\cup M_\omega),
\]

where:

- \(P\) contains irreversibly paid operations.
- \(M_\omega\) contains the fixed mandatory operations in world \(\omega\).
- \(j\) indexes budget coordinates.

Let \(A\) be a batch of previously unpaid operation identities.

The additional slack consumed in world \(\omega\) is:

\[
\Delta_{\omega,j}(A)
=
c_j(A\setminus M_\omega).
\]

The admission condition is:

\[
\Delta_{\omega,j}(A)
\leq
\sigma_{\omega,j}
\]

for every still-supported world and budget coordinate.

This is the mathematical structure that the proposed rollout method should investigate.

---

## 44. Prove the scoped necessary-and-sufficient characterization

Establish precisely whether the slack condition is necessary and sufficient for declared affordability under:

- Fixed mandatory operation sets.
- Additive nonnegative costs.
- Valid reuse by identity.
- Irreversible charges.
- Explicitly represented supported worlds.

Then distinguish affordability from operational completion.

A completion result additionally requires:

- Correct mandatory dependency closures.
- Resolvable guards.
- Successful required operations.
- Individually feasible renewable demands.
- Eventual resource availability.
- Scheduler progress.
- No deadlines invalidating the waiting continuation.
- No unmodeled costs or retries.

State these assumptions.

Do not claim guaranteed visual-answer correctness.

Position this result relative to established safe-state admission and supervisory-control principles.

---

## 45. Production reservation invariant

The production ledger includes pending reservations.

Its existing invariant reportedly has the form:

\[
C+c(M_\omega\setminus P)\leq B,
\]

where \(C\) includes charged or reserved expenditure, and \(P\) contains paid or pending declared identities.

Analyze:

- Pending reservations.
- Irreversible dispatch.
- Pending cancellation.
- Failed execution.
- Reuse.
- External calls.
- Concurrent admissions.
- Scenario support reduction.

A cancellable reservation may make a state recoverable even when a no-cancellation formulation rejects it.

Therefore, do not claim that the production invariant is the least-restrictive possible rule for every state with cancellable pending work.

Separate:

1. The exact irreversible-charge characterization.
2. The reservation-preserving production invariant.
3. Any stronger result involving cancellation, if independently established.

---

## 46. Optional complexity boundary

Investigate the following restricted theoretical extension only if it strengthens the paper without delaying essential experiments.

Allow each mandatory requirement \(i\) to be satisfied by one of two alternatives with costs:

\[
c(A_i)=(a_i,0),
\qquad
c(B_i)=(0,a_i).
\]

For integers summing to \(2K\), use budgets:

\[
B=(K,K).
\]

A feasible assignment corresponds to a PARTITION solution.

This suggests NP-hardness of alternative-fulfillment affordability under multiple independent nonrenewable budget coordinates.

Verify the reduction against the actual formal cost structure.

Document the relationship to known multi-mode project scheduling and nonrenewable-resource feasibility results.

Do not claim strong NP-hardness from a PARTITION reduction.

Do not build a general alternative-obligation solver during this phase.

The fixed-obligation model is the main research scope.

---

# PART XI — PHASE 4: IMPLEMENT SHIELDED ROLLOUT

## 47. Purpose

Shielded rollout is the principled strong online planning policy.

It should serve both as:

- A scientifically meaningful scheduling method.
- A strong reference against which cheaper or structurally improved methods are evaluated.

Ordinary rollout plus a feasibility filter is not automatically novel.

Its principal role is to establish a strong, matched planning comparison.

---

## 48. Define the safe action space

At observable state \(s\), define:

\[
A_{\mathrm{safe}}(s).
\]

Include actions that satisfy:

- Authorization.
- Dependency readiness.
- Conditional eligibility.
- Renewable resource constraints.
- Scenario-specific irreversible affordability.
- Relevant production reservation rules.

Include legal waiting.

Waiting must advance to a meaningful future event.

Prevent infinite zero-progress loops.

The base policy's action should be included whenever it is legal.

If only a subset of legal actions is considered, document the candidate restriction.

Do not describe candidate-restricted rollout as exhaustive rollout over the complete action space.

---

## 49. Define the base policy

Use one or more existing inexpensive feasible policies as base policies.

Candidates include:

- Protected critical-path scheduling.
- Scenario-selective.
- Posterior-greedy.
- One-observation deferral.
- Corrected mandatory ordering with existing speculation ranking.

Select the primary base policy using development data only.

Document the selection criteria before frozen evaluation.

The base policy must:

- Be nonanticipative.
- Preserve the required affordability invariant.
- Complete supported investigations under the declared completion assumptions.
- Handle legal waiting.
- Have a finite or otherwise proper continuation.

Do not choose an artificially weak base policy merely to make rollout look effective.

---

## 50. Exact finite-support rollout

For each legal candidate \(a\), evaluate:

\[
Q_{\pi_0}(s,a)
=
\mathbb E[
g(s,a,s')+J_{\pi_0}(s')
\mid s,a
].
\]

Here, \(\pi_0\) is the base policy.

The immediate candidate is applied once.

Future decisions follow the base policy.

The base policy must receive only the observations permitted at each future state.

Do not condition its decisions directly on the simulated world's hidden identity.

Use exact expectation over finite supported worlds where practical.

Distinguish:

- Exact expectation of a base-policy continuation.
- Exact optimal policy search.

They are not the same.

---

## 51. Sampled shielded rollout

Reuse PARSEC-VL's existing Monte Carlo implementation where practical.

Do not replace its parallel process infrastructure unnecessarily.

Support:

- Deterministic scenario sampling.
- Common random numbers across candidate evaluations.
- Sequential evaluation.
- Parallel evaluation.
- Warm pools.
- Cold pools.
- Configurable rollout counts.
- Adaptive sampling where already supported.
- Planning deadlines.
- Safe fallback decisions.

For every seed, sample an appropriate modeled scenario and evaluate the candidate using nonanticipative continuation.

Never use future evaluation outcomes to choose a current action.

Preserve deterministic seed identities across process counts where supported.

---

## 52. Inherited rollout properties

Under matched assumptions, exact rollout can be no worse operationally than its base policy if:

- The base action is included.
- Exact cost-to-go is evaluated.
- The relevant state and continuation model are correct.
- The policy is proper.
- The objective is matched.
- Additional deliberation delay is excluded.

Validate this property on small exact instances.

If using sampled Monte Carlo, do not claim deterministic policy improvement.

Sampling error can select an inferior decision.

If including computation overhead, ordinary rollout may become worse than its base policy.

Test this explicitly.

---

## 53. Production integration

The selected shielded rollout implementation must be callable through the actual production contingent executor.

Reuse:

- Existing scheduler.
- Existing budget ledger.
- Existing obligation contract.
- Existing resource pools.
- Existing capability execution.
- Existing artifact system.
- Existing event tracing.

Do not deliver only a disconnected research simulation.

If a particular candidate decision requires unsupported production semantics, keep it within a separately labeled abstract class.

The production policy must never claim execution capabilities it does not actually implement.

---

# PART XII — PHASE 5: INVESTIGATE THE CANDIDATE NOVEL METHODOLOGY

This is the principal algorithmic research opportunity.

Proceed only after strong conventional shielded rollout is implemented and validated.

## 54. Candidate innovation: budget-structured rollout

The research hypothesis is that scenario-specific budget constraints can make rollout planning more computationally efficient.

The complete proposed methodology has three possible components:

### Component A — Structured feasible-candidate generation

Avoid constructing or evaluating dispatch combinations that already violate a contingent affordability constraint.

### Component B — Valid objective-based elimination

Avoid expensive continuation evaluation for candidates that provably cannot improve a known feasible incumbent.

### Component C — Selective decision effort

Avoid expensive rollout on easy states and concentrate computation on consequential ambiguous decisions.

These components are candidates, not predetermined successful contributions.

Evaluate them separately.

Retain only those supported by evidence.

---

## 55. Establish the conventional rollout baseline first

Implement an appropriate strong baseline using:

```text
Construct legal candidate batches
        ↓
Filter by contingent affordability
        ↓
Evaluate all retained candidates
        ↓
Select the best candidate
```

Call this the conventional enumerate-and-filter shielded rollout baseline.

Ensure its generator already respects obvious dependency and renewable-resource constraints.

Do not deliberately implement an inefficient baseline.

Compare any new pruning method against:

- Conventional feasible filtering.
- Existing incremental candidate generation if available.
- Relevant published-method adaptations.

A speedup over an unnecessarily bad implementation is insufficient.

---

## 56. Structured budget-feasible candidate construction

For prospective candidates \(i\), let:

\[
x_i\in\{0,1\}
\]

indicate whether candidate \(i\) is included.

For each compatible world and budget coordinate, require:

\[
\sum_{i\notin M_\omega}
c_j(i)x_i
\leq
\sigma_{\omega,j}.
\]

Under nonnegative fixed costs and a fixed observable state, a partial batch that exceeds any affordability constraint cannot become feasible by adding further previously unpaid operations.

This permits pruning of infeasible supersets.

Investigate an incremental representation using:

- Per-world residual slack.
- Cost contribution vectors.
- Candidate membership in mandatory sets.
- Resource capacity consumption.
- Canonical operation identities.
- Incremental feasibility checks.

Avoid repeatedly recomputing the entire obligation union if the same quantity can be updated safely.

A possible recursive generator:

```text
Start with empty batch
        ↓
Consider next eligible operation
        ↓
Update resource and slack consumption
        ↓
If a constraint fails:
    Prune this partial combination
Else:
    Continue construction
```

This is a proposed specialization of established constraint pruning.

Its novelty and usefulness must be measured.

---

## 57. Required correctness tests for structured generation

For small states, compare the entire feasible candidate set against exhaustive enumeration.

Require exact set equality when the optimized generator is claimed to be lossless.

Test:

- Zero-cost operations.
- Nonunit costs.
- Multiple budget coordinates.
- Reusable identities.
- Operations mandatory in every world.
- Operations mandatory in only some worlds.
- Binding world constraints.
- Loose budgets.
- Multiple resource pools.
- Duplicate candidate identities.
- Empty batches.
- Legal waiting.
- Simultaneous candidate costs.

If the optimized generator omits a legal candidate, investigate it.

Do not call an approximate search lossless.

The pruning argument applies to fixed-state batch construction.

It does not imply an action that is infeasible now will remain infeasible after future observations or cancellation.

---

## 58. Measure actual candidate-pruning opportunity

Record:

- Number of eligible operations.
- Theoretical candidate combinations.
- Constructed candidates.
- Partial states visited.
- Resource-infeasible branches.
- Budget-infeasible branches.
- Completed feasible batches.
- Duplicate candidates removed.
- Number of rollout evaluations.
- Candidate-generation time.
- Total planning time.
- Memory usage.

Vary:

- Budget tightness.
- Actor count.
- Number of supported worlds.
- Ready-set width.
- Resource capacity.
- Cost heterogeneity.
- Reusable-prefix structure.

Pay particular attention to loose-budget cases.

When little budget pruning is possible, the incremental mechanism may introduce overhead.

That negative result is important.

---

## 59. Candidate objective bounds

Investigate whether a cheap optimistic lower bound \(L(s,a)\) can eliminate an otherwise feasible candidate.

Let \(U(s)\) be the objective of a known feasible incumbent under the same continuation model.

If:

\[
L(s,a)\geq U(s),
\]

candidate \(a\) cannot strictly improve upon the incumbent, provided the bound is valid.

If preserving deterministic tie-breaking matters, handle equality appropriately.

Possible lower-bound components include:

- Unavoidable remaining charges.
- Remaining mandatory dependency-chain lengths.
- Residual running-operation durations.
- Necessary completion time.
- Valid renewable-resource workload bounds.

Do not assume a critical-path estimate is automatically a valid bound when conditional work, adoption, overlapping resource use, or running operations change its interpretation.

Derive and test the bound carefully.

---

## 60. Distinguish bound targets

A lower bound may concern:

- Optimal continuation.
- Base-policy continuation.
- A restricted candidate policy.

State which quantity is bounded.

If a valid lower bound on optimal continuation exceeds a known base-policy incumbent, it can also exclude improvement by the corresponding rollout continuation.

If a heuristic estimate is not a proven bound, label it as a heuristic.

Do not use a heuristic estimate to claim lossless pruning.

---

## 61. Investigate partial-world evaluation

For exact finite-support rollout, candidate evaluation consists of a weighted sum over compatible worlds.

If objective contributions are nonnegative and valid lower bounds exist for unevaluated worlds, partial evaluation can potentially terminate a losing candidate early.

For example:

\[
L_{\mathrm{partial}}
=
\sum_{\omega\in S_{\mathrm{evaluated}}}
p_\omega J_\omega
+
\sum_{\omega\notin S_{\mathrm{evaluated}}}
p_\omega \ell_\omega.
\]

If this valid lower bound already exceeds the incumbent, the remaining evaluation may be unnecessary.

Investigate:

- World ordering.
- Candidate ordering.
- Incumbent quality.
- Bound-computation overhead.
- Early termination effectiveness.

Important:

The world-conditioned evaluation still uses a nonanticipative base policy.

Do not allow future decisions to know the world simply because its continuation is being evaluated separately.

Do not claim this exact pruning property for ordinary sampled Monte Carlo unless an appropriate statistical guarantee is developed.

---

## 62. Selective planning effort

Investigate whether expensive rollout should be skipped in easy decisions.

Possible conditions include:

- A unique admissible action.
- No positive speculative opportunity.
- A valid bound establishes no improvement over the base decision.
- Only a trivial deterministic operation remains.
- Candidate-generation or evaluation overhead is predicted to exceed recoverable value.

Distinguish two kinds of gating.

### Certified gate

A proven bound or structural condition establishes that further evaluation cannot improve the defined operational objective.

### Heuristic gate

The planner estimates that additional deliberation is unlikely to be worthwhile.

These are scientifically different.

Do not claim a heuristic gate is exact or universally safe for decision quality.

The budget shield must remain valid under either gate.

---

## 63. Deliberation-aware decision evaluation

The relevant objective for practical performance is:

\[
J_{\mathrm{total}}
=
\mathbb E[T_{\mathrm{actual\ completion}}]
+
\lambda\mathbb E[C].
\]

Planning may:

- Block dispatch.
- Overlap ongoing mandatory work.
- Overlap speculative execution.
- Produce a stale decision.
- Cause the system to miss a useful execution opportunity.

Do not calculate total runtime merely by adding all planner busy time to modeled completion.

Record actual blocking time.

When evaluating decision effort:

- Measure cold and warm process pools.
- Separate pool startup from useful computation.
- Measure deadline overruns.
- Account for detached work.
- Account for candidate-generation overhead.
- Preserve safe fallback behavior when a planning deadline expires.

The original PARSEC-VL Monte Carlo infrastructure already contains related mechanisms.

Reuse and compare against them.

---

## 64. Sequential versus parallel evaluation

Candidate pruning may reduce the amount of work enough that multiprocessing becomes unnecessary.

Conversely, large remaining candidate sets may benefit from parallel rollout.

Evaluate:

```text
Conventional exact expectation
Structured exact expectation
Sequential Monte Carlo
Parallel Monte Carlo
Structured sequential rollout
Structured parallel rollout
Existing adaptive Monte Carlo
Proposed selective decision-effort policy
```

Where exact expectation is cheap, it should not be replaced by sampled Monte Carlo merely to preserve the project's original terminology.

Monte Carlo remains useful where uncertainty support or continuation evaluation becomes expensive.

Measure the actual crossover.

---

# PART XIII — PHASE 6: EVIDENCE-DRIVEN TRIAL AND ERROR

## 65. Mandatory research development protocol

Conduct bounded development iterations.

Maintain:

```text
docs/icaps2027/final/DEVELOPMENT_LOG.md
```

For every substantive attempt record:

```text
Attempt ID
Hypothesis
Identified limitation
Proposed mechanism
Source fingerprint
Development manifest
Comparison baseline
Correctness result
Operational objective
Planning computation
Total execution performance
Failure cases
Relevant previous work
Decision: retain / modify / reject
```

Record negative results as carefully as positive results.

---

## 66. Development iteration 1 — Strong conventional rollout

Question:

> Does shielded rollout improve the operational decisions of the best existing protected heuristic?

Evaluate on:

- Historical 168 continuation development and held-out instances.
- Relevant historical mixed workloads.
- Fresh development instances.

If rollout cannot improve the existing heuristic, determine why.

Possible causes:

- The existing policy is already near-optimal.
- The rollout base policy is too weak.
- Candidate coverage is inadequate.
- The problem instance has little adaptive value.
- The observation structure is insufficient.
- The rollout horizon or continuation semantics are incorrect.

Do not immediately introduce a pruning method before understanding whether useful rollout work exists.

---

## 67. Development iteration 2 — Structured candidate generation

Question:

> Does scenario-specific budget structure substantially reduce the computation needed to produce the same feasible action set?

Compare conventional candidate generation with incremental budget-structured generation.

Primary criteria:

- Identical feasible sets.
- Correctness under all budget coordinates.
- Reduced generation time or memory.
- Improved total planning cost where the candidate problem is sufficiently large.

If the feasible set is usually tiny, do not exaggerate pruning effectiveness.

---

## 68. Development iteration 3 — Valid bounds or partial evaluation

Question:

> Can useful safe candidates be rejected without computing their complete rollout objective?

Test inexpensive lower bounds.

Record:

- Fraction of candidates pruned.
- Cost of calculating bounds.
- Whether the selected action changes.
- Total decision time.
- Exact operational regret.
- Negative cases where bounds are ineffective.

Reject a bound if its evaluation cost routinely exceeds its benefit.

Reject a claimed certified bound if a counterexample invalidates it.

---

## 69. Development iteration 4 — Selective planning effort

Question:

> Can PARSEC-VL preserve most useful rollout decisions while avoiding expensive deliberation on easy states?

Compare:

- Cheap policy only.
- Full shielded rollout.
- Existing adaptive Monte Carlo.
- Structured rollout.
- Selective structured rollout.

Use multiple planner seeds.

Examine:

- Candidate decision difficulty.
- Available operational improvement.
- Sampling regret.
- Blocking time.
- Total objective.

Do not select a gate threshold using frozen held-out results.

---

## 70. Alternative refinement if the main algorithmic hypothesis fails

If structured candidate generation and bounds provide insufficient value, investigate at most one or two targeted alternatives based on actual diagnosed failures.

Possible alternatives:

### A. Mandatory-resource displacement

A speculative operation may delay future necessary work.

Investigate a cheap approximation of downstream mandatory interference using existing critical-path or resource calculations.

Compare it against shielded rollout.

### B. Contingent budget opportunity cost

A safe speculative operation can still consume slack useful for future optional work.

Investigate whether scenario-specific residual slack supports a meaningful improvement in candidate ordering.

Do not assume a local slack score is a valid dominance rule.

### C. Improved candidate-policy coverage

If exact traces show that useful waiting or multi-operation dispatch choices are missing, add only the required candidate structure.

### D. Robust decision effort under model error

If model error dominates rollout benefits, investigate whether expensive evaluation should be reduced or made more conservative.

Do not introduce a completely new learned prediction model.

Retain the original methodology.

---

## 71. Stop conditions for trial and error

Do not continue indefinitely.

Before the final held-out evaluation, choose one coherent method.

Stop adding algorithmic components when:

- The identified limitation has been adequately addressed.
- Additional components do not produce meaningful development benefits.
- New components weaken theoretical clarity.
- Complexity becomes disproportionate to scientific value.
- Remaining time is required for independent evaluation and reporting.

If the proposed improvements fail, preserve shielded rollout and the characterization study.

Do not make artificial changes to force novelty.

---

# PART XIV — PHASE 7: PRIVATE DEPENDENCY CAPABILITY

## 72. Investigate historical reuse first

Inspect the existing E5 private speculative branch implementation.

Produce a source-level report explaining:

- Branch context creation.
- Dependency readiness.
- Private artifact storage.
- Tool input construction.
- Adoption.
- Pruning.
- Failure propagation.
- Cancellation.
- Budget accounting.

Determine whether the host-declared conditional executor can reuse these mechanisms.

---

## 73. Conditional production extension

Implement private-dependent execution in the new conditional executor only if:

- The existing branch-local mechanisms are genuinely reusable.
- The extension can be kept small.
- The new obligation contract remains valid.
- Artifact ownership and isolation are preserved.
- The implementation does not delay essential research validity work.

Use an opt-in capability flag.

Do not silently change adopted-only behavior.

Required correctness properties:

- Only authorized dependent work executes.
- Private artifacts remain isolated.
- Actor ownership is respected.
- Actual argument and image provenance is preserved.
- Invalid speculative outputs do not become authoritative.
- Descendants of invalid work are handled correctly.
- Already-dispatched work remains charged.
- Pending reservations are released only according to existing semantics.
- Adoption occurs only when valid.
- Valid adopted work is not invoked again.

If the extension is too complex, do not force it.

Retain private-dependency exact models as analytical capability references.

The paper can still characterize the value of that capability.

---

# PART XV — PHASE 8: LITERATURE AND NOVELTY INVESTIGATION

## 74. Mandatory closest-paper review

The final contribution cannot be evaluated solely against PARSEC-VL's earlier implementations.

Read the actual closest prior research.

Start with:

### Yu, Wang and Chen (2025)

*Efficient Rollout Algorithms for Resource-Constrained Project Scheduling with a Flexible Project Structure and Uncertain Activity Durations.*

```text
https://www.mdpi.com/2227-7390/13/9/1395
```

Important topics:

- Flexible project structures.
- Optional activity decisions.
- Exact stochastic dynamic programming.
- One-step rollout.
- Post-rollout.
- Common random numbers.
- Computational efficiency.

A previous review identified substantial overlap with the proposed efficient rollout direction.

Do not claim efficient rollout or flexible stochastic graph scheduling as an independent invention.

### Li and Womer (2015)

Closed-loop approximate dynamic programming and rollout for stochastic resource-constrained project scheduling.

Verify the complete bibliographic record and read the full method where accessible.

### Speculative Actions

ICLR 2026 published version:

```text
https://openreview.net/pdf?id=P0GOk5wslg
```

Examine:

- Confidence-aware speculation.
- The actual published Theorem 3.
- Continuation values.
- Cost tradeoffs.
- Multi-step speculative decisions.

Do not rely solely on the earlier arXiv version.

### TomasuLLM

```text
https://arxiv.org/html/2609.38201
```

Examine:

- Private dependent speculation.
- Speculative overlays.
- Chained candidates.
- Operand readiness.
- Ordered commit.
- Irreversible-effect barriers.

### INTENT

```text
https://arxiv.org/html/2602.11541v1
```

Examine:

- Hard tool-use budgets.
- Projected future expenditure.
- Ideal trajectories.
- Risk-adjusted admission.
- Learned transition modeling.

INTENT is important because it already considers future tool costs.

Do not claim PARSEC-VL is the first future-cost-aware tool-budget system.

---

## 75. Additional literature

Investigate relevant work on:

- Conditional task graph scheduling.
- Lombardi and Milano's conditional scheduling research.
- Stochastic project scheduling.
- Flexible and alternative project structures.
- GERT and probabilistic project networks.
- Nonrenewable resource scheduling.
- Multi-mode project scheduling.
- Safe-state admission.
- Banker's algorithm.
- Supervisory control.
- Constrained rollout.
- Branch-and-bound rollout.
- Information-relaxation methods.
- Value-of-information scheduling.
- Concurrent planning and execution.
- Metareasoning.
- LLMCompiler.
- Agent JIT Compilation.
- Dynamic Speculative Agent Planning.
- PASTE and B-PASTE.
- Sherlock.
- Other closely related recent agent speculation work.

Prioritize papers based on actual overlap with the final claim.

Do not spend disproportionate effort reviewing unrelated agent frameworks.

---

## 76. Full-paper comparison standard

For the closest works, examine:

- Formal definitions.
- Assumptions.
- Algorithm descriptions.
- Theorems.
- Relevant appendices.
- Experimental methods.
- Limitations.

Use source-level paper references.

Record exact section, page, theorem, or algorithm identifiers.

If a paper is inaccessible, explicitly mark:

```text
FULL TEXT UNAVAILABLE
```

Do not infer that a method lacks a capability because its abstract does not mention it.

Distinguish:

```text
FULL TEXT REVIEWED
PARTIAL TEXT REVIEWED
UNRESOLVED
```

---

## 77. Required novelty matrix

Create:

```text
docs/icaps2027/final/NOVELTY_MATRIX.md
```

For each closest method compare:

| Dimension | Required analysis |
|---|---|
| Conditional obligations | Fixed, optional, externally revealed, or planner-selected |
| Observation model | What becomes known and when |
| Adaptivity | Whether decisions change after observations |
| Renewable resources | Capacity and contention |
| Nonrenewable resources | Irreversible costs and hard budgets |
| Multiple budgets | Global and per-actor coordinates |
| Speculation | Execution before activation |
| Reuse | Reusable paid work across possible worlds |
| Admission | Protection of future mandatory obligations |
| Private dependencies | Ability to consume unadopted results |
| Planning effort | Whether deliberation cost is incorporated |
| Candidate generation | Enumeration, pruning, bounds, or restricted search |
| Theoretical guarantee | Exact scope |
| Empirical performance | What was actually demonstrated |
| PARSEC-VL difference | Specific improvement or unresolved overlap |

The final novelty statement must emerge from this comparison.

---

## 78. Literature-faithful external baseline

Implement the closest relevant published-method adaptation that can be meaningfully compared within the common research contract.

For example:

- A conventional one-step rollout or relevant post-rollout adaptation from stochastic project scheduling.
- An INTENT-inspired projected future-cost admission mechanism.
- A published speculation-selection rule adapted to the same declared candidate model.

Do not claim that an adaptation reproduces the complete published system.

For each implemented adaptation document:

```text
Original method
Original assumptions
Adapted component
Shared evaluation contract
Differences from the original
Parameter settings
Validation cases
Remaining limitations
```

At least one strong matched planning baseline beyond our existing local heuristics is essential.

A broad statement that our system differs from previous research is not enough.

---

# PART XVI — PHASE 9: EXPERIMENTAL DESIGN

## 79. New benchmark principle

The historical 80- and 108-instance collections have already been inspected extensively.

They are no longer untouched final evaluation populations for a new method.

Preserve them for:

- Regression.
- Historical reproduction.
- Development diagnostics.
- Methodological comparisons.

Create a new frozen benchmark version.

Use a designed factorial or fractional-factorial experimental space.

The objective is to determine how interpretable instance characteristics affect the value of scheduling mechanisms.

---

## 80. Required experimental factors

Investigate the following factors.

### Budget tightness

For example, the maximum mandatory cost relative to available capacity, measured separately for relevant budget coordinates.

Suggested levels:

```text
0.70
0.90
1.00
```

Record actual achieved slack.

Discrete operation costs may prevent exact nominal levels.

### Information timing

First informative observation time relative to typical speculative duration.

Suggested levels:

```text
0.5
1.0
2.0
```

### Reuse overlap

The overlap of operation identities across possible mandatory sets.

Suggested levels:

```text
low
medium
high
```

Define the exact overlap statistic.

### Renewable-resource contention

Include low and high contention.

Measure actual ready demand, capacity, and relevant resource occupancy.

### Number of supported worlds

Initially:

```text
2
3
4
```

Extend further only if practical.

### Graph size and width

Small exact instances:

```text
4
6
8
10 operations where tractable
```

Larger rollout workloads:

```text
12
20
30 operations
```

Also record ready-set width because candidate complexity depends more directly on available concurrent choices than graph size alone.

### Observation structure

Include:

- Independent observations.
- Correlated observations.
- Informative early outcomes.
- Uninformative outcomes.
- World-invariant durations.
- Timing-informative durations where the information model is valid.

### Actor budgets

Include:

- One actor.
- Two actors.
- Additional actors where meaningful and supported.

### Cost structure

Include:

- Unit charges.
- Nonunit synthetic charges.
- Binding global budget.
- Binding actor budget.

Do not silently extend actual physical tool-call charging semantics.

---

## 81. Design a tractable study

A previous reviewer proposed 162 full-factorial cells and approximately 810 small instances.

That is an optional upper target, not a mandatory initial requirement.

Use a balanced fractional-factorial design if necessary.

Suggested initial targets:

| Collection | Target |
|---|---:|
| Analytical validation | Previous 24 + 12–20 new |
| Historical regression | Previous 168 continuation cases |
| New development | 48–72 |
| New frozen exact evaluation | 180–300 |
| Larger rollout evaluation | 48–72 |
| Production runtime plans | 12–18 distinct supported structures |

Adjust the final counts before freezing based on:

- Measured solver runtime.
- Available CPU allocation.
- Memory limits.
- Scientific coverage.
- Actual factor combinations.
- Submission constraints.

A smaller properly controlled experiment is preferable to an incomplete large factorial sweep.

Do not use instance counts as a substitute for statistical justification.

---

## 82. Prevent invalid factorial combinations

Some factor levels may be structurally dependent.

For example:

- Reuse overlap depends on graph construction.
- Budget tightness depends on discrete costs.
- Number of worlds depends on observation structure.
- Contention depends on graph width and resource capacities.

Record nominal and achieved factor levels.

If a combination is impossible, document why.

Do not silently generate a different distribution.

Avoid selecting instances based on whether the proposed method wins.

Report the complete generated population and all predefined exclusions.

---

## 83. Freeze evaluation before running final comparisons

Create a preregistration document containing:

```text
Research questions
Primary hypotheses
Generator version
Factor definitions
Allowed factor combinations
Development seeds
Held-out seeds
Graph-template identities
Selected method
Baseline definitions
Objective weights
Evaluation seeds
Stopping criteria
Solver limits
Statistical procedures
Exclusion rules
Failure handling
```

Hash the manifest.

Freeze method configurations and source identities.

Do not tune on held-out results.

If a correctness issue invalidates the final evaluation:

- Preserve the original run.
- Document the issue.
- Correct the implementation.
- Determine whether a new frozen evaluation is necessary.

Do not silently overwrite results.

---

# PART XVII — PHASE 10: REQUIRED BASELINES

## 84. Admission-policy baselines

Use appropriately matched variants of:

```text
Hard-cap only
Ready-only protection
Legacy-inspired admission
Summed-obligation reservation
Projected future-cost admission
Scenario-wise slack admission
```

Hold mandatory scheduling and speculative ranking constant when isolating admission effects.

Measure:

- Unsafe admissions.
- Completion.
- Robust feasibility.
- Feasible speculative opportunities rejected.
- Useful speculation.
- Wasted charges.
- Objective.

Do not attribute an objective difference entirely to admission if ranking also changes.

---

## 85. Scheduling baselines

Include relevant strong comparisons:

```text
Serial
Parallel FIFO
Critical-path early-start
No speculation
Fixed-width speculation
Protected fixed priority
Static-prior
Scenario-selective
Posterior-greedy
One-observation deferral
Protected literature-derived policy
Conventional shielded rollout
Budget-structured rollout
Selected final method
```

Use appropriate subsets for each research question.

Do not create unnecessarily large tables containing irrelevant weak baselines.

Always retain the strongest appropriate comparison.

---

## 86. Exact and restricted references

Include:

```text
Best fixed priority reference
Exact root-only reference
Exact adaptive reference
Adopted-dependency reference
Private-dependency reference
Clairvoyant reference
```

Where appropriate, include matched information variants.

Report the computational cost of computing instance-specific oracle references.

Do not compare the online computation of a heuristic against an offline oracle as though both are deployable policies.

---

## 87. Historical production E5 distinction

Use actual historical E5 only where its plan semantics genuinely match the test.

For the new finite conditional contract, use appropriately labeled baselines such as:

```text
Legacy-inspired admission on the common conditional contract
```

Do not label this actual historical E5.

Preserve three evaluation categories:

1. Actual historical production-compatible comparisons.
2. Common extended conditional-runtime comparisons.
3. Abstract exact-reference comparisons.

Do not combine them into one unsupported general performance claim.

---

# PART XVIII — PHASE 11: REQUIRED RESEARCH EXPERIMENTS

## 88. Experiment R1 — Semantic validity and reference matching

Purpose:

Establish valid comparison classes.

Required outputs:

- Semantic conformance matrix.
- Policy-capability matrix.
- Independent exact validation.
- Historical diagnostic reproduction.
- Per-instance reference ordering checks.
- Corrected objective mapping.
- Negative-14 explanation.

This experiment is a prerequisite for the final confirmatory evaluation.

---

## 89. Experiment R2 — Affordability and admission permissiveness

Compare the admission variants under identical scheduling.

Vary:

- Budget tightness.
- Actor budgets.
- Mandatory-set overlap.
- Nonunit charges.
- Number of supported worlds.

Measure:

- Robust affordability.
- Completion.
- Scenario-weighted completion.
- Unsafe admissions.
- Rejected feasible actions.
- Unused budget.
- Charged waste.
- Operational objective on appropriate matched populations.

Separate guaranteed properties from empirical findings.

---

## 90. Experiment R3 — Value of parallelism and speculation

The previous reviewer incorrectly attributed the full serial-to-early-start difference to speculation.

The historical early-start policy is reportedly a no-speculation critical-path scheduler.

Correct this attribution.

Measure separately:

```text
Serial mandatory execution
Parallel mandatory execution
Parallel execution with speculation
```

Hold other mechanisms constant where possible.

This experiment identifies the marginal benefit of speculative work beyond ordinary dependency-aware parallelism.

---

## 91. Experiment R4 — Value of adaptivity, information, and capability

Measure:

\[
G_{\mathrm{adapt}}
=
V^*_{\mathrm{restricted}}
-
V^*_{\mathrm{adaptive}}.
\]

Measure:

\[
G_{\mathrm{capability}}
=
V^*_{\mathrm{adopted}}
-
V^*_{\mathrm{private}}.
\]

Measure the additional value of explicitly permitted timing information where a valid matched reference exists.

Also report the clairvoyant information advantage.

These are distinct quantities.

Do not assume every comparison forms an additive ladder.

Only use telescoping decompositions when policy classes, transitions, and objectives are appropriately matched.

Report effects across:

- Budget tightness.
- Reuse overlap.
- Contention.
- Observation timing.
- Graph size.

Identify conditions under which each mechanism provides substantial value.

---

## 92. Experiment R5 — Shielded rollout effectiveness

Compare conventional shielded rollout against:

- Its own base policy.
- Strong protected heuristics.
- Best fixed reference.
- Exact adaptive reference.
- Literature-derived adaptation.

Measure:

- Operational objective.
- Completion.
- Charged cost.
- Speculative waste.
- Exact gap.
- Fraction of positive available gap recovered.
- Planning time.
- Blocking time.
- Total runtime where available.

Investigate why rollout helps or fails.

Do not conclude that rollout is useful merely because exact policy improvement holds under ideal assumptions.

---

## 93. Experiment R6 — Structured candidate generation

Compare conventional and structured generation using the same legal action set.

For lossless variants verify:

- Identical candidate sets.
- Identical exact candidate objectives.
- Identical selected decisions, subject to documented tie-breaking.

Measure:

- Candidate construction.
- Pruned partial combinations.
- Generation time.
- Memory.
- Evaluation time.
- Overall decision time.

The main scientific question is whether contingent-budget structure provides meaningful computational savings over a strong conventional generator.

---

## 94. Experiment R7 — Objective pruning and selective evaluation

Compare:

```text
Full candidate evaluation
Feasibility-pruned evaluation
Feasibility + valid objective pruning
Partial-world early termination
Selective decision-effort policy
```

Report which mechanisms are actually retained.

For certified pruning, require preservation of the specified decision objective and optimum over the candidate set.

For approximate gating, report:

- Decision disagreement.
- Operational regret.
- Computation savings.
- Negative cases.
- Overall objective including actual blocking.

Do not describe approximate decision-effort savings as exact optimization.

---

## 95. Experiment R8 — Planning computation and Monte Carlo crossover

Vary:

- Candidate count.
- Supported world count.
- Rollout count.
- Process count.
- Pool warmness.
- Planning deadline.
- Instance size.
- Resource contention.

Include:

```text
16
64
256
1024 rollouts
```

and larger counts only where meaningful.

Use multiple seeds.

The exact grid should be selected on development data.

Measure:

- Selection accuracy.
- Operational regret.
- Rollout computation.
- Pool startup.
- Planning deadline overrun.
- Blocking time.
- Total runtime.
- Peak outstanding work.

Do not repeat historical CPU strong-scaling experiments as the principal contribution.

The relevant question is whether parallel evaluation improves the actual decision procedure.

---

## 96. Experiment R9 — Larger mixed workloads

Reevaluate the previous 36 mixed instances.

Generate additional larger mixed graphs containing:

- Several mandatory chains.
- Multiple uncertain observations.
- Speculative prefixes.
- Resource competition.
- Different ready-set widths.
- Shared actor budgets.

Compare the final method against strong protected alternatives.

Where exact references reach limits:

- Report timeout or limit status.
- Provide valid bounds where available.
- Report best-known policy comparisons.
- Do not claim exact optimality gaps.

This experiment is essential because the previous heuristic performed poorly on larger mixed workloads.

---

## 97. Experiment R10 — Objective-weight sensitivity

Evaluate several charge penalties, such as:

```text
0
50
125
250
500
1000 ms per charged unit
```

Select the final grid before held-out evaluation.

For each weight:

- Rerun the policy.
- Reoptimize relevant exact references.
- Recompute the best fixed reference where required.
- Report execution time and cost separately.

Merely reweighting old trajectories is a useful diagnostic, but not a complete optimization comparison.

Produce latency–cost Pareto plots.

Retain the historical 250 ms weight as a primary historical comparison unless a different preregistered choice is scientifically justified.

---

## 98. Experiment R11 — Robustness to model error

Use a fixed evaluation distribution while altering the planner's estimated probabilities and durations.

Include:

```text
Correct model
Mild prior perturbation
Reversed prior
Flattened prior
Incorrect correlation assumptions
Halved duration estimates
Doubled duration estimates
```

Preserve actual supported possible worlds for robust admission.

A world assigned a low or zero estimated probability must not silently disappear from the feasibility guarantee if it remains possible.

If a ranking model assigns zero mass to all worlds compatible with an observed history, define and test a fallback behavior.

Evaluate separately:

### Probability misspecification

The possible-world support is correct but estimated weights are wrong.

### Support misspecification

A genuinely possible world is absent from the declared model.

The latter demonstrates the boundary of the safety guarantee.

Do not conflate the two.

---

# PART XIX — PHASE 12: CORRECT NEGATIVE CONTROLS

## 99. Do not encode false scheduling invariants

The previous external review proposed several overly strong negative-control requirements.

Correct them.

| Control | Correct requirement |
|---|---|
| All work mandatory | No unauthorized or unnecessary speculative work |
| Loose budgets | No rejection caused by budget constraints when all relevant work fits |
| Uninformative observations | Do not attribute improvements solely to information gain |
| Deterministic world | No hidden-information use; ordinary scheduling gaps remain possible |
| No private dependency chains | Matched capability references tie when all other semantics match |
| No informative timing | Matched information references tie when no additional information is available |

Do not require every deterministic or no-speculation policy to be globally optimal.

Ordinary resource-constrained scheduling can still be difficult.

Waiting can be useful even when observations are uninformative, because future mandatory operations may need a resource.

---

## 100. Additional required negative controls

Include:

- Single-fallback cases where historical E5 is already optimal.
- No meaningful speculative opportunity.
- Generous budgets.
- Capacity-one resource bottlenecks.
- Rarely useful speculative alternatives.
- Long mandatory critical paths.
- Short operations where planning dominates.
- Incorrect priors.
- No reusable prefixes.
- All eligible candidates safe.
- Only one feasible dispatch.
- Bounds that cannot prune anything.

These controls should reveal:

- When the proposed method has no advantage.
- When it adds overhead.
- When ordinary scheduling dominates.
- When the simpler baseline should be preferred.

A robust research method must have characterized limitations.

---

# PART XX — PHASE 13: PRODUCTION RUNTIME VALIDATION

## 101. Actual runtime requirement

The final selected policy must execute through the real PARSEC-VL conditional executor wherever the supported contract permits.

Do not treat pure simulator execution as proof of production improvement.

Run actual scheduler fixtures using controlled local tool transports.

For each trace record:

- Observable state.
- Candidate set.
- Admission decision.
- Scenario support.
- Current slack.
- Selected planning backend.
- Candidate pruning statistics.
- Planning start and finish.
- Blocking time.
- Budget reservation.
- Irreversible charge.
- Physical dispatch.
- Tool completion.
- Adoption.
- Evidence readiness.
- Host-return time.
- Resource drain.

The trace must demonstrate that the selected method was actually activated.

---

## 102. Production fidelity

Select approximately 12–18 distinct supported plan structures initially.

Use matched policies and repeated execution.

Increase the sample if practical and scientifically necessary.

Compare:

- Abstract policy decisions.
- Production policy decisions.
- Expected charged costs.
- Actual charged costs.
- Completion.
- Artifact provenance.
- Timing.

Completion and charges should agree when the environment, policy, observed history, and supported execution semantics are genuinely matched.

Decision differences caused by real timing or concurrency must be investigated and labeled, not hidden.

---

## 103. Paired-difference timing fidelity

The previous abstract-to-runtime mean absolute timing error was 50.2 ms.

This is insufficient for deciding whether small modeled policy differences transfer.

For policies A and B calculate:

\[
e_{AB}
=
(T_A^{\mathrm{runtime}}-T_B^{\mathrm{runtime}})
-
(T_A^{\mathrm{model}}-T_B^{\mathrm{model}}).
\]

Report:

- Absolute timing prediction error.
- Paired-difference error.
- Mean prediction bias.
- Rank agreement.
- Per-plan agreement.
- Repetition variability.
- Actual measured paired differences.

Do not impose an arbitrary universal threshold requiring every runtime improvement to exceed the 95th percentile of model prediction error.

Actual runtime improvement must be supported directly by matched runtime measurements and appropriate uncertainty analysis.

The fidelity study determines whether the model predicts comparative behavior.

---

# PART XXI — REAL VISUAL-TOOL VALIDATION

## 104. Existing prepared real-tool experiment

The previous continuation includes:

```text
docs/icaps2027/REAL_VISUAL_CONTINUATION.json
scripts/icaps_real_visual.py
```

The existing manifest reportedly defines six fixed visual plans and a maximum of 72 physical dispatches across three policies.

It passed offline validation.

It made zero real-service requests.

Do not describe this as completed real-tool evaluation.

---

## 105. Practical validation objective

Where authorized and available, evaluate a focused set of actual visual-tool plans involving:

- Grounding.
- OCR.
- Zoom.
- Conditional crop selection.
- Reusable speculative evidence.
- Tight-budget starvation.
- Negative controls.

Prefer:

1. A real-tool budget-starvation example.
2. A valid reusable-prefix example.
3. A resource-contention example.
4. A negative control.

Use meaningful repetitions rather than many unrelated single runs.

Distinguish actual-result activation from scripted activation.

Do not label synthetic tool outcomes as real.

---

## 106. Authorization and resource limits

This task authorizes offline implementation, CPU-based exact solving, controlled simulations, and local synthetic fixture experiments within available allocations.

It does not independently authorize new GPU inference or external tool-service consumption.

Before actual real-tool execution:

- Verify the authorized router.
- Confirm service ownership.
- Confirm allowed concurrency.
- Calculate a maximum physical call count.
- Disable unintended retries.
- Preserve the call cap.
- Confirm actual dataset and image availability.

Do not terminate unrelated jobs.

Do not restart unrelated services.

Do not download large models or datasets without authorization.

Do not use another user's GPU allocation.

The historical 72-call manifest is a proposed bounded workload, not automatic permission for new real-service requests.

If authorization is unavailable:

- Finish all offline research.
- Validate the new manifest without calls.
- Supply exact commands.
- Record real-tool validation as pending.

Do not make the entire research effort dependent on this external service.

---

# PART XXII — METRICS AND STATISTICAL METHODOLOGY

## 107. Required metrics

Report all relevant quantities separately.

### Feasibility

- Robust instance completion.
- Scenario-weighted completion.
- Unsafe admission count.
- Budget-induced failure.
- Rejected feasible actions.
- Hard-cap violations.

### Operational quality

- Expected answer-ready time.
- Host-return time.
- Drain time.
- Irreversible charges.
- Speculative waste.
- Weighted operational objective.
- Exact gap where valid.

### Planning computation

- Candidate generation time.
- Number of partial combinations visited.
- Number of feasible candidates.
- Candidates eliminated by valid bounds.
- Rollouts performed.
- Decision time.
- Blocking time.
- Pool startup.
- Memory consumption.

### Practical performance

- Actual runtime.
- Admission overhead.
- Policy activation.
- Resource occupancy.
- Actual physical calls.
- Artifact reuse.
- Decision and charge fidelity.

Do not summarize the entire study with a single speedup number.

---

## 108. Operational objective and exact gap

For a robust policy and positive matched exact reference:

\[
g(\pi)=
\frac{J(\pi)-V^*}{V^*}.
\]

Report both:

- Mean instance-level gap.
- Gap between aggregate means where useful.

They are different quantities.

For a baseline with a meaningful positive gap:

\[
\mathrm{closure}
=
\frac{J_{\mathrm{base}}-J_{\mathrm{new}}}
{J_{\mathrm{base}}-V^*}.
\]

Do not calculate unstable closure percentages when the denominator is close to zero.

Do not treat a failed policy's lower cost as a performance improvement.

---

## 109. Robust versus infeasible policies

Use separate completion and objective comparisons.

For infeasible policies, report:

- Robust completion fraction.
- Scenario-weighted completion.
- Matched jointly feasible subsets.
- A predefined completion-penalized objective only if scientifically justified.

If using a penalty, freeze its magnitude and perform sensitivity analysis.

Do not select a failure penalty after observing which gives the proposed policy the largest advantage.

The primary robust comparison should remain explicit.

---

## 110. Statistical procedures

For exact expected objectives:

- The values themselves need not have Monte Carlo sampling uncertainty.
- Variation across generated instances still matters.
- Report per-instance results.
- Report per-factor and per-family results.

For sampled rollout:

- Use independent evaluation seeds.
- Use common random numbers for matched candidate comparisons.
- Report dispersion.
- Report selection regret.
- Report paired differences.

For wall-clock experiments:

- Interleave or randomize policy execution.
- Record warm and cold service state.
- Record process-pool state.
- Preserve raw trial order.
- Report mean, median, dispersion, and appropriate intervals.

Repeated executions of one plan are not independent scheduling instances.

---

## 111. Sampling structure

The previous review correctly warned about correlated benchmark instances.

Define the intended population of generalization.

If multiple instances share a graph template, handle that dependence.

If factorial cells are fixed design strata, use an appropriate stratified analysis.

Do not automatically treat all observations as independent.

Do not automatically apply cell-clustered bootstrapping without checking whether it matches the sampling design.

Document the chosen resampling or regression procedure.

Declare a small number of primary hypotheses.

Apply appropriate multiple-comparison handling when needed.

Report exploratory analyses separately.

---

## 112. Effect sizes

For every principal comparison report:

- Absolute objective difference.
- Relative objective difference.
- Execution-time difference.
- Charged-cost difference.
- Planning-cost difference.
- Wins, ties, losses.
- Uncertainty where appropriate.
- Instance conditions where the effect occurs.

A statistically supported 0.6% difference may still be practically unimportant.

Conversely, a large computational saving can be important even when operational quality is approximately unchanged.

The paper should explain the practical and scientific importance of the measured effects.

---

# PART XXIII — RESEARCH SUCCESS AND GO/NO-GO CRITERIA

## 113. Gate G0 — Scientific validity

Required:

- Historical results reproduced or discrepancies explained.
- Exact references independently validated.
- Relevant comparison semantics matched.
- No unexplained reference-order violations.
- No hidden future information.
- Objective units consistent.
- Negative-14 explained.
- Shared decision implementation established.

Do not make confirmatory superiority claims before this gate passes.

---

## 114. Gate G1 — Meaningful research opportunity

Establish at least one nontrivial opportunity:

- Contingent affordability depends meaningfully on workload structure.
- Specific conditions produce substantial adaptive value.
- Private dependencies create a substantial capability advantage.
- Conventional rollout spends significant computation on avoidable candidate construction or evaluation.
- Additional deliberation has strongly workload-dependent utility.

Do not accept a trivial mathematical consequence of larger policy classes as sufficient novelty.

---

## 115. Gate G2 — Methodological improvement

For the algorithmic contribution, establish that the selected method:

- Preserves the declared affordability requirement.
- Performs correctly under matched semantics.
- Improves computation or decision quality relative to strong appropriate baselines.
- Does not derive its apparent benefit from a weaker candidate set or unfair comparison.
- Survives relevant planning overhead.
- Is effective on a meaningful problem class.
- Has characterized negative cases.
- Is distinguishable from the closest previous method.

Suggested development goals, not universal publication standards:

- Material reduction in candidate-generation or rollout computation.
- Identical selected decisions for certified lossless variants.
- Small documented regret for approximate variants.
- Useful recovery of available adaptive value.
- No unnecessary slowdown on trivial controls.

If a meaningful algorithmic improvement cannot be established, do not force an algorithmic claim.

---

## 116. Gate G3 — Confirmatory evidence

Required:

- New frozen evaluation.
- Method and configurations fixed.
- Relevant strong baselines.
- Appropriate statistics.
- All valid attempted instances reported.
- Timeouts preserved.
- Negative results preserved.
- No tuning on final evaluation data.

---

## 117. Gate G4 — Publication significance

Determine which contribution is actually supported.

### Outcome A — Strong algorithmic contribution

The structured rollout mechanism produces meaningful computational or operational improvement relative to strong relevant planning methods.

### Outcome B — Strong empirical characterization

The study establishes important workload-dependent findings concerning feasibility, speculation, information, adaptivity, and deliberation.

### Outcome C — Limited contribution

The work provides useful implementation and diagnostics but does not establish a sufficiently important differentiated research result.

Be willing to report Outcome C.

Do not mark the research objective achieved merely because every engineering task completed.

---

# PART XXIV — SOFTWARE CORRECTNESS AND VERIFICATION

## 118. Required tests

Preserve all existing tests.

Add targeted tests for:

### Reference semantics

- Multiple observations.
- Hidden-world equivalence.
- Timing information.
- Private dependencies.
- Adopted dependencies.
- Nested class ordering where applicable.
- Correct expected objectives.
- Solver limits.

### Budget feasibility

- Scenario-specific slack.
- Global and actor budgets.
- Nonunit synthetic costs.
- Reuse.
- Safe batches.
- Unsafe batches.
- Cancellable reservations.
- Irreversible dispatch.
- Unexpected outcomes.

### Candidate generation

- Exhaustive set equality.
- Canonical identities.
- Infeasible superset pruning.
- Resource constraints.
- Zero-cost operations.
- Empty and wait candidates.
- No false elimination.

### Rollout

- Nonanticipativity.
- Base-policy action inclusion.
- Exact expectation.
- Sampling reproducibility.
- Valid bounds.
- Planning deadline fallback.
- No invalid policy-improvement claims.

### Production

- Policy activation.
- Atomic admission.
- Stale snapshot handling.
- Simultaneous reservations.
- No irreversible refunds.
- Artifact isolation.
- Private dependent execution if supported.
- Valid adoption.
- No duplicate physical invocation.
- Unsupported-contract handling.

---

## 119. Full verification

Run:

1. Targeted mathematical and reference tests.
2. Independent enumerator validation.
3. Candidate generator correctness tests.
4. Rollout tests.
5. Contingent production integration tests.
6. Budget and concurrency tests.
7. Existing PARSEC regression tests.
8. Full retained Python test suite.
9. Python lint.
10. Relevant frontend checks if frontend code changes.
11. Packaging checks.
12. Isolated installation and import identity checks.
13. Experiment provenance verification.
14. Figure and table regeneration.
15. Reproduction from the final source archive.

Do not unnecessarily redesign Studio.

If existing traces can display the relevant behavior, reuse them.

The final paper does not require another major visualization development phase.

---

# PART XXV — REPRODUCTION SCRIPTS

## 120. Required user-facing command interface

The user must be able to reproduce every principal experiment without manually reconstructing undocumented commands.

Reuse the existing research CLI.

Provide a coherent command interface for:

```text
Historical baseline reproduction
Semantic conformance verification
Exact reference validation
Development benchmark generation
Development evaluation
Frozen benchmark generation
Frozen evaluation
Admission ablations
Adaptivity evaluation
Shielded rollout
Candidate pruning
Planning cost
Model robustness
Objective sensitivity
Larger workloads
Production fixtures
Real-tool preflight
Authorized real-tool execution
Figures
Tables
Final report
Packaging
Verification
```

Verify every documented supported command.

Do not invent command-line flags.

---

## 121. Suggested launchers

Provide equivalent scripts following repository conventions.

Suggested names:

```text
scripts/run_icaps_final.sh
scripts/verify_icaps_final.sh
scripts/reproduce_icaps_final.sh
scripts/build_icaps_final_figures.sh
scripts/icaps_final_demo.sh
scripts/package_icaps_final.py
```

These are suggested names.

Use existing entry points if they are more appropriate.

The final documented commands should support tiers equivalent to:

```bash
bash scripts/run_icaps_final.sh --smoke
bash scripts/run_icaps_final.sh --pilot
bash scripts/run_icaps_final.sh --full
```

Do not report these commands as working until they have actually been implemented and exercised.

---

## 122. Smoke tier

The smoke tier must be CPU-only and relatively inexpensive.

Include:

- One budget-starvation example.
- One multi-observation example.
- Exact reference validation.
- Candidate pruning correctness.
- Shielded rollout execution.
- Production contingent fixture.
- Result provenance verification.

The smoke tier must demonstrate the essential methodology rather than merely importing modules.

---

## 123. Pilot tier

Include a significant balanced development subset covering:

- Different budget tightness.
- Multiple observations.
- Reuse.
- Contention.
- Strong baselines.
- Exact references.
- Candidate-generation comparisons.
- Rollout decision cost.
- Production execution.

Use this tier to estimate the computational feasibility of the full evaluation.

---

## 124. Full tier

Include the frozen scientific evaluation:

- Validated reference comparisons.
- Admission study.
- Value characterization.
- Shielded rollout.
- Structured rollout.
- Relevant ablations.
- Objective-weight sensitivity.
- Robustness.
- Larger workloads.
- Production fixture validation.
- Figure and table generation.
- Result verification.

Real external service experiments should remain separately identified and opt-in.

---

## 125. Resumable checkpoints

Every experiment group must record:

```text
Experiment ID
Source identity
Manifest hash
Policy configuration hash
Environment identity
Random seed
Command
Start and finish time
Status
Raw result hashes
```

Resume only compatible work.

Preserve:

- Failures.
- Timeouts.
- Interruptions.
- Incomplete checkpoints.
- Superseded results.

Do not merge incompatible source versions into one apparently consistent experiment.

---

## 126. Output structure

Use a new unique Git-ignored output directory.

Suggested organization:

```text
outputs/parsec_vl/icaps2027-final/
    <run_id>/
        source_identity.json
        environment.json
        preregistration.json
        effective_config.json

        baseline/
        semantic_conformance/
        reference_validation/
        historical_diagnostics/
        development/
        literature/
        theory/

        admission/
        adaptive_value/
        capability_value/
        rollout/
        candidate_generation/
        objective_bounds/
        planning_effort/
        frozen_evaluation/
        objective_sensitivity/
        robustness/
        scalability/
        production/
        real_tools/

        manifests/
        raw/
        traces/
        logs/
        figures/
        tables/

        REPORT.md
        REPRODUCIBILITY.md
        CLAIMS.json
        VERIFICATION.md
        DELIVERY/
```

Adapt this to actual repository conventions.

Never overwrite previous historical research results.

---

# PART XXVI — FIGURES, TABLES, AND PUBLICATION EVIDENCE

## 127. Required scientific figures

Generate publication-quality vector PDF or SVG figures where practical.

Also generate PNG previews.

### Figure 1 — Problem and starvation example

Show why immediate spending caps can destroy future affordability.

### Figure 2 — Scenario-specific slack

Show two operations with identical immediate cost but different effects on remaining possible worlds.

### Figure 3 — Reference hierarchy

Show matched dependency, information, and policy classes.

Do not imply nesting where it has not been established.

### Figure 4 — Value characterization

Show how adaptive, capability, information, or speculative value changes with workload parameters.

### Figure 5 — Admission frontier

Show robustness, rejected feasible work, costs, and budget tightness.

### Figure 6 — Strong policy comparison

Show shielded rollout, protected heuristics, fixed references, and exact values where available.

### Figure 7 — Structured candidate pruning

Show candidate count, generation work, pruning, and decision computation.

### Figure 8 — Planning quality versus computation

Show the tradeoff between operational regret and planning effort.

### Figure 9 — Total performance

Show whether computational savings translate into actual runtime or objective improvement.

### Figure 10 — Larger workloads

Show scalability with graph size, ready-set width, worlds, and contention.

### Figure 11 — Objective sensitivity

Show time–charge Pareto behavior.

### Figure 12 — Robustness

Show model-error effects.

### Figure 13 — Actual production execution

Show an event trace containing observation, reservation, dispatch, completion, and adoption.

### Figure 14 — Practical real-tool validation

Generate only if authorized real-tool experiments actually occur.

Select the strongest three or four figures for a short paper.

Keep supporting figures in supplementary evidence.

---

## 128. Required tables

Provide reproducible machine-readable and publication-ready tables for:

- Benchmark characteristics.
- Reference validation.
- Semantic conformance.
- Admission comparison.
- Value of adaptivity.
- Capability differences.
- Shielded rollout results.
- Candidate-generation efficiency.
- Planning computation.
- Operational quality.
- Total performance.
- Objective sensitivity.
- Larger workloads.
- Robustness.
- Production fidelity.
- Real-tool validation if available.
- Literature comparison.
- Development attempts.
- Software verification.
- Incomplete experiments.

Every table must be regenerated from actual raw records.

Do not manually type final numerical tables that cannot be traced to data.

---

## 129. Quantitative claim manifest

For every potential paper claim, create a record containing:

```text
Claim ID
Claim statement
Status
Evidence category
Experiment ID
Baseline
Population
Source identity
Objective
Effect size
Uncertainty
Raw evidence location
Figure or table
Assumptions
Limitations
```

Use statuses such as:

```text
ESTABLISHED
SUPPORTED WITH LIMITATIONS
EXPLORATORY
NEGATIVE RESULT
UNSUPPORTED
PENDING
```

Use evidence categories:

```text
ANALYTICAL
SYNTHETIC-EXACT
SYNTHETIC-SAMPLED
FIXTURE
REAL-TOOL
REAL-AGENT
HISTORICAL
```

This manifest will help the human authors avoid overstating results.

---

# PART XXVII — ADVISOR DEMONSTRATION

## 130. Create a reproducible CPU-only demonstration

The demonstration should explain the research in approximately five to ten minutes.

### Demonstration 1 — The research problem

Show two equally expensive speculative operations.

One preserves future affordability.

The other causes budget starvation.

### Demonstration 2 — Value of observation

Show a case where waiting for an informative observation produces a better speculative choice.

### Demonstration 3 — Matched exact references

Show private and adopted execution capabilities.

Display the corresponding objectives and capability differences.

### Demonstration 4 — Shielded rollout

Show safe and unsafe candidate decisions.

Explain how the base policy and rollout continuation are evaluated.

### Demonstration 5 — Structured candidate generation

Show how infeasible combinations are pruned before expensive evaluation.

If the optimization is lossless, verify that the same feasible set or selected decision is obtained.

### Demonstration 6 — Actual runtime

Execute a controlled production plan.

Display actual scheduler events, reservations, charges, and evidence adoption.

### Demonstration 7 — Final research results

Display:

- Strongest measured finding.
- Strongest baseline comparison.
- Computation and operational quality.
- Negative control.
- Remaining limitations.

Do not select only favorable demonstrations and imply they represent every workload.

---

# PART XXVIII — FINAL RESEARCH REPORT

## 131. Required report

Produce:

```text
docs/ICAPS2027_FINAL_RESEARCH_REPORT.md
```

Also create a run-specific report in the final output directory.

The report must be comprehensive enough for a new reviewer to understand the complete research from beginning to end.

Required sections:

### A. Executive outcome

State whether the research objective is achieved, partially achieved, or unsupported.

### B. Starting state

Repository identity, historical methodology, prior experiments, and frozen baseline.

### C. Research problem

Explain irreversible speculative scheduling, conditional obligations, and the importance of future affordability.

### D. Literature review

Explain the closest prior methods and their actual overlap.

### E. Previous limitations

Document the dependency mismatch, information mismatch, negative-control error, objective inconsistency, and weaker large-workload performance.

### F. Semantic corrections

Explain how the comparison validity issues were addressed.

### G. Formal problem model

Define the supported problem and observation structure.

### H. Theoretical results

State the affordability result, reservation invariant, candidate-pruning properties, inherited rollout properties, and optional complexity boundary.

### I. Exact reference validation

Explain solver variants, independent validation, exactness restrictions, and computational limits.

### J. Value characterization

Report when different scheduling mechanisms provide useful value.

### K. Conventional shielded rollout

Explain the method, base policy, safe candidate set, and exact or sampled continuation evaluation.

### L. Development attempts

Report all major attempted refinements and why they were retained or rejected.

### M. Final selected algorithm

Provide precise pseudocode, implementation description, and methodological justification.

### N. Novelty

Explain the specific distinction from the closest prior work.

### O. Frozen evaluation

Present all principal final results.

### P. Computational performance

Report candidate counts, pruning, planning overhead, memory, and relevant parallel evaluation.

### Q. Operational performance

Report completion, execution time, charges, waste, objective, and exact gaps.

### R. Ablations

Isolate the effect of individual mechanisms.

### S. Robustness and objective sensitivity

Report probability errors, duration errors, support limits, and objective-weight effects.

### T. Larger workloads

Report scalability and limitations.

### U. Production integration

Explain actual runtime execution, atomic admission, and evidence behavior.

### V. Practical validation

Separate fixtures, real tools, and real agents.

### W. Statistical methodology

Describe sampling, inference, effect sizes, and uncertainty.

### X. Software verification

Report actual tests, failures, skips, interruptions, and reproduction checks.

### Y. Reproduction

Provide exact commands for every experiment.

### Z. Publication assessment

State what is ready for a short paper, what would be required for a long paper, and what remains unsupported.

---

## 132. Required final contribution statement

Answer explicitly:

1. What exact research problem did we investigate?
2. Why is it scientifically important?
3. What do the closest existing papers already establish?
4. What limitation remained unresolved?
5. Which new method did we implement?
6. Which part of that method is established prior art?
7. Which part is our proposed specialization?
8. What theoretical properties are established?
9. What experiments support the contribution?
10. Does it outperform an appropriate strong baseline?
11. Does the benefit survive deliberation cost?
12. Does it work through the production runtime?
13. Under what conditions does it fail?
14. Which claims remain unsupported?
15. Is the proposed research contribution sufficiently differentiated?

If you cannot justify a strong algorithmic novelty statement, say so.

---

# PART XXIX — ICAPS PUBLICATION STRATEGY

## 133. Verify official conference requirements

The previously reported ICAPS 2027 dates are:

```text
Abstract deadline: December 7, 2026
Paper deadline:    December 14, 2026
```

Previously reported deadline timezone:

```text
11:59 PM UTC−12
```

Verify the current official call.

Check:

- Submission deadlines.
- Main-track suitability.
- Short and long paper requirements.
- Reproducibility requirements.
- Anonymity requirements.
- Supplementary material rules.
- Applicable AI-use and authorship policies.

Do not rely solely on historical review notes.

---

## 134. Current intended publication scope

The immediate target is a focused ICAPS main-track short paper, conditional on the research evidence.

A short paper must still make a complete and significant contribution.

Do not treat it as a lower-quality alternative.

If the research establishes a sufficiently substantial algorithmic result and broader validation, prepare the evidence for a future expanded long paper.

Do not force a long paper under an unrealistic deadline.

---

## 135. Potential final paper claims

Depending on the results, the paper may establish:

### Claim 1 — Affordability characterization

A scoped characterization of scenario-wise affordability for fixed conditional obligations with irreversible, reusable, vector-valued costs.

### Claim 2 — Empirical characterization

A matched exact-reference investigation of how budget slack, observation timing, execution capability, and resource contention affect speculative scheduling value.

### Claim 3 — Methodological improvement

A budget-structured rollout method that exploits contingent feasibility constraints to reduce unnecessary candidate construction or evaluation while preserving useful decisions.

### Claim 4 — Production feasibility

A runtime demonstration of the supported methodology through PARSEC-VL's existing scheduler and atomic budget infrastructure.

Claim 3 is conditional on the final algorithmic evidence.

Do not include it as established novelty if the method fails its matched comparisons.

---

## 136. Suggested paper organization

Prepare research evidence for a focused manuscript:

```text
1. Introduction and motivating failure
2. Conditional scheduling problem
3. Affordability characterization
4. Shielded and budget-structured rollout
5. Matched reference evaluation
6. Main results and limitations
```

Move supporting material into supplementary evidence:

- Full historical project history.
- CPU strong-scaling results.
- Complete proofs.
- Complete benchmark tables.
- Semantic conformance.
- Additional robustness studies.
- Production implementation details.
- Reproduction instructions.

Follow the current conference's AI-use policies.

Provide the human authors with verified scientific evidence, equations, pseudocode, tables, and figures.

Do not bypass applicable manuscript authorship restrictions.

---

# PART XXX — FINAL DELIVERY PACKAGE

## 137. Deliverable 1 — Implementation

Include:

- Validated matched exact references.
- Shared decision-policy implementation.
- Corrected semantic comparisons.
- Scenario-specific slack representation.
- Conventional shielded rollout.
- Selected budget-structured refinement.
- Production integration.
- Regression and concurrency tests.
- Trace support.

Clearly label optional capabilities that were not implemented.

---

## 138. Deliverable 2 — Scientific evidence

Include:

- Historical reproduction.
- Analytical validation.
- New development experiments.
- Attempted and rejected approaches.
- Frozen held-out results.
- Strong baseline comparisons.
- Theoretical notes.
- Novelty matrix.
- Statistical analysis.
- Operational and computational results.
- Robustness.
- Negative controls.
- Production validation.
- Real-tool results where authorized.

---

## 139. Deliverable 3 — Reproduction package

Include:

```text
source.zip
research-evidence.tar.gz
review-evidence.zip
SHA256SUMS
environment.json
```

Include:

- Complete required source.
- Configuration files.
- Benchmark manifests.
- Raw results.
- Checkpoints.
- Reproduction scripts.
- Tests.
- Figure builders.
- Final report.
- Claim manifest.

Create an anonymized review export where appropriate.

Verify checksums.

Extract the source archive into an isolated directory and run at least the smoke reproduction and advisor demonstration.

Verify that imports resolve to the extracted source rather than the original development working tree.

---

## 140. Deliverable 4 — Command cheat sheet

Provide a simple document listing exact verified commands for:

```text
Environment setup
Quick demonstration
Baseline verification
Exact solver validation
Development evaluation
Frozen evaluation
All primary experiments
Individual ablations
Scalability
Robustness
Objective sensitivity
Production validation
Real-tool preflight
Authorized real-tool experiment
Figure regeneration
Report regeneration
Full verification
Packaging
```

Include prerequisites and expected output locations.

Do not provide hypothetical command examples as verified reproduction commands.

---

## 141. Deliverable 5 — Final research assessment

Rate the final work separately from 1 to 10 for:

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

Explain each rating.

These ratings are qualitative assessments, not acceptance probabilities.

---

# PART XXXI — EXECUTION PRIORITIES

## 142. Essential work

Perform these tasks first:

### Priority 0 — Validity

- Freeze and reproduce.
- Semantic conformance.
- Dependency and information matching.
- Objective consistency.
- Negative-14 correction.
- Independent reference validation.
- Literature review of the closest methods.

### Priority 1 — Strong research methodology

- Scenario-wise slack characterization.
- Conventional shielded rollout.
- Exact and sampled continuation evaluation.
- Strong matched external-method adaptation.
- Adaptive-value diagnosis.
- Candidate computation profiling.

### Priority 2 — Candidate novel improvement

- Structured feasible candidate generation.
- Valid objective pruning if useful.
- Selective planning effort if useful.
- Bounded development iterations.
- Selection of the final justified method.

### Priority 3 — Confirmatory evaluation

- New frozen factorial or fractional-factorial evaluation.
- Required baselines.
- Objective sensitivity.
- Robustness.
- Larger workloads.
- Production fixture validation.

### Priority 4 — Delivery

- Figures.
- Tables.
- Final report.
- Verification.
- Reproduction package.
- Advisor demonstration.
- Publication assessment.

---

## 143. Conditional work

Perform only if justified and resources permit:

- Reuse of historical private-dependent execution.
- Optional alternative-obligation complexity proof.
- More sophisticated valid objective bounds.
- Additional model-robust decision refinement.
- Larger exact-reference sizes.
- Authorized real-tool experiments.

Do not delay mandatory work merely to complete optional features.

---

## 144. Suggested deadline-aware work plan

The previous research discussion proposed:

```text
November 30–December 3:
    Validity and source conformance

December 4–6:
    Exact references, shielded rollout, core development, literature

December 7:
    Abstract readiness decision

December 8–10:
    Frozen confirmatory evaluation

December 11–14:
    Final evidence preparation and human manuscript work
```

Verify the actual date and deadline situation.

Treat this as a suggested schedule, not a guarantee.

If the deadline cannot be met without compromising scientific quality, recommend a workshop or later submission.

Preserve every completed research result.

---

# PART XXXII — NON-NEGOTIABLE RESTRICTIONS

## 145. Do not do the following

Do not:

- Invent experimental results.
- Invent literature claims.
- Invent proofs.
- Rename established rollout or safe-state algorithms and claim originality.
- Claim lossless pruning without verifying candidate or decision equivalence.
- Infer future hidden outcomes from simulator-only information.
- Ignore timing-information leakage.
- Treat different action classes as identical.
- Treat nonnested references as nested.
- Use different objective weights without labeling the difference.
- Treat weighted objectives as physical latency.
- Treat failed investigations as fast successful executions.
- Treat robust affordability as guaranteed visual correctness.
- Claim protection of undeclared future obligations.
- Refund irreversible dispatch charges.
- Double-count reusable paid operations.
- Admit concurrent work based only on stale budget snapshots.
- Expose speculative evidence before valid adoption.
- Claim a projected baseline is actual historical E5.
- Claim private-dependent execution is a new invention.
- Claim exact optimality for incomplete searches.
- Remove unfavorable cases.
- Tune on final frozen data.
- Stop reporting a baseline because it performs better.
- Force false negative-control invariants.
- Attribute ordinary parallelism gains entirely to speculation.
- Claim simulator results establish real-agent acceleration.
- Claim local synthetic fixture transports are real external tools.
- Claim a preflight constitutes real inference.
- Launch unauthorized GPU or external service workloads.
- Redesign the foundation model.
- Build an unnecessary replacement framework.
- Discard existing user changes.
- Overwrite historical experiments.
- Commit or push without permission.

---

# PART XXXIII — REQUIRED FINAL RESPONSE

## 146. Final response format

After completing the research work, begin your response with:

```text
Overall outcome:
    COMPLETED / PARTIALLY COMPLETED / BLOCKED

Final supported research contribution:
    ...

Central research finding:
    ...

Algorithmic innovation established:
    YES / PARTIALLY / NO

Reference validity:
    ...

Strongest external comparison:
    ...

Affordability guarantee:
    ...

Best operational result:
    ...

Best computational result:
    ...

Performance including deliberation:
    ...

Production integration:
    ...

Real-tool validation:
    ...

ICAPS short-paper readiness:
    ...

ICAPS long-paper readiness:
    ...

Remaining blockers:
    ...
```

Then explain:

1. What was implemented.
2. Which hypotheses were tested.
3. What the strongest findings were.
4. Which attempts failed.
5. Which method was selected.
6. Why it was selected.
7. What is genuinely different from prior work.
8. Which theoretical properties are established.
9. Whether the improvement survives overhead.
10. How it behaves on larger workloads.
11. Whether actual runtime execution supports the claim.
12. All verification results.
13. All report, figure, table, and archive locations.
14. Exact verified commands for reproducing every principal result.
15. What remains necessary for a credible paper.

Do not provide only a list of changed files.

The user needs to understand the research story and evidence.

---

# FINAL INSTRUCTION

PARSEC-VL began as a parallel visual-agent execution framework.

It has evolved into a research platform for conditional scheduling, irreversible tool-budget protection, selective speculation, and stochastic execution planning.

Previous investigations established that:

1. Existing E5 is already operationally optimal on some simple matched problems.
2. Additional deliberation can consume the benefit of improved scheduling.
3. Incorrect operational models can cause substantial regret.
4. Irreversible speculation can destroy future mandatory affordability.
5. Scenario-aware admission can prevent that failure under fixed declared obligations.
6. Multiple observations create genuine adaptive scheduling opportunities.
7. Private dependency access changes the achievable scheduling decision space.
8. The existing inexpensive one-observation heuristic is not sufficiently strong to establish a general novel algorithm.
9. Some previous reference comparisons remain semantically mismatched.
10. Strong matched stochastic rollout comparisons are still missing.

Your mission is to resolve those limitations through one focused research phase.

Start with scientific validity.

Establish matched exact references.

Formalize scenario-specific affordability.

Develop strong shielded rollout.

Then investigate whether contingent budget structure can reduce candidate-generation and rollout computation.

Use structured feasibility pruning.

Investigate valid objective bounds.

Measure when additional planning effort is worthwhile.

Reuse existing Monte Carlo and parallel execution infrastructure.

Perform bounded trial and error.

Reject unsupported approaches.

Retain one coherent final methodology.

Evaluate it against strong relevant published-method adaptations, protected heuristics, and exact references.

Confirm the findings on new frozen experiments.

Integrate the selected method into the actual PARSEC-VL execution system.

Measure planning overhead, computational performance, operational quality, budget protection, and practical runtime.

Produce complete tests, scripts, figures, tables, proofs, literature comparisons, raw evidence, and reproducibility archives.

The final objective is not simply to demonstrate that PARSEC-VL runs correctly.

The final objective is to determine whether its particular contingent-budget scheduling structure enables a meaningful, scientifically defensible improvement or characterization beyond established planning and scheduling methods.

If the proposed structured rollout succeeds, establish precisely why.

If it fails, determine whether the characterization provides a significant empirical contribution.

If neither is sufficiently novel, report that conclusion rather than exaggerating the findings.

**Implement, investigate, test, compare, refine, verify, reproduce, and report.**

**Do not stop at a design document, another disconnected prototype, or an unsupported novelty statement.**

The completed research must be defensible before a skeptical ICAPS reviewer.