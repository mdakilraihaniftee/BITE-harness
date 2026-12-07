# PARSEC-VL: corrections after the SMALL PILOT campaign (2026-12-07)

**Scope.** Correctness and reproducibility fixes after the main-paper SMALL PILOT
`main-small-20261207-010840` (development split, PILOT, 1 h 48 min, 1,258 configurations).

**What did not change:**
- the mathematical methodology, the original B7 policy, B6R and B3;
- prompts, budgets, deadlines, workloads and eligibility rules;
- the frozen primary endpoints P1–P3.

**What was not run.** No new model inference and no physical execution were performed. The
complete small campaign was **not** rerun, and the full campaign was **not** executed.

**Where the evidence is.**
- **Original run:** `outputs/parsec_vl/icaps2027-agentic-experiments/main-small-20261207-010840/`.
  It is untouched: the sha256 of every file (traces included) was verified before and after each
  reanalysis.
- **Corrected analysis:** `outputs/parsec_vl/icaps2027-agentic-experiments/main-small-20261207-010840-reanalysis-v2/`
  (`REANALYSIS.md`, `reanalysis/*.json`).
- **Superseded reanalysis:** `-reanalysis-v1`, kept as the record. Its strict audit exposed one
  further defect (§2, D12), fixed in v2.

## 1. Original small-campaign findings

| Item | Original value |
|---|---|
| Strict audit | 283 pass / **1 fail** / 1 warn. Fail: E01P "every record satisfies the result schema" (48 invalid). Warn: E03 ablations A3/A4 change no replay trace |
| Progress monitor | 1,258 total; 974 executed; 232 reused; 52 blocked/NOT_APPLICABLE; 1,107 success / 99 failure |
| E03L factorial | 6 of 12 plans; every effect 0 on every measure; latency factorial identical to E02L's |
| E02L factorial (12 plans) | reservation +0.5 joint success, −0.5 starvation, −1.0 unnecessary credits; deductions 0; interaction 0 |
| P1 / P2 / P3 (B7 vs B6R, E02L, TIGHT/MODERATE) | P1 no discordant pair (p = 1); P2 every difference 0; P3 median −0.006 s, CI [−0.152, 0.062] |
| E05b | 12 controlled plans; no agent-generated plan |
| E06 | E01 and E02 records only; ran before E01P existed |
| E02F | 136 pairs; prospective MdAPE 0.999, retrospective 0.036 |
| B1 natural records | tool_calls 0, tokens and model requests unavailable on all 12 records |

## 2. Confirmed implementation defects, root causes and fixes

