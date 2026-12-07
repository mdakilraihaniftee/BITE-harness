# PARSEC-VL: experimental refinement after independent review

Date: 2026-12-06/07. Branch `icaps_27`. Nothing in this refinement was committed.

## Scope

This refinement changes the experimental program only.

- The completed mathematical methodology is unchanged.
- The frozen theoretical evidence is unchanged.
- B7 (PARSEC-VL) is unchanged.
- No complete small or full campaign was executed. The only executions were:
  - the full development E0 profile;
  - a bounded development pilot;
  - the bounded diagnostics described below.
- No paid API calls were made and no models were downloaded.
- Only GPUs 0–3, as authorized, were used.

Every development result in this report is labelled **PILOT**. The detailed pilot results are in
`docs/ICAPS2027_AGENTIC_DEV_PILOT_REPORT.md`.

Conventions:

- `$OUT` = `outputs/parsec_vl/icaps2027-agentic-experiments`.
- Protocol documents are in `docs/icaps2027/agentic_experiments/`.

---

## 1. Independent reviewer recommendations

The reviewer identified ten validity and attribution problems (spec §7):

1. Natural agents rarely produce explicit conditional plans, so the mechanism often cannot
   activate.
2. 1,500 natural rollouts measured mostly architecture and generic parallelism.
3. TIGHT, MODERATE and LOOSE budgets coincided in 22 of 24 development investigations.
4. Many controlled plans contain an outcome that requires every action, which removes budget
   variation.
5. In 16 of 24 investigations, waiting was already modeled optimal.
6. The B6 comparison did not separate structural deductions from simple reservation.
7. Fixed-plan experiments measured evidence completion but never generated or scored answers.
8. Capacity-conditioned reasoning and A4 had shown no practical activation.
9. Replay fidelity against physical execution was not established.
10. The four-GPU throughput gain and cross-tool GPU contention were not measured.

## 2. Accepted recommendations

| # | Recommendation | Implementation |
|---|---|---|
| 1 | Frozen agent-generated plans (E1P-F) as the principal practical experiment | `agentic/agent_plans.py`, `scripts/.../exp01f_generate_plans.py`; E01F in the suite and wrappers |
| 2 | E1 reduced to 120 questions (6 datasets × 20) × B1/B3/B6/B7 = 480; B6 on every question | `full.yaml E01.per_dataset: 20`; identical benchmark identities for all arms |
| 3, 4 | Nondegenerate workloads with outcome-independent strata S-BUD/S-SPEC/S-WAIT/S-PAR/S-CONT and quotas | `workloads.generate_refined`, `calibration.refined_structure` |
| 5 | Deadlines classified by structure; T_wait ≈ T_opt plans labelled timing-insensitive | `calibration` deadline classes |
| 6 | B6R (reservation), B6D (deductions) and the B6DR full cell as a clean 2×2 factorial | `policies.py`, `SCHEDULER_METHODS.md` |
| 7 | Final answers generated from legal evidence only, scored natively, with evidence and answer latency separated | `answers.py`, `timing_answer`, `joint_success_answer` |
| 8 | A4 and contention diagnostics; dispatch divergence at four levels | `mechanism.py`, `diagnostics.py contention` |
| 9 | Replay-fidelity experiment E2F (prospective and retrospective) | `exp02f_replay_fidelity.py` |
| 10 | Throughput and contention measured on the real deployment | `diagnostics.py throughput`, `diagnostics.py contention` |
| — | Statistics: 10,000 bootstrap resamples, exact McNemar, Holm, plan clusters, failure-aware latency, frozen P1–P3 | `stats.py`, `STATISTICAL_PROTOCOL.md §5` |
| — | Two-stage freeze: protocol first, then the generated agent plans by file hash | `freeze.py --stage1 --agent-plans` |

## 3. Modified recommendations and reasons

