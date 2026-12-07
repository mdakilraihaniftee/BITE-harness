# PARSEC-VL — Final Experimental Campaign Preparation, Four-GPU Optimization and Complete Execution Scripts

## 1. Assignment

The PARSEC-VL practical experimental framework has been implemented, the live services have been restored, and the principal experimental pipelines have been smoke-tested successfully.

Your final assignment is to prepare the complete experimental campaign for efficient researcher execution.

The researcher needs:

1. Exact terminal commands for every individual experiment.
2. Exact commands for every methodological ablation.
3. Small-run and full-run versions of every applicable experiment.
4. Four independent master execution scripts.
5. Efficient utilization of all four GPUs, subject to verified allocation.
6. Automatic profiling, configuration freezing, checkpointing, scoring, reporting and scientific auditing.
7. Reliable recovery from interrupted experimental campaigns.
8. Publication-ready evidence for both the main paper and supplementary material.

The researcher should be able to copy and paste a command into the terminal and launch the corresponding experiment without manually editing multiple configuration files.

Do not initiate another theoretical research phase.

Do not execute the complete small or full experimental campaigns yourself. Perform only bounded verification of any newly introduced execution infrastructure.

---

# PART I — CURRENT PROJECT STATE

## 2. Repository information

Repository:

`/home/ai5377/BITE-harness`

Branch:

`icaps_27`

Experimental implementation:

`openvlharness/parsec_vl/agentic/`

Experimental scripts:

`scripts/parsec_vl/experiments/`

Experimental configuration:

`configs/parsec_vl/experiments/`

Documentation:

`docs/icaps2027/agentic_experiments/`

Latest readiness report:

`docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md`

Experimental output root:

`outputs/parsec_vl/icaps2027-agentic-experiments/`

Read the latest readiness report, implementation report, command catalog, experimental design and researcher handoff before making changes.

## 3. Previous implementation status

The following infrastructure is already implemented:

- Main-paper experiments E0–E8.
- Supplementary experiments E7–E13.
- Physical execution counterparts E02L, E03L, E04L and E08L.
- Baselines B0–B7.
- Ablations A0–A9.
- Dataset registry and deterministic sampling.
- Natural agent execution.
- Controlled conditional physical execution.
- Phase-4 mathematical scheduling adapter.
- Tool profiling.
- Budget accounting.
- Renewable-resource accounting.
- Statistical analysis.
- Automatic reports.
- Publication tables and figures.
- Checkpointing and resume.
- Scientific result auditing.
- Main-paper and supplementary master runners.

Do not recreate working components.

Improve and wrap the existing implementation.

## 4. Verified service configuration

Current services:

| Service | Port | Current GPU |
|---|---:|---:|
| Qwen3-VL-8B | 8222 | 2 |
| SAM3 | 8086 | 3 |
| OCR | 8085 | 3 |
| Depth and camera trajectory | 8087 | 3 |
| Tool router | 18103 | CPU |
| Zoom | Existing local tool route | CPU |

Qwen3-VL-8B uses context length 131072.

The current GPU configuration uses approximately:

- GPU 2: 41 GB for the model.
- GPU 3: 42.6 GB for the perception services.

The services are currently running in tmux session `parsec`.

Preserve these working services where possible.

## 5. Latest verified results

The readiness campaign established:

- All seven model functionality checks passed.
- All principal local perception tools physically executed.
- Official benchmark scoring worked.
- Natural LIVE agent execution worked.
- Physical conditional action execution worked.
- The Phase-4 scheduling adapter was reached.
- Necessary acquisition reasoning activated.
- Budget reservation changed physical dispatch decisions.
- A1, A2, A3 and A9 activated during physical tests.
- A5 activated during replay.
- 780 PARSEC-VL tests passed.
- No audit failures occurred.

However:

- Natural agents generated no explicit action plans in the development smoke runs.
- Capacity-conditioned separation did not strengthen on the tested development plans.
- A4 had no observed effect.
- A6 and A7 had no observed replay effect.
- A8 is not applicable online because X10 scenario grouping is offline-only.
- The full E0 profiling campaign has not been executed.
- No small or full confirmatory campaign has been executed.

All smoke results are PILOT results.

Do not present them as final paper evidence.

---

# PART II — FINAL PREPARATION PRIORITIES

## 6. Mandatory execution order

Complete the following preparation tasks in order:

1. Inspect the current repository and running services.
2. Verify GPU availability and allocation.
3. Prepare efficient four-GPU execution.
4. Verify resource accounting under the new deployment.
5. Prepare full E0 calibration.
6. Resolve remaining experimental configuration inconsistencies.
7. Freeze the evaluation protocol.
8. Prepare individual experiment commands.
9. Implement four convenient master wrappers.
10. Verify checkpointing and resume under multi-GPU execution.
11. Verify automatic reports.
12. Produce the final copy-paste command catalog.

Do not launch the full research campaign.

## 7. Preserve previous work

Do not:

- Commit or push.
- Reset the branch.
- Modify frozen mathematical research.
- Overwrite existing experimental runs.
- Delete previous smoke evidence.
- Terminate unrelated services.
- Modify another user's GPU allocation.
- Automatically download additional models.
- Automatically enable paid search or external judges.

Record all new source changes and configuration identities.

---

# PART III — EFFICIENT FOUR-GPU EXECUTION

## 8. Researcher GPU request

The researcher now wants to use all four GPUs:

`0, 1, 2, 3`

The previous authorized configuration used only GPUs 2 and 3, while GPUs 0 and 1 were forbidden because they could belong to other users.

Before using GPUs 0 and 1:

- Verify current GPU allocation.
- Verify process ownership.
- Verify available memory.
- Confirm that the researcher is entitled to use them.
- Update the experiment-specific authorization configuration only after that verification.

An idle GPU does not automatically establish authorization.

If GPUs 0 and 1 cannot be allocated, retain the existing safe two-GPU configuration and provide the four-GPU commands for later use.

## 9. Inspect GPU resources

Collect:

- GPU model.
- Total memory.
- Available memory.
- Existing processes and owners.
- GPU utilization.
- CUDA version.
- Driver version.
- CPU core count.
- Available RAM.
- Available disk space.
- Current model-serving configuration.
- Current service memory allocation.

Record the results without exposing credentials.

## 10. Recommended four-GPU architecture

