# Supplementary experiments

> **Refinement 2026-12-06.** The supplementary program prioritizes robustness, sensitivity,
> additional ablations and physical timing repetitions. Planned configurations from plan-only
> previews (`run_all_supplementary.py --plan-only`):

| Exp | FULL configs | SMALL (PILOT, development) | Note |
|---|---:|---:|---|
| E3 (A0–A9 + factorial cells; A8 NOT_APPLICABLE) | 1,248 (+96 N/A) | 156 (+12 N/A) | replay |
| E4b deadline sensitivity (B3, B5, B6, B6R, B7) | 1,440 | 180 | replay |
| E7 worker scaling | 192 | 72 | replay |
| E8 extended contention C1–C4 (incl. B6R) | 1,200 | 300 | replay |
| E9 backbone | 180 (+360 blocked: no second backbone served) | 36 (+72) | natural |
| E10 broader benchmarks | 546 | 60 | natural |
| E11 robustness (B3, B6, B6R, B7) | 1,632 (+32 N/A) | 624 | replay |
| E13 repeated seeds (B3, B6, B6R, B7) | 144 | 144 | replay |
| **E13L physical timing repetitions** | 144 (12 plans × 4 methods × 3 repetitions) | 48 | physical; repetitions nested within the plan |
| E5, E6 | 9, 1 | 9, 1 | retained / analysis |
| **Total new** | **6,736** | **1,630** | wrapper previews of 2026-12-07; E13L no longer blocked once an E0 profile exists |

Estimated wall time (FINAL_COPY_PASTE_COMMANDS.md §K): SMALL 45 min – 1 h 30 min, FULL 3 h 30 min
– 8 h 30 min. Natural E09 and E10 rollouts dominate.

The rest of this file describes the earlier program and its historical counts.


> **Update 2026-12-06 (live-readiness pass).** The environment blockers described below were resolved; see `docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md` for the current state. Qwen3-VL-8B (:8222, GPU 2, 131072 context), SAM3 (:8086), OCR (:8085) and Depth/Camera (:8087), all on GPU 3, are running and functionally verified (`scripts/parsec_vl/experiments/services.py`). OR-Tools 9.14.6206 is importable from `/tmp/parsec-budgeted-ortools` (`reference.ensure_ortools()`), and all 780 `tests/parsec_vl` tests pass. E9 remains blocked by authorization: no second backbone is cached, and no model is downloaded without approval. E10 is now runnable live; E10b still needs search authorization.

The selection is `configs/parsec_vl/experiments/supplementary.yaml`: E0, E6, E3 (A0–A9),
E4b, E7, E8 (extended), E9, E10, E10b, E11, E12, E13, E13b, E5. The runner is
`scripts/parsec_vl/experiments/run_all_supplementary.py`.

Use `--main-run <id>` to write into the main run's directory and reuse its identical
rollouts. Optional experiments (E10b, E12, E13b) need `--include-optional`.

Counts below come from planner output with `--include-optional`, before reuse.

| Exp | Question | Methods / configs | Smoke | Minor | Full | Gate |
|---|---|---|---:|---:|---:|---|
| E3 (supp.) | All components | A0–A9 (A8 NOT_APPLICABLE) | 20 | 120 | 240 | — |
| E4b | Deadline sensitivity | B3, B5, B6, B7 × 3 deadlines @ MODERATE budget | 24 | 144 | 288 | — |
| E7 | Worker scaling | B3, B7 × workers {1, 2, 4} | 12 | 72 | 144 | — |
| E8 (ext.) | Contention C1–C4 | B3, B6, A4, B7 | 40 | 240 | 480 | C2 live needs physical double capacity |
| E9 | Backbone generalization | B1, B3, B7 × backbones | 54 | 108 | 540 | only one backbone served → blocked |
| E10 | Broader benchmarks | B1, B3, B7 on supplementary datasets | 9 | 54 | 546 | model endpoint |
| E10b | Search benchmarks | B1, B3, B7 on search datasets | 15 | 30 | 300 | `--include-optional --allow-external-search` + authorization file + judge |
| E11 | Robustness | B3, B6, B7 × R0–R9, R4b, EST_PERTURBED, EST_ORACLE | 78 | 468 | 936 | — |
| E12 | Adapted external comparators | LLMCompiler-style (B3 semantics), speculative-actions-style (B5 semantics), B7; OctoTools, VisualSketchpad | 10 | 60 | 120 | OctoTools / VisualSketchpad not installed → UNSUPPORTED_MODEL |
| E13 | Repeated seeds | B3, B7 × seeds {42, 43, 44} | 8 | 72 | 144 | — |
| E13b | Full compact datasets | B1, B3, B7 × 591 questions | 1,773 | 1,773 | 1,773 | only `exp13b_full_dataset.py --execute` |
| E0, E5, E6 | Shared with main | — | — | — | — | reused from `--main-run` |

