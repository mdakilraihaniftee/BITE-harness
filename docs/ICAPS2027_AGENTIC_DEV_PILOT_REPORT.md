# PARSEC-VL: development pilot report

Date: 2026-12-06/07. Branch `icaps_27`. Nothing was committed.

> **Every number in this report is a PILOT result.** All results come from the **development**
> split, on small populations (5–12 plans per experiment), with one seed. They exist to check
> that the refined protocol activates, scores and audits correctly. They are **not**
> confirmatory evidence. Nothing here may be cited as a paper result, and nothing here was used
> to tune B7 or the protocol toward a favorable outcome. The only changes made after the pilot
> were defect fixes (Section 12). Each was recorded as a versioned freeze correction.

Output root: `outputs/parsec_vl/icaps2027-agentic-experiments/` (written `$OUT` below).

## 1. Attempted development identities

| Identity | Kind | What it did | Outcome |
|---|---|---|---|
| `e00-dev-20261206-r1` | E0 full profile (280 calls, two replicas) | first profile | 280/280 calls. Replica-equivalence check **failed**: grounding unpaired median ratio 1.536 > 1.25. Kept, not overwritten. |
| `e00-dev-20261206-r2` | E0 full profile, re-run once (the declared remedy) | second profile | 280/280 calls. All replica ratios ≤ 1.15, check passed. Profile fingerprint `392f35a5feac`. Used for everything below. |
| `calib-pilotprofile-20261206-r1` | calibration | first calibration on the profile | superseded by r2 (the inferred-dependency fix changed the plan structure) |
| `calib-dev-20261206-r2` | calibration, 32 development physical plans | strata, budget anchors, deadline classes | used |
| `freeze-devpilot-20261206-v1` | stage-1 protocol freeze | | verified, then superseded (source changes) |
| `freeze-devpilot-20261206-v2`, `-v2-plans` | stage 1 and stage 2 (agent plans r2) | correction: inferred dependencies, E04 control labelling | verified, then superseded |
| `freeze-devpilot-20261206-v3`, `-v3-plans` | stage 1 and stage 2 (agent plans r3) | correction: planner protocol v2, starvation rule, ERQA image counts | verified; current |
| `_agent_plans/devpilot-20261206-r1` | E1P-F generation, protocol v1 | 16 candidates (4 per family) | 5/16 eligible |
| `_agent_plans/devpilot-20261206-r2` | reclassification of r1 generations (no regeneration) | inferred-dependency fix | 5/16 eligible |
| `_agent_plans/devpilot-20261206-r3` | E1P-F generation, protocol v2 (tool schemas given to the planner) | 16 candidates | 5/16 eligible |
| `devpilot-20261206-r1` | pilot campaign: E01F, E02L, E02, E04, E05b, E08L, E02F | | 648 configurations (488 new, 120 reused within the plan, 40 NOT_APPLICABLE). Audit 129 pass / 1 fail / 1 warn. |
| `devpilot-20261206-r2` | pilot campaign: E01F (r3 plans), E08L, E04 | re-run after the fixes | 455 configurations. Audit 56 pass / 0 fail / 0 warn. |
| `contention_A_20261206-r1` | cross-tool contention diagnostic, replica A | | `outputs/parsec_vl/_diagnostics/contention_A_20261206-r1.json` |
| `throughput_AB_20261206-r1` | one-replica vs two-replica throughput | | `outputs/parsec_vl/_diagnostics/throughput_AB_20261206-r1.json` |

No small or full campaign was run. Every run used a new, versioned identity. No earlier result
was deleted or overwritten.

## 2. Actual execution modes (PILOT)

