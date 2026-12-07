# PARSEC-VL — Practical Agentic AI Experimental Infrastructure, Implementation, Ablations, and Reproducible Evaluation

## Main-Paper and Supplementary-Material Experiment Preparation for ICAPS 2027

**Project:** PARSEC-VL  
**Repository:** `/home/ai5377/BITE-harness`  
**Expected research branch:** `icaps_27`  
**Target publication:** ICAPS 2027 Main-Track Long Paper  
**Assignment type:** Experimental infrastructure implementation, practical system integration, and smoke testing.

**Important:** Do not execute the complete experimental campaign yourself. Implement all required experiments, prepare their execution scripts, and verify their functionality on only one or two representative examples. The researcher will execute the full or minor campaigns afterward.

---

# PART I — PROJECT BACKGROUND AND RESEARCH MOTIVATION

## 1. Project context

You are joining an existing research project without necessarily having access to its previous development conversations.

The project is called PARSEC-VL.

It originated as an extension of OpenVLHarness, an open-source visual reasoning harness that enables vision-language models to interact with external perception, reasoning, search, and computation tools.

The original system allows an AI agent to solve visual reasoning problems using tools such as:

- Object grounding and segmentation.
- Object counting.
- Optical character recognition.
- Image cropping and zooming.
- Depth estimation.
- Camera trajectory estimation.
- Python computation.
- Text-based information retrieval.
- Image-based information retrieval.
- Other supported visual reasoning tools.

PARSEC-VL extends this setting to coordinated multi-agent execution and intelligent action scheduling.

The system contains a coordinator and multiple worker agents. Each worker may have its own harness, model context, memory, assigned investigation, and tool actions. Agents collect complementary visual evidence and contribute to solving an original question.

The fundamental research problem is not simply improving the underlying vision-language model.

It is deciding which actions agents should perform, when those actions should execute, how they should share limited computational resources, and whether speculative execution is worthwhile under a limited budget.

## 2. Original research foundation

The base research paper and implementation are:

**OpenVLHarness paper**

https://arxiv.org/pdf/2610.26860

Accessible HTML alternative:

https://arxiv.org/html/2610.26860v1

**Original GitHub repository**

https://github.com/uclanlp/OpenVLHarness

**Released evaluation datasets**

https://huggingface.co/datasets/uclanlp/OpenVLHarness-Evaluation-Datasets

Read the original paper's:

- System architecture.
- Tool definitions.
- Harness configuration.
- Model configuration.
- Dataset selection.
- Evaluation methodology.
- Benchmark scoring.
- Experimental results.
- Ablation studies.
- Implementation details.

Inspect the original GitHub repository and the local repository's inherited implementation.

Do not unnecessarily recreate components that already exist.

The current codebase has been developed from this foundation over several research phases.

## 3. Current paper direction

The intended paper is an agentic AI paper supported by a substantial planning and scheduling methodology.

The central research question is:

> How can multiple AI agents coordinate their tool calls under incomplete information, execution deadlines, irreversible costs, and limited computational resources?

Consider a visual investigation in which agents need to determine whether object grounding, OCR, depth estimation, or additional visual verification is necessary.

Some tool calls can execute immediately.

Other calls depend on information that will become available only after earlier actions finish.

The system faces a trade-off:

- Waiting for information avoids unnecessary calls but may increase completion time.
- Executing uncertain actions early can reduce waiting time but may waste resources.
- Shared computational resources can delay important observations.
- Delayed observations can force additional speculative actions.
- Excessive speculative actions may consume the budget needed to finish the task.

PARSEC-VL investigates this interaction and attempts to improve execution decisions.

The organizing principle is:

**Observe early, commit late.**

This does not mean that every observation should always execute before every other action under finite resource constraints.

Instead, it means that the system should use the available information, deadlines, costs, and resource conditions to identify which actions must execute early and which can safely be postponed.

## 4. Completed mathematical research

The project has already completed extensive theoretical development.

Relevant established results include:

1. Exact observe-early, commit-late normalization under a supported ample-capacity model.
2. Greatest deadline-feasible action-start tables.
3. Least necessary physical acquisition sets.
4. Minimum sufficient shared vector budgets.
5. Necessary original physical start windows under finite capacity.
6. Information-induced renewable-resource constraints.
7. Exact parametric optimization of a declared scheduling relaxation.
8. World-subset deadline conflicts.
9. Resource-conditioned observation delays.
10. Stronger necessary information-separation bounds.
11. Additional irreversible acquisitions caused by delayed information.
12. Joint completion-time and expenditure constraints.
13. Certified optimization bounds.
14. Independent original physical references.

The theoretical research has reached a scientific stopping point.

Do not initiate another broad theoretical or mathematical development phase.

The present assignment is to connect this completed methodology to the practical PARSEC-VL agentic system and establish its experimental applicability.

## 5. Important retained theoretical results

The latest verified research includes:

| Measurement | Retained evidence |
|---|---:|
| Supported controlled scheduling records | 318 |
| Expected-reference objective values | 318 |
| Robust-reference objective values | 318 |
| Strict-below SMT checks | 636 UNSAT |
| Previously open expected-objective gaps | 106 |
| X7 exact gap closures | 24 |
| X7 closed or materially reduced gaps | 29 |
| X9 exact gap closures | 50 |
| X9 closed or materially reduced gaps | 68 |
| X11 exact gap closures | 74 |
| X11 closed or materially reduced gaps | 88 |
| Historical scheduling instances | 348 |
| External PSPLIB-derived overlays | 96 |

X9 closes or reduces by at least half 68 of the 106 previously open gaps.

X11 increases this number to 88 by additionally using generic scenario-group optimization.

These results measure improvements in scheduling optimization bounds.

They do not establish:

- An 83% reduction in agent execution time.
- An 83% improvement in VQA accuracy.
- A general production speedup.
- General practical superiority on natural agent workloads.

Keep these distinctions explicit in every experimental report.

## 6. Current research limitation

The strongest existing evidence concerns mathematical scheduling models and controlled workloads.

Earlier practical investigations found that natural visual reasoning prompts often generated no explicit parallel action plans.

A controlled execution fixture demonstrated useful parallel overlap, but broad natural end-to-end latency improvements were not established.

The original OpenVLHarness paper also reports relatively small average numbers of tool calls for some backbones.

Therefore, a comprehensive practical evaluation must distinguish:

1. Natural agent executions.
2. Explicitly planned agent executions.
3. Real-tool controlled conditional workflows.
4. Trace-based scheduling replay.
5. Constructed mathematical scheduling instances.

These are complementary experimental settings.

Never present replay or constructed scheduling models as independently measured end-to-end VQA acceleration.

---

# PART II — YOUR ASSIGNMENT

## 7. Principal implementation objective

Implement a complete practical experimental framework for PARSEC-VL.

The framework must support:

- Main-paper experiments.
- Supplementary-material experiments.
- Strong matched scheduling baselines.
- Methodological ablations.
- Budget and deadline sensitivity.
- Multiple visual reasoning benchmarks.
- Agent-count scaling.
- Shared-resource contention.
- Model generalization.
- Robustness analysis.
- Existing mathematical validation.
- Automatic experimental reporting.
- Publication-ready tables and figures.
- Exact reproducibility.

The researcher should be able to run every experiment individually.

The researcher should also be able to run all main-paper experiments or all supplementary experiments using a single Python command.

## 8. Critical execution restriction

Your responsibility is implementation and verification, not completion of the full research campaign.

Do not launch:

- The complete natural benchmark evaluation.
- The complete plan-enabled campaign.
- The complete ablation campaign.
- A full multi-seed study.
- All supplementary experiments.
- An overnight evaluation.
- A large GPU experiment.

Run only one or two representative example identities per applicable experiment or experiment family to establish that the pipeline works.

Reuse the same small smoke-test population across experiments where appropriate.

Use CPU fixtures and replay tests to verify additional execution paths without unnecessarily repeating expensive live calls.

If live execution is not authorized or the required services are unavailable, perform offline verification and clearly report that live smoke testing remains incomplete.

Do not silently substitute mocked tools for physical tools.

## 9. Required delivery modes

Every experiment must support three modes.

### Smoke mode

- One or two example identities.
- Minimal execution.
- Used by you for implementation verification.
- Never included as confirmatory paper evidence.

### Minor mode

- Approximately 10–12 distinct example identities per experiment population.
- Balanced across applicable dataset or workload families.
- All principal methods and ablation configurations remain available.
- Intended for researcher-run pilot evaluation.
- Reported separately from the full campaign.

For a six-dataset experiment, the default minor population should contain approximately two examples from each dataset, giving twelve examples in total.

Provide an optional `--samples-per-dataset` argument for researchers who instead want ten or twelve examples from each dataset.

### Full mode

- Uses the complete prospectively declared experiment configuration.
- Includes the full sample sizes, baseline comparisons, budget levels and ablation arms specified below.
- Intended for the final paper evaluation.
- Must never execute accidentally.

Require an explicit execution argument for full or minor live campaigns.

Running a master script without an execution argument should print the experiment plan, expected workload, required services, and authorization requirements.

---

# PART III — REPOSITORY INSPECTION AND PRESERVATION

## 10. Inspect existing implementation

Before adding experimental code, inspect the repository.

Locate:

- OpenVLHarness integration.
- Agent coordinator.
- Worker-agent execution.
- Model interfaces.
- Tool registry.
- Grounding tools.
- OCR tools.
- Depth tools.
- Image zoom and cropping.
- Python execution.
- Memory and artifact handling.
- Existing action planner.
- Existing scheduling policies.
- Budget ledgers.
- Renewable-resource manager.
- Existing benchmark loaders.
- Existing evaluation scripts.
- Existing judges and scorers.
- Investigation Studio.
- Existing trace formats.
- Mathematical research modules.
- Existing research tests.
- Existing experiment outputs.

Do not assume that every proposed component already exists or that every historical interface remains unchanged.

Produce a repository capability inventory before implementing the campaign.

## 11. Previous research locations

Inspect the following locations if present:

```text
docs/ICAPS2027_CAPACITY_PHASE4_FINAL_RESEARCH_REPORT.md

docs/icaps2027/capacity_phase4/

outputs/parsec_vl/icaps2027-capacity/
    additional-phase1-20261205-r4/
    additional-phase2-20261205-r3/
    additional-phase3-20261205-r2/
    additional-phase4-20261205-r1/
```

Also locate earlier normal-form and information-tree research.

The final Phase 4 run contains the latest consolidated mathematical evidence and implementation.

Prioritize the final verified code over superseded experimental versions.

## 12. Read the final research documentation

Locate and inspect relevant documents, including:

```text
FINAL_THEORY.md
FINAL_THEOREM_REGISTER.md
FINAL_ASSUMPTION_LEDGER.md
FINAL_SEMANTICS.md
FINAL_CERTIFICATE_SOUNDNESS.md
FINAL_BENCHMARK_RECONCILIATION.md
FINAL_CLAIMS.json
FINAL_NUMBERS_FREEZE.json
FINAL_AUTHOR_HANDOFF.md
FINAL_STOP_DECISION.md
MANUSCRIPT_DRAFT.md
```

Resolve actual filenames where they differ.

Use them to understand:

- What the mathematical method guarantees.
- What it does not guarantee.
- The supported information model.
- The supported physical execution semantics.
- The difference between a lower bound and a feasible schedule.
- Remaining implementation limitations.

## 13. Preserve frozen research

Before modification, record:

```text
Git branch
Git commit
Staged changes
Unstaged changes
Untracked files
Merge status
Relevant source fingerprints
Existing research run identities
Dependency versions
Current environment
Available hardware
```

Do not:

- Commit or push.
- Reset the repository.
- Discard unrelated changes.
- Overwrite previous research outputs.
- Modify frozen mathematical results.
- Delete previous unsuccessful experiments.

All new practical experiments should use separate versioned output directories.

## 14. Existing known reference limitation

A subsequent independent audit of Phase 4 found that explicitly selecting restricted action enumeration may still produce incorrect original-reference exactness claims.

The default automatic enumeration correctly handles required optional operations and strict local-event execution.

For the new experiments:

- Use the verified automatic or complete action mode.
- Reject unsupported restricted-action exactness requests.
- Do not use restricted-space optima as complete original optima.
- Add a narrow defensive regression if the relevant API remains vulnerable.

Do not turn this into another broad theoretical repair campaign.

---

# PART IV — MANDATORY PRACTICAL SYSTEM INTEGRATION

## 15. The most important prerequisite

