# System integration

> **Update 2026-12-06 (live-readiness pass).** The environment blockers described below were resolved; see `docs/ICAPS2027_AGENTIC_LIVE_READINESS_REPORT.md` for the current state. Qwen3-VL-8B (:8222, GPU 2, 131072 context), SAM3 (:8086), OCR (:8085) and Depth/Camera (:8087), all on GPU 3, are running and functionally verified (`scripts/parsec_vl/experiments/services.py`). OR-Tools 9.14.6206 is importable from `/tmp/parsec-budgeted-ortools` (`reference.ensure_ortools()`), and all 780 `tests/parsec_vl` tests pass. The principal agent profile is now `configs/parsec_vl/experiments/agent_local_tools.yaml` (no paid search); only E10b uses `paper_tools_no_image_search.yaml`. The service table below ("not reachable") is historical.

This document explains how the experiment framework connects to the existing OpenVLHarness
system, which parts are inherited, and how the final methodology affects actual agent
decisions.

## 1. Inherited functionality (unmodified)

| Function | Inherited component |
|---|---|
| Agent construction and configuration | `openvlharness.bootstrap.load_agent_config`, `build_agent`, `build_capabilities`, `memory_factory` |
| Capability lifecycle for physical tools | capability `prepare(call, memory)` → `run_backend` → `finish`; `openvlharness.contracts.VirtualCall` |
| Image registration and provenance | `memory.register_image(local_image_to_data_url(path), aliases=..., provenance=...)` |
| Tool router (no image search) | `configs/benchmarks/paper_tools_no_image_search.yaml` (router on port 18103 during development) |
| Natural benchmark runs | `scripts/run_studio_dataset_task.py` → run directories with `final_result.json`, `run_state.json`, `inputs/dataset_task.json` |
| Multi-agent orchestration and plan execution | `openvlharness.multi_agent`, `openvlharness.parsec_vl.controller.PlanExecutor` (`tool_scheduler` e0–e5) |
| Official benchmark scoring | `evaluation_kit.dataset.parsec_evaluate.evaluate_runs` and the dataset classes' `evaluate` |
| Final mathematical method | `openvlharness.parsec_vl.research` (frozen; imported, never edited) |

`git status` reports **zero modified tracked files**. All framework code is new and
additive.

## 2. Supported tools

| Tool | Pool (logical capacity) | Backend | Status during implementation |
|---|---|---|---|
| Visual_Grounding_Tool (SAM3) | `gpu_sam3` | http://127.0.0.1:8086 | not reachable |
| OCR_Tool | `gpu_ocr` | http://127.0.0.1:8085 | not reachable |
| Depth_Estimation_Tool | `gpu_depth` | http://127.0.0.1:8087 | not reachable |
| Camera_Trajectory_Tool | `gpu_depth` | http://127.0.0.1:8087 | not reachable |
| Zoom_In_Tool | `cpu_local` | in-router (CPU) | **reachable**; used for the live smoke |
| Python_Coding_Agent_Tool | `cpu_local` | — | not used by the conditional templates |
| Reverse-image search | — | — | **permanently disabled** |
| Text web search (Serper) | — | external | disabled; E10b needs a recorded authorization (cap 1,500) |

`live_tools.service_status()` probes the router, every backend and the model endpoint
read-only. It never starts, stops or reconfigures a service.

## 3. Practical scheduling integration (how the method influences decisions)

### 3.1 Conditional plans (E2, E3, E4, E4b, E7, E8, E11–E13)

`policies.Policy` is the online scheduler. At every decision epoch (time 0 and every
completion event) it receives a `View` that contains only observable state:

* pending, running, done and failed actions, and the start times of running actions;
* observed probe outcomes, the declared worlds still consistent with them (support) and
  their declared weights;
* duration *estimates*, charges, the deadline, the budget cap, committed credits and free
  resource units.

For B7 and its ablations, the policy calls `phase4_adapter.Phase4Adapter.analyze(...)`.
The adapter builds the **residual capacity model** from the `View`: remaining actions,
residual durations for running actions, deadline `D − t`, remaining budget, and declared
pools, global slots and per-worker slots. It then runs the frozen
`research.capacity_conditioned.Engine` (level E by default). It returns:

* `forced`: actions that must launch before the first possible distinction. The policy
  dispatches them early, as information-aware forced acquisitions.
* `latest_start`: necessary latest-start windows. These order dispatch (latest-start
  priority).
* `INFEASIBLE`: a proof that the deadline or budget cannot be met in any support world.
  The policy stops speculative spending.
* proof metadata: engine level, rules used, computation seconds.

These are **necessary** conditions. The adapter never dispatches anything. The executor
re-checks causality, guard resolution, artifact readiness, capacity and the hard budget
before every dispatch. If the adapter is unsupported or fails, the policy falls back to
B6 behaviour, and the fallback is recorded (`fallback.active`, `fallback_epochs`).

Each record logs the interventions in `scheduling`:

* `adapter_calls`, `adapter_seconds`;
* `forced_dispatched`, `deductions_changed_decision`;
* `infeasible_detected`, `first_infeasible`;
* `latest_start_ordered`, `reservation_blocked`, `greedy_rejected`;
* `invalid_dispatch_prevented`;
* `activated`, which is true when a deduction changed a decision, a forced acquisition
  was dispatched, or infeasibility was detected.

The executor (`replay.py` for TRACE_REPLAY, `live_tools.run_live` for FIXED_PLAN_LIVE)
calls the same `Policy` object in both cases. In live mode, every dispatched action
becomes a real `VirtualCall` through `build_capabilities`. Bindings such as `$z1.image`
resolve to actual tool outputs, durations are measured, and probe outcomes come from the
declared `satisfied` rule applied to the real result. **The scheduler never receives
information from the future.** The no-leakage test in `tests/parsec_vl/test_agentic_scheduling.py`
asserts this.

### 3.2 Natural agent runs (E1, E9, E10, E10b, E13b)

B7 in a natural run is the deployed system with `tool_scheduler=e5` plus
`natural.Phase4PlanExecutor`. This subclass of the harness `PlanExecutor` overrides
speculation selection (`_choose_speculation`). It works as follows:

1. Convert the agent's **own declared plan** with `investigations.from_agent_plan`.
   Alternative-branch bindings are renamed so that branches never share action
   identities.
2. Compute reference times and the MODERATE deadline.
3. Call `Phase4Adapter.analyze(t=0, ...)`.
4. Add forced branches within the speculation headroom, and record the decision in
   `decision["speculation"]["phase4"]`.

The executor is injected **at runtime for the duration of a B7 run only**: the context
manager `natural.phase4_plan_executor()` patches `controller.PlanExecutor`, because
`harness.PlanController` imports it at call time. No core file is modified. A unit test
checks that the hook calls the adapter with keyword arguments and obtains
`NO_CONTRADICTION` or `INFEASIBLE`. Natural-run verification is limited to fixture runs,
because the model endpoint was down (see LIMITATIONS).

## 4. Benchmark interfaces

`datasets.py` resolves benchmark ids through the repository's registered dataset classes.
It reads the pinned local TSVs (metadata only; images are materialized per example) and
builds label-sealed public tasks with `build_public_task`. Scoring goes through the
dataset's registered evaluator (see SCORING_PROTOCOL).

## 5. Environment handling

* `.env` values are loaded into `os.environ` with `setdefault` (existing variables win).
* The working directory is set to the repository root for capability construction.
* `ortools` is not installed in any project environment, and nothing was installed. The
  CP-SAT refinement of lower bounds is skipped (`cp_seconds=0`) and the skip is noted in
  every affected certificate.
