# Implementation status

> **Update 2026-12-06 (live-readiness pass).** The environment blockers described below were resolved; see `docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md` for the current state. Qwen3-VL-8B (:8222, GPU 2, 131072 context), SAM3 (:8086), OCR (:8085) and Depth/Camera (:8087), all on GPU 3, are running and functionally verified (`scripts/parsec_vl/experiments/services.py`). OR-Tools 9.14.6206 is importable from `/tmp/parsec-budgeted-ortools` (`reference.ensure_ortools()`), and all 780 `tests/parsec_vl` tests pass. The live counterparts E02L/E03L/E04L/E08L (FIXED_PLAN_LIVE) and campaign profiles were added. The per-experiment status table below is historical; the current readiness dispositions are in §12 of the readiness report.

The status is based on actual evidence: the final smoke runs `smoke-main-20261206-r3` and
`smoke-e02-live-20261206-r3`, the scratch per-script checks, and the 90 passing agentic
tests. An experiment is never marked complete because its configuration was written.
**No minor or full campaign has been executed.**

## 1. Implementation-status table (§181)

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

"Planned (N)" means the planner produced an N-rollout plan from the real manifests. It is not
an execution.

## 2. Scientific-readiness table (§182)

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

## 3. Components

| Component | Status |
|---|---|
| Dataset registry, deterministic manifests | implemented, run, verified (development disjoint) |
| Execution modes LIVE, FIXED_PLAN_LIVE, TRACE_REPLAY, EXACT_REFERENCE, FIXTURE_TEST (+ RETAINED_EVIDENCE, TRACE_ANALYSIS) | implemented; LIVE only via fixture (model down); FIXED_PLAN_LIVE verified on Zoom |
| Phase-4 practical adapter in the online policy | implemented, unit-tested, invoked in every B7 rollout |
| Phase-4 hook in natural B7 runs | implemented, unit-tested; not exercised live (model down) |
| Checkpointing, resume, fingerprints, exact reuse | implemented and verified |
| Paired grouped bootstrap | implemented and tested |
| Reports, tables, figures, aggregate reports, index | implemented and generated |
| Independent audit | implemented; detects tampering (test) |
| Master runners (main, supplementary) | implemented; smoke executed; minor/full plan-only verified |
| Documentation | this directory + `docs/ICAPS2027_AGENTIC_EXPERIMENT_IMPLEMENTATION_REPORT.md` |

## 4. Defects found and fixed during final verification

| Defect | Effect | Fix |
|---|---|---|
| Prospective selection `k mod 4` with `k mod 12` repeated investigation k at k+12 | full-mode E3/E4/E4b/E5b/E8/E11/E12/E13 would have had only 12 distinct plans, each run twice | family rotates per 12-case block; regression test (24 distinct, minor prefix of full) |
| `--plans` loader read `validation.json` as a plan | E2 from frozen plans crashed | loader follows `index.json`; regression test |
| Live timing audit required evidence ≤ last completion | false failure on live runs (evidence published at finish) | live checks adoption after observation; the upper bound applies to replay only |
| Live diagnostic `population_kind` | labelled controlled_benchmark_grounded (category was correct) | kind follows the category (human_diagnostic) |