| Recommendation | Modification | Reason |
|---|---|---|
| E1P-F target of 96 eligible plans (24 per family) | Target kept. Candidate cap 36 per family; first eligible plans in frozen candidate order. | The pilot rate (5/16) projects about 11 per family. Raising the cap after seeing the rate, changing the prompt or regenerating would be outcome-driven selection, which the spec forbids. The shortfall will be reported. |
| Planner input | Protocol v2 passes the deployed tool schemas with the plan schema. An argument gate marks plans NOT_PHYSICALLY_EXECUTABLE. | This is a defect fix, not a prompt change. Without schemas, every v1 plan used argument names that do not exist, and all 35 pilot rollouts failed. The question prompt and the instructions are unchanged. |
| Starvation | Requires unnecessary credits > 0; otherwise the record is TOOL_FAILURE. | Pilot r1 counted a failed tool call plus a refused retry as starvation. That is a tool failure, not a scheduling decision. |
| Infeasible controls | Kept as a separate population (budget = mandatory − 1), keyed by `budget_level`. They never enter the main tables. | The pilot r1 schema violation and a table leak (defects D4, D5). |
| Two-GPU vs four-GPU throughput | Measured as one matched 24-call batch: infrastructure calibration only. | The spec forbids claiming a measured twofold speed-up without evidence. One batch is not a campaign measurement. |
| E13 repeated physical timing | Kept supplementary (E13L, 12 plans × 3 repetitions). | Timing variability is secondary to P1–P3. |

## 4. Remaining unsupported suggestions

- **Shared-GPU resource group.** Not adopted. Contention was measured at 1.11 (pair) and 1.14
  (triple), below the declared 1.30 threshold. The decision rule therefore selected
  PER_TOOL_POOLS_ADEQUATE.
- **Practical A4 activation.** Not obtained. A4 activates at model level on 2/8 pilot plans and
  never changes physical dispatch. The design was not altered to make it activate.
- **Deduction activation.** Not obtained on the pilot population (effect 0). The design was not
  altered. The full population is the test.
- **Second backbone (E9).** Still blocked: it needs a download authorization.
- **External search (E10b) and LLM judge.** Still blocked: they need authorization.

## 5. Revised experimental motivation

- E1 now asks whether PARSEC-VL is applicable to natural agents, what it costs and whether it
  preserves answer quality. It does not try to show a large natural-agent speed-up.
- The scheduling claims are tested where the mechanism can matter:
  - on frozen agent-generated conditional plans (E1P-F, which measures how often agents produce
    such plans and how methods behave on them);
  - on structurally stratified controlled plans (E2L/E2).
- The factorial (E3) asks which component carries any effect: deductions, reservation or
  information priority.
- E4 asks how results depend on budget and deadline, over structurally distinct levels.
- Every physical arm now ends in a scored answer. Joint success therefore means a correct
  answer, within budget and deadline.

## 6. Revised experiment inventory

| ID | Experiment | Mode | Full target |
|---|---|---|---|
| E0 | Physical profiling, calibration, contention, throughput | LIVE + diagnostics | 280 calls + diagnostics |
| E1 | Natural applicability, answer quality and overhead | LIVE (natural) | 120 questions × B1/B3/B6/B7 |
| E1P-F | Frozen agent-generated conditional plans | FIXED_PLAN_LIVE + answers | target 96 eligible (≤ 144 candidates) × 7 arms |
| E1P-L | Live plan-enabled agent | LIVE (natural) | 24 questions × B3/B6/B7 |
| E2L | Controlled physical plans | FIXED_PLAN_LIVE + answers | 32 plans × 7 arms |
| E2 | Controlled replay | TRACE_REPLAY | 96 plans × 8 arms |
| E3 / E3L | Deductions × reservation factorial and ablations | replay / physical | 96 / 32 plans |
| E4 / E4L | Structural budget and deadline sensitivity, plus infeasible controls | replay / physical | 96 / 32 plans |
| E5 / E5b | Retained theory; agent-grounded exact references | retained / CP-SAT | existing / 96 plans |
| E6 | Applicability and mechanism analysis | analysis | all records |
| E8L / E8 | Physical contention (A4); capacity replay | physical / replay | 12 / 48 plans |
| E2F | Replay fidelity | analysis | all E2L/E1P-F pairs |
| E11, E13/E13L | Uncertainty and failures; repeated physical timing | supplementary | — |

## 7. Workload construction

