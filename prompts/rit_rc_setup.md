# BICAS-VL — Complete SPORC Deployment and Experimental Execution

## 1. Project information

The project already works correctly on PI. We now want to deploy it to RIT Research Computing SPORC and execute the complete ICAPS-27 experimental program.

PI project:

`/home/ai5377/BITE-harness`

GitHub repository:

`https://github.com/mdakilraihaniftee/BITE-harness.git`

Branch:

`icaps_27`

Current remote commit observed:

`ad3e373ba3a6855aa5dcbed84b462b6c01d55a58`

Paper title:

BICAS-VL: Budgeted Information-Aware Conditional Action Scheduling for Vision-Language Agents

The repository internally still uses the name PARSEC-VL. Do not rename the implementation, packages, configurations or output directories during deployment.

## 2. Read the existing deployment guidelines

Read:

- `/home/ai5377/deployment-guides/RIT_PROJECT_GUIDE.md`
- `/home/ai5377/deployment-guides/rit-project.sh`
- `/home/ai5377/rc-kit/README.md`
- `/home/ai5377/rc-kit/V5_AUDIT.md`
- `/home/ai5377/rc-kit/rc/AGENT_TASK.md`
- All current master rc-kit scripts.

Follow Prompt A from the generic deployment guideline, with the additional project-specific requirements below.

Use the current master rc-kit v5.

Do not modify the master rc-kit or copy deployment scripts from unrelated projects.

## 3. Target infrastructure

Primary target: SPORC.

- Username: `ai5377`
- Login host: `sporcsubmit.rc.rit.edu`
- Slurm account: `defake`
- GPU partition: `sporc-gpu`
- GPU type: A100
- Architecture: x86_64
- Shared storage: `/shared/rc/defake/agentic_security/`
- Proposed checkout: `/shared/rc/defake/agentic_security/BITE-harness/`
- Proposed main environment: `/home/ai5377/venvs/BITE-harness-sporc/`

Verify all paths, account permissions, GPU memory capacities, partition limits, available resources and storage quotas.

Do not assume the A100 GPUs have 80 GB of memory. Establish the actual hardware.

TIGRIS deployment is outside the current execution scope. Keep it unsupported until ARM64 compatibility is independently validated.

## 4. Preserve the working research implementation

The corrected experimental implementation has:

- 870 passing regression tests.
- Nine skipped tests.
- Zero failed tests.
- A corrected small-run strict audit with zero failures.
- A frozen B7 policy.
- Frozen primary statistical endpoints.
- Outcome-independent scientific result reuse.
- Two-stage experimental freezes.
- Versioned reanalysis.
- Physical execution and replay experiments.

Preserve all of these.

Do not modify:

- Mathematical methodology.
- Original B7 scheduling policy.
- B3, B6, B6R or other baseline behavior.
- Agent prompts.
- Experimental populations.
- Eligibility rules.
- Budget definitions.
- Primary hypotheses and statistical endpoints.
- Previously collected results.
- Frozen mathematical evidence.

Deployment-specific corrections are allowed. Any unavoidable difference affecting scientific behavior must be documented and separately approved.

---

# PART I — INSPECT THE WORKING PI ENVIRONMENT

## 5. Repository inspection

Inspect:

- Current branch and commit.
- Working-tree modifications.
- Existing README.
- Dependency specifications.
- Model and tool configurations.
- Dataset preparation.
- Experimental entry points.
- Output directories.
- Resume implementation.
- Existing service processes.
- GitHub publication status.

Read especially:

- `pyproject.toml`
- `scripts/setup.sh`
- `scripts/env.sh`
- `scripts/service.sh`
- `scripts/start_live_services.sh`
- `scripts/download_models.py`
- `scripts/parsec_datasets.py`
- `scripts/parsec_vl/experiments/`
- `configs/parsec_vl/experiments/`
- `openvlharness/parsec_vl/agentic/`
- `docs/icaps2027/agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md`
- `docs/ICAPS2027_AGENTIC_SMALL_RUN_CORRECTIONS.md`

