# Budget and deadline accounting

The configuration is `configs/parsec_vl/experiments/budgets.yaml`. Accounting is done in the
executors (`replay.py`, `live_tools.run_live`) and checked independently in `audit.py`.

> **Correction 2026-12-07: starvation is a causal classification** (`mechanism.budget_refusal_class`).
> A refusal of required work by the hard cap (with an initially feasible budget) is classified
> from the counterfactual "would the realized outcome's mandatory work have been affordable
> without X?":
>
> | Condition | Class |
> |---|---|
> | no unnecessary expenditure | TOOL_FAILURE / retry_exhaustion |
> | affordable without the unnecessary credits, but not without the failed attempts (or there were none) | **STARVATION** |
> | affordable after removing either | **STARVATION_AMBIGUOUS** (recorded, never forced) |
> | unaffordable even without the unnecessary credits | TOOL_FAILURE / retry_exhaustion_despite_unnecessary_expenditure |
>
> - An initially infeasible budget is INITIALLY_INFEASIBLE.
> - An unknown realized outcome with a refusal is OTHER_BLOCKING, flagged ambiguous.
> - The record keeps the counterfactual (`attribution.budget_refusal`).
> - Before the correction, `unnecessary > 0` alone was treated as sufficient.
> - No scheduling decision changed.
>
> **Accounting identity** (`correction_analysis.accounting`, provenance-based): records =
> executed in this run + reused (within-experiment + cross-experiment, identified by
> `reused_from`) + blocked/NOT_APPLICABLE. The progress monitor now uses the same rule: reuse
> performed inside replica workers is counted as reused. A 100% progress bar means every
> configuration reached a terminal disposition, not that it succeeded. The campaign disposition
> (EXECUTION_FINISHED / AUDIT_FAILED / VERIFIED / VERIFIED_WITH_WARNINGS) states whether the strict
> audit passed.

## 1. Credits

* The unit is the **local tool credit**, not billed currency. Each recorded cost states
  `credit_unit`.
* One credit is charged per committed attempt (`tools.charges.default = 1`).
* Failed attempts stay charged. A retry is a new attempt and is charged again.
* Each record's `cost` contains:
  * `committed_credits`, `necessary_credits`, `speculative_credits`;
  * `failed_credits`, `retry_credits`;
  * `calls`, `speculative_calls`;
  * `adopted_speculative`, `unused_speculative`;
  * `budget_cap`.
* **Hard cap:** the executor refuses any dispatch that would exceed the cap
  (`invalid_dispatch_prevented`). If mandatory work cannot be completed within the cap, the
  record is `BUDGET_EXHAUSTED`.

## 2. Budget levels

```
budget = mandatory worst-case charge + fraction × (total charge − mandatory) + offset
TIGHT     fraction 0.0
MODERATE  fraction 0.5
LOOSE     fraction 1.0
```

TIGHT leaves zero slack. When a plan has a failure perturbation (E11 R4), BUDGET_EXHAUSTED is
the correct outcome under the contract. E11 therefore includes **R4b** (the same failure with
a +1 retry allowance) and **R8** (offset −1 below mandatory, an infeasible budget that tests
detection).

## 3. Deadline levels

```
deadline = (T_opt + fraction × (T_wait − T_opt)) × multiplier + slack
TIGHT     fraction 0.0, ×1.05
MODERATE  fraction 0.5, ×1.00
LOOSE     fraction 1.0, ×1.25
```

* `T_opt` is the exact robust optimum of the declared model under *development* estimates.
* `T_wait` is the worst-world non-speculative (B3) time.
* Neither is ever a confirmatory outcome.
* E4 sweeps the budget at the MODERATE deadline; E4b sweeps the deadline at the MODERATE
  budget.

## 4. Future-budget reservation (B7, removed in A9)

B7 refuses speculative spending that would leave less than the mandatory worst-case future
charge in the remaining support (`reservation_blocked`).

## 5. Audit recomputation

For every rollout, `audit.py` recomputes the committed credits from the stored timeline. It
sums the `charge` of every started attempt, including failed ones, and checks:

1. equality with the recorded `committed_credits`;
2. the cap;
3. failed-attempt charging.

A test tampers with one record's credits and asserts that the audit fails.

## 6. Units and calibration (live-readiness pass, 2026-12-06)