- **Generator.** `workloads.generate_refined` builds controlled plans per family from
  benchmark-grounded examples. It uses declared, outcome-independent case types (conditional
  branch, budgeted alternatives, speculative chains, parallel fan-out, contention).
- **Physical population.** The first 8 cases per family (32 plans) are a declared subpopulation
  of the 96 replay plans, fixed before any execution.
- **Agent plans.** Agent plans are converted with the dependencies inferred from bindings.
  Alternatives map to `alt{i}_` ids and keep their primary dependencies.
- **Excluded plans.** Plans that fail eligibility stay in the candidate inventory with their
  disposition.
- **ERQA images.** Image counts are now read per item. Of the 400 items, 287 have one image;
  previously all were treated as two.

## 8. Structural strata

Strata are assigned from plan structure only, never from outcomes or method results
(`test_strata_are_outcome_independent`):

- **S-BUD:** the mandatory charge is below the union charge, so budget levels differ;
- **S-SPEC:** speculation can lower the makespan;
- **S-WAIT:** waiting is modeled optimal;
- **S-PAR:** independent parallel actions;
- **S-CONT:** contention for shared capacity.

A plan may belong to several strata.

Development calibration (32 physical plans; PILOT):

| Stratum | Plans |
|---|---:|
| S-BUD | 16 |
| S-SPEC | 16 |
| S-WAIT | 8 |
| S-PAR | 4 |
| S-CONT | 5 |

No stratum quota fell short.

## 9. Baseline definitions

| Method | Definition | Role |
|---|---|---|
| B1 | original OpenVLHarness | natural only |
| B2 | multi-agent sequential (FIFO, no speculation) | serial control |
| B3 | parallel dispatch of ready actions (adapted from LLMCompiler-style ready-set dispatch; **not** an exact reproduction) | generic parallelism |
| B4 | critical-path priority, no speculation | priority control |
| B5 | eager speculation, no budget scoring | starvation control |
| B6 | budget-aware greedy speculation + critical path (adapted from Speculative-Actions-style speculation; **not** an exact reproduction) | existing greedy |
| **B6R** | B6 + future-budget reservation | protected greedy, the strongest simple baseline |
| **B6D** | B6 + structural deductions (engine E, forced, infeasibility, latest start) | deductions only |
| **B6DR** | B6D + reservation | factorial full cell |
| B7 | B6DR + information priority (PARSEC-VL, unchanged) | proposed method |

- B6R was implemented as a competent baseline. It was not weakened relative to B7 (§88).
- Every decision trace carries reason codes and the reserved budget
  (`test_decision_trace_has_reason_codes_and_reservation`).

## 10. Factorial definitions

The design is 2 × 2: deductions {off, on} × reservation {off, on}, giving the cells B6, B6D, B6R
and B6DR. B7 adds information priority to B6DR.

- **Effects.** `stats.factorial_effects` computes plan-level paired main effects and the
  interaction, with 10,000-resample cluster bootstrap CIs.
- **Independence.** Each factor is a separate flag, verified by
  `test_b6r_differs_from_b6_only_through_reservation`,
  `test_b6d_differs_from_b6_only_through_declared_deductions` and
  `test_factorial_factors_are_independently_controlled`.
- **Pilot (E02L, PILOT):**
  - reservation: evidence +0.50 [0.25, 0.75], starvation −0.50, unnecessary credits −1.17,
    joint answer +0.25 [0, 0.5], latency +0.19 s;
  - deductions: 0 on every measure;
  - interaction: 0.

## 11. Budget and deadline calibration

**Budget anchors.**

| Level | Definition |
|---|---|
| TIGHT | mandatory charge (the realized-worst mandatory set) |
| LOOSE | union charge |
| Q25 / MODERATE / Q75 | interpolated replay levels |
| INFEASIBLE_CONTROL | mandatory − 1 |

- Identical integer conditions are run once and reused (`test_duplicate_integer_budget_conditions_are_reused`).
- **Pilot (PILOT):** levels are distinct on 16/32 plans (the S-BUD plans). Before the
  refinement they were distinct on 2/24.

**Deadlines.**

