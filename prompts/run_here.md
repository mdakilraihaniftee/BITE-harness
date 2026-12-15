# BICAS-VL — FINAL GPU-FIRST EXPERIMENT EXECUTION AND COMPLETE SCIENTIFIC RESULTS HANDOFF

## 1. Objective

Act as a senior research engineer, experimental scientist, mathematical optimization researcher and HPC deployment engineer.

We are completing the final experimental campaign for our ICAPS 2027 long paper:

**BICAS-VL: Budgeted Information-Aware Conditional Action Scheduling for Vision-Language Agents**

The research methodology and B8 algorithm have already undergone multiple independent reviews, correctness corrections and implementation revisions.

This is the final execution phase, not another research redesign.

The PI cluster currently appears to have four available GPUs. However, access may last only five to six hours.

Our priorities are:

- Obtain the maximum scientifically useful physical experimental results while PI GPUs are available.
- Complete all main-paper experiments.
- Complete essential supplementary experiments.
- Prepare optional additional experiments.
- Execute remaining CPU-only studies after the GPU campaign.
- Preserve compatibility with the already recovered TIGRIS deployment.
- Produce complete, auditable, publication-ready results.
- Provide separate copy-and-paste terminal commands for every experiment.

I will manually execute the large-scale experiments. You must prepare, test and validate their execution scripts.

## 2. Execution authorization

You are authorized to inspect the PI environment, prepare the execution infrastructure, and personally execute one or two bounded native development experiments using the four available GPUs.

You are not authorized to automatically launch the full independent confirmation campaign or expensive supplementary experiments.

After validating the bounded experiments, provide the complete operator command catalog.

I will decide which large-scale experiments to execute.

Do not return only a research proposal, pseudocode, hypothetical commands or an untested execution guide.

---

# PART A — PRESERVE THE EXISTING WORK

## 3. Repository and deployment information

PI repository:

`/home/ai5377/BITE-harness`

Current B8 worktree:

`/tmp/bite-bicas-vl-b8`

GitHub:

`https://github.com/mdakilraihaniftee/BITE-harness.git`

Published B8 branch:

`icaps_27-b8`

Approved B8 revision:

`c083cd73a679c54b48a96279e2da73e0ed32f937`

Preserved historical B7 revision:

`2379a2dcb46e71eef7a448e8710610c9a5d662c1`

Persistent release directory:

`/home/ai5377/BITE-harness/outputs/b8-tigris-release-20261210`

TIGRIS B8 checkout:

`/shared/rc/defake/agentic_security/BITE-harness-b8`

TIGRIS historical checkout:

`/shared/rc/defake/agentic_security/BITE-harness`

TIGRIS B8 environment:

`/home/ai5377/venvs/BITE-harness-b8-tigris`

Successful TIGRIS readiness fingerprint:

`ae17107059a94cdcd51eb468ff3173e717714acffc333e80e5570c12d0efba69`

TIGRIS CPU recovery job:

`1406773`

TIGRIS native smoke job:

`1406792`

The CPU recovery passed. The native smoke was submitted successfully and is awaiting GPU resources.

Do not cancel or modify the existing TIGRIS job.

## 4. Cross-platform compatibility is mandatory

The TIGRIS environment required substantial effort to recover.

Changes needed for PI execution must not destroy, overwrite or invalidate the existing TIGRIS deployment.

Use an isolated PI execution checkout or platform-specific adapter.

Requirements:

- Preserve both published Git revisions.
- Preserve the TIGRIS checkout.
- Preserve the TIGRIS Python environment and recovery bundles.
- Preserve ARM64 compiler and CUDA settings.
- Preserve existing model snapshots, tool revisions and scientific settings.
- Do not change dependency locks merely to accommodate PI.
- Do not modify source files being used by queued or running TIGRIS jobs.
- Do not automatically push new source changes.

Prefer platform-specific configuration over shared scientific-code modifications.

If changes to shared source are necessary, create a minimal separate patch and run the relevant regression tests.

Provide:

1. Exact changed files.
2. Reason for each modification.
3. PI validation result.
4. TIGRIS compatibility regression result.
5. Whether the change affects the environment fingerprint.
6. Whether fresh TIGRIS native validation would be required.

Do not claim native TIGRIS compatibility for an untested modified revision.

## 5. Known PI execution issue

The current B8 strict merge implementation requires workers to have distinct node names and job identities.

Inspect:

`openvlharness/parsec_vl/agentic/b8_registry.py`

Two PI replicas may occupy the same physical host while using disjoint GPU sets.

If necessary, implement a narrowly scoped platform-specific worker identity mechanism using:

- Physical host.
- Worker identity.
- Actual GPU UUIDs.
- Replica identity.
- Process or allocation identity.
- Hardware fingerprint.
- Inventory fingerprint.
- Source identity.

Preserve the existing TIGRIS distinct-node and Slurm-job requirements.

Do not fabricate hostnames or Slurm job IDs.

Strict merge must reject duplicate workers, overlapping simultaneous GPU allocations, duplicate scientific records and incompatible source or hardware identities.

Verify the complete PI production-worker path, not just a legacy fixed-plan smoke.

---

# PART B — GPU-FIRST EXECUTION STRATEGY

## 6. Fundamental execution ordering

Organize the campaign in this order:

### Phase I — Mandatory native readiness

- Hardware verification.
- Start and validate both service replicas.
- Bounded native smoke.
- Production-path validation.
- PI-specific E0 calibration.
- Contextual duration calibration.
- Physical development pilot.
- Mandatory readiness audits.
- Independent population and protocol freeze.

