# BICAS-VL: TIGRIS Fast-Track Deployment and Queue-Efficient Experimental Execution

## 1. Primary objective

Our primary objective is now to minimize the total time required to finish the ICAPS 2027 experimental campaign.

Optimize the complete turnaround time:

Total turnaround = environment preparation + queue waiting + service initialization + experimental execution + verification.

The PI deployment works correctly. The SPORC deployment has already been implemented and passed local validation with 887 tests passing and nine skipped.

Do not discard or rebuild those implementations.

Extend the existing deployment to support TIGRIS efficiently, while retaining SPORC and PI as operational fallbacks.

The scientific methodology is finalized. This assignment concerns deployment, execution efficiency, parallelization and reliability only.

## 2. Repository and infrastructure

Repository:

https://github.com/mdakilraihaniftee/BITE-harness.git

Branch:

`icaps_27`

PI checkout:

`/home/ai5377/BITE-harness`

Shared RIT project storage:

`/shared/rc/defake/agentic_security/`

Target checkout:

`/shared/rc/defake/agentic_security/BITE-harness/`

TIGRIS login:

`ai5377@tigris.rc.rit.edu`

Account:

`defake`

Partition:

`tigris`

Expected architecture:

ARM64 / aarch64

Expected GPU:

NVIDIA GH200

Verify all infrastructure assumptions using actual cluster information.

Use the existing rc-kit v5 integration. Do not modify the master rc-kit or create an unrelated competing deployment framework.

## 3. Why TIGRIS is prioritized

RIT Research Computing reported historical average batch-job queue waits of approximately:

- SPORC: six hours.
- TIGRIS: 18 minutes.

These are historical cluster-wide statistics, not current GPU-specific guarantees.

The researcher prioritizes completing the experiments quickly rather than minimizing deployment effort alone.

Therefore, investigate TIGRIS as the preferred execution platform, but make the final decision using measured readiness, current resource availability, expected queue wait and actual execution throughput.

## 4. First inspect current cluster availability

Provide exact commands for the researcher to execute after interactive SSH and Duo authentication.

Collect:

- `hostname`
- `uname -m`
- `getconf GNU_LIBC_VERSION`
- `my-accounts`
- `sinfo`
- `sinfo -N -p tigris`
- `squeue --me`
- `squeue --me --start`
- Account-specific resource and QoS limits.
- GPU node topology.
- GPU memory.
- Available CPU cores and RAM.
- Current allocated and idle GPU capacity.
- Maintenance restrictions.
- Existing architecture-specific environments.
- Shared model and dataset caches.

Where supported, use Slurm submission test mode to estimate scheduling feasibility without launching unnecessary jobs.

Do not claim precise queue waiting times from historical averages.

## 5. Preserve the SPORC deployment

The existing SPORC implementation already includes:

- Locked dependencies.
- Isolated service environments.
- Slurm-aware GPU mapping.
- Job-scoped service supervision.
- Hardware-specific E0 profiles.
- Checkpointing and resume.
- Result validation.
- Four-GPU replicated execution.

Reuse these components wherever possible.

Maintain SPORC support and all existing PI behavior.

Introduce TIGRIS-specific changes only where necessary.

## 6. Investigate existing ARM64 environments first

Before installing anything, inspect the existing TIGRIS-compatible environments under:

`$HOME/venvs/`

and the existing project-specific deployment and cache directories.

Identify whether compatible versions of the following already exist:

- Python.
- PyTorch.
- CUDA runtime.
- vLLM.
- Transformers.
- FlashInfer.
- xFormers.
- SAM3.
- PaddleOCR-VL.
- Depth Anything 3.
- OR-Tools.
- Required native CUDA extensions.

Reuse compatible dependencies when their versions and provenance can be validated.

Do not modify unrelated projects or their environments.

Avoid rebuilding large packages unnecessarily.

## 7. Create architecture-specific environments

The SPORC x86_64 environments cannot simply be copied to TIGRIS.

Prepare reproducible ARM64 environments for the main harness and all required services.

Use the exact working dependency versions wherever compatible.

If a pinned dependency does not provide an ARM64 wheel:

1. Investigate an official compatible wheel.
2. Investigate an existing validated local build.
3. Investigate an official NVIDIA-compatible container.
4. Build from source only if necessary.
5. Document any required dependency substitution.

Choose the fastest reliable approach.

Do not silently change model weights, model revisions, numerical precision, image preprocessing or context length.