Investigate two independent execution replicas.

### Replica A — Existing services

| Component | GPU |
|---|---:|
| Qwen3-VL-8B | 2 |
| SAM3, OCR, Depth and Camera | 3 |

### Replica B — Additional services

| Component | GPU |
|---|---:|
| Qwen3-VL-8B | 0 |
| SAM3, OCR, Depth and Camera | 1 |

This architecture should allow two independent agent investigations to execute concurrently.

It should preserve the physical resource contract within each individual investigation.

Reuse the existing locally cached checkpoints.

Do not download duplicate model checkpoints.

## 11. Separate service endpoints

The second replica requires independently addressable services.

A candidate configuration is:

| Service | Replica A | Replica B |
|---|---:|---:|
| Model | 8222 | 8223 |
| SAM3 | 8086 | 8186 |
| OCR | 8085 | 8185 |
| Depth | 8087 | 8187 |
| Router | 18103 | 18104 |

These additional ports are suggestions.

Inspect actual port availability before adopting them.

Do not overwrite an existing service.

Each replica must have its own:

- Model endpoint.
- Tool endpoint configuration.
- Router configuration.
- Process identity.
- Service logs.
- Temporary artifact namespace.
- Execution resource manager.

Ensure that the inherited environment-loading mechanism does not silently redirect both replicas to the same ports or GPUs.

## 12. Replica equivalence

Both replicas must use identical:

- Model checkpoint revisions.
- Tool checkpoint revisions.
- Model-serving parameters.
- Context length.
- Decoding settings.
- Tool arguments and thresholds.
- Prompt configurations.
- Logical resource capacities.
- Budget accounting.
- Scoring implementation.

Do not change the model or resource conditions merely to improve experimental throughput.

Record differences that cannot be eliminated.

## 13. Alternative GPU deployment

Also investigate whether a dedicated perception-service arrangement is more appropriate for selected experiments.

For example:

| GPU | Service |
|---|---|
| 0 | SAM3 |
| 1 | OCR |
| 2 | Qwen3-VL-8B |
| 3 | Depth and camera trajectory |

This configuration may permit different perception tools to execute concurrently on separate physical GPUs.

It is particularly relevant for E8 resource-contention experiments.

However, it changes the experimental resource architecture.

Do not mix measurements from this configuration with measurements from the two-replica configuration as if they were identical.

Provide a separate configuration fingerprint and separate profiling artifacts.

## 14. Select the most efficient valid architecture

Compare the following deployment configurations using a bounded development smoke test:

1. Existing two-GPU deployment.
2. Four-GPU replicated deployment.
3. Four-GPU dedicated-tool deployment, if useful and authorized.

Measure:

- Completed investigations per minute.
- Model throughput.
- Per-tool latency.
- End-to-end investigation latency.
- GPU utilization.
- Queueing delay.
- Peak GPU memory.
- CPU and RAM utilization.
- Scheduler overhead.
- Errors and timeouts.
- Cross-investigation interference.

Select the default campaign deployment based on measured throughput and scientific comparability.

Do not assume that four GPUs automatically provide twice the throughput.

## 15. Parallel experiment controller

Implement a reliable experiment controller that distributes independent rollout configurations across available replicas.

Requirements:

- Assign each rollout a stable identity.
- Assign each rollout to a declared replica.
- Keep execution state isolated.
- Prevent duplicated execution.
- Prevent checkpoint collisions.
- Preserve deterministic sampling.
- Preserve reproducible method ordering.
- Record the replica identity.
- Record the GPU and service configuration.
- Collect results centrally.
- Support interruption and resume.

Use existing master-runner infrastructure wherever possible.

## 16. Fair latency measurement

The objective is not merely to maximize GPU utilization.

We must also measure scientifically meaningful per-investigation latency.

For the principal latency comparisons:

- Keep paired methods under equivalent serving conditions.
- Prefer evaluating all methods for a given question on the same replica.
- Counterbalance method order.
- Avoid assigning one method systematically to a faster replica.
- Avoid unrelated GPU contention.
- Do not use concurrent investigations sharing the same resource pool unless that is the declared experimental condition.

Independent investigations may execute concurrently on isolated replicas.

A separate high-throughput configuration using model-server batching or shared resources may be evaluated as a throughput experiment.

Do not combine its latency measurements with isolated execution measurements.

## 17. Physical resource correctness

Review the current resource mapping:

```text
gpu_sam3
gpu_ocr
gpu_depth
cpu_local
```

In the existing deployment, SAM3, OCR and Depth share GPU 3.

Separate logical service names do not necessarily imply separate independent physical resource capacity.

Verify whether there is an appropriate shared physical capacity constraint across these services.

Measure cross-service concurrency, not only two requests to the same service.

Specifically investigate:

- SAM3 with OCR.
- SAM3 with Depth.
- OCR with Depth.
- All applicable services concurrently.

If concurrent execution creates excessive contention or OOM risk, enforce a shared physical resource gate.

Do not declare three independent GPU capacities merely because three tool servers are running.

For a dedicated-tool deployment, update resource mappings and profiles accordingly.

## 18. CPU-side efficiency

Run independent CPU-only work concurrently where safe:

- Mathematical reference evaluation.
- Trace replay.
- Certificate verification.
- Statistical aggregation.
- Dataset preprocessing.
- Report generation.

Use bounded CPU worker pools.

Avoid CPU oversubscription that could interfere with GPU model serving or physical tool latency.

Determine worker counts from actual hardware measurements.

Do not assign GPUs to CPU-only experiments.

## 19. Efficient reuse

Avoid physically re-executing identical rollout configurations.

Reuse results when all scientific configuration fields match, including:

- Dataset identity.
- Question identity.
- Plan identity.
- Execution mode.
- Method.
- Ablation.
- Model revision.
- Prompt.
- Seed.
- Budget.
- Deadline.
- Resource configuration.
- Deployment configuration.
- E0 profile fingerprint.

Examples:

- E2 full PARSEC-VL may be reused as A0 in E3.
- Matching E2 configurations may be reused in E4.
- Supplementary analysis may reuse corresponding main-paper traces.
- E6 should analyze existing traces rather than rerun agents.
- E5 should reuse verified frozen mathematical evidence.

Record every reuse and its original result identity.

---

# PART IV — FULL E0 PROFILING AND CONFIGURATION FREEZE