| # | Defect (reproduced) | Root cause | Fix (file: function) |
|---|---|---|---|
| D1 | E01P: 48/48 records schema-invalid; strict audit fails | `population_kind = plan_enabled_benchmark` was missing from the schema enum | `result_schema.py: POPULATION_KINDS`. The validator still rejects unknown kinds (test). |
| D2 | **Factorial survivorship bias.** E03L analysed 6 of 12 plans, all effects 0 | Reused records lost `dataset`/`question_id` because the blank job key overwrote the source identity. `pair_key` contained them, so a reused B6R/B6DR arm never matched an executed B6/B6D arm of the same plan. The 6 plans whose B6/B6D arms failed (PARTIAL, re-executed) were the ones dropped. | `suite.py: run_job` copies `IDENTITY_FIELDS` (and `failure_class`, `replica`) from the source. `statistics.py: unit_key/pair_key/group_key` pair on the plan. `factorial_effects` keeps every attempted unit and reports exclusions by reason; `factorial_failure_aware_latency` is new. |
| D3 | Outcome-dependent reuse: identical successes were copied, identical failures re-executed | `ReuseIndex` indexed COMPLETED records only | `checkpoints.py: ReuseIndex.reusable` covers every scientific terminal outcome (as resume already did). Infrastructure failures are never reused. |
| D4 | Monitor counted 116 cross-experiment reuses (E03L 48, E04L 68) as executed | The controller's reuse index was built once at campaign start, and reuse inside replica workers was counted as new | `suite.py: Context.reuse()` refreshes; `replicas.py: _merge/_publish` count `merged_reused` |
| D5 | E06 analysed only E01/E02 and ran before E01P | E06 was in the physical chain with a 2-experiment reader | `applicability_analysis.py` (new) covers 12 populations. `runner.py: execution_order` runs E06 after everything and E02F after the physical chain. |
| D6 | E05b had no agent-generated plan | `jobs_E05b` built the controlled population only | `suite.py: jobs_E05b, _reference_run, agent_plan_reference_inventory`. Separate population, per-plan artifacts, perfect-information reference, necessary vs sufficient budget, unsupported assumptions. |
| D7 | B1 tool calls 0, tokens/model requests unavailable | Usage was read from top-level keys the single-agent result does not have | `natural.py: single_agent_usage` reads `extra_records.trajectory.chat_history` and `usage.total`. A missing value stays None. B1 behaviour is unchanged. |
| D8 | Preview showed 0 model calls for answer experiments | `conditional_job` declared no model call | `suite.py: conditional_job, model_call_estimate`, which counts final-answer, natural, planner and judge calls |
| D9 | STARVATION recorded whenever `unnecessary > 0` | A necessary condition was used as sufficient | `mechanism.py: budget_refusal_class`, a counterfactual rule with STARVATION_AMBIGUOUS. No scheduling change. |
| D10 | `joint_success_answer` = None when evidence/budget/deadline had already failed but no score existed | A missing branch | `answering.py: answer_fields` |
| D11 | A failed strict audit left the campaign looking complete (exit 0 without `--strict`; 100% bar) | No disposition | `progress.py: audit_disposition/set_disposition` (EXECUTION_FINISHED / AUDIT_FAILED / VERIFIED / VERIFIED_WITH_WARNINGS). `runner.py` returns 1 on a failed audit. `reporting.aggregate` stamps the disposition on the results files. `commands.audit_results` records it. |
| D12 | (found by the reanalysis-v1 strict audit) E05b agent plans stored `exact_value`/OPTIMAL although their class is APPROXIMATE_MODEL_ONLY | The scope was not applied to the stored value | `suite.py: _reference_run`. Inside the supported scope only, `exact_value` is set. Otherwise `model_optimum_value` and `model_optimum_status = OPTIMAL_FOR_APPROXIMATE_MODEL_ONLY`. `REFERENCE_SCOPE_VERSION = 3`. The audit is unchanged. |
| D13 | Supplementary `--experiments` (for E10 or E09 alone) was refused | The `mixed` profile was tied to the main-paper runner | `runner.py: main_suite` allows `mixed` for both runners |

In the reanalysis, D2 is repaired on the stored records: all 348 reused records received their
source identity (1,044 field repairs, 3 fields each), with `correction` provenance. Each original
file is kept verbatim as `raw_results.original.jsonl`.

Reporting additions (`refined_reporting.py`, `reporting.py`):
- factorial tables list attempted units, excluded units and the reason for each exclusion;
- `{eid}_factorial_latency` (failure-aware);
- `{eid}_outcome_semantics` and `{eid}_failure_decomposition`;
- `E06_applicability_activation`;
- `E05b_agent_plan_inventory`;
- separate E05b tables per population.

## 3. Findings that were not reproduced as defects

- **Weak prospective replay fidelity is a limitation of the duration model, not a defect (§12).**
  The following were checked and found correct:
  - time units (seconds throughout);
  - profile lookup (fingerprint 392f35a5feac, all five tools);
  - tool identity mapping;
  - timing origin (evidence-ready and deadline are both measured from rollout start, with 0 clock
    issues in all checked records);
  - plan pairing (136/136 reconcile);
  - duplicate handling (68 E04L reuse duplicates correctly excluded).
- **Depth.** The 6.7× depth overestimate comes from the declared crop-size approximation in
  `size_aware`: actions on crops use the whole-image estimate. The approximation is documented
  and the frozen estimator was not changed.
- **The 25% controlled joint-success rate is not caused by execution.**
  - On E02L, every evidence-complete arm (B3, B6R, B6DR, B7) has 100% evidence completion and 25%
    native-scored correct answers. The rate is therefore limited by answer correctness of the
    backbone on these development questions given legal evidence. The native scores support that
    reading.
  - It does not separate the schedulers: every arm uses the same evidence, the same answers and
    the same rule scoring.
  - B5/B6/B6D reach 0% because missing evidence (starvation) adds to the same answer errors.