| Experiment | Mode | Executed in |
|---|---|---|
| E00 | LIVE (tool calls on both replicas) | e00-dev r1, r2 |
| E01F | FIXED_PLAN_LIVE: frozen agent plans run physically, followed by answer generation | pilot r1 (r1 plans), pilot r2 (r3 plans) |
| E02L | FIXED_PLAN_LIVE with answer generation | pilot r1 |
| E08L | FIXED_PLAN_LIVE (40 runs; 40 NOT_APPLICABLE where A4 equals B7 by construction) | pilot r1, r2 |
| E02, E04 | TRACE_REPLAY (CPU) | pilot r1; E04 again in r2 |
| E05b | EXACT_REFERENCE (OR-Tools CP-SAT) | pilot r1 |
| E02F | TRACE_ANALYSIS (prospective and retrospective replay against physical records) | pilot r1 |

Deployment: `four_gpu_replicated`.

- Replica A: Qwen3-VL-8B on GPU 2 (:8222), tools on GPU 3.
- Replica B: Qwen3-VL-8B on GPU 0 (:8223), tools on GPU 1.
- All arms of one plan run on the same replica, one investigation at a time per replica.
- Replay ran concurrently on the CPU.

## 3. Plan validity: E1P-F (PILOT)

The planner is the deployed Qwen3-VL-8B. It ran at temperature 0, one attempt per candidate, with
the frozen prompt. It did not receive ground truth, outcomes, the scheduler identity or other
methods' results. Candidates come from the frozen development manifest, 4 per family.

| Generation | Eligible | Inspection | Counting | Spatial | Multi-image | Main dispositions |
|---|---:|---:|---:|---:|---:|---|
| r1 (protocol v1) | 5/16 | | | | | as r2, before the dependency fix |
| r2 (reclassified r1) | 5/16 | | | | | NOT_CONDITIONAL 8, INVALID 2 (> 8 actions), TOO_FEW 1 |
| r3 (protocol v2) | **5/16 (31%)** | 2/4 | 3/4 | 0/4 | 0/4 | NOT_CONDITIONAL 10, INVALID 1 ("unknown dependency g1.boxes_normalized.0") |

- Planner cost (r3): median 3.22 s per candidate, max 4.97 s, 54.7 s for all 16.
- **Structure of the eligible plans.** Every eligible r3 plan has 2 actions: a probe and a
  conditional alternative. Mandatory charge equals union charge (2 = 2). So every agent plan has
  an additive fallback structure: it is S-SPEC/S-WAIT-type, never S-BUD, and budget levels cannot
  separate methods on it.
- **Projected shortfall** (r3 rates; candidate cap 36 per family):
  - expected about 11 eligible plans per family against the target of 24;
  - spatial and multi-image produced no eligible plan in the pilot.

  This is reported as a shortfall under the design (§8 "report the shortfall"). The prompt was not
  changed to raise the rate, and failed plans were not regenerated.
- **Physical executability.**
  - r1 plans: 35/35 rollouts failed with TOOL_ERROR ("Unsupported task arguments: description").
    The planner had invented argument names because it never saw the deployed tool schemas
    (defect D3).
  - r3 plans, after the fix: 28 COMPLETED, 7 PARTIAL. One plan fails in every arm (its
    alternative `alt1_a2` produced an unsatisfied result: TOOL_FAILURE).

## 4. Physical and replay results (PILOT)

### 4.1 E02L, controlled physical plans with answers (pilot r1: 12 plans × 7 arms, 84 rollouts)

Strata of the 12 plans: S-BUD 8, S-SPEC 6, S-WAIT 6, S-CONT 1 (a plan can be in several).

| Arm | Evidence complete | Starved plans | Joint success (answer) | Median evidence latency |
|---|---:|---:|---:|---:|
| B3 | 12/12 | 0 | 3/12 | 1.51 s |
| B5 | 6/12 | 6 | 0/12 | — |
| B6 | 6/12 | 6 | 0/12 | — |
| B6D | 6/12 | 6 | 0/12 | — |
| B6R | 12/12 | 0 | 3/12 | 1.41 s |
| B6DR | 12/12 | 0 | 3/12 | 1.56 s |
| B7 | 12/12 | 0 | 3/12 | 1.55 s |

- 84 answers were generated, with 0 answer errors. Median answer time is about 0.6 s.
- Joint success is low (3/12) for every arm that completes its evidence. Answer correctness,
  not evidence completion, limits success on these plans.