## 20. Full profiling is mandatory

The current E0 pilot profile is insufficient for final evaluation.

One observed investigation required approximately 9.5 seconds despite a four-second calibrated deadline.

The final campaign must use a complete frozen development profile.

Prepare the full E0 profiling command for researcher execution.

The master wrappers should automatically check whether a valid frozen profile exists and run the calibration stage when needed.

## 21. Required full profiling population

Use the previously declared profiling design:

| Tool | Target repetitions |
|---|---:|
| Grounding | 30 |
| OCR | 30 |
| Depth | 30 |
| Zoom | 30 |
| Camera trajectory | 20 |
| Python computation | 20, if supported and relevant |

Preserve the existing declared 140-record core configuration where appropriate.

If Python computation or additional tools are included, report the added profiling records explicitly.

Use development examples only.

Do not use confirmatory benchmark observations to estimate scheduler durations.

## 22. Profile quality

Collect and report:

- Warm service duration.
- Cold service duration.
- Queueing time.
- End-to-end tool-call latency.
- Mean and median.
- Standard deviation.
- P90 and P95.
- Input dimensions.
- Number of images.
- GPU memory.
- Errors.
- Resource demand.
- Tool credits.

Depth and camera processing can be particularly sensitive to image dimensions.

Where sufficient development measurements exist, consider size-aware latency estimates rather than one unconditional median for every input.

Use a simple, reproducible estimation method.

Do not begin another large prediction-model research project.

## 23. Deployment-specific profiling

If the final deployment uses two replicas, verify that their profiles are sufficiently comparable.

Either:

- Establish a justified common profile from matched development measurements, or
- Use separate replica-specific frozen profiles and record the assignment.

Dedicated-tool and shared-tool deployments require separate profiles.

Do not use a two-GPU shared-resource profile to calibrate a different physical execution architecture without validation.

## 24. Connect E0 to natural execution

The readiness report identifies an important limitation:

The fixed-plan scheduling adapter consumes the frozen E0 profile, but the natural agent hook uses its previous duration model and Monte Carlo priors.

Investigate whether the natural hook can safely consume the same frozen development estimates through a small integration change.

If feasible:

- Connect the profile.
- Record its fingerprint.
- Preserve identical estimates across matched methods.
- Add a regression test.

If this cannot be completed without significant redesign, document the separate natural-execution estimation contract.

Do not silently claim that the natural agent uses E0 estimates when it does not.

## 25. Freeze calibrated deadlines

Use development profiling to define:

- Tight deadline.
- Moderate deadline.
- Loose deadline.

The selected values should produce meaningful differences in difficulty.

Avoid situations where every method misses every deadline merely because the initial estimate is inaccurate.

Nevertheless, retain deliberately infeasible deadline controls where scientifically useful.

Do not calibrate deadline values using confirmatory results.

## 26. Freeze distinct budget levels

The previous pilot found that TIGHT and MODERATE produced identical caps on several workloads.

Inspect the budget-generation rule.

For each workload family, establish whether the three intended budget levels actually correspond to distinct caps.

If integer tool-credit constraints make some levels identical:

- Report the duplicate levels.
- Reuse identical configurations rather than rerunning them.
- Define the effective number of distinct budget conditions.

Do not present identical budget caps as independent experimental conditions.

All local tool credits must remain explicitly distinguished from real monetary expenditure.

## 27. Freeze the experimental protocol

After calibration, generate:

```text
EXPERIMENT_FREEZE.json
```

Include:

- Source fingerprint.
- Dataset revisions.
- Full and small sample manifests.
- Development population.
- Model revisions.
- Prompts.
- Methods.
- Ablations.
- E0 profile fingerprints.
- Budget rules.
- Deadline rules.
- Resource capacities.
- GPU deployment.
- Random seeds.
- Timeout policy.
- Statistical protocol.
- Planned comparisons.

The freeze file must be generated before the researcher launches the small evaluation.

If the small run reveals an implementation defect requiring changes, record the correction and create a new versioned freeze.

Do not tune on the small evaluation outcomes and then treat the same examples as untouched confirmatory evidence.

---

# PART V — FINAL SCIENTIFIC EXPERIMENTAL CHECKS

## 28. Natural agent evaluation

Retain the six principal official benchmarks:

| Dataset | Planned full sample |
|---|---:|
| CountQA | 50 |
| FREAK-MCQ | 50 |
| V* Bench | 50 |
| RealWorldQA | 50 |
| SparBench-Tiny | 50 |
| MMSI-Bench | 50 |

Retain the original question inputs.

Do not force tool calls or action plans in the natural track.

Report all questions, including cases where no scheduling opportunity exists.

## 29. Add the essential B6 comparison

The natural evaluation currently emphasizes B1, B2, B3 and B7.

For evaluating the final mathematical contribution, B6 is particularly important because B7 falls back to or behaves like B6 when no relevant action plan is declared.

Add or expose a matched B6 natural comparison.

Prefer including it throughout the main natural evaluation.

If computational limits prevent this, provide a prospectively selected balanced subset across the six benchmarks.

The final result should distinguish:

- Benefit of the complete multi-agent architecture.
- Benefit of ordinary parallelism.
- Benefit of the existing budget-aware greedy scheduler.
- Additional benefit of the final Phase-4 scheduling methodology.

Update actual rollout counts after adding B6.

## 30. Plan-enabled agent evaluation

In addition to natural execution, provide a separate plan-enabled agent evaluation.

Use the existing action-plan tool and supported planning interface.

The coordinator should be encouraged to produce explicit legal tool-action dependencies and conditional branches.

Do not supply benchmark answers or future tool outcomes.

Compare B3, B6 and B7 under identical planning conditions.

Distinguish:

- Naturally generated plans.
- Prompt-enabled agent-generated plans.
- Frozen controlled benchmark-grounded plans.

This experiment is important because the central scheduling mechanism may otherwise rarely activate in natural VQA.

Provide a small and full configuration, preferably using existing conditional workload populations.

## 31. Practical capacity-conditioned information experiment

The latest development tests did not observe stronger conditioned separation or A4 activation.

Perform one bounded targeted development investigation to determine whether this is caused by:

- Lack of an applicable workload structure.
- Unsupported model assumptions.
- Physical resource mapping.
- An ineffective online adapter integration.
- The fact that normalized and physical information timing are identical in the current workloads.