If a dependency substitution may affect scientific behavior, report it and verify equivalent inference before proceeding.

## 8. Avoid repeated model and dataset downloads

SPORC and TIGRIS share project and home storage.

Reuse the existing asset manifest and all verified files already present in shared storage.

The current asset inventory is approximately:

- Model checkpoints: 33.13 GB.
- Benchmark datasets: 5.21 GB.
- Retained mathematical evidence: additional small files.

Verify their checksums and revisions.

Download or transfer only missing assets.

Do not duplicate the same model checkpoints across individual replicas.

Keep architecture-specific environments and compiled artifacts separate, but share immutable model weights and dataset files.

Do not overwrite another project's cached assets.

## 9. Preferred architecture: one complete replica per GH200

Investigate whether one GH200 can simultaneously host:

- Qwen3-VL-8B-Instruct.
- SAM3.
- PaddleOCR-VL.
- Depth Anything 3.
- Camera trajectory tools.
- CPU Zoom tool.
- Local router.
- Agent executor.

Preserve the original Qwen context length of 131072.

Measure actual GPU memory usage rather than estimating only from model-weight sizes.

Validate:

- Model initialization.
- Peak inference memory.
- Long-context behavior.
- Large-image processing.
- Tool-service coexistence.
- Concurrent model and tool execution.
- Memory fragmentation.
- Actual physical tool throughput.
- Native answer scoring.

Adjust service-level memory allocation settings only when this preserves the original scientific model and inference configuration.

Do not silently reduce context length, quantize models or change input resolution to achieve single-GPU deployment.

If the complete replica cannot fit safely, investigate another supported deployment before committing to extensive engineering.

## 10. Prefer independent single-GPU Slurm jobs

The current four-GPU PI architecture runs two complete replicas on one machine.

On TIGRIS, prefer independent replicas, each using one allocated GPU and its own compute node.

Investigate execution with:

- One replica.
- Two replicas.
- Four replicas.
- Eight replicas, only if account limits, measured scaling and resource availability justify it.

Do not require all replicas to start simultaneously.

Use a Slurm job array or independent jobs with a bounded concurrency limit.

Each available worker should begin processing its assigned investigation shard immediately.

The researcher should not need to wait until every requested GPU becomes available.

Do not request excessive resources or submit duplicate campaigns to manipulate scheduling priority.

## 11. Implement deterministic experiment sharding

The current framework already supports replica-based execution.

Extend it to support multiple independently scheduled Slurm workers.

Required properties:

- Deterministic assignment by frozen investigation identity.
- Every method associated with one question or plan executes on the same worker.
- Matched experimental configurations remain together.
- Every assigned shard has independent checkpoints.
- No duplicate execution across shards.
- No lost configurations.
- Intentional timing repetitions remain independent.
- Scientific failures remain valid recorded outcomes.
- Infrastructure failures are retryable.
- Identical configuration reuse remains valid within its hardware scope.

Do not randomly distribute individual baseline arms across different hardware.

Do not generate different confirmatory populations on separate nodes.

## 12. Centralized experiment freeze

Create a single authoritative campaign manifest before distributing confirmatory execution.

Preserve the two-stage freeze:

Stage 1:

- Experimental protocol.
- Development-only hardware calibration.
- Dataset sample identities.
- Budget and deadline definitions.
- Primary statistical endpoints.

Stage 2:

- Frozen agent-generated plans.
- Eligibility dispositions.
- Plan fingerprints.
- Complete execution population.

All workers must consume the same verified freeze.

Do not independently regenerate agent plans on each node.

If PI confirmatory experiments have already started, preserve their existing plan files, freezes and outcomes.

Determine whether unfinished work can legitimately be continued under a different deployment. Do not silently merge incompatible physical timing populations.

## 13. Generate a TIGRIS-specific E0 profile

Do not use the PI or SPORC hardware timing profile as the TIGRIS-native profile.

Measure actual tool and model durations using development data.

The single-GPU combined-service architecture may introduce contention that differs from the existing two-GPU-per-replica architecture.

Measure:

- Warm and cold execution.
- Model-to-tool contention.
- Cross-tool contention.
- Queueing.
- Service duration.
- Peak GPU memory.
- Replica comparability.
- End-to-end agent throughput.
- Fixed-plan throughput.

Use the existing bounded calibration procedure.

If the architecture violates the physical resource assumptions, correct the deployment description and obtain approval for any required experimental-model changes.