### Phase II — Main-paper GPU experiments

- Independent physical confirmation.
- Any necessary additional physical mechanism experiments.
- Complete main physical evidence preservation.

### Phase III — Supplementary GPU experiments

- Repeated physical timing.
- Physical contention.
- Physical ablations.
- Frozen agent-generated plans.
- Natural-agent experiments where supported.
- Additional physical benchmark evaluations.

### Phase IV — CPU-only experiments

- Exact conditional optimization.
- Independent modeled companion.
- Certificate-guided structural study.
- Mathematical and algorithmic ablations.
- Budget/deadline sensitivity.
- Scalability.
- Replay fidelity.
- Statistical analysis.
- Final reporting.

Do not launch resource-intensive optional CPU experiments during the limited PI GPU window if they could interfere with GPU inference.

Mandatory CPU prerequisites for physical execution must still be completed when needed.

For example, operating-point generation and pilot validation cannot be postponed until after confirmation.

Lightweight background preparation is allowed only when it does not reduce GPU throughput.

## 7. Use all four available PI GPUs

Immediately inspect:

```bash
nvidia-smi

nvidia-smi --query-gpu=index,uuid,name,memory.total,memory.free,driver_version --format=csv

nvidia-smi --query-compute-apps=gpu_uuid,pid,used_gpu_memory --format=csv
```

Also inspect CPU, RAM, disk and service availability.

Use the previously supported four-GPU architecture with two complete model/tool replicas, assuming the actual hardware passes readiness.

Illustrative allocation:

- Replica A: GPUs 0 and 1.
- Replica B: GPUs 2 and 3.

Verify the actual model/tool placement from the existing deployment configuration.

Do not assume four GPUs support four complete replicas.

Reuse:

- Existing Qwen3-VL model.
- SAM3.
- OCR.
- DA3.
- Local visual operations.
- Existing model cache.
- Existing benchmark assets.
- Existing compatible PI environment.

Do not introduce unnecessary downloads or scientific configuration changes.

## 8. Maximize physical throughput

Where supported:

- Keep both complete service replicas resident across successive experiments.
- Avoid repeated model initialization.
- Run both replicas concurrently.
- Use weighted sharding.
- Keep all matched methods and operating points for each investigation on the same replica.
- Preserve fair warmup and cache policies.
- Reuse immutable prepared inputs.
- Use durable incremental checkpoints.
- Avoid repeated physical inference for analysis-only experiments.

Do not change model precision, resolution, context length, answer generation settings or scientific semantics to obtain artificial speedups.

Do not reuse one method's result as another method's independent physical measurement.

## 9. Five-hour GPU availability window

Treat five hours as the primary allocation.

The sixth hour is contingency.

Record the actual start time.

Initial planning targets:

| Stage | Target |
|---|---:|
| Native readiness and bounded validation | 20 minutes |
| E0 and contextual calibration | 40 minutes |
| Physical development pilot and audit | 30 minutes |
| Independent main physical experiment | 160–180 minutes |
| Final checkpointing and handoff | 15–30 minutes |

These are provisional estimates, not measured results.

Update them using actual throughput.

If sufficient time remains after the independent core, execute the highest-priority supplementary GPU experiment that I authorize.

Do not consume the remaining GPU window running CPU-only studies.

---

# PART C — PERSONALLY VALIDATE THE EXECUTION PATH

## 10. Bounded experiment V01 — Native smoke

Personally run a small native smoke using representative development investigations.

Use all six principal methods:

- B3.
- B6R.
- B7.
- VTO.
- B8.
- B8-EarlyCommit.

Cover representative conditional observations, required artifacts, resource interactions and commitment timing.

Verify:

- Native model inference.
- Native tool execution.
- GPU residency.
- Artifact readiness.
- Observation adoption.
- Answer generation and scoring.
- Budget accounting.
- Deadline accounting.
- Timer execution.
- Witness verification.
- Fallback behavior.
- Service cleanup or safe continued residency.

Use both replicas where supported.

Record actual runtime and resource utilization.

## 11. Bounded experiment V02 — Production integration

Personally run a small production-format inventory on both replicas.

Use one or two representative development investigations, the six principal methods and the applicable operating points.

Exercise the actual final execution path:

- Inventory.
- Duration-profile loading.
- Nominal scheduling estimates.
- Conservative witness estimates.
- Replica assignment.
- Physical execution.
- Checkpointing.
- Resume.
- Strict merge.
- Statistical analysis.
- Evidence export.

If the required native profile has not yet been established, distinguish provisional integration validation from the actual native release gate.

Do not count these development investigations as independent confirmation.

## 12. Required validation report

Return:

| Experiment | Expected configurations | Completed | Scientific failures | Infrastructure failures | Actual duration | Audit status |

Also report:

- GPU memory usage.
- Startup time.
- Configuration wall time.
- Slowest configurations.
- Tool execution time.
- Answer generation time.
- Scheduler computation.
- Replica throughput.
- Any remaining compatibility issues.

Only provide a large-scale launcher as validated if its execution path has passed the appropriate bounded checks.

If a blocker remains, report it explicitly and provide the exact correction or remaining prerequisite.

---

# PART D — MANDATORY CALIBRATION AND PILOT

## 13. Native PI duration calibration

Use PI-specific timing data.

Do not substitute TIGRIS GH200 timing estimates for PI L40S timing estimates.

Reuse historical PI data only if its measurement contract, hardware, model, software and warmup provenance are compatible.