Where feasible, construct a real-tool counterpart of the existing resource-delayed-information mathematical witness.

Use real visual tools and legal conditional branches.

Verify whether the adapter detects a stronger information-separation bound and whether A4 changes a scheduling decision.

Do not manufacture favorable measurements.

If the mechanism still does not activate, retain that negative result and proceed with the campaign.

Do not start a new research phase trying to force an improvement.

## 32. Conditional completion versus answer correctness

The fixed-plan E2 experiments primarily measure physical evidence execution.

Ensure the reports distinguish:

- Completion of required tool actions.
- Availability of required evidence.
- Successful final answer generation.
- Official benchmark correctness.

If a fixed-plan experiment does not produce and score a final VQA answer, do not report evidence completeness as answer accuracy.

Where the existing framework permits, add final-answer generation from the collected artifacts as an explicitly declared evaluation configuration.

Preserve the distinction between tool-execution-only and complete-agent latency.

## 33. Practical ablation accounting

Ensure the final evaluation includes:

| Ablation | Component |
|---|---|
| A0 | Full PARSEC-VL |
| A1 | No parallel execution |
| A2 | No speculation |
| A3 | No information-aware acquisition reasoning |
| A4 | No capacity-conditioned information reasoning |
| A5 | No joint completion-cost reasoning |
| A6 | No critical-path priority |
| A7 | No additional feedback propagation |
| A8 | No scenario grouping — not applicable online |
| A9 | No future-budget reservation |

Include A9 in the principal practical ablation analysis.

The development results indicate that future-budget reservation is one of the mechanisms that has actually changed physical completion outcomes.

Do not omit this important component merely because it was originally assigned to the supplementary ablation list.

Preserve all inactive ablations and their dispositions.

---

# PART VI — COMPLETE INDIVIDUAL EXPERIMENT SCRIPTS

## 34. Required script inventory

Reuse and finalize all individual Python entry points.

The researcher needs executable commands for every experiment without searching the repository.

Provide small-run and full-run commands for each applicable experiment.

## 35. Main-paper experiments

| ID | Experiment | Execution mode |
|---|---|---|
| E00 | System readiness and profiling | LIVE |
| E01 | Natural end-to-end VQA | LIVE |
| E01P | Plan-enabled agent evaluation | LIVE |
| E02 | Conditional scheduling | TRACE_REPLAY |
| E02L | Conditional physical execution | FIXED_PLAN_LIVE |
| E03 | Complete scheduling ablation | TRACE_REPLAY |
| E03L | Principal physical ablation | FIXED_PLAN_LIVE |
| E04 | Budget trade-off | TRACE_REPLAY |
| E04L | Physical budget trade-off | FIXED_PLAN_LIVE |
| E05 | Retained mathematical validation | RETAINED_EVIDENCE |
| E05b | Agent-grounded exact references | EXACT_REFERENCE |
| E06 | Agent behavior and applicability | TRACE_ANALYSIS |
| E08L | Principal physical resource contention | FIXED_PLAN_LIVE |

Use existing experiment identities where possible.

E01P is a suggested identity for the separate plan-enabled natural agent evaluation.

## 36. Supplementary experiments

Provide commands for:

| ID | Experiment |
|---|---|
| E04b | Deadline sensitivity |
| E03 extended | Additional ablations |
| E06 extended | Detailed agent behavior |
| E07 | Worker-count scaling |
| E08 | Resource-capacity and contention sensitivity |
| E08L extended | Supporting physical contention |
| E09 | Backbone generalization |
| E10 | Additional visual benchmarks |
| E10b | Authorized search benchmarks |
| E11 | Robustness and failure analysis |
| E12 | Adapted external method comparisons |
| E13 | Repeated seeds |
| E13b | Full-dataset expansion |
| E05 extended | Complete mathematical evidence |
| E05b extended | Additional exact scheduling references |

Keep authorization-dependent experiments explicitly optional.

## 37. Individual command requirements

For every experiment, provide:

1. Small-run command.
2. Full-run command.
3. Execution-plan preview command.
4. Resume command.
5. Report-generation command.
6. Result-audit command.
7. Output directory.

Where an experiment supports both physical execution and replay, provide commands for both.

Do not hide the execution mode inside an undocumented configuration.

## 38. Individual ablation commands

Provide separate executable commands for:

```text
A0
A1
A2
A3
A4
A5
A6
A7
A9
```

Provide:

- Complete main-paper ablation sweep.
- Complete supplementary ablation sweep.
- Individual variant runs.
- Physical ablation runs.
- Replay ablation runs.

A8 should receive an explicit NOT_APPLICABLE disposition.

Do not create a fake online scenario-grouping ablation.

## 39. Additional sensitivity commands

Provide individual commands for:

- Tight, moderate and loose budgets.
- Tight, moderate and loose deadlines.
- One, two and four worker agents.
- Shared and dedicated physical tool resources, where supported.
- Model estimation perturbations.
- Controlled tool failures.
- Delayed observations.
- Incorrect speculative predictions.
- Reduced resource capacity.
- Insufficient budget.
- Repeated seeds.

These should reuse the existing experiment infrastructure.

---

# PART VII — FOUR MASTER EXECUTION SCRIPTS

## 40. Required final master wrappers

The researcher specifically requires four executable scripts:

```text
run_main_small.sh

run_main_full.sh

run_supplementary_small.sh

run_supplementary_full.sh
```

Place them in an appropriate repository directory, preferably:

```text
scripts/parsec_vl/experiments/launchers/
```

These should be convenient shell wrappers around the existing Python experiment runners.

Retain the original Python entry points.

Do not duplicate the experiment orchestration logic unnecessarily.

## 41. Master script 1 — Main-paper small

Required filename:

```text
run_main_small.sh
```

Default behavior:

1. Activate the correct project environment.
2. Verify service availability.
3. Verify authorized GPU configuration.
4. Verify the frozen E0 profile.
5. Prepare or load frozen sample manifests.
6. Preview actual workload.
7. Execute the small main-paper campaign.
8. Use approximately 10–12 distinct example identities per applicable population.
9. Run all principal methods.
10. Run principal ablations.
11. Run physical counterparts.
12. Run budget trade-off experiments.
13. Run necessary exact references.
14. Analyze agent behavior.
15. Run principal contention experiments.
16. Generate reports, tables and figures.
17. Run the strict scientific audit.