- Levels are set from T_opt, T_wait and the critical path of the frozen E0 profile.
- Each (plan, level) is classified, for example CERTIFIED_FEASIBLE_MODEL or `tight_below_wait`.
- **Pilot (PILOT):**
  - every level is certified feasible;
  - 12 plans are `tight_below_wait`;
  - 16/32 plans are timing-insensitive;
  - median speculation gap 0.0005 s, maximum 1.57 s.

**Infeasible controls.** The INFEASIBLE_CONTROL population is reported separately. In the pilot,
21/40 control configurations still completed, because the budget is infeasible only in the
worst-case outcome.

## 12. Final-answer evaluation

**Answer generation.**

- After evidence collection, the deployed model answers from the rollout's legal, adopted
  evidence only.
- The prompt has no scheduler or ablation identity, ground truth, unexecuted-branch results,
  future observations or other methods' results.
- Tests: `test_answer_generation_sees_only_legal_adopted_evidence`,
  `test_answer_prompt_has_no_method_identity`.

**Scoring.** Native dataset scorers produce `correct`. Then:

- `joint_success_answer` = correct ∧ within budget ∧ within the evidence deadline;
- `timing_answer` records evidence-ready, answer-ready and question-to-answer time separately.

**Replay records.**

- Replay carries no answer correctness. A physical answer is never copied across replay arms.
- Test: `test_replay_records_are_not_scored_as_physical_answers`.

**Pilot (PILOT).**

- E02L: 84 answers, 0 errors.
- Joint success is 3/12 for every arm that completes its evidence, so answer accuracy limits
  success.

## 13. Replay fidelity

E2F pairs each physical record with replay of the same plan and arm:

- **prospective:** 20 draws from the E0 profile;
- **retrospective:** the observed durations.

It reports latency MdAPE, interval coverage, outcome-class kappa and agreement, method-ranking
Kendall τ, and pairwise sign agreement, with ties and undefined cases explicit.

| Measure | Prospective | Retrospective |
|---|---:|---:|
| MdAPE | 0.807 | 0.031 |
| Coverage | 0.091 | — |
| Kappa | 0.10 | 1.0 |

- Kendall τ is 0.667.
- Sign agreement is 0.50, over 4 untied pairs.
- **The prospective fidelity target was not met.** Replay latency is therefore presented as
  model-level evidence; physical runs are primary for latency claims.

## 14. Physical contention validation

**Contention diagnostic** (`diagnostics.py contention`, replica A, PILOT).

| Tool | Isolated median |
|---|---:|
| Grounding | 2.500 s |
| OCR | 1.179 s |
| Depth | 4.991 s |

- Maximum slowdown: 1.109 for a pair of tools, 1.136 for all three; 0 errors.
- GPU memory 43.3 of 46.1 GB.
- **Decision:** PER_TOOL_POOLS_ADEQUATE (threshold 1.30). No OOM was attempted or provoked.

**Throughput** (`diagnostics.py throughput`, 24 calls, PILOT).

| Deployment | Wall time | Calls/min | Median per-call time |
|---|---:|---:|---:|
| One replica | 39.4 s | 36.6 | 3.74 s |
| Two replicas | 19.2 s | 75.1 | 2.88 / 2.39 s |

- Speed-up: 2.05 on one batch.
- CPU load: 1.7 with one replica, 4.8 with two (64 cores).
- GPU 3 utilization: 41% alone, 31%/35% split.

This is infrastructure calibration on a single batch, not a paper speed-up claim.

**A4 (E08L).**

- Model-level activation on 2/8 plans: launch order differs from B6R on 37.5%.
- Physical dispatch differs on 0%.

## 15. Development pilot results (PILOT)

See `docs/ICAPS2027_AGENTIC_DEV_PILOT_REPORT.md`. Main points:

- **Agent plans (E1P-F).** 5/16 eligible (31%), 0/4 in spatial and multi-image. Every eligible
  plan is 2 actions with mandatory = union, so all arms behave identically on them. The projected
  full-scale shortfall is about 11 per family against 24.
- **E02L.**
  - B5, B6 and B6D starve on 6/12 plans.
  - B6R, B6DR and B7 reach 12/12 evidence and 3/12 joint success.
