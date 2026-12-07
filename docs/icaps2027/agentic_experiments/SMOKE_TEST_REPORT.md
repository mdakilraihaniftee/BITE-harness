# Smoke-test report

> **Update 2026-12-06 (live-readiness pass).** The environment blockers described below were resolved; see `docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md` for the current state. Qwen3-VL-8B (:8222, GPU 2, 131072 context), SAM3 (:8086), OCR (:8085) and Depth/Camera (:8087), all on GPU 3, are running and functionally verified (`scripts/parsec_vl/experiments/services.py`). OR-Tools 9.14.6206 is importable from `/tmp/parsec-budgeted-ortools` (`reference.ensure_ortools()`), and all 780 `tests/parsec_vl` tests pass. This file is the historical smoke report of the implementation pass (run `smoke-main-20261206-r3`, preserved unchanged). The live smoke results are in `live-smoke-20261206-r3`/`-r4`, `hook-verify-20261206-r1` and `replay-ablation-dev-20261206-r3`.

Date: 2026-12-06. Branch `icaps_27`, commit `5175a42`; all framework files are untracked
additions. Every result here is **PILOT** evidence that verifies functionality. None of it is
a paper finding.

## 1. Services actually available (read-only probes)

| Component | State |
|---|---|
| Tool router :18103 (`paper_tools_no_image_search.yaml`) | reachable |
| Zoom_In_Tool (CPU, in-router) | **reachable**: the only physical tool used |
| SAM3 :8086, OCR :8085, Depth/Camera :8087 | not reachable (not started; the framework never starts services) |
| Qwen3-VL-8B endpoint :8222 | **not reachable**: natural runs blocked |
| GPUs 0–3 | 0 MiB in use; none allocated by the framework |
| External search / LLM judge | not authorized; not called |
| `ortools` | not installed; CP-SAT bound refinement skipped and noted |

## 2. Verification sequence (§174)

| # | Step | Evidence | Result |
|---|---|---|---|
| 1 | Repository imports | all 30 scripts `--help` rc = 0; test collection | ✔ |
| 2 | Configuration loading | `resolved_config.yaml` in each run; `test_agentic_infrastructure` | ✔ |
| 3 | Dataset registry | `prepare_datasets.py`: 20/20 PREPARED, revisions recorded | ✔ |
| 4 | Real benchmark examples | VStarBench and CountQA examples materialized (`public_example`), CountQA/FSC147/VStarBench/FREAK plans | ✔ |
| 5 | Scoring | rule scorers tested on count/MCQ/yes-no/mixed rows; judge-required → JUDGE_REQUIRED | ✔ |
| 6 | Baseline registration | B0–B7 natural mapping, B2–B7 policies; tests | ✔ |
| 7 | Practical scheduling adapter | B7 adapter calls in every B7 rollout (audit); E2 smoke: forced acquisitions dispatched in 2/2 B7 rollouts | ✔ |
| 8 | One natural execution | **fixture only**: `exp01 --execution-mode FIXTURE_TEST` B3/B7 completed, never scored; LIVE blocked (model down) | partial |
| 9 | One conditional execution | E2 TRACE_REPLAY 10/10; FIXED_PLAN_LIVE Zoom diagnostic B3 and B7 completed on the physical tool | ✔ |
| 10 | Representative ablation | E3 A0–A5 (and A6–A9): A1 changes traces; A4 decision-timing unit test; A8 NOT_APPLICABLE | ✔ |
| 11 | Budget configurations | E4 TIGHT/MODERATE/LOOSE; E11 R4/R4b/R8; tampered-budget audit test | ✔ |
| 12 | Resource constraints | occupancy audit; E7 workers {1, 2, 4}; E8 C1–C4 | ✔ |
| 13 | Recorded traces | `execution_traces/*.json` per rollout; audit recomputation | ✔ |
| 14 | Result persistence | `raw_results.jsonl` with fsync, torn-line test | ✔ |
| 15 | Resume | refusal without `--resume`; resume skipped 2, retried 10 | ✔ |
| 16 | Statistics | grouped paired bootstrap; reproducibility test | ✔ |
| 17 | Automatic reports | REPORT / VERIFICATION / PAPER_FINDINGS per experiment; MAIN / SUPPLEMENTARY / INDEX per run | ✔ |

## 3. Official smoke runs (final code)

### `smoke-main-20261206-r3`

Commands:

```
python scripts/parsec_vl/experiments/run_all_main_paper.py --mode smoke --run-id smoke-main-20261206-r3
python scripts/parsec_vl/experiments/run_all_supplementary.py --mode smoke --main-run smoke-main-20261206-r3 --include-optional
```

* 2,141 records, of which 29 were reused; 1,773 of them are the gated E13b dispositions.
* **Run audit: 410 pass, 0 fail, 2 warnings.** Both warnings are "ablation produced no trace
  change vs A0" (A2–A5, A6, A7 and A9 on the two smoke plans).