Check whether any additional corrections exist on PI that have not been pushed to the specified branch.

Do not deploy an older revision merely because it is already available remotely.

## 6. Inventory all working environments

This project uses multiple Python environments.

Inspect the actual working versions and dependencies of:

1. Main harness: `.venv`
2. vLLM and PaddleOCR-VL: `.venvs/vllm`
3. SAM3: `.venvs/sam3`
4. Depth Anything 3: `.venvs/da3`
5. OR-Tools exact-reference solver installation.

Record:

- Python versions.
- PyTorch versions.
- CUDA runtime versions.
- vLLM version.
- Transformers version.
- Hugging Face Hub version.
- Native dependencies.
- Editable installations.
- Git-based dependencies and pinned revisions.
- Compiled CUDA extensions.
- Solver versions.
- Package indexes and wheel sources.

Known versions in the existing repository include:

- vLLM 0.18.1.
- Transformers 4.57.3.
- Hugging Face Hub 0.35.3.
- OR-Tools 9.14.6206.

Verify these against the actual working environments.

Do not blindly upgrade dependencies.

---

# PART II — RC-KIT INTEGRATION

## 7. Integrate rc-kit v5

Add the current generic rc-kit files under the repository's `rc/` directory.

Configure:

- `SUPPORTED_TARGETS="sporc"`
- `PREP_CMD`
- `SMOKE_CMD`
- `FULL_CMD`
- `CHECK_CMD`
- `CHECK_IMPORTS`
- `RESULT_GLOB`
- GPU requirements.
- CPU requirements.
- Host memory requirements.
- Time limits.
- Environment installation hooks.
- Environment fingerprint inputs.
- Native dependency inputs.
- Project-specific runtime paths.

The repository currently lacks `rc/` integration and a root `uv.lock` at the inspected GitHub revision.

Prepare a reproducible locked dependency configuration.

Keep the main harness and separate service environments isolated. Do not attempt to combine incompatible service packages into one environment merely to simplify deployment.

Use the rc-kit `extra_setup`, `cluster_env`, `ENV_INPUTS` and `ENV_FINGERPRINT` mechanisms appropriately.

Register all service lockfiles, native build scripts and setup configuration inputs.

An ordinary algorithm change must not unnecessarily trigger a complete environment rebuild.

## 8. Environment path portability

The current repository assumes:

- `$REPO/.venv`
- `$REPO/.venvs/vllm`
- `$REPO/.venvs/sam3`
- `$REPO/.venvs/da3`

These assumptions appear in the environment and service launchers.

Implement a portable environment resolver that:

- Preserves existing PI behavior by default.
- Supports architecture-specific environments on SPORC.
- Supports separate service environments.
- Works with rc-kit activation.
- Does not activate the wrong environment inside subprocesses.
- Does not store SPORC virtual environments in shared project storage unnecessarily.
- Does not interfere with existing PI environments.

Do not copy the PI virtual environments to SPORC.

Rebuild reproducible environments using the actual pinned dependency requirements and validated target-compatible artifacts.

## 9. Native CUDA compatibility

A100 and L40S have different GPU architectures.

Validate all dependencies against SPORC's actual:

- NVIDIA driver.
- CUDA runtime.
- Python ABI.
- glibc.
- GPU compute capability.
- Supported PyTorch kernels.
- vLLM attention kernels.
- SAM3 and Depth Anything 3 native dependencies.

Do not consider successful imports sufficient evidence of GPU compatibility.

Test actual inference and native GPU computation.

If an existing compiled extension must be rebuilt, preserve its version and scientific behavior.

---

# PART III — GPU ALLOCATION AND SERVICES

## 10. Preserve the existing replicated architecture

Preferred deployment:

Four A100 GPUs allocated on one SPORC compute node.

Logical mapping:

- Replica A model: GPU 2.
- Replica A tools: GPU 3.
- Replica B model: GPU 0.
- Replica B tools: GPU 1.

Each replica contains:

- Qwen3-VL-8B-Instruct.
- SAM3.
- PaddleOCR-VL.
- Depth Anything 3.
- Local tool router.