- **B7 vs B6R:**
  - exact McNemar p = 1.0 (0 discordant pairs);
  - median latency difference +0.034 s, 95% CI [−0.048, 0.130];
  - no physical dispatch divergence.
- **Factorial.** Reservation carries the whole effect; deductions and the interaction are 0.
- **E05b.** 12/12 OPTIMAL. B6, B6R and B7 have zero gap on 10/12 plans, B3 on 6/12.
- **Audits.** Pilot r1: 129 pass / 1 fail (fixed). Pilot r2: 56 / 0. E0 r2: 18 / 0.
- **Defects.** Eight defects were found and fixed (D1–D8). Each was recorded as a versioned freeze
  correction.

Read plainly, **on the pilot population B7's advantage over the simple baselines comes entirely
from budget reservation, which B6R also has.** The design remains valid under this outcome
(§88). P1–P3 are confirmatory tests of B7 vs B6R and may come out null.

## 16. Statistical protocol

- **Primary endpoints.** Frozen in `common.yaml` and pinned by the freeze. All three compare B7
  with B6R on E2L at the operating point (TIGHT, MODERATE):
  - **P1:** joint answer success on S-BUD plans, exact McNemar;
  - **P2:** unnecessary credits, paired mean, cluster bootstrap;
  - **P3:** failure-aware evidence latency, paired median, cluster bootstrap.
- **Multiplicity:** Holm across P1–P3.
- **Bootstrap:** 10,000 resamples, clustered by plan. Seeds and repetitions are nested within a
  plan.
- **Failures** stay in every denominator. Failure-aware latency ranks an incomplete run after
  every complete run.
- **Development vs confirmatory.** Small campaigns run on the development split and are labelled
  SMALL_PILOT. Full campaigns run on the test split. Pilot results are never pooled with
  confirmatory results.
- **Non-significance** is never described as equivalence.

## 17. Actual planned rollout counts

Counts are new configurations from plan-only previews of the four wrappers (2026-12-07); reused
identical configurations are listed separately.

| Campaign | Fixed-plan physical | Natural live | Replay / reference / analysis | Total new |
|---|---:|---:|---:|---:|
| Main SMALL (development split, SMALL_PILOT) | 356 + E01F ≤ 84 | 84 | 591 | 1,031 + E01F ≤ 84 (140 reused) |
| Main FULL (test split) | 876 + E01F ≤ 672 | 552 | 3,671 | 5,099 + E01F ≤ 672 (1,260 reused) |
| Supplementary SMALL | 48 (E13L) | 96 | 1,486 | 1,630 |
| Supplementary FULL | 144 (E13L) | 726 | 5,866 | 6,736 |

**Main FULL by experiment** (new configurations):

| Kind | Experiments |
|---|---|
| Physical | E02L 224; E03L 352; E04L 240 (+80 reused); E08L 60 (+60 NOT_APPLICABLE) |
| Natural | E01 480; E01P 72 (+24 NOT_APPLICABLE) |
| Replay and reference | E02 768; E03 1,056; E04 1,260 (+1,180 reused); E05b 96; E08 480 |
| Analysis | E05 9; E02F 1; E06 1 |

**E01F.**

- E01F appears as MISSING_DEPENDENCY in previews: its plans are generated, and then frozen at
  stage 2, only during an executing run.
- The upper bound is 96 plans × 7 arms = 672. The pilot eligibility rate projects about 44 plans,
  or about 308 rollouts.

**Supplementary FULL by experiment** (new configurations):

| Kind | Experiments |
|---|---|
| Replay | E03 1,248; E04b 1,440; E07 192; E08 1,200; E11 1,632; E13 144 |
| Physical | E13L 144 |
| Natural | E09 180 (the second-backbone arm, 360 configurations, stays blocked); E10 546 |
| Analysis | E05 9; E06 1 |

Run every count again with the wrapper preview before execution. The preview is authoritative.

## 18. Measured throughput and runtime estimates

