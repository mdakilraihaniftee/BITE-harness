# BICAS-VL TIGRIS validation

## Readiness and fastest path

The reviewed TIGRIS launch path, ARM64 CPU package selection, frozen dispatch and recovery code are on PI branch `icaps_27`, based on `ad3e373ba3a6855aa5dcbed84b462b6c01d55a58`. This checkout's GPU installer requires a reviewed PyCOLMAP 4.2.1 ARM64 wheel. An optional-export proposal passed a bounded PI check and awaits separate approval. Native installation, a physical GH200 smoke and measured E0 remain pending. TIGRIS account limits, live availability, queue estimates and maintenance constraints require the researcher's authenticated inventory.

PI is the earliest validated runtime once its GPUs clear. The latest local check observed four L40S devices and compute processes on GPUs 0–2, so the four-GPU campaign could not start under the PI ownership rules. SPORC has locally validated deployment tooling and still needs native GPU validation. Build and validate the TIGRIS candidate while checking when PI becomes available. Choose the first scientifically compatible path with a lower **measured** completion estimate. Avoid splitting one timed experiment population across the clusters.

| Candidate | Environment and resources | Preparation, wait and throughput | Time to main / supplementary | Decision |
| --- | --- | --- | --- | --- |
| PI, four L40S | Existing, known working runtime. Current local occupancy blocks both configured pairs | Existing PI pilot throughput and campaign estimates are available. Resource clearance unknown | PI planning estimates are 8–12 h main, 40–70 min essential, 8 h 45 min–12 h 15 min complete, after resources are available | Ready fallback when ownership checks pass |
| SPORC, four A100 | Locked environments rebuilt locally for x86_64. RIT lists 40 GB A100s. Actual allocation unverified | Native setup, 131,072-token Qwen initialization, smoke and queue wait unmeasured | Unknown on SPORC | Keep as fallback after actual hardware and model fit validation. [RIT FAQ](https://research-computing.git-pages.rit.edu/docs/faq.html) |
| SPORC, H100 | Availability and entitlement unverified. Current SPORC probe expects A100 | A separate native gate and E0 are needed if an H100 path is confirmed | Unknown | Candidate only after confirming access and qualifying the configuration |
| TIGRIS, one GH200 | Main and service artifact checks described below. PyCOLMAP build and native readiness pending | No allocation or real queue/startup/throughput measurement | Unknown | First TIGRIS validation target |
| TIGRIS, two or four independent GH200 jobs | Stable dispatch implemented. Requires the corresponding E0 compatibility receipt and actual Slurm availability | Pending native one-GPU smoke and independent node measurements | Unknown | Select the count from measured rates, quota and scheduling evidence |
| TIGRIS, eight independent jobs | Native throughput and account concurrency unknown | Pending demonstrated 2- and 4-worker behavior | Unknown | Launch limit remains four |

RIT reported approximately 18 minutes for TIGRIS versus six hours for SPORC historical average batch waits. These statistics cannot predict the wait for this campaign. RIT also documents that most TIGRIS nodes lack generator-backed power. The proposed workflow uses durable checkpoints and normal allocation requests. Use the operator inventory and Slurm accounting to evaluate `epower` versus a checkpointed normal request. [RIT newsletter](https://research-computing.git-pages.rit.edu/docs/news.html)

## Dependency, source and asset evidence

| Item | Executed local check | Native TIGRIS status |
| --- | --- | --- |
| Root `uv.lock` | Resolved 100 packages with Linux x86_64 and aarch64 markers. rc-kit selected candidate artifacts for x86_64-manylinux_2_28 and aarch64-manylinux_2_35 using the same version pins | Install and imports pending in the managed CPython 3.11.18 ARM environment |
| vLLM, Qwen and PaddleOCR | vLLM 0.18.1 resolved with official ARM64 CUDA 12.8 builds of PyTorch 2.10.0, torchvision 0.25.0 and torchaudio 2.10.0. PyPI's default ARM64 Torch metadata lacks the CUDA dependencies. The target-specific overlay selected all three `+cu128` wheels in the second dry run | Driver, Torch/CUDA and actual kernel/inference checks pending. [vLLM 0.18.1 upstream release](https://github.com/vllm-project/vllm/releases/tag/v0.18.1) · [PyTorch CUDA 12.8 index](https://download.pytorch.org/whl/cu128/) |
| SAM3 | Existing Git pin `2345a4ad109ac29c569da749c91d84f10dc08c40` and PyTorch 2.10.0+cu128 environment resolved for ARM64 | Native imports and physical model behavior pending |
| Depth Anything 3 | Existing Git pin `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4` and all other DA3 dependencies selected after omitting PyCOLMAP solely for diagnosis | Official PyPI file list has no Linux ARM64 PyCOLMAP wheel or sdist for 4.2.1. The production install requires the exact reviewed ARM wheel. DA3, xFormers and its CUDA execution still need native smoke. [PyCOLMAP release files](https://pypi.org/project/pycolmap/4.2.1/#files) |
| OR-Tools | Exact 9.14.6206 and its component lock resolved on Linux ARM64 | CP-SAT smoke on TIGRIS pending |
| Existing ARM binaries and environments | No TIGRIS home or shared storage was inspected from this session | Operator inventory first. The installer can use an already reviewed exact wheel and shared package cache |
| Dataset and checkpoint bytes | Existing verified PI input manifest covers 17,948 data entries, 110 model cache entries and two E05 retained evidence records | Shared target state pending scheduled checksum verification. Additional transfer is determined by missing or mismatched files |

The retained root package versions are the same as the SPORC setup. The wheel gate records the supplied PyCOLMAP artifact digest in the ARM environment fingerprint. The source build command names the upstream 4.2.1 commit and omits optional COLMAP acceleration features that are outside benchmark inference.

NVIDIA's 26.04 vLLM container packages vLLM 0.19.0 with CUDA 13.2.1 and a different Torch build. DA3 still requires its own dependency qualification. [NVIDIA vLLM 26.04](https://docs.nvidia.com/deeplearning/frameworks/vllm-release-notes/rel-26-04.html)

### PyCOLMAP alternatives in review order

1. RISE's PyCOLMAP 4.2.1 release contains three `manylinux_2_39_riscv64` wheels for CPython 3.12, 3.13 and 3.14. The architecture and ABI rule them out for the CPython 3.11 ARM64 environment. [RISE release](https://github.com/riseproject-dev/python-wheels/releases/tag/pycolmap-v4.2.1-20260930194831)
2. Conda-forge's `pycolmap-4.2.1-cpu_lgpl_h13f803a_10.conda` passed its published SHA-256 `83b226f75b87bdf74d4af59c6a4142d0262c6689574fac076c5fa0e34bbbef24`. The extracted extension was CPython 3.11 AArch64, with direct glibc references through 2.17. Its dependencies include ONNX Runtime, PoseLib, FAISS, Boost, Ceres, OpenImageIO and Qt, and the package requires the conda GCC and C++ runtime packages at version 15 or newer. Qualification would require testing the complete library set alongside the pinned DA3 runtime on TIGRIS. [Conda-forge package](https://anaconda.org/conda-forge/pycolmap)
3. The depth and ordered camera handlers in `openvlharness/services/tools/depth_estimation/server.py` call `MODEL.inference` with native longest-side preprocessing and the default `export_dir=None`. The proposal against DA3 `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4` imports COLMAP only in its exporter branch, moves PyCOLMAP to the optional `colmap` extra and gives an explicit error if that export is requested without it. Both missing-dependency regression tests passed. A matched-seed PI L40S comparison used the original model and service handlers on CountQA item 170 and MMSIBench camera example 25. Metric depth, the rendered PNG and all returned camera intrinsics and extrinsics matched bit for bit. Peak PyTorch allocation was 18,635 MiB in each process. Separate unseeded runs showed variation, so the paired comparison used test-only seed control after model loading. The proposal requires separate approval and TIGRIS native validation. [DA3 upstream proposal](https://github.com/ByteDance-Seed/Depth-Anything-3/pull/110/files)
4. Keep the documented three-hour CPU build from the pinned COLMAP source as the fallback if the artifact and lazy-export options cannot be qualified. [TIGRIS dependency commands](RIT_TIGRIS_BICAS_VL_DEPLOYMENT.md#resolve-the-native-pycolmap-dependency)

## Execution correctness

- Each approved one-GPU job uses its own Slurm allocation mask, UUID and process verification, loopback services, logs and cleanup. The colocated geometry is identified as `single_gpu_colocated_v1`. Physical job keys include its hardware fingerprint. Qwen and OCR memory fractions derive from the reported memory and reserve approximately 44 and 13 GiB. These are fit-test budgets. Actual peak memory, service coexistence, inference completion and sampled throughput remain unmeasured.
- The preparation job invokes the same master launcher and pins the two-stage protocol, immutable plans, E0, source and assignment manifest. Shards preserve matched comparisons, group identical reusable configurations, retain distinct repeat IDs and do not generate confirmatory plans. Native calibration compares equivalent hardware on distinct nodes before two- or four-worker preparation.
- Per-worker checkpoint files survive interruption. The merger rejects missing scientific configurations, duplicate outcomes and incorrect ownership. The CPU branch handles ready offline work and writes incomplete-campaign reports. The final CPU analysis and strict audit use the existing reporting pipeline after shared physical records have been merged.
- The shared monitor reports each worker's job identity, completion and infrastructure counts, service state, observed rate, queue start estimate and compute telemetry path. Queue and runtime estimates come from different sources. A missing estimate stays UNKNOWN.
- The source, registry and protocol changes are deployment-only. PI and SPORC service startup paths remain available. Existing B7, baseline functions, prompts, budgets, populations, primary endpoints, PI output and retained theory files were left intact. The inspected PI full folders were previews and the generated manifests found in PI output used development identities.

## Local validation

- rc-kit preflight passed against both target platforms with source candidates permitted for the existing `docopt` dependency. Local imports passed. Dry-run package selection does not establish target imports or kernel execution.
- Native APIs, package links, the launchers and resume flags were checked against the local code and upstream release/documentation. Bash syntax and Ruff checks passed for the deployment files. No generic master rc-kit file was edited.
- The full PARSEC-VL regression run passed 896 tests with nine skips and zero failures. A targeted run passed all 26 deployment checks, covering distinct GPU slot handling, deterministic sharding, independent timing keys, profile comparison, manifest integrity, incomplete and duplicate worker results, artifact digest admission and recovery from a torn UTF-8 record.
- The existing PI four-L40S E0 profile passed validation and two development fixture rollouts passed the strict audit with 22 checks. The one-plan smoke selection was also exercised locally with a synthetic TIGRIS profile to verify its deployment selection and input boundary.
- No native PyCOLMAP build, TIGRIS model service, physical smoke, cross-worker E0 comparison, campaign or actual Slurm scheduling measurement was executed.

## Files for review

This TIGRIS extension adds the two TIGRIS guides, `scripts/tigris/install.sh`, `scripts/tigris/verify_wheel.sh`, `scripts/tigris/vllm-cu128.txt`, `openvlharness/parsec_vl/agentic/distributed.py` and `tests/parsec_vl/test_tigris_deployment.py`. It extends shared deployment code in `configs/parsec_vl/experiments/services.yaml`, `pyproject.toml`, `uv.lock`, `rc/project.env`, `scripts/parsec_vl/experiments/launchers/_common.sh`, `scripts/sporc/{gpus.py,run.py,setup_services.sh,supervisor.py}` and `openvlharness/parsec_vl/agentic/{checkpoints.py,monitor.py,replicas.py,reporting.py,runner.py}`. The complete publication file list includes the previously reviewed SPORC changes. Refer to the publication handoff for the exact commit. The allowlist covers source, deployment configuration, locks, tests and guides.

```text
OVERALL TIGRIS READINESS: CPU artifacts and local launch logic verified, native GPU validation pending
CURRENT TIGRIS RESOURCE AVAILABILITY: UNKNOWN pending authenticated inventory
CURRENT ESTIMATED QUEUE WAIT: UNKNOWN

ARM64 ENVIRONMENT STATUS: Main and component package selection tested, native setup pending
EXISTING DEPENDENCIES REUSED: Exact PI pins and shared cache paths, RIT reuse unverified
MISSING DEPENDENCIES: Reviewed ARM64 PyCOLMAP 4.2.1 wheel
NATIVE CUDA COMPATIBILITY: Pending GH200 allocation and physical smoke

SHARED DATASET STATUS: Verified on PI, shared checksum audit pending
SHARED MODEL CHECKPOINT STATUS: Four PI pinned snapshots verified, shared checksum audit pending
REQUIRED ADDITIONAL DOWNLOADS: UNKNOWN until cache inventory and wheel search

SINGLE-GH200 COMPLETE REPLICA: Launch path implemented, fit pending
GPU MEMORY USAGE: UNKNOWN on GH200, initial Qwen/OCR reservations about 44/13 GiB
SERVICE COEXISTENCE: Pending
PHYSICAL SMOKE RESULTS: Pending

ONE-REPLICA THROUGHPUT: UNKNOWN
TWO-REPLICA THROUGHPUT: UNKNOWN
FOUR-REPLICA THROUGHPUT: UNKNOWN
EIGHT-REPLICA FEASIBILITY: Not established

INDEPENDENT SLURM JOB EXECUTION: Implemented through rc-kit, native execution pending
DETERMINISTIC SHARDING: CPU regression validated
FREEZE ENFORCEMENT: Manifest, stage-1 linkage, stage-2 plans, E0 and source checked
RESULT MERGING: CPU regression validated for completion, duplicates and assignment
CHECKPOINT AND RESUME: CPU regression validated, live interruption drill pending
DISTRIBUTED PROGRESS MONITOR: Job state, estimated start, rates, failures and recorded telemetry

PI COMPATIBILITY PRESERVED: Yes
SPORC COMPATIBILITY PRESERVED: Yes
B7 AND BASELINES PRESERVED: Yes
REGRESSION RESULTS: 896 passed, 9 skipped, 0 failed

PI EXPECTED COMPLETION TIME: Main 8–12 h plus clearance, supplementary 40–70 min essential or 8 h 45 min–12 h 15 min complete
SPORC EXPECTED COMPLETION TIME: UNKNOWN
TIGRIS EXPECTED COMPLETION TIME: UNKNOWN

FASTEST RECOMMENDED CONFIGURATION: PI after resource clearance, with one-GH200 validation in parallel
REASON FOR RECOMMENDATION: PI is the established runtime; compare live queue and actual TIGRIS throughput after validation

MAIN CAMPAIGN COMMAND: Deployment guide §6
ESSENTIAL SUPPLEMENTARY COMMAND: Deployment guide §8
COMPLETE SUPPLEMENTARY COMMAND: Deployment guide §8
MONITOR COMMAND: Deployment guide §7
RESUME COMMAND: Deployment guide §7

REMAINING BLOCKERS: Operator authentication, qualified ARM64 dependency path, native smoke, E0, actual scheduling evidence and production approval
DEPLOYMENT GUIDE: docs/RIT_TIGRIS_BICAS_VL_DEPLOYMENT.md
VALIDATION REPORT: docs/RIT_TIGRIS_BICAS_VL_VALIDATION.md
```

### Complete proposed publication paths

```text
configs/parsec_vl/experiments/services.yaml
openvlharness/parsec_vl/agentic/audit.py
openvlharness/parsec_vl/agentic/checkpoints.py
openvlharness/parsec_vl/agentic/commands.py
openvlharness/parsec_vl/agentic/diagnostics.py
openvlharness/parsec_vl/agentic/launch.py
openvlharness/parsec_vl/agentic/live_tools.py
openvlharness/parsec_vl/agentic/monitor.py
openvlharness/parsec_vl/agentic/natural.py
openvlharness/parsec_vl/agentic/replicas.py
openvlharness/parsec_vl/agentic/reporting.py
openvlharness/parsec_vl/agentic/run_identity.py
openvlharness/parsec_vl/agentic/runner.py
openvlharness/parsec_vl/agentic/services.py
openvlharness/parsec_vl/agentic/suite.py
pyproject.toml
scripts/env.sh
scripts/parsec_vl/experiments/launchers/_common.sh
scripts/service.sh
.python-version
docs/RIT_SPORC_BICAS_VL_DEPLOYMENT.md
docs/RIT_SPORC_BICAS_VL_VALIDATION.md
docs/RIT_TIGRIS_BICAS_VL_DEPLOYMENT.md
docs/RIT_TIGRIS_BICAS_VL_VALIDATION.md
openvlharness/parsec_vl/agentic/distributed.py
rc/AGENT_TASK.md
rc/common.sh
rc/job.slurm
rc/preflight.sh
rc/project.env
rc/setup.sh
rc/status.sh
rc/submit.sh
rc/update.sh
rc/wait.sh
scripts/sporc/assets.py
scripts/sporc/da3.lock.txt
scripts/sporc/gpus.py
scripts/sporc/ortools.lock.txt
scripts/sporc/run.py
scripts/sporc/sam3.lock.txt
scripts/sporc/setup_services.sh
scripts/sporc/supervisor.py
scripts/sporc/vllm.lock.txt
scripts/tigris/install.sh
scripts/tigris/verify_wheel.sh
scripts/tigris/vllm-cu128.txt
tests/parsec_vl/test_sporc_deployment.py
tests/parsec_vl/test_tigris_deployment.py
uv.lock
```