## 4. Files and functions modified

Modified files (none committed):
- `openvlharness/parsec_vl/agentic/`: `result_schema.py`, `checkpoints.py`, `suite.py`,
  `replicas.py`, `statistics.py`, `mechanism.py`, `answering.py`, `natural.py`, `runner.py`,
  `progress.py`, `commands.py`, `display.py`, `reporting.py`, `refined_reporting.py`;
- `configs/parsec_vl/experiments/campaign_profiles.yaml`;
- `scripts/parsec_vl/experiments/launchers/_common.sh`.

New modules:
- `applicability_analysis.py` (E06);
- `correction_analysis.py` (diagnostics);
- `reanalysis.py` (versioned reanalysis CLI).

Documentation updated:
- `STATISTICAL_PROTOCOL.md` (denominators and exclusions);
- `BUDGET_ACCOUNTING.md` (causal starvation rule, accounting identity);
- `FINAL_COPY_PASTE_COMMANDS.md`.

## 5. Regression tests

`tests/parsec_vl/test_agentic_small_run_corrections.py` has 35 tests covering:

- **Schema and statistics:**
  - E01P schema, and that the validator still rejects unknown kinds;
  - factorial on 6 complete + 6 failing plans (denominators, actual expenditure);
  - failure-aware latency, and missing-cell / blocked exclusions;
  - reused/executed pairing;
  - McNemar with zero discordance;
  - primary-endpoint denominators.
- **Metrics:**
  - five success metrics;
  - failure decomposition;
  - joint answer with failed execution;
  - five causal starvation classes, plus affordability and ambiguity;
  - six-level divergence;
  - modeled vs realized deadline pressure and clock compatibility.
- **Accounting and reuse:**
  - replay-population exclusions;
  - within- and cross-experiment accounting;
  - outcome-independent reuse, including refresh;
  - identity and replica copy on reuse.
- **Calls and usage:**
  - model-call preview;
  - B1 usage, with unavailable values staying None.
- **Ordering and audit:**
  - E06/E02F ordering and E06 coverage;
  - E06 denominators;
  - audit dispositions;
  - strict-audit exit code.
- **Reanalysis and E05b:**
  - reanalysis fingerprints and refusal to overwrite;
  - record corrections that keep the original;
  - E05b scope.

Two infrastructure tests that encoded defect D3 now assert the corrected rule:
- `test_agentic_campaign.py::test_reuse_index_ignores_shards_and_failed_records`;
- `test_agentic_infrastructure.py::test_reuse_index_only_offers_scientific_original_records`.

Their other assertions are unchanged (shards are ignored, reused copies are never offered), and no
frozen mathematical test was modified.

Complete regression (`python -m pytest -q tests/parsec_vl`): **870 passed, 9 skipped, 0 failed** (previously 835 passed, 9 skipped; +35 new tests).

## 6. Original versus corrected statistical results (B7 vs B6R and factorial; PILOT, development)

**Factorial: deductions × reservation, plan-level cluster bootstrap 95% CI.**

| Experiment | Measure | Original units | Corrected units (attempted / excluded) | Reservation effect, original → corrected | Deductions | Interaction |
|---|---|---:|---|---|---|---|
| E02L | joint success | 12 | 12 / 0 | +0.5 → +0.5 [0.25, 0.75] | 0 → 0 | 0 → 0 |
| E02L | joint success (answer) | 12 | 12 / 0 | +0.25 → +0.25 [0, 0.5] | 0 | 0 |
| E02L | unnecessary credits | 12 | 12 / 0 | −1.0 → −1.0 [−1.5, −0.5] | 0 | 0 |
| E02L | starvation | 12 | 12 / 0 | −0.5 → −0.5 | 0 | 0 |
| **E03L** | joint success | **6** | **12 / 0** | **0 → +0.5 [0.25, 0.75]** | 0 → 0 | 0 → 0 |
| **E03L** | joint success (answer) | 6 | 12 / 0 | 0 → +0.25 [0, 0.5] | 0 | 0 |
| **E03L** | unnecessary credits | 6 | 12 / 0 | 0 → **−1.17 [−2.0, −0.5]** | 0 | 0 |
| **E03L** | starvation | 6 | 12 / 0 | 0 → **−0.5** | 0 | 0 |
| E01F | all binary measures | 5 | 5 / 0 | 0 → 0 | 0 | 0 |