Run the minimum necessary fresh E0 profiling and bounded fixed-plan calibration.

The existing bounded calibration design supports up to 24 development investigations with two historical methods, giving up to 48 physical configurations.

Produce:

- Nominal contextual p50 estimates.
- Empirical p90 witness estimates.
- Hardware receipt.
- Cross-replica comparability.
- Individual held-out predictions.
- Calibration coverage.
- Contextual backoff.
- Compute allowance.
- Timing margin.
- Profile fingerprint.

Preserve slow grounding measurements and censored observations.

Empirical p90 estimates are not guaranteed upper bounds.

## 14. Physical development pilot

Prepare the exact pilot inventory:

8 investigations × 6 methods × 2 operating points = 96 physical configurations.

Use the existing four investigation families.

Verify:

- Budget and deadline feasibility.
- Conservative witness feasibility.
- Timing allowances.
- Shared duration information.
- EarlyCommit matching.
- Native scoring.
- Runtime instrumentation.

Provide a separate pilot execution command.

I will launch it after reviewing the bounded validation.

After the pilot, produce its strict audit and readiness receipt.

Do not proceed to the independent core without the required passing gate.

The pilot should measure actual deadline pressure, not be tuned repeatedly to force a particular baseline to fail.

## 15. Independent population freeze

Complete the historical exposure review using actual source records.

Include:

- Historical PI main and supplementary runs.
- Historical TIGRIS main and supplementary runs.
- Previous pilots.
- E0 and calibration populations.
- Previous B8 development.
- Newly executed PI validation and calibration.
- The physical pilot.
- Previously examined and rejected agent-generated candidates.

The historical TIGRIS main extraction currently reports 290 identities and 71 unresolved records.

Resolve the reported gaps through source-level evidence.

Do not delete them manually or invent coverage.

Freeze the independent population across eight datasets:

| Family | Datasets | Target investigations |
|---|---|---:|
| Grounding/counting | CountQA, FSC147 | 16 |
| Inspection/OCR | V*Bench, FREAK-MCQ | 16 |
| Spatial/depth | SparBench-Tiny, ERQA | 16 |
| Multi-image | MMSI-Bench, MindCubeBench | 16 |
| Total | Eight datasets | 64 |

Target eight investigations per dataset.

Bind the final population, source, hardware, profile, operating points, method configurations, statistical endpoints and pilot receipt.

If complete independence cannot be established, explicitly mark the blocker.

Do not relabel development experiments as independent confirmation.

Provide a separate development-only alternative if necessary so that limited GPU availability can still produce useful evidence.

---

# PART E — COMPLETE GPU EXPERIMENT PROGRAM

## 16. GPU experiment G01 — Independent main physical comparison

This is the highest-priority large-scale experiment for the paper.

Population:

64 independent investigations.

Methods:

- B3.
- B6R.
- B7.
- VTO.
- B8.
- B8-EarlyCommit.

Operating points:

- OP1.
- OP2.

Total:

64 × 6 × 2 = 768 physical configurations.

Use both qualified PI replicas.

Expected balanced workload:

384 configurations per replica.

Required scientific results:

- Joint evidence/deadline/budget success.
- Native VQA accuracy.
- Committed credits.
- Unnecessary credits.
- Evidence-ready latency.
- Answer-ready latency.
- Tool calls.
- Scheduler overhead.
- Witness validity.
- Reservation behavior.
- EarlyCommit differences.
- Physical cancellation opportunities.
- Actual cancellations.
- Failures and recovery.
- Per-family and per-dataset results.

This experiment supplies multiple main-paper tables and figures.

Do not rerun the same physical configuration merely to compute another metric.

## 17. GPU experiment G02 — Physical timing repetitions

Priority: highest supplementary physical experiment.

Proposed design:

16 frozen investigations × 3 methods × 2 operating points × 2 additional repetitions.

Target:

192 additional physical configurations.

Methods:

- B3.
- B6R.
- B8.

The original valid physical result may count as the first repetition.

Measure:

- Run-to-run latency variation.
- Deadline stability.
- Expenditure stability.
- Witness validity.
- Hardware timing variability.
- Reliability of the physical findings.

Freeze the repetition subset before examining method-specific outcomes.

Return exact executable counts after verifying the existing implementation.

## 18. GPU experiment G03 — Physical resource contention

Priority: high.

Proposed workload:

192 physical configurations, subject to the supported contention design.

Evaluate B8 and strong comparators under genuinely supported resource configurations.

Measure:

- Information availability.
- Delayed observations.
- Resource blocking.
- Forced acquisitions.
- Speculative expenditure.
- Deadline success.
- Evidence completeness.
- Scheduler effectiveness under contention.

Do not claim unsupported dedicated resources are physically deployed.

Preserve NOT_APPLICABLE conditions explicitly.

## 19. GPU experiment G04 — Physical ablation study

Proposed workload:

96 physical configurations.

Relevant methods may include:

- B8.
- VTO.
- B8-NoWait.
- B8-NoDelayRefine.
- B8-LevelB.
- Other already implemented and validated mechanism variants.

Freeze the exact subset and operating points before execution.

Measure whether:

- Verified waiting matters physically.
- Delayed commitment changes expenditure.
- Structural guidance changes actual dispatch.
- Computation affects tight deadlines.

Do not run redundant physical ablations when existing G01 comparisons already establish the same result.

## 20. GPU experiment G05 — Frozen agent-generated conditional plans

Proposed workload:

34 historically eligible frozen plans × 6 methods = 204 physical configurations.

Verify actual B8 compatibility and execution semantics.

