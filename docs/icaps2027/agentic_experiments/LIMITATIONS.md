# Limitations

> **Update 2026-12-06 (live-readiness pass).** The environment blockers described below were resolved; see `docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md` for the current state. Qwen3-VL-8B (:8222, GPU 2, 131072 context), SAM3 (:8086), OCR (:8085) and Depth/Camera (:8087), all on GPU 3, are running and functionally verified (`scripts/parsec_vl/experiments/services.py`). OR-Tools 9.14.6206 is importable from `/tmp/parsec-budgeted-ortools` (`reference.ensure_ortools()`), and all 780 `tests/parsec_vl` tests pass. The model-down, Zoom-only and missing-ortools limitations below are historical. The current limitations are listed in §14 of the readiness report.

## 1. Environment and availability (at implementation time)

* **Model endpoint down.** The Qwen3-VL-8B endpoint (:8222) was unreachable. Every natural
  experiment (E1, E9, E10, E10b, E13b) is `IMPLEMENTED_BUT_EXTERNAL_DEPENDENCY_BLOCKED`.
  Natural-run plumbing was verified only with fixture agents, which are never scored.
* **Only the Zoom tool was live.** The SAM3, OCR and Depth/Camera services were not running,
  and the framework never starts services. FIXED_PLAN_LIVE was verified on a CPU Zoom
  diagnostic plan only. GPU tool paths were not exercised live.
* **`ortools` is not installed** in any project environment, and nothing was installed.
  CP-SAT refinement of lower bounds is skipped (`cp_seconds=0`) and noted in each affected
  certificate. Bounds remain valid but may be weaker. In the full repository regression,
  8 tests in the frozen `test_capacity_phase3.py` fail for this reason only.
* **One backbone.** Only `qwen3-vl-8b-instruct` is configured as served
  (`configs/parsec_vl/experiments/models.yaml`), so E9 cannot run until a second backbone is
  provided and its download and serving are authorized.
* **External services.** Search and LLM judges are not authorized. E10b and judge-required
  scoring (FREAK-VQA, the search benchmarks) are gated. Reverse-image search is permanently
  disabled.
* **External frameworks.** OctoTools and VisualSketchpad are not installed. In E12 they are
  `UNSUPPORTED_MODEL`, and LLMCompiler-style and speculative-actions-style strategies are
  *adapted* inside the matched harness, not run from their original code.

## 2. Methodological scope

* **Conditional investigations are controlled workloads.** They are declared templates on
  benchmark examples, not agent-generated plans. They measure scheduling (evidence
  completeness, latency, credits, deadlines), not answer accuracy. Agent-generated plans
  enter only through B7's natural-run hook and E5b's conversion (`from_agent_plan`, which is
  approximate when the agent plan falls outside the exact model's scope).
* **TRACE_REPLAY is a simulation** with development duration estimates. Its latency includes
  scheduler computation time, so methods that compute less can appear microseconds faster.
  Replay results are never reported as live latency.
* **A8 is NOT_APPLICABLE**, because the online scheduler never uses X10 grouping. No fake
  ablation was created.
* **A4 vs A0.** On the witness plan, A4 identifies the forced acquisition one epoch later. In
  deterministic replay the final outcome can be identical. The test asserts the
  decision-timing difference; the outcome equality is reported honestly.
* **The adapter gives necessary conditions only.** Forced acquisitions are proved necessary
  for the *declared* model. If the declared worlds or estimates are wrong, a forced action
  may be wasted. E11 (estimate perturbations, adversarial worlds) measures this cost, and the
  E8 smoke already shows one such extra credit.
* **Natural B7** applies the deductions only at speculation-selection time on the agent's
  declared plan. If the declared plan is outside the adapter's scope, B7 keeps the B6
  choice and records the plan as `UNSUPPORTED` ("fallback to B6 choice"). Turns without a
  declared plan run exactly as B6 (`e5`).

## 3. Smoke evidence

* There are 1–2 plans per experiment, so no smoke number is a paper result. Every report
  carries the PILOT label.
* On the E3 smoke plans (independent_parallel and observation_dependent), only A1 changes
  traces. That is a property of these plans, which offer no speculation opportunity.

## 4. Campaign size

* The planner computes the actual job counts (full main: 1,872 principal configurations,
  before reuse).
* Runtime cannot be estimated yet. There is no GPU tool or model profiling evidence (E0 is
  blocked for those tools), so the planner reports "Runtime estimate: not stated".
* Natural-run model-call counts are not estimable before profiling, because agents decide
  their own calls.
