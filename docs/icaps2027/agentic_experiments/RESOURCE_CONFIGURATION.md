# Resource configuration

The configuration is `configs/parsec_vl/experiments/resources.yaml`.

## 1. Logical capacities

The executors enforce logical semaphores. **They are not additional GPUs.**

| Pool | Default | Tools |
|---|---:|---|
| `gpu_sam3` | 1 | Visual_Grounding_Tool |
| `gpu_ocr` | 1 | OCR_Tool |
| `gpu_depth` | 1 | Depth_Estimation_Tool, Camera_Trajectory_Tool |
| `cpu_local` | 2 | Zoom_In_Tool, Python_Coding_Agent_Tool |

There are 4 global workers, with a per-worker cap of 2 concurrent actions.

## 2. Contention configurations (E8)

| Config | Capacities | Note |
|---|---|---|
| C1 | 1/1/1, cpu 1 | one concurrent demanding action per service |
| C2 | 2/2/2, cpu 2 | logical; physical support must be verified before live use |
| C3 | sam3 1, ocr 10, depth 1, cpu 4 | router safe maxima (backend-status limits) |
| C4_shared | 1/1/1, cpu 2 | the observation shares its service |
| C4_dedicated | sam3 2, 1/1, cpu 2 | dedicated observation instance |

The main-paper E8 uses C4_shared vs C4_dedicated. The supplementary E8 extends this to
C1–C3. The preregistered timeline exhibit is the first shared-blocking case at C4_shared.

## 3. Worker scaling (E7)

* Worker counts are `[1, 2, 4]` (optional 3), with fixed capacity and budget.
* `--workers 1,2,4` overrides them.
* A smoke check with `--workers 1,2,4` produced 12 records over workers {1, 2, 4}, and the
  audit passed.

## 4. Physical hardware governance

* All four GPUs showed 0 MiB in use during implementation. The framework never allocates
  GPUs; GPU services are external.
* GPUs 0 and 1 may host other users' workloads. GPU 1 belongs to another user. The framework
  must not start services on them.
* `service_status()` is read-only. Nothing is started, stopped or restarted.
* A FIXED_PLAN_LIVE run that needs an unreachable tool records `MISSING_DEPENDENCY` with the
  list of unreachable services. It never substitutes a mock.
* The occupancy audit checks that every rollout's timeline respects pool, global and
  per-worker capacity at all times.

## 5. Physical deployment (live-readiness pass, 2026-12-06)

The researcher authorized GPU 2 for Qwen3-VL-8B and GPU 3 for SAM3, OCR and Depth/Camera.
GPUs 0 and 1 are never used (`configs/parsec_vl/experiments/services.yaml`, which has
`forbidden_gpus: [0, 1]`). `scripts/parsec_vl/experiments/services.py verify` checks
placement with nvidia-smi pid→GPU mapping.

Measured concurrency on the deployed services (two simultaneous identical requests against
one, `verify_20261206_r2.json`):

| Service | 2-request / 1-request time | Physical capacity used |
|---|---:|---|
| SAM3 (gpu_sam3) | 1.88× | **1**: requests are serialized |
| Depth/Camera (gpu_depth) | 1.34× | 1 (declared; partial overlap is not claimed as a second slot) |
| OCR (vLLM, gpu_ocr) | 1.11× | 1 (declared; vLLM batches, but the logical pool stays 1) |

The logical capacities of 1 per GPU pool therefore match the deployment.

* No additional slots are invented.
* `resources.yaml` sets `physical_configs: [C4_shared, C1]`.
* C2 and C4_dedicated need a second physical SAM3 instance, so their FIXED_PLAN_LIVE
  rollouts (E08L) are recorded `NOT_APPLICABLE`. They remain available in replay.

## 6. Refinement (2026-12-06): measured cross-tool contention and replica throughput

These are development diagnostics (`diagnostics.py`), not paper results.

**Cross-tool contention** (replica A, GPU 3; `outputs/parsec_vl/_diagnostics/contention_A_20261206-r1.json`).

Method: development CountQA image; 4 rounds per condition; one request per service in a
concurrent condition; 1 Hz GPU sampling. The slowdown threshold, 1.30, was declared before
measurement.

| Condition | Grounding | OCR | Depth |
|---|---|---|---|
| alone (median s) | 2.500 | 1.179 | 4.991 |
| grounding + OCR (slowdown) | 1.053 | 1.021 | — |
| grounding + depth | 1.071 | — | 1.013 |
| OCR + depth | — | 1.109 | 1.034 |
| all three | 1.093 | 1.136 | 1.033 |

- Maximum pair slowdown 1.11, maximum triple slowdown 1.14, 0 errors.
- Decision: **PER_TOOL_POOLS_ADEQUATE**. The separate capacity-1 pools (`gpu_sam3`, `gpu_ocr`,
  `gpu_depth`) are kept as a defensible approximation of the shared perception GPU. No joint
  resource-group constraint was added.
- The residual 5–14% interference is unmodelled timing noise, and E11's duration perturbations
  cover it.
- Memory headroom: the perception GPUs held 43.3 GB of their 46.1 GB during the measurement (the
  services grow after warm-up). Three concurrent requests did not run out of memory, but the
  margin is small. Do not add services to these GPUs.

**One vs two replicas** (`outputs/parsec_vl/_diagnostics/throughput_AB_20261206-r1.json`).

Method: 24 mixed perception calls, 3 client threads per replica, one batch per condition.

| Condition | Wall time | Calls/min | Median call (s) | Mean util. of tool GPU |
|---|---:|---:|---:|---|
| replica A alone | 39.4 s | 36.6 | 3.74 | GPU 3: 41% |
| A + B split (12 + 12) | 19.2 s (max of 19.2 / 17.6) | 75.1 | 2.88 / 2.39 | GPU 3: 31%, GPU 1: 35% |

- Measured speedup on this batch: 2.05×, 0 errors.
- Client-side queueing was about 0.08–0.10 s per call. CPU load-1 was 1.7 alone and 4.8 split,
  on 64 cores.
- This is one small batch with per-call variance: the single-replica batch had a higher median
  call time. It is infrastructure calibration only, not a general twofold throughput claim. The
  model endpoint was not exercised.

**E0 replica comparability.**

- The first full development profile (`e00-dev-20261206-r1`) failed the declared replica check:
  the unpaired grounding median ratio was 1.54, against a tolerance of 1.25.
- On matched inputs, the paired geometric ratio was 1.18, and the hardware was identical with no
  foreign processes. The latency is heavy-tailed and content-dependent: on the same input, A and
  B differed by up to 2.9× (warm calls).
- The declared remedy (re-profile) was applied once. `e00-dev-20261206-r2` passed: all ratios
  ≤ 1.15, grounding 1.003.
- Between the two runs, the grounding median fell from 3.20 s to 1.61 s and depth from 3.43 s to
  2.85 s. Duration estimates therefore carry substantial run-to-run uncertainty, which E11
  (EST_PERTURBED) and the fidelity diagnostic (E2F) address. Both profiles are retained, and r2 is
  the development profile.
