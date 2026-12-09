# BICAS-VL SPORC validation

## Source and review

PI `icaps_27` and the published GitHub branch were both at `ad3e373ba3a6855aa5dcbed84b462b6c01d55a58` before this change. The starting tracked worktree was clean. The approved SPORC deployment is part of the joint SPORC and TIGRIS revision. Full campaign submission requires the researcher's approval after physical readiness.

The inspected PI full-run directories contain plan previews. The available generated-plan inventories and protocol freezes are development artifacts. The deployment preserves these artifacts and uses a SPORC-specific E0. The mathematical research modules, B7 policy, baselines, prompts, experimental eligibility, populations, cost definitions and primary endpoints were preserved. The job framework now checks compatibility when choosing profiles and reusing or resuming records. Original PI freezes retain their source hashes and can be verified with their recorded source checkout.

## PI evidence

| Check | Result |
| --- | --- |
| Source identity | Confirmed with local Git and a read-only GitHub query |
| rc-kit master | Every generic file in the project copy matched the master v5 byte for byte |
| Shell syntax and diff checks | Passed |
| Main dependency lock | `uv lock --check` passed. A disposable CPython 3.11.18 environment installed all 100 locked packages |
| rc-kit preflight | Passed for x86_64-manylinux_2_28 with source archives allowed for `docopt`. Local imports passed with CPython 3.11.2 and 3.11.18 |
| Exact component versions | All four component environments rebuilt in the disposable CPython 3.11.18 environment using the declared indexes and Git revisions. `uv pip check` passed |
| Local component checks | vLLM, SAM3 and DA3 CPU imports passed in both the PI and rebuilt environments. OR-Tools 9.14.6206 solved a one-variable CP-SAT problem both in the solver environment and through the master wrapper's Python path |
| Deployment regression coverage | Nonconsecutive and UUID masks, out-of-allocation rejection, service launcher masking, job-local endpoints, foreign listener rejection, cleanup, interruption, E0 compatibility, explicit reuse sources and retry of infrastructure failures |
| Full regression suite | 887 passed, nine skipped, zero failed in `tests/parsec_vl`. This includes 17 deployment tests |
| Cross-run integration | A separate CPU supplementary run reused all nine E05 records from its named main source. Its strict audit passed 20 checks with zero failures and warnings |
| Asset inventory | All required PI assets were present and verified against the generated transfer manifest, SHA-256 `1f937ba2f297218d2ff56b17360db7adb356ffd44440b64f1c87694cb1806586` |

The first PI regression pass had 869 passed, nine skipped and one failure. Without PI services running, the supplementary preflight required a model for the unauthorized E10b search experiment and stopped before recording its disposition. The preflight now consults the existing search authorization before requiring a model for E10b. The authorization, payload and optional experiment definitions were preserved. The new reuse-source index reads the explicitly named completed main run and preserves the origin of reused records. E13L repetitions retain their distinct fingerprints. Resume retains the recorded history and retries infrastructure-invalid attempts.

## Dependency and asset inventory

| Runtime | PI versions and sources | SPORC plan |
| --- | --- | --- |
| Main harness | CPython 3.11.2, Transformers 4.57.3, Hugging Face Hub 0.35.3, no PyTorch | Managed CPython 3.11.18, root `uv.lock`, same pinned research package versions |
| Qwen and OCR | vLLM 0.18.1, PyTorch 2.10.0, torchvision 0.25.0, CUDA 12.8 runtime package 12.8.90, Triton 3.6.0, FlashInfer 0.6.6, Transformers 4.57.3, Hub 0.35.3 | Isolated PyPI exact-version lock |
| SAM3 | PyTorch 2.10.0+cu128, torchvision 0.25.0+cu128, CUDA 12.8 runtime package 12.8.90, Hub 2.4.0 and SAM3 Git `2345a4ad109ac29c569da749c91d84f10dc08c40` | Existing pinned source and PyTorch cu128 index, isolated |
| Depth Anything 3 | PyTorch 2.10.0+cu128, torchvision 0.25.0+cu128, CUDA 12.8 runtime package 12.8.90, Hub 2.4.0, xFormers 0.0.36 and DA3 Git `3d835ec1a5802d64a8b8b15f817a1ab54809bfe4` | Existing pinned source and PyTorch cu128 index, isolated |
| Exact reference | OR-Tools 9.14.6206 in PI's existing persistent target | Isolated CP-SAT environment with its own exact dependency set. Campaign processes retain the master wrapper's search order, which resolves NumPy 2.4.6 and pandas 3.1.2 when the solver path is present |

