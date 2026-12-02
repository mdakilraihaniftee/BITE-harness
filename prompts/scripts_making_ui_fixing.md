# PARSEC-VL — Five Advisor-Ready Demonstrations with Verified Execution and Interactive Methodology Comparison

## 1. Your role and objective

You are a senior AI systems engineer, parallel-computing researcher, software verification engineer, and visualization developer working on the existing PARSEC-VL project.

Repository:

`/home/ai5377/BITE-harness`

Expected branch:

`proj654`

The project is approaching an advisor presentation.

The user needs five carefully selected, technically meaningful, successful examples that demonstrate the main research contributions through the existing Investigation Studio.

Your task is to select, execute, evaluate, verify, and package these examples into simple, reliable demonstration scripts.

The examples should preferably involve complex, multi-step visual investigations with useful intermediate findings, actual visual evidence, tool dependencies, and meaningful reasoning decisions.

The advisor should be able to understand what PARSEC-VL contributes simply by observing the actual investigations and comparing execution methodologies in the UI.

Do not merely provide suggested commands.

**Execute and verify the demonstration commands before delivering them.**

If the existing runtime or visualization has problems that prevent a clear and accurate demonstration, investigate and fix those problems.

---

# 2. Project context

PARSEC-VL stands for Parallel Adaptive Reasoning with Speculative Execution and Constrained Tool Budgets.

It extends OpenVLHarness:

- Paper: https://arxiv.org/pdf/2610.26860
- Repository: https://github.com/uclanlp/OpenVLHarness

The project combines three main parallel-computing mechanisms:

1. Dependency-aware parallel tool scheduling.
2. Multicore Monte Carlo plan evaluation.
3. Budget-aware fixed and selective speculative execution.

The system also supports multiple worker agents, a coordinator, shared resource management, isolated evidence, and an interactive Investigation Studio.

The current implementation preserves the following execution modes:

| Mode | Methodology |
|---|---|
| OFF | Original harness execution without the PARSEC scheduler |
| E0 | Sequential FIFO scheduling |
| E1 | Parallel FIFO scheduling |
| E2 | Critical-path-aware scheduling |
| E3 | Plan evaluation without speculation |
| E4 | Fixed-width speculative execution |
| E5 | Selective budget-aware speculation |

E5 supports three performance profiles:

- `baseline`
- `optimized`
- `further`

Inspect the actual source to verify their effective configurations.

Do not change their established meanings.

---

# 3. Current research results that the demonstration should communicate

The project has already established the following controlled performance results:

| Contribution | Previously measured result |
|---|---|
| Independent waiting-task scheduling | 28.48× speedup at 32 scheduler workers |
| CPU-bound Monte Carlo evaluation | Approximately 12× speedup at 16 warm CPU processes |
| Fixed visual-tool dependency graph | Approximately 1.30–1.31× tool-span speedup |
| Initial E5 optimization | 14.2–19.2% lower four-worker fixture latency |
| Further E5 optimization | 7.0–8.1% lower one-worker parallel fixture latency |
| Dependency-ready execution | Grounding-to-crop enqueue delay reduced from 424 ms to 1.7 ms |
| Corresponding answer-ready latency | 724 ms reduced to 680 ms |

These results are from different experiments and must not be combined into one overall speedup.

The project also established that speculation can improve latency when useful fallback work is likely and spare resources exist, but can waste computation under inaccurate estimates or tight resource limits.

## Current real-model evidence

The latest benchmark integration produced:

- 33 verified benchmark configurations.
- 182 completed and evaluated main-suite investigations.
- 181 distinct questions.
- 226 total new real investigations, including multi-worker and policy comparisons.
- 910 passing Python tests.
- 451 passing subtests.
- 3,936 reported passing browser checks across the recorded suites.
- 28 passing full-verifier stages.

However:

**The model did not declare any multi-action plans during the 226 new real investigations. No speculative work was started.**

The only observed tool concurrency in that collection came from multiple workers.

An earlier explicitly prompted real sign-reading investigation did generate a valid parallel action plan, execute four physical tool calls with two overlapping interval pairs, and correctly answer `EXIT 42`.

This historical investigation is particularly valuable for the advisor demonstration.

Do not conceal the natural plan-adoption limitation.

The demonstration must distinguish what the implemented runtime can do from what the model naturally chooses to do.

---

# 4. Primary deliverables

Produce the following:

1. Five individually runnable demonstration scripts.
2. One unified advisor demonstration launcher.
3. A verified methodology-selection interface.
4. Recorded replay artifacts for every selected example.
5. Working live execution for each example wherever the required services are available and authorized.
6. Side-by-side methodology comparisons.
7. A clear explanation of which project contribution each example demonstrates.
8. Verified Studio screenshots.
9. A short advisor demonstration guide.
10. A final engineering report containing actual execution and browser-verification evidence.

Do not stop after implementing a menu or creating five untested shell scripts.

---

# PART I — DISCOVER AND SELECT THE BEST EXAMPLES

# 5. Inspect existing investigations before choosing new ones

First inspect the repository, historical experiments, and previously recorded benchmark investigations.

Start with:

```bash
pwd
git status --short
git branch --show-current
git rev-parse HEAD
```

Inspect:

```text
docs/REPORT.md
docs/PERFORMANCE_OPTIMIZATION.md
docs/BENCHMARKS.md

scripts/benchmark_demo.py
scripts/advisor_demo.sh
scripts/run_studio_dataset_task.py
scripts/run_studio_dataset_task.sh
scripts/run_with_live_studio.py
scripts/parsec.py

openvlharness/parsec_vl/
openvlharness/multi_agent/
openvlharness/studio/
```

The latest benchmark results reportedly exist under:

```text
outputs/parsec_vl/benchmarks/bm654/
outputs/parsec_vl/benchmarks/comparison/
```

The previous continuation results exist under:

```text
outputs/parsec_vl/phase2_continuation_delivery_20261127/
```

Historical real parallel-plan verification reportedly exists under:

```text
outputs/parsec_vl/verification/20261119T162246Z_mfkkwz0n/
```

Locate the actual saved real sign investigation that answered `EXIT 42`.

Verify its provenance, tool calls, action plan, dependencies, and execution intervals.

These paths are historical references. Confirm their existence before using them.

Do not invent missing artifacts.

---

# 6. Rank candidate investigations using actual evidence

Do not select examples only because their final answers are correct.

A successful direct answer with no tool use may be a poor demonstration of this project.

Prefer examples containing:

- Several meaningful investigation steps.
- Correct final answers or strong official task-specific evaluation results.
- Actual intermediate evidence.
- Multiple distinct tool capabilities.
- Correct grounding and crop transformations.
- Meaningful dependencies.
- Independent operations.
- Actual overlapping execution intervals.
- Alternative investigation strategies.
- Worker cooperation.
- Resource waiting or budget tradeoffs.
- Visually understandable progress toward the final answer.

Avoid examples that:

- Produce a correct answer accidentally with unsupported evidence.
- Generate long but repetitive investigations.
- Contain many failed tool requests without useful recovery.
- Take excessive time without providing meaningful intermediate progress.
- Produce invalid visual artifacts.
- Have incorrect final answers despite apparently successful tool execution.

The complexity of an example should be measured by useful investigation work, not simply the number of model requests.

## Candidate selection matrix

Create a table for promising existing investigations containing:

```text
Benchmark
Official sample ID
Final prediction
Evaluation result
Worker count
Model requests
Physical tool calls
Distinct capabilities
Meaningful investigation steps
Declared action plans
Dependency edges
Executed overlapping pairs
Speculative operations
Available visual artifacts
Answer-ready latency
Resource-drained latency
Service requirements
Demonstration suitability
```

Use actual recorded values.

Document why the final five examples were selected.

Because these examples are deliberately selected for presentation quality, classify them as curated demonstrations, not representative held-out evaluation evidence.

---

# 7. Select exactly five principal demonstrations

The five demonstrations should collectively cover the project's contributions rather than repeat the same methodology.

The categories below are preferred targets. Select the actual benchmark rows and recordings after inspecting their evidence.

## Demo 1 — Visual perception and dependency-aware execution

Preferred investigation:

A complex visual question requiring several operations, such as:

```text
Original-image OCR
        parallel with
Visual grounding
        ↓
Zoom into detected region
        ↓
OCR on the crop
        ↓
Final answer
```

The historical real `EXIT 42` sign investigation is a strong candidate.

### Required demonstration content

Show:

- Original input image.
- Actual grounding result.
- Correct bounding box.
- Derived crop.
- OCR output.
- Declared action plan, where present.
- DAG dependency edges.
- Actual overlapping tool intervals.
- Correct final answer.

Compare sequential execution of the same declared plan against parallel execution.

Where supported, demonstrate the `further` profile's dependency-ready behavior.

The advisor must be able to see that:

- Independent operations overlap.
- Dependent operations wait for their actual inputs.
- Early crop execution can remove unnecessary serialization.
- Evidence provenance remains correct.

Do not require an equal-duration theoretical speedup if the actual tool durations differ.

## Demo 2 — Complex visual search and deep research

Select a successful existing investigation from a benchmark such as:

- MMSearch.
- RealX-Bench.
- BrowseComp-VL.
- FVQA.
- InfoSeek.
- Another verified search benchmark.

Prefer an example requiring multiple useful retrieval and verification steps.

### Required demonstration content

Show actual:

- Initial visual question.
- Search queries.
- Retrieved sources.
- Webpage visits.
- Visual observations.
- Intermediate findings.
- Evidence verification.
- Final answer and evaluation.

Prefer a two-worker investigation with genuinely overlapping remote search requests if it has a successful final outcome.

The advisor should understand why independent remote requests can overlap more easily than operations competing for one local GPU service.

Clearly distinguish worker-level concurrency from declared-plan concurrency.

Do not invent search results or citations.

## Demo 3 — Multi-image spatial reasoning

Select a successful example from:

- MMSI-Bench.
- ERQA.
- EmbSpatial-Bench.
- SparBench.
- MindCube.

Prefer an investigation involving multiple images and several meaningful tools, such as:

- Visual grounding.
- Depth estimation.
- Camera trajectory estimation.
- Zoom.
- Numerical computation.

### Required demonstration content

Show:

- All input images in the correct order.
- Per-image grounding evidence.
- Actual depth or trajectory artifacts where generated.
- Intermediate spatial measurements.
- Relevant numerical calculations.
- Dependent operations.
- Actual worker findings.
- Final evaluated answer.

