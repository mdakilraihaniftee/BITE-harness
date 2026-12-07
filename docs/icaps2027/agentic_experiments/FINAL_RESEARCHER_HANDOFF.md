# Final researcher handoff

> **Update 2026-12-07 (corrections after the SMALL PILOT).** See
> `docs/ICAPS2027_AGENTIC_SMALL_RUN_CORRECTIONS.md`.
>
> - **Fixed:** factorial survivorship bias, E01P schema, reuse accounting, E05b agent-plan
>   coverage, E06 coverage and ordering, causal starvation accounting, strict-audit disposition.
> - **Corrected small-run analysis:** `main-small-20261207-010840-reanalysis-v2`, strict audit
>   283 pass / 0 fail.
> - **New option:** essential supplementary (`--essential`).
> - **Updated run times:** main FULL 8–12 h.

> **Update 2026-12-07 (experimental refinement after independent review).** This update
> supersedes the quick start and execution order below. The older sections are kept for the
> record.
>
> **Start here:**
>
> - `docs/ICAPS2027_AGENTIC_EXPERIMENT_REFINEMENT_REPORT.md`: what changed and why, with planned
>   counts and run times;
> - `docs/ICAPS2027_AGENTIC_DEV_PILOT_REPORT.md`: PILOT results, the eight defects found and fixed,
>   and the audits;
> - `FINAL_COPY_PASTE_COMMANDS.md` (this folder): every command, the four master wrappers, resume,
>   monitoring and run-time estimates.
>
> **What is new:**
>
> - frozen agent-plan experiment E1P-F (two-stage freeze: protocol, then plan files by hash);
> - B6R, B6D and B6DR, forming the deductions × reservation factorial;
> - structural strata S-BUD/S-SPEC/S-WAIT/S-PAR/S-CONT with structural budget anchors and
>   deadline classes;
> - scored final answers in every physical arm;
> - E2F replay fidelity;
> - contention and throughput diagnostics;
> - frozen primary endpoints P1–P3 (B7 vs B6R, Holm).
>
> **Recommended order:**
>
> 1. `run_main_small.sh` with no options: preview.
> 2. `run_main_small.sh --execute`: SMALL PILOT on the development split. It runs the E0 stage,
>    calibration, the stage-1 freeze, E1P-F plan generation, the stage-2 freeze and the campaign.
> 3. Read the reports and the strict audit (0 failures). Do not tune anything on these results.
> 4. `run_main_full.sh --execute --profile <E0 profile>`: confirmatory, test split.
> 5. `run_supplementary_full.sh --execute --main-run <main-full id>`.
>
> **What to expect, from the pilot:**
>
> - E1P-F yields about 31% eligible plans, so it will probably fall short of 96.
> - Deductions and A4 may not activate physically.
> - B6R may equal B7.
> - Prospective replay fidelity is weak.
>
> These outcomes are part of the design (§88) and must be reported, not hidden.
>
> **Authorizations still required:** E9 (second backbone download), E10b (search), and the LLM
> judge. Nothing has been committed.

> **Update 2026-12-06 (live-readiness pass).** The environment blockers described below were resolved; see `docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md` for the current state. Qwen3-VL-8B (:8222, GPU 2, 131072 context), SAM3 (:8086), OCR (:8085) and Depth/Camera (:8087), all on GPU 3, are running and functionally verified (`scripts/parsec_vl/experiments/services.py`). OR-Tools 9.14.6206 is importable from `/tmp/parsec-budgeted-ortools` (`reference.ensure_ortools()`), and all 780 `tests/parsec_vl` tests pass. Start from the readiness report: run the full E0 profile, freeze it, then run `run_all_main_paper.py --campaign-profile practical --estimates-profile <profile> --execute`.

The framework is implemented and smoke-verified. The minor and full campaigns are
**yours to run**: none have been executed. Everything below uses commands that exist, and
the quick-start commands were tested.

```bash
cd /home/ai5377/BITE-harness && source .venv/bin/activate
P=scripts/parsec_vl/experiments
OUT=outputs/parsec_vl/icaps2027-agentic-experiments
```

## 1. Quick start (§178)

| # | Goal | Command |
|---|---|---|
| 1 | Inspect hardware and tools (read-only) | `python $P/preflight.py --mode full` and `nvidia-smi` |
| 2 | Prepare available datasets | `python $P/prepare_datasets.py` |
| 3 | Generate sample manifests | `python $P/prepare_manifests.py --mode minor` (and `--mode full`) |
| 4 | Run one smoke experiment | `python $P/exp02_conditional_execution.py --mode smoke --run-id smoke-e02-<date>` |
| 5 | Run one minor experiment | `python $P/exp03_ablation.py --mode minor --run-id e03-minor-<date>` |
| 6 | Main-paper minor campaign | `python $P/run_all_main_paper.py --mode minor --run-id main-minor-<date> --execute` |
| 7 | Main-paper full campaign | `python $P/run_all_main_paper.py --mode full --run-id main-full-<date> --execute` |
| 8 | Supplementary minor campaign | `python $P/run_all_supplementary.py --mode minor --main-run main-minor-<date> --execute` |
| 9 | Supplementary full campaign | `python $P/run_all_supplementary.py --mode full --main-run main-full-<date> --execute` |
| 10 | Resume an interrupted run | add `--resume` to the identical command (same `--run-id` / `--main-run`) |
| 11 | Report from existing results | `python $P/generate_reports.py --run-dir $OUT/<run>` then `python $P/audit_results.py --run-dir $OUT/<run> --strict` |
| 12 | Paper-ready tables and figures | `$OUT/<run>/PAPER_RESULTS_INDEX.md` lists every exhibit; tables in `$OUT/<run>/tables/`, figures in `$OUT/<run>/main/E0x_*/figures/` |