Each investigation must execute entirely on one replica.

Matched experimental arms must remain on the same replica.

Do not distribute individual services across multiple nodes without separately validating the communication architecture.

If a four-GPU allocation is unavailable, implement a validated two-GPU single-replica fallback.

Document its expected runtime and separate deployment identity.

Do not silently switch deployment during a campaign.

## 11. Correct Slurm GPU mapping

This is a critical deployment requirement.

The current `scripts/service.sh` overwrites `CUDA_VISIBLE_DEVICES` using PI-specific GPU assignments.

This is unsafe when Slurm assigns physical GPU identifiers or UUIDs that differ from the application's logical CUDA indices.

Implement allocation-aware mapping.

Required behavior:

1. Capture the original Slurm allocation mask.
2. Verify the actual number of allocated GPUs.
3. Resolve logical replica assignments to allocated device identifiers.
4. Pass only the corresponding allocated GPU to each service.
5. Never broaden the original allocation.
6. Never select unallocated GPUs.
7. Verify actual process placement using GPU UUIDs and process records where available.
8. Preserve the original PI assignment behavior when not under Slurm.

Update service authorization and monitoring logic to distinguish:

- Slurm-assigned GPU identifiers.
- Physical GPU indices.
- CUDA-visible logical indices.
- GPU UUIDs.

Add regression tests for nonconsecutive physical GPU assignments and UUID-based masks.

Do not solve this by disabling Slurm allocation checks.

## 12. Implement job-scoped service supervision

The PI deployment assumes persistent service processes.

The existing service manager starts services through tmux and assumes replica A's router is already available.

SPORC compute allocations must be self-contained.

Implement a project-specific batch service supervisor outside the generic rc-kit scripts.

It must:

- Start all required services inside the allocated compute job.
- Start replica A and replica B routers.
- Start services in the appropriate staggered order.
- Use bounded startup timeouts.
- Check process ownership.
- Verify service readiness through real functional requests.
- Record process IDs and GPU assignments.
- Preserve per-service logs.
- Detect unexpected process termination.
- Terminate only job-owned processes.
- Clean up on normal exit, errors, SIGTERM and supported interruption signals.

Do not start persistent model servers on SPORC login nodes.

Do not depend on a service running on another allocation.

Do not kill processes based solely on a port number or tmux session name.

Do not use blanket commands such as `pkill python`.

## 13. Port isolation

The existing repository uses fixed ports:

Replica A:

- Qwen: 8222.
- OCR: 8085.
- SAM3: 8086.
- Depth: 8087.
- Router: 18103.

Replica B:

- Qwen: 8223.
- OCR: 8185.
- SAM3: 8186.
- Depth: 8187.
- Router: 18104.

Check whether these ports are safe within the allocated compute node.

Implement job-specific endpoint configuration or a verified exclusive-node strategy if required.

All client configurations, service configurations and replica workers must agree on their assigned endpoints.

Bind services to localhost unless another arrangement is explicitly necessary and approved.

Never accidentally connect to another researcher's model or tool server.

## 14. GPU memory validation

The PI implementation uses:

- Qwen context length: 131072.
- Qwen GPU memory utilization: 0.90.
- OCR GPU memory utilization: 0.25.
- SAM3, OCR and depth sharing a tool GPU.
- Native-resolution depth processing.

Validate whether the original settings fit the allocated A100 GPUs.

Specifically test:

- Qwen maximum-context initialization.
- SAM3 and depth coexistence.
- OCR initialization after other tool services.
- Large benchmark images.
- Native-resolution depth calls.
- Simultaneous supported tool execution.
- Memory fragmentation.
- Both replicas under concurrent execution.

Do not silently reduce context length, resize inputs, change precision, change tool models or quantize the backbone to fit a smaller GPU.

Such changes can affect the scientific experiment.

If the original settings do not fit, report the available alternatives and require approval for any scientific configuration changes.

---

# PART IV — DATA, MODEL WEIGHTS AND CACHES

## 15. Inventory all required assets on PI

Identify every required:

- Hugging Face model.
- Model revision.
- Tool checkpoint.
- Dataset.
- Prepared benchmark table.
- Image collection.
- External native artifact.
- Solver dependency.
- Retained mathematical result.
- Required supplementary artifact.

Read the actual model and dataset loaders.

Do not invent dataset names, download locations or revision hashes.

Record source paths, required target paths, sizes and checksums.

## 16. Reuse existing SPORC assets

Inspect shared RIT storage before transferring anything.

Use existing compatible model and dataset caches where available.

Recommended shared cache roots, subject to verification:

- `/shared/rc/defake/agentic_security/.cache/huggingface/`
- `/shared/rc/defake/agentic_security/.cache/torch/`
- Architecture-specific native caches.
- Architecture-specific uv caches.

Reuse large assets rather than duplicating them unnecessarily.

Do not modify another project's checkpoints or cache references.

Do not download new model revisions.

Do not overwrite existing valid assets.

If required artifacts are absent, provide an exact transfer or pinned-download plan with expected sizes and checksums.

Keep transfer staging resumable.

Do not store credentials in Git or shared configuration files.

## 17. Offline execution readiness

The current model-serving implementation deliberately uses offline Hugging Face loading.

Before GPU execution, verify that all required model files and revision references are locally available.

Ensure:

- No model download occurs unexpectedly during a Slurm job.
- No benchmark requires unexpected network access.
- All prepared dataset paths resolve.
- All retained mathematical artifacts are available.
- External search and paid APIs remain disabled.

Do not enable E10b search, external LLM judges or unapproved additional model backbones.

---

# PART V — REPRODUCIBILITY AND HARDWARE-SPECIFIC CALIBRATION

## 18. Generate a new SPORC E0 profile

Do not reuse the PI L40S duration profile as an A100-native profile.

The current profile validator checks the logical execution architecture, but PI and SPORC may share that logical architecture while having different physical execution durations.

Extend profile provenance and compatibility validation where necessary.

Record:

- Cluster.
- Compute node.
- GPU model.
- GPU memory capacity.
- Driver version.
- CUDA runtime.
- Model and tool versions.
- Deployment identity.
- Replica count.
- Resource topology.
- Hardware fingerprint.
- Actual service settings.

The profile must remain compatible across equivalent allocations of the same validated hardware class, without relying on identical physical GPU UUIDs.

Generate a new full E0 development profile on SPORC before evaluating confirmatory questions.

Follow the existing declared replica-comparability procedure.

If replica equivalence fails, follow the existing bounded reprofile policy and preserve both attempts.

Do not repeatedly profile until favorable results appear.

## 19. Preserve experimental freezes

Before generating any new confirmatory agent plans, perform the established development-only calibration and stage-1 freeze.

Then perform:

- Frozen test-plan generation.
- Eligibility classification.
- Stage-2 freeze.
- Identical-plan method comparisons.

Check whether confirmatory experiments or confirmatory plan generation have already occurred on PI.

If so, preserve those records and manifests.

Do not silently regenerate test plans or recalibrate an already frozen confirmatory campaign.

Any SPORC-native evaluation must have a clearly documented deployment identity and protocol relationship to the PI campaign.

Do not pool L40S and A100 latency measurements into a single unexplained aggregate.

Preserve the original primary endpoints and report any hardware-specific calibration differences.

## 20. Scientific result reuse

Verify that the corrected reuse implementation:

- Reuses identical applicable scientific configurations.
- Does not reuse infrastructure failures.
- Preserves plan identity.
- Preserves source provenance.
- Does not reuse measurements across incompatible hardware profiles.
- Does not collapse independently intended E13L timing repetitions.
- Does not combine PI and SPORC results improperly.

Preserve strict audit behavior.

---

# PART VI — VALIDATION BEFORE FULL EXECUTION

## 21. PI-side validation

Run:

- Bash syntax checks.
- Dependency lock validation.
- rc-kit preflight.
- Deployment-specific regression tests.
- Relevant environment-resolution tests.
- GPU mapping mock tests.
- Service-supervisor lifecycle tests.
- Full existing PARSEC-VL regression suite.

