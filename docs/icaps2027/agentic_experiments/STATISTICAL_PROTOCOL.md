# Statistical protocol

The implementation is in `openvlharness/parsec_vl/agentic/statistics.py`. The parameters are
in `configs/parsec_vl/experiments/common.yaml` (statistics).

> **Correction 2026-12-07 (after the SMALL PILOT, `docs/ICAPS2027_AGENTIC_SMALL_RUN_CORRECTIONS.md`).**
> - **Matched unit.** The matched unit is the plan (`unit_key` = plan_id, or dataset and question when
>   there is no plan). Reused records now carry the identity of the record they reuse. Before the
>   fix, a reused record without dataset/question_id split one plan into two unmatched units.
> - **Denominators.** Every attempted configuration enters every analysis. Failed, PARTIAL and
>   TIMEOUT runs keep their recorded outcome (0 on binary measures) and their actual expenditure.
> - **Exclusions.** A configuration is excluded only when it was not attempted (blocked /
>   NOT_APPLICABLE), was infrastructure-invalid (`result_schema.INFRASTRUCTURE_FAILURE_CLASSES`),
>   lacks a matched arm, or the measure is undefined for it. Every exclusion is counted by reason in
>   the result (`exclusions`, `excluded_units`).
> - **Factorial latency** is failure-aware (`factorial_failure_aware_latency`: per-cell completion and
>   failure-aware medians, plus the four simple contrasts). The completed-only latency factorial is
>   kept only as a labelled secondary diagnostic.
> - **McNemar** reports `matched_units` and `degenerate`. Zero discordant pairs is reported as "no
>   evidence of a difference", never as equivalence.
> - **Primary endpoints** report `records`, `matched_units` and `plans_in_population`.
> - The endpoints, methods, budgets and deadlines themselves are unchanged.

## 1. Pairing

Records are paired on `pair_key` = (dataset, question_id, plan_id, budget_level,
deadline_level, resource_config, workers, perturbation, seed). Treatment and control
therefore share the example, every experimental factor, and the seed, so in replay they
share the duration draws and the realized world. If a method has several records for a
pair, their mean is used.

* A pair in which one side has no measurable value is counted as `unmatched` and excluded.
* `completed_only` restricts pairing to completed records. It is used for latency.

## 2. Grouped bootstrap

* **Resampling unit:** the group (dataset, group_id or question_id, plan_id). Seeds and
  grouped benchmark rows (for example HallusionBench figure sets) are never treated as
  independent questions.
* **Statistic:** the mean over groups of the per-group mean paired difference.
* **Procedure:** 10,000 resamples (refinement 2026-12-06; previously 2,000), seed 20261206, 95% percentile interval. This is fully
  reproducible: the same inputs give an identical output, and a test checks it.
* **Reported:** mean and median difference, CI, wins/ties/losses, groups, matched and
  unmatched pairs.
* **Latency speed-up:** for latency only, the geometric-mean and median paired ratio
  (control latency / treatment latency).
* With fewer than 10 groups, a note marks the interval as unreliable pilot evidence.

## 3. Measures

| Measure | Direction | Definition |
|---|---|---|
| `latency_s` | lower is better | `timing.completion_s` (evidence-ready time for conditional plans) |
| `credits` | lower is better | `cost.committed_credits` |
| `tool_calls` | lower is better | `cost.calls` |
| `joint_success` | higher is better | evidence complete ∧ budget respected ∧ deadline met |
| `correct`, `score` | higher is better | natural runs; physical conditional runs with answer generation |
| `joint_success_answer` | higher is better | answer correct ∧ evidence complete ∧ budget respected ∧ evidence deadline met (physical only) |
| `evidence_complete` | higher is better | every required evidence item of the realized outcome collected |
| `unnecessary_credits` | lower is better | paid credits for actions not required in the realized outcome (failed attempts reported separately) |
| `starvation` | lower is better | a required action refused by the hard cap after committed spending, although the realized mandatory charge fits the cap |
| `answer_ready_s` | lower is better | evidence drain + answer generation (physical only) |

## 4. Interpretation rules (applied in PAPER_FINDINGS.md)

* Wins, ties and losses use a strict 1e-9 tolerance. Replay latency **includes scheduler
  computation time**, so a method that computes less (an ablation that skips the adapter,
  or B3 vs B7 when no speculation is useful) can appear microseconds or milliseconds faster.
  Judge such "losses" by the magnitude of the mean difference. They are not scheduling
  effects.
* A non-significant difference is never reported as equivalence.
* Scheduler-active subsets (where `activated` is true) are reported as mechanism evidence,
  never as the population result.
* Replay and fixture outcomes are never reported as live latency.
* Smoke and minor intervals are pilot evidence only.
* Multiple comparisons: the main-paper comparisons are preregistered in
  `reporting.TREATMENT/CONTROLS/MEASURES`. Everything else is exploratory and labelled as such.

## 5. Refinement (2026-12-06): frozen primary endpoints and confirmatory tests

Declared in `common.yaml` (`statistics.primary_endpoints`) and pinned by the freeze
(`refinement_protocol`) before any confirmatory execution:

| Endpoint | Measure | Comparison | Population | Test |
|---|---|---|---|---|
| P1_joint_success | `joint_success_answer` (binary) | B7 vs B6R | E2L physical, stratum S-BUD, operating point (budget TIGHT, deadline MODERATE) | exact McNemar on plan-level pairs |
| P2_unnecessary_expenditure | `unnecessary_credits` | B7 vs B6R | E2L physical, all plans, operating point | plan-cluster bootstrap of the paired mean difference |
| P3_latency | failure-aware evidence-ready latency | B7 vs B6R | E2L physical, all plans, operating point | median paired difference, incomplete runs = +∞, cluster bootstrap |

* **Multiplicity:** Holm across P1–P3 (`statistics.holm`); undefined p-values are reported as
  undefined, never imputed. Everything else is secondary or exploratory.
* **Units:** the plan (agent plan, or plan × configuration for replay). Seeds and repeated
  physical runs (E13L) are nested within a plan and never treated as independent units.
  `mcnemar_exact` refuses inputs with several conditions per unit.
* **Failures:** timeouts and tool failures stay in every denominator; failure-aware latency
  ranks an incomplete run after every complete run. Completed-only latency is reported as a
  secondary analysis only.
* **Factorial:** `factorial_effects` estimates the main effects of deductions and reservation and
  their interaction from the four cells on matched plans, with bootstrap CIs.
* **Replay vs physical:** replay never produces answer correctness. Replay results are
  model-based evidence; the fidelity diagnostic (E2F) reports how closely replay reproduces
  physical executions.
* **Pilot:** results on development identities, or at small scale, are labelled PILOT and are
  never pooled with confirmatory results.
* **Limitations:** with 24 plans per family, a 10-point difference in a binary endpoint may not
  be detectable. The plan-level sample sizes are reported with every interval, and a
  non-significant result is never described as equivalence.