The PI host reports glibc 2.36. The NVIDIA driver was unavailable to this session. DA3's successful CPU import reported that its xFormers memory-efficient attention backend could not load `mslk` from the frozen PI environment. The physical DA3 smoke must demonstrate actual inference on A100 with the pinned stack. No added accelerator package or model setting was assumed.

The main and supplementary offline data groups have 17,948 file entries and 5,205,180,766 bytes. The required model snapshots have 110 file and symlink entries and 33,131,046,425 bytes of regular files. The two retained E05 evidence files total 88,999 bytes. Together they represent at most 38,336,316,190 bytes of regular-file transfer before existing cache reuse. The asset tool records every checksum and symlink target. See the deployment guide for exact source and target roots, model revisions and resumable transfer.

## SPORC gates

An early read-only SSH probe reached the SPORC login host before publication review. Noninteractive authentication stopped at Duo MFA before any remote command ran. Remote inventory, Slurm submission, cache writes and GPU execution remain pending.

| Gate | Status |
| --- | --- |
| Account `defake`, partitions `sporc` and `sporc-gpu`, quota and checkout path | Proposed from the supplied configuration. Actual RIT account limits, free resources and quota unverified |
| Four A100 GPUs and 128 GB host memory | Requested defaults for planning. RIT lists 40 GB A100 GPUs. Actual job assignment and usable memory remain unverified. [RIT Research Computing FAQ](https://research-computing.git-pages.rit.edu/docs/faq.html) |
| Allocation-aware mapping | Verified in CPU tests. CUDA UUID equality, runtime computations, and matching compute processes remain cluster gates |
| Offline model and dataset readiness | PI sources verified. Target presence, checksums and required transfer remain unknown |
| Service startup and shutdown | CPU tests verified job-local endpoint selection, foreign-listener refusal and cleanup of supervised subprocesses. Physical A and B readiness, peak memory, localhost binding and cleanup require the SPORC smoke |
| CPU setup, package imports and solver | Local build and import evidence is available. RIT CPU node installation and imports pending |
| Four-GPU check, physical smoke and interruption drill | Pending |
| Full development E0 | Pending on each deployment. One declared retry is available for replica disagreement |
| Main, essential and complete supplementary campaigns | Pending authenticated SPORC readiness and explicit submission approval |
| Two-A100 fallback | Configured as a distinct deployment and needs the same validation gates |
| TIGRIS | Separate ARM64 and GH200 validation path. [TIGRIS validation](RIT_TIGRIS_BICAS_VL_VALIDATION.md) |

The available PI planning estimates are 8–12 hours for main, 40–70 minutes for essential supplementary, and 8 hours 45 minutes to 12 hours 15 minutes for complete supplementary. No timing estimate has been measured on A100. The separate full-dataset expansion counts are 27,390 and 1,773 live rollouts, approximately 700 and 45 four-GPU hours at the PI mean with ideal two-replica concurrency and before overhead.

The pinned Qwen weights occupy 16.33 GiB on disk. The pinned text config has 36 layers and eight 128-wide key/value heads, which imply 18 GiB of BF16 key/value storage for 131,072 tokens. This leaves limited space for vLLM and multimodal allocations at the unchanged 0.90 memory fraction on a 40 GB A100. Use the actual Qwen initialization and concurrent tool smoke as the fit check.

## Proposed publication files

- `.python-version`, `pyproject.toml`, `uv.lock`
- `rc/AGENT_TASK.md`, `rc/common.sh`, `rc/job.slurm`, `rc/preflight.sh`, `rc/project.env`, `rc/setup.sh`, `rc/status.sh`, `rc/submit.sh`, `rc/update.sh`, `rc/wait.sh`
- `scripts/env.sh`, `scripts/service.sh`, `scripts/parsec_vl/experiments/launchers/_common.sh`
- `scripts/sporc/assets.py`, `scripts/sporc/gpus.py`, `scripts/sporc/run.py`, `scripts/sporc/setup_services.sh`, `scripts/sporc/supervisor.py`
- `scripts/sporc/da3.lock.txt`, `scripts/sporc/ortools.lock.txt`, `scripts/sporc/sam3.lock.txt`, `scripts/sporc/vllm.lock.txt`
- `openvlharness/parsec_vl/agentic/audit.py`, `checkpoints.py`, `diagnostics.py`, `launch.py`, `live_tools.py`, `monitor.py`, `natural.py`, `replicas.py`, `reporting.py`, `run_identity.py`, `runner.py`, `services.py`, `suite.py` in that package
- `tests/parsec_vl/test_sporc_deployment.py`
- `docs/RIT_SPORC_BICAS_VL_DEPLOYMENT.md`, `docs/RIT_SPORC_BICAS_VL_VALIDATION.md`

The deployment guide provides the publication, login, inventory, clone, transfer, setup, check, smoke, E0, campaign, monitoring, interruption, audit and result retrieval commands. [Deployment guide](RIT_SPORC_BICAS_VL_DEPLOYMENT.md)

## Handoff summary

```text
PI SOURCE COMMIT: ad3e373ba3a6855aa5dcbed84b462b6c01d55a58
GITHUB BRANCH: icaps_27
DEPLOYMENT COMMIT: Full icaps_27 SHA in the publication handoff

RC-KIT VERSION: v5
RC-KIT INTEGRATION: Project configuration and hooks verified locally
MASTER RC-KIT PRESERVED: Yes, generic project copies match

MAIN ENVIRONMENT: BITE-harness-sporc, CPython 3.11.18, 100 locked packages
VLLM ENVIRONMENT: Isolated vLLM 0.18.1, Torch 2.10.0, CUDA 12.8
SAM3 ENVIRONMENT: Isolated pinned SAM3 Git source, Torch 2.10.0+cu128
DEPTH ENVIRONMENT: Isolated pinned DA3 Git source, Torch 2.10.0+cu128
OR-TOOLS VERSION: 9.14.6206
DEPENDENCY LOCK VALIDATION: Main and four component environments rebuilt locally

SPORC ACCOUNT: defake, association pending authenticated verification
SPORC PARTITION: sporc-gpu requested, verify in Slurm
SPORC GPU TYPE: A100 requested
GPU MEMORY: RIT documents 40 GB A100s, actual allocation pending
GPU COUNT: Four requested, separate two-GPU fallback prepared
GPU MAPPING VERIFIED: CPU regression tests passed, CUDA UUID and process checks pending
HOST MEMORY REQUIREMENT: 128 GB proposed, peak usage not measured

MODEL CACHE: Four pinned PI snapshots verified, target cache pending
DATASET CACHE: Main and supplementary PI inputs verified, target cache pending
MISSING ASSETS: Target inventory pending
TOTAL TRANSFER REQUIREMENT: Up to 38,336,316,190 bytes before cache reuse
OFFLINE EXECUTION READINESS: PI asset prerequisites verified, SPORC prep pending

JOB-SCOPED SERVICE SUPERVISION: Implemented and tested on CPU
REPLICA A READINESS: Physical readiness pending
REPLICA B READINESS: Physical readiness pending
PORT ISOLATION: Job-local endpoint and foreign-listener tests passed
GPU CLEANUP: CPU lifecycle tests passed, physical cleanup pending

PI REGRESSION RESULTS: 887 passed, 9 skipped, 0 failed
SPORC CPU VALIDATION: Pending
SPORC GPU VALIDATION: Pending
SPORC PHYSICAL SMOKE: Pending
SPORC E0 PROFILE: Pending

MATHEMATICAL METHODOLOGY PRESERVED: Yes
B7 PRESERVED: Yes
BASELINES PRESERVED: Yes
PRIMARY ENDPOINTS PRESERVED: Yes
PI RESULTS PRESERVED: Yes

MAIN FULL ESTIMATED RUNTIME: PI planning 8–12 h, SPORC measurement pending
ESSENTIAL SUPPLEMENTARY ESTIMATED RUNTIME: PI planning 40–70 min, SPORC pending
COMPLETE SUPPLEMENTARY ESTIMATED RUNTIME: PI planning 8 h 45 min–12 h 15 min, SPORC pending
FULL-DATASET ESTIMATED WORKLOAD: 27,390 main and 1,773 supplementary live rollouts

MAIN SLURM JOB ID: Pending approval and submission
SUPPLEMENTARY SLURM JOB ID: Pending approval and submission
MONITORING COMMAND: See Monitor, resume, audit and transfer in the deployment guide
RESUME COMMAND: See Monitor, resume, audit and transfer in the deployment guide
RESULT TRANSFER COMMAND: See Monitor, resume, audit and transfer in the deployment guide

DEPLOYMENT GUIDE: docs/RIT_SPORC_BICAS_VL_DEPLOYMENT.md
VALIDATION REPORT: docs/RIT_SPORC_BICAS_VL_VALIDATION.md
CHANGED FILES: 41, listed above
REMAINING BLOCKERS: Interactive RIT authentication, scheduled CPU and GPU validation, production approval
OVERALL READINESS: Local review ready, physical deployment validation pending
```