The final mathematical research contains strong scheduling bounds.

However, a stronger mathematical lower bound does not automatically produce a better practical executable schedule.

Before implementing the principal experiment campaign, establish how the final research methodology influences actual PARSEC-VL execution.

This is mandatory.

Do not evaluate an older parallel scheduler and label it as the completed proposed method.

## 16. Required practical integration audit

Trace one representative investigation from the original image and question through:

```text
Question and image input

Coordinator reasoning

Worker assignments

Tool action proposal

Action dependency representation

Conditional action representation

Current information state

Budget state

Resource state

Scheduling decision

Physical tool dispatch

Tool completion

New observation

Updated scheduling decision

Evidence adoption

Final answer
```

Identify exactly where the proposed mathematical method participates.

For every stage, record the corresponding source module and public interface.

## 17. Minimal integration adapter

If the final mathematical methodology currently exists only as an offline research module, implement a minimal practical scheduling adapter.

The adapter may use the final methodology to:

- Derive necessary early actions.
- Derive necessary latest-start windows.
- Protect future mandatory expenditure.
- Detect impossible deadline-budget combinations.
- Prioritize information-producing actions.
- Identify additional forced speculative acquisitions.
- Account for resource-delayed observations.
- Evaluate causal candidate schedules.
- Select among independently legal candidate schedules.

Reuse existing candidate-generation, execution, and verification components wherever possible.

Do not develop another large unrelated optimization architecture.

## 18. Required distinction between bounds and execution

The practical adapter must preserve the following logic:

1. A mathematical lower bound may rule out a target.
2. A necessary acquisition deduction may identify compulsory work.
3. A necessary start window may constrain candidate schedules.
4. A candidate schedule must still satisfy physical feasibility and causality.
5. A verified feasible schedule provides an achievable upper bound.

Passing necessary constraints alone does not establish that a schedule is feasible.

Do not dispatch a physically invalid schedule because the relaxation accepts it.

## 19. Practical mapping of model assumptions

Define how the mathematical concepts map to actual agent actions.

| Mathematical concept | Practical interpretation |
|---|---|
| Physical operation identity | Stable tool invocation with its arguments and input artifacts |
| Observation action | Tool call whose result reveals relevant information |
| Required action | Operation needed under a supported outcome |
| Conditional action | Operation whose necessity depends on intermediate observations |
| World | Declared possible outcome or requirement configuration |
| Irreversible charge | Expense or tool credit incurred when a call is committed |
| Renewable resource | Concurrent GPU, CPU, service, or execution capacity |
| Deadline | Target completion time |
| Information separation | First legitimate observable distinction between possible outcomes |

Do not silently assume that every natural agent task can be represented exactly by the theoretical model.

Some natural trajectories may lack:

- A fixed action graph.
- Explicit conditional branches.
- Reliable action durations.
- Stable world definitions.
- A complete mandatory observation backbone.
- Well-defined acquisition costs.

For such cases, report unsupported exact-theory scope and use a clearly documented practical fallback.

## 20. Online information restrictions

The scheduler must never receive information from the future.

It must not access:

- Ground-truth benchmark answers.
- Tool outputs before those tools complete.
- The realized hidden outcome before its observation becomes available.
- Unexecuted counterfactual branches from a completed test trajectory.
- Future successful or failed action results.
- Test-instance oracle-optimal schedules during dispatch.

Possible outcomes, probabilities, cost estimates and duration estimates must be derived from:

- The explicitly provided plan.
- Development data.
- Declared prior information.
- Current observable execution state.

Separate oracle comparisons may access complete model information, but only as evaluation references.

## 21. Scheduler intervention evidence

Every actual scheduling decision must be traceable.

Record:

```text
Decision identity
Timestamp
Worker identity
Observable information state
Available actions
Blocked actions
Speculative candidates
Estimated durations
Estimated charges
Remaining budget
Available resources
Applicable mathematical deductions
Conditioned separation deductions
Required acquisitions
Rejected actions
Selected actions
Decision rationale
Fallback status
Scheduler computation time
```

A practical claim about the new methodology requires evidence that it actually intervened.

Simply enabling a configuration flag is insufficient.

## 22. Fallback policy

When the proposed method cannot safely model or schedule the available task:

- Preserve the original task.
- Use an explicitly declared legal fallback.
- Continue execution where possible.
- Record the reason.
- Record that the final mathematical mechanism did not activate.

Recommended fallback:

```text
Ordinary resource-constrained ready-action parallel execution.
```

If no valid multi-action plan exists, use the normal legal sequential execution path.

Do not exclude fallback cases from the natural benchmark results.

---

# PART V — COMPUTATIONAL AND RESOURCE GOVERNANCE

## 23. Existing restrictions

The project has previously operated under restricted GPU and external-service allocations.

Verify the current authorized resource configuration.

Historical restrictions include:

- GPUs 0 and 1 may contain other users' workloads and must not be disturbed.
- GPU assignments for vision-language models and perception services must be verified before use.
- Reverse-image search has previously been disabled.
- Earlier external search allowances are not automatically renewed.
- Previous model-download authorization does not authorize new downloads.

Do not assume that a previous GPU or API allocation remains available.

## 24. Required resource preflight

Before any live execution, inspect:

- Available GPUs.
- Existing processes.
- GPU memory.
- Existing model-serving endpoints.
- Existing perception-tool services.
- CPU and RAM availability.
- Disk availability.
- Model checkpoints.
- Dataset availability.
- API configuration.
- Authorized external-service budgets.
- Existing environment overrides.

Do not start, stop, restart, or interfere with unrelated services.

Do not execute paid external calls without explicit authorization.

## 25. Dataset and model downloads

Prefer datasets and model checkpoints already available locally.

Provide separate preparation scripts for downloading missing public datasets or models.

Requirements:

- Print the proposed downloads.
- Estimate size where known.
- Respect dataset licenses and access requirements.
- Support local-cache reuse.
- Require explicit authorization before significant downloads.
- Do not download larger backbones merely to satisfy an optional experiment.

The implementation must remain useful even if only the currently available backbone and local visual tools can be used.

---

# PART VI — EXECUTION MODES

## 26. Distinct experimental execution modes

Support the following experimental execution modes.

### LIVE

Physical model calls and physical tool calls execute.

Measure actual end-to-end latency, tool execution, token consumption and resource usage.

### FIXED_PLAN_LIVE

A frozen action plan is executed using physical tools.

Different scheduling methods receive the same plan.

Used to isolate scheduling behavior.

### TRACE_REPLAY

Previously recorded durations, tool results and action structures are replayed under alternative scheduling decisions.

Replay results are not live execution measurements.

### EXACT_REFERENCE

An independently justified scheduling reference computes exact optima or certified intervals for supported mathematical models.

### FIXTURE_TEST

Deterministic test inputs or mocked services verify implementation correctness.

Fixture-test latency is not practical performance evidence.

Every output record must explicitly identify its execution mode.

## 27. No silent mode substitution

If a live benchmark cannot run:

- Return a clear unsupported or blocked status.
- Explain which service or dependency is missing.
- Provide the corresponding replay or fixture command if useful.

Never report replay results under a LIVE label.

Do not mix live and replay latency in a single aggregate.

---

# PART VII — BENCHMARK PREPARATION

## 28. Main-paper benchmark suite

Prepare the following six benchmark populations.

| Benchmark | Primary domain | Full target |
|---|---|---:|
| CountQA | Object counting | 50 |
| FREAK-MCQ | General visual reasoning | 50 |
| V* Bench | Fine-grained visual inspection | 50 |
| RealWorldQA | General visual understanding | 50 |
| SparBench-Tiny | Spatial perception | 50 |
| MMSI-Bench | Multi-image spatial reasoning | 50 |
| Total | | 300 |

Verify:

- Exact upstream dataset name.
- Available splits.
- Original sample counts.
- Image format.
- Question format.
- Answer format.
- Scoring protocol.
- Local availability.
- Dataset version.

The names and sample sizes above are proposed experimental targets.

Use the actual available supported datasets rather than silently assuming every loader works.

If a dataset is unavailable, document the issue and propose a clearly comparable substitution before the researcher launches the final campaign.

## 29. Supplementary benchmark suite

Prepare loaders and evaluation configurations for:

| Benchmark | Full target | Priority |
|---|---:|---|
| FSC-147 | 40 | P1 |
| FSCD-LVIS | 60 | P1 |
| ERQA | 40 | P1 |
| MindCube-Tiny | 40 | P1 |
| EmbSpatial-Bench | 40 | P1 |
| HallusionBench | 40 | P1 |
| FREAK-VQA | 40 | P1 |
| PixMoCount | 40 | P2 |
| ODinW-13-All | 130 balanced over domains | P2 |

Preserve dataset-specific evaluation semantics.

In particular:

- Counting benchmarks may use exact count accuracy, MAE or other official counting metrics.
- Localization benchmarks may use AP or other detection metrics.
- Grouped hallucination benchmarks require group-preserving sampling and evaluation.
- Open-ended VQA may require a documented judge.
- Multiple-choice datasets should use the original answer extraction and scoring protocol.
- Multi-image questions must retain all corresponding images.

A small sample of a detection dataset does not establish the official full-dataset AP.

Label sampled-subset scores accordingly.

## 30. Optional search-intensive benchmarks

Prepare, but do not automatically execute, the following additional experiment configurations.

| Benchmark | Proposed sample |
|---|---:|
| FVQA | 30 |
| RealX-Bench | 30 |
| MMSearch | 30 |
| MMSearch-Plus | 30 |
| BrowseComp-VL | 20 |

These workloads may require external search services or special retrieval capabilities.

Their execution must depend on:

- Actual tool availability.
- Explicit authorization.
- Verified remaining external budget.
- Correct upstream evaluation protocol.

A search-disabled run must not be described as a reproduction of the original web-enabled benchmark.

## 31. Dataset registry

Implement a centralized dataset registry.

For every dataset, record:

```text
Canonical benchmark name
Local dataset identifier
Upstream repository
Dataset version or revision
Split
Available sample count
Task category
Input modality
Image count per question
Answer format
Scorer
Required tools
External-service requirements
Grouping requirements
License or access limitations
Local cache location
Preparation status
```

Use the existing OpenVLHarness dataset interfaces where possible.

Do not implement duplicate inconsistent dataset loaders.

## 32. Deterministic sample manifests

Create reproducible sample manifests for:

```text
development
smoke
minor
full
conditional
ablation
budget
contention
robustness
backbone
```

The minor population should be a deterministic subset of the corresponding full population where appropriate.

Development examples must remain separate from confirmatory examples.

Use stable benchmark identities and dataset revisions.

Do not select examples using:

- Observed PARSEC-VL speedup.
- Whether the proposed scheduler wins.
- Whether the proposed scheduler answers correctly.
- Favorable final experimental results.

For the plan-enabled population, selection may use prospectively defined workload characteristics such as question category, image count, input resolution or expected tool requirements.

Document the selection procedure.

## 33. Development population

Prepare approximately 24 development questions across the core benchmark domains.

Use these for:

- Tool profiling.
- Prompt refinement.
- Plan-format validation.
- Duration estimation.
- Budget calibration.
- Resource configuration.
- Feasibility testing.

Do not repeatedly tune configurations on the final confirmatory population.

The present implementation assignment should run only the necessary one or two smoke examples, not the entire development campaign.

---

# PART VIII — SCHEDULING BASELINES

## 34. Required baseline registry

Implement or reuse the following scheduling and execution baselines.

| ID | Baseline | Description |
|---|---|---|
| B0 | Backbone only | Vision-language model without external tool calls |
| B1 | Original OpenVLHarness | Original single-agent harness execution |
| B2 | Multi-Agent Sequential | Multiple agents with serial physical tool dispatch |
| B3 | Multi-Agent Parallel | Execute independent ready actions concurrently |
| B4 | Critical-Path Scheduling | Prioritize actions affecting the estimated critical path |
| B5 | Eager Speculation | Execute eligible uncertain actions early within resource and budget limits |
| B6 | Budget-Aware Greedy | Rank speculative candidates using estimated usefulness, duration and cost |
| B7 | PARSEC-VL | Proposed information-, capacity- and budget-aware scheduling |

Use consistent public method identifiers.

## 35. B0 — Backbone-only baseline

Use the same backbone and benchmark input.

Disable external tools.

This establishes the underlying model's task-solving capability without the agent harness.

Do not artificially degrade the backbone prompt.

## 36. B1 — Original OpenVLHarness

Use the original single-agent harness configuration as closely as the current environment permits.