Without `--execute`, the minor and full master commands only print and save the plan.
Run them that way first and check the counts.

## 2. Before the campaign: services you must start (outside this framework)

| Needed for | Service | Check |
|---|---|---|
| E1, E6 (natural traces), E9, E10, E10b, E13b | Qwen3-VL-8B endpoint at `MODEL_BASE_URL` (:8222) | `preflight.py` → `model.reachable: true` |
| E0 (GPU tools), FIXED_PLAN_LIVE in E2/E3/E8 | SAM3 :8086, OCR :8085, Depth :8087 behind router :18103 | `preflight.py` → every tool `reachable: true` |
| E9 | a second backbone, served and listed in `configs/parsec_vl/experiments/models.yaml` | requires new download/serving authorization |
| E10b, judge-scored datasets | search authorization file + judge config | see §4 |

Use GPUs that are not occupied by other users. GPU 1 belongs to another user, and GPUs 0 and
1 may host other workloads. The framework itself allocates no GPU.

## 3. Recommended execution order

1. `preflight.py --mode full --strict`: stop if a P0 dependency is missing.
2. **E0 profiling** (`exp00_system_profile.py --mode full --run-id e00-full`). Profiles
   ground the duration estimates and the runtime estimate. Review `E00` REPORT before
   continuing.
3. **E2 plans:** `exp02_generate_plans.py --mode full --plans-dir $OUT/_plans/full`, then
   `exp02_validate_plans.py --plans-dir $OUT/_plans/full`. Freeze that directory.
4. **Main-paper minor** with `--execute`. Read `MAIN_PAPER_RESULTS.md`, `VERIFICATION.md` and
   `audits/run_audit.json` (must show 0 failures). Do not tune anything on these outcomes
   that the full run will then report as confirmatory.
5. **Main-paper full** with `--execute` and a new run id. Resume with `--resume` if
   interrupted.
6. **Supplementary full** with `--main-run <main-full-run> --execute`. This reuses identical
   rollouts.
7. Optional: E10b (after authorization), E12 (`--include-optional`), E13b
   (`exp13b_full_dataset.py --dataset <id> --execute`).
8. `audit_results.py --strict` on the final run. Then take the exhibits from
   `PAPER_RESULTS_INDEX.md`.

## 4. Authorizations still required

* **External text search (E10b):** write
  `outputs/parsec_vl/icaps2027-agentic-experiments/_authorizations/search.json` with
  `{"authorized": true, "cap": <calls>, "by": "<researcher>", "date": "<date>"}`. The earlier
  cap of 1,500 must be re-confirmed. Then pass `--include-optional --allow-external-search`.
  Reverse-image search stays disabled.
* **LLM judge** (FREAK-VQA, search benchmarks): set `judge_config` in
  `configs/parsec_vl/experiments/search_optional.yaml`. This is a paid or external call, so
  authorize it explicitly.
* **Any new model download** (second backbone for E9).

## 5. Reviewer question-to-evidence matrix (§120)

| Reviewer concern | Required evidence | Where it will appear |
|---|---|---|
| Is the final method actually integrated? | E0 and scheduling decision traces | E00 REPORT; `scheduling.adapter_calls` per B7 record; `execution_traces/`; audit "B7 rollouts invoke the Phase-4 adapter" |
| Does it help real agents? | E1 | Table 1 (`tables/main_natural_performance.*`) |
| Is it more than ordinary parallelism? | E2 and E3 | Table 2 (B7 vs B3), Table 3 (A1, A2) |
| Does information-aware reasoning matter? | A3 and A4 | E03 paired comparisons + mechanism counts; E08 B7 vs A4 |
| Does it preserve answer quality? | E1 and E2 | E1 official scores (paired); E2 evidence completeness |
| Does it manage budgets? | E4 (E4b deadlines) | Figure 1; budget-respected and joint-success rates |
| Does resource contention matter? | E8 | Figure 2 timeline; C4_shared vs C4_dedicated |
| Are the assumptions realistic? | E0, E5 and E6 | profiles vs priors; retained theory; applicability strata |
| What happens when estimates are wrong? | E11 | EST_PERTURBED, EST_ORACLE, R1–R3, R5 |
| Does it scale with workers? | E7 | workers 1, 2, 4 |
| Is it model-specific? | E9 | blocked until a second backbone is served |
| Does it generalize across tasks? | E10 (E13b) | supplementary datasets |
| How close is it to optimal? | E5 / E5b | exact optimum, certified bounds, gaps |
| Are speedups offset by overhead? | E0, E1 and E7 | `scheduler_overhead`, `adapter_seconds`, harness wall time |
| Were favorable examples selected? | Frozen sampling manifests | `_manifests/`, `sample_manifest.json`, `SAMPLING_PROTOCOL.md` |
| Can results be reproduced? | Complete run manifests and scripts | `starting_state.json`, `source_identity.json`, `resolved_config.yaml`, `EXPERIMENT_COMMANDS.md` |

## 6. Where things are

| Item | Location |
|---|---|
| Framework code | `openvlharness/parsec_vl/agentic/` |
| Configs | `configs/parsec_vl/experiments/` |
| Scripts (30) | `scripts/parsec_vl/experiments/` |
| Tests | `tests/parsec_vl/test_agentic_{scheduling,data,infrastructure}.py` |
| Outputs | `outputs/parsec_vl/icaps2027-agentic-experiments/` |
| Final smoke runs | `smoke-main-20261206-r3`, `smoke-e02-live-20261206-r3` |
| Docs | `docs/icaps2027/agentic_experiments/`, `docs/ICAPS2027_AGENTIC_EXPERIMENT_IMPLEMENTATION_REPORT.md` |

Nothing has been committed. All framework files are untracked additions on branch `icaps_27`.
