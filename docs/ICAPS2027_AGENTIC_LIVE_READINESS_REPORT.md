# PARSEC-VL ICAPS 2027: live experimental environment recovery and practical readiness

Date: 2026-12-06. Branch `icaps_27` (nothing committed). This pass restored the services,
fixed the integration defects that blocked live execution, connected profiling to the
scheduler, configured the practical campaign, and verified everything with bounded PILOT
smoke tests on development data.

**No minor or full campaign was executed.** Every result below is a PILOT on development
examples and is not evidence for the paper.

Result root: `outputs/parsec_vl/icaps2027-agentic-experiments/`. All run directories named
here are relative to it. Earlier runs were preserved, including the implementation smoke
run `smoke-main-20261206-r3`. New results are in new versioned directories.

---

## 1. Original blockers and current status

| Reported blocker | Investigated cause | Status now |
|---|---|---|
| Qwen3-VL-8B :8222 unreachable | Not running: no process, and all four GPUs at 0 MiB (`outputs/parsec_vl/services/gpu_before_start_20261206.txt`). `.env` max-model-len 168000 does not fit one L40S | **Running** on GPU 2 at 131072 context; all 7 functional checks pass |
| SAM3 :8086 unavailable | Not running | **Running** on GPU 3; grounding verified (3 boxes) |
| OCR :8085 unavailable | Not running. At the script's fixed `--gpu-memory-utilization 0.45` it left no room for native-resolution depth requests | **Running** on GPU 3 at 0.25; exact known-text recovery verified |
| Depth :8087 unavailable | Not running. DA3 runs at native resolution (about 17 GB peak on a 2506×1876 image) and hit CUDA OOM next to OCR at 0.45 | **Running** on GPU 3 with expandable segments; depth and camera verified |
| Router :18103 working | Confirmed: this project's router (started 2026-11-30, config `paper_tools_no_image_search.yaml`) | Reused, not restarted |
| CPU Zoom works | Confirmed | Verified (0.44 s) |
| OR-Tools missing | Not missing: ortools 9.14.6206 was in `/tmp/parsec-budgeted-ortools`, which is not on the project venv's path | `reference.ensure_ortools()` appends the path only when ortools is not importable |
| 8 frozen tests fail (ortools) | Same cause | **Pass**: all 780 `tests/parsec_vl` tests pass with `PYTHONPATH=/tmp/parsec-budgeted-ortools:$PWD` |
| No natural LIVE run | Model down, plus three integration defects: `BenchmarkSpec.tool_profile` missing, a studio default `configs/benchmarks/visual_tools.yaml` that does not exist, and `.env` not loaded in the child run. Also the MindCube images were not extracted and `LMUData` resolved relative to the working directory | **Natural LIVE runs and is scored** (§7) |
| No GPU conditional plan | Tools down. The earlier live smoke was a 3-action CPU Zoom plan | **B3/B6/B7 on SAM3/OCR/Zoom plans, physically** (§9) |
| Most ablations inactive | The smoke plans did not contain structures where the ablated components matter | Targeted development plan sets; A1/A2/A3/A9 activate live, and A5 activates in replay (§11) |
| No minor/full campaign | By instruction | Still **not executed** (by instruction) |

## 2. Repairs

Service infrastructure. The repository's own `scripts/service.sh`/`scripts/env.sh` launchers
are reused.

* `configs/parsec_vl/experiments/services.yaml`: authorized GPUs [2, 3], forbidden [0, 1],
  tmux session `parsec`, ports, health paths, stages, minimum free memory, and per-service
  appended arguments (`--max-model-len 131072`; OCR `--gpu-memory-utilization 0.25`; Depth
  `PYTORCH_ALLOC_CONF=expandable_segments:True`). The router is `reuse_only`.
* `openvlharness/parsec_vl/agentic/services.py`, with CLI wrapper
  `scripts/parsec_vl/experiments/services.py`, provides `status | preflight | start | verify | stop`:
  * `status` and `preflight` are read-only.
  * `start` requires `--authorize-gpus` and refuses:
    * GPUs that are not authorized, or are forbidden;
    * a `.env` value that differs from the configured GPU (`env.sh` re-exports `.env`, so
      that value is the effective one);
    * a port already held by another process;
    * an unhealthy `reuse_only` service.
  * `start` launches each service in its own tmux window with a service-specific log, waits
    up to 900 s for health, and records pane pid, server pid and command line.
  * `verify` makes real model and tool requests and checks GPU placement with nvidia-smi
    pid→GPU mapping.
  * `stop` signals only recorded pids and their descendants. It refuses if a pid was reused.