| Measured (PILOT) | Value |
|---|---|
| Fixed-plan physical with answers | 11.8 – 19.1 rollouts/min on two replicas; 8.3–8.9 s per rollout per replica |
| E1P-F planner | median 3.22 s per candidate |
| E0 full profile | 8m45s |
| E02F | 3.2 s per pair |
| Replay | 0.011 s per rollout |
| Planning overhead (plan-only previews) | SMALL 12 min, FULL 16 min |
| Throughput, one vs two replicas | 36.6 vs 75.1 calls/min (single batch) |

| Campaign | Estimated wall time |
|---|---|
| Main SMALL | 1 h 20 min – 2 h 30 min |
| Main FULL | 5 h – 10 h (physical part 1.5 – 2.6 h; natural part 2.3 – 5.75 h) |
| Supplementary SMALL | 45 min – 1 h 30 min |
| Supplementary FULL | 3 h 30 min – 8 h 30 min |

- The natural per-rollout time (30–60 s per replica) comes from earlier runs and dominates the
  uncertainty.
- The derivation is in `FINAL_COPY_PASTE_COMMANDS.md` §K.

## 19. Remaining scientific limitations

1. **The E1P-F population will probably fall short of 96 eligible plans.** The pilot shows that
   agent plans are short with additive fallbacks (mandatory = union). E1P-F may therefore show no
   method separation, which is itself a finding about how natural agents plan.
2. **Deductions may add nothing beyond reservation** on realistic plans (pilot effect 0).
3. **B6R may perform as well as B7.** The pilot shows no difference.
4. **A4 activates only at model level.** Physical contention is mild (≤ 1.14 slowdown), so E8L
   tests a mechanism with little physical leverage on this deployment.
5. **Prospective replay fidelity is weak** (MdAPE 0.81). Replay latency differences are
   model-level only.
6. **Speculation gaps are small** (median 0.0005 s) and half the plans are timing-insensitive.
   Deadline effects can appear only on the S-SPEC stratum.
7. **Power.** With 32 physical plans, and about 16 in S-BUD for P1, only large effects are
   detectable.
8. **The E0 profile drifts between runs** (grounding median 3.20 s → 1.61 s). Physical latency
   comparisons are valid only within a run, which matched arms guarantee.
9. **Two-replica throughput** is measured on one batch only.
10. **One backbone** (Qwen3-VL-8B). E9 is blocked.
11. **B3 and B6 are adapted comparators,** inspired by LLMCompiler-style dispatch and
    Speculative-Actions-style speculation. They are not exact reproductions.

## 20. Verification

**Tests.**

- Targeted refinement tests: `tests/parsec_vl/test_agentic_refinement.py`, 38/38 pass.
- Full regression after the last code change: `python -m pytest -q tests/parsec_vl` gives
  **835 passed, 9 skipped** (optional dependencies) in 234 s.
- No frozen research test was modified.

**Wrappers.** All four master wrappers were previewed plan-only on 2026-12-07; each exited 0.

- The counts are in §17.
- The previews wrote plan-only directories (no executed rollouts), each holding
  `execution_plan.json` and `planned_rollouts.jsonl`: `$OUT/{main,supplementary}-{small,full}-20261207-000831`.
- An executing run uses its own new run id.

**Resume.** Verified on 2026-12-07 with current code. The pilot r2 command was rerun with
`--resume --plan-only`, and every configuration was already done, so 0 new rollouts were
planned:

| Experiment | Done | Of which COMPLETED |
|---|---:|---:|
| E01F | 35/35 | 28 |
| E08L | 80/80 | 35 |
| E04 | 340/340 | — |

- Finished records, including PARTIAL and TOOL_ERROR dispositions, are kept and not rerun. Only
  blocked and NOT_EXECUTED configurations are retried.
- A frozen agent-plan manifest is reused, never regenerated (`--reuse-generations` checks the
  candidate-manifest fingerprint and the planner prompt hash).
- Resume is refused when the configuration fingerprint, the freeze or a frozen plan file changes.

**Pilot audits.**

| Run | Passed | Failed |
|---|---:|---:|
| Pilot r1 | 129 | 1 (fixed, D4) |
| Pilot r2 | 56 | 0 |
| E0 r2 | 18 | 0 |

**Not executed.** No complete SMALL or FULL campaign was executed. The researcher authorizes and
runs them separately.