The previous regression baseline is:

870 passed, nine skipped, zero failed.

Do not modify existing scientific tests to accommodate deployment errors.

## 22. SPORC CPU preparation

Prepare the main environment and isolated service environments on an approved CPU compute allocation where practical.

Verify:

- Locked dependency installation.
- Native library availability.
- All required Python imports.
- Dataset availability.
- Checkpoint availability.
- Solver operation.
- Environment ownership.
- Environment fingerprints.
- Repository commit identity.
- Available disk space.

Do not perform heavy dependency compilation on a login node if prohibited by site policy.

## 23. SPORC GPU readiness

Use rc-kit:

`bash rc/submit.sh check`

Validate all four allocated GPUs and actual CUDA computation.

Check:

- Slurm GPU visibility.
- GPU model and memory.
- PyTorch computation.
- Service-specific CUDA compatibility.
- Correct GPU mapping.
- Endpoint isolation.

A successful GPU check is necessary but not sufficient.

## 24. Minimal physical integration smoke

Use rc-kit:

`bash rc/submit.sh smoke`

The smoke must:

- Start the complete required service stack.
- Verify both replicas.
- Run actual model inference.
- Execute visual grounding.
- Execute OCR.
- Execute depth estimation.
- Exercise supported camera and zoom operations.
- Run a representative controlled scheduling example.
- Generate a real final answer.
- Validate the native-scoring path.
- Verify result schema and audit behavior.
- Confirm result and log persistence.
- Terminate job-owned services.

Use development examples only.

Do not rerun the entire small campaign.

Do not generate confirmatory plans during smoke validation.

Report any differences from the PI baseline.

---

# PART VII — COMPLETE EXPERIMENTAL CAMPAIGN

## 25. Main full campaign

Once deployment validation passes, prepare the complete FULL_PLANNED main campaign using the existing master wrapper:

`scripts/parsec_vl/experiments/launchers/run_main_full.sh`

Preserve every principal experiment:

- E00 — SPORC system profiling.
- E01F — Frozen agent-generated plans.
- E02L — Physical conditional execution.
- E03L — Physical factorial and ablations.
- E04L — Physical budget sensitivity.
- E05b — Mathematical references.
- E01 — Natural benchmark evaluation.
- E08L — Physical resource contention.
- E02 — Replay conditional scheduling.
- E03 — Replay ablations.
- E04 — Replay budget sensitivity.
- E05 — Retained theory.
- E08 — Replay contention.
- E01P — Live plan-enabled agents.
- E02F — Replay fidelity.
- E06 — Comprehensive applicability analysis.

Maintain the corrected dependency ordering.

Do not bypass the master wrappers or build a competing experimental framework.

Use noninteractive `--yes` only inside an explicitly approved batch execution.

## 26. Essential supplementary campaign

Prepare:

`run_supplementary_full.sh --essential --execute`

Include:

- Extended ablations.
- Deadline sensitivity.
- Capacity sensitivity.
- Agent scaling.
- Robustness.
- Tool-failure evaluation.
- Multiseed replay.
- Independent physical repetitions.
- Supplementary mechanism analysis.

Use the completed main campaign as the explicit reuse source.

## 27. Complete supplementary campaign

Also prepare the complete supplementary workload:

`run_supplementary_full.sh --execute`

Include the broader benchmark and available-backbone experiments.

If the essential supplementary campaign was already executed, avoid unnecessarily duplicating its work.

Use verified result reuse or run only the remaining E09 and E10 populations.

Keep optional experiments requiring additional model downloads, paid services or external authorization blocked.

## 28. Distinguish full campaign from full dataset

Our current primary goal is the complete FULL_PLANNED main and supplementary experimental program.

The `--full-dataset` option is a separate, much larger experiment involving all prepared official benchmark examples.

Do not enable `--full-dataset` automatically.

Provide its workload count, estimated GPU-hours and separate execution commands.

Do not let the full-dataset workload delay the principal ICAPS experimental evidence.

---

# PART VIII — SLURM EXECUTION AND RECOVERY