**Latency, failure-aware.**
- **E02L and E03L.**
  - B6 and B6D finish 6 of 12 runs, so their failure-aware median is "unfinished".
  - B6R and B6DR finish 12 of 12 (medians 1.764 s and 1.624 s).
  - Reservation contrasts: median −∞ (B6R finishes where B6 does not).
  - Deductions contrasts: median 0 and +0.005 s, with CIs that include 0.
- **Completed-only latency** is kept as a labelled secondary diagnostic (6 units, 6 excluded as
  `measure_undefined`).
- **Corrected conclusion.** The reservation effect is consistent across E02L and E03L. Structural
  deductions show no effect in this pilot, and no interaction is detectable. Before the
  correction, E03L hid the reservation effect.

**Primary endpoints** (frozen; B7 vs B6R, E02L, TIGHT/MODERATE).

| Endpoint | Matched plans | Original | Corrected |
|---|---:|---|---|
| P1 joint success (answer), S-BUD, McNemar | 8 (of 8 S-BUD plans; 56 records) | p = 1.0, no discordant pair | Same values, now **reported as degenerate**: "no discordant pair … NOT evidence of equivalence". Holm p = 1.0 |
| P2 unnecessary credits | 12 | mean difference 0, CI [0, 0] | Same, with interpretation "no evidence of a difference; not evidence of equivalence" |
| P3 failure-aware latency | 12 | median −0.006 s, CI [−0.152, 0.062] | Same; no failures in either arm (B7 and B6R both complete 12/12) |

Pairing, strata, Holm and the degenerate cases were verified. The numeric P1–P3 values did not
change, because E02L had no reuse-identity loss. What changed is the interpretation and the
reported denominators.

## 7. Original versus corrected audit

| | Pass | Fail | Warn | Failures |
|---|---:|---:|---:|---|
| Original (`main-small-20261207-010840`) | 283 | 1 | 1 | E01P result schema (48 records) |
| Reanalysis v1 (superseded) | 282 | 1 | 2 | E05b: exact value outside the supported scope (D12) |
| **Reanalysis v2** | **283** | **0** | 2 | none. Disposition **VERIFIED_WITH_WARNINGS**. Warnings: E03 A3/A4 (as in the original); "source identity changed since the run", which is expected because the original executions ran under the original source and is stated in the provenance |

The remaining warning (also in the original) is E03 replay: ablations A3 and A4 change no trace on
these 12 development plans. It is a reported null, not a defect.

## 8. E05b: agent-generated plan coverage

- **Inventory.** There are 16 E1P-F candidates:
  - 5 ELIGIBLE (inspection-01/02, counting-00/02/03), all evaluated by E05b;
  - 11 not evaluated: 1 INVALID and 10 NOT_CONDITIONAL. No frozen scheduling model was admitted for
    them, and the reason is recorded per candidate.
- **Agent-generated plans** (class APPROXIMATE_MODEL_ONLY): the solver's optimum is optimal for the
  approximate declared model only, recorded as `model_optimum_status =
  OPTIMAL_FOR_APPROXIMATE_MODEL_ONLY`. No certified exact value is claimed. Each record also states:
  - the perfect-information (clairvoyant) reference;
  - the relaxation lower bound;
  - the necessary (worst-case mandatory) and sufficient (union) budget;
  - the unsupported assumptions.

  The per-plan artifacts are in `main/E05b_agent_grounded_reference/references/<plan>.json`.
- **Controlled plans:** 12, all OPTIMAL inside FINITE_CAPACITY_NECESSARY_BOUNDS_SUPPORTED.
- **Separation.** The two populations are in separate tables (`E05b_agent_grounded_reference`
  for controlled plans, `E05b_agent_generated_reference` for agent plans) and are never pooled.
- **Verification.** Exact references are verified by replaying the optimal start table through
  `causal_capacity.verify_policy`, and `certificate_available: false` is stated. No standalone
  certificate exists.