Preserve:

- Tool availability.
- Model configuration.
- Upstream prompts where applicable.
- Original scoring.
- Original tool-result handling.

Document deviations from the original implementation.

This comparison establishes the complete-system difference.

It does not isolate scheduling alone because the proposed system may use multiple workers.

## 37. B2 — Multi-Agent Sequential

Use the same coordinator and workers as PARSEC-VL.

Preserve:

- Worker assignments.
- Model prompts.
- Model settings.
- Memory semantics.
- Available tools.
- Budgets.

Restrict physical tool execution to the declared serial dispatch configuration.

Clearly distinguish serial tool dispatch from serial model inference.

This baseline isolates the benefit of concurrent tool execution.

## 38. B3 — Ordinary parallel execution

Execute all currently known necessary and independent ready actions subject to:

- Physical dependencies.
- Resource limits.
- Actual observable information.
- Budget limits.
- Guards and artifact availability.

Do not introduce speculative actions merely because they could potentially become useful.

This is an essential strong baseline.

## 39. B4 — Critical-path scheduling

Prioritize ready actions based on the estimated remaining critical path.

Use the same duration estimates available to PARSEC-VL.

Do not access actual future tool durations.

Support an ordinary dependency-aware comparator without the new conditioned information-acquisition reasoning.

## 40. B5 — Eager speculation

Permit early execution of currently legal candidate actions whose eventual usefulness remains uncertain.

Respect physical input readiness and guards.

Respect hard resource and expenditure caps.

Do not allow speculative execution to use an unavailable artifact or future tool result.

Record speculative purchases and whether their outputs were eventually adopted.

## 41. B6 — Budget-aware greedy

Implement a strong transparent greedy comparator.

Its priorities may use:

- Estimated usefulness probability.
- Expected time saving.
- Estimated duration.
- Irreversible charge.
- Remaining budget.
- Current resource availability.

Use development-set calibration or explicitly defined prior probabilities.

Do not tune the comparator using final test outcomes.

Document its scoring rule.

## 42. B7 — Full PARSEC-VL

The proposed method must use the practical integration of our completed research.

Where supported, incorporate:

- Information-aware necessary acquisitions.
- Necessary latest-start deductions.
- Deadline and budget reasoning.
- Protected future expenditure.
- Conditioned observation timing.
- Additional acquisition implications.
- Resource-aware candidate scheduling.
- Verified causal execution.

Record which components actually activate.

If some final theoretical components remain offline-only, document the distinction.

## 43. Baseline fairness

All matched scheduler comparisons must use identical:

```text
Benchmark examples
Backbone
Worker count
Agent prompts
Tools
Tool settings
Plan representation
Duration estimates
Charge definitions
Resource capacities
Budget caps
Deadline definitions
Decoding configuration
Evaluation scorer
```

The scheduling policy should be the principal changed variable.

Do not provide PARSEC-VL with extra information, stronger models or more generous resources.

---

# PART IX — EXPERIMENT E0: SYSTEM READINESS AND TOOL PROFILING

## 44. Scientific purpose

Establish that the system is correctly integrated and that scheduling parameters are grounded in actual tool behavior.

Priority: P0.

Paper placement: supplementary material, with essential configuration details in the main paper.

## 45. Tool profiling configurations

Prepare the following full profiling campaign.

| Tool | Full repetitions |
|---|---:|
| SAM 3 grounding or currently supported grounding backend | 30 |
| OCR | 30 |
| Depth estimation | 30 |
| Zoom and cropping | 30 |
| Camera trajectory estimation | 20, if available |
| Python computation | 20 |

Optional authorized search tools should have separate profiling configurations.

For every call, collect:

```text
Tool identity
Input identity
Input size
Resource pool
Queue-entry time
Actual start time
Completion time
Queueing duration
Service duration
Success or failure
Memory usage where available
Charge
Output artifact identity
Backend version
Warm or cold execution status
```

Distinguish warm steady-state performance from service startup and cold model initialization.

## 46. Profiling outputs

Generate:

```text
tool_profile.json
tool_profile.csv
tool_latency_summary.csv
tool_resource_mapping.json
duration_estimates.json
charge_configuration.json
system_readiness.json
system_readiness_report.md
```

Duration estimates should be calculated only from the designated profiling or development inputs.

The proposed scheduler must not receive future measured durations from confirmatory executions.

## 47. Smoke requirement

Physically execute at most one or two authorized representative examples per available tool family.

Use fixtures for additional interface validation.

Report unavailable tools separately.

## 48. Required script

```bash
python scripts/parsec_vl/experiments/exp00_system_profile.py \
    --mode smoke
```

Support `minor` and `full` modes and explicit live execution controls.

---

# PART X — EXPERIMENT E1: NATURAL END-TO-END AGENT EVALUATION

## 49. Scientific purpose

Determine whether PARSEC-VL improves actual naturally operating agentic visual reasoning systems.

Priority: P0.

Paper placement: main paper.

## 50. Experimental design

Use the six main-paper datasets.

Full mode:

```text
6 datasets
50 questions per dataset
300 distinct benchmark questions
4 principal execution methods
1,200 scheduled rollout configurations
```

Principal methods:

```text
B1 Original OpenVLHarness
B2 Multi-Agent Sequential
B3 Multi-Agent Parallel
B7 PARSEC-VL
```

Optional B0 and B4 configurations should also be available.

Minor mode:

```text
12 distinct questions total
Approximately 2 per dataset
4 principal methods
48 rollout configurations
```

Smoke mode:

```text
1–2 distinct questions
Selected principal methods
```

## 51. Natural execution protocol

Provide original images and questions.

Do not:

- Force tool calls.
- Supply manually constructed dependencies.
- Reveal possible hidden outcomes.
- Provide answers.
- Require complex parallel plans merely to activate the scheduler.

The natural agent is allowed to solve a question without tools.

If no scheduling opportunity exists, record that fact.

## 52. Required outputs

For every question and method:

- Original benchmark identity.
- Final answer.
- Official score.
- Correctness where applicable.
- End-to-end latency.
- Evidence-ready time.
- Physical resource-drain time.
- Number of agents.
- Model tokens.
- Tool-call count.
- Tool-call expenditure.
- Queueing time.
- Scheduling overhead.
- Speculative calls.
- Budget compliance.
- Deadline compliance.
- Scheduling intervention.
- Fallback status.
- Complete trace reference.

Report the overall population and the scheduler-active subset separately.

The scheduler-active subset is diagnostic and must not replace the full-population result.

## 53. Required script

```bash
python scripts/parsec_vl/experiments/exp01_natural_vqa.py \
    --mode minor \
    --methods B1,B2,B3,B7
```

Support individual dataset selection, model configuration, sample manifests and resuming incomplete executions.

---

# PART XI — EXPERIMENT E2: REAL-TOOL CONDITIONAL ACTION SCHEDULING

## 54. Scientific purpose

Evaluate the proposed mechanism on realistic multi-action agent investigations where meaningful scheduling opportunities exist.

Priority: P0.

Paper placement: main paper.

## 55. Full workload population

Prepare 48 investigations across four families.

| Family | Suggested sources | Cases |
|---|---|---:|
| Grounding and counting | CountQA, FSC-147 | 12 |
| Fine-grained inspection and OCR | V*, FREAK | 12 |
| Spatial and depth reasoning | SparBench, ERQA | 12 |
| Multi-image investigation | MMSI, MindCube | 12 |

Minor mode should contain twelve investigations, approximately three from each family.

## 56. Required workload structures

Include a balanced mixture of:

1. Independent parallel actions.
2. Observation-dependent actions.
3. Multiple possible conditional actions.
4. Binding irreversible budgets.
5. Competing shared-resource actions.
6. Resource-delayed observations.
7. Useful speculation.
8. Harmful or unnecessary speculation.
9. Tasks where waiting is preferable.
10. Tasks where no scheduling improvement is possible.

Include negative controls.

Do not construct every workload to favor PARSEC-VL.

## 57. Plan generation

Implement a reusable plan-generation pipeline.

A plan may contain:

```text
Action identity
Worker assignment
Tool name
Tool arguments
Required input artifacts
Dependencies
Observation-producing status
Conditional guard
Candidate outcome branches
Estimated duration
Estimated charge
Resource demand
Required or optional status
```

Distinguish:

```text
Agent-generated plan

Controlled benchmark-grounded plan

Human-authored diagnostic plan
```

Report these categories separately.

Agent-generated plans must not access the correct answer or future tool results.

Constructed plans must be identified as controlled workloads rather than natural agent behavior.

## 58. Frozen-plan comparison

For the strongest matched comparison, generate the plan once and provide the same valid plan to every scheduling method.

Keep the plan-generation cost.

Report:

- Execution-only latency.
- Planner-inclusive end-to-end latency.
- Plan-generation tokens.
- Plan validation and repair costs.

Do not provide free planning to the proposed method while charging baselines for it.

## 59. Comparison methods

Use:

```text
B2 Sequential
B3 Ready-action parallel
B5 Eager speculation
B6 Budget-aware greedy
B7 PARSEC-VL
```

Full mode:

```text
48 investigations × 5 methods = 240 rollouts
```

Minor mode:

```text
12 investigations × 5 methods = 60 rollouts
```

The physical tools must execute in FIXED_PLAN_LIVE mode.

Provide an additional replay mode for inexpensive controlled comparisons.

## 60. Model applicability

For each plan, determine whether it satisfies the assumptions of the supported mathematical model.

Record:

```text
EXACT_MODEL_SUPPORTED

FINITE_CAPACITY_NECESSARY_BOUNDS_SUPPORTED

APPROXIMATE_MODEL_ONLY

UNSUPPORTED_MATHEMATICAL_SCOPE

INVALID_PLAN
```

Do not claim an exact characterization for unsupported natural agent plans.

## 61. Required script

```bash
python scripts/parsec_vl/experiments/exp02_conditional_execution.py \
    --mode minor \
    --methods B2,B3,B5,B6,B7
```

Provide separate plan-generation and validation commands.

---

# PART XII — EXPERIMENT E3: METHODOLOGICAL ABLATIONS

## 62. Scientific purpose

Determine which components of PARSEC-VL are responsible for improvements.

Priority: P0.

Paper placement: main paper and detailed supplementary tables.

## 63. Required ablation variants

| ID | Variant | Changed component |
|---|---|---|
| A0 | Full PARSEC-VL | None |
| A1 | No parallel execution | Serial tool dispatch |
| A2 | No speculation | Wait for actions to become necessary |
| A3 | No information-aware acquisition reasoning | Remove structural acquisition deductions |
| A4 | No capacity-conditioned information reasoning | Use normalized information timing |
| A5 | No joint completion-cost reasoning | Prioritize latency while preserving hard caps |
| A6 | No critical-path prioritization | Remove critical-path priority where present |
| A7 | No additional feedback propagation | Single-pass necessary deductions |
| A8 | No generic scenario grouping | Remove X10-style guidance where used |
| A9 | No future-budget reservation | Controlled diagnostic only |

A0–A5 are the principal main-paper ablations.

A6–A9 are supplementary.

If a component is not actually used by the online implementation, mark the corresponding practical ablation as not applicable.

Do not create a fake ablation that changes a flag without affecting execution.

## 64. Safety restrictions for ablations

All principal live variants must retain:

- Hard budget caps.
- Physical resource constraints.
- Causal action eligibility.
- Artifact requirements.
- Guard correctness.

A9 may remove future-budget reservation while preserving the hard global cap.

This may intentionally expose inability to finish future mandatory work.

Run such diagnostics in replay or bounded local-credit settings.

Never authorize real expenditure beyond the user's approved budget.

## 65. Ablation population

Full mode:

```text
24 prospectively selected conditional investigations
6 principal variants
144 configurations
```

Reuse A0, A1 or A2 results from other experiments only when the complete configuration fingerprint is identical.

Minor mode:

```text
10–12 investigations
All principal variants
```

The supplementary ablation study may use the same population for A6–A9.

## 66. Required ablation verification

For each variant, establish:

- Which implementation component changed.
- Which components remained identical.
- Whether the changed component was reached.
- Whether the component could affect the selected workload.
- Whether scheduling decisions actually changed.

Report an ablation as inactive if no relevant opportunity occurred.

## 67. Required script

```bash
python scripts/parsec_vl/experiments/exp03_ablation.py \
    --mode minor \
    --variants A0,A1,A2,A3,A4,A5
```

Support running each individual ablation:

```bash
python scripts/parsec_vl/experiments/exp03_ablation.py \
    --mode minor \
    --variants A4
```

Provide a supplementary-ablation configuration for A6–A9.

---

# PART XIII — EXPERIMENT E4: BUDGET AND DEADLINE TRADE-OFF

## 68. Scientific purpose

Determine whether PARSEC-VL manages the trade-off among execution time, answer correctness and limited expenditure better than ordinary speculative scheduling.

Priority: P0.

Paper placement: main paper.

## 69. Budget calibration

Define three budget levels:

```text
TIGHT
MODERATE
LOOSE
```

Calibrate them using development tasks or a fixed declared non-speculative reference expenditure.

Do not use the hidden optimum of an individual confirmatory question to select its budget.

Preserve a distinction between:

- Actual monetary expenditure.
- Local tool credits.
- Token quotas.
- Per-worker quotas.
- Global tool-call limits.
- Renewable execution capacity.

Artificial tool credits are not actual dollars.

## 70. Budget experiment configurations

Use 24 selected conditional investigations.

Compare:

```text
B3 Ready-action parallel
B5 Eager speculation
B6 Budget-aware greedy
B7 PARSEC-VL
```

Full design:

```text
24 investigations × 4 methods × 3 budget levels
= 288 configurations before exact reuse
```

Minor mode:

```text
12 investigations
3 budget levels
4 methods
```

Support reducing the number of live operating points while retaining the complete replay sweep.

## 71. Deadline configurations

Also support three deadline levels:

```text
TIGHT_DEADLINE
MODERATE_DEADLINE
LOOSE_DEADLINE
```

Derive thresholds from development-set measurements and declared workload classes.

Avoid multiplying every budget, deadline and resource configuration unnecessarily.

Recommended:

- Main paper: three budgets at a fixed calibrated deadline.
- Supplement: three deadlines at a fixed representative budget.
- Optional joint budget-deadline grid in replay.

## 72. Principal outcome

Report:

```text
Correct answer within budget and deadline
```

Also report:

- Official benchmark score.
- Overall correctness.
- Completion time.
- Committed expenditure.
- Unused speculative expenditure.
- Budget-exhaustion failures.
- Deadline failures.
- Resource drain.
- Correct answers per unit expenditure.

A fast incorrect answer must not count as successful scheduling.

## 73. Required scripts

```bash
python scripts/parsec_vl/experiments/exp04_budget_tradeoff.py \
    --mode minor
```

```bash
python scripts/parsec_vl/experiments/exp04b_deadline_sensitivity.py \
    --mode minor
```

Prepare publication-quality budget-latency and deadline-success plots using actual result data only.

---

# PART XIV — EXPERIMENT E5: MATHEMATICAL AND AGENT-GROUNDED VALIDATION

## 74. Scientific purpose

Connect practical agent schedules to the completed theoretical research.

Priority: P0.

Paper placement: compact main-paper results, extensive supplement.

## 75. Reuse existing theoretical evidence

Load the final verified research artifacts.

Do not rerun the entire previous mathematical research campaign.

Preserve:

- Final theorem scope.
- Exact objective values.
- Confirmatory gap counts.
- Historical comparisons.
- External comparisons.
- Certificate verification dispositions.
- Independent reference statuses.

Generate a consolidated publication-ready summary of the retained evidence.

## 76. Agent-grounded action graphs

Extract approximately 24–48 valid action graphs from the plan-enabled workloads.

For each graph, record:

- Original benchmark question.
- Physical tool identities.
- Dependencies.
- Tool charges.
- Resource demands.
- Actual or estimated durations.
- Declared possible outcomes.
- Observation semantics.
- Supported theoretical assumptions.

A single recorded trajectory does not reveal unobserved counterfactual branches.

If constructing alternative outcomes is necessary, document how those branches were defined.

Distinguish:

```text
Directly observed action graph

Trace-grounded conditional model

Constructed controlled conditional model
```

## 77. Required comparisons

Where supported, compute:

- Sequential feasible objective.
- Parallel feasible objective.
- Critical-path feasible objective.
- Budget-aware greedy feasible objective.
- PARSEC-VL feasible objective.
- Certified scheduling lower bound.
- Independently exact original optimum.
- Remaining optimization gap.

For limited exact-reference problems, retain valid lower and upper endpoints.

Never interpret a timeout as exact optimality.

## 78. Lower-bound and upper-bound validation

Every feasible policy must satisfy the declared original execution semantics.

For a certified interval:

\[
L \leq OPT \leq U
\]

verify the mathematical source of L and the legal feasible schedule supporting U.

Report live latency separately from deterministic model objective values.

A deterministic replay optimum is not automatically a lower bound on stochastic live execution latency.

## 79. Required scripts

```bash
python scripts/parsec_vl/experiments/exp05_theory_validation.py \
    --mode minor
```

```bash
python scripts/parsec_vl/experiments/exp05b_agent_grounded_reference.py \
    --mode minor
```

The first script should summarize and verify retained evidence.

The second should evaluate newly extracted agent-grounded models.

---

# PART XV — EXPERIMENT E6: AGENT BEHAVIOR AND SCHEDULING APPLICABILITY

## 80. Scientific purpose

Determine how often the proposed scheduler has a meaningful opportunity to influence natural agent execution.

Priority: P0 for summary statistics, P1 for extensive analysis.

Paper placement: main-paper applicability summary and supplementary material.

## 81. Required measurements

Analyze existing E1 and E2 traces.

Measure:

- Tools per question.
- Distinct tool types.
- Agent actions per investigation.
- Number of valid action dependencies.
- Dependency graph depth.
- Independent ready actions.
- Conditional actions.
- Plan validity.
- Plan-generation failure rate.
- Scheduler intervention rate.
- Fallback rate.
- Speculative calls.
- Adopted speculative outputs.
- Unused speculative outputs.
- Resource blocking.
- Observation delay.
- Estimated versus actual execution time.
- Scheduling decision overhead.

Do not equate unused outputs with provably unnecessary work.

## 82. Applicability strata

Report results for:

```text
No-tool tasks

Single-tool tasks

Multi-tool sequential tasks

Parallel-ready tasks

Conditional-action tasks

Resource-contention tasks

Budget-constrained tasks

Unsupported mathematical models
```

These categories may overlap where appropriate.

Define them precisely.

## 83. Required script

```bash
python scripts/parsec_vl/experiments/exp06_behavior_analysis.py \
    --input-run <run-directory>
```

This should operate on recorded results without requiring new model calls.

---

# PART XVI — EXPERIMENT E7: AGENT SCALABILITY

## 84. Scientific purpose

Evaluate how the number of worker agents affects performance and scheduling overhead.

Priority: P1.

Paper placement: supplementary material.

## 85. Configurations

Support:

```text
1 worker
2 workers
3 workers
4 workers
```

The coordinator should be counted separately where applicable.

Principal full experiment:

```text
24 investigations
1, 2 and 4 workers
B3 and B7
144 configurations
```

The three-worker setting is an additional optional comparison.

Minor mode:

```text
12 investigations
1, 2 and 4 workers
B3 and B7
```

## 86. Fair resource comparison

Keep total computational capacity and global budgets fixed when isolating worker-count effects.

A four-worker configuration must not automatically receive four times the expenditure or GPU allocation.

Record actual coordination and model-inference overhead.

## 87. Required script

```bash
python scripts/parsec_vl/experiments/exp07_agent_scaling.py \
    --mode minor \
    --workers 1,2,4
```

---

# PART XVII — EXPERIMENT E8: SHARED-RESOURCE CONTENTION

## 88. Scientific purpose

Physically evaluate the final research mechanism concerning resource-delayed information and additional acquisitions.

Priority: P0 for a small principal demonstration; P1 for the complete sensitivity study.

Paper placement: main-paper case study and supplementary results.

## 89. Resource configurations

Support:

```text
C1: One concurrent demanding action

C2: Two concurrent actions where physically supported

C3: Existing safe maximum concurrency

C4: Dedicated versus shared observation-resource configuration
```

The exact resource configuration must match the available system.

Logical semaphore limits are not additional physical GPUs.

Distinguish imposed concurrency restrictions from actual measured GPU or service contention.

## 90. Workload population

Select approximately 24 conditional investigations containing:

- An information-producing action.
- Other resource-consuming work.
- A potentially necessary speculative action.
- A relevant deadline or expenditure trade-off.

Include controls where delaying an observation does not force additional work.

Minor mode should contain approximately twelve cases.

## 91. Principal comparisons

Compare:

```text
Ordinary parallel scheduling

Budget-aware speculation

PARSEC-VL without capacity-conditioned information reasoning

Full PARSEC-VL
```

Record the actual timeline.

## 92. Required mechanism evidence

For each relevant case, record:

```text
Normalized estimated observation availability

Actual observation start

Actual observation completion

Resource-induced queueing

Actual observable information availability

Necessary early acquisitions

Additional speculative calls

Budget expenditure

Final evidence readiness

Final answer time
```

A particularly useful output is a physical timeline showing how contention affects the availability of information and the scheduling decision.

Do not invent such a timeline if the mechanism does not occur.

## 93. Required script

```bash
python scripts/parsec_vl/experiments/exp08_resource_contention.py \
    --mode minor
```

---

# PART XVIII — EXPERIMENT E9: BACKBONE GENERALIZATION

## 94. Scientific purpose

Determine whether the proposed scheduling approach is tied to one particular vision-language backbone.

Priority: P1.

Paper placement: supplementary material.

## 95. Candidate backbones

Use currently available and authorized models.

Candidate configurations include:

```text
Qwen3-VL-8B-Instruct

Qwen2.5-VL-7B-Instruct

Qwen3-VL-32B-Instruct
```

Verify actual available checkpoints and serving configurations.

Do not download an unavailable large model without approval.

## 96. Evaluation population

Full mode:

```text
60 matched questions per additional available backbone

Original OpenVLHarness

Ordinary parallel execution

PARSEC-VL
```

Minor mode:

```text
10–12 matched questions per available backbone
```

Compare methods within the same backbone.

Cross-backbone latency comparisons must account for differences in model size and serving resources.

## 97. Required script

```bash
python scripts/parsec_vl/experiments/exp09_backbone_generalization.py \
    --mode minor \
    --models <available-model-identifiers>
```

If only one backbone is available, return a clear blocked disposition for the cross-backbone study.

---

# PART XIX — EXPERIMENT E10: BROADER BENCHMARK EVALUATION

## 98. Scientific purpose

Assess generalization across additional visual reasoning domains.

Priority: P1.

Paper placement: supplementary material.

## 99. Principal methods

Use:

```text
B1 Original OpenVLHarness
B3 Ordinary parallel multi-agent execution
B7 PARSEC-VL
```

Avoid repeating all expensive ablation variants on every supplementary dataset.

## 100. Required dataset-specific reporting

Report each dataset independently.

Do not average incompatible measures such as:

- Accuracy.
- Mean absolute counting error.
- Detection AP.
- Grouped hallucination scores.

Provide a clearly defined normalized aggregate only when mathematically justified.

## 101. Required scripts

```bash
python scripts/parsec_vl/experiments/exp10_extended_benchmarks.py \
    --mode minor
```

```bash
python scripts/parsec_vl/experiments/exp10b_search_benchmarks.py \
    --mode minor \
    --plan-only
```

The search script must require explicit authorization before physical external calls.

---

# PART XX — EXPERIMENT E11: ROBUSTNESS AND FAILURE ANALYSIS

## 102. Scientific purpose

Evaluate how scheduling decisions behave when execution assumptions are imperfect.

Priority: P1.

Paper placement: supplementary material.

## 103. Required perturbations

| ID | Perturbation |
|---|---|
| R0 | Unmodified execution |
| R1 | Moderate tool-latency increase |
| R2 | Larger tool-latency increase |
| R3 | Observation arrives later than estimated |
| R4 | Tool returns a controlled failure |
| R5 | Incorrect speculative usefulness prediction |
| R6 | Reduced renewable capacity |
| R7 | Invalid or incomplete action plan |
| R8 | Insufficient irreversible budget |
| R9 | Artifact unavailable or adoption rejected |

Use replay or controlled fault injection where appropriate.

Do not damage shared backend services to simulate failures.

## 104. Workload population

Prepare approximately 24 representative investigations in full mode.

Use approximately twelve in minor mode.

Include:

- Ordinary parallel baseline.
- Budget-aware greedy.
- Full PARSEC-VL.

Use one-factor-at-a-time perturbations initially.

Do not automatically create an enormous Cartesian product of all failures.

