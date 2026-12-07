# Experiment command catalog

> **Update 2026-12-06 (live-readiness pass).** The environment blockers described below were resolved; see `docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md` for the current state. Qwen3-VL-8B (:8222, GPU 2, 131072 context), SAM3 (:8086), OCR (:8085) and Depth/Camera (:8087), all on GPU 3, are running and functionally verified (`scripts/parsec_vl/experiments/services.py`). OR-Tools 9.14.6206 is importable from `/tmp/parsec-budgeted-ortools` (`reference.ensure_ortools()`), and all 780 `tests/parsec_vl` tests pass. The tested 20-item command catalog for practical campaigns (services, frozen E0 profile, live counterparts, campaign profiles) is §15 of the readiness report and supersedes conflicting lines below.

All commands run from the repository root with the project environment active:

```bash
cd /home/ai5377/BITE-harness
source .venv/bin/activate
P=scripts/parsec_vl/experiments
```

The default output root is `outputs/parsec_vl/icaps2027-agentic-experiments/`. Pass a
different one with `--output-dir`.

**Execution semantics (as implemented):**

* **Individual experiment scripts** (`expNN_*.py`) execute in any mode unless you pass
  `--plan-only`. Preview first with `--plan-only`.
* **Master runners** (`run_all_main_paper.py`, `run_all_supplementary.py`) execute in
  `smoke`. In `minor` and `full` they **only print and save the plan** unless you pass
  `--execute`.
* `--run-id` names the run directory. An existing run with results is **refused**
  unless you pass `--resume` (same configuration fingerprint required) or `--main-run`.
* `--resume` skips completed rollouts and retries blocked ones (`MISSING_DEPENDENCY`,
  `AUTHORIZATION_REQUIRED`, …).

Commands marked ✔ were executed during implementation (smoke or plan-only). The others use
the same scripts and flags with a different `--mode` or `--run-id`.

## 1. Preparation

| Purpose | Command |
|---|---|
| Environment, hardware, model and tool inspection (read-only) ✔ | `python $P/preflight.py --mode full` (writes `_preflight/preflight.json`; `--strict` exits 1 when a P0 dependency is missing) |
| GPU occupancy (read-only) ✔ | `nvidia-smi --query-gpu=index,memory.used --format=csv,noheader` |
| Dataset preparation / registry ✔ | `python $P/prepare_datasets.py` (no downloads; `--no-counts` for a fast pass) |
| Sample manifests ✔ | `python $P/prepare_manifests.py --mode smoke` · `--mode minor` · `--mode full` |
| Main-paper plan preview ✔ | `python $P/run_all_main_paper.py --mode full --run-id preview-main-full` (no `--execute` → plan only) |
| Supplementary plan preview ✔ | `python $P/run_all_supplementary.py --mode full --run-id preview-supp-full --include-optional` |
| Single-experiment plan preview ✔ | `python $P/exp13b_full_dataset.py --mode smoke --dataset vstar --plan-only` |

## 2. Main-paper experiments