## E11 perturbations

| Id | Perturbation |
|---|---|
| R0 | none |
| R1 | actual durations of non-probe actions × 1.5 (probes unchanged; estimates unchanged) |
| R2 | non-probe actions × 2.5 |
| R3 | probe (observation) actions × 2.0 |
| R4 | first attempt of a necessary action fails (retry charged), TIGHT budget |
| R4b | as R4, with +1 retry credit |
| R5 | adversarial world choice |
| R6 | reduced capacity (1/1/1, cpu 1) and 2 workers |
| R7 | invalid plan (must be rejected as INVALID_PLAN / NOT_APPLICABLE) |
| R8 | budget one credit below mandatory (infeasibility detection) |
| R9 | speculative result rejected at adoption |
| EST_PERTURBED | estimates × 0.5 |
| EST_ORACLE | oracle durations given to the scheduler (an upper reference, reported separately) |

## Gating rules

* **E10b:** if any authorization requirement is missing, every job is
  `AUTHORIZATION_REQUIRED`. Authorization requires all of:
  * `--include-optional`;
  * `--allow-external-search`;
  * `outputs/parsec_vl/icaps2027-agentic-experiments/_authorizations/search.json` with
    `"authorized": true`.

  In the current state the model endpoint is down, so the more specific
  `MISSING_DEPENDENCY` is recorded instead. Reverse-image search stays disabled in every
  case. The previously authorized text-search cap was 1,500 calls, and it must be
  re-authorized before use.
* **E13b:** it never executes inside a suite. Jobs are dispositioned `NOT_EXECUTED`, or the
  more specific `MISSING_DEPENDENCY` while the model is down. It runs only through
  `exp13b_full_dataset.py [--dataset <id>] --execute`.
* **A8** is recorded as `NOT_APPLICABLE`; see ABLATION_DEFINITIONS.

## Status (final smoke run `smoke-main-20261206-r3`, supplementary part)

| Exp | Level | Records |
|---|---|---|
| E3 | IMPLEMENTED_AND_REPLAY_VERIFIED | 18 completed, 2 NOT_APPLICABLE (A8); only A1 changed traces (warning) |
| E4b | IMPLEMENTED_AND_REPLAY_VERIFIED | 24 (2 reused) |
| E5 | IMPLEMENTED_AND_REPLAY_VERIFIED | 9 (all reused from main) |
| E7 | IMPLEMENTED_AND_REPLAY_VERIFIED | 12 (4 reused) |
| E8 | IMPLEMENTED_AND_REPLAY_VERIFIED | 40 |
| E9 | IMPLEMENTED_BUT_EXTERNAL_DEPENDENCY_BLOCKED | 54 MISSING_DEPENDENCY |
| E10 | IMPLEMENTED_BUT_EXTERNAL_DEPENDENCY_BLOCKED | 9 MISSING_DEPENDENCY |
| E10b | IMPLEMENTED_BUT_EXTERNAL_DEPENDENCY_BLOCKED | 15 MISSING_DEPENDENCY |
| E11 | IMPLEMENTED_AND_REPLAY_VERIFIED | 54 completed, 12 BUDGET_EXHAUSTED, 6 PARTIAL, 6 NOT_APPLICABLE (6 reused) |
| E12 | IMPLEMENTED_AND_REPLAY_VERIFIED | 6 reused (adapted), 4 UNSUPPORTED_MODEL |
| E13 | IMPLEMENTED_AND_REPLAY_VERIFIED | 8 |
| E13b | IMPLEMENTED_BUT_EXTERNAL_DEPENDENCY_BLOCKED | 1,773 MISSING_DEPENDENCY (gated) |

All of this is pilot evidence only.