The advisor should understand why some spatial operations can overlap while other calculations must wait for previous evidence.

Do not create artificial depth maps or spatial measurements to make the presentation more attractive.

## Demo 4 — Parallel planning and speculative execution

Select an existing successful conditional investigation, or create a clearly labeled controlled demonstration using the existing fixture infrastructure.

The preferred structure is:

```text
Primary investigation:
    Direct OCR or another inexpensive operation

Alternative investigation:
    Grounding → Zoom → Crop OCR
```

The demonstration should show an alternative being evaluated and, where justified, started before the primary investigation finishes.

### Required methodology comparisons

- E3: no speculation.
- E4: fixed speculation.
- E5: selective speculation.
- E5 further: optimized selective speculation.

Show:

- Candidate plans.
- Monte Carlo evaluation.
- Selected planning backend.
- Planning duration.
- Rollouts.
- Candidate scores.
- Remaining budget.
- Speculative task admission.
- Branch adoption.
- Pruned or unused work.
- Answer-ready latency.
- Resource-drained latency.

Include a useful negative control showing why speculation should sometimes be avoided.

If one investigation cannot show both adoption and pruning, provide a selectable secondary scenario inside this same demonstration.

### Important limitation

The latest natural real investigations did not exercise speculation.

If no successful genuine real-model speculation example exists, use a deterministic FIXTURE demonstration.

Label it clearly as a controlled execution experiment.

Do not describe a scripted plan as naturally generated by Qwen.

## Demo 5 — Complete multi-agent investigation and resource management

Select a complex successful benchmark investigation involving two or more worker agents.

Prefer an example where:

- Workers have distinguishable responsibilities.
- Workers collect complementary evidence.
- Actual intermediate findings are meaningful.
- The coordinator integrates the evidence.
- At least some tool operations overlap.
- Shared resources or coordination introduce measurable waiting.

### Required demonstration content

Show:

- Coordinator assignments.
- Worker investigations.
- Memory observations.
- Peer communication when enabled.
- Worker evidence.
- Coordinator revisions.
- Final synthesis.
- Resource occupancy.
- Queue waiting.
- Global and actor-specific budgets.

Include one-worker and multi-worker comparison options.

Clearly explain that increasing the worker count can increase total computational work.

Do not describe this comparison as fixed-workload parallel speedup unless the actual responsibilities and work are matched.

---

# 8. Cover multicore Monte Carlo explicitly

Multicore Monte Carlo is one of the strongest parallel-computing contributions of PARSEC-VL.

Natural real investigations may not generate enough candidate plans to activate substantial CPU-parallel evaluation.

Therefore, the advisor launcher must also make the existing controlled Monte Carlo scaling benchmark accessible from the planning demonstration or a supplementary benchmark view.

Use actual previously recorded or freshly verified results.

Show:

- CPU process count.
- Fixed rollout workload.
- Evaluation latency.
- Speedup.
- Parallel efficiency.
- Numerical agreement across process counts.
- Cold versus warm overhead.

Prefer the existing six-candidate, 300,000-total-rollout benchmark where appropriate.

Do not artificially increase the planning workload of a real investigation just to produce an impressive CPU speedup.

The advisor should understand the distinction between:

```text
Parallelism across agents
Parallelism across independent tool actions
Parallelism across Monte Carlo rollouts
Speculative execution of alternative work
```

---

# PART II — METHODOLOGY SELECTION

# 9. Provide Raw and Optimized execution options

This is mandatory.

The same selected example should be runnable under different methodologies without editing Python source code.

Provide a simple selection interface with at least:

| Display name | Actual configuration |
|---|---|
| Raw / Original | OFF |
| Sequential Scheduler | E0 |
| Parallel FIFO | E1 |
| Critical-Path Scheduling | E2 |
| Planning Without Speculation | E3 |
| Fixed Speculation | E4 |
| Original PARSEC-VL | E5 baseline |
| Optimized PARSEC-VL | E5 optimized |
| Further Optimized PARSEC-VL | E5 further |

The default demonstration comparison should make these options particularly easy to access:

```text
Raw
Sequential
Parallel
Fixed Speculation
Original E5
Further Optimized E5
```

Inspect and reuse the existing CLI and configuration system.

Do not create alternative scheduler implementations solely for the demonstrations.

## Meaning of Raw

Raw means the existing OFF execution mode.

It is the PARSEC project's original-harness baseline, not necessarily an untouched checkout of upstream OpenVLHarness.

Label it accurately.

## Meaning of Optimized

The further E5 profile is the latest optimized implementation.

Do not label it universally optimal.

Historical results showed that E4 can outperform E5 on some controlled workloads.

If the measured best methodology differs by demonstration, identify it separately as:

```text
Fastest measured methodology for this demonstration
```

Never change recorded results merely to make further E5 appear fastest.

---

# 10. Separate scheduling comparisons from adaptive model comparisons

Provide two different comparison types.

## A. Fixed-workload execution comparison

Use identical declared actions, inputs, dependencies, tool outputs, and required results.

For example:

```text
Same plan + sequential dispatch
Same plan + parallel dispatch
Same plan + dependency-ready execution
```

This is appropriate for showing actual scheduler and runtime contributions.

If the plan is scripted or replay-driven, label the provenance clearly.

## B. Natural end-to-end investigation comparison