| Experiment | Minor | Full |
|---|---|---|
| E0 system profiling | `python $P/exp00_system_profile.py --mode minor --run-id e00-minor` | `python $P/exp00_system_profile.py --mode full --run-id e00-full` |
| E1 natural VQA | `python $P/exp01_natural_vqa.py --mode minor --run-id e01-minor` | `python $P/exp01_natural_vqa.py --mode full --run-id e01-full` |
| E1 fixture plumbing check ✔ | `python $P/exp01_natural_vqa.py --mode smoke --execution-mode FIXTURE_TEST --datasets VStarBench,CountQA --methods B3,B7 --run-id e01-fixture` (never scored) | — |
| E2 plan generation ✔ | `python $P/exp02_generate_plans.py --mode minor --plans-dir outputs/parsec_vl/icaps2027-agentic-experiments/_plans/minor` | `python $P/exp02_generate_plans.py --mode full --plans-dir outputs/parsec_vl/icaps2027-agentic-experiments/_plans/full` |
| E2 plan validation ✔ | `python $P/exp02_validate_plans.py --plans-dir outputs/parsec_vl/icaps2027-agentic-experiments/_plans/minor` | `python $P/exp02_validate_plans.py --plans-dir outputs/parsec_vl/icaps2027-agentic-experiments/_plans/full` |
| E2 conditional execution (replay) ✔ | `python $P/exp02_conditional_execution.py --mode minor --run-id e02-minor --plans outputs/parsec_vl/icaps2027-agentic-experiments/_plans/minor` | `python $P/exp02_conditional_execution.py --mode full --run-id e02-full --plans outputs/parsec_vl/icaps2027-agentic-experiments/_plans/full` |
| E2 on physical tools ✔ (smoke) | `python $P/exp02_conditional_execution.py --mode minor --execution-mode FIXED_PLAN_LIVE --run-id e02-live-minor` | `python $P/exp02_conditional_execution.py --mode full --execution-mode FIXED_PLAN_LIVE --run-id e02-live-full` |
| E3 all principal ablations | `python $P/exp03_ablation.py --mode minor --run-id e03-minor` | `python $P/exp03_ablation.py --mode full --run-id e03-full` |
| E3 one ablation (e.g. A4) ✔ | `python $P/exp03_ablation.py --mode minor --variants A4 --run-id e03-a4-minor` | `python $P/exp03_ablation.py --mode full --variants A4 --run-id e03-a4-full` |
| E3 each ablation | `--variants A0`, `A1`, `A2`, `A3`, `A4`, `A5` (principal); `A6`, `A7`, `A9` (supplementary; A8 is recorded NOT_APPLICABLE) | same with `--mode full` |
| E4 budget trade-off | `python $P/exp04_budget_tradeoff.py --mode minor --run-id e04-minor` | `python $P/exp04_budget_tradeoff.py --mode full --run-id e04-full` |
| E4b deadline sensitivity | `python $P/exp04b_deadline_sensitivity.py --mode minor --run-id e04b-minor` | `python $P/exp04b_deadline_sensitivity.py --mode full --run-id e04b-full` |
| E5 theoretical validation | `python $P/exp05_theory_validation.py --mode minor --run-id e05-minor` | `python $P/exp05_theory_validation.py --mode full --run-id e05-full` |
| E5b agent-grounded reference | `python $P/exp05b_agent_grounded_reference.py --mode minor --run-id e05b-minor` | `python $P/exp05b_agent_grounded_reference.py --mode full --run-id e05b-full` |
| E6 behaviour analysis ✔ | `python $P/exp06_behavior_analysis.py --mode minor --run-id e06-minor --input-run outputs/parsec_vl/icaps2027-agentic-experiments/e02-minor` | `python $P/exp06_behavior_analysis.py --mode full --run-id e06-full --input-run outputs/parsec_vl/icaps2027-agentic-experiments/<main-full-run>` |
| E8 resource contention | `python $P/exp08_resource_contention.py --mode minor --run-id e08-minor` | `python $P/exp08_resource_contention.py --mode full --run-id e08-full` |

## 3. Supplementary experiments