## 29. Resource configuration

Inspect actual SPORC scheduler limits.

Preferred initial planning configuration:

- One node.
- Four A100 GPUs.
- 16–32 CPU cores.
- 128 GB host RAM as an initial sizing proposal.
- Wall time based on measured SPORC throughput and actual partition limits.

These are proposals, not verified resource requirements.

Adjust them using readiness and smoke measurements.

Use rc-kit resource overrides rather than modifying the generic job script.

## 30. Long campaign execution

The PI main-full runtime estimate is 8–12 hours.

The complete supplementary estimate is 8 hours 45 minutes to 12 hours 15 minutes.

Do not assume SPORC has the same throughput.

Measure actual:

- Model startup time.
- Physical tool latency.
- Natural agent throughput.
- Fixed-plan rollout throughput.
- CPU replay time.
- Storage overhead.

Calculate a revised campaign estimate and appropriate Slurm wall-time margin.

Prefer separate main and supplementary submissions to reduce timeout exposure and preserve independent job accounting.

## 31. Resume support

Long executions may be interrupted by:

- Slurm time limits.
- Maintenance.
- Node failure.
- Service failure.
- Preemption.

Verify real resume behavior.

Resume must preserve:

- Original run ID.
- Existing checkpoints.
- Original E0 profile.
- Frozen protocol.
- Frozen plan manifest.
- Original source identity.
- Original sample population.
- Completed experimental results.

Recreate job-scoped services in each resumed allocation.

Do not regenerate already frozen plans.

Do not silently replace the E0 profile.

Support graceful checkpoint preservation before the Slurm time limit where practical.

Test interruption and resume on a bounded development workload.

## 32. Monitoring

Provide exact operator commands for:

- Slurm queue.
- Job status.
- Pending-job reason.
- CPU/GPU allocation.
- Service logs.
- Campaign progress.
- GPU utilization.
- Estimated remaining time.
- Failed configurations.
- Strict-audit disposition.

The existing campaign monitor must work from shared storage without requiring access to the compute node's localhost services.

If live GPU information is unavailable from the login node, use recorded compute-node telemetry rather than reporting invented GPU utilization.

## 33. Result preservation

Keep all SPORC outputs separate from the PI runs.

Each campaign must record:

- Git commit.
- Slurm job ID.
- Cluster identity.
- GPU identity.
- Environment fingerprint.
- E0 fingerprint.
- Experiment freeze.
- Agent-plan manifest.
- Raw results.
- Trajectories.
- Native scores.
- Statistics.
- Figures and tables.
- Verification report.
- Execution logs.

Provide resumable transfer commands from SPORC to PI.

Verify transferred archives and checksums.

Do not delete shared result directories following transfer.

---

# PART IX — DOCUMENTATION AND PUBLICATION

## 34. Create a complete deployment guide

Create:

`docs/RIT_SPORC_BICAS_VL_DEPLOYMENT.md`

Include:

1. Existing PI deployment.
2. SPORC architecture.
3. Dependency environments.
4. Model and dataset inventory.
5. Native compatibility requirements.
6. Private GitHub access if needed.
7. First-time clone.
8. CPU setup.
9. GPU readiness.
10. Service supervision.
11. Development smoke.
12. E0 profiling.
13. Main full execution.
14. Essential supplementary execution.
15. Complete supplementary execution.
16. Optional full-dataset execution.
17. Monitoring.
18. Resume.
19. Result transfer.
20. Troubleshooting.
21. Verified resource requirements.
22. Remaining limitations.

Every command must match the actual implemented interface.

## 35. Create a validation report

Create:

`docs/RIT_SPORC_BICAS_VL_VALIDATION.md`

Include:

- Initial source identity.
- Changed-file list.
- Dependency differences.
- New deployment tests.
- Full regression result.
- CPU compatibility.
- GPU compatibility.
- Service readiness.
- Model and data readiness.
- GPU allocation verification.
- Deployment-equivalence assessment.
- Runtime estimates.
- Required authorization.
- Remaining blockers.