Report:

- Original candidate count.
- Eligibility.
- Conditional-plan structure.
- Goal completeness.
- Scheduler applicability.
- Physical evidence success.
- Native answer accuracy.
- Expenditure.
- Latency.
- Meaningful scheduling intervention.

Historical development or previously accessed plans must remain labeled accordingly.

Do not claim independent confirmation from this reused population.

## 21. GPU experiment G06 — Plan-enabled natural VQA

Proposed workload:

144 physical configurations, subject to actual supported integration.

Measure:

- Conditional-plan declaration rate.
- Plan validity.
- Scheduler invocation.
- Meaningful intervention.
- Native accuracy.
- Latency.
- Tool expenditure.

This experiment is optional if B8 natural-agent integration remains incomplete.

Do not spend the limited PI GPU window implementing a new agent-planning architecture.

## 22. GPU experiment G07 — Larger natural-agent evaluation

Proposed workload:

480 physical configurations.

Use the existing natural-agent benchmark framework only if B8 integration is genuinely supported.

Otherwise retain historical B7 natural-agent results and report the limitation.

This experiment has lower priority than G01–G05.

## 23. GPU experiment G08 — Cross-platform replication

Proposed workload:

768 physical configurations plus platform-specific calibration and pilot requirements.

Use TIGRIS or another appropriately qualified platform.

This is a separate replication experiment.

Do not silently combine PI and TIGRIS runs into a single homogeneous physical campaign.

## 24. GPU workload planning table

Use these initial estimates only as planning assumptions.

| Experiment | Physical configurations | Estimated time using four PI GPUs |
|---|---:|---:|
| Native smoke and integration | Bounded | 15–30 minutes |
| E0 and contextual calibration | E0 + up to 48 | 30–60 minutes |
| Physical pilot | 96 | 20–45 minutes |
| G01 — Independent main comparison | 768 | 96–256 minutes |
| G02 — Timing repetitions | 192 | 30–65 minutes |
| G03 — Resource contention | Proposed 192 | 30–65 minutes |
| G04 — Physical ablations | Proposed 96 | 15–35 minutes |
| G05 — Frozen agent-generated plans | Proposed 204 | 45–90 minutes |
| G06 — Plan-enabled natural VQA | Proposed 144 | 60–120 minutes |
| G07 — Larger natural VQA | Proposed 480 | 3–6 hours |
| G08 — Cross-platform replication | 768 | Separate platform estimate |

Verify each workload against the executable registry.

Replace provisional estimates with measured throughput-based estimates.

Distinguish implemented experiments from proposed experiments that still lack execution support.

Do not invent executable counts.

---

# PART F — CPU EXPERIMENT PROGRAM AFTER GPU RUNS

## 25. General requirements

Once the physical GPU campaign stops, complete the CPU-only experiments.

These can run on PI or TIGRIS CPU allocations without requiring continued access to four GPUs.

Do not require physical inference for analyses that can consume completed records.

Use existing mathematical evidence and previous development outputs wherever scientifically valid.

## 26. CPU experiment C01 — Mathematical characterization and retained evidence

Preserve and analyze the existing Phase 1–4 mathematical results.

Include:

- Capacity-free exact characterization.
- Observe-early, commit-late normal form.
- Necessary acquisitions.
- Mandatory observation backbones.
- Latest-start bounds.
- Minimum sufficient budgets.
- Capacity-conditioned information separation.
- Finite-capacity necessary conditions.
- Joint deadline–charge bounds.
- Independently checkable certificates.
- Existing SMT verification.
- Counterexamples.
- Supported limitations.

Retain the 636 reported strict-below SMT UNSAT checks and associated evidence after checking provenance.

Do not rerun the entire theoretical campaign unnecessarily.

Expected incremental analysis time: approximately 15–30 minutes, excluding human proof review.

## 27. CPU experiment C02 — Corrected development comparison

Use the existing 96-plan corrected development results and 5,994 world-level records.

Report:

- B3.
- B6R.
- B7.
- VTO.
- B8.
- B8-EarlyCommit.
- Relevant modeled ablations.

Include:

- Robust success.
- Expected expenditure.
- Expected unnecessary expenditure.
- Completion.
- Full policy-construction overhead.
- Online decision overhead.
- Nonanticipativity.
- Historical regression.

Existing evidence is available.

Estimated additional analysis: 15–30 minutes.

## 28. CPU experiment C03 — Independent modeled companion

Use the same frozen independent physical population.

64 plans × 6 methods × 2 operating points × 2 duration vectors.

Total:

1,536 modeled configurations before world expansion.

Evaluate nominal and conservative profiles separately.

Report robust world-complete feasibility, expected expenditure, completion, budget compliance, policy consistency and solver status.

Estimated runtime: 20–60 minutes.

## 29. CPU experiment C04 — Exact conditional references

Evaluate the constrained references under:

- TIMED.
- LOCAL_COMPLETION_EVENT.

Report:

- Robust optimum makespan.
- Minimum expected expenditure.
- Expected completion.
- Joint deadline and budget feasibility.
- Verified witnesses.
- Proven infeasibility.
- Search limits.
- Verified incumbents.
- Reference gaps.

Reuse references generated during operating-point preparation when their complete input identity matches.

Do not claim global optimality when search was limited.

Estimated incremental runtime: 20–45 minutes, subject to solver limits.

## 30. CPU experiment C05 — Certificate-guided structural search

This is the principal remaining distinctive mathematical computational experiment.

Compare:

1. Generic VTO.
2. VTO with Level B pre-search guidance.
3. VTO with Level E pre-search guidance.
4. Existing B8 post-search refinement.

Use state budgets:

- 250.
- 1,000.
- 4,000.

The proposed development workload is:

96 plans × 4 variants × 3 state budgets = 1,152 cells before additional operating points, duration vectors or theoretical witnesses.

Use the retained finite-capacity mathematical witnesses as an additional separate population.

Measure:

- Verified feasible policy rate.
- OPTIMAL proof rate.
- Search states.
- Root infeasibility.
- Pruning effectiveness.
- Time to first verified solution.
- Total computation.
- Reference gap.
- Objective quality.
- Actual policy changes.

Include deduction and verification computation in the comparison.

Every pruning rule must have justified soundness under the searched model.

Do not weaken VTO.

Retain null and negative results.

Estimated runtime: 30–120 minutes after implementation.

If implementation remains incomplete, report the exact blocker separately rather than implying the experiment is ready.

## 31. CPU experiment C06 — Budget/deadline sensitivity

Evaluate predeclared conditions covering:

- Tight budgets.
- Moderate budgets.
- Relaxed budgets.
- Tight deadlines.
- Slack deadlines.
- Coincident anchors.
- Infeasible controls.

Generate budget-success and deadline-success curves.

Report distinct effective configurations.

Estimated runtime: 20–45 minutes.

## 32. CPU experiment C07 — Waiting and commitment ablations

Evaluate:

- B8.
- B8-NoWait.
- B8-NoDelayRefine.
- VTO.
- B8-LevelB.
- Other supported variants.

Reuse corrected development evidence when appropriate.

Measure the incremental effects of:

- Waiting-gate construction.
- Delay refinement.
- Structural deductions.
- Generic verified optimization.

Estimated runtime: 20–40 minutes.

## 33. CPU experiment C08 — TIMED versus event-driven comparison

Compare the exact policy classes and B8-Event if implemented.

Measure:

- Feasibility differences.
- Expenditure differences.
- Completion differences.
- Policy-class advantages on supported theoretical instances.

Previous evidence established equal optimal expenditure across the 96 development plans.

Preserve that result.

Do not manufacture a timer advantage.

Estimated runtime: 15–30 minutes.

## 34. CPU experiment C09 — Prospective and retrospective replay fidelity

Compare prospective duration-based predictions against actual physical results.

Separately evaluate retrospective replay using measured durations.

Report:

- Absolute latency error.
- Median percentage error.
- Success agreement.
- Confidence or interval coverage.
- Expenditure agreement.
- Policy differences.

Do not describe retrospective prediction as prospective performance.

Estimated runtime: 10–30 minutes.

## 35. CPU experiment C10 — Calibration analysis

Consume native calibration evidence.

Report:

- Contextual versus tool-only estimates.
- Per-tool errors.
- Bias.
- Interval coverage.
- Interval width.
- Grounding long-tail behavior.
- Grouped sample sizes.
- Plan-level coverage.
- Hardware differences.

Estimated runtime: 5–15 minutes.

## 36. CPU experiment C11 — Runtime witness validity

Consume physical traces.

Analyze:

- Compute-delay invalidation.
- Duration overruns.
- Artifact readiness delays.
- Timer lateness.
- Resource-model mismatch.
- Recovery.
- Fallback.
- Budget compliance.

Estimated runtime: 5–15 minutes.

## 37. CPU experiment C12 — Scalability and computation overhead

Evaluate supported conditional-model sizes and computational budgets.

Report:

- Policy construction time.
- Online decision time.
- Verification overhead.
- Structural deduction time.
- Search-state growth.
- Solution quality under limits.

Keep theoretical synthetic scalability results separate from visual benchmark results.

Estimated runtime: 20–60 minutes.

## 38. CPU experiment C13 — Statistical analysis

Consume the completed independent physical campaign.

Apply the frozen primary endpoints:

- E1: B8 versus B6R under OP2.
- E2: B8 versus EarlyCommit across both operating points.
- E3: B8 versus B7 under OP1.

Use the existing predeclared hierarchical paired outcomes.

Retain scientific failures.

Use exact sign tests, declared confidence intervals and Holm adjustment.

Report unconditional expenditure and joint success.

The jointly successful expenditure analysis remains supplementary.

Estimated runtime: 5–15 minutes.

## 39. CPU experiment C14 — EarlyCommit mechanism analysis

Use actual physical action traces.

Report:

- Verified timing contrasts.
- Observation opportunities.
- Actual cancellations.
- Unnecessary purchases avoided.
- Actual credit savings.
- Deadline and evidence trade-offs.
- Witness invalidations.
- Resource-interference changes.

Distinguish predicted opportunities from demonstrated physical savings.

Estimated runtime: 5–15 minutes.

## 40. CPU experiment C15 — Per-dataset and family results

Generate detailed tables for every benchmark dataset and investigation family.

Include:

- Population denominator.
- Joint success.
- Native accuracy.
- Expenditure.
- Evidence latency.
- Answer latency.
- Scientific failures.
- Infrastructure dispositions.

Estimated runtime: 5–10 minutes.

## 41. CPU experiment C16 — Reproducibility and final audit

Generate:

- Source manifests.
- Hardware manifests.
- Frozen populations.
- Profile fingerprints.
- Statistical protocol.
- Nonanticipativity receipts.
- Historical B7 regression.
- Budget safety checks.
- Checkpoint verification.
- Strict audit.

Estimated runtime: 10–20 minutes.

## 42. CPU workload summary

