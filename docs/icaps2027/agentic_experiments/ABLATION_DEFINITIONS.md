# Ablation definitions (A0–A9)

Each ablation is B7 with exactly one component changed (`policies.ABLATIONS`). The change
is a `PolicyConfig` field that the policy or the adapter actually reads; no ablation is a
flag without an effect on execution. The audit compares each ablation's execution traces
with A0's on the same plans and seeds. If no trace differs, the report says "no effect on
this population" (a warning, not a pass).

| Id | Name | Exact component change | Mechanism removed | Principal / supplementary |
|---|---|---|---|---|
| A0 | Full PARSEC-VL | none (identical behaviour to B7; reused from B7 rollouts when the fingerprint matches) | — | principal |
| A1 | No parallel execution | `serial=True` | concurrent tool dispatch | principal |
| A2 | No speculation | `speculation="none"`, `forced_acquisitions=False` | all speculative launches (greedy and forced) | principal |
| A3 | No information-aware acquisition reasoning | `forced_acquisitions=False` | engine-forced acquisitions; latest-start windows and infeasibility detection kept | principal |
| A4 | No capacity-conditioned information reasoning | `engine_level="B"` | capacity-conditioned separation (precedence-only normalized information timing) | principal |
| A5 | No joint completion–cost reasoning | `cost_weight=0.0` | credit term in speculation scoring (hard cap kept) | principal |
| A6 | No critical-path prioritization | `priority="latest_start_fifo"` | critical-path tie-breaking in the priority key | supplementary |
| A7 | No additional feedback propagation | `engine_level="D"` | iterated fixed point, closure and shaving (single pass) | supplementary |
| A8 | Generic scenario grouping (X10) | **NOT_APPLICABLE** | X10 is an offline exact-reference technique; the online scheduler never uses it, so removing it cannot change any online decision | supplementary (recorded as NOT_APPLICABLE) |
| A9 | No future-budget reservation | `budget_reservation=False` | protection of mandatory future expenditure (hard cap kept) | supplementary |

## Activation evidence

Every B7 or ablation record carries `scheduling.activated` and its components:

* `deductions_changed_decision`;
* `forced_dispatched`;
* `infeasible_detected`;
* `reservation_blocked`;
* `latest_start_ordered`.

E3's `PAPER_FINDINGS.md` reports these counts next to the latency and credit effects, so a
null effect can be told apart from an inactive mechanism.

## Verified effects

* **Unit tests:** A1, A2 and A5 change decisions on targeted plans. A4 delays the forced
  acquisition by one epoch. A9 removes reservation blocking.
* **Final smoke population** (2 investigations, TRACE_REPLAY): only A1 changed execution
  traces relative to A0. A2–A5 and A6, A7 and A9 produced identical traces. The audit
  therefore reports "no effect on this population" as a warning. Their microsecond-level
  latency differences come from scheduler computation time, which replay includes in
  wall-clock time. They are not scheduling effects. This is a property of the two smoke
  plans and is not evidence about the minor or full populations.

## Refinement (2026-12-06): deductions × reservation factorial

The single-component ablations above are unchanged. The independent review asked for a clean
two-factor design, because A3 and A9 each remove one component from B7 and cannot separate the
factors' main effects from their interaction. The factorial adds controls built from B6, the
greedy baseline, with no other change (`policies.FACTORIAL`, `FACTORIAL_DEDUCTIONS`):

| Cell | Deductions | Reservation | Method | Exact definition |
|---|---|---|---|---|
| 00 | off | off | B6 | greedy speculation, critical-path priority, hard cap |
| 01 | off | on | B6R | B6 + `budget_reservation=True` |
| 10 | on | off | B6D | B6 + `deductions=True, engine_level="E", forced_acquisitions=True, infeasibility_detection=True, priority="latest_start"` |
| 11 | on | on | B6DR | B6D + `budget_reservation=True` (the controlled full cell) |

* Tests verify that B7 − B6DR is exactly `information_priority`, so B7 itself is unchanged. B7
  is compared with B6DR separately and is not one of the factorial cells.
* The cells run in E1P-F, E2/E2L and E3/E3L on identical plans, budgets, deadlines and
  resources. `factorial_effects` reports both main effects and the interaction for joint
  success (answer-level, physical), evidence completion, unnecessary credits, starvation and
  latency, each with a plan-cluster bootstrap CI.
* No interaction sign is assumed or required. B6R uses exactly B7's reservation rule and is not
  tuned to be weaker. No cell can spend beyond the hard cap.
* A4 (no capacity-conditioned reasoning) is evaluated on the S-CONT contention population
  (E8/E8L). Before execution, the population manifest records whether the A4 engine
  distinction is active on each plan (`a4_model_activation`). A null result on plans where it is
  inactive is reported as inactive, not as a negative finding.