- **Full runner.** E05b covers the agent plans automatically in the main-full runner.

Reanalysis v2 values (`main/E05b_agent_grounded_reference/`):

| Population | Rows | Exact (certified scope) | Model optimum only | B7 at the (model) optimum | Checks failed |
|---|---:|---:|---:|---:|---:|
| Controlled | 12 | 12 OPTIMAL | 0 | 10 (2 plans: B7 0.837 s above the optimum) | 0 |
| Agent-generated | 5 | 0 | 5 (OPTIMAL_FOR_APPROXIMATE_MODEL_ONLY) | 5 | 0 |

- **Agent-generated plans.** Each one equals its perfect-information reference and lower bound
  (3.224 s): every plan has 2 actions, and its necessary and sufficient budgets are equal (2).
- **Interpretation.** The agent-generated plans offer no scheduling headroom; this is a property of
  the plans, reported as found.
- **Artifacts.** There are 17 per-plan artifacts in `references/`.

## 9. E06: expanded analysis coverage

- **Coverage.** E06 now analyses 11 of the 12 requested populations: E01, E01P, E01F, E02L, E03L,
  E04L, E08L, E02, E03, E04 and E08. E13L is absent from a main run and is listed as missing. E06
  runs after every other experiment.
- **Rows.** One row per (experiment, execution mode, method), with three denominators: all
  attempted, declared plans, and mathematically supported.
- **Small-run values for B7:**
  - adapter invoked: 100% of fixed-plan runs;
  - natural E01: 0% (no plan declared), E01P: 8.3% (1 of 12 declared a plan);
  - latest-start deduction generated: 100% of fixed-plan runs;
  - meaningful intervention (a dispatch decision changed, a forced acquisition, or a reservation
    change):

    | Experiment | Meaningful intervention |
    |---|---:|
    | E02L | 50% |
    | E03L | 50% |
    | E04L | 29% |
    | E08L | 25% |
    | E01F | 0% |
  - capacity-conditioned strengthening: 0% everywhere;
  - starvation: 0% for B7 and B6R.
- **Interpretation.** Adapter invocation is reported as activity, not as evidence of a benefit.

**Mechanism attribution, B7 vs B6R** (`reanalysis/divergence.json`; six levels from the stored
traces, as matched configurations with the level true):

| Experiment | Matched | Deductions differ | Priority values differ | Planned order differs | Action sets differ | Launch times differ (> 100 ms) | Outcomes differ |
|---|---:|---:|---:|---:|---:|---:|---:|
| E01F | 5 | 1 | 0 | 0 | 0 | 0 | 0 |
| E02L | 12 | 3 | 2 | 0 | 0 | 5 | 0 |
| E04L | 24 | 9 | 3 | 1 | 1 | 9 | 0 |
| E08L | 8 | 4 | 3 | 3 | 0 | 2 | 0 |

- E03L's B7 (A0) and B6R arms are identical reuses of E02L.
- The first different dispatch decision is attributed to:
  - E08L: information priority (3);
  - E04L: generic greedy speculation (1).
- B7's internal deductions and priorities differ from B6R's, and sometimes so do its launch
  times. They never change an outcome in this pilot.

## 10. Corrected execution accounting

Provenance rule: records = executed in this run + reused (`reused_from`) + blocked/NOT_APPLICABLE.

| Quantity | Value |
|---|---:|
| Planned configurations (`planned_rollouts.jsonl`) | 1,258 |
| Distinct rollout fingerprints | 878 |
| Executed in the run | **858** (monitor: 974) |
| Reused, cross-experiment | 308 (E03 56, E03L 48, E04 136, E04L 68) |
| Reused, within-experiment | 40 (E04) |
| Reused, total | **348** (monitor: 232) |
| Blocked / NOT_APPLICABLE | 52 (E08L 40 dedicated-A4, E01P 12 B6R) |
| Executed with a failed / partial outcome | 99 |
| Infrastructure-invalid | 0 |
| Tool requests (executed fixed-plan runs) | 3,408 |
| Natural agent model requests (B3/B6/B7; B1 recovered separately) | 1,087 |
| Final-answer model calls | 295 |