## 105. Required outcomes

Record:

- Recovery success.
- Final answer quality.
- Deadline violations.
- Budget violations.
- Replanning events.
- Fallback behavior.
- Invalid dispatch prevention.
- Additional speculative expenditure.
- Failed action charges.
- Retry charges.
- Execution termination.

## 106. Required script

```bash
python scripts/parsec_vl/experiments/exp11_robustness.py \
    --mode minor
```

Clearly distinguish injected delays and controlled failures from naturally observed backend behavior.

---

# PART XXI — EXPERIMENT E12: EXTERNAL METHOD COMPARISONS

## 107. Scientific purpose

Provide additional comparisons against relevant existing agent execution strategies.

Priority: P2.

Paper placement: supplementary material.

## 108. Candidate external approaches

Investigate feasible comparisons with:

- LLMCompiler-style dependency-aware execution.
- Speculative Actions-style execution.
- OctoTools.
- Visual Sketchpad.
- Other relevant agent planning and execution frameworks.

Prioritize adapted scheduling strategies within the matched PARSEC-VL harness.

A complete external framework reproduction is optional and may be expensive.

Do not call an adapted comparator an exact reproduction of the original method.

## 109. Required provenance

For every external comparator, document:

```text
Original paper
Original repository
Implementation source
Adapted versus original implementation
Supported features
Tool differences
Model differences
Budget differences
Resource differences
Evaluation limitations
```

## 110. Required script

```bash
python scripts/parsec_vl/experiments/exp12_external_comparators.py \
    --mode minor
```

Unavailable external methods should receive an explicit unsupported disposition.

Do not fabricate comparator outputs.

---

# PART XXII — EXPERIMENT E13: REPEATED SEEDS AND FULL-DATASET EXPANSION

## 111. Scientific purpose

Assess repeatability and uncertainty across stochastic agent executions.

Priority: P1 for a small balanced repeated-seed study; P2 for full-dataset expansion.

Paper placement: supplementary material.

## 112. Repeated-seed design

Support at least three declared seeds.

Example:

```text
42
43
44
```

Use the same seed configuration across matched methods where supported.

Document whether the serving backend guarantees deterministic seed behavior.

A seed does not eliminate all GPU, service or network nondeterminism.

Recommended design:

- Repeat a balanced subset of the main evaluation.
- Preserve the same question identities.
- Report within-question and between-seed variation.
- Keep raw results for every seed.

## 113. Full-dataset expansion

Provide an optional configuration for complete evaluation of compact available benchmarks such as V* Bench or ERQA.

Do not automatically execute this expansion.

Print the number of requested examples and expected rollout configurations before execution.

## 114. Required scripts

```bash
python scripts/parsec_vl/experiments/exp13_multiseed.py \
    --mode minor \
    --seeds 42,43,44
```

```bash
python scripts/parsec_vl/experiments/exp13b_full_dataset.py \
    --dataset vstar \
    --plan-only
```

---

# PART XXIII — ADDITIONAL REVIEWER-ORIENTED CONTROLS

## 115. Scheduler-overhead comparison

Implement a supporting experiment that compares:

- Scheduling computation time.
- Actual tool-service time.
- Queueing time.
- Model-inference time.
- Plan-generation time.
- End-to-end execution time.

A scheduler may improve a tool execution schedule while making the entire agent slower because of its own overhead.

Report both tool-level and complete-system performance.

## 116. Model-estimation error

Evaluate the effect of imperfect:

- Tool-duration predictions.
- Action usefulness probabilities.
- Conditional requirement predictions.
- Resource-demand estimates.

Do not use actual future confirmatory tool durations for online scheduling.

In replay, compare:

```text
Development-estimated durations

Perturbed estimates

Oracle actual durations
```

Label the last configuration explicitly as an oracle comparator.

## 117. Equal-budget controls

When comparing one versus multiple agents, ensure that performance is not explained solely by allowing additional total model tokens or tool expenditure.

Where feasible, include:

- Matched total tool-call budget.
- Matched total irreversible credits.
- Matched token limit.
- Matched resource capacity.

## 118. Cache and execution-order controls

Control:

- Tool-result caches.
- Model caches.
- Image preprocessing caches.
- Artifact reuse.
- Warm versus cold services.
- Backend startup.
- Experiment ordering.

Use reproducibly randomized or counterbalanced method order.

Do not run all baseline methods cold and all proposed methods warm.

Do not share test-instance tool results between independent live methods unless the experiment is explicitly defined as cached execution.

## 119. No-favorable-case filtering

Preserve every attempted benchmark record.

This includes:

- Correct answers.
- Incorrect answers.
- No-tool tasks.
- Invalid plans.
- Scheduler fallbacks.
- Timeouts.
- Failed tool calls.
- Budget exhaustion.
- Unsupported mathematical models.

Do not calculate primary performance using only successful or scheduler-active examples.

## 120. Reviewer question-to-evidence matrix

Generate a document mapping scientific questions to experiments.

Include at least:

| Reviewer concern | Required evidence |
|---|---|
| Is the final method actually integrated? | E0 and scheduling decision traces |
| Does it help real agents? | E1 |
| Is it more than ordinary parallelism? | E2 and E3 |
| Does information-aware reasoning matter? | A3 and A4 |
| Does it preserve answer quality? | E1 and E2 |
| Does it manage budgets? | E4 |
| Does resource contention matter? | E8 |
| Are the assumptions realistic? | E0, E5 and E6 |
| What happens when estimates are wrong? | E11 |
| Does it scale with workers? | E7 |
| Is it model-specific? | E9 |
| Does it generalize across tasks? | E10 |
| How close is it to optimal? | E5 |
| Are speedups offset by overhead? | E0, E1 and E7 |
| Were favorable examples selected? | Frozen sampling manifests |
| Can results be reproduced? | Complete run manifests and scripts |

---

# PART XXIV — METRICS AND SCORING

## 121. Primary practical metrics

For applicable question-answering experiments, report:

```text
Official benchmark score

Correct-answer rate

Budget-compliant completion rate

Deadline-compliant completion rate

Correct-within-budget rate

Correct-within-deadline rate

Joint success rate
```

Define joint success as:

\[
\text{correct answer}
\;\land\;
\text{budget respected}
\;\land\;
\text{deadline respected}.
\]

Use the actual measured outcome, not a predicted success flag.

For datasets that do not provide binary correctness, define the appropriate success criterion before evaluation.

Do not invent binary correctness from detection AP.

## 122. Timing metrics

Record:

- Full end-to-end latency.
- Time to final answer.
- Evidence-ready time.
- Resource-drain time.
- Tool queueing time.
- Tool service time.
- Model inference time.
- Coordinator overhead.
- Plan-generation time.
- Scheduler decision time.
- Retry time.

Use monotonic timestamps.

Measure actual overlapping execution rather than summing tool durations and presenting the sum as elapsed wall-clock time.

Report:

```text
Mean
Median
Standard deviation
Interquartile range
P90
P95
Maximum
Timeout rate
```

For unfinished tasks, preserve observed elapsed time and explicit censoring or timeout status.

Do not discard timeouts from latency reporting.

## 123. Cost metrics

Record:

- Total model input tokens.
- Total model output tokens.
- Coordinator tokens.
- Worker tokens.
- Planning tokens.
- Physical tool calls.
- Failed tool calls.
- Retried tool calls.
- Speculative tool calls.
- Actual billed expenditure, when applicable.
- Declared local tool credits.
- Per-worker committed expenditure.
- Global committed expenditure.
- Unused speculative expenditure.

Distinguish:

```text
Estimated cost

Reserved cost

Committed cost

Billed cost

Local experimental credits
```

Do not combine these without a documented conversion.

## 124. Efficiency metrics

Report:

- Speedup against each applicable baseline.
- Absolute latency reduction.
- Relative latency reduction.
- Tool-call reduction.
- Expenditure reduction.
- Correct answers per unit cost.
- Joint-success improvement.
- Scheduler-overhead fraction.
- Useful concurrency.

For paired speedup, use matched question identities.

Document whether the reported aggregate is a ratio of aggregate times, a median paired ratio, or a geometric mean.

## 125. Scheduling-theory metrics

Where supported, report:

- Certified lower bound.
- Feasible upper bound.
- Original exact optimum.
- Absolute optimization gap.
- Relative optimization gap.
- Number of necessary acquisitions.
- Additional resource-induced acquisitions.
- Number of strengthened start windows.
- Number of strengthened information-separation bounds.
- Deadline infeasibility detections.
- Budget infeasibility detections.
- Certificate-generation time.
- Certificate-verification time.

Never combine these into a practical speedup measurement.

---

# PART XXV — STATISTICAL EVALUATION

## 126. Paired experimental analysis

Use the same example identities across methods.

Compute paired differences in:

- Answer score.
- End-to-end latency.
- Expenditure.
- Joint success.
- Tool-call count.

Report:

- Number of matched records.
- Number of unmatched records.
- Wins.
- Ties.
- Losses.
- Mean or median paired differences.
- Paired confidence intervals.

## 127. Confidence intervals

Implement reproducible paired bootstrap confidence intervals.

Use a declared number of resamples and random seed.

Respect grouped datasets.

For repeated seeds, avoid treating every seed-question combination as an independent question.

Use a suitable grouped or hierarchical resampling procedure.

## 128. Answer-quality interpretation

Do not interpret a statistically nonsignificant difference as proof that answer quality is identical.

If the paper intends to claim noninferiority:

- Define the noninferiority margin prospectively.
- Report uncertainty.
- State whether the evaluated sample size supports that claim.

Minor-mode results are pilot evidence and may not support strong statistical conclusions.

## 129. Population reporting

Report both:

```text
All attempted examples

Supported and successfully evaluated examples
```

Also provide diagnostic subsets.

Every subset result must display its denominator.

Do not replace the full population with a favorable subset.

---

# PART XXVI — IMPLEMENTATION ORGANIZATION

## 130. Suggested experimental architecture

Use the existing repository conventions where possible.

A suitable additive package organization is:

```text
openvlharness/
    parsec_vl/
        experiments/
            __init__.py

            config.py
            environment.py
            registry.py

            datasets.py
            sampling.py
            scoring.py

            agent_adapter.py
            scheduler_adapter.py
            scheduler_registry.py
            plan_schema.py
            plan_validation.py

            budget_accounting.py
            resource_accounting.py
            execution_trace.py

            runner.py
            checkpoints.py
            run_identity.py
            result_schema.py

            metrics.py
            statistics.py
            reporting.py
            figures.py
            tables.py

            system_profile.py
            natural_vqa.py
            conditional_execution.py
            ablation.py
            budget_tradeoff.py
            theory_validation.py
            behavior_analysis.py
            agent_scaling.py
            resource_contention.py
            backbone_generalization.py
            extended_benchmarks.py
            robustness.py
            external_comparators.py
            multiseed.py
```

This structure is a suggestion.

Do not duplicate existing modules unnecessarily.

Individual executable scripts should be thin entry points sharing common experimental infrastructure.

## 131. Required individual Python scripts

Provide at least the following scripts, using equivalent repository-conventional paths if necessary.

```text
scripts/parsec_vl/experiments/

    prepare_datasets.py
    prepare_manifests.py
    preflight.py

    exp00_system_profile.py

    exp01_natural_vqa.py

    exp02_generate_plans.py
    exp02_validate_plans.py
    exp02_conditional_execution.py

    exp03_ablation.py

    exp04_budget_tradeoff.py
    exp04b_deadline_sensitivity.py

    exp05_theory_validation.py
    exp05b_agent_grounded_reference.py

    exp06_behavior_analysis.py

    exp07_agent_scaling.py

    exp08_resource_contention.py

    exp09_backbone_generalization.py

    exp10_extended_benchmarks.py
    exp10b_search_benchmarks.py

    exp11_robustness.py

    exp12_external_comparators.py

    exp13_multiseed.py
    exp13b_full_dataset.py

    aggregate_results.py
    generate_tables.py
    generate_figures.py
    generate_reports.py
    audit_results.py

    run_all_main_paper.py
    run_all_supplementary.py
```

Every required script must have a working `--help` interface.

Do not provide placeholder scripts that only print what they would do.

A blocked external dependency may prevent execution, but the implementation must accurately identify the blocker.

## 132. Configuration files

Provide centralized experiment configuration files.

Suggested structure:

```text
configs/parsec_vl/experiments/

    common.yaml
    models.yaml
    tools.yaml
    datasets.yaml
    budgets.yaml
    resources.yaml

    baselines.yaml
    ablations.yaml

    smoke.yaml
    minor.yaml
    full.yaml

    main_paper.yaml
    supplementary.yaml

    search_optional.yaml
    external_optional.yaml
```

Use the repository's existing configuration format if preferable.

Configuration changes must be reflected in run fingerprints.

---

# PART XXVII — TWO MASTER EXPERIMENT RUNNERS

## 133. Main-paper master runner

Implement:

```text
scripts/parsec_vl/experiments/run_all_main_paper.py
```

It should orchestrate:

```text
Preflight

E0 System readiness and required profiling

E1 Natural end-to-end evaluation

E2 Plan-enabled real-tool execution

E3 Principal ablations

E4 Budget trade-off

E5 Theoretical and agent-grounded validation

E6 Essential applicability analysis

E8 Principal resource-contention demonstration

Result aggregation

Statistical analysis

Main-paper tables

Main-paper figures

Main-paper experimental report

Scientific result audit
```

It must reuse identical completed configurations when scientifically valid.

It must not rerun the same full-method rollout merely because it appears in both E2 and E3.

## 134. Supplementary-material master runner

Implement:

```text
scripts/parsec_vl/experiments/run_all_supplementary.py
```

It should orchestrate:

```text
Extended E0 profiling summaries

Detailed E6 agent behavior analysis

Supplementary E3 ablations

E4b deadline sensitivity

E7 agent scalability

Extended E8 resource contention

E9 backbone generalization

E10 supplementary benchmarks

E11 robustness

E12 optional external comparators

E13 repeated seeds and optional full-dataset expansion

Complete mathematical evidence summaries

Supplementary tables

Supplementary figures

Supplementary experimental report

Scientific result audit
```

Search-intensive experiments and unavailable external comparators should not execute automatically.

Support explicitly enabling them.

## 135. Required master-runner commands

Main-paper smoke:

```bash
python scripts/parsec_vl/experiments/run_all_main_paper.py \
    --mode smoke
```

Main-paper minor:

```bash
python scripts/parsec_vl/experiments/run_all_main_paper.py \
    --mode minor \
    --execute
```

Main-paper full:

```bash
python scripts/parsec_vl/experiments/run_all_main_paper.py \
    --mode full \
    --execute
```

Supplementary smoke:

```bash
python scripts/parsec_vl/experiments/run_all_supplementary.py \
    --mode smoke
```

Supplementary minor:

```bash
python scripts/parsec_vl/experiments/run_all_supplementary.py \
    --mode minor \
    --execute
```

Supplementary full:

```bash
python scripts/parsec_vl/experiments/run_all_supplementary.py \
    --mode full \
    --execute
```

These commands define the desired interface.

If implementation conventions require different argument names, document the exact working alternatives.

## 136. Common master-runner options

Support equivalent options for:

```text
--mode smoke|minor|full

--execute

--plan-only

--output-dir

--run-id

--resume

--main-run

--experiments

--skip-experiments

--priority

--datasets

--samples-per-dataset

--methods

--variants

--models

--workers

--seeds

--execution-mode

--max-wall-seconds

--per-task-timeout

--max-workers

--strict

--include-optional

--allow-external-search
```

The external-search flag must not bypass the configured authorization and budget checks.

Do not provide options that have no implementation effect.

## 137. Execution planning

Before launching a campaign, print:

```text
Selected experiments
Selected datasets
Distinct example identities
Number of methods
Number of ablation configurations
Number of budget configurations
Number of deadline configurations
Number of seeds
Number of new rollouts
Number of reused rollouts
Expected model calls where estimable
Expected tool calls where estimable
Available resource configuration
External-service requirements
Output directory
```

Provide approximate runtime and resource estimates only when grounded in profiling evidence.

Do not promise an unsupported exact duration.

## 138. Priority-based execution

Allow the researcher to select:

```text
P0 only

P0 and P1

All available priorities
```

Complete P0 experiments before spending resources on P2 extensions.

If the global campaign budget is reached:

- Preserve completed results.
- Mark remaining jobs as not executed.
- Produce a partial report.
- Support resuming the remaining jobs.

---

# PART XXVIII — RESULT STORAGE AND RUN IDENTITIES

## 139. Required output hierarchy

Create separate versioned practical experiment outputs.

For example:

```text
outputs/parsec_vl/icaps2027-agentic-experiments/

    <run-id>/

        starting_state.json
        environment.json
        resolved_config.yaml

        experiment_manifest.json
        sample_manifest.json
        source_identity.json

        run_summary.json
        execution_plan.json

        main/
        supplementary/

        raw/
        traces/
        predictions/
        certificates/
        checkpoints/
        logs/

        tables/
        figures/
        statistics/

        reports/
        audits/

        MAIN_PAPER_RESULTS.md
        SUPPLEMENTARY_RESULTS.md
        REPRODUCIBILITY.md
        VERIFICATION.md
```

Do not overwrite completed runs by default.

## 140. Per-experiment output structure

Each experiment should create its own directory.

Example:

```text
E01_natural_vqa/

    config.yaml
    manifest.json

    raw_results.jsonl
    results.csv

    predictions.jsonl
    execution_traces/

    summary.json
    metrics_by_dataset.csv
    metrics_by_method.csv

    paired_comparisons.csv
    confidence_intervals.json

    figures/
    tables/

    failures.jsonl
    checkpoints/

    REPORT.md
    VERIFICATION.md
```

Every experiment must be independently understandable without running the other experiments.

## 141. Required per-example schema

Every attempted example should produce a structured record containing:

```text
Experiment identity
Run identity
Execution mode
Dataset identity
Dataset revision
Question identity
Population identity
Method
Ablation variant
Backbone
Worker count
Seed
Budget configuration
Deadline configuration
Resource configuration
Plan identity
Model fingerprint
Tool configuration fingerprint
Scheduler configuration fingerprint
Execution status
Final answer
Official score
Correctness where applicable
Timing metrics
Cost metrics
Resource metrics
Scheduling metrics
Fallback status
Failure reason
Trace location
Certificate location
```

Keep exact rational optimization values where applicable.

Do not silently convert them to imprecise floating-point values for correctness comparisons.

## 142. Status definitions

Use explicit dispositions such as:

```text
COMPLETED

COMPLETED_INCORRECT

COMPLETED_WITH_FALLBACK

PARTIAL

TIMEOUT

BUDGET_EXHAUSTED

TOOL_ERROR

MODEL_ERROR

INVALID_PLAN

UNSUPPORTED_DATASET

UNSUPPORTED_MODEL

UNSUPPORTED_THEORETICAL_SCOPE

MISSING_DEPENDENCY

AUTHORIZATION_REQUIRED

SKIPPED_BY_PRIORITY

NOT_EXECUTED
```

Use separate fields for correctness and completion status where necessary.

Do not treat all non-completed executions as missing data.

---

# PART XXIX — CHECKPOINTING AND RESUME

## 143. Atomic result persistence

Write a result record immediately after every completed or failed rollout.

Use atomic persistence for checkpoint files.

An interrupted experiment must not lose all previously completed results.

## 144. Compatible resume

Resume only when the following match:

- Source or approved compatible source identity.
- Dataset revision.
- Sample manifest.
- Model configuration.
- Prompt configuration.
- Scheduling method.
- Ablation configuration.
- Resource configuration.
- Budget configuration.
- Deadline configuration.
- Seed.
- Execution mode.

Do not silently merge results generated under incompatible configurations.

If a configuration changes, create a new run or explicitly version the affected component.

## 145. Exact result reuse

Permit reuse only for genuinely identical experimental configurations.

For example, a full-method result from E2 may also serve as A0 in E3 if every relevant configuration field matches.

Record:

```text
REUSED_FROM

Original run identity

Original example identity

Original configuration fingerprint
```

Do not count reused executions as new independent experiments.

---

# PART XXX — AUTOMATIC REPORT GENERATION

## 146. Mandatory report after every run

This is a principal requirement.

After every experiment invocation, generate a report automatically.

Do not require the researcher to manually interpret hundreds of JSON records.

The report must be generated for:

- Completed runs.
- Minor runs.
- Smoke runs.
- Partially completed runs.
- Runs containing errors or unsupported cases.

## 147. Required per-experiment report contents

Every `REPORT.md` should include:

### A. Experiment identity

- Experiment name.
- Research question.
- Run mode.
- Execution mode.
- Run identity.
- Source fingerprint.

### B. Configuration

- Datasets.
- Sample sizes.
- Methods.
- Models.
- Workers.
- Budgets.
- Deadlines.
- Resources.
- Seeds.

### C. Coverage

- Attempted.
- Completed.
- Correct.
- Incorrect.
- Timed out.
- Failed.
- Unsupported.
- Not executed.

### D. Principal results

- Official scores.
- Latency.
- Expenditure.
- Joint success.
- Resource utilization.
- Relevant scheduling metrics.

### E. Matched comparisons

- Baseline differences.
- Speedup.
- Expenditure changes.
- Confidence intervals.
- Wins, ties and losses.

### F. Methodological interpretation

Explain what the observed data supports.

Identify whether the proposed mechanism actually activated.

### G. Negative results

Report regressions, unchanged outcomes, fallback cases and failure modes.

### H. Limitations

Explain sample-size limitations, unavailable services and unsupported claims.

### I. Publication-ready findings

Provide a concise factual summary suitable for the researcher to use when writing the paper.

### J. Reproduction commands

Provide the exact command used and the command required to reproduce it.

## 148. Publication-ready result statements

Generate a separate file:

```text
PAPER_FINDINGS.md
```

For each experiment, include statements in the following format.

```text
Research question:

Evaluated population:

Comparison:

Observed effect:

Exact denominator:

Uncertainty:

Mechanism-specific evidence:

Negative finding:

Permitted scientific claim:

Unsupported interpretation:
```

Do not automatically generate optimistic claims.

If no benefit is observed, state that directly.

## 149. Example permitted result wording

If actual results support it, a report may state:

> On 300 paired benchmark questions, PARSEC-VL reduced median end-to-end latency by X relative to ordinary parallel execution while achieving Y benchmark score.

It may not state such a conclusion until those values exist.

Do not fabricate numbers for unfinished experiments.

## 150. Partial report behavior

If an experiment is interrupted:

- Generate summaries from available records.
- Report the attempted and completed denominators.
- Identify missing configurations.
- Mark all incomplete comparisons.
- Preserve resume information.

Do not silently present partial coverage as a complete experiment.

---

# PART XXXI — TABLES AND FIGURES FOR THE MAIN PAPER

## 151. Main-paper Table 1: natural benchmark performance

Generate a compact table containing:

```text
Dataset

Official score

End-to-end latency

Joint success

Tool-call expenditure
```

Compare:

```text
Original OpenVLHarness

Multi-Agent Sequential

Ordinary Parallel

PARSEC-VL
```

If a single table becomes excessively wide, generate separate quality and efficiency tables.

Provide LaTeX-ready versions.

## 152. Main-paper Table 2: conditional scheduling comparison

Compare:

```text
Sequential

Ready-action parallel

Eager speculation

Budget-aware greedy

PARSEC-VL
```

Report:

- Answer quality.
- Median completion time.
- Expenditure.
- Joint success.
- Scheduling overhead.

Provide per-family detailed results in the supplement.

## 153. Main-paper Table 3: methodological ablation

Compare A0–A5.

Report:

- Correctness or official score.
- Latency.
- Expenditure.
- Joint success.
- Scheduler activation.

Identify whether the new information-aware and capacity-aware components contribute measurable differences.

## 154. Main-paper Figure 1: budget trade-off

Generate actual-data plots showing:

- Completion time versus available budget.
- Joint success versus available budget.
- Expenditure versus available budget.

Show uncertainty where supported.

Do not draw hypothetical favorable curves in the final result figures.

## 155. Main-paper Figure 2: practical execution timeline

Generate a timeline from one actual relevant investigation.

Include:

```text
Agent identity

Tool identity

Action start

Action completion

Resource occupancy

Observation availability

Speculative action dispatch

Final evidence readiness
```

Show matched baseline and PARSEC-VL timelines where available.

Choose the case using a documented criterion, such as the preregistered representative contention workload.

Do not use a constructed favorable case without labeling it.

## 156. Main-paper theoretical summary

Generate a compact table containing the retained X7–X11 results.

Preserve the correct interpretation:

```text
X7:
Capacity-conditioned acquisition implications.

X9:
Full structural relaxation.

X11:
Structural relaxation combined with generic scenario grouping.
```