| Experiment | Minor | Full |
|---|---|---|
| E7 agent scaling ✔ (smoke) | `python $P/exp07_agent_scaling.py --mode minor --workers 1,2,4 --run-id e07-minor` | `python $P/exp07_agent_scaling.py --mode full --workers 1,2,4 --run-id e07-full` |
| Extended E8 contention | `python $P/run_all_supplementary.py --mode minor --experiments E08 --run-id e08x-minor --execute` | `python $P/run_all_supplementary.py --mode full --experiments E08 --run-id e08x-full --execute` |
| E9 backbone generalization ✔ (smoke; blocked) | `python $P/exp09_backbone_generalization.py --mode minor --models qwen3-vl-8b-instruct,<second-backbone> --run-id e09-minor` | `python $P/exp09_backbone_generalization.py --mode full --models qwen3-vl-8b-instruct,<second-backbone> --run-id e09-full` |
| E10 additional benchmarks | `python $P/exp10_extended_benchmarks.py --mode minor --run-id e10-minor` | `python $P/exp10_extended_benchmarks.py --mode full --run-id e10-full` |
| E10b authorized search ✔ (plan-only) | `python $P/exp10b_search_benchmarks.py --mode minor --include-optional --allow-external-search --run-id e10b-minor` | `python $P/exp10b_search_benchmarks.py --mode full --include-optional --allow-external-search --run-id e10b-full` |
| E11 robustness | `python $P/exp11_robustness.py --mode minor --run-id e11-minor` | `python $P/exp11_robustness.py --mode full --run-id e11-full` |
| E12 external comparators | `python $P/exp12_external_comparators.py --mode minor --include-optional --run-id e12-minor` | `python $P/exp12_external_comparators.py --mode full --include-optional --run-id e12-full` |
| E13 repeated seeds ✔ (smoke) | `python $P/exp13_multiseed.py --mode minor --seeds 42,43,44 --run-id e13-minor` | `python $P/exp13_multiseed.py --mode full --seeds 42,43,44 --run-id e13-full` |
| E13b full-dataset expansion ✔ (plan-only) | `python $P/exp13b_full_dataset.py --mode minor --dataset vstar --plan-only` (size does not depend on mode) | `python $P/exp13b_full_dataset.py --mode full --dataset vstar --execute --run-id e13b-vstar` |

E10b runs only when
`outputs/parsec_vl/icaps2027-agentic-experiments/_authorizations/search.json` contains
`{"authorized": true, ...}`, recorded by the researcher together with the call cap. Without
it, every job is `AUTHORIZATION_REQUIRED`. Reverse-image search is never enabled.

## 4. Reporting (on an existing run; nothing is re-executed)

| Purpose | Command |
|---|---|
| Aggregate results ✔ | `python $P/aggregate_results.py --run-dir outputs/parsec_vl/icaps2027-agentic-experiments/<run-id>` |
| Generate tables ✔ | `python $P/generate_tables.py --run-dir <run>` |
| Generate figures ✔ | `python $P/generate_figures.py --run-dir <run>` |
| Generate reports ✔ | `python $P/generate_reports.py --run-dir <run>` |
| Audit results ✔ | `python $P/audit_results.py --run-dir <run> --strict` |

Without `--run-dir`, these scripts use the most recent run. Pass
`--experiments E02,E03` to restrict them.

## 5. Master execution

| Purpose | Command |
|---|---|
| Main-paper smoke ✔ | `python $P/run_all_main_paper.py --mode smoke --run-id smoke-main-<date>` |
| Main-paper minor | `python $P/run_all_main_paper.py --mode minor --run-id main-minor-<date> --execute` |
| Main-paper full | `python $P/run_all_main_paper.py --mode full --run-id main-full-<date> --execute` |
| Supplementary smoke ✔ | `python $P/run_all_supplementary.py --mode smoke --main-run smoke-main-<date> --include-optional` |
| Supplementary minor | `python $P/run_all_supplementary.py --mode minor --main-run main-minor-<date> --execute` |
| Supplementary full | `python $P/run_all_supplementary.py --mode full --main-run main-full-<date> --execute` (add `--include-optional` for E10b/E12/E13b dispositions) |
| Resume main paper | `python $P/run_all_main_paper.py --mode full --run-id main-full-<date> --execute --resume` |
| Resume supplementary | `python $P/run_all_supplementary.py --mode full --main-run main-full-<date> --execute --resume` |
| Selected experiments only | `--experiments E02,E03` or `--skip-experiments E01` |
| Priority filter | `--priority P0` (P0 only), `P1` (P0+P1), `all` |
| Wall-clock guard | `--max-wall-seconds 36000` (remaining jobs become NOT_EXECUTED and resume later) |
| Live concurrency | `--max-workers 2` (concurrent live executions; default sequential), `--per-task-timeout 120` |
