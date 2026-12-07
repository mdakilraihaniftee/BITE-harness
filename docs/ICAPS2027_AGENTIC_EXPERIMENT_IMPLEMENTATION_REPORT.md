# ICAPS 2027 PARSEC-VL — agentic experiment implementation report

> **Update 2026-12-06 (live-readiness pass).** The environment blockers described below were resolved; see `docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md` for the current state. Qwen3-VL-8B (:8222, GPU 2, 131072 context), SAM3 (:8086), OCR (:8085) and Depth/Camera (:8087), all on GPU 3, are running and functionally verified (`scripts/parsec_vl/experiments/services.py`). OR-Tools 9.14.6206 is importable from `/tmp/parsec-budgeted-ortools` (`reference.ensure_ortools()`), and all 780 `tests/parsec_vl` tests pass. The blocker sections of this report are historical.

Date: 2026-12-06 · Branch `icaps_27` · Base commit `5175a42` · Status: **implemented and
smoke-verified; the minor and full campaigns have not been executed.**

Detailed documentation is in `docs/icaps2027/agentic_experiments/` (20 files). This report
summarizes them in the §180 structure.

## A. Executive implementation summary

**Implemented:** the complete practical experiment framework for the paper's agentic
evaluation.

* **Experiments:** 18 experiments E0–E13b, including E2 plan generation and validation,
  E4b, E5b, E10b and E13b.
* **Methods:** baselines B0–B7 and ablations A0–A9 (A8 recorded as NOT_APPLICABLE).
* **Data:** a dataset registry (20 benchmarks, all prepared locally) and deterministic
  outcome-blind manifests.
* **Modes:** smoke, minor and full run modes, and seven execution modes (LIVE,
  FIXED_PLAN_LIVE, TRACE_REPLAY, EXACT_REFERENCE, FIXTURE_TEST, RETAINED_EVIDENCE,
  TRACE_ANALYSIS).
* **Run infrastructure:** checkpointing, resume, configuration and rollout fingerprints,
  exact result reuse, and a JSON-schema record format.
* **Analysis and reporting:** grouped paired bootstrap statistics; automatic per-experiment
  and run-level reports; paper tables and figures; an independent audit.
* **Entry points and tests:** 30 entry-point scripts, including two master runners, 15
  configuration files, and 90 targeted tests (all passing).

**Verified:**

* The final method (Phase-4 capacity-conditioned engine) is invoked by the online scheduler
  in every B7 rollout, and it changes dispatch decisions (forced acquisitions, latest-start
  ordering, infeasibility detection).
* The physical live path works end to end on the CPU Zoom tool.
* Every non-natural experiment runs, reports and audits in smoke mode with **0 audit
  failures**.

**Blocked:**

* All natural LIVE experiments (E1, E9, E10, E10b, E13b): the model endpoint was down.
* Live execution on GPU tools: SAM3, OCR and Depth were not running.
* E9: only one backbone is available.
* E10b: search and judge authorization are required.
* CP-SAT bound refinement: `ortools` is absent.

## B. Repository starting state

