# PARSEC-VL agentic experiments — experimental design

This directory documents the experiment framework for the ICAPS 2027 paper's agentic
evaluation. The framework is implemented in `openvlharness/parsec_vl/agentic/`, with
configuration in `configs/parsec_vl/experiments/` and entry points in
`scripts/parsec_vl/experiments/`.

The framework is **implemented and smoke-verified**. The minor and full campaigns have
**not** been executed. No number in this directory is a paper result unless it carries a
run identifier and a non-pilot run mode.

## 1. Research questions

| RQ | Question | Experiments |
|---|---|---|
| RQ1 | Does PARSEC-VL help natural agent execution on the original benchmarks? | E1 (main), E9, E10, E10b, E13b |
| RQ2 | Does it improve realistic conditional tool scheduling? | E2, E8 (main), E7, E11, E12, E13 |
| RQ3 | Which components of the method matter? | E3 (A0–A5 main, A6–A9 supplementary) |
| RQ4 | How does it manage budget and deadline trade-offs? | E4 (main), E4b |
| RQ5 | How close are the practical policies to certified bounds and exact optima, and what does the retained theory establish? | E5 (retained evidence), E5b (agent-grounded exact references), E6 (applicability) |

## 2. Experiment inventory

| Id | Title | Priority | Placement | Population | Execution modes |
|---|---|---|---|---|---|
| E0 | System readiness and tool profiling | P0 | main + supplementary | tool_profile | LIVE, FIXTURE_TEST |
| E1 | Natural end-to-end benchmark evaluation | P0 | main | natural_benchmark | LIVE, FIXTURE_TEST |
| E2 | Real-tool conditional action scheduling, plus plan generation and validation | P0 | main | controlled_benchmark_grounded | FIXED_PLAN_LIVE, TRACE_REPLAY |
| E3 | Methodological ablation | P0 | main (A0–A5) + supplementary (A6–A9) | controlled_benchmark_grounded | FIXED_PLAN_LIVE, TRACE_REPLAY |
| E4 | Budget trade-off | P0 | main | controlled_benchmark_grounded | TRACE_REPLAY, FIXED_PLAN_LIVE |
| E4b | Deadline sensitivity | P1 | supplementary | controlled_benchmark_grounded | TRACE_REPLAY, FIXED_PLAN_LIVE |
| E5 | Retained mathematical evidence | P0 | main + supplementary | retained_mathematical | RETAINED_EVIDENCE |
| E5b | Agent-grounded exact references | P0 | main + supplementary | agent_grounded_model | EXACT_REFERENCE |
| E6 | Agent behaviour and applicability | P0 | main + supplementary | trace_analysis | TRACE_ANALYSIS |
| E7 | Agent (worker) scaling | P1 | supplementary | controlled_benchmark_grounded | TRACE_REPLAY, FIXED_PLAN_LIVE |
| E8 | Shared-resource contention | P0 | main + supplementary (extended) | controlled_benchmark_grounded | FIXED_PLAN_LIVE, TRACE_REPLAY |
| E9 | Backbone generalization | P1 | supplementary | natural_benchmark | LIVE |
| E10 | Broader benchmark evaluation | P1 | supplementary | natural_benchmark | LIVE, FIXTURE_TEST |
| E10b | Search-intensive benchmarks (optional, authorization-gated) | P2 | supplementary | natural_benchmark | LIVE |
| E11 | Robustness and failure analysis | P1 | supplementary | controlled_benchmark_grounded | TRACE_REPLAY |
| E12 | External comparators (adapted) | P2 | supplementary | controlled_benchmark_grounded | TRACE_REPLAY |
| E13 | Repeated seeds | P1 | supplementary | controlled_benchmark_grounded | TRACE_REPLAY, LIVE |
| E13b | Full-dataset expansion (optional, explicit `--execute` only) | P2 | supplementary | natural_benchmark | LIVE |

The registry lives in `openvlharness/parsec_vl/agentic/registry.py`. The main-paper and
supplementary selections are in `configs/parsec_vl/experiments/main_paper.yaml` and
`supplementary.yaml`.

## 3. Two evaluation populations, kept separate

1. **Natural benchmark executions** (E1, E9, E10, E10b, E13b). These are unmodified runs
   of the deployed agent on the original benchmark questions. Nothing is forced or
   supplied, and the agent decides whether and how to use tools. Official benchmark
   scorers apply. These runs need the local VLM endpoint.
2. **Controlled, benchmark-grounded conditional investigations** (E2, E3, E4, E4b, E7,
   E8, E11, E12, E13). Each investigation is a declared action plan attached to a frozen
   benchmark example. The plan has guarded branches, probe outcomes, declared worlds,
   charges and resource pools, and is built from one of twelve declared structure
   templates. All scheduling methods run the *same* plan, so differences come only from
   scheduling decisions. These rollouts measure scheduling: evidence completeness,
   latency, credits and deadline and budget satisfaction. They do **not** measure
   answer accuracy.

Researcher-authored diagnostic plans (`population_category = human_diagnostic`) exist
to exercise the physical live path. They are excluded from every comparison table and
statistic.

## 4. Execution modes (never conflated)

