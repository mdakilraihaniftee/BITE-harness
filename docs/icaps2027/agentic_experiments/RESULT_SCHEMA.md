# Result schema (`parsec-agentic-v1`)

The definition is in `openvlharness/parsec_vl/agentic/result_schema.py` (JSON Schema,
validated on write and by the audit). Records are written as one JSON line each to
`<run>/<main|supplementary>/<E..>/raw_results.jsonl` with append and fsync. A torn final
line is tolerated on read and reported.

## Required fields

| Field | Meaning |
|---|---|
| `schema` | `parsec-agentic-v1` |
| `experiment`, `run_id`, `run_mode` | identity (`run_mode` ∈ smoke, minor, full) |
| `execution_mode` | LIVE, FIXED_PLAN_LIVE, TRACE_REPLAY, EXACT_REFERENCE, FIXTURE_TEST, RETAINED_EVIDENCE, TRACE_ANALYSIS |
| `rollout_key` | hash of the job key (experiment, example, method, variant, levels, seed, …) |
| `rollout_fingerprint` | hash of everything that determines behaviour (plan, policy behaviour, settings, estimates, seed, mode); excludes labels, so identical behaviour is reused across experiments |
| `population`, `population_kind` | natural_benchmark, controlled_benchmark_grounded, agent_generated, human_diagnostic, retained_mathematical, agent_grounded_model, tool_profile, trace_analysis |
| `dataset`, `dataset_revision`, `question_id`, `plan_id` | example identity (revision = TSV SHA-256) |
| `method`, `variant` | B0–B7; A0–A9 or `-` |
| `backbone`, `model_fingerprint`, `tool_fingerprint`, `scheduler_fingerprint` | configuration identity |
| `workers`, `seed`, `budget_level`, `deadline_level`, `resource_config` | experimental factors |
| `status` | one of the statuses below |
| `final_answer`, `official_score`, `correct` | natural runs only (null otherwise) |
| `timing` | `completion_s`, `evidence_ready_s`, `drain_s`, `deadline_s`, `observation_times`, `measured_durations` (live), `durations_source`, `references` (T_opt, T_wait), scheduler overhead |
| `cost` | credits (committed, necessary, speculative, failed, retry), calls, adopted/unused speculative, cap, `credit_unit` |
| `resources` | capacities, peak occupancy |
| `scheduling` | adapter calls/seconds, forced_dispatched, deductions_changed_decision, infeasible_detected, latest_start_ordered, reservation_blocked, greedy_rejected, invalid_dispatch_prevented, fallback_epochs, engine level, `activated` |
| `fallback` | `{active, reason}` |
| `failure_reason` | text for any non-completed status |
| `trace_path`, `certificate_path` | relative paths to the execution trace / exact-reference certificate |

Optional fields:

* `reused_from` (origin run, experiment and key), `perturbation`, `investigation_id`;
* `family`, `structure`, `realized_world`, `population_category`;
* `evidence_complete`, `budget_respected`, `deadline_met`, `joint_success`,
  `joint_success_basis`;
* `applicability`, `group_id`, `comparator`, `tool`, `repetition`, `row_position`.

## Statuses

* **Completed:** `COMPLETED`, `COMPLETED_INCORRECT`, `COMPLETED_WITH_FALLBACK`.
* **Failed or terminated:** `PARTIAL`, `TIMEOUT`, `BUDGET_EXHAUSTED`, `TOOL_ERROR`,
  `MODEL_ERROR`, `INVALID_PLAN`, `UNSUPPORTED_THEORETICAL_SCOPE`.
* **Blocked** (retried automatically on `--resume`): `MISSING_DEPENDENCY`,
  `AUTHORIZATION_REQUIRED`, `UNSUPPORTED_DATASET`, `UNSUPPORTED_MODEL`,
  `SKIPPED_BY_PRIORITY`, `NOT_EXECUTED`, `NOT_APPLICABLE`.

## Execution traces

`execution_traces/<rollout_key>.json` stores the full timeline. Each launch records:

* action, attempt, start and finish times;
* charge, `depends_on`, `guards`;
* speculative flag, adoption, outcome.

It also stores decisions per epoch and adapter outputs. The audit recomputes budget,
occupancy, causality and timing from these traces.

## Derived per-experiment files

* `results.csv`: latest record per rollout key, flat columns.
* `predictions.jsonl`: natural runs only.
* `failures.jsonl`: every non-completed record with its reason.
* `metrics_by_method.csv`, `metrics_by_dataset.csv`, `paired_comparisons.csv`, `confidence_intervals.json`, `summary.json`.