* Branch `icaps_27`, commit `5175a422441076183f720c487cf855fe040ffa6e` ("everything done
  together"), with no merge in progress.
* At the start, no tracked file was modified. Untracked: `prompts/final_paper_exp_design.md`.
* At the end, **0 tracked files are modified**. All new work is untracked additions:
  * `openvlharness/parsec_vl/agentic/` (24 modules);
  * `configs/parsec_vl/experiments/`;
  * `scripts/parsec_vl/experiments/`;
  * `tests/parsec_vl/test_agentic_*.py`;
  * the documentation.
* Every run directory records the source identity: git commit and SHA-256 of every framework,
  config and script file (`source_identity.json`, `starting_state.json`).
* **Preserved:**
  * the frozen research modules `openvlharness/parsec_vl/research/` (imported, never edited;
    `git diff` empty);
  * all earlier outputs, including `outputs/parsec_vl/icaps2027-capacity/`;
  * earlier unsuccessful and superseded smoke runs (kept, documented as superseded).
* Nothing was committed, pushed, reset or deleted.

## C. OpenVLHarness compatibility

The framework is built on the existing system without modifying it:

* **Agent and capabilities:** `bootstrap.load_agent_config`, `build_agent`,
  `build_capabilities`, `memory_factory`.
* **Live calls:** the capability lifecycle (`prepare` → `run_backend` → `finish`) with
  `contracts.VirtualCall`.
* **Images:** registration with provenance.
* **Router:** the tool router with `paper_tools_no_image_search.yaml`.
* **Natural runs:** `scripts/run_studio_dataset_task.py`.
* **Orchestration and plans:** `multi_agent` orchestration and `controller.PlanExecutor`
  (`tool_scheduler` e0–e5).
* **Scoring:** the registered dataset evaluators through
  `evaluation_kit.dataset.parsec_evaluate.evaluate_runs`.

Supported tools are Visual_Grounding (SAM3), OCR, Depth_Estimation, Camera_Trajectory, Zoom_In
and Python_Coding_Agent. Reverse-image search is disabled. Benchmarks are resolved through the
repository's dataset classes and the pinned release revision
`112b13bb35ae8c792b4252395a569711573ff09c`. Details: `SYSTEM_INTEGRATION.md`.

## D. Practical scheduling integration

* **Conditional plans.** `policies.Policy` receives only observable state (`View`). For B7 it
  calls `Phase4Adapter.analyze` at every decision epoch. The adapter builds the residual
  capacity model and runs the frozen `research.capacity_conditioned.Engine` (level E). It
  returns forced acquisitions (dispatched early), necessary latest-start windows (priority)
  and infeasibility proofs (stop speculative spending).
* **Safety and fallback.** The executor re-checks causality, guards, artifact readiness,
  capacities and the hard budget before every dispatch. If the adapter fails, B7 falls back
  to B6 behaviour and records it.
* **Same policy, both executors.** Replay and physical execution call the same policy. In
  FIXED_PLAN_LIVE, each dispatch is a real `VirtualCall`, bindings resolve to actual tool
  outputs, and durations and probe outcomes are measured.
* **Logging.** Interventions are logged per record (`scheduling.*`), and a no-future-leakage
  test guards the information boundary.
* **Natural runs.** B7 = `e5` plus `Phase4PlanExecutor`. It is injected at runtime for B7
  runs only and applies the deductions to the agent's own declared plan at speculation
  selection.
* **Smoke evidence.** In E2 replay, forced acquisitions were dispatched in 2/2 B7 rollouts.
  In E8, B7 was activated in 7 of 8 records.

## E. Experiment inventory

| Id | Title | Priority | Placement | Script |
|---|---|---|---|---|
| E0 | System readiness and tool profiling | P0 | both | `exp00_system_profile.py` |
| E1 | Natural end-to-end benchmark evaluation | P0 | main | `exp01_natural_vqa.py` |
| E2 | Conditional action scheduling (+ plan generation / validation) | P0 | main | `exp02_conditional_execution.py`, `exp02_generate_plans.py`, `exp02_validate_plans.py` |
| E3 | Methodological ablation | P0/P1 | both | `exp03_ablation.py` |
| E4 | Budget trade-off | P0 | main | `exp04_budget_tradeoff.py` |
| E4b | Deadline sensitivity | P1 | supp. | `exp04b_deadline_sensitivity.py` |
| E5 | Retained mathematical evidence | P0 | both | `exp05_theory_validation.py` |
| E5b | Agent-grounded exact references | P0 | both | `exp05b_agent_grounded_reference.py` |
| E6 | Behaviour and applicability | P0 | both | `exp06_behavior_analysis.py` |
| E7 | Agent scaling | P1 | supp. | `exp07_agent_scaling.py` |
| E8 | Resource contention | P0/P1 | both | `exp08_resource_contention.py` |
| E9 | Backbone generalization | P1 | supp. | `exp09_backbone_generalization.py` |
| E10 | Broader benchmarks | P1 | supp. | `exp10_extended_benchmarks.py` |
| E10b | Search benchmarks (optional) | P2 | supp. | `exp10b_search_benchmarks.py` |
| E11 | Robustness | P1 | supp. | `exp11_robustness.py` |
| E12 | External comparators (adapted) | P2 | supp. | `exp12_external_comparators.py` |
| E13 | Repeated seeds | P1 | supp. | `exp13_multiseed.py` |
| E13b | Full-dataset expansion (optional) | P2 | supp. | `exp13b_full_dataset.py` |

Details: `MAIN_PAPER_EXPERIMENTS.md`, `SUPPLEMENTARY_EXPERIMENTS.md`.

## F. Baselines

| Id | Definition | Implementation |
|---|---|---|
| B0 | backbone only (capabilities removed) | `natural.py` |
| B1 | original single-agent OpenVLHarness | `natural.py` → `build_agent(...).generate` |
| B2 | sequential multi-agent | `PolicyConfig(serial=True)`; natural `e0` |
| B3 | parallel dispatch of ready actions | FIFO; natural `e1` |
| B4 | critical-path scheduling | `priority=critical_path`; natural `e2` |
| B5 | eager speculation | `speculation=eager`; natural `e4` |
| B6 | budget-aware greedy speculation | `speculation=greedy`, critical path; natural `e5` |
| B7 | PARSEC-VL | greedy + latest-start + information priority + Phase-4 deductions (level E) + forced acquisitions + infeasibility detection + budget reservation; natural `e5` + `Phase4PlanExecutor` |

Details: `SCHEDULER_METHODS.md`.

## G. Ablations

* **Principal:** A1 serial, A2 no speculation, A3 no forced acquisitions, A4 engine level B,
  A5 cost weight 0.
* **Supplementary:** A6 no critical-path tie-break, A7 engine level D, A9 no budget
  reservation.
* **A8:** NOT_APPLICABLE (X10 grouping is offline only).
* **A0:** identical to B7 and reused by fingerprint.

Each ablation changes a configuration field that execution reads.

**Verified activation:**

* Unit tests: A1, A2 and A5 change decisions; A4 identifies the forced acquisition one epoch
  later on the witness plan; A9 removes reservation blocking.
* On the 2 smoke plans, only A1 changes traces. The audit reports this as a "no effect on
  this population" warning.

Details: `ABLATION_DEFINITIONS.md`.

## H. Dataset support

* **Main (6/6 ready):** CountQA, FREAK-MCQ, V* Bench, RealWorldQA, SparBench-Tiny, MMSI-Bench.
* **Supplementary (9/9 present):** FSC-147, FSCD-LVIS, ERQA, MindCube-Tiny, EmbSpatial,
  HallusionBench (grouped by figure set), FREAK-VQA (judge required), PixMoCount, ODinW-13.
* **Search (5/5 present; external search and judge authorization required):** FVQA,
  RealX-Bench, MMSearch, MMSearch-Plus, BrowseComp-VL.
* No dataset is missing and no download was made. Details: `DATASET_REGISTRY.md`.

## I. Execution modes

* **Run modes:**
  * `smoke`: 1–2 examples, executes;
  * `minor`: about 12 identities, a pilot;
  * `full`: E1 50 per dataset; E2 48 plans; most replay experiments 24 investigations.
* **Execution modes:**
  * LIVE: natural runs (blocked; fixture verified);
  * FIXED_PLAN_LIVE: physical tools (verified on Zoom);
  * TRACE_REPLAY: seeded replay (verified);
  * EXACT_REFERENCE: E5b (verified);
  * FIXTURE_TEST: plumbing only, never scored (verified);
  * RETAINED_EVIDENCE: E5;
  * TRACE_ANALYSIS: E6.
* The mode is recorded per record, and the audit rejects mislabelled replay.

## J. Reporting infrastructure

**Per experiment:**

* `raw_results.jsonl` (fsync, torn-line tolerant), `execution_traces/`;
* `results.csv`, `predictions.jsonl`, `failures.jsonl`;
* `metrics_by_method.csv` and `metrics_by_dataset.csv`;
* `paired_comparisons.csv`, `confidence_intervals.json`, `summary.json`;
* tables in csv, json, md and tex; figures in pdf and png;
* `REPORT.md`, `VERIFICATION.md`, `PAPER_FINDINGS.md` (including negative findings,
  permitted claims and unsupported interpretations), `audit.json`.

**Per run:**

* `MAIN_PAPER_RESULTS.md` (RQ1–RQ5), `SUPPLEMENTARY_RESULTS.md`, `PAPER_RESULTS_INDEX.md`;
* `VERIFICATION.md`, `REPRODUCIBILITY.md`, `audits/run_audit.json`, main tables.

**Statistics:** paired by example, factors and seed; grouped bootstrap (2,000 resamples,
seed 20261206, 95%). Smoke and minor reports are labelled PILOT. Details:
`REPORTING_PROTOCOL.md`, `STATISTICAL_PROTOCOL.md`.

## K. Smoke testing

Services used: router :18103 and the in-router Zoom_In_Tool (CPU). The model, GPU tools,
search and judge were not available or not authorized, and none were used.

**Final official runs:**

* `smoke-main-20261206-r3` (main + supplementary): 2,141 records (29 reused); run audit
  **410 pass / 0 fail / 2 warn**.
* `smoke-e02-live-20261206-r3` (FIXED_PLAN_LIVE):
  * Zoom diagnostic: B3 and B7 COMPLETED on the physical tool (evidence 0.646 s and 0.648 s,
    measured service times 0.14–0.47 s);
  * 10 GPU-dependent plans: MISSING_DEPENDENCY;
  * audit 19/0/0;
  * overwrite refused; `--resume` skipped 2 and retried 10.

**Other checks:**

* Per-script checks: fixture natural run, plan generation and validation, frozen-plan E2,
  post-processing, the `--variants`, `--workers`, `--seeds`, `--models`, `--input-run` and
  `--plan-only` options, and master resume.
* Tests: 90 agentic tests passed. The full `tests/parsec_vl` regression gave 746 passed,
  9 skipped and 8 failed; all 8 are `No module named 'ortools'` in frozen research tests
  (pre-existing).

Limitations: no natural live run, and no live GPU tools. Details: `SMOKE_TEST_REPORT.md`.

## L. Scientific verification

`audit.py` independently recomputes, per rollout and from the stored traces:

* **Budget:** charge per attempt, failed attempts charged, cap.
* **Occupancy:** pool, global and per-worker capacity.
* **Causality:** dependencies before start; guards observed before every non-speculative
  launch.
* **Timing:** start ≤ finish; adoption after observation; in replay, evidence ≤ completion
  ≤ drain.
* **Labels:** live and replay labels; reuse origin.
* **Coverage:** manifest coverage.
* **Method checks:** B7 adapter invocation; ablation trace differences; E5b LB ≤ OPT ≤
  policy.
* **Scoring:** natural re-scoring; fixture never scored.
* **Consistency:** table and summary consistency; pilot labelling; source identity.

A test confirms that a tampered budget fails the audit.

**Methodological safeguards:**

* frozen outcome-blind sampling with a declared prospective selection rule;
* budgets and deadlines derived from development estimates;
* identical `View` for all policies;
* human-diagnostic plans excluded from comparisons.

**Defects found and fixed during final verification:**

* the selection rule duplicated investigations beyond 12 (full mode);
* the plan loader read `validation.json` as a plan;
* the live timing audit raised a false failure;
* the diagnostic was labelled with the wrong population kind.

Each fix has a regression test where applicable.

## M. Computational planning

These are the planner's actual job counts from the real manifests, before cross-experiment
reuse, which is resolved at execution.

| Campaign | Rollout configurations |
|---|---|
| Main-paper minor | 397 conditional / reference / profile + 48 natural (E1) |
| Main-paper full | 952 + 1,200 natural; principal E1+E2+E3+E4 = 1,200 + 240 + 144 + 288 = **1,872** (§172) |
| Supplementary minor (with optional) | 1,144 executable now + 192 natural (E9/E10/E10b) + gated E13b 1,773 |
| Supplementary full (with optional) | 2,302 executable now + 1,386 natural (E9 540, E10 546, E10b 300) + gated E13b 1,773 |

**Resource needs:**

* **Replay experiments:** CPU only.
* **Natural runs:** the Qwen3-VL-8B endpoint plus the tool services on one GPU each (SAM3,
  OCR, Depth). They run sequentially by default (`--max-workers` raises concurrency).
* **Runtime:** cannot be grounded yet. No GPU tool or model profile exists, because E0 is
  blocked for those tools, so the planner reports "Runtime estimate: not stated". Run E0 first.
* **Model calls** for natural runs are not estimable before profiling.

## N. Main-paper master runner

```bash
python scripts/parsec_vl/experiments/run_all_main_paper.py --mode smoke --run-id smoke-main-<date>
python scripts/parsec_vl/experiments/run_all_main_paper.py --mode minor --run-id main-minor-<date>            # plan only
python scripts/parsec_vl/experiments/run_all_main_paper.py --mode minor --run-id main-minor-<date> --execute
python scripts/parsec_vl/experiments/run_all_main_paper.py --mode full  --run-id main-full-<date>  --execute
python scripts/parsec_vl/experiments/run_all_main_paper.py --mode full  --run-id main-full-<date>  --execute --resume
```

Outputs go to `outputs/parsec_vl/icaps2027-agentic-experiments/<run-id>/`:

* `main/E0x_*/` per experiment;
* `MAIN_PAPER_RESULTS.md`, `PAPER_RESULTS_INDEX.md`, `VERIFICATION.md`, `REPRODUCIBILITY.md`;
* `tables/`, `audits/run_audit.json`, `execution_plan.json`.

## O. Supplementary master runner

```bash
python scripts/parsec_vl/experiments/run_all_supplementary.py --mode smoke --main-run smoke-main-<date> --include-optional
python scripts/parsec_vl/experiments/run_all_supplementary.py --mode minor --main-run main-minor-<date> --execute
python scripts/parsec_vl/experiments/run_all_supplementary.py --mode full  --main-run main-full-<date>  --execute
python scripts/parsec_vl/experiments/run_all_supplementary.py --mode full  --main-run main-full-<date>  --execute --resume
```

Outputs go to `<main-run>/supplementary/E*/` and `<main-run>/SUPPLEMENTARY_RESULTS.md`.
Identical rollouts from the main run are reused (`reused_from`). Add `--include-optional`
for E10b, E12 and E13b. E10b additionally needs `--allow-external-search` and the
authorization file.

## P. Researcher handoff

Recommended order:

1. Start the model and tool services.
2. `preflight.py --strict`.
3. E0 full (profiling grounds the estimates and the runtime).
4. Generate and validate the E2 plans, then freeze them.
5. Main-paper minor with `--execute`; check the audit shows 0 failures.
6. Main-paper full with `--execute`.
7. Supplementary full with `--main-run`.
8. Optional: E10b, E12, E13b after authorization.
9. `audit_results.py --strict`.
10. Take the exhibits from `PAPER_RESULTS_INDEX.md`.

The full quick start, command catalog and reviewer matrix are in
`FINAL_RESEARCHER_HANDOFF.md` and `EXPERIMENT_COMMANDS.md`.

## Q. Remaining issues

| Issue | Affects | Resolution |
|---|---|---|
| Model endpoint (:8222) not running | E1, E6 natural strata, E9, E10, E10b, E13b | start the served Qwen3-VL-8B endpoint |
| SAM3 / OCR / Depth services not running | E0 (GPU tools), FIXED_PLAN_LIVE in E2/E3/E8 | start the services on GPUs not used by others |
| Only one backbone | E9 | serve a second backbone (requires download/serving authorization) |
| Search and LLM judge not authorized | E10b; FREAK-VQA and search-benchmark scoring | authorization file + judge config (paid/external) |
| `ortools` absent | CP-SAT refinement of lower bounds (E5b); 8 frozen research tests | install only if authorized; bounds remain valid without it |
| OctoTools / VisualSketchpad not installed | E12 | install the frameworks, or keep them as UNSUPPORTED_MODEL with adapted strategies |
| Runtime unknown | campaign planning | run E0 profiling first |
| C2 contention live | E8 extended | verify physical double capacity before a live C2 run |

## §181 Implementation-status table

| Experiment | Priority | Individual script | Minor mode | Full mode | Smoke status | Live verified | Report generated | Blocker |
|---|---|---|---|---|---|---|---|---|
| E0 system profiling | P0 | `exp00_system_profile.py` | planned (15) | planned (140) | 1 completed, 4 blocked | **yes, Zoom only** | yes | SAM3/OCR/Depth services not running |
| E1 natural VQA | P0 | `exp01_natural_vqa.py` | planned (48) | planned (1,200) | blocked; fixture plumbing ✔ | no | yes (blocked report) | model endpoint :8222 down |
| E2 plan generation | P0 | `exp02_generate_plans.py` | ✔ runs | ✔ runs | 2 plans written | n/a | index.json | — |
| E2 plan validation | P0 | `exp02_validate_plans.py` | ✔ runs | ✔ runs | 2/2 valid, exact OPTIMAL | n/a | validation.json | — |
| E2 conditional execution | P0 | `exp02_conditional_execution.py` | planned (60) | planned (240) | 10/10 replay | **live path yes** (Zoom diagnostic); GPU plans blocked | yes | GPU tool services for FIXED_PLAN_LIVE |
| E3 ablation | P0 / P1 | `exp03_ablation.py` | planned (72 / 120) | planned (144 / 240) | 12 + 18 completed, 2 N/A | no (replay) | yes | — |
| E4 budget trade-off | P0 | `exp04_budget_tradeoff.py` | planned (144) | planned (288) | 24/24 | no (replay) | yes | — |
| E4b deadline sensitivity | P1 | `exp04b_deadline_sensitivity.py` | planned (144) | planned (288) | 24/24 | no (replay) | yes | — |
| E5 theory validation | P0 | `exp05_theory_validation.py` | planned (9) | planned (9) | 9/9 retained | n/a | yes | — |
| E5b agent-grounded reference | P0 | `exp05b_agent_grounded_reference.py` | planned (12) | planned (48) | 2/2 exact | n/a | yes | ortools absent (CP refinement of bounds skipped) |
| E6 behaviour analysis | P0 | `exp06_behavior_analysis.py` | planned (1) | planned (1) | 1/1 | n/a | yes | natural traces need E1 |
| E7 agent scaling | P1 | `exp07_agent_scaling.py` | planned (72) | planned (144) | 12/12 | no (replay) | yes | — |
| E8 resource contention | P0 / P1 | `exp08_resource_contention.py` | planned (96 / 240) | planned (192 / 480) | 16 + 40 | no (replay) | yes | GPU services for live; C2 needs physical double capacity |
| E9 backbone generalization | P1 | `exp09_backbone_generalization.py` | planned (108) | planned (540) | blocked | no | yes (blocked report) | model down; only one backbone configured/served |
| E10 extended benchmarks | P1 | `exp10_extended_benchmarks.py` | planned (54) | planned (546) | blocked | no | yes (blocked report) | model endpoint |
| E10b search benchmarks | P2 | `exp10b_search_benchmarks.py` | planned (30) | planned (300) | blocked; plan-only ✔ | no | yes (blocked report) | model + search authorization + judge authorization |
| E11 robustness | P1 | `exp11_robustness.py` | planned (468) | planned (936) | 54 completed, 24 expected non-completions | no (replay) | yes | — |
| E12 external comparators | P2 | `exp12_external_comparators.py` | planned (60) | planned (120) | 6 adapted, 4 UNSUPPORTED_MODEL | no (replay) | yes | OctoTools / VisualSketchpad not installed |
| E13 multiseed | P1 | `exp13_multiseed.py` | planned (72) | planned (144) | 8/8 | no (replay) | yes | — |
| E13b full-dataset expansion | P2 | `exp13b_full_dataset.py` | gated | gated (1,773) | gated; plan-only ✔ | no | yes (blocked report) | model; explicit `--execute` |

## §182 Scientific-readiness table

| Intended claim | Required experiment | Evidence currently available |
|---|---|---|
| Improves natural agent efficiency without hurting accuracy | E1 (+E6, E9, E10) | **None**: model endpoint down; fixture plumbing only |
| Improves conditional scheduling over ordinary parallelism and speculation | E2 | Smoke replay only (2 plans); live path verified on Zoom only |
| Information-aware, capacity-conditioned reasoning contributes | E3 (A3, A4), E8 | Implementation and unit-test verified (A4 decides one epoch later on the witness); smoke plans show no A3/A4 trace change |
| Better budget–latency trade-off | E4, E4b | Smoke replay only |
| Near-optimal on agent-grounded plans | E5b | Smoke: B7 at the exact optimum on 2/2 plans (pilot) |
| Theory established | E5 | Retained, checksummed evidence (frozen study), re-verified |
| Exploits resource-delayed information | E8 | Smoke replay: on 2 shared-blocking plans B7 is 0.45 s and 0.40 s earlier than B3 (pilot, illustrative) |
| Robust to wrong estimates and failures | E11 | Smoke replay only |
| Scales with workers | E7 | Smoke replay only |
| Not backbone-specific | E9 | **Blocked**: one backbone, model down |
| Generalizes across tasks | E10, E13b | **Blocked**: model down |
| Repeatable | E13 | Smoke replay only |

No unexecuted minor or full experiment is presented as a finding.