- **Discrepancy.** The monitor's extra 116 "executed" configurations are the cross-experiment
  reuses performed inside replica workers (D4).
- **Identity.** 1,258 = 858 + 348 + 52 holds.
- **Completion vs success.** A 100% progress bar means every configuration reached a terminal
  disposition. The campaign disposition (§2 D11) states whether the audit passed.

## 11. Replay fidelity findings

- **Reconciliation.** The 136 physical/replay pairs reconcile exactly with the eligible population:
  - E02L: 84 executed;
  - E04L: 52 executed;
  - excluded: 68 E04L duplicates (reuses of E02L executions), with the reason recorded.
- **Decomposition** (median absolute percentage error of evidence-ready time; diagnostics; nothing
  fitted to the test observations):

  | Replay | MdAPE |
  |---|---:|
  | Prospective (declared world distribution + frozen estimates) | 0.999 |
  | Outcome-conditioned (realized world + frozen estimates; 102 pairs with a known world) | 0.803 |
  | Retrospective (realized world + measured durations) | 0.036 |

- **Per-tool measured/estimated duration** (median; p10–p90):

  | Tool | Median | p10–p90 | n |
  |---|---:|---|---:|
  | Depth | 0.15 | 0.06–0.46 | 88 |
  | Grounding | 0.67 | 0.11–1.33 | 167 |
  | OCR | 0.81 | 0.15–1.01 | 47 |
  | Zoom | 0.87 | 0.19–1.80 | 214 |

- **Interpretation.**
  - **Duration model.** Most of the prospective error comes from the duration model, mainly depth
    on crops (the declared whole-image approximation).
  - **World sampling** accounts for the rest.
  - **Replay mechanics** reproduce the execution well (3.6%).
  - The prospective and retrospective analyses stay separate. No implementation defect was found,
    so the negative prospective finding is preserved.

## 12. Deadline pressure (modeled vs realized; retrospective)

- **Ratio range.** Evidence-ready / deadline ranges from 0.056 to 1.95 across physical records.
- **E02L, B3/B6R/B7.**
  - 6 of 12 plans are model-binding (speculation required under the robust model). Of these, 3
    realized < 50% of the deadline and 3 realized 50–90%.
  - 6 plans are waiting-sufficient and timing-insensitive.
  - No completed run missed the deadline, so the physical deadlines were rarely binding. This is
    one plausible reason why the deductions show little practical effect.
- **Clock compatibility.** 0 issues: deadline and evidence-ready share the rollout-start origin,
  and completion = evidence-ready + coordination.
- **Deadline-level order (reported, not changed).** TIGHT (1.05 × T_opt) exceeds MODERATE (the
  midpoint between T_opt and T_wait) whenever T_wait − T_opt is small. This affects:
  - 8 of the 12 controlled plans;
  - all 5 agent plans;
  - 2 of the 8 contention plans. The frozen
  deadlines were not recalibrated, and the realized classification is not used to change any
  population.

## 13. Remaining scientific limitations

- **PILOT and scale.** Development split, small samples (12 controlled plans and 5 eligible agent
  plans). Nothing is confirmatory.
- **B7 vs B6R.**
  - Indistinguishable on P1–P3 in this pilot. P1 is degenerate: no discordant pair.
  - The demonstrated practical effect is future-budget reservation (B6R/B6DR vs B6/B6D).
  - Structural deductions and information priority show no outcome effect here.
- **E1P-F.** Eligibility is 31% (5/16), with 0 spatial and 0 multi-image plans. Every eligible plan
  has 2 actions, so the factorial effects are 0 there. FULL will likely fall short of 96 eligible
  plans.
- **Natural agents** rarely declare plans: E01P 1/12, E01 0/12.
- **Replay latency** is model-level evidence only, because prospective fidelity is weak.
- **A3/A4** do not change replay traces on these plans.
- **Deadlines** rarely bind physically.
- **Deadline-level order** is not monotone on these plans.

## 14. Full-campaign readiness

- **Replicas.** A (Qwen GPU 2, tools GPU 3) and B (Qwen GPU 0, tools GPU 1) are both healthy and
  unchanged. No service was started or stopped, and no model was downloaded.