### 4.2 E01F, frozen agent plans (pilot r2, r3 plans: 5 plans × 7 arms)

| Measure | All 7 arms |
|---|---|
| Evidence complete | 4/5 |
| Joint success | 2/5 |
| Starvation | 0 |
| Evidence-ready median | 2.64–2.82 s |
| Question-to-answer median | 7.1–7.5 s |

All arms behaved identically. This is expected: the plans have mandatory = union charge and two
actions, so no decision separates the schedulers.

### 4.3 Replay (pilot r1)

- **E02, 12 plans × 8 arms.** B5, B6 and B6D starve on 2 plans each. B7 is identical to B6R on
  every plan.
- **E04, budget levels** (220 new + 120 reused in r2; audit 18/0):
  - At TIGHT, starvation occurs for B5 (2) and B6 (2).
  - Of the 40 INFEASIBLE_CONTROL configurations (budget = mandatory − 1), 21 completed: the
    budget is infeasible only for the worst-case outcome.
  - B3, B6R and B7 fail only when the realized outcome was INITIALLY_INFEASIBLE (3 each).
- **E05b, exact references (12 plans):**
  - 12/12 OPTIMAL; every bound check passed.
  - Zero gap to the optimum: B6, B6R and B7 on 10/12 (mean gap 0.139 s); B3 and B4 on 6/12
    (0.523 s); B2 on 1/12.
  - No per-plan certificate file was written. `certificate_path` exists only for retained E05
    evidence.

## 5. Baseline activation (PILOT)

- **B6R works.** Reservation alone removes every starvation case that B5, B6 and B6D show in
  E02L, E02 and E04.
- **B7 vs B6R is null in the pilot:**
  - E02L: McNemar discordant pairs 0, exact p = 1.0;
  - failure-aware median latency difference +0.034 s, 95% CI [−0.048, 0.130];
  - divergence vs B6R: launch order 0%, physical dispatch 0%.
- **B7 differs from the simple baselines.** Its physical dispatch differs from B3/B6 on 50% of
  E02L plans.
- B3 (parallel, no budget logic) also reaches 12/12 evidence on E02L. Its latency (1.51 s) is
  within noise of B7 (1.55 s).

## 6. Factorial activation: deductions × reservation (PILOT, E02L)

The four cells are B6 (neither), B6R (reservation), B6D (deductions) and B6DR (both). B7 is
B6DR + information priority. Effects are paired differences per plan with 95% bootstrap CIs.

| Effect | Evidence | Starvation | Unnecessary credits | Joint answer | Evidence latency |
|---|---:|---:|---:|---:|---:|
| Reservation (main) | +0.50 [0.25, 0.75] | −0.50 | −1.17 | +0.25 [0, 0.5] | +0.19 s |
| Deductions (main) | 0 | 0 | 0 | 0 | 0 |
| Interaction | 0 | 0 | 0 | 0 | 0 |

**Deductions did not activate on the pilot population.** On these plans, every action that
deductions would mark as forced or infeasible is already handled by reservation. This outcome is
reported, not hidden (§88). Factorial independence is verified by construction and by tests
(`test_factorial_factors_are_independently_controlled` and the two `differs_only` tests): B6D
differs from B6 only by the deduction flags, and B6DR from B6R only by the same flags.

## 7. Budget diversity (PILOT, calibration r2, 32 development physical plans)

- **Strata:** S-BUD 16, S-SPEC 16, S-WAIT 8, S-PAR 4, S-CONT 5. No stratum quota fell short.
- **Distinct budget levels.** TIGHT, MODERATE and LOOSE are distinct on 16/32 plans: exactly the
  S-BUD plans (for example, levels 8/9/10/11). Before the refinement they were distinct on 2/24.
  On the other 16 plans mandatory = union, so budget level cannot matter.
- **Timing.** 16/32 plans are timing-insensitive (waiting is modeled optimal).
- **Agent plans.** The eligible E1P-F plans add no budget diversity (Section 3).