| Quantity | Unit | Monetary? |
|---|---|---|
| Conditional budgets (`budget_cap`, `committed_credits`, …) | local tool credit: 1 per committed attempt | **no**, an artificial scheduling resource |
| Natural-run cost (`cost.tool_calls`, `cost.model_requests`, `cost.output_tokens`) | calls, requests, tokens on the local vLLM endpoint | no, local GPU |
| Deadlines (`deadline_s`), evidence-ready time, drain | wall-clock seconds on the physical services (FIXED_PLAN_LIVE) or in the replay clock (TRACE_REPLAY) | no |
| Serper text search (E10b only) | billed API calls | **yes**. Behind a recorded authorization. The earlier 1,500-call cap is **not** renewed, and no search call was made in this pass |
| Open-ended judge (E10b) | local Qwen3-VL-8B requests (`configs/benchmarks/judge_local_qwen.yaml`) | no. This deviates from the upstream GPT-4o judge and must be disclosed |

Calibration uses development data only:

* `T_opt` and `T_wait` are computed from the plan's action estimates.
* With `--estimates-profile`, those estimates are the frozen E0 development profile, made
  of warm median service times measured on development inputs.
* Without a profile, they are the declared priors (`montecarlo.PROBE_PRIORS`).
  FIXED_PLAN_LIVE refuses to run on priors (`MISSING_DEPENDENCY`).
* Neither quantity reads a test optimum or an observed benchmark outcome.

**Limitation.** The pilot profile `e00-pilot-20261206-r1` has one warm sample per tool.
On the live CountQA plan gc-06, grounding took about 9.5 s against a deadline of 4.0 s
calibrated from that profile, so all of B3, B6 and B7 missed the deadline. The full E0
campaign (30 repetitions per tool on development inputs) must replace the pilot profile
before minor or full.

## Refinement (2026-12-06): structural budget anchors, starvation and attribution

**Credit rule** (`workloads.CREDIT_RULE`). Zoom costs 1 credit. GPU perception tools (grounding,
OCR, depth, camera) cost 2. Credits are local units under the one-attempt additive model.

**Anchors per plan** (`workloads.budget_anchors`; written to `population.json` before execution):

| Level | Definition |
|---|---|
| TIGHT | worst-case mandatory charge (the smallest cap that can always complete) |
| Q25 / MODERATE / Q75 | mandatory + round(k·(union − mandatory)/4), k = 1, 2, 3 |
| LOOSE | union charge (every action affordable) |
| INFEASIBLE_CONTROL | mandatory − 1: a separate control population (first 8 plans, E4), with its own denominator, never pooled |

* Replay uses up to five distinct levels. Physical runs use two (TIGHT, MODERATE); the operating
  point is budget TIGHT, deadline MODERATE.
* Integer levels that coincide are executed once and reused; distinct-level counts are reported.
* A plan is budget-sensitive (stratum S-BUD) exactly when union > mandatory. When every world
  requires every action, all levels coincide and the plan is labelled budget-insensitive.
* MODERATE is a calibrated experimental condition, not a proven minimum sufficient budget. No
  certified deadline-conditioned budget bound exists for the finite-capacity models.

**Deadline anchors** (`workloads.deadline_anchors`): T_opt (exact robust optimum), T_wait (B3,
non-speculative), T_clairvoyant (per-world exact optimum, maximum over worlds).

* Each level is classified as CERTIFIED_INFEASIBLE, CERTIFIED_FEASIBLE_MODEL or
  FEASIBILITY_UNRESOLVED. CERTIFIED_FEASIBLE_MODEL is a model-level statement under development
  estimates, not a physical guarantee.
* A plan with T_wait ≈ T_opt is timing-insensitive: deadline levels cannot separate methods on it.
* The evidence-ready, answer-ready and question-to-answer deadlines are recorded separately
  (`timing_answer`). Deadline success in joint success refers to the evidence deadline.

**Failure classes** (`mechanism.outcome_attribution`):

* STARVATION: a required action of the realized outcome was refused by the hard cap after earlier
  committed spending, although the realized mandatory charge fits the cap, **and** the record paid
  at least one unnecessary credit (an action not required in the realized outcome). A refusal
  whose only prior spending was failed attempts of required actions (for example, a failed tool
  call whose retry the cap then refused) is TOOL_FAILURE, not starvation: no scheduling decision
  spent the credit elsewhere. This rule was corrected after development pilot r1, which had
  misclassified such records (`test_failed_attempt_exhaustion_is_not_starvation`).
* INITIALLY_INFEASIBLE: the realized mandatory charge exceeds the cap.
* TOOL_FAILURE, TIMEOUT, INVALID_PLAN, MISSING_ARTIFACT, OTHER_BLOCKING.

**Expenditure attribution**: per record, required credits paid, unnecessary credits (actions not
required in the realized outcome) and failed-attempt credits, computed under the declared plan
model.
