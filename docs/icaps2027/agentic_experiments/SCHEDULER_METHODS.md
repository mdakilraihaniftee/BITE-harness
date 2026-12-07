# Scheduling methods (baselines B0–B7, refinement controls B6R/B6D/B6DR)

Plan-level policies are defined in `openvlharness/parsec_vl/agentic/policies.py`
(`BASELINES`, `PolicyConfig`). The natural-run mapping is in `natural.py` (`ORCHESTRATED`).

## 1. Definitions

| Id | Name | Conditional plans (`PolicyConfig`) | Natural runs (deployed system) |
|---|---|---|---|
| B0 | Backbone only | — (no plan) | `build_agent` with every capability removed |
| B1 | Original OpenVLHarness | — (no plan) | `bootstrap.build_agent(tool_profile).generate(prompt, dataset=, task_id=)` (single agent) |
| B2 | Multi-agent sequential | `serial=True`, FIFO, no speculation | orchestrator, `tool_scheduler=e0` (sequential FIFO) |
| B3 | Multi-agent parallel (ready actions) | FIFO over ready actions, no speculation | `tool_scheduler=e1` (parallel FIFO) |
| B4 | Critical-path scheduling | `priority=critical_path`, no speculation | `tool_scheduler=e2` |
| B5 | Eager speculation | `speculation=eager` (launch every speculation-safe guarded action when it is physically ready) | `tool_scheduler=e4` (declared plans, fixed-width speculation, S1) |
| B6 | Budget-aware greedy | `speculation=greedy`, critical-path priority; speculation scored by λ·latency − μ·credits under the hard cap | `tool_scheduler=e5` (budget-aware selective speculation, S2) |
| B6R | Protected greedy (refinement) | B6 + `budget_reservation=True` (scenario-aware future-budget reservation); nothing else changes | not applicable (no reservation hook in the harness controller); evaluated on frozen plans (E1P-F) |
| B6D | Greedy + deductions (refinement) | B6 + Phase-4 deductions (engine level E), forced acquisitions, infeasibility detection, latest-start priority; no reservation | — |
| B6DR | Controlled full factorial cell | B6D + reservation. B7 − B6DR = information priority only (verified in tests) | — |
| B7 | **PARSEC-VL** | greedy speculation + latest-start priority + information priority + Phase-4 deductions (engine level E) + forced acquisitions + infeasibility detection + future-budget reservation | `tool_scheduler=e5` + runtime-injected `Phase4PlanExecutor` |

Declared weights: λ = 1.0 per second and μ = 0.25 per local credit
(`PlanningConfig.latency_weight` and `cost_weight`, fixed before this study).

B7 is unchanged by the refinement. B3 and B6 are adapted comparators inspired by LLMCompiler-style
ready-set dispatch and Speculative-Actions-style speculation; they are not exact reproductions of
those systems. B6R is a strong protected baseline: it uses the same reservation rule as B7 and was
not tuned to be weaker.

The deductions × reservation factorial (`policies.FACTORIAL`): (off, off) = B6, (off, on) = B6R,
(on, off) = B6D, (on, on) = B6DR. B7 is compared with B6DR separately (information priority). No
interaction sign is assumed.

Every decision epoch records reason codes (`policies.REASON_CODES`: READY_ACTION, LATEST_START,
GREEDY_SPECULATION, EAGER_SPECULATION, FORCED_EARLY_ACQUISITION, RESERVATION_BLOCK,
HARD_BUDGET_BLOCK, RESOURCE_BLOCK, SERIAL_BLOCK, INFEASIBILITY_DETECTED, FALLBACK,
SPECULATION_NOT_PROFITABLE), the priority order, the required future reservation and the
required actions refused by the hard cap. These additions do not change any decision.

## 2. Common contract

* Every policy sees the same `View` (observable state only).
* Speculation candidates are guarded, speculation-safe actions whose guards are unresolved
  and whose inputs are physically ready. Necessary candidates are ready actions whose guards
  hold.
* The executors enforce causality, artifact readiness, capacities (pool, global,
  per-worker) and the hard budget identically for every method. A dispatch that would
  violate them is prevented and counted (`invalid_dispatch_prevented`).
* Credits are charged per committed attempt. Failed attempts stay charged. A retry is a new
  attempt.

## 3. Which methods appear where

From `configs/parsec_vl/experiments/baselines.yaml` (refinement 2026-12-06):

| Experiment | Methods |
|---|---|
| E1 | B1, B3, B6, B7 (optional: B0, B2, B4) |
| E1P-L (E01P) | B3, B6, B6R, B7 (B6R recorded NOT_APPLICABLE: no reservation hook in the live harness controller) |
| E1P-F (E01F) | B3, B5, B6, B6R, B6D, B6DR, B7 on identical frozen agent plans |
| E2 | B2, B3, B5, B6, B6R, B6D, B6DR, B7 |
| E2L | B3, B5, B6, B6R, B6D, B6DR, B7 |
| E3 / E3L | A0–A6 ablations of B7, plus the factorial cells B6, B6R, B6D, B6DR |
| E4, E4b | B3, B5, B6, B6R, B7 |
| E5b | B2, B3, B4, B6, B6R, B7 (against exact optimum and lower bounds) |
| E7 | B3, B7 |
| E8 / E8L | B3, B6, B6R, A4, B7 |
| E9, E10, E10b, E13b | B1, B3, B7 |
| E11, E13, E13L | B3, B6, B6R, B7 |
| E12 | adapted comparators (LLMCompiler-style → B3 semantics; speculative-actions-style → B5 semantics), B7; OctoTools and VisualSketchpad recorded as `UNSUPPORTED_MODEL` (frameworks not installed; no output fabricated) |

## 4. Known behavioural facts verified in tests

* On a witness plan with a binding deadline, B7 force-dispatches the slow observation `k`
  at t = 0. A4 (engine level B) identifies it one epoch later, and B6 misses the deadline.
  The test asserts the decision-timing difference. In deterministic replay, A4's final
  outcome can equal A0's; that is reported honestly, not hidden.
* Without a deadline, nothing is forced.
* If the adapter raises or the plan is outside its scope, B7 falls back to B6 decisions and
  records the fallback.
* Policies are deterministic for a fixed seed and configuration.
* On the starvation witness (tests), B6 spends the budget on a speculative branch and is then
  refused a required action (BUDGET_EXHAUSTED, attribution STARVATION), while B6R completes.