Do not misrepresent the single-GPU topology as equivalent to the earlier separate-GPU topology.

## 14. Run a minimal physical smoke test

Use only development examples.

Execute one or two representative examples through:

- Natural agent inference.
- Visual grounding.
- OCR.
- Depth estimation.
- Camera and Zoom where applicable.
- B3.
- B6R.
- B7.
- Final-answer generation.
- Native scoring.
- Scheduler instrumentation.
- Strict auditing.

Verify that the complete model and tool stack works on the allocated GH200.

Do not execute the full small campaign again.

## 15. Measure actual throughput

Perform a bounded deployment benchmark comparing available configurations.

Record:

- Environment setup time.
- Service startup time.
- GPU memory usage.
- Natural rollouts per minute.
- Fixed-plan rollouts per minute.
- CPU replay throughput.
- Shared-storage overhead.
- One-replica throughput.
- Multi-replica throughput where available.

Compare against the retained PI measurements.

Do not claim speedups from theoretical GPU specifications.

Use actual measured throughput to estimate the remaining campaign duration.

## 16. Optimize time to paper-critical evidence

Prioritize the main-paper experiments:

P0:

- E01F — Frozen agent-generated plans.
- E02L — Physical conditional scheduling.
- E03L — Factorial and physical ablations.
- E04L — Physical budget trade-off.
- E05b — Mathematical references.
- E01 — Natural agent evaluation.
- E08L — Physical resource contention.
- E02F — Replay fidelity.
- E06 — Applicability and mechanism analysis.

Preserve the complete main experimental population.

Do not remove less favorable cases.

Schedule CPU-only experiments concurrently using appropriate CPU allocations.

Do not reserve GPUs for long CPU-only stages.

Once sufficient main results are available, automatically generate valid interim tables clearly marked incomplete.

This allows the researcher to begin manuscript preparation while the remaining experiments execute.

## 17. Supplementary experiments

Retain:

- Essential supplementary campaign.
- Complete supplementary campaign.
- Individual experiment execution.
- Optional exhaustive full-dataset execution.

Prioritize essential supplementary experiments after the main critical evidence.

Use separate job submissions where this improves scheduling and does not cause unnecessary initialization overhead.

Do not automatically download a new model backbone or enable paid search and external judges.

## 18. Checkpointing and recovery

TIGRIS does not provide generator-backed power for most nodes.

Unexpected interruptions must not destroy experimental progress.

Implement or verify:

- Frequent durable checkpoints.
- Atomic record writes.
- Per-worker execution logs.
- Restart-safe manifest validation.
- Completed-configuration skipping.
- Recovery of unfinished shards.
- Job-owned service cleanup.
- Safe result merging.
- Final strict audit.

Investigate whether requesting power-protected nodes materially increases waiting time.

Prefer normal checkpointed execution unless measured availability and reliability justify another choice.

## 19. Live progress monitoring

Preserve the existing progress dashboard.

Extend it to show distributed workers:

- Slurm job ID.
- Worker or shard identity.
- Pending, running, completed or failed state.
- Queue waiting time.
- GPU utilization.
- Service health.
- Completed configurations.
- Remaining configurations.
- Per-experiment progress.
- Measured throughput.
- Estimated remaining runtime.

Distinguish:

- Estimated queue start.
- Estimated execution completion.
- Completed scientific outcomes.
- Infrastructure failures.

When Slurm cannot estimate a start time, display UNKNOWN.

Do not fabricate an ETA.

## 20. Provide flexible launch configurations

Implement documented operator commands for:

- TIGRIS one-GPU smoke.
- TIGRIS one-replica campaign.
- TIGRIS two-replica campaign.
- TIGRIS four-replica campaign.
- TIGRIS eight-replica campaign, if validated.
- Main full campaign.
- Essential supplementary campaign.
- Complete supplementary campaign.
- CPU-only experiments.
- Individual physical experiments.
- Resume incomplete shards.
- Merge completed shards.
- Strict final audit.

Prefer extending the existing launcher interfaces rather than introducing competing implementations.

All commands must be verified against their actual argument parsers.

## 21. Establish an execution decision rule

Compare the following configurations:

A. Existing PI four-L40S execution.

B. SPORC four-A100 deployment.

C. SPORC H100 deployment, if available.

D. TIGRIS single-GH200 replica.

E. TIGRIS multiple independent GH200 replicas.

For each configuration, report:

- Environment readiness.
- Expected remaining preparation time.
- Current resource availability.
- Estimated queue waiting time, if available.
- Measured or explicitly hypothetical throughput.
- Predicted time to complete the main campaign.
- Predicted time to complete the supplementary campaign.
- Scientific compatibility.
- Operational risks.

Recommend the configuration with the lowest expected completion time, not simply the most powerful GPU.

Avoid waiting indefinitely for TIGRIS compatibility.

If a critical ARM64 dependency or memory problem cannot be resolved within a bounded deployment effort, switch to the earliest available validated alternative.

## 22. Preserve scientific correctness

Do not change:

- B7 methodology.
- Baseline behavior.
- Mathematical research.
- Agent prompts.
- Model weights.
- Dataset populations.
- Primary statistical endpoints.
- Eligibility rules.
- Experimental budgets.
- Previously frozen evidence.

Do not pool timing measurements from PI, SPORC and TIGRIS without explicitly accounting for their different deployment conditions.

All matched scheduling comparisons must use equivalent physical execution conditions.

If the single-GH200 deployment introduces materially different resource constraints, disclose the difference rather than hiding it.

## 23. Operational policy

Follow RIT Research Computing policies.

Develop and review deployment code on PI or another approved development environment.

Do not configure externally prompted AI-agent services on Research Computing infrastructure.

The researcher will perform SSH and Duo authentication.

The researcher must review and understand generated deployment scripts before executing them on RIT Research Computing resources.

Run model inference and experimental services only as job-scoped workloads inside authorized compute allocations.

Do not run heavy installations or GPU inference on login nodes.

Do not submit production jobs before the required validation and researcher approval.

## 24. Required deliverables

Create:

`docs/RIT_TIGRIS_BICAS_VL_DEPLOYMENT.md`

and:

`docs/RIT_TIGRIS_BICAS_VL_VALIDATION.md`

Include exact copy-paste commands for:

1. TIGRIS login.
2. Resource inspection.
3. Shared repository preparation.
4. ARM64 environment setup.
5. Asset validation.
6. Single-GPU physical smoke.
7. E0 profiling.
8. Independent replica submission.
9. Main full campaign.
10. Essential supplementary campaign.
11. Complete supplementary campaign.
12. Progress monitoring.
13. Resume.
14. Result merging.
15. Final verification.

Provide the complete changed-file list and request approval before committing and pushing.

## 25. Required final response

Report:

```text
OVERALL TIGRIS READINESS:

CURRENT TIGRIS RESOURCE AVAILABILITY:
CURRENT ESTIMATED QUEUE WAIT:

ARM64 ENVIRONMENT STATUS:
EXISTING DEPENDENCIES REUSED:
MISSING DEPENDENCIES:
NATIVE CUDA COMPATIBILITY:

SHARED DATASET STATUS:
SHARED MODEL CHECKPOINT STATUS:
REQUIRED ADDITIONAL DOWNLOADS:

SINGLE-GH200 COMPLETE REPLICA:
GPU MEMORY USAGE:
SERVICE COEXISTENCE:
PHYSICAL SMOKE RESULTS:

ONE-REPLICA THROUGHPUT:
TWO-REPLICA THROUGHPUT:
FOUR-REPLICA THROUGHPUT:
EIGHT-REPLICA FEASIBILITY:

INDEPENDENT SLURM JOB EXECUTION:
DETERMINISTIC SHARDING:
FREEZE ENFORCEMENT:
RESULT MERGING:
CHECKPOINT AND RESUME:
DISTRIBUTED PROGRESS MONITOR:

PI COMPATIBILITY PRESERVED:
SPORC COMPATIBILITY PRESERVED:
B7 AND BASELINES PRESERVED:
REGRESSION RESULTS:

PI EXPECTED COMPLETION TIME:
SPORC EXPECTED COMPLETION TIME:
TIGRIS EXPECTED COMPLETION TIME:

FASTEST RECOMMENDED CONFIGURATION:
REASON FOR RECOMMENDATION:

MAIN CAMPAIGN COMMAND:
ESSENTIAL SUPPLEMENTARY COMMAND:
COMPLETE SUPPLEMENTARY COMMAND:
MONITOR COMMAND:
RESUME COMMAND:

REMAINING BLOCKERS:
DEPLOYMENT GUIDE:
VALIDATION REPORT:
```

Do not fabricate measured values for unexecuted configurations.

The objective is to finish the complete scientifically valid experimental campaign as quickly as possible, with minimal Slurm waiting time, minimal redundant setup and efficient parallel execution.