Run the same official benchmark example under:

```text
OFF
E4
E5 baseline
E5 optimized
E5 further
```

The model may choose different investigation trajectories.

Display differences in:

- Model requests.
- Input/output tokens.
- Tool calls.
- Actual operations.
- Answer quality.
- Planning activity.
- Latency.

Do not present differences in adaptive trajectories as pure scheduler speedup.

The UI should identify which comparison type is being displayed.

---

# PART III — LIVE EXECUTION AND REPLAY

# 11. Implement two demonstration modes

Every demonstration should have two execution options.

## Mode A — Recorded replay

This should be the default advisor mode.

It must:

- Start without GPU inference.
- Require no live paid search requests.
- Load genuine previously recorded investigations.
- Preserve actual event timing and observation ordering.
- Display actual inputs, outputs, findings, and evaluation.
- Support replay controls.
- Support methodology switching between recorded compatible runs.

The demonstration should remain functional when Qwen or the tool services are offline.

## Mode B — Live execution

This mode should execute the actual selected example using the current runtime.

It must:

- Check required service readiness.
- Load the actual benchmark input.
- Use the selected methodology.
- Stream live investigation events.
- Update the Studio during execution.
- Preserve the completed run.
- Evaluate the prediction after termination.

If live execution fails, retain the failure record and offer the verified recorded replay.

Do not silently replace a failed live run with an old successful recording while labeling it live.

---

# 12. Test service readiness

Inspect existing services and launch scripts.

Check:

- Qwen inference service.
- SAM3.
- OCR.
- Depth estimation.
- Camera trajectory support.
- Tool router.
- Text search.
- Webpage retrieval.
- Coding sandbox.
- Required benchmark judges.

The most recent benchmark report stated that Qwen, OCR, SAM3, depth, and router services were running on GPUs 2 and 3.

Verify their current state.

Do not assume they are still running.

Do not terminate unrelated research jobs or occupy GPUs owned by another user.

## Known external limitations

The current benchmark suite used eight of the original nine tools.

Reverse image search was disabled because the required tunnel installation was blocked.

Search and deep-research evaluation used a local Qwen judge instead of the paper's GPT-4o judge.

Do not make the five main demonstrations depend on unavailable reverse image search or GPT-4o judging.

Record these configuration differences.

Use existing saved search results for replay.

Confirm the remaining authorized search allowance before launching new paid requests.

Do not incur new paid charges or external image uploads without the necessary authorization.

---

# 13. Required real execution and verification

The user specifically requests tested, working examples.

For every selected real demonstration:

1. Verify the official sample identity.
2. Verify the input image or images.
3. Verify the original question and answer format.
4. Execute the actual live command under the selected methodology where resources permit.
5. Verify the final run status.
6. Evaluate the actual final prediction.
7. Verify tool observations and artifact references.
8. Verify the saved recording can be replayed.
9. Verify the Studio visualization.
10. Record the exact successful command and output directory.

Before launching new inference, define a bounded demonstration execution manifest.

Avoid an uncontrolled five-example-by-nine-policy factorial experiment.

Prioritize:

- One raw run per suitable example.
- One further-optimized run per suitable example.
- Additional methodology runs where they demonstrate a distinct project contribution.
- Controlled fixed-plan comparisons for scheduling and speculation.

Reuse existing compatible recorded runs where appropriate, but identify which recordings were reused and which were freshly executed.

Do not repeatedly rerun a difficult question until the model happens to answer correctly and then conceal the failed attempts.

A curated successful demonstration is acceptable. A fabricated claim of general reliability is not.

---

# PART IV — INVESTIGATION STUDIO IMPROVEMENTS

# 14. Create an advisor demonstration selection interface

Extend the existing Investigation Studio.

Do not create a separate replacement visualization application.

The advisor should be able to select:

```text
Demonstration:
    1. Visual Dependency Graph
    2. Visual Search and Research
    3. Multi-Image Spatial Reasoning
    4. Planning and Speculation
    5. Multi-Agent Investigation

Methodology:
    Raw
    Sequential
    Parallel FIFO
    Critical Path
    Planning
    Fixed Speculation
    Original E5
    Optimized E5
    Further E5

Execution:
    Recorded Replay
    Live Investigation
```

Display the actual benchmark name, sample ID, configuration, and evidence category.

Clearly identify which methodology recordings are available.

Do not display unavailable combinations as though they have already been executed successfully.

If the current security model only permits generating and copying approved execution commands, preserve that model.

Do not introduce arbitrary shell execution through the browser.

---

# 15. Make intermediate investigation steps understandable

The advisor must be able to follow the actual progression from the input question to the final answer.

For each meaningful step, display:

1. Which agent performed the action.
2. What operation was requested.
3. Which image or artifact was used.
4. What the operation returned.
5. What finding was actually recorded.
6. How that finding relates to the next recorded action.
7. Whether the operation was necessary or speculative.
8. Whether it ran concurrently with another operation.

Example:

```text
Worker 1 locates the sign in the original image.

Grounding returned a bounding box around the sign.

The crop operation used that actual bounding box.

OCR on the crop returned EXIT 42.

The worker reported the identified text to the coordinator.

The coordinator produced the final answer.
```

These sentences are illustrative.

Use actual recorded observations and public decisions.