Do not describe X7 as an ordinary capacity-free baseline.

Also provide the new agent-grounded exact-reference comparison where available.

---

# PART XXXII — SUPPLEMENTARY TABLES AND FIGURES

## 157. Required supplementary exhibits

Prepare:

1. Dataset inventory.
2. Sample identity manifests.
3. Tool latency distributions.
4. Per-tool resource mapping.
5. Complete natural benchmark results.
6. Per-family conditional execution results.
7. Extended ablation results.
8. Budget sensitivity.
9. Deadline sensitivity.
10. Agent-count scaling.
11. Resource-capacity sensitivity.
12. Dedicated versus shared observation-resource comparison.
13. Backbone generalization.
14. Extended benchmark results.
15. Authorized search benchmark results.
16. Robustness and failure results.
17. Repeated-seed variability.
18. Scheduler-overhead analysis.
19. Natural tool-use distribution.
20. Scheduling intervention frequency.
21. Speculative action adoption.
22. Estimated versus actual duration analysis.
23. Original physical reference results.
24. Certified interval distributions.
25. Historical and external scheduling evidence.
26. Failure and unsupported-case inventories.
27. Statistical comparison summaries.

## 158. Figure and table formats

Produce:

```text
CSV

JSON

Markdown

LaTeX

PDF

PNG
```

Use vector PDF or SVG outputs where suitable for paper figures.

Ensure:

- Readable fonts.
- Clear units.
- Consistent method naming.
- Distinguishable line styles and colors.
- Error bars where appropriate.
- Accurate denominators.
- Clear execution-mode labels.

Do not require a graphical desktop environment to generate figures.

Support headless execution.

---

# PART XXXIII — FINAL AGGREGATE REPORTS

## 159. Main-paper aggregate report

The main runner should automatically generate:

```text
MAIN_PAPER_RESULTS.md
```

Its structure should follow the intended paper's experimental section.

### Research question 1

Does PARSEC-VL help natural agent execution?

### Research question 2

Does it improve realistic conditional tool scheduling?

### Research question 3

Which scheduling components matter?

### Research question 4

How does it manage budget and deadline trade-offs?

### Research question 5

How close are its scheduling results to independently verified limits?

For each question, summarize:

- Experimental setup.
- Actual evidence.
- Principal comparison.
- Statistical uncertainty.
- Negative findings.
- Relevant table and figure paths.
- Defensible paper wording.

## 160. Supplementary aggregate report

Generate:

```text
SUPPLEMENTARY_RESULTS.md
```

Include:

- Complete supporting experiments.
- Extended benchmark results.
- Additional ablations.
- Sensitivity analyses.
- Scaling.
- Backbone generalization.
- Robustness.
- Statistical methods.
- Full mathematical evidence.
- Reproduction.
- Limitations.

## 161. Automatic paper-ready results index

Generate:

```text
PAPER_RESULTS_INDEX.md
```

For every proposed manuscript table, figure and result statement, link the local artifact path and its underlying raw evidence.

This should help the researcher write the final paper without manually searching through experiment outputs.

Example:

```text
Main Table 1:
tables/main_natural_performance.tex

Raw evidence:
E01_natural_vqa/raw_results.jsonl

Statistical analysis:
E01_natural_vqa/paired_comparisons.csv

Interpretation:
E01_natural_vqa/PAPER_FINDINGS.md
```

---

# PART XXXIV — INDEPENDENT EXPERIMENTAL AUDIT

## 162. Required audit script

Implement:

```text
scripts/parsec_vl/experiments/audit_results.py
```

The audit must inspect actual result records.

It should verify:

- Source identities.
- Sample identities.
- Configuration consistency.
- Matched comparisons.
- Budget accounting.
- Resource accounting.
- Trace completeness.
- Timing consistency.
- Answer scoring.
- Result aggregation.
- Denominator correctness.
- Missing-record dispositions.
- Exact-reference scope.
- Figure and table data correspondence.

Do not implement an audit that merely checks stored `passed=true` fields.

## 163. Budget audit

Verify:

- Charges are recorded exactly once per committed physical identity.
- Retries are charged according to the declared contract.
- Failed calls are not silently free when a charge was incurred.
- Global caps are respected.
- Per-agent caps are respected.
- Speculative expenditure is included.
- Reserved cost and billed cost are distinguished.

## 164. Resource and causality audit

Verify:

- Actions execute only when physically ready.
- Required artifacts exist.
- Resource occupancy does not exceed declared capacity.
- Conditional actions do not use future information.
- Speculative calls are legal before dispatch.
- Evidence adoption occurs only after availability.
- Final answers do not consume unavailable future tool outputs.

## 165. Timing audit

Verify:

- Queue entry precedes start.
- Start precedes completion.
- Evidence adoption follows tool completion.
- End-to-end completion is consistently defined.
- Resource-drain time is separately reported.
- Overlapping tool execution is represented correctly.
- Timeout records retain observed elapsed time.

## 166. Methodological audit

Verify that:

- Baselines use matched inputs.
- Ablation components actually change.
- Full PARSEC-VL invokes the intended mechanism.
- Unsupported cases are not mislabeled as exact.
- Live and replay results are not mixed.
- Pilot and smoke results are not treated as confirmatory evidence.
- Generic scenario-group contributions are not misattributed to the new structural mechanism.

---

# PART XXXV — REQUIRED PERMANENT TESTS

## 167. Test categories

Add targeted tests for:

### Dataset preparation

- Stable sample identity.
- Deterministic sample manifests.
- Minor subset consistency.
- Group-preserving sampling.
- Correct answer extraction.
- Dataset-specific scoring.

### Execution

- Natural agent execution.
- Single-tool execution.
- Multi-tool parallel execution.
- Conditional action eligibility.
- Artifact readiness.
- Scheduler fallback.
- Tool failure.
- Timeout.

### Budget and resources

- Exact charge accounting.
- Speculative expenditure.
- Failed-call expenditure.
- Global caps.
- Per-agent caps.
- Renewable concurrency limits.

### Scheduling integration

- Proposed method activation.
- Information-aware acquisition deductions.
- Conditioned observation timing.
- Necessary acquisition changes.
- Valid candidate schedule selection.
- Unsupported model fallback.
- No future-information leakage.

### Ablations

- Serial dispatch.
- Speculation disabled.
- Information-aware component disabled.
- Capacity-conditioned component disabled.
- Joint objective disabled.

### Experimental infrastructure

- Run fingerprints.
- Atomic checkpointing.
- Resume compatibility.
- Partial result persistence.
- Exact configuration reuse.
- JSON and CSV serialization.
- Statistical aggregation.
- Table generation.
- Figure generation.
- Report generation.
- Main runner.
- Supplementary runner.

## 168. Test execution restriction

Run the relevant targeted experimental tests.

Do not launch the full expensive empirical campaign as part of the test suite.

If appropriate, run existing PARSEC-VL regression tests to verify integration compatibility.

Report the exact commands and outcomes.

---

# PART XXXVI — PRIORITY-BASED EXPERIMENT CAMPAIGN

## 169. P0 — Mandatory main-paper experiments

The full implementation must support:

```text
E0 System readiness and tool profiling

E1 Natural end-to-end evaluation

E2 Real-tool conditional scheduling

E3 Principal ablations

E4 Budget and deadline trade-off

E5 Theoretical and agent-grounded validation

E6 Essential applicability analysis

E8 Principal resource-contention demonstration
```

If the researcher has limited execution time, these should be run first.

## 170. P1 — Important supplementary experiments

Implement:

```text
Extended behavior analysis

Extended methodological ablations

Deadline sensitivity

Agent scalability

Extended resource contention

Backbone generalization

Broader local benchmark evaluation

Robustness

Repeated-seed subset
```

## 171. P2 — Optional expansion

Implement where feasible:

```text
Authorized search-intensive workloads

External framework reproductions

Larger backbone evaluation

Full-dataset expansion

Large multi-seed campaigns
```

P2 work must not block P0 implementation.

## 172. Planned full campaign scale

The principal full campaign has approximately:

| Experiment | Configurations |
|---|---:|
| Natural end-to-end | 1,200 |
| Conditional live execution | 240 |
| Principal ablation | 144 |
| Budget sensitivity | 288 |

The raw total is 1,872 configurations before reuse and before adding profiling, contention and supporting experiments.

The actual number of newly executed rollouts depends on identical configuration reuse.

Earlier planning estimated approximately 1,752 rollouts after selected reuse. Do not hard-code that estimate as a measured run count.

The master runner must compute the actual execution plan.

## 173. Minor campaign scale

Use approximately twelve distinct identities per applicable experiment population.

The number of rollout configurations will be greater than twelve because every example may be evaluated with several methods, ablations or budget settings.

The runner must clearly report the difference between:

```text
Distinct questions

Distinct investigation plans

Method configurations

Physical agent rollouts

Reused results
```

---

# PART XXXVII — SMOKE-TEST REQUIREMENTS

## 174. Required verification sequence

Before delivery:

1. Verify repository imports.
2. Verify configuration loading.
3. Verify dataset registry.
4. Load one or two actual available benchmark examples.
5. Verify scoring.
6. Verify baseline registration.
7. Verify the practical scheduling adapter.
8. Verify one natural execution.
9. Verify one conditional execution.
10. Verify representative ablation behavior.
11. Verify budget configurations.
12. Verify resource constraints.
13. Verify recorded execution traces.
14. Verify result persistence.
15. Verify resume.
16. Verify statistics.
17. Verify automatic reports.
18. Verify table and figure generation.
19. Verify main-paper master runner.
20. Verify supplementary master runner.

Where live services are unavailable, use explicit offline fixtures and report the remaining live verification requirement.

## 175. Smoke-test examples

Choose at most two principal physical examples.

Prefer:

- One ordinary naturally executed visual reasoning task.
- One meaningful conditional multi-action investigation.

Reuse these examples for testing the supported scheduling modes where practical.

Do not run every expensive method, model, perturbation and budget combination physically.

Use replay or fixture tests for broader interface coverage.

## 176. Smoke-test acceptance

For each experiment script, record:

```text
Script exists

Help interface works

Configuration loads

Dataset preparation works or blocker identified

One- or two-example execution works where authorized

Result schema valid

Checkpoint written

Report generated

Figures generated where applicable

Audit disposition

Remaining limitation
```

A successful import is not sufficient evidence that live execution works.

Distinguish:

```text
IMPLEMENTED_AND_LIVE_SMOKE_VERIFIED

IMPLEMENTED_AND_REPLAY_VERIFIED

IMPLEMENTED_AND_FIXTURE_VERIFIED

IMPLEMENTED_BUT_EXTERNAL_DEPENDENCY_BLOCKED

PARTIALLY_IMPLEMENTED

NOT_IMPLEMENTED
```

---

# PART XXXVIII — REQUIRED DOCUMENTATION

## 177. Documentation directory

Create an additive experimental documentation directory.

For example:

```text
docs/icaps2027/agentic_experiments/

    EXPERIMENT_DESIGN.md

    SYSTEM_INTEGRATION.md
    SCHEDULER_METHODS.md
    ABLATION_DEFINITIONS.md

    DATASET_REGISTRY.md
    SAMPLING_PROTOCOL.md
    SCORING_PROTOCOL.md

    BUDGET_ACCOUNTING.md
    RESOURCE_CONFIGURATION.md

    MAIN_PAPER_EXPERIMENTS.md
    SUPPLEMENTARY_EXPERIMENTS.md

    RESULT_SCHEMA.md
    REPORTING_PROTOCOL.md
    STATISTICAL_PROTOCOL.md

    EXPERIMENT_COMMANDS.md
    REPRODUCIBILITY.md

    SMOKE_TEST_REPORT.md
    IMPLEMENTATION_STATUS.md
    LIMITATIONS.md

    FINAL_RESEARCHER_HANDOFF.md
```

Principal implementation report:

```text
docs/ICAPS2027_AGENTIC_EXPERIMENT_IMPLEMENTATION_REPORT.md
```

## 178. Quick-start documentation

Provide a concise quick-start guide.

The researcher should be able to:

1. Inspect available hardware and tools.
2. Prepare available datasets.
3. Generate sample manifests.
4. Run one smoke experiment.
5. Run one minor experiment.
6. Run the main-paper minor campaign.
7. Run the main-paper full campaign.
8. Run the supplementary minor campaign.
9. Run the supplementary full campaign.
10. Resume an interrupted run.
11. Generate a report from existing results.
12. Locate paper-ready tables and figures.

Use actual tested commands.