## 8. Deadline feasibility (PILOT)

- Every deadline level is CERTIFIED_FEASIBLE_MODEL on all 32 plans.
- On 12 plans the tight deadline lies below the waiting makespan (`tight_below_wait`).
- The speculation gap (T_wait − T_opt) is small:
  - median 0.0005 s;
  - maximum 1.57 s.

  Deadline levels therefore separate methods on few plans.

## 9. Final-answer generation and scoring (PILOT)

- Answers are generated after evidence collection by the deployed model. It sees only the legal
  evidence of that rollout: no scheduler or ablation identity, ground truth, unexecuted-branch
  results or other methods' outputs.
- Answers are scored with each dataset's native scorer.
- Measured: E02L 84 answers, 0 errors; E01F (r2) 35 answers.
- Evidence latency and answer latency are recorded separately in `timing_answer`: evidence-ready,
  answer-ready and question-to-answer.
- Replay records carry **no answer correctness**. `final_answer` and `correct` are null, and
  `answer_policy` states that replay cannot predict the answer
  (`test_replay_records_are_not_scored_as_physical_answers`). No physical answer is copied across
  replay arms.

## 10. A4 activation (PILOT, E08L)

| Run | Model-level activation | Launch order B7 vs B6R | Physical dispatch B7 vs B6R | Median latency |
|---|---|---:|---:|---|
| r1 | A4 activates on 2/8 plans | differs on 37.5% | differs on 0% | — |
| r2 | — | — | — | B7 3.40 s, B6R 2.60 s, B3 2.91 s |

- **Activation is model-level only.** A4 changes the planned launch order on 2/8 plans. It never
  changed physical dispatch: when the order differed, the launched set was the same.
- **No practical benefit was observed.** The r2 B7 median latency (3.40 s) is higher than B6R's
  (2.60 s), on n = 8 with one seed.
- **Runs.** r2 had 35 COMPLETED, 3 PARTIAL and 2 TOOL_ERROR. All failures are OCR "k: unsatisfied
  result" on one plan. There was no starvation and no image error.
- **Contention diagnostic** (replica A):
  - isolated medians: grounding 2.500 s, OCR 1.179 s, depth 4.991 s;
  - maximum slowdown 1.109 for a pair of tools and 1.136 for all three, against a threshold of
    1.30; 0 errors;
  - GPU memory 43.3 of 46.1 GB.

  Decision: PER_TOOL_POOLS_ADEQUATE. Physical contention between tools sharing GPU 3 is mild, so
  E08L has little physical contention to exploit.
- **Throughput diagnostic** (24 calls):
  - one replica: 39.4 s (36.6 calls/min);
  - two replicas: 19.2 s (75.1 calls/min);
  - speed-up 2.05 on a single batch; 0 errors;
  - CPU load 1.7 vs 4.8 on 64 cores.

  This is one batch, not a campaign-level measurement.

## 11. Replay fidelity (PILOT, E02F, 84 physical/replay pairs from E02L)

| Measure | Prospective (20 draws from E0 profile) | Retrospective (observed durations) |
|---|---:|---:|
| Latency MdAPE | 0.807 | 0.031 |
| Interval coverage | 0.091 | — |
| Outcome-class kappa | 0.10 | 1.0 |
| Outcome-class agreement | 0.68 | — |

- Method-ranking Kendall τ is 0.667 over 4 configurations.
- Pairwise sign agreement is 0.50 over 4 untied pairs, with 32 ties.
- **The fidelity target was not met prospectively.** Profile-drawn replay predicts physical
  latency poorly:
  - the E0 profile durations drift between runs (grounding median 3.20 s → 1.61 s between e00
    r1 and r2);
  - pilot plans are short.

  Retrospective replay is faithful by construction. Replay results must therefore be presented
  as model-level evidence, with physical results primary for latency claims.

## 12. Errors found and fixed (PILOT)