| Experiment | Records | Outcome |
|---|---:|---|
| E0 | 5 | Zoom profile COMPLETED (0.334 s service time, cold); 4 GPU tools MISSING_DEPENDENCY |
| E1 | 4 | MISSING_DEPENDENCY (model endpoint) |
| E2 | 10 | 10 COMPLETED (TRACE_REPLAY); B7 activated in 2/2 (forced acquisitions dispatched) |
| E3 | 12 + 20 | all COMPLETED (A8: 2 NOT_APPLICABLE) |
| E4 / E4b | 24 / 24 | all COMPLETED (2 + 2 reused) |
| E5 | 9 (+9 reused) | retained evidence checksummed |
| E5b | 2 | exact optimum + certified bounds; B7 at the optimum on 2/2; 0 checks failed |
| E6 | 1 + 1 | trace analysis completed |
| E7 | 12 | COMPLETED, workers {1, 2, 4} (4 reused) |
| E8 | 16 + 40 | COMPLETED; B7 activated in 7 of 8 main-paper records (3 forced, 6 infeasibility detections) |
| E9 / E10 / E10b | 54 / 9 / 15 | MISSING_DEPENDENCY |
| E11 | 78 | 54 COMPLETED, 12 BUDGET_EXHAUSTED (R4 / R8 under the contract), 6 PARTIAL, 6 NOT_APPLICABLE (R7) |
| E12 | 10 | 6 adapted comparators (reused), 4 UNSUPPORTED_MODEL (OctoTools, VisualSketchpad) |
| E13 | 8 | COMPLETED |
| E13b | 1,773 | gated; MISSING_DEPENDENCY |

Mechanism evidence (E8, C4_shared, two shared-blocking plans, TRACE_REPLAY):

* **Plan 1:** B7 force-dispatches the slow observation at t = 0. Its evidence is ready at
  2.077 s, versus 2.530 s for B3; B6 and A4 also reach 2.077 s. B7 spends 4 credits instead
  of 3 here, because the forced acquisition was not needed in the realized world. This is
  reported as a cost, not hidden.
* **Plan 2:** B7 and A4 both reach 1.921 s, versus 2.325 s for B3 and 2.233 s for B6, at
  equal credits.

The timeline figure is `main/E08_resource_contention/figures/E08_timeline.png`. Two plans
are illustrative only.

### `smoke-e02-live-20261206-r3` (FIXED_PLAN_LIVE)

Command:

```
python scripts/parsec_vl/experiments/exp02_conditional_execution.py --mode smoke --execution-mode FIXED_PLAN_LIVE --run-id smoke-e02-live-20261206-r3
```

* 10 benchmark-grounded plans: `MISSING_DEPENDENCY`. They need OCR, SAM3 or Depth, which are
  unreachable. No mock was substituted.
* Live-path diagnostic: a researcher-authored 3-action Zoom plan on a development VStarBench
  image, where z3 binds `$z1.image`. It is `human_diagnostic` and excluded from comparisons.
  * B3: COMPLETED, evidence 0.646 s, measured service times 0.458, 0.297 and 0.157 s.
  * B7: COMPLETED, evidence 0.648 s, adapter called on every epoch.
* Audit: 19 pass, 0 fail, 0 warn. Resume behaviour was verified as described in
  REPRODUCIBILITY §4.

## 4. Per-script checks (scratch runs)

| Script / option | Result |
|---|---|
| `exp01 --execution-mode FIXTURE_TEST --datasets VStarBench,CountQA --methods B3,B7` | COMPLETED, unscored; audit 19/0/0 |
| `exp02_generate_plans --plans-dir`, `exp02_validate_plans --plans-dir` | 2 plans; 2 valid; applicability FINITE_CAPACITY_NECESSARY_BOUNDS_SUPPORTED; exact reference OPTIMAL |
| `exp02 --plans <dir>` | 10/10 from frozen plans. Found and fixed a bug: `validation.json` was read as a plan. Regression test added. |
| `aggregate_results`, `generate_tables`, `generate_figures`, `generate_reports`, `audit_results --strict` | rc = 0; audit 19/0/0 |
| `exp03 --variants A4` | 2 COMPLETED |
| `exp07 --workers 1,2,4` | 12 COMPLETED over workers {1, 2, 4} |
| `exp13 --seeds 42,43` | 8 COMPLETED over seeds {42, 43} |
| `exp09 --models qwen3-vl-8b-instruct` | 18 MISSING_DEPENDENCY (model down), audit 0 fail |
| `exp06 --input-run <run>` | COMPLETED |
| `exp13b --dataset vstar --plan-only`, `exp10b --plan-only` | plan only, nothing executed |
| master `--resume`, refusal, `--main-run` reuse, standalone supplementary run | all as documented |

## 5. Tests

* **Agentic tests:** `tests/parsec_vl/test_agentic_scheduling.py`, `test_agentic_data.py`
  and `test_agentic_infrastructure.py` — **90 passed**.
* **Full `tests/parsec_vl` regression:** 746 passed, 9 skipped, 8 failed. All 8 failures
  are in the frozen `test_capacity_phase3.py` and raise
  `ModuleNotFoundError: No module named 'ortools'`. This is a pre-existing environment issue
  in untouched research code; no package was installed.

## 6. Limitations of the smoke evidence

* No natural LIVE run: the model endpoint was down.
* Live conditional execution was verified only on the CPU Zoom tool; the GPU tool paths were
  not exercised live.
* The smoke populations have 1–2 plans per experiment, so no effect size here means
  anything.
* Several ablations show no trace change on these plans. This is about the plans, not the
  mechanism: the E3 smoke plans (independent_parallel, observation_dependent) offer no
  speculation opportunity.