Explicitly distinguish tests actually executed from tests that are merely planned.

## 36. GitHub publication

Prepare all reviewed deployment changes on `icaps_27`.

Do not commit:

- Model weights.
- Datasets.
- Virtual environments.
- API keys.
- Private configuration values.
- Generated experiment outputs.
- Unapproved binaries.

Show the complete proposed changed-file list.

Obtain approval before committing and pushing.

After approval, print:

- Local full commit SHA.
- Remote full commit SHA.
- Branch identity.
- Clean tracked working-tree status.

Use the approved immutable commit for SPORC deployment.

---

# PART X — FINAL HANDOFF AND EXECUTION

## 37. Required operator commands

Return verified copy-paste commands for:

1. PI publication.
2. SPORC login.
3. Cluster inventory.
4. Repository clone.
5. Asset transfer.
6. CPU environment setup.
7. CPU validation.
8. Four-GPU readiness.
9. Minimal GPU smoke.
10. Full main campaign submission.
11. Essential supplementary submission.
12. Complete supplementary submission.
13. Remaining E09/E10 submission.
14. Job monitoring.
15. Interruption recovery.
16. Campaign resume.
17. Final audit.
18. Result transfer to PI.

Avoid placeholder commands wherever actual information is available.

## 38. Execution authorization

The researcher wants to run the complete experiments on SPORC.

Treat that as the intended execution goal.

First finish the deployment changes and obtain approval for publication.

After the reviewed code is published, use the researcher's authorized SSH access to carry out the CPU setup, GPU readiness and development smoke if available.

Once all deployment gates pass, submit the explicitly approved full campaign.

If SSH or authentication is unavailable, stop at the relevant boundary and provide exact operator commands. Do not claim remote execution occurred.

Do not use another researcher's resources or bypass cluster policies.

## 39. Final structured summary

Return:

```text
PI SOURCE COMMIT:
GITHUB BRANCH:
DEPLOYMENT COMMIT:

RC-KIT VERSION:
RC-KIT INTEGRATION:
MASTER RC-KIT PRESERVED:

MAIN ENVIRONMENT:
VLLM ENVIRONMENT:
SAM3 ENVIRONMENT:
DEPTH ENVIRONMENT:
OR-TOOLS VERSION:
DEPENDENCY LOCK VALIDATION:

SPORC ACCOUNT:
SPORC PARTITION:
SPORC GPU TYPE:
GPU MEMORY:
GPU COUNT:
GPU MAPPING VERIFIED:
HOST MEMORY REQUIREMENT:

MODEL CACHE:
DATASET CACHE:
MISSING ASSETS:
TOTAL TRANSFER REQUIREMENT:
OFFLINE EXECUTION READINESS:

JOB-SCOPED SERVICE SUPERVISION:
REPLICA A READINESS:
REPLICA B READINESS:
PORT ISOLATION:
GPU CLEANUP:

PI REGRESSION RESULTS:
SPORC CPU VALIDATION:
SPORC GPU VALIDATION:
SPORC PHYSICAL SMOKE:
SPORC E0 PROFILE:

MATHEMATICAL METHODOLOGY PRESERVED:
B7 PRESERVED:
BASELINES PRESERVED:
PRIMARY ENDPOINTS PRESERVED:
PI RESULTS PRESERVED:

MAIN FULL ESTIMATED RUNTIME:
ESSENTIAL SUPPLEMENTARY ESTIMATED RUNTIME:
COMPLETE SUPPLEMENTARY ESTIMATED RUNTIME:
FULL-DATASET ESTIMATED WORKLOAD:

MAIN SLURM JOB ID:
SUPPLEMENTARY SLURM JOB ID:
MONITORING COMMAND:
RESUME COMMAND:
RESULT TRANSFER COMMAND:

DEPLOYMENT GUIDE:
VALIDATION REPORT:
CHANGED FILES:
REMAINING BLOCKERS:
OVERALL READINESS:
```

Do not populate unexecuted validation or submission fields with fabricated success values.

Prioritize getting the complete principal experimental program running correctly on SPORC without changing the research methodology.