The small run must retain meaningful experimental comparisons rather than execute only B7.

## 42. Master script 2 — Main-paper full

Required filename:

```text
run_main_full.sh
```

Execute the complete declared main-paper evaluation.

Include:

- Full natural benchmark population.
- All principal matched scheduling methods.
- Complete conditional replay population.
- Declared physical conditional population.
- Principal physical and replay ablations.
- Budget trade-off.
- Mathematical validation.
- Agent-grounded references.
- Applicability analysis.
- Principal physical contention evaluation.
- Automatic final reporting.

Reuse scientifically identical results where permitted.

Do not silently reduce the full sample population.

## 43. Master script 3 — Supplementary small

Required filename:

```text
run_supplementary_small.sh
```

Use approximately 10–12 distinct examples per applicable supporting population.

Include:

- Additional ablations.
- Deadline sensitivity.
- Agent scalability.
- Resource sensitivity.
- Additional local benchmarks.
- Robustness.
- Repeated seeds.
- Supporting mathematical validation.
- Additional statistical analysis.

Reuse the corresponding main-paper small-run evidence.

Mark optional unavailable experiments explicitly.

## 44. Master script 4 — Supplementary full

Required filename:

```text
run_supplementary_full.sh
```

Execute the complete declared supplementary experimental campaign.

Include every supported supplementary experiment.

Authorization-dependent experiments should be clearly gated.

The script must accept the corresponding main-paper full-run directory for result reuse.

Generate a complete supplementary report and paper-ready exhibits.

## 45. Meaning of full mode

The currently implemented full mode uses the complete declared experimental samples, including 50 questions per principal dataset.

This is not the same as evaluating every question in every official dataset.

Clearly distinguish:

```text
SMALL
FULL_PLANNED
FULL_DATASET
```

The four principal wrappers should default to the previously designed small and full-planned campaigns.

Also expose an explicit full-dataset option for running every available official benchmark item.

Before enabling full-dataset mode, print:

- Exact available question count per dataset.
- Number of matched method configurations.
- Number of physical executions.
- Expected computational requirements.
- Additional scoring requirements.

Do not silently interpret the previous 300-question full population as the complete official benchmark suite.

## 46. Common master wrapper options

Provide practical options equivalent to:

```text
--run-id
--resume
--plan-only
--execute
--gpus
--replicas
--profile
--main-run
--priority
--experiments
--skip-experiments
--max-wall-seconds
--max-workers
--full-dataset
--include-optional
--allow-external-search
```

Document which options apply to which wrappers.

Use explicit execution confirmation for expensive campaigns.

## 47. Self-contained startup behavior

The researcher should not have to manually define `$PROF`, `$P` or `$OUT` before every command.

The wrapper should resolve:

- Repository root.
- Virtual environment.
- Required Python path.
- OR-Tools path.
- Experiment directory.
- Output directory.
- Frozen calibration profile.
- Existing services.
- GPU allocation.
- Run identity.

If required configuration is unavailable, fail with an actionable message.

Do not continue with missing services or an invalid profile.

## 48. OR-Tools persistence

The comparator installation currently exists at:

`/tmp/parsec-budgeted-ortools`

This path may disappear after a reboot.

Verify its availability before exact-reference experiments.

Support:

```text
PYTHONPATH=/tmp/parsec-budgeted-ortools:$PWD
```

Where possible, prepare a persistent dependency location using an authorized existing project environment.

Do not silently install packages during every campaign.

Provide a separate documented dependency-recovery command.

---

# PART VIII — EXECUTION ORDER AND COMPUTATIONAL EFFICIENCY

## 49. Prioritized scheduling

The master scripts must execute experiments in an order that maximizes the probability of obtaining the main scientific evidence before optional studies.

### P0 — Essential

1. E0 profiling and configuration freeze.
2. E1 natural evaluation.
3. Plan-enabled agent evaluation.
4. E2L physical conditional execution.
5. E3L principal physical ablations.
6. E4L physical budget trade-off.
7. E5 and E5b mathematical evidence.
8. E6 scheduling applicability.
9. E8L principal physical contention.

### P1 — Important supporting studies

- Large replay populations.
- Additional ablations.
- Deadline sensitivity.
- Worker scaling.
- Resource sensitivity.
- Extended visual benchmarks.
- Robustness.
- Repeated seeds.

### P2 — Optional

- Additional backbones.
- Authorized search workloads.
- External framework comparisons.
- Full-dataset expansion.

Do not allow optional studies to consume the resources needed for the principal evaluation.

## 50. Balanced partial execution

If a campaign is interrupted, the completed results should still contain useful matched comparisons.

Avoid running:

```text
All B1 questions

Then all B2 questions

Then all B3 questions

Then all B7 questions
```

An interruption could leave no valid comparisons.

Prefer completing matched method blocks for each question or a balanced group of questions.

Randomize or counterbalance method order using a frozen seed.

Apply the same principle to ablations and budget configurations.

## 51. Concurrent CPU and GPU campaigns

Where safe, run CPU-only experiments alongside live GPU experiments.

For example:

- Existing mathematical evidence aggregation.
- Exact reference computations.
- Replay scheduling.
- Statistical analysis.

Limit background CPU workers according to measured system capacity.

Do not introduce contention that invalidates the live latency measurements.

## 52. Reduce repeated calibration

Run full E0 once per compatible deployment configuration.

Reuse the frozen profile across:

- Main small.
- Main full.
- Supplementary small.
- Supplementary full.

Do not rerun calibration automatically unless:

- The deployment changes.
- Model or tool versions change.
- Resource mappings change.
- The profile is unavailable.
- A documented validity check fails.

If the existing master includes E00 internally, ensure it does not duplicate profiling unnecessarily.

## 53. Pre-generated plans

Generate and validate the required conditional action plans once.

Freeze them before their experimental use.

Reuse the same plans across:

- E2.
- E3.
- E4.
- E5b.
- E8.
- Relevant supplementary experiments.

Do not regenerate different plans for different scheduler baselines.

Keep plan-generation cost and provenance.

## 54. Runtime estimation

The current reports list approximately:

- 457 main small new rollouts.
- 2,262 main full new rollouts.
- 1,303 supplementary small rollouts.
- 3,468 supplementary full rollouts.