* `.env` was not edited. Its GPU lines already matched the authorization (Qwen 2, tools 3).
  The stale 168000 context length is overridden by the appended argument (argparse: last
  value wins).

Integration and methodology:

* Natural runs:
  * `natural.py` loads the agent config explicitly and loads `.env`.
  * It records declared plans, Phase-4 records, the configured policy and the scheduler
    dispatch order.
  * New `controlled_plan_run` (real AgentFactory and real tools) for hook verification.
* Principal agent profile `configs/parsec_vl/experiments/agent_local_tools.yaml`:
  * a copy of `paper_tools_no_image_search.yaml` without the paid `text_search`/`web_visit`;
  * E10b alone keeps the search profile.
* Live counterparts E02L/E03L/E04L/E08L (FIXED_PLAN_LIVE):
  * separate experiment ids, directories and pairing keys (`pair_key` includes
    `execution_mode`), so live and replay records are never pooled;
  * `registry.base_id()` maps them to their base experiment for analysis.
* Frozen E0 development profile, `--estimates-profile`:
  * consumed by plan generation, policies, adapter residual durations and deadline/budget
    anchors;
  * the plan id hashes the estimates;
  * FIXED_PLAN_LIVE refuses priors.
* Development split `--split development` for every pilot (§13).
* Live execution hygiene: warm-up calls excluded from records (`live_warmup.jsonl`), and
  method order rotated per plan (removes cold-start bias; r1 is superseded for this reason).
* Mechanism signals per rollout (`scheduling.mechanism`), with conditioned separation
  computed offline (level B re-run on the recorded level-E decision states). The shadow
  comparison compares decision sets, not launch order, and includes forced actions.
* Campaign profiles (`campaign_profiles.yaml`), `--campaign-profile`, a printed and written
  execution mode per rollout (`planned_rollouts.jsonl`), and fail-fast preflight (§14).
* E0: `--samples-per-dataset` sets the repetitions per tool. Records include input
  dimensions, GPU memory, queue time, errors, and warm versus cold status. Camera uses MMSI
  multi-image development units.
* Plan generation: `--structures/--families/--only/--selection-note`. It refuses to
  overwrite an existing plan set.
* Audit:
  * new checks "one execution mode per experiment" and "physical counterpart contains
    physical executions only";
  * the ablation trace-difference check now counts every executed rollout, with the status
    in the signature. It previously skipped non-completed rollouts and so missed A9's
    budget exhaustion;
  * run-level warnings are labelled WARN in VERIFICATION.md.
* Data: MindCube prepared from the cached pinned archive (offline, 3,268 images), and
  `LMUData` made absolute.

The frozen research modules (`openvlharness/parsec_vl/research/`) and their tests are
unchanged. The audit verifies `research_aggregate` in every run.

## 3. Effective GPU assignment