Do not invent private model reasoning, unsupported conclusions, or hidden chain-of-thought.

If the agent did not explicitly explain why it used a tool, describe the action and its observed result rather than fabricate a rationale.

---

# 16. Add side-by-side methodology visualization

This is one of the most important requirements.

The advisor should be able to compare raw and optimized execution visually.

Use the same question and image for both sides.

Conceptual layout:

```text
Raw / Original                 Further Optimized
────────────────────────────────────────────────────
Same input                     Same input

Execution timeline             Execution timeline

Sequential operations          Independent overlap

Model requests                 Model requests
Tool calls                     Tool calls
Planning overhead              Planning overhead
Answer-ready latency           Answer-ready latency
Resource-drained latency       Resource-drained latency

Final answer                   Final answer
Evaluation                     Evaluation
```

For matched fixed-workload comparisons, highlight:

- Actual overlapping operations.
- Reduced waiting.
- Dependency release.
- Different scheduling order.
- Shorter execution span.

For adaptive comparisons, additionally highlight different work and different trajectories.

Do not claim a reduction is attributable to parallelism if no parallelism occurred.

## Timeline requirements

Use a common elapsed-time origin and comparable scale where practical.

Display:

- Model-request intervals.
- Scheduler queue waiting.
- Resource waiting.
- Tool execution.
- Planning.
- Speculation.
- Dependency readiness.
- Observation commitment.
- Final answer readiness.
- Residual computation.

Use consistent colors across methodologies.

Include a legend.

---

# 17. Make dependency-aware scheduling clearly visible

The advisor should be able to inspect a declared action graph.

Display:

- Task names.
- Actual dependencies.
- Independent actions.
- Completed actions.
- Failed actions.
- Speculative branches.
- Adopted alternatives.

Selecting a DAG node should highlight:

- The corresponding timeline interval.
- Actual input image.
- Actual tool output.
- Dependent operations.
- Relevant observation.

For the early crop example, show the distinction between:

```text
Grounding backend completed
Grounding output became privately dependency-ready
Crop execution started
Grounding observation committed publicly
Crop observation committed publicly
```

Preserve deterministic public observation order.

Do not show private branch evidence as adopted evidence before its actual adoption event.

If a real investigation contains no action plan, display that explicitly rather than rendering an empty or fictional graph.

---

# 18. Improve the visual evidence presentation

Verify all five demonstrations use task-appropriate evidence rendering.

## Visual perception

- Original images.
- Grounding boxes.
- Actual crops.
- OCR outputs.
- Correct coordinate transforms.

## Search and research

- Search queries.
- Actual returned results.
- Source titles and URLs.
- Visited webpages.
- Relevant recorded evidence.

## Spatial reasoning

- Ordered images.
- Actual depth maps.
- Camera trajectory results.
- Spatial measurements.
- Code-generated evidence.

## Speculation

- Alternative branch inputs.
- Actual speculative outputs.
- Adoption and pruning.
- Wasted work.
- Remaining budget.

## Multi-agent execution

- Worker-specific evidence.
- Worker responsibilities.
- Communication.
- Coordinator synthesis.
- Resource contention.

Never display an artifact on the wrong image or in the wrong coordinate frame.

---

# 19. Make the performance findings easy to understand

Add a compact demonstration summary using actual recorded metrics.

For each comparison, show:

```text
Benchmark and example
Evidence category
Selected methodologies
Answer-ready latency
Resource-drained latency
Model requests
Physical tool calls
Actual overlapping pairs
Planning time
Speculative work
Final answer
Evaluation result
```

Where supported by matched measurements, calculate:

```text
Speedup = baseline latency / compared latency

Latency reduction (%) =
    100 × (baseline latency − compared latency) / baseline latency
```

Do not calculate speedup from incompatible recordings without explaining the difference.

If a methodology performs worse, display the result honestly.

The demonstration should communicate both the benefit and cost of sophisticated execution.

---

# 20. Add a concise explanation of the project contribution

For each demonstration, display a short explanation outside the model-generated investigation story.

For example:

```text
Research contribution: Dependency-aware scheduling

The recorded grounding and OCR operations execute independently.
The crop waits for the grounding result.
This preserves correctness while exposing useful tool overlap.
```

Clearly identify these descriptions as researcher-authored demonstration annotations.

They are not model-generated reasoning.

Use annotations to help the advisor understand:

- What to observe.
- Which mechanism is active.
- Why the comparison is meaningful.
- Which result supports the contribution.
- What limitation remains.

Do not clutter the main UI with long documentation.

---

# 21. Fix existing visualization problems

Inspect the current Studio for issues affecting the selected demonstrations.

Specifically verify:

- Dataset and run switching.
- Raw versus optimized methodology switching.
- Multiple-image navigation.
- Bounding-box alignment.
- Actual crop association.
- Depth and camera artifact rendering.
- Gantt visibility.
- Plan and DAG visibility.
- Planning inspector.
- Speculation inspector.
- Evaluation result rendering.
- Replay seeking.
- Live updates.
- Light and dark themes.
- Responsive layouts.

The earlier supplied benchmark-specific evaluation screenshot did not clearly show a populated evaluation section.

Ensure this content is actually visible and capture a corrected screenshot.

Make depth and camera trajectory evidence easy to inspect.

If existing frontend bugs prevent the demonstrations from working correctly, fix them.