These counts may change after adding B6, plan-enabled evaluation and additional practical ablations.

Recalculate them.

Clearly distinguish:

- Raw configuration count.
- Distinct questions.
- Distinct plans.
- Reused configurations.
- Unsupported configurations.
- Physical agent rollouts.
- Replay executions.
- Exact-reference calls.
- Report-only tasks.

Estimate runtime only after measuring the selected deployment's throughput.

Report optimistic and conservative estimates based on observed variability.

Do not present a speculative runtime as guaranteed.

---

# PART IX — CHECKPOINTING, RESUME AND FAILURE RECOVERY

## 55. Concurrent-safe checkpointing

Multiple replicas must not corrupt the same result file.

Implement or verify:

- Unique rollout identifiers.
- Atomic checkpoints.
- Safe concurrent writes or separate shard files.
- File locking where necessary.
- Duplicate-result detection.
- Central merge validation.
- Trace-directory isolation.

An interrupted worker must not corrupt completed results from another replica.

## 56. Resume behavior

The four master scripts must support:

```bash
bash run_main_full.sh --resume --run-id <existing-run>
```

and equivalent commands for the other wrappers.

Resume should:

- Verify configuration compatibility.
- Load completed rollout identities.
- Skip completed valid records.
- Retry eligible blocked records.
- Preserve previous errors.
- Avoid duplicate charging.
- Reassign incomplete tasks safely.

Do not rerun every completed question after a service failure.

## 57. Service interruption

If one replica becomes unavailable:

- Stop assigning new jobs to it.
- Preserve its completed results.
- Mark its active jobs appropriately.
- Checkpoint the campaign.
- Continue independent work on healthy replicas when scientifically compatible.
- Record any changed deployment.

Do not silently migrate a matched latency-comparison arm to a non-equivalent deployment.

## 58. Memory failures

Implement appropriate handling for:

- CUDA OOM.
- Model service unavailable.
- Tool timeout.
- Tool process failure.
- Router failure.
- Artifact unavailable.
- Invalid action plan.
- Budget exhaustion.
- Exact-reference timeout.

Preserve these outcomes as experimental dispositions.

Do not silently discard failed questions.

Do not automatically reduce image resolution, model context or tool quality for only one method.

Any changed configuration requires explicit recording.

---

# PART X — AUTOMATIC RESULT REPORTING

## 59. Report after every experiment

Every individual experiment must automatically generate:

```text
REPORT.md
PAPER_FINDINGS.md
VERIFICATION.md
summary.json
raw_results.jsonl
results.csv
```

Include all applicable:

- Official benchmark scores.
- Answer correctness.
- End-to-end latency.
- Evidence-ready latency.
- Resource-drain time.
- Expenditure.
- Token consumption.
- Physical tool calls.
- Speculative calls.
- Budget compliance.
- Deadline compliance.
- Joint success.
- Scheduling overhead.
- Mechanism activation.
- Fallback frequency.
- GPU utilization.
- Errors.
- Timeouts.
- Confidence intervals.

Reports must distinguish physical, replay and exact-reference results.

## 60. Progress reporting

During a long campaign, periodically update:

```text
campaign_progress.json
CAMPAIGN_PROGRESS.md
```

Include:

- Total planned configurations.
- Completed configurations.
- Remaining configurations.
- Current experiment.
- Active replicas.
- GPU assignment.
- Success count.
- Failure count.
- Timeout count.
- Reused count.
- Elapsed time.
- Recent throughput.
- Estimated remaining workload.
- Current blockers.

Use measured throughput for remaining-time estimates.

Ensure the researcher can inspect progress without interrupting execution.

## 61. Four principal aggregate reports

Each master wrapper must produce a corresponding aggregate report.

For example:

```text
MAIN_PAPER_SMALL_RESULTS.md

MAIN_PAPER_FULL_RESULTS.md

SUPPLEMENTARY_SMALL_RESULTS.md

SUPPLEMENTARY_FULL_RESULTS.md
```

The reports should identify:

- Experimental setup.
- Completed coverage.
- Principal findings.
- Strong baseline comparisons.
- Ablation results.
- Statistical uncertainty.
- Negative outcomes.
- Practical limitations.
- Suitable manuscript result statements.

Small-run results must be labeled PILOT or MINOR, not final confirmatory findings.

## 62. Publication-ready tables and figures

Generate:

- LaTeX tables.
- Markdown tables.
- CSV tables.
- JSON summaries.
- Vector PDF figures.
- PNG previews.

Principal exhibits should include:

1. Natural benchmark performance.
2. Plan-enabled agent performance.
3. Conditional physical execution.
4. Main scheduling ablations.
5. Budget–latency trade-off.
6. Correct-within-budget-and-deadline success.
7. Agent-grounded exact-reference comparison.
8. Physical execution timeline.
9. Scheduler applicability and activation.
10. GPU and scheduler overhead.

Supplementary exhibits should cover all supporting experiments.

## 63. Final result index

Generate:

```text
PAPER_RESULTS_INDEX.md
```

For every main-paper and supplementary result, provide:

- Experiment identifier.
- Final numerical result.
- Exact denominator.
- Raw data location.
- Statistical analysis location.
- Figure or table location.
- Execution mode.
- Permitted scientific interpretation.

The researcher should be able to use this file directly while writing the abstract, introduction, methodology, results and discussion.

---

# PART XI — SCIENTIFIC CLAIM VALIDATION

## 64. Natural applicability

Report the fraction of natural benchmark questions where:

- No tools are called.
- One tool is called.
- Multiple tools are called.
- An explicit action plan is declared.
- Conditional actions are available.
- The mathematical adapter is reached.
- The supported model applies.
- A relevant deduction is generated.
- A physical scheduling decision changes.

Do not equate adapter invocation with a benefit from the proposed method.

## 65. Methodological attribution

Separate the effects of:

- Multi-agent architecture.
- Ordinary parallel execution.
- Critical-path prioritization.
- Speculation.
- Budget protection.
- Necessary acquisition reasoning.
- Capacity-conditioned information reasoning.
- Joint objective optimization.
- Feedback propagation.

The pilot evidence suggests that budget reservation has been practically important.

Capacity-conditioned information reasoning remains unverified in physical development runs.

The full evaluation must report these differences accurately.

## 66. Strong negative results