| Mode | Meaning |
|---|---|
| `LIVE` | Natural run of the deployed agent with physical tools and model. |
| `FIXED_PLAN_LIVE` | A frozen conditional plan dispatched on physical tools through the OpenVLHarness capability layer; durations and probe outcomes are *measured*. |
| `TRACE_REPLAY` | The same plan and policy, with durations drawn from development estimates (seeded) and the realized world fixed per seed. This is a discrete-event replay, not a live measurement. |
| `EXACT_REFERENCE` | Exact robust optimum and certified lower bounds of the plan's capacity model (E5b). |
| `RETAINED_EVIDENCE` | Frozen results of the completed theoretical study, re-read and checksummed (E5). |
| `TRACE_ANALYSIS` | Analysis of stored traces from earlier experiments (E6). |
| `FIXTURE_TEST` | Scripted fixture agents. This is a plumbing test only: it is never scored and never reported as a result. |

The mode is stored in every record. Reports group by it, and the audit fails if a
replay record carries a live label.

## 5. Run modes

| Mode | Purpose | Sizes |
|---|---|---|
| `smoke` | Verify functionality on one or two examples per experiment | `configs/parsec_vl/experiments/smoke.yaml` |
| `minor` | About 12 distinct identities per population; a pilot | `minor.yaml` |
| `full` | Principal campaign | `full.yaml` (E1 50 per dataset; E2 12 per family = 48 plans; E3, E4, E4b, E7, E8, E11, E12, E13 24 investigations; E5b 48) |

Smoke and minor outputs are labelled **PILOT** in every report.

## 6. Verification levels (computed from records)

`IMPLEMENTED_AND_LIVE_SMOKE_VERIFIED`, `IMPLEMENTED_AND_REPLAY_VERIFIED`,
`IMPLEMENTED_AND_FIXTURE_VERIFIED`, `IMPLEMENTED_BUT_EXTERNAL_DEPENDENCY_BLOCKED`,
`PARTIALLY_IMPLEMENTED`, `NOT_IMPLEMENTED`.

Every experiment report states its level and the evidence behind it. A level is never
assigned only because a configuration was written.

## 7. Fairness invariants

* All plan-level methods see the same observable `View`. No policy can read the realized
  world, actual durations, future tool results or ground truth (§ SCHEDULER_METHODS).
* The executors (replay and live) enforce causality, artifact readiness, capacities and
  the hard budget identically for every method.
* Sampling is frozen and outcome-blind; the selection rule for subsets is declared in
  code (§ SAMPLING_PROTOCOL).
* Budget and deadline levels derive from the declared model and development estimates,
  never from confirmatory outcomes (§ BUDGET_ACCOUNTING).
* Identical configurations are reused, never re-run, and every reused record names its
  origin (§ REPRODUCIBILITY).

## 8. Refinement after independent review (2026-12-06)

The completed mathematical methodology is unchanged. The refinement changes only the
experimental program:

| Id | Purpose | Population | Methods | Mode |
|---|---|---|---|---|
| E1 | natural applicability | 120 questions (20 × 6 datasets) | B1, B3, B6, B7 | LIVE |
| E1P-F (E01F) | **frozen agent-generated conditional plans** (principal practical evidence) | target 96 eligible plans (24 × 4 families, ≤ 36 candidates each) | B3, B5, B6, B6R, B6D, B6DR, B7 | FIXED_PLAN_LIVE + answer generation |
| E1P-L (E01P) | complete live plan-enabled loop | 24 questions | B3, B6, B6R (NOT_APPLICABLE), B7 | LIVE |
| E2L / E2 | controlled conditional plans | 32 physical / 96 replay | E2 cells incl. factorial | FIXED_PLAN_LIVE / TRACE_REPLAY |
| E2F | replay fidelity | E2L/E4L physical records | — | TRACE_ANALYSIS |
| E3 / E3L | ablations + factorial | 96 / 32 | A0–A6 + B6, B6R, B6D, B6DR | replay / physical |
| E4 / E4L | budget sensitivity | 96 (5 levels + infeasible control) / 32 (2 levels) | B3, B5, B6, B6R, B7 | replay / physical |
| E8 / E8L | contention (S-CONT) | 48 / 12 | B3, B6, B6R, A4, B7 | replay / physical |
| E13L | physical timing repetitions | 12 plans × 3 repetitions | B3, B6, B6R, B7 | FIXED_PLAN_LIVE |

**Final answers.** Physical conditional executions generate a final answer from legal evidence
only (`answering.py`). Legal evidence means completed actions whose guards hold under the observed
outcomes and, if speculative, were adopted. The answer model never sees the scheduler or ablation
identity, ground truth, unexecuted branches, future observations or other methods' results.

* Answers are scored with the benchmark's rule scorer.
* `joint_success_answer` = correct ∧ evidence complete ∧ budget respected ∧ evidence deadline met.
* A correct answer built from partial evidence is flagged `partial_evidence_correct` and is not a
  joint success.
* Replay never produces answers.

**Mechanism logging.** Every record carries:

* the reason-code histogram, starvation and failure class, and expenditure attribution;
* the dispatch signature;
* its structural strata, budget anchors and deadline anchors.

B7 is compared with each control on matched configurations for dispatch divergence.

**Validity.** Before confirmatory execution:

1. a full E0 profile;
2. development calibration;
3. the stage-1 protocol freeze, which pins prompts, decoding, eligibility rules, generator
   schedules, strata, quotas, the operating point, the factorial and the primary endpoints;
4. E1P-F plan generation;
5. the stage-2 freeze, which pins the plan files.

The development pilot (`ICAPS2027_AGENTIC_DEV_PILOT_REPORT.md`) checks readiness only.