| GPU | Service | Memory after verification |
|---|---|---|
| 0 | none (other users' workloads; never used) | 0 MiB |
| 1 | none (other users' workloads; never used) | 0 MiB |
| 2 | Qwen3-VL-8B (vLLM, `--gpu-memory-utilization 0.90`) | 40.5–41.3 GB |
| 3 | SAM3 + PaddleOCR-VL-1.5 (vLLM 0.25) + Depth-Anything-3 | 39.6–42.6 GB |

`verify` reported `forbidden_gpu_used: []` and correct placement for all four services.
They run in tmux session `parsec` and were left running for the researcher.

## 4. Service versions and model configuration

* vLLM 0.18.1, torch 2.10.0+cu128, CUDA 12.8, driver 615.71.10; sam3 0.1.0; depth-anything-3
  0.0.0.
* Checkpoint snapshots:

  | Model | Snapshot |
  |---|---|
  | Qwen3-VL-8B-Instruct | 0c351dd01ed87e9c1b53cbc748cba10e6187ff3b |
  | SAM3 | 3c879f39826c281e95690f02c7821c4de09afae7 |
  | DA3 | 8615eefb62f2db4f8d6ebaa59160086981672829 |
  | PaddleOCR-VL-1.5 | 2a4195faa5e7914c12f2fc601d72c81caf8d2da5 |

* Model: `Qwen/Qwen3-VL-8B-Instruct` at `http://127.0.0.1:8222/v1`, `max_model_len` 131072.
  This equals the agent profile's `max_context_length` (131072). The KV cache holds
  150,592 tokens.

## 5. Service verification (smoke items 1–4)

`outputs/parsec_vl/services/verify_20261206_final.json` (earlier: `_r1`, `_r2`):

| Check | Result |
|---|---|
| Model: process, /health, /v1/models, max_model_len | ok; 131072; context consistent |
| Text completion | "ready", 0.06 s |
| Multimodal | ok, 4,624 prompt tokens, 0.30 s |
| Tool call | `Zoom_In_Tool` with valid arguments, 1.56 s |
| Harness client (`ModelAdapter.generate_text`) | ok, 0.09 s |
| Grounding (SAM3) | 3 boxes |
| OCR | exact "PARSEC SERVICE\nCHECK 2027" from a rendered known-text image (0.37 s) |
| Depth | ok, native-resolution 2500 px image (5.2–14.2 s depending on size) |
| Camera trajectory | 2-image MMSI development unit, 2 cameras (1.7–4.0 s) |
| Zoom | ok, 0.44 s |
| Coexistence | all ready at once; no OOM after the OCR reduction |

All tool calls go through the harness capabilities to the router on 18103. The router
registers 8 tools. `Image_Search` is not registered. `Text_Search_Tool` and
`Webpage_Visit_Tool` are registered on the router, but the principal agent profile does not
expose them, and no search call was made.

Physical concurrency (2 simultaneous requests against 1): SAM3 1.88× (serialized), Depth
1.34×, OCR 1.11×. The physical capacity is one demanding action per GPU pool. That matches
the logical capacities, and no additional slots were declared
(`docs/icaps2027/agentic_experiments/RESOURCE_CONFIGURATION.md` §5).

## 6. E0 profiling and its consumption (smoke item 2–4, calibration)

* Pilot `e00-pilot-20261206-r1`: 2 requests per tool on development images; audit 18/0/0.
* Each record contains:
  * service latency;
  * queueing latency;
  * GPU memory;
  * warm versus cold status;
  * errors;
  * input dimensions;
  * the charge definition.
* Warm medians: grounding 1.632 s, OCR 1.072 s, depth 2.818 s, camera 0.496 s, zoom 0.290 s.
* Artifact: `e00-pilot-20261206-r1/main/E00_system_profile/duration_estimates.json`, with
  fingerprint `a66c75d39e53`.
  * Estimation method: median warm service time on development inputs.
  * Resource mapping: gpu_sam3, gpu_ocr, gpu_depth (depth and camera), cpu_local.
  * Fallback for an unprofiled tool: the declared prior (`montecarlo.PROBE_PRIORS`), listed
    as `fallback_priors`.
* Consumers via `--estimates-profile`: `Context.estimates()`, which drives plan action
  estimates, every policy's `View.estimates`, Phase-4 residual durations, and
  deadline/budget anchors. The profile path and fingerprint are written to
  `experiment_manifest.json` and to the plan-set index, and the plan id changes with the
  profile (tested).
* Plans are built before execution, so a same-run E0 profile is never consumed. The master
  runner takes a *frozen development* profile. Test measurements never feed the scheduler.
* Natural runs: B7's natural hook uses the plan executor's own duration model, not the E0
  profile. This is a limitation (§14).

## 7. Natural execution and official scoring (smoke items 5, 9)

`live-smoke-20261206-r3/main/E01_natural_vqa`: real Qwen3-VL-8B agent and real tools,
development split. Audit 20/0/0, including "answer scoring reproduces from final answers".

| Dataset / question | Method | Final answer | Scorer | Correct | Status | Tool calls | Model requests | Latency |
|---|---|---|---|---|---|---:|---:|---:|
| CountQA countqa_0170_q0 | B1 | 24 | rule:fsc147.parse_count | no | COMPLETED_INCORRECT | 0 | n/a | 15.3 s |
| CountQA countqa_0170_q0 | B7 | 1 | rule:fsc147.parse_count | no | COMPLETED_INCORRECT | 4 | 11 | 37.0 s |
| VStarBench 0 | B1 | A. rubber | rule:matching_util.can_infer | yes | COMPLETED | 0 | n/a | 18.8 s |
| VStarBench 0 | B7 | A. rubber | rule:matching_util.can_infer | yes | COMPLETED | 4 | 11 | 31.2 s |

What these runs verify:
* The original dataset scorers handle answer extraction, reference handling, incorrect-answer
  accounting (COMPLETED_INCORRECT is counted, not dropped) and report generation.
* No external judge was used.
* An earlier natural debug run (`natural-debug-20261206-r1`, CountQA, B7) answered 12,
  which was scored incorrect. It used 10 tool calls (grounding, zoom, coding), 17 model
  requests and 86.7 s.

**Natural hook.** In all natural runs the agent declared **no** `Execute_Action_Plan` plan.
B7 therefore ran exactly as B6 (e5), and every record states "the agent declared no plan:
B7 ran exactly as B6 (e5)". No mechanism activation is claimed for natural runs.

**Controlled hook verification** (`hook-verify-20261206-r1`, real agent, real tools,
VStarBench development image, labelled PILOT). The task asks the agent to declare an
Execute_Action_Plan with an OCR main branch and a Zoom→OCR alternative.

| | B6 | B7 |
|---|---|---|
| Declared plans | 1 | 3 |
| Phase-4 records | 0 | 6 (all NO_CONTRADICTION) |
| Deduction | none | two records force the alternative and add the demoted primary (`forced branches added: ['primary']`, `changed: true`) |
| Tool calls / model requests | 8 / 14 | 11 / 12 |
| Latency | 40.5 s | 42.5 s |

This verifies that agent-generated plans reach `Phase4PlanExecutor._choose_speculation` and
that its deductions change the speculative branch selection. The plan is controlled, not
natural behaviour, and is reported as such.

## 8. Conditional physical workflow (smoke items 6–7)

* Frozen development plan set `_plans/mechanism-diagnostic-dev-20261206-b`, with exact
  references all OPTIMAL. It holds three benchmark-grounded plans on physical tools:
  * `inspection_ocr-05-resource_delayed_observation` (FREAK_MCQ 746: OCR, Zoom);
  * `grounding_counting-05-resource_delayed_observation` (FSC147_val 916: SAM3);
  * `grounding_counting-06-useful_speculation` (CountQA countqa_0598_q0: SAM3).
* Plus the CPU Zoom diagnostic.
* The plans are controlled constructions over real images, not agent-generated.

`live-smoke-20261206-r3/main/E02_conditional_execution` (live; B3, B6, B7; audit 18/0/0):

| Plan | B3 | B6 | B7 |
|---|---|---|---|
| gc-05 (deadline 4.67 s, cap 3) | COMPLETED, 0.70 s, 3 credits, 0 speculative | **PARTIAL**: spent 2 of 3 credits on speculation; no admissible action left | **COMPLETED**, 0.72 s, 0 speculative (reservation kept the mandatory acquisition affordable) |
| gc-06 (deadline 4.00 s, cap 4) | COMPLETED, 9.53 s, 2 credits | COMPLETED, 9.56 s, 4 credits (2 speculative, unused) | COMPLETED, 9.66 s, 4 credits (2 speculative, unused) |
| io-05 (deadline 3.80 s, cap 3) | PARTIAL: the OCR step `ra` returned no text | TOOL_ERROR (same cause) | PARTIAL (same cause) |

The r2 run (`live-smoke-20261206-r2`) gave the same picture: gc-05 B6 PARTIAL and B7
completed at 0.713 s.

* All of gc-06 misses its deadline, which was calibrated on the one-sample pilot profile
  (§14).
* io-05 fails for every method because OCR finds no text in that natural photo. This is a
  real tool outcome and is reported, not filtered.

### 8b. Physical budget trade-off and contention (`live-smoke-20261206-r4`, audit 38/0/0)

* **E04L** (FIXED_PLAN_LIVE, plan set b, B3/B5/B6/B7 × TIGHT/MODERATE, 24 rollouts):
  * gc-05: at both levels B3 and B7 complete (0.63–0.73 s), while B5 and B6 end PARTIAL
    after spending 2 of 3 credits on speculation.
  * gc-06: all complete in 8.2–9.5 s, with B3 using 2 of 4 credits and the others 4 of 4.
  * io-05: fails for all methods (OCR finds no text).
  * On these plans TIGHT and MODERATE give the same cap, so the smoke shows no budget-level
    effect.
* **E08L** (FIXED_PLAN_LIVE, B3/B6/B7/B7-A4 × C4_shared/C4_dedicated, 24 rollouts):
  * The 12 C4_shared rollouts ran physically. On gc-05, B3, B7 and B7-A4 complete in
    0.73–0.74 s, while B6 ends PARTIAL.
  * The 12 C4_dedicated rollouts are NOT_APPLICABLE: there is one SAM3 instance, and no
    capacity was invented.
  * A4 behaved exactly like B7 live as well.

## 9. Does the methodology change execution? (§19)

The fields are recorded per rollout in `scheduling.mechanism` (r3, live):

| Field | gc-05 B7 | gc-06 B7 | io-05 B7 | Zoom diagnostic B7 |
|---|---|---|---|---|
| Adapter invoked | yes | yes | yes | yes |
| Model supported | yes | yes | yes | **no** (outside the supported model) |
| Necessary acquisition deduction | no | **yes** | no | no |
| Latest-start deduction | yes | yes | yes | no |
| Conditioned separation strengthened | no | no | no | n/a |
| Budget reservation changed | **yes** | no | **yes** | no |
| Dispatch decision changed | **yes** | **no** (same decisions as B6; forced acquisitions equal greedy's) | **yes** | no |
| Fallback invoked | no | no | no | no |

On gc-05 the future-budget reservation changed an actual physical dispatch decision, and that
decided completion (B7 COMPLETED against B6 PARTIAL). On gc-06 B7 deduced necessary
acquisitions, but greedy selected the same actions, so the decisions were identical to B6.
This is reported as no change.

**Conditioned separation was never strengthened** on any live or replay development plan:
level E gave no stronger deduction than level B on the recorded decision states (3–4
epochs compared per plan). No activation is claimed for it.

## 10. Execution-mode table of the master runners (§21)

Before this pass, a main-paper minor or full campaign physically executed only E0 and E1.
E2/E3/E4/E8 defaulted to TRACE_REPLAY. Now (`campaign_profiles.yaml`):

| Experiment | Mode | Practical | Replay | Supplementary |
|---|---|:-:|:-:|:-:|
| E00 profiling | LIVE | ✔ | | ✔ |
| E01 natural VQA | LIVE | ✔ | | |
| E02 conditional (large population) | TRACE_REPLAY | ✔ | ✔ | |
| E02L conditional | FIXED_PLAN_LIVE | ✔ | | |
| E03 ablations (large population) | TRACE_REPLAY | ✔ | ✔ | ✔ |
| E03L ablations | FIXED_PLAN_LIVE | ✔ | | |
| E04 budget trade-off (large population) | TRACE_REPLAY | ✔ | ✔ | |
| E04L budget trade-off (TIGHT, MODERATE) | FIXED_PLAN_LIVE | ✔ | | |
| E04b deadline sensitivity | TRACE_REPLAY | | | ✔ |
| E05 retained mathematics | RETAINED_EVIDENCE | ✔ | ✔ | ✔ |
| E05b exact reference | EXACT_REFERENCE | ✔ | ✔ | |
| E06 natural behaviour | TRACE_ANALYSIS (of the live E1 traces) | ✔ | | ✔ |
| E07 worker scaling | TRACE_REPLAY | | | ✔ |
| E08 contention (large population) | TRACE_REPLAY | ✔ | ✔ | ✔ |
| E08L contention (C4_shared, C1) | FIXED_PLAN_LIVE | ✔ | | |
| E09 backbones | LIVE | | | ✔ (blocked by authorization) |
| E10 extended benchmarks | LIVE | | | ✔ |
| E10b search benchmarks | LIVE | | | flag + authorization |
| E11 robustness, E12 comparators, E13 seeds | TRACE_REPLAY | | | ✔ |
| E13b full dataset | LIVE | | | flag |

The smaller live populations (E0xL) and the larger replay populations (E0x) are separate
experiments and report separately. The mixed profile requires `--experiments` (for example
`E01,E02L,E03,E05b`).

## 11. Ablation activation (§20, smoke item 8)

**Live** (`live-smoke-20261206-r3/main/E03_ablation`, FIXED_PLAN_LIVE, plan set b, A0–A3 and
A9; audit 21/0/0, every variant changes at least one trace):

* **A9 (no future-budget reservation):** on gc-05 it ends PARTIAL, spending 2 credits on
  speculation, while A0 completes in 0.72 s. This reproduces B6's failure, so the reservation
  is the active component.
* **A1 (no parallel execution):** on gc-06 its evidence-ready time is 11.19 s against A0's
  9.66 s, and the dispatch differs.
* **A2 (no speculation):** on gc-06 it commits 2 of 4 credits against A0's 4, with no
  speculative calls.
* **A3 (no information-aware acquisition reasoning):** on gc-05 the reservation and dispatch
  still change, but on gc-06 the forced acquisition is not dispatched (A0: forced dispatched).

**Replay** (`replay-ablation-dev-20261206-r3`, TRACE_REPLAY, plan set c; four development
plans chosen from a replay survey; A0–A9; audit 22/0/1):

* Number of plans whose trace differs from A0:

  | A1 | A2 | A3 | A4 | A5 | A6 | A7 | A9 |
  |---:|---:|---:|---:|---:|---:|---:|---:|
  | 3 | 3 | 2 | **0** | 1 | **0** | **0** | 1 |

* A5 (no joint completion-cost reasoning) spends 5 credits against A0's 2 on io-07.
* A9 is BUDGET_EXHAUSTED on gc-05, where A0 completes.
* **A4 (no capacity-conditioned reasoning) had no effect on any development plan.** No
  activation is claimed. The audit warning stays.
* A8 is NOT_APPLICABLE: X10 is offline only.

## 12. Readiness dispositions (§33)

| Experiment | Disposition | Evidence |
|---|---|---|
| E0 profiling | READY_LIVE_VERIFIED | pilot E0, all 5 tools; full 30-repetition profile still to run |
| E1 natural VQA | READY_LIVE_VERIFIED | r3 E01: scored live; hook verified on a controlled plan |
| E2 conditional, replay | READY_REPLAY_VERIFIED | smoke-main-20261206-r3; replay survey |
| E2L conditional, live | READY_LIVE_VERIFIED | r2/r3 E02, physical B3/B6/B7 |
| E3 ablations, replay | READY_REPLAY_VERIFIED | replay-ablation-dev-20261206-r3 |
| E3L ablations, live | READY_LIVE_VERIFIED | r3 E03, A0–A3 and A9 |
| E4 budget, replay | READY_REPLAY_VERIFIED | smoke-main-20261206-r3 |
| E4L budget, live | READY_LIVE_VERIFIED | r4 E04L, 24 rollouts at TIGHT/MODERATE |
| E5 retained theory | READY_REPLAY_VERIFIED (retained evidence; nothing to run live) | smoke-main-20261206-r3 |
| E5b exact reference | READY_REPLAY_VERIFIED (exact reference; ortools now available) | smoke-main-20261206-r3; plan sets b/c all OPTIMAL |
| E6 behaviour analysis | READY_LIVE_VERIFIED on live traces | analyses the E1 live traces |
| E8 contention, replay | READY_REPLAY_VERIFIED | smoke-main-20261206-r3 |
| E8L contention, live | READY_LIVE_VERIFIED for the C4_shared arm; the C4_dedicated arm is UNSUPPORTED on the deployed hardware (recorded NOT_APPLICABLE) | r4 E08L: 12 physical C4_shared rollouts, 12 NOT_APPLICABLE (needs a second SAM3 instance) |
| E9 backbones | BLOCKED_BY_AUTHORIZATION | no second backbone cached; no download without approval |
| E10 extended benchmarks | IMPLEMENTED_NOT_YET_LIVE_VERIFIED | model available; not run in this pass |
| E10b search benchmarks | BLOCKED_BY_AUTHORIZATION | search cap not renewed; local judge must be authorized and disclosed |
| E13b full dataset | IMPLEMENTED_NOT_YET_LIVE_VERIFIED | gated by `--execute` and its flag |

## 13. Calibration and confirmatory validity (§27–28)

* Budgets are in local tool credits (1 per committed attempt). They are not currency. Model
  usage is local, and paid search is off.
* Deadlines are wall seconds, anchored on development estimates.
* See `docs/icaps2027/agentic_experiments/BUDGET_ACCOUNTING.md` §6 and
  `SAMPLING_PROTOCOL.md` §7.
* Procedure:
  * pilots use the development split (unit index ≥ 60, disjoint from every confirmatory
    population);
  * configurations and the E0 profile are frozen before minor;
  * minor is readiness only and is never pooled with full.

## 14. Fail-fast preflight and campaign planning (§24)

`run_all_main_paper.py`/`run_all_supplementary.py` derive requirements from the selected
experiments:

| Experiments | Requirement |
|---|---|
| natural LIVE | the model endpoint |
| E00 and E0xL | every physical tool |
| E0xL | additionally a frozen E0 profile |

With a requirement missing, `--execute` stops before launching anything (exit 2) and writes
`campaign_preflight.json`. This is tested in
`test_master_runner_stops_before_launching_when_requirements_are_missing`. `--plan-only`
still prints the plan with blocked rollouts marked. The replay profile needs no services.

Strict experiment preflight (`preflight.py --mode full --strict`): exit 0, `p0_blockers: []`,
model, router and all tools reachable, research modules ok.

**Planned rollouts** (`--plan-only`, written to `planned_rollouts.jsonl`):

* Practical, with a frozen profile:
  * minor: 457 new.

    | Experiment | E00 | E01 | E02 | E02L | E03 | E03L | E04 | E04L | E05 | E05b | E06 | E08 | E08L |
    |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
    | Rollouts | 15 | 48 | 60 | 60 | 72 | 72 | 144 | 96 | 9 | 12 | 1 | 96 | 96 |

    E08L includes 48 NOT_APPLICABLE.
  * full: 2,262 new.

    | Experiment | E00 | E01 | E02 | E02L | E03 | E03L | E04 | E04L | E05 | E05b | E06 | E08 | E08L |
    |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
    | Rollouts | 140 | 1,200 | 240 | 120 | 144 | 144 | 288 | 192 | 9 | 48 | 1 | 192 | 192 |

    E08L includes 96 NOT_APPLICABLE.
* Replay:
  * minor: 393 (E02 60, E03 72, E04 144, E05 9, E05b 12, E08 96).
  * full: 921 (E02 240, E03 144, E04 288, E05 9, E05b 48, E08 192).
* Supplementary:
  * minor: 1,303 rollouts. LIVE 177 (E00 15, E09 36 runnable plus 72 blocked by
    authorization, E10 54). Replay 1,116, retained 9, trace analysis 1.
  * full: 3,468 rollouts. LIVE 1,226 (E00 140, E09 180 runnable plus 360 blocked, E10 546).
    Replay 2,232.

## 15. Remaining limitations

1. **The E0 profile is a pilot**, with one warm sample per tool. The live gc-06 deadline
   (4.0 s) was missed by every method (about 9.5 s observed). Run the full E0 campaign on
   development inputs and freeze it before minor.
2. **Natural agents rarely declare plans.** In 3 natural runs Qwen3-VL-8B declared none, so
   B7 equals B6 there. The hook works on controlled plans (§7). Natural E1 differences
   between B6 and B7 are expected to be small unless the agent declares plans.
3. **The natural hook's deadline** uses the plan executor's duration model (Monte Carlo
   priors), not the frozen E0 profile.
4. **Conditioned separation (level E over B) was never strengthened**, and A4 had no effect
   on any development plan. Neither is claimed.
5. **Physical capacity is 1 per GPU pool.** SAM3 is serialized. C2 and C4_dedicated are
   NOT_APPLICABLE live.
6. On these plan sets TIGHT and MODERATE give identical caps, so the live budget levels do
   not differ on the smoke plans.
7. The OCR plan io-05 fails for every method: no text on the image.
8. The live smoke r3 audit shows one WARN, "source identity changed". The only change since
   the run is the audit/reporting code (`audit.py` trace-difference counting and
   `reporting.py` labels). Record-producing code and research modules are identical (per-file
   hashes compared). The replay ablation was re-run as r3 under the final code.
9. E9 has no second backbone. E10b has no search authorization, and the local Qwen judge
   (`configs/benchmarks/judge_local_qwen.yaml`, local :8222, no paid API) is an evaluation
   deviation from the upstream GPT-4o judge that must be disclosed if it is used.
10. OR-Tools lives in `/tmp`, which can be cleared by a reboot. `ensure_ortools()` restores
    the path. If the directory disappears, reinstall `ortools==9.14.6206` there (no project
    venv change was made).

## 16. Tests and audits (§34)

| Suite | Result |
|---|---|
| New readiness tests (`test_agentic_live_readiness.py`) | 15 passed |
| Agentic tests (scheduling, data, infrastructure) | 90 passed |
| Previously failing OR-Tools tests (phase 3) | 23/23 passed |
| Full `tests/parsec_vl` regression (`PYTHONPATH=/tmp/parsec-budgeted-ortools:$PWD`) | **780 passed, 0 failed, 0 skipped** (143 s) |
| Strict audits | live-smoke r3 60 pass / 0 fail / 1 warn (source identity, item 8 above); r4 38 / 0 / 0; replay-ablation r3 22 / 0 / 1 (A4/A6/A7 no effect); E0 pilot 18 / 0 / 0; natural-debug 20 / 0 / 0 |

## 17. Command catalog (§35; every interface checked with `--help` or executed)

`P=scripts/parsec_vl/experiments`; run from the repository root with the project venv. Set
`export PYTHONPATH=/tmp/parsec-budgeted-ortools:$PWD` for exact references. `PROF` is a frozen
E0 profile, for example
`outputs/parsec_vl/icaps2027-agentic-experiments/e00-full-<date>/main/E00_system_profile/duration_estimates.json`.
Standalone and master runs both write the profile to `<run>/main/E00_system_profile/duration_estimates.json`.

| # | Purpose | Command |
|---|---|---|
| 1 | Service status (read-only) | `python $P/services.py status` |
| 2 | Safe startup (dry check first) | `python $P/services.py preflight --authorize-gpus 2,3` then `python $P/services.py start --authorize-gpus 2,3` (`--only qwen,sam3,...`) |
| 3 | Functional verification | `python $P/services.py verify --output outputs/parsec_vl/services/verify_<date>.json` |
| 4 | Safe shutdown (only services it launched) | `python $P/services.py stop` (`--only ocr`) |
| 5 | Strict preflight | `python $P/preflight.py --mode full --strict` |
| 6 | Full E0 profiling (development inputs) | `python $P/exp00_system_profile.py --mode full --run-id e00-full-<date> --split development --execute` |
| 7 | Natural LIVE smoke | `python $P/exp01_natural_vqa.py --mode smoke --run-id nat-smoke-<date> --split development --datasets CountQA,VStarBench --methods B1,B7 --samples-per-dataset 1 --execute` |
| 8 | Conditional FIXED_PLAN_LIVE smoke | `python $P/exp02_conditional_execution.py --mode smoke --run-id live-smoke-<date> --execution-mode FIXED_PLAN_LIVE --plans <plan-set> --methods B3,B6,B7 --split development --estimates-profile $PROF --execute` |
| 9 | Plan generation and validation | `python $P/exp02_generate_plans.py --mode full --estimates-profile $PROF --plans-dir outputs/parsec_vl/icaps2027-agentic-experiments/_plans/<name>`; `python $P/exp02_validate_plans.py --plans-dir <same>` |
| 10 | Main-paper minor practical | `python $P/run_all_main_paper.py --mode minor --campaign-profile practical --run-id main-minor-<date> --estimates-profile $PROF --execute` |
| 11 | Main-paper full practical | `python $P/run_all_main_paper.py --mode full --campaign-profile practical --run-id main-full-<date> --estimates-profile $PROF --execute` |
| 12 | Supplementary minor | `python $P/run_all_supplementary.py --mode minor --run-id supp-minor-<date> --main-run <main-run-dir> --estimates-profile $PROF --execute` |
| 13 | Supplementary full | `python $P/run_all_supplementary.py --mode full --run-id supp-full-<date> --main-run <main-run-dir> --estimates-profile $PROF --execute` |
| 14 | Offline replay campaign | `python $P/run_all_main_paper.py --mode full --campaign-profile replay --run-id replay-full-<date> --estimates-profile $PROF --execute` |
| 15 | Physical ablations | `python $P/exp03_ablation.py --mode minor --live-counterpart --run-id <run> --estimates-profile $PROF --execute` (`--variants A0,A1,A2,A3,A9`) |
| 16 | Physical budget trade-off | `python $P/exp04_budget_tradeoff.py --mode minor --live-counterpart --run-id <run> --estimates-profile $PROF --execute` |
| 17 | Physical contention | `python $P/exp08_resource_contention.py --mode minor --live-counterpart --run-id <run> --estimates-profile $PROF --execute` |
| 18 | Resume | the same command plus `--resume` (completed rollouts are skipped; blocked ones are retried) |
| 19 | Reports | `python $P/generate_reports.py --run-dir outputs/parsec_vl/icaps2027-agentic-experiments/<run>` |
| 20 | Final audit | `python $P/audit_results.py --run-dir outputs/parsec_vl/icaps2027-agentic-experiments/<run> --strict` |

Individual experiment scripts execute when run (as in items 7–8; `--execute` is accepted). The master runners execute only with `--execute`. To preview any campaign, replace `--execute` with `--plan-only`: it prints the execution mode
and disposition of every rollout and writes `planned_rollouts.jsonl`. A mixed campaign is
`run_all_main_paper.py --campaign-profile mixed --experiments E01,E02L,E03,E05b ...`.

## 18. Result locations

| Run | Content |
|---|---|
| `outputs/parsec_vl/services/` | service logs, `managed_services.json`, verification JSON, pre-start GPU snapshot |
| `e00-pilot-20261206-r1` | E0 pilot and the frozen development profile |
| `natural-debug-20261206-r1` | first natural LIVE run |
| `hook-verify-20261206-r1` | controlled hook verification |
| `live-smoke-20261206-r2` | live E02/E03 with warm-up (r1 superseded: cold-start bias) |
| `live-smoke-20261206-r3` | final live smoke: E02, E03 (A0–A3, A9) and E01 |
| `live-smoke-20261206-r4` | live E04L and E08L |
| `replay-ablation-dev-20261206-r3` | replay A0–A9 (r1/r2 superseded by audit-code changes; same records) |
| `_plans/mechanism-diagnostic-dev-20261206{,-b,-c}` | frozen development diagnostic plan sets |