Preserve all results where:

- B3 matches or outperforms B7.
- B6 matches or outperforms B7.
- Speculation increases expenditure.
- The proposed scheduler increases latency.
- The adapter does not activate.
- A4 has no effect.
- All methods miss a deadline.
- All methods fail a tool.
- Natural agent plans remain unavailable.

Do not optimize the evaluation population to remove unfavorable outcomes.

## 67. Mathematical result interpretation

The existing theoretical results remain relevant:

- X7 closes 24 of 106 earlier gaps exactly.
- X9 closes or materially reduces 68 of 106.
- X11 closes or materially reduces 88 of 106.

These are scheduling optimization-bound results.

They are not measured agent latency improvements.

Keep the theoretical evidence separate from the new practical results.

---

# PART XII — FINAL COMMAND CATALOG

## 68. Copy-paste requirement

This is one of the most important deliverables.

The researcher does not want to manually reconstruct commands from multiple documents.

Create:

```text
docs/icaps2027/agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md
```

Every command must be complete enough to copy directly into the repository terminal.

Avoid unexplained placeholders.

Use automatically generated dates and run identities where useful.

Provide actual paths and supported arguments.

## 69. Section A — Environment and service commands

Include exact commands for:

1. Activate environment.
2. Inspect all four GPUs.
3. Inspect service status.
4. Start the authorized two-GPU configuration.
5. Start the authorized four-GPU configuration.
6. Verify both replicas.
7. Verify strict preflight.
8. Stop only managed experiment services.
9. Recover unavailable services.
10. Restore the OR-Tools dependency if needed.

## 70. Section B — Calibration commands

Include exact commands for:

- Full E0 profiling.
- E0 profile verification.
- Replica comparison.
- Resource contention profiling.
- Budget calibration.
- Deadline calibration.
- Plan generation.
- Plan validation.
- Manifest generation.
- Configuration freezing.

## 71. Section C — Individual main-paper experiments

For each main experiment, provide two commands:

```text
SMALL RUN
FULL RUN
```

Also provide live and replay alternatives where applicable.

## 72. Section D — Individual supplementary experiments

For each supplementary experiment, provide:

```text
SMALL RUN
FULL RUN
```

Include the corresponding dependency and authorization requirements.

## 73. Section E — Individual ablations

Provide separate commands for every implemented ablation.

Provide one command for the complete main-paper ablation sweep and one for the complete supplementary sweep.

## 74. Section F — Four master commands

The final report should contain four prominently displayed commands.

For example:

### Main paper — Small

```bash
bash scripts/parsec_vl/experiments/launchers/run_main_small.sh \
    --gpus 0,1,2,3 \
    --execute
```

### Main paper — Full

```bash
bash scripts/parsec_vl/experiments/launchers/run_main_full.sh \
    --gpus 0,1,2,3 \
    --execute
```

### Supplementary material — Small

```bash
bash scripts/parsec_vl/experiments/launchers/run_supplementary_small.sh \
    --gpus 0,1,2,3 \
    --execute
```

### Supplementary material — Full

```bash
bash scripts/parsec_vl/experiments/launchers/run_supplementary_full.sh \
    --gpus 0,1,2,3 \
    --execute
```

These commands describe the intended interface.

Implement and verify the actual working interface before reporting them.

If supplementary execution requires a main-run directory, either resolve the compatible main run automatically and display the selected identity, or provide the exact argument.

Do not silently select an incompatible run.

## 75. Section G — Resume commands

Provide exact commands to resume:

- Main small.
- Main full.
- Supplementary small.
- Supplementary full.
- Individual interrupted experiments.

Explain how the researcher can locate the run identity.

## 76. Section H — Report and audit commands

Provide commands to:

- Regenerate reports.
- Aggregate results.
- Regenerate tables.
- Regenerate figures.
- Audit an existing run.
- Merge replica shards.
- Inspect failed jobs.
- Inspect incomplete jobs.
- Extract paper-ready evidence.

These commands must not trigger new model calls.

## 77. Section I — Full-dataset commands

Provide an explicitly optional section for evaluating complete official benchmark datasets rather than the previously declared sampled populations.

Include:

- Full-dataset main benchmark evaluation.
- Full-dataset supplementary benchmark evaluation.
- Exact sample counts.
- Scoring requirements.
- Estimated additional workload.
- Resume behavior.

Do not automatically launch these workloads.

---

# PART XIII — SMOKE VERIFICATION

## 78. Scope of new verification

Do not repeat previous verified experiments unnecessarily.

Perform only the tests needed to verify the new four-GPU execution controller and master wrappers.

Use one or two development examples.

If additional configurations are necessary, reuse the same examples.

## 79. Required verification cases

Verify:

1. GPU authorization enforcement.
2. Independent service endpoints.
3. Replica A functionality.
4. Replica B functionality, if authorized.
5. Concurrent independent rollouts.
6. Correct result assignment.
7. Correct physical resource mapping.
8. No duplicate rollout execution.
9. Identical configuration comparison.
10. Automatic reporting.
11. Resume after interruption.
12. Missing service behavior.
13. Missing profile behavior.
14. Strict result auditing.
15. All four wrapper interfaces.
16. Individual experiment command interfaces.

Plan-only previews of full and small campaigns are permitted.

Do not execute their complete workloads.

## 80. Four-GPU correctness gate

Do not mark the four-GPU configuration ready unless:

- GPUs 0–3 are authorized.
- All selected services use the intended GPUs.
- Both execution replicas work where selected.
- Model and tool endpoints are isolated.
- No cross-replica routing errors occur.
- Result identities are preserved.
- No checkpoint corruption occurs.
- Physical resource accounting is correct.
- Scientific latency comparisons remain valid.
- Smoke audit has no unresolved failures.

If this gate cannot pass, deliver the verified two-GPU fallback and accurately state the remaining blocker.

---

# PART XIV — OPTIONAL EXPERIMENTS AND AUTHORIZATION

## 81. Second backbone

E9 currently lacks a second authorized backbone.

Do not delay the principal evaluation for this reason.

Prepare the exact commands and configuration required if an additional locally cached backbone becomes available.

No new model downloads without authorization.

## 82. External search

E10b remains authorization-dependent.

Do not automatically enable:

- Paid text search.
- External web visits with charges.
- Reverse-image search.
- Paid LLM judges.