Do not redesign unrelated parts of the application.

---

# 22. Investigate the known coordinator issue

The latest benchmark report identified a misleading message to the tool-less coordinator:

```text
No images are available.
```

In at least one audited FSC147 investigation, the worker correctly answered 22, but the coordinator discarded that result and answered 0.

Inspect whether this issue affects the selected demonstrations.

If necessary, correct the coordinator's role context so that it understands:

- It may not have direct image access.
- Its workers have inspected the images.
- Their recorded evidence is available for synthesis.

Do not force the coordinator to accept every worker answer.

Preserve its ability to reconcile conflicting evidence.

If this correction changes runtime behavior, record the new source/configuration identity and execute a fresh demonstration suite.

Do not silently modify historical recordings.

---

# PART V — DEMONSTRATION SCRIPTS

# 23. Provide five individual scripts

Create five simple scripts or equivalent verified entry points.

Suggested filenames:

```text
scripts/demos/01_visual_dependency.sh
scripts/demos/02_visual_search.sh
scripts/demos/03_spatial_reasoning.sh
scripts/demos/04_planning_speculation.sh
scripts/demos/05_multi_agent.sh
```

These names are proposed.

Reuse the existing launcher infrastructure if it provides a cleaner implementation.

Avoid duplicating service startup, argument parsing, and Studio management in five separate implementations.

Each script should support equivalent options to:

```bash
--replay
--live
--method raw
--method sequential
--method parallel
--method critical-path
--method planning
--method fixed-speculation
--method e5-baseline
--method e5-optimized
--method e5-further
--compare
--workers 1
--workers 2
--help
```

Use actual supported combinations.

Unsupported combinations must produce a clear explanation.

The default should be a verified recorded replay.

Example desired usage:

```bash
bash scripts/demos/01_visual_dependency.sh
```

```bash
bash scripts/demos/01_visual_dependency.sh \
    --compare raw,e5-further
```

```bash
bash scripts/demos/03_spatial_reasoning.sh \
    --live --method e5-further
```

These are desired interfaces, not currently verified commands.

Implement and execute the actual final commands before documenting them.

---

# 24. Provide one unified advisor launcher

Extend `scripts/benchmark_demo.py`, `scripts/advisor_demo.sh`, or another suitable existing entry point.

The goal is a single simple command that starts the complete presentation environment.

For example:

```bash
bash scripts/advisor_demo.sh --presentation
```

The launcher should provide:

```text
PARSEC-VL Advisor Demonstration

1. Visual dependency-aware execution
2. Visual search and deep research
3. Multi-image spatial reasoning
4. Planning and speculative execution
5. Multi-agent resource management

6. Monte Carlo scaling results
7. Performance summary
```

The first five items are the principal investigations.

The remaining items expose supplementary existing research results.

The launcher should:

- Locate the verified demonstration manifest.
- Validate recorded artifacts.
- Start or reuse the appropriate Studio instance.
- Display the correct local URL.
- Make all five examples available.
- Permit switching methodologies.
- Default to offline replay.
- Avoid unnecessary model loading.
- Avoid unnecessary dataset downloads.

The advisor should not need to manually navigate output directories.

---

# 25. Provide a one-command comparison

Implement a convenient way to show two methodologies for the same demonstration.

Suggested interface:

```bash
bash scripts/advisor_demo.sh \
    --example 1 \
    --compare raw,e5-further
```

And a controlled scheduler comparison:

```bash
bash scripts/advisor_demo.sh \
    --example 1 \
    --compare sequential,parallel
```

For speculation:

```bash
bash scripts/advisor_demo.sh \
    --example 4 \
    --compare planning,fixed-speculation,e5-further
```

Use actual verified commands.

The comparison should open the appropriate Studio view with the selected runs already loaded, rather than requiring manual run selection.

---

# 26. Make the scripts reliable during an advisor meeting

The scripts must handle:

- Existing healthy Studio process.
- Studio port conflicts.
- Missing authentication.
- Stale server processes.
- Missing replay artifacts.
- Incorrect repository environment.
- Missing model services.
- Missing search authorization.
- Interrupted live execution.
- Invalid methodology selection.

Do not kill unrelated processes.

Use the existing Studio control mechanisms where available.

Provide understandable error messages.

If live execution is unavailable, explain the blocker and identify the corresponding verified replay option.

Do not make the user debug service startup during the presentation.

---

# PART VI — DEMONSTRATION VERIFICATION

# 27. Create a frozen demonstration manifest

For each of the five selected examples, record:

```text
Demonstration ID
Title
Research contribution
Benchmark ID
Official sample ID
Input artifact identities
Evidence category
Model configuration
Worker configuration
Available methodologies
Recorded run IDs
Final predictions
Evaluation results
Actual tool operations
Performance metrics
Service requirements
Replay artifact locations
Verified commands
Source identity
```

Use this manifest as the authoritative source for the launcher and Studio.

Do not maintain inconsistent copies of the same demonstration information in multiple places.

Preserve historical result identities.

---

# 28. Test the complete command-to-UI workflow

For every individual demonstration script:

1. Execute it from the repository root.
2. Verify the environment resolves correctly.
3. Verify Studio starts or is reused correctly.
4. Verify the intended example is selected.
5. Verify the intended methodology is selected.
6. Verify all relevant artifacts load.
7. Verify replay completes.
8. Verify final prediction and evaluation.
9. Verify no unexpected browser console errors.