---

# PART XXXIX — REQUIRED FINAL USER-RUNNABLE COMMANDS

## 179. Provide an exact command catalog

Return actual commands for:

### Preparation

- Environment inspection.
- Dataset preparation.
- Model and tool availability.
- Sample manifest creation.
- Experiment-plan preview.

### Main experiments

- E0 system profiling.
- E1 natural VQA.
- E2 plan generation.
- E2 plan validation.
- E2 conditional execution.
- E3 all principal ablations.
- E3 each individual ablation.
- E4 budget trade-off.
- E4b deadline sensitivity.
- E5 theoretical validation.
- E5b agent-grounded reference.
- E6 behavior analysis.
- E8 resource-contention case study.

### Supplementary experiments

- E7 agent scaling.
- Extended E8 contention.
- E9 backbone generalization.
- E10 additional benchmarks.
- E10b authorized search benchmarks.
- E11 robustness.
- E12 external comparators.
- E13 repeated seeds.
- E13b full-dataset expansion.

### Reporting

- Aggregate results.
- Generate tables.
- Generate figures.
- Generate reports.
- Audit results.

### Master execution

- Main-paper smoke.
- Main-paper minor.
- Main-paper full.
- Supplementary smoke.
- Supplementary minor.
- Supplementary full.
- Resume main paper.
- Resume supplementary material.

Every individual experiment must have minor and full command examples.

Do not invent commands that do not exist.

---

# PART XL — REQUIRED FINAL IMPLEMENTATION REPORT

## 180. Report structure

Return a detailed report containing:

### A. Executive implementation summary

What was implemented and what remains blocked.

### B. Repository starting state

Branch, commit, source identity and preserved files.

### C. OpenVLHarness compatibility

Inherited functionality, supported tools and benchmark interfaces.

### D. Practical scheduling integration

How the final methodology influences actual agent decisions.

### E. Experiment inventory

All implemented main-paper and supplementary experiments.

### F. Baselines

Exact definitions and implementation paths.

### G. Ablations

Exact component changes and verified activation.

### H. Dataset support

Available, missing and externally restricted datasets.

### I. Execution modes

Smoke, minor, full, live, replay, exact reference and fixture.

### J. Reporting infrastructure

Raw results, automatic reports, statistics, tables and figures.

### K. Smoke testing

Actual examples, services used, commands, results and limitations.

### L. Scientific verification

Budget, causality, resource and methodology checks.

### M. Computational planning

Estimated campaign size and resource requirements grounded in actual available information.

### N. Main-paper master runner

Exact commands and expected output locations.

### O. Supplementary master runner

Exact commands and expected output locations.

### P. Researcher handoff

Recommended experiment execution order.

### Q. Remaining issues

Missing models, datasets, services, permissions and unsupported capabilities.

## 181. Required implementation-status table

For every experiment, provide:

| Experiment | Priority | Individual script | Minor mode | Full mode | Smoke status | Live verified | Report generated | Blocker |
|---|---|---|---|---|---|---|---|---|

Populate using actual evidence.

Do not mark an experiment complete solely because its intended configuration was written.

## 182. Required scientific-readiness table

For every principal paper claim, state which future experiment would support it.

Example:

| Intended claim | Required experiment | Evidence currently available |
|---|---|---|
| Improves natural agent efficiency | E1 | Pending full execution |
| Improves conditional scheduling | E2 | Smoke only |
| Information-aware method contributes | E3 | Implementation verified |
| Better budget–latency trade-off | E4 | Pending |
| Near-optimal agent-grounded scheduling | E5 | Pending |
| Handles contention | E8 | Smoke or pending |

Do not present unexecuted full experiments as completed findings.

---

# PART XLI — REQUIRED STRUCTURED COMPLETION SUMMARY

## 183. Final completion format

Provide at least the following structured summary.

```text
OVERALL IMPLEMENTATION STATUS:

REPOSITORY STARTING STATE VERIFIED:
PREVIOUS RESEARCH PRESERVED:
OPENVLHARNESS COMPATIBILITY VERIFIED:

PRACTICAL SCHEDULER INTEGRATION:
FINAL MATHEMATICAL METHOD CONNECTED:
ONLINE COMPONENTS:
OFFLINE-ONLY COMPONENTS:
SCHEDULER FALLBACK:
SCHEDULER INTERVENTION LOGGING:

LOCAL MODEL AVAILABILITY:
LOCAL TOOL AVAILABILITY:
GPU AUTHORIZATION:
EXTERNAL-SERVICE AUTHORIZATION:

DATASET REGISTRY:
MAIN DATASETS READY:
SUPPLEMENTARY DATASETS READY:
BLOCKED DATASETS:
DETERMINISTIC SAMPLE MANIFESTS:

BASELINE B0:
BASELINE B1:
BASELINE B2:
BASELINE B3:
BASELINE B4:
BASELINE B5:
BASELINE B6:
BASELINE B7:

ABLATION A0:
ABLATION A1:
ABLATION A2:
ABLATION A3:
ABLATION A4:
ABLATION A5:
ABLATION A6:
ABLATION A7:
ABLATION A8:
ABLATION A9:

E0 SYSTEM PROFILING:
E1 NATURAL EVALUATION:
E2 CONDITIONAL EXECUTION:
E3 ABLATIONS:
E4 BUDGET TRADE-OFF:
E4B DEADLINE SENSITIVITY:
E5 THEORY VALIDATION:
E5B AGENT-GROUNDED REFERENCE:
E6 BEHAVIOR ANALYSIS:
E7 AGENT SCALING:
E8 RESOURCE CONTENTION:
E9 BACKBONE GENERALIZATION:
E10 EXTENDED BENCHMARKS:
E10B SEARCH BENCHMARKS:
E11 ROBUSTNESS:
E12 EXTERNAL COMPARATORS:
E13 MULTISEED:
E13B FULL-DATASET EXPANSION:

SMOKE MODE:
MINOR MODE:
FULL MODE:

MAIN-PAPER MASTER RUNNER:
SUPPLEMENTARY MASTER RUNNER:

INDIVIDUAL EXPERIMENT SCRIPTS:
CHECKPOINTING:
RESUME:
CONFIGURATION FINGERPRINTS:
EXACT RESULT REUSE:

RAW RESULT STORAGE:
EXECUTION TRACE STORAGE:
BUDGET ACCOUNTING:
RESOURCE ACCOUNTING:
OFFICIAL SCORING:

PAIRED STATISTICAL ANALYSIS:
CONFIDENCE INTERVALS:
AUTOMATIC EXPERIMENT REPORTS:
MAIN-PAPER REPORT:
SUPPLEMENTARY REPORT:
PAPER-READY TABLES:
PAPER-READY FIGURES:

SCIENTIFIC RESULT AUDIT:
TARGETED TESTS:
LIVE SMOKE EXAMPLES:
REPLAY SMOKE EXAMPLES:
FIXTURE TESTS:

FULL EXPERIMENT CAMPAIGN EXECUTED:
MINOR EXPERIMENT CAMPAIGN EXECUTED:

KNOWN LIMITATIONS:
REMAINING AUTHORIZATION REQUIREMENTS:
REMAINING RESEARCHER ACTIONS:

RECOMMENDED FIRST COMMAND:

MAIN-PAPER MINOR COMMAND:
MAIN-PAPER FULL COMMAND:

SUPPLEMENTARY MINOR COMMAND:
SUPPLEMENTARY FULL COMMAND:

RESUME COMMAND:

OUTPUT LOCATION:
DOCUMENTATION LOCATION:
```

The full experimental campaign should remain unexecuted unless the researcher separately authorizes it.

---

# PART XLII — FINAL ACCEPTANCE GATES

## 184. Gate A — Practical system integration

Pass only if:

- The agent coordinator and workers are identified.
- Actual tool actions are represented.
- The proposed scheduler influences real scheduling decisions where supported.
- Fallbacks are explicitly recorded.
- No unsupported exactness is claimed.

## 185. Gate B — Experimental implementation

Pass only if:

- Required experiment scripts exist.
- Each script has a functional interface.
- Main and supplementary runners work.
- Smoke, minor and full configurations are defined.
- Baselines and ablations are meaningfully distinct.

External-service blockers may remain, but must be reported accurately.

## 186. Gate C — Scientific fairness

Pass only if:

- Matched comparisons use the same inputs.
- Baselines receive equivalent information.
- Budgets and resources are controlled.
- Ground-truth leakage is prevented.
- Natural and controlled workloads remain separate.
- Live and replay results remain separate.

## 187. Gate D — Result persistence

Pass only if:

- Every attempted task produces a result disposition.
- Completed results survive interruptions.
- Resume checks configuration identity.
- Failures are retained.
- Exact result reuse is documented.

## 188. Gate E — Reporting

Pass only if:

- Each experiment automatically generates a report.
- Partial reports work.
- Tables and figures derive from actual raw data.
- Publication-ready summaries identify limitations.
- No unexecuted result is presented as observed evidence.

## 189. Gate F — Smoke verification

Pass only if the relevant implementation has been verified at its declared execution level.

Report live, replay and fixture verification separately.

A fixture pass cannot be reported as successful physical agent execution.

## 190. Gate G — Resource governance

Pass only if:

- No unauthorized paid calls occur.
- No unrelated GPU workload is disturbed.
- No unauthorized model download occurs.
- No full campaign is launched accidentally.
- Frozen previous research remains unchanged.

---

# PART XLIII — FINAL SCIENTIFIC RESPONSIBILITY

## 191. What success means

The objective is not to demonstrate favorable experimental results during this implementation assignment.

The objective is to deliver reliable experimental infrastructure that the researcher can execute afterward.

Success means that the researcher receives:

- A practical agentic system that actually incorporates the intended scheduling methodology.
- Diverse official benchmark configurations.
- Real-tool conditional workloads.
- Strong fair baselines.
- Meaningful ablation studies.
- Budget and deadline sensitivity.
- Agent and resource scaling.
- Robustness and generalization experiments.
- Connection to existing mathematical guarantees.
- Individual executable Python scripts.
- A complete main-paper master runner.
- A complete supplementary master runner.
- Full and minor execution modes.
- Smoke-test verification.
- Automatic scientific reports.
- Publication-ready raw data, tables and figures.
- Reliable checkpointing and resuming.
- A precise explanation of all remaining blockers.

## 192. Do not overstate implementation success

Do not claim:

- A practical speedup before the full execution is performed.
- Comparable accuracy from only one or two examples.
- A successful ablation whose component never activated.
- Mathematical exactness outside the supported model.
- Successful live execution from a replay.
- Generalization to a model that was not evaluated.
- Improvement on a dataset that was unavailable.
- Complete experimental results from a smoke run.

## 193. Scientific interpretation of possible negative results

The final framework must remain useful even if:

- Natural agents rarely generate useful parallel plans.
- Ordinary parallel execution outperforms the proposed method.
- Speculation wastes resources.
- Scheduling overhead reduces end-to-end performance.
- Mathematical deductions rarely activate.
- Answer quality changes.
- Certain datasets are incompatible.
- Larger models cannot be executed.
- Some theoretical scheduling assumptions do not apply to natural workloads.

These are scientifically meaningful outcomes.

Do not hide them.

The paper should explain where and why the methodology works.

## 194. Final assignment

Implement the complete experimental infrastructure described above.

First inspect and reuse the existing repository. Then establish the practical integration of the final PARSEC-VL scheduling methodology.

Implement every principal and supporting experiment, the matched baselines, all meaningful ablations, the benchmark registry, deterministic sampling, metrics, statistics, result storage, automatic reports, and publication exhibits.

Provide one individual Python entry point for every experiment.

Provide two master Python scripts:

```text
run_all_main_paper.py

run_all_supplementary.py
```

Both master runners must support smoke, minor and full modes.

Minor mode should use approximately ten to twelve distinct examples per relevant population.

Full mode should use the complete declared experimental configurations.

Run only one or two representative examples for implementation smoke testing, subject to actual resource authorization.

Do not execute the complete minor or full experimental campaign yourself.

After each invocation, ensure that results and an understandable scientific report are saved automatically.

At the conclusion, provide a complete implementation report, exact executable command catalog, smoke-test evidence, directory inventory, remaining blockers, and a clear researcher handoff.

The ultimate goal is to enable a scientifically defensible practical experimental evaluation of PARSEC-VL as an intelligent multi-agent visual reasoning and tool-scheduling system for the intended ICAPS 2027 long paper.

Begin implementation now, but stop after implementation and small-scale verification.