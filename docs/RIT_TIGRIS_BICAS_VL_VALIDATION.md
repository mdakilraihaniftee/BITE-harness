# BICAS-VL TIGRIS validation

## Readiness and fastest path

The approved TIGRIS DA3 patch is integrated on `icaps_27` after deployment commit `7b625fee0cb15ff26838a58c4ea7b3c9fdf25277`. TIGRIS setup builds the pinned DA3 source with PyCOLMAP available as an optional export dependency. Native setup, a physical GH200 smoke and measured E0 remain pending. Production submission requires separate approval.

PI is the earliest validated runtime once its GPUs clear. The latest local check observed four L40S devices and compute processes on GPUs 0–2, so the four-GPU campaign could not start under the PI ownership rules. SPORC has locally validated deployment tooling and still needs native GPU validation. Build and validate the TIGRIS candidate while checking when PI becomes available. Choose the first scientifically compatible path with a lower **measured** completion estimate. Avoid splitting one timed experiment population across the clusters.

| Candidate | Environment and resources | Preparation, wait and throughput | Time to main / supplementary | Decision |
| --- | --- | --- | --- | --- |
| PI, four L40S | Existing, known working runtime. Current local occupancy blocks both configured pairs | Existing PI pilot throughput and campaign estimates are available. Resource clearance unknown | PI planning estimates are 8–12 h main, 40–70 min essential, 8 h 45 min–12 h 15 min complete, after resources are available | Ready fallback when ownership checks pass |
| SPORC, four A100 | Locked environments rebuilt locally for x86_64. RIT lists 40 GB A100s. Actual allocation unverified | Native setup, 131,072-token Qwen initialization, smoke and queue wait unmeasured | Unknown on SPORC | Keep as fallback after actual hardware and model fit validation. [RIT FAQ](https://research-computing.git-pages.rit.edu/docs/faq.html) |
| SPORC, H100 | Availability and entitlement unverified. Current SPORC probe expects A100 | A separate native gate and E0 are needed if an H100 path is confirmed | Unknown | Candidate only after confirming access and qualifying the configuration |
| TIGRIS, one GH200 | Main and service dependency preflight passed, native setup pending | Account-specific request start, startup and throughput unmeasured | Unknown | First TIGRIS validation target |
| TIGRIS, two or four independent GH200 jobs | Stable dispatch implemented. Requires the corresponding E0 compatibility receipt and actual Slurm availability | Pending native one-GPU smoke and independent node measurements | Unknown | Select the count from measured rates, quota and scheduling evidence |
| TIGRIS, eight independent jobs | Native throughput and account concurrency unknown | Pending demonstrated 2- and 4-worker behavior | Unknown | Launch limit remains four |

RIT reported approximately 18 minutes for TIGRIS versus six hours for SPORC historical average batch waits. These statistics cannot predict the wait for this campaign. RIT also documents that most TIGRIS nodes lack generator-backed power. The proposed workflow uses durable checkpoints and normal allocation requests. Use the operator inventory and Slurm accounting to evaluate `epower` versus a checkpointed normal request. [RIT newsletter](https://research-computing.git-pages.rit.edu/docs/news.html)

The researcher's authenticated inventory on December 9 confirmed 128 one-GH200 nodes with 72 CPU cores and about 550 GB configured host memory each. No GPU node showed completely idle. The remaining states were 52 mixed, 41 mixed/planned, 32 allocated and three drained. Of 36 CPU-only nodes, 20 showed completely idle. The account was `defake` on `tigris` with the Golisano College QoS and approximately 91 GB of available home storage. The partition showed a maximum wall time of 20 days, subject to account limits. Use allocated GRES and the request-specific `sbatch --test-only` results before choosing the worker count.

## Dependency, source and asset evidence

| Item | Executed local check | Native TIGRIS status |
| --- | --- | --- |
| Root `uv.lock` | Resolved 100 packages with Linux x86_64 and aarch64 markers. rc-kit selected candidate artifacts for x86_64-manylinux_2_28 and aarch64-manylinux_2_35 using the same version pins | Install and imports pending in the managed CPython 3.11.18 ARM environment |
| vLLM, Qwen and PaddleOCR | vLLM 0.18.1 resolved with official ARM64 CUDA 12.8 builds of PyTorch 2.10.0, torchvision 0.25.0 and torchaudio 2.10.0. PyPI's default ARM64 Torch metadata lacks the CUDA dependencies. The target-specific overlay selected all three `+cu128` wheels in the second dry run | Driver, Torch/CUDA and actual kernel/inference checks pending. [vLLM 0.18.1 upstream release](https://github.com/vllm-project/vllm/releases/tag/v0.18.1) · [PyTorch CUDA 12.8 index](https://download.pytorch.org/whl/cu128/) |
| SAM3 | Existing Git pin `2345a4ad109ac29c569da749c91d84f10dc08c40` and PyTorch 2.10.0+cu128 environment resolved for ARM64 | Native imports and physical model behavior pending |
| Depth Anything 3 | Built the exact approved patch from Git pin `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4`. Its package metadata names PyCOLMAP only in optional extras, and the existing DA3 pins resolved for ARM64 | Native imports, the explicit export failure and CUDA execution still need to be verified on TIGRIS |
| OR-Tools | Exact 9.14.6206 and its component lock resolved on Linux ARM64 | CP-SAT smoke on TIGRIS pending |
| Existing ARM binaries and environments | TIGRIS setup uses the checked-in patch and an isolated environment under the existing rc-kit | Operator to inspect the shared package cache |
| Dataset and checkpoint bytes | The verified PI inventory covers 17,948 data entries (5,205,180,766 bytes), 110 model-cache entries (33,131,046,425 bytes), and two E05 records (88,999 bytes) | Shared cache reuse is pending inventory and checksums. Maximum transfer before cache reuse is 38,336,316,190 bytes plus the manifest |

The retained root package versions are the same as the SPORC setup. TIGRIS setup derives the ARM64 DA3 lock from the existing exact package pins and the locally built wheel. The environment stamp hashes the approved patch, the installer and the lock inputs. The PI and SPORC DA3 source and dependencies retain their original pins.

NVIDIA's 26.04 vLLM container packages vLLM 0.19.0 with CUDA 13.2.1 and a different Torch build. DA3 still requires its own dependency qualification. [NVIDIA vLLM 26.04](https://docs.nvidia.com/deeplearning/frameworks/vllm-release-notes/rel-26-04.html)

### Approved DA3 patch and alternatives reviewed

1. RISE's PyCOLMAP 4.2.1 release contains three `manylinux_2_39_riscv64` wheels for CPython 3.12, 3.13 and 3.14. The architecture and ABI rule them out for the CPython 3.11 ARM64 environment. [RISE release](https://github.com/riseproject-dev/python-wheels/releases/tag/pycolmap-v4.2.1-20260930194831)
2. Conda-forge's `pycolmap-4.2.1-cpu_lgpl_h13f803a_10.conda` passed its published SHA-256 `83b226f75b87bdf74d4af59c6a4142d0262c6689574fac076c5fa0e34bbbef24`. The extracted extension was CPython 3.11 AArch64, with direct glibc references through 2.17. Its dependencies include ONNX Runtime, PoseLib, FAISS, Boost, Ceres, OpenImageIO and Qt, and the package requires the conda GCC and C++ runtime packages at version 15 or newer. Qualification would require testing the complete library set alongside the pinned DA3 runtime on TIGRIS. [Conda-forge package](https://anaconda.org/conda-forge/pycolmap)
3. The depth and ordered camera handlers call `MODEL.inference` with native longest-side preprocessing and `export_dir=None`. The approved patch imports COLMAP in its exporter branch, puts PyCOLMAP in the `colmap` extra, and reports a clear error on explicit export when PyCOLMAP is absent. Its SHA-256 is `bc055cc0c9682a61331f74b4f67330320c872b25d86149b701b97ab337a61eae`. Both missing-dependency tests passed. A matched-seed PI L40S comparison on CountQA item 170 and MMSIBench camera example 25 found bit-for-bit equality for metric depth, the rendered PNG and all returned camera matrices. Peak PyTorch allocation was 18,635 MiB in both processes. The matched seeds were used only for the comparison. [Reviewed patch](../scripts/tigris/da3-3d835ec-lazy-colmap.patch) · [DA3 upstream proposal](https://github.com/ByteDance-Seed/Depth-Anything-3/pull/110/files)
4. The bounded native COLMAP build was retained as a fallback in the previous deployment guide at `7b625fee0cb15ff26838a58c4ea7b3c9fdf25277`.

## Execution correctness

- Each approved one-GPU job uses its own Slurm allocation mask, UUID and process verification, loopback services, logs and cleanup. The colocated geometry is identified as `single_gpu_colocated_v1`. Physical job keys include its hardware fingerprint. Qwen and OCR memory fractions derive from the reported memory and reserve approximately 44 and 13 GiB. These are fit-test budgets. Actual peak memory, service coexistence, inference completion and sampled throughput remain unmeasured.
- The preparation job invokes the same master launcher and pins the two-stage protocol, immutable plans, E0, source and assignment manifest. Shards preserve matched comparisons, group identical reusable configurations, retain distinct repeat IDs and do not generate confirmatory plans. Native calibration compares equivalent hardware on distinct nodes before two- or four-worker preparation.
- Per-worker checkpoint files survive interruption. The merger rejects missing scientific configurations, duplicate outcomes and incorrect ownership. The CPU branch handles ready offline work and writes incomplete-campaign reports. The final CPU analysis and strict audit use the existing reporting pipeline after shared physical records have been merged.
- The shared monitor reports each worker's job identity, completion and infrastructure counts, service state, observed rate, queue start estimate and compute telemetry path. Queue and runtime estimates come from different sources. A missing estimate stays UNKNOWN.
- The source, registry and protocol changes are deployment-only. PI and SPORC service startup paths remain available. Existing B7, baseline functions, prompts, budgets, populations, primary endpoints, PI output and retained theory files were left intact. The inspected PI full folders were previews and the generated manifests found in PI output used development identities.

## Local validation

- rc-kit preflight passed against both target platforms with source candidates permitted for the existing `docopt` dependency. Local imports passed. Dry-run package selection does not establish target imports or kernel execution.
- Native APIs, package links, the launchers and resume flags were checked against the local code and upstream release/documentation. Bash syntax and Ruff checks passed for the deployment files. No generic master rc-kit file was edited.
- The preceding full PARSEC-VL regression run passed 896 tests with nine skips. The compatibility update passed 27 deployment checks, including patch digest enforcement and the full ARM64 CPU-readiness probe. Both DA3-specific regression tests also passed against the rebuilt wheel.
- The existing PI four-L40S E0 profile passed validation and two development fixture rollouts passed the strict audit with 22 checks. The one-plan smoke selection was also exercised locally with a synthetic TIGRIS profile to verify its deployment selection and input boundary.
- No native PyCOLMAP build, TIGRIS model service, physical smoke, cross-worker E0 comparison, campaign or actual Slurm scheduling measurement was executed.

## Files for review

The compatibility correction covers the TIGRIS installer and patch, the TIGRIS rc-kit environment stamp, the shared readiness entry point, regression tests and these TIGRIS guides. The previous deployment's reviewed file list is preserved at its publication commit.

```text
OVERALL TIGRIS READINESS: CPU artifacts and local launch logic verified, native GPU validation pending
CURRENT TIGRIS RESOURCE AVAILABILITY: Zero completely idle GPU nodes at operator snapshot, allocated GRES still to be checked
CURRENT ESTIMATED QUEUE WAIT: UNKNOWN

ARM64 ENVIRONMENT STATUS: Main and component package selection tested, native setup pending
EXISTING DEPENDENCIES REUSED: Exact PI pins and shared cache paths, RIT reuse unverified
DA3 DEPENDENCY: Approved optional-export patch, native setup pending
NATIVE CUDA COMPATIBILITY: Pending GH200 allocation and physical smoke

SHARED DATASET STATUS: Verified on PI, shared checksum audit pending
SHARED MODEL CHECKPOINT STATUS: Four PI pinned snapshots verified, shared checksum audit pending
REQUIRED ADDITIONAL TRANSFERS: UNKNOWN until shared cache inventory, at most 38.34 GB of assets plus manifest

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
REGRESSION RESULTS: Prior full suite 896 passed and 9 skipped, compatibility tests 27 passed plus 2 wheel regressions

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

REMAINING BLOCKERS: Operator asset and CPU setup, physical smoke, E0, actual scheduling evidence and production approval
DEPLOYMENT GUIDE: docs/RIT_TIGRIS_BICAS_VL_DEPLOYMENT.md
VALIDATION REPORT: docs/RIT_TIGRIS_BICAS_VL_VALIDATION.md
```