For every live execution script that can be run with available authorized resources:

1. Execute the actual command.
2. Verify the intended model and tool configuration.
3. Verify live events arrive.
4. Verify final run completion.
5. Evaluate the result.
6. Verify saved replay.

Record the actual exit status and output location.

Do not claim a command was tested merely because its argument parser accepts it.

---

# 29. Browser verification requirements

Use the existing browser test infrastructure.

For all five examples, verify:

- Initial question and images.
- Correct benchmark identity.
- Intermediate tool observations.
- Actual visual evidence.
- Coordinator and worker cards.
- Raw/optimized switching.
- Timeline rendering.
- Plan rendering where a plan exists.
- No-plan status where appropriate.
- Speculation rendering where applicable.
- Budget values.
- Final answer.
- Evaluation.
- Replay.
- Authentication.
- Light and dark themes.

Also test rapid switching between demonstrations and methodologies.

Prevent stale images, stale predictions, stale reference answers, and stale timeline events.

The demonstration must not accidentally display evidence from another benchmark or run.

---

# 30. Capture advisor-ready screenshots

Save actual screenshots for the following views:

1. Five-example demonstration selector.
2. Raw versus optimized comparison.
3. Dependency-aware visual investigation.
4. Actual parallel execution timeline.
5. Visual grounding and crop evidence.
6. Complex visual search investigation.
7. Search evidence and inspected sources.
8. Multi-image spatial reasoning.
9. Actual depth or camera evidence.
10. Monte Carlo planning inspector.
11. Speculative branch adoption.
12. Speculative branch pruning.
13. Budget and resource management.
14. Multi-agent coordinator and workers.
15. Final benchmark evaluation.
16. Monte Carlo scaling.
17. Light theme.
18. Dark theme.

Capture the content with meaningful evidence visible, not merely collapsed headers or empty panels.

If an image shows a controlled fixture, label it FIXTURE.

Do not fabricate screenshots showing nonexistent real-model plans.

---

# 31. Preserve ground-truth protection

The advisor may wish to watch an investigation unfold before seeing the correct answer.

Preserve existing reference-answer sealing.

Before termination:

- Show the question.
- Show inputs.
- Show actual investigation findings.
- Do not reveal reference answers or reference bounding boxes.

After termination:

- Display evaluator-authorized reference information.
- Display the actual final prediction.
- Display the appropriate benchmark evaluation.

Replay must preserve the original reference visibility policy.

Do not expose reference labels to live agents, nested coding tools, or planning.

---

# PART VII — PRESENTATION GUIDE

# 32. Create a concise advisor guide

Create one focused document, for example:

```text
docs/ADVISOR_DEMONSTRATION.md
```

This document should be practical rather than a long research report.

Include:

- One-command startup.
- Five individual demonstration commands.
- How to switch methodologies.
- How to start live execution.
- How to use recorded replay.
- What to show in each demonstration.
- The corresponding research claim.
- The actual measured evidence.
- Important limitations.
- Troubleshooting.

For every example, provide a short explanation using this structure:

```text
What is the question?

What makes the investigation interesting?

What intermediate findings should I point out?

Which PARSEC-VL mechanism is being demonstrated?

What should I compare between Raw and Optimized?

What measured result supports the claim?

What should I avoid overclaiming?
```

Keep these explanations short enough to read during the advisor meeting.

---

# 33. Recommended presentation sequence

Design the final five examples so the presentation tells a coherent research story.

## Opening

Show the existing benchmark explorer and demonstrate that PARSEC-VL supports multiple downstream task domains.

## Example 1

Explain why independent visual operations can run concurrently while dependent operations must wait.

## Example 2

Show actual remote search concurrency and multi-step evidence retrieval.

## Example 3

Show that the system supports complex multi-image spatial reasoning, not merely counting.

## Example 4

Explain why the system evaluates candidate plans, uses CPU parallelism, and selectively starts alternative work.

## Example 5

Explain multi-agent collaboration, shared resource constraints, and why additional workers can introduce contention.

## Closing

Show the consolidated performance results and the current limitation:

The runtime can efficiently execute declared parallel work, but natural Qwen investigations often fail to expose such work.

Do not hide this limitation.

The demonstration should explain the research finding, not simply advertise the implementation.

---

# PART VIII — FINAL ACCEPTANCE CRITERIA

# 34. Five-example requirements

The task is complete only when the following are established:

- [ ] Five meaningful principal demonstrations selected.
- [ ] Selected examples use genuine benchmark inputs wherever applicable.
- [ ] Successful final predictions verified with appropriate evaluation.
- [ ] Meaningful intermediate findings available.
- [ ] Actual visual evidence available.
- [ ] Multiple downstream task categories represented.
- [ ] Actual dependency-aware scheduling demonstrated.
- [ ] Actual CPU-process planning demonstrated.
- [ ] Speculation demonstrated with correct provenance.
- [ ] Multi-agent concurrency demonstrated.
- [ ] Negative controls and resource costs represented.
- [ ] Curated demonstrations clearly distinguished from representative evaluation.

# 35. Script requirements