| # | Defect | Found in | Fix | Verification |
|---|---|---|---|---|
| D1 | E0 replica check failed on run r1 | e00 r1 | declared remedy applied once (re-profile); both runs kept | e00 r2 passes |
| D2 | `agent_plans.convert` discarded the binding-inferred dependencies | plans r1 | use the inferred dependencies; alternatives keep primary ids | reclassified as r2 without regeneration (5 INVALID → NOT_CONDITIONAL); test `binding implies dependency` |
| D3 | Every E01F r1 rollout TOOL_ERROR: the planner never saw the tool schemas | pilot r1 E01F | planner protocol v2 (deployed tool schemas passed) plus an argument-name/required-field gate (NOT_PHYSICALLY_EXECUTABLE) | plans r3; pilot r2 E01F 28/35 COMPLETED |
| D4 | E04 schema violation: `population_kind` 'infeasible_budget_control' not in the enum (40 records) | pilot r1 audit | infeasible controls keyed on `budget_level == INFEASIBLE_CONTROL` | pilot r2 E04 audit 18/0 |
| D5 | INFEASIBLE_CONTROL records leaked into the main budget tables | pilot r1 reports | `_control()` split in reporting | test |
| D6 | A failed attempt followed by a cap-refused retry was classed as STARVATION | pilot r1 E08L | STARVATION requires unnecessary credits > 0, else TOOL_FAILURE | pilot r2 E08L: 0 false starvation; test |
| D7 | ERQA single-image items were declared 2 images (287/400 items) | pilot r1 E08L inspection | true per-item counts from the image column, cached | test `ERQA true counts` |
| D8 | `outcome_differs` always true physically (latency noise) | pilot r1 divergence | added `success_differs` and `latency_differs_5pct` | test |

Each fix changed source code. Each was frozen as a versioned correction (freeze v2, v3) with
`--supersedes`/`--correction`. No frozen research test was modified.

## 13. Audit results (PILOT)

| Run | Passed | Failed | Warnings |
|---|---:|---:|---:|
| devpilot r1 | 129 | 1 (E04 schema, D4) | 1 |
| devpilot r2 | 56 | 0 | 0 |
| e00-dev r2 | 18 | 0 | 0 |

## 14. Measured throughput (PILOT)

| Run | Experiment | Rollouts | s/rollout (worker) | Rollouts/min (wall) | Elapsed |
|---|---|---:|---:|---:|---:|
| r1 | E01F | 35 | 6.95 | 14.3 | 2m29s |
| r1 | E02L | 84 | 8.33 | 12.4 | 8m38s |
| r1 | E08L | 40 | 8.63 | 12.4 | 3m43s |
| r1 | E02F | 1 analysis (84 pairs) | 269 s | — | 4m29s |
| r2 | E01F | 35 | 5.22 | 19.1 | 1m59s |
| r2 | E08L | 40 | 8.92 | 11.8 | 4m10s |
| r1/r2 | replay | 96–340 | 0.011–0.014 | — | seconds |
| e00 r2 | E00 | 280 calls | — | — | 8m45s |

The physical rows include answer generation. The planning before execution (population
description) took about 4–7 minutes per pilot. A cache keyed by population fingerprint was added
after pilot r2.

## 15. Remaining blockers (as of the pilot)

1. **E1P-F eligible population.** The projected ~11 per family falls short of the 24-per-family
   target, and spatial and multi-image produced 0 eligible plans in the pilot. The full run will
   report the realized count.
2. **Deductions inactive on the pilot population.** The factorial deductions effect was 0. The
   full E2/E3 population, with 16 S-BUD plans of 32 in calibration, is the test.
3. **Prospective replay fidelity is weak** (MdAPE 0.81). Replay latency claims are model-level
   only.
4. **A4 activates only at model level.** Physical contention is mild (slowdown ≤ 1.14).
5. **Natural experiments untested in this pilot:**
   - E1 and E1P-L natural rollouts were not run in this refinement pilot;
   - the timings come from earlier smoke runs.
6. **Full regression after the fixes:** 835 passed, 9 skipped. This is not a blocker.