The earlier 1,500-call budget does not automatically renew.

Include search experiments only after explicit authorization and exact expenditure accounting.

## 83. Local judge

If a local Qwen judge is used for open-ended datasets:

- Verify the actual judge configuration.
- Record the model version and prompt.
- Preserve the original judging protocol where possible.
- Disclose the deviation from the upstream judge.
- Avoid using inconsistent judges across compared methods.

Do not conflate locally judged scores with exact-match scores.

---

# PART XV — REQUIRED FINAL DELIVERABLES

## 84. Four executable wrapper scripts

Deliver:

```text
scripts/parsec_vl/experiments/launchers/run_main_small.sh

scripts/parsec_vl/experiments/launchers/run_main_full.sh

scripts/parsec_vl/experiments/launchers/run_supplementary_small.sh

scripts/parsec_vl/experiments/launchers/run_supplementary_full.sh
```

Set appropriate executable permissions.

## 85. Supporting infrastructure

Provide or finalize:

- Four-GPU service configuration.
- Two-GPU fallback configuration.
- Replica endpoint configuration.
- Experiment dispatcher.
- Deployment-specific resource mapping.
- Full profiling workflow.
- Configuration freeze.
- Concurrent-safe checkpointing.
- Result-merging utilities.
- Progress reporting.
- Complete command catalog.

Reuse existing modules rather than duplicating them.

## 86. Final readiness report

Create:

```text
docs/ICAPS2027_AGENTIC_FINAL_CAMPAIGN_READINESS.md
```

Include:

- Current service health.
- Authorized GPU configuration.
- Selected deployment architecture.
- Deployment comparison.
- Measured smoke throughput.
- Final experimental inventory.
- Small-run counts.
- Full-run counts.
- Physical versus replay counts.
- Result reuse.
- E0 calibration requirements.
- Remaining scientific limitations.
- Exact execution commands.
- Output locations.
- Remaining authorization requirements.

## 87. Final researcher command file

Create:

```text
docs/icaps2027/agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md
```

This file must contain the complete terminal-ready command catalog.

The researcher should not need to read implementation code to launch an experiment.

## 88. Required structured completion summary

Return:

```text
OVERALL FINAL CAMPAIGN READINESS:

REPOSITORY PRESERVED:
FROZEN RESEARCH PRESERVED:

GPU 0 AUTHORIZED:
GPU 1 AUTHORIZED:
GPU 2 AUTHORIZED:
GPU 3 AUTHORIZED:

SELECTED GPU DEPLOYMENT:
TWO-GPU FALLBACK:
FOUR-GPU CONFIGURATION:

REPLICA A:
REPLICA B:
ENDPOINT ISOLATION:
RESOURCE ACCOUNTING:
CROSS-SERVICE CONTENTION VERIFIED:

CONCURRENT ROLLOUT VERIFICATION:
MEASURED THROUGHPUT:
MEMORY USAGE:
CPU WORKER CONFIGURATION:

FULL E0 COMMAND READY:
FULL E0 EXECUTED:
PROFILE FREEZE:
NATURAL HOOK PROFILE INTEGRATION:
DISTINCT BUDGET CONFIGURATIONS:
DEADLINE CALIBRATION:

NATURAL B6 COMPARISON:
PLAN-ENABLED AGENT EXPERIMENT:
PHYSICAL CAPACITY MECHANISM:
A4 ACTIVATION:
A9 ACTIVATION:

MAIN INDIVIDUAL SCRIPTS:
SUPPLEMENTARY INDIVIDUAL SCRIPTS:
INDIVIDUAL ABLATION SCRIPTS:

MAIN SMALL WRAPPER:
MAIN FULL WRAPPER:
SUPPLEMENTARY SMALL WRAPPER:
SUPPLEMENTARY FULL WRAPPER:

FULL-DATASET OPTION:
PLAN-ONLY VERIFIED:
RESUME VERIFIED:
CONCURRENT CHECKPOINTING:
RESULT REUSE:

MAIN SMALL DISTINCT EXAMPLES:
MAIN SMALL NEW ROLLOUTS:

MAIN FULL DISTINCT EXAMPLES:
MAIN FULL NEW ROLLOUTS:

SUPPLEMENTARY SMALL NEW ROLLOUTS:
SUPPLEMENTARY FULL NEW ROLLOUTS:

LIVE ROLLOUT COUNTS:
REPLAY ROLLOUT COUNTS:
EXACT REFERENCE COUNTS:
UNSUPPORTED CONFIGURATIONS:

AUTOMATIC REPORTS:
PROGRESS REPORTING:
PAPER-READY TABLES:
PAPER-READY FIGURES:
FINAL RESULT INDEX:

TARGETED TESTS:
SMOKE AUDITS:
KNOWN LIMITATIONS:
REMAINING AUTHORIZATION REQUIREMENTS:

SMALL CAMPAIGN EXECUTED: NO
FULL CAMPAIGN EXECUTED: NO

RECOMMENDED FIRST COMMAND:

MAIN SMALL COMMAND:
MAIN FULL COMMAND:

SUPPLEMENTARY SMALL COMMAND:
SUPPLEMENTARY FULL COMMAND:

RESUME COMMAND:
RESULT AUDIT COMMAND:

OUTPUT DIRECTORY:
COMMAND CATALOG:
FINAL READINESS REPORT:
```

## 89. Final acceptance requirements

The assignment is complete when the researcher receives:

- A verified and efficient execution configuration.
- Four executable master wrappers.
- Copy-paste commands for every experiment.
- Separate small and full configurations.
- A full-dataset expansion option.
- All principal ablation commands.
- Automatic E0 profile checks.
- Automatic scientific reporting.
- Reliable multi-GPU checkpointing.
- Actual smoke verification.
- Accurate remaining limitations.

The researcher should be able to launch the final campaigns directly.

## 90. Final instruction

Do not spend another long research cycle developing new algorithms.

The mathematical methodology and experimental framework already exist.

Concentrate on:

- Computational efficiency.
- Correct four-GPU deployment.
- Experimental fairness.
- Reliable profiling.
- Practical mechanism activation.
- Simple execution.
- Result completeness.
- Reproducibility.
- Publication-ready reporting.

Prepare every script and command required for the final evaluation.

Do not execute the complete experimental campaigns yourself.

Begin final campaign preparation now.