- **E0 profile.** `e00-dev-20261206-r2`, fingerprint 392f35a5feac, architecture
  `shared_tool_gpu_v1`, comparable on both replicas. Reconstructing the populations from it
  reproduces every plan id of the small run (0 missing).
- **Population separation.** FULL uses the test split (offset 0) and the small run the development
  split (offset 60). They are disjoint (existing test).
- **Frozen items unchanged** (byte-identical to the small run's `source_identity.json`):
  - primary endpoints (`common.yaml statistics.primary_endpoints`) and deadlines;
  - B7 (`policies.py`) and `phase4_adapter.py`;
  - `investigations.py`, `replay.py`, `workloads.py` and `agent_plans.py`.

  `answering.py` changed only in the joint-success branch (D10).
- **Previews** (plan-only, 2026-12-07; no E1P-F plan generated, nothing executed):

  | Campaign | New (reused) | Blocked |
  |---|---|---|
  | Main FULL | 5,099 (1,260), plus E01F ≤ 672 after plan generation | E08L 60 dedicated-A4 NOT_APPLICABLE, E01P 24 B6R NOT_APPLICABLE, E01F 7 MISSING_DEPENDENCY until the manifest is frozen |
  | Essential supplementary FULL | 6,010 (E13L 144 physical) | 128 NOT_APPLICABLE ablation/robustness arms |
  | Complete supplementary FULL | 6,736 | additionally E09 360 second-backbone; E10b/E12/E13b optional |

  Model calls are now itemized: E02L 224, E03L 352, E04L 320 and E08L 60 final-answer calls; E01
  480 and E01P 72 natural rollouts (at least 1 call each); E1P-F planner calls (144) are counted in
  the plan-generation stage.
- **Execution order.**
  - Physical and natural chain: E01F, E02L, E03L, E04L, E05b, E01, E08L, E01P.
  - CPU replay runs concurrently.
  - E02F runs after the chain; E06 runs after everything.
  - Reports, then the strict audit, then the disposition.
- **Other properties.**
  - Freeze enforcement and resume compatibility are unchanged (existing tests).
  - Reuse is outcome-independent.
  - A failed strict audit exits 1 and is marked AUDIT_FAILED.
- **Estimated wall time** (rates measured in the pilot):

  | Campaign | Wall time |
  |---|---|
  | Main FULL | 8 – 12 h |
  | Essential supplementary FULL | 40 min – 1 h 10 min |
  | Complete supplementary FULL | 8 h 45 min – 12 h 15 min |

  See `FINAL_COPY_PASTE_COMMANDS.md` §K.
- **Implementation blockers:** none.
- **Authorizations still required (not blockers):** E9's second backbone, E10b search and the
  LLM judge.

## 15. Exact execution commands

See `docs/icaps2027/agentic_experiments/FINAL_COPY_PASTE_COMMANDS.md`: Sections F (wrappers and
essential supplementary), G (resume), H (reports and audit), J (monitoring), K (run times) and L
(reanalysis).

```bash
cd ~/BITE-harness && source .venv/bin/activate && source scripts/env.sh
# reanalysis of the small campaign (already done as v2; a new version needs a new --version)
python -m openvlharness.parsec_vl.agentic.reanalysis --parent main-small-20261207-010840 --version v2
python scripts/parsec_vl/experiments/audit_results.py --run-dir outputs/parsec_vl/icaps2027-agentic-experiments/main-small-20261207-010840-reanalysis-v2 --strict
# confirmatory main campaign (preview first, then execute)
scripts/parsec_vl/experiments/launchers/run_main_full.sh
scripts/parsec_vl/experiments/launchers/run_main_full.sh --execute --profile outputs/parsec_vl/icaps2027-agentic-experiments/e00-dev-20261206-r2/main/E00_system_profile/duration_estimates.json
# essential supplementary, after the main full run
scripts/parsec_vl/experiments/launchers/run_supplementary_full.sh --essential --execute --main-run main-full-<stamp>
# resume and monitor
scripts/parsec_vl/experiments/launchers/run_main_full.sh --execute --resume --run-id main-full-<stamp>
python -m openvlharness.parsec_vl.agentic.monitor main-full-<stamp>
```