- [ ] Five individual execution scripts or equivalent entry points.
- [ ] One unified advisor launcher.
- [ ] Raw methodology selectable.
- [ ] Further-optimized methodology selectable.
- [ ] Other supported methodologies accessible.
- [ ] Replay mode works without GPUs.
- [ ] Live mode tested wherever authorized and available.
- [ ] Actual service readiness checks.
- [ ] Exact commands executed before delivery.
- [ ] Clear handling of unavailable configurations.

# 36. Visualization requirements

- [ ] All five examples visible in Studio.
- [ ] Correct example and run identities.
- [ ] Meaningful investigation story.
- [ ] Raw versus optimized comparison.
- [ ] Actual tool execution timeline.
- [ ] Dependency DAG where available.
- [ ] Actual planning statistics.
- [ ] Actual speculative operations where available.
- [ ] Actual resource waiting.
- [ ] Correct input/output artifact association.
- [ ] Correct final evaluation.
- [ ] Replay works.
- [ ] No stale cross-example state.
- [ ] No unexpected browser errors.
- [ ] Advisor-ready screenshots captured.

# 37. Scientific requirements

- [ ] REAL, FIXTURE, and SYNTHETIC evidence correctly labeled.
- [ ] No fabricated plans or tool results.
- [ ] No fabricated speedup.
- [ ] No misleading comparisons between different workloads.
- [ ] No claim that further E5 universally outperforms E4.
- [ ] No concealment of natural plan-adoption limitations.
- [ ] Historical measurements preserved.
- [ ] Demonstration claims supported by recorded evidence.

---

# PART IX — REQUIRED FINAL RESPONSE

# 38. Return a practical demonstration report

Your final response should prioritize information the user needs during the advisor meeting.

## A. Selected demonstrations

Provide this table using actual selected examples:

| Demo | Benchmark and sample | Answer and evaluation | Meaningful steps | Tools | Main contribution |
|---|---|---|---:|---|---|

Explain why each example was selected.

## B. Verified commands

Provide a single startup command first.

Then provide the five individual commands.

For each, include:

- Default replay.
- Raw execution.
- Further-optimized execution.
- Methodology comparison.
- Live execution, when verified.

Do not bury the commands inside a very long engineering explanation.

## C. Actual methodology comparison results

For each applicable example, provide:

| Method | Latency | Model requests | Tool calls | Overlap | Speculation | Evaluation |
|---|---:|---:|---:|---:|---:|---|

Use actual results.

Identify fixed-workload and adaptive comparisons separately.

## D. What to show my advisor

For each demonstration, provide three to five short talking points identifying the actual intermediate evidence and contribution.

## E. Visualization improvements

Explain any Studio fixes made.

Provide actual screenshot paths.

## F. Verification results

Report:

- Script executions.
- Successful live runs.
- Reused recordings.
- Replay checks.
- Browser checks.
- Test results.
- Failures.
- Remaining blockers.

## G. Files changed

List the important new or modified files.

## H. Presentation readiness

Clearly state:

- Which demonstrations work completely offline.
- Which require GPU services.
- Which require search services.
- Which use real-model investigations.
- Which use controlled fixtures.
- Which methodologies have completed recordings.

---

# 39. Repository and resource restrictions

Do not:

- Replace the existing PARSEC-VL architecture.
- Replace the scheduler.
- Remove Monte Carlo planning.
- Remove selective speculation.
- Train or fine-tune the model.
- Force every benchmark to generate an action plan.
- Pretend controlled plans were naturally generated.
- Fabricate intermediate findings.
- Fabricate search results.
- Fabricate successful benchmark outcomes.
- Invent model reasoning.
- Hide unsuccessful execution attempts.
- Modify historical run records.
- Expose reference answers before completion.
- Disable resource limits for demonstration purposes.
- Run uncontrolled expensive inference.
- Incur unauthorized external service costs.
- Stop unrelated GPU jobs.
- Rebuild the Studio unnecessarily.
- Commit or push changes.

Preserve the current research evidence and source history.

---

# FINAL INSTRUCTION

The user is preparing to explain PARSEC-VL to an advisor.

Your objective is to provide a reliable, visually convincing, scientifically honest presentation environment built around five carefully selected investigations.

Prefer complex examples with meaningful intermediate discoveries over simple direct-answer questions.

Make the project's contributions observable through actual evidence:

- Independent operations executing concurrently.
- Dependent operations waiting for valid inputs.
- Real multicore Monte Carlo computation.
- Candidate-plan evaluation.
- Selective speculative execution.
- Speculative result adoption and pruning.
- Budget and resource management.
- Multi-agent cooperation.
- Reduced unnecessary execution overhead.
- Task-specific visual reasoning.

The user must be able to switch between Raw, sequential, parallel, speculative, and optimized methodologies without editing source code.

The Investigation Studio must clearly show what changes between these methodologies and what the recorded measurements actually establish.

Use real successful investigations wherever possible. When a controlled fixture is necessary to demonstrate a mechanism not activated by natural model behavior, label it accurately.

Provide instant recorded replay and working live execution options.

**Do not deliver untested scripts. Select the examples, execute the relevant commands, verify the actual results, fix necessary visualization problems, test the browser workflow, and then provide the final advisor-ready commands.**

The final user experience should be simple:

Open the project, execute one command, select one of five demonstrations, choose a methodology, and show the complete investigation and research contribution to the advisor.