| Experiment | Estimated time |
|---|---:|
| C01 — Retained mathematical evidence | 15–30 min |
| C02 — Corrected development analysis | 15–30 min |
| C03 — Independent modeled companion | 20–60 min |
| C04 — Exact references | 20–45 min |
| C05 — Structural search | 30–120 min |
| C06 — Budget/deadline sensitivity | 20–45 min |
| C07 — Modeled ablations | 20–40 min |
| C08 — Policy-class comparison | 15–30 min |
| C09 — Replay fidelity | 10–30 min |
| C10 — Calibration analysis | 5–15 min |
| C11 — Runtime validity | 5–15 min |
| C12 — Scalability | 20–60 min |
| C13 — Statistical analysis | 5–15 min |
| C14 — EarlyCommit analysis | 5–15 min |
| C15 — Benchmark breakdown | 5–10 min |
| C16 — Reproducibility audit | 10–20 min |

These are provisional stage estimates.

Some studies reuse the same evidence and should not be executed redundantly.

Return the actual dependencies, executable workloads and expected total CPU wall time under supported parallel execution.

---

# PART G — OPERATOR SCRIPTS IN EXECUTION ORDER

## 43. Create a persistent operator directory

Create an organized directory under:

`/home/ai5377/BITE-harness/outputs/`

Suggested name:

`b8-final-gpu-first-campaign`

Use an immutable or versioned directory if that name already exists.

Include:

- Scripts.
- Inventories.
- Profiles.
- Receipts.
- Logs.
- Reports.
- Exports.
- Runtime estimates.
- Execution order.
- TIGRIS handoff instructions.

Do not store the only copies of important results under `/tmp`.

## 44. Required GPU scripts

Provide separate tested scripts in the following order.

| Script | Purpose |
|---|---|
| `00_check_pi_readiness.sh` | Verify hardware, environment and source |
| `01_start_replicas.sh` | Start both qualified service replicas |
| `02_native_smoke.sh` | Bounded native smoke |
| `03_validate_production_path.sh` | Bounded integration |
| `04_run_e0.sh` | Hardware-specific E0 |
| `05_run_contextual_calibration.sh` | Instrumented calibration |
| `06_prepare_pilot.sh` | Generate verified pilot inventory |
| `07_run_pilot.sh` | Execute 96 physical configurations |
| `08_audit_pilot.sh` | Strict pilot merge and readiness |
| `09_prepare_independent_population.sh` | Mandatory exposure review and freeze |
| `10_prepare_main_inventory.sh` | Generate core configuration inventory |
| `11_run_main_physical.sh` | Execute G01 |
| `12_audit_main_physical.sh` | Merge and audit physical core |
| `13_run_timing_repetitions.sh` | Execute G02 |
| `14_run_resource_contention.sh` | Execute G03 |
| `15_run_physical_ablations.sh` | Execute G04 |
| `16_run_frozen_agent_plans.sh` | Execute G05 |
| `17_run_plan_enabled_vqa.sh` | Execute G06 |
| `18_run_natural_vqa.sh` | Execute G07 |
| `19_checkpoint_and_release_gpus.sh` | Safely preserve results and release services |

These are requested script names, not assertions that they already exist.

Adapt the implementation to the actual repository.

Every unsupported script must be marked BLOCKED with its exact prerequisite or missing implementation.

Do not present a nonfunctional placeholder as an executable experiment.

## 45. Required CPU scripts

After the GPU scripts, provide:

| Script | Purpose |
|---|---|
| `30_cpu_math_evidence.sh` | C01 |
| `31_cpu_development_analysis.sh` | C02 |
| `32_cpu_modeled_companion.sh` | C03 |
| `33_cpu_exact_references.sh` | C04 |
| `34_cpu_structural_guidance.sh` | C05 |
| `35_cpu_budget_deadline_sensitivity.sh` | C06 |
| `36_cpu_ablations.sh` | C07 |
| `37_cpu_policy_class_comparison.sh` | C08 |
| `38_cpu_replay_fidelity.sh` | C09 |
| `39_cpu_calibration_analysis.sh` | C10 |
| `40_cpu_runtime_validity.sh` | C11 |
| `41_cpu_scalability.sh` | C12 |
| `42_cpu_statistics.sh` | C13 |
| `43_cpu_earlycommit_analysis.sh` | C14 |
| `44_cpu_dataset_breakdown.sh` | C15 |
| `45_cpu_reproducibility_audit.sh` | C16 |
| `49_run_all_cpu_studies.sh` | Optional dependency-aware CPU workflow |

The CPU master script may use appropriate parallel execution.

It must not start GPU services or request GPU inference.

It must recognize unavailable prerequisites and report blocked analyses without fabricating results.

## 46. Required report and handoff scripts

Provide:

- `90_export_tigris_handoff.sh`
- `98_generate_master_report.sh`
- `99_export_scientific_evidence.sh`

Every script must:

- Use actual absolute paths or a tested shared configuration file.
- Identify the source revision.
- Verify prerequisite receipts.
- Print expected configuration counts.
- Preserve previous results.
- Support checkpointing where applicable.
- Report output locations.
- Fail safely.
- Provide an explicit execution status.
- Generate logs and scientific summaries.

Do not leave undefined placeholders such as `$pilot_plans`, `$native_profile` or `$reviewed_corpus` for me to reconstruct.

If human approval or a specific input is necessary, the script must prompt clearly or stop with actionable instructions.

## 47. Exact copy-and-paste command catalog

Return one complete command block for each stage.

For example, the final operator guide should provide actual commands equivalent to:

```bash
bash /actual/persistent/path/scripts/00_check_pi_readiness.sh
```

```bash
bash /actual/persistent/path/scripts/11_run_main_physical.sh
```

```bash
bash /actual/persistent/path/scripts/34_cpu_structural_guidance.sh
```

Do not literally use `/actual/persistent/path/` in the final handoff.

Use real paths verified on PI.

For each command, provide:

- Purpose.
- Number of configurations.
- GPU or CPU requirement.
- Estimated duration.
- Expected output.
- Prerequisite.
- Expected successful completion message.
- Monitoring command.
- Resume command if applicable.

I want to select individual experiments manually without reconstructing arguments from previous documentation.

---

# PART H — TIME ESTIMATION AND SAFE STOPPING

## 48. Estimate actual runtime from your validation runs

Use measured native throughput.

Report:

- Service startup.
- Calibration.
- Physical wall time.
- Native answer generation.
- Mean and median configuration time.
- Tail latency.
- Slowest replica.
- CPU reference preparation.
- Audit and reporting.

Use the following arithmetic as an illustration:

| Mean configuration time per replica | 768 configurations on two replicas |
|---|---:|
| 10 seconds | 64 minutes |
| 15 seconds | 96 minutes |
| 20 seconds | 128 minutes |
| 25 seconds | 160 minutes |
| 30 seconds | 192 minutes |
| 40 seconds | 256 minutes |

These are not measured PI results.

Return optimistic, central and conservative runtime projections based on your actual tests.

Update the estimate after the physical pilot.

## 49. Prepare three selectable schedules

### Schedule A — Three GPU hours remaining

Prioritize the highest-value scientifically valid workload.

Do not bypass native calibration or the pilot.

### Schedule B — Five GPU hours available

Target:

- Native readiness.
- Calibration.
- Pilot.
- Main physical confirmation.
- Checkpointing and evidence preservation.

### Schedule C — Six GPU hours available

Complete Schedule B.

If the main physical core finishes and sufficient time remains, add the highest-value authorized supplementary physical experiment.

All three schedules must list exact commands, individual durations, cumulative durations and stopping points.

## 50. Safe stopping and checkpointing

Provide a mechanism to stop accepting new investigation groups before GPU access expires.

Preserve:

- Completed scientific records.
- Active configurations.
- Incomplete investigation groups.
- Remaining configuration inventory.
- Source and hardware identity.
- Checkpoints.
- Timing traces.
- Scientific and infrastructure dispositions.

Keep the matched investigation group intact where possible.

Do not select completed groups retrospectively according to favorable results.

Do not rerun unfavorable scientifically completed configurations.

Do not claim partial confirmation is complete.

## 51. TIGRIS continuation strategy

Preserve a clear handoff if PI GPU access ends.

Export:

- Frozen population identities.
- Generated plans.
- Exposure ledger.
- Completed PI results.
- Missing configurations.
- Source and configuration manifests.
- Statistical protocol.
- CPU-ready evidence.

TIGRIS must use its own native duration profile and compatible pilot.

Do not silently resume PI physical configurations on TIGRIS with changed duration assumptions and pool them as a homogeneous experiment.

Provide a scientifically justified choice between:

- Complete independent TIGRIS confirmation.
- Separate platform-specific replication.
- Predeclared platform-stratified evaluation.

Preserve all valid PI evidence.

Do not choose the primary platform based on favorable results.

---

# PART I — REQUIRED PAPER RESULTS

## 52. Main-paper result tables

Automatically generate the following.

### Table 1 — Mathematical characterization

Supported model assumptions, exactness, necessary conditions and certificate scope.

### Table 2 — Structural mathematical evidence

Forced acquisitions, latest-start bounds, closed or reduced reference gaps and certificate effectiveness.

### Table 3 — Modeled scheduling comparison

| Method | Duration vector | Operating point | Robust success | Expected credits | Unnecessary credits | Completion | Computation |

### Table 4 — Main physical comparison

| Method | Operating point | Evidence success | Joint success | VQA accuracy | Credits | Unnecessary credits | Evidence latency | Answer latency |

### Table 5 — EarlyCommit mechanism

| Method | Timing contrasts | Observation opportunities | Cancelled acquisitions | Unnecessary credits | Joint success |

### Table 6 — Statistical comparisons

| Endpoint | Comparison | Wins | Losses | Ties | Effect | 95% CI | Raw p-value | Holm-adjusted p-value |

### Table 7 — Exact reference comparison

| Policy class | Feasibility | Optimal credits | Expected completion | Robust makespan | Reference gap |

### Table 8 — Structural computational effectiveness

| Variant | State budget | Feasible rate | Optimal rate | Search states | Total computation | Objective gap |

Every table must show exact denominators and distinguish development, pilot and independent confirmation.

## 53. Main-paper figure data

Generate CSV or JSON data and plotting scripts for:

1. Budget versus joint success.
2. Deadline versus completion success.
3. Success–expenditure trade-off.
4. Physical observation and commitment timelines.
5. Structural search computation versus objective quality.
6. Physical scheduler overhead.
7. Per-family and per-dataset performance where space permits.

Do not fabricate favorable curves.

All figures must use actual measured or correctly modeled records.

## 54. Supplementary result tables

Include:

- Full per-dataset results.
- Full operating-point grid.
- Waiting and delay ablations.
- Level B and Level E comparison.
- TIMED versus event-driven comparison.
- Per-instance reference gaps.
- Duration prediction errors.
- Grounding-tail behavior.
- Prospective and retrospective replay fidelity.
- Timer and artifact delays.
- Witness invalidation and fallback.
- Runtime and scalability.
- Physical timing repetitions.
- Physical contention.
- Frozen agent-generated plans.
- Natural-agent applicability.
- Nonanticipativity.
- Budget safety.
- Historical B7 regression.
- Reproducibility and strict audit.

Generate optional experiment tables only when the corresponding evidence exists.

Mark unavailable experiments explicitly.

---

# PART J — REPORTS AND UPLOADABLE EVIDENCE

## 55. Every run must generate an individual report

Each experiment should produce:

- Experiment objective.
- Source revision.
- Hardware and platform.
- Population.
- Method configurations.
- Expected and completed workload.
- Runtime.
- Scientific outcomes.
- Failures.
- Audit status.
- Main findings.
- Limitations.
- Raw evidence paths.

Generate Markdown and machine-readable JSON or CSV.

The researcher should not need to manually inspect thousands of logs.

## 56. Consolidated master report

Generate:

`BICAS-VL-FINAL-MASTER-REPORT.md`

Include:

1. Executive scientific findings.
2. All completed main-paper results.
3. All completed supplementary results.
4. Mathematical evidence.
5. Physical evidence.
6. Modeled evidence.
7. Statistical analysis.
8. EarlyCommit results.
9. Structural contribution.
10. Benchmark results.
11. Calibration.
12. Runtime.
13. Null and negative findings.
14. Missing experiments.
15. Remaining scientific limitations.
16. Paper-ready claims and their supporting records.

The master report must work even when some experiments are incomplete.

Do not describe a partial campaign as complete.

## 57. Compact evidence exports

Create uploadable compressed archives such as:

- `BICAS-VL-main-paper-results.zip`
- `BICAS-VL-supplementary-results.zip`
- `BICAS-VL-mathematical-evidence.zip`
- `BICAS-VL-modeled-evidence.zip`
- `BICAS-VL-physical-evidence.zip`
- `BICAS-VL-calibration-evidence.zip`
- `BICAS-VL-execution-receipts.zip`

Include:

- Complete manifests.
- Frozen populations.
- Exposure ledgers.
- Source identities.
- Hardware identities.
- Duration profiles.
- Raw result JSONL.
- Action-level traces.
- Witness receipts.
- Native answers and scores.
- Statistical outputs.
- Publication-ready tables.
- Audit reports.
- Failure records.
- Relevant source modifications.

Exclude:

- Model weights.
- Complete image datasets.
- Redundant generated images.
- Unnecessary large binary artifacts.
- Duplicate service logs.
- Credentials.

Compress scientific records efficiently.

Generate SHA256 checksums and verify archive integrity.

Return exact persistent paths, sizes and transfer commands.

The evidence must be sufficient for independent numerical analysis by another research assistant or reviewer.

---

# PART K — FINAL RESPONSE REQUIRED FROM THE CODING AGENT

## 58. Report actual validation results

Return:

- Actual GPU availability.
- Actual two-replica allocation.
- Native validation results.
- Production-path integration results.
- Measured runtimes.
- Memory utilization.
- Throughput.
- Source changes.
- TIGRIS compatibility.
- Remaining blockers.

Do not invent test results.

## 59. Complete experiment catalog

Return one table containing every planned experiment:

| Order | Experiment ID | Scientific result | Physical count | Modeled count | GPUs | CPU requirement | Estimated time | Exact command | Output | Readiness |

Clearly separate:

- Mandatory native prerequisites.
- Main GPU experiments.
- Supplementary GPU experiments.
- CPU experiments.
- Analysis-only experiments.
- Existing retained evidence.
- Unimplemented or blocked experiments.

## 60. Terminal execution instructions

Return the actual copy-and-paste commands in this order:

1. Native readiness.
2. Service startup.
3. Bounded validation.
4. Calibration.
5. Pilot.
6. Independent freeze.
7. Main physical experiment.
8. Physical supplementary experiments.
9. Checkpoint and GPU release.
10. CPU experiments.
11. Statistical analysis.
12. Master report.
13. Compact evidence export.
14. TIGRIS handoff.

Provide each experiment separately.

Do not automatically execute the entire sequence.

## 61. Final timing and completion assessment

Report:

- Actual time already spent.
- Remaining GPU availability assumption.
- Estimated main physical completion.
- Estimated supplementary GPU completion.
- Estimated total CPU completion.
- Which experiments fit within three, five and six hours.
- Which experiments should move to TIGRIS.
- Which remaining experiments require additional implementation.

Provide the recommended sequence, but leave the decision to launch large-scale experiments to me.

---

# FINAL INSTRUCTION

Act immediately.

Personally validate one or two bounded native experiments.

Use the available four PI GPUs efficiently through two qualified complete replicas.

Preserve the already recovered TIGRIS environment and published source.

Prepare all main-paper and supplementary experiments as separate executable scripts.

Give me exact copy-and-paste terminal commands, configuration counts, expected scientific results and measured-throughput-based runtime estimates.

Prioritize GPU experiments first.

After the GPU campaign finishes, execute or provide the separate CPU-only experiment workflow.

Do not spend scarce GPU availability running optional CPU research.

Do not bypass mandatory scientific prerequisites.

Preserve every valid scientific result, including null and unfavorable outcomes.

Produce comprehensive individual reports, a consolidated master report and compact evidence archives.

The ultimate goal is to obtain the complete set of scientifically defensible results needed for our ICAPS 2027 paper, while retaining a reliable TIGRIS continuation path if the PI GPU window expires.