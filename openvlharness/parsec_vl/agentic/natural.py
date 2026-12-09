"""Natural (LIVE) end-to-end execution: E1, E9, E10/E10b.

Each (question, method) is one unmodified run of the deployed system on the original
benchmark input (label-sealed public projection). No tool call is forced, no dependency
is supplied, no hidden outcome is revealed; an agent may answer without tools.

Method -> system configuration (existing switches only):

* B0  backbone only: the single-agent harness with every capability removed;
* B1  original OpenVLHarness: ``bootstrap.build_agent(tool_profile).generate``;
* B2  multi-agent, serial tool dispatch: orchestrator, ``tool_scheduler=e0``;
* B3  multi-agent, ordinary parallel dispatch: ``e1``;
* B4  multi-agent, critical-path dispatch: ``e2``;
* B5  declared plans, fixed-width speculation: ``e4``;
* B6  declared plans, budget-aware selective speculation: ``e5``;
* B7  PARSEC-VL: ``e5`` with the Phase-4 plan executor (``Phase4PlanExecutor``), which
  applies the final method's deductions to the agent's *own* declared plan at
  speculation-selection time (forced acquisitions, infeasibility detection). The
  executor is injected at runtime for the duration of a B7 run only; no core file is
  modified.

If the model endpoint is unreachable the record is ``MISSING_DEPENDENCY`` and nothing
runs. ``FIXTURE_TEST`` uses the repository's scripted fixture agents and is a plumbing
test only: it never produces a scientific result.
"""

from __future__ import annotations

import contextlib
import json
import os
import time
from pathlib import Path
from typing import Any

from . import datasets as ds
from .run_identity import REPO

ORCHESTRATED = {"B2": "e0", "B3": "e1", "B4": "e2", "B5": "e4", "B6": "e5", "B7": "e5"}
METHODS = ("B0", "B1", *ORCHESTRATED)
# E01P plan-enabled evaluation: every method gets the identical plan tool (Execute_Action_Plan)
# and the identical plan-encouraging instruction; only the plan executor differs.
#   B3 -> e3 (declared plans, plan selection, no speculation: S0)
#   B6 -> e5 (S2 budget-aware greedy speculation)
#   B7 -> e5 + Phase-4 plan executor
PLAN_ENABLED = {"B3": "e3", "B6": "e5", "B7": "e5"}
PLAN_ENCOURAGEMENT = (
    "Planning guidance for this task: before calling tools, think about which visual evidence you need. "
    "When the investigation needs two or more tool actions, prefer declaring them together with "
    "Execute_Action_Plan: give every action an id, declare depends_on for actions that need an earlier result, "
    "and, when an action might fail or return an ambiguous result, add an alternative branch that would gather "
    "the same evidence another way. Declare only actions you would actually take; do not guess results. "
    "Use a single tool call when only one action is useful.")


# ------------------------------------------------------------------ B7 natural integration
def profile_estimates(path: str | os.PathLike | None) -> dict[str, Any]:
    """Frozen E0 development medians for the B7 plan executor (empty without a profile).

    Only rows measured by development profiling (``source == development_profile``) are
    used; any other tool falls back to the executor's own duration model. The fingerprint
    is the same one ``suite.Context.estimates`` records, so natural B7 and the conditional
    schedulers can be shown to consume one frozen profile.
    """
    if not path:
        return {"medians": {}, "fingerprint": None, "profile": None}
    from .checkpoints import read_json
    from .run_identity import profile_fingerprint, profile_hardware_error

    data = read_json(Path(path)) or {}
    rows = data.get("estimates") or {}
    if not rows:
        raise ValueError(f"estimates profile {path} has no estimates")
    if error := profile_hardware_error(data):
        raise ValueError(f"{path}: {error}")
    medians = {t: float(r["median_s"]) for t, r in rows.items()
               if r.get("source") == "development_profile" and r.get("median_s")}
    return {"medians": medians, "fingerprint": profile_fingerprint(data), "profile": str(path)}


def _phase4_executor_class(profile: dict[str, Any] | None = None):
    from ..controller import PlanExecutor
    from .investigations import PlanInvalid, deadline_for, from_agent_plan, reference_times
    from .phase4_adapter import Phase4Adapter
    from .policies import COST_WEIGHT  # noqa: F401  (documented weight shared with replay)

    class Phase4PlanExecutor(PlanExecutor):
        """``PlanExecutor`` whose speculation choice is refined by the Phase-4 deductions.

        At selection time (before any action of the plan runs) the declared plan is
        converted to an investigation model (declared prior, never the realized outcome)
        and analyzed under the MODERATE deadline of its own reference times. Alternative
        branches containing an engine-forced acquisition are added to the greedy choice
        (subject to the existing budget headroom rule); if the engine proves the deadline
        infeasible, no extra speculation is purchased. Every decision is recorded.
        """

        CAPACITIES = {"gpu_sam3": 1, "gpu_ocr": 1, "gpu_depth": 1, "cpu_local": 2}
        PROFILE = profile or {"medians": {}, "fingerprint": None, "profile": None}

        def _estimate(self, tool: str) -> tuple[float, str]:
            if tool in self.PROFILE["medians"]:
                return self.PROFILE["medians"][tool], "e0_profile"
            return (self.model.median(tool) if self.model is not None else 1.0), "executor_model"

        def _choose_speculation(self, plan):
            kept = super()._choose_speculation(plan)
            record: dict[str, Any] = {"method": "B7 Phase-4 deductions", "base_choice": list(kept),
                                      "estimates_profile_fingerprint": self.PROFILE["fingerprint"]}
            try:
                raw = {"goal": plan.primary.goal or plan.primary.actions[-1].action_id,
                       "actions": [a.to_dict() for a in plan.primary.actions],
                       "alternatives": [{"actions": [a.to_dict() for a in b.actions]} for b in plan.branches[1:]]}
                sourced = {a.tool: self._estimate(a.tool) for b in plan.branches for a in b.actions}
                estimates = {t: v for t, (v, _) in sourced.items()}
                record["estimates"] = {t: {"seconds": round(v, 4), "source": src} for t, (v, src) in sourced.items()}
                inv = from_agent_plan(raw, investigation_id=f"natural-{plan.plan_id}", estimates=estimates)
                refs = reference_times(inv, capacities=self.CAPACITIES, workers=4, per_worker=2, seconds=5)
                deadline = deadline_for("MODERATE", refs, {"MODERATE": {"fraction": 0.5}})
                out = Phase4Adapter(inv, capacities=self.CAPACITIES, workers=4, per_worker=2).analyze(
                    t=0.0, deadline=deadline, status={a.id: "pending" for a in inv.actions}, started={},
                    support=list(range(len(inv.worlds))), committed=0, budget_cap=None,
                    estimates={a.id: a.estimate for a in inv.actions})
                record.update(status=out["status"], forced=sorted(out.get("forced", [])), deadline_s=deadline)
                if out["status"] == "INFEASIBLE":
                    record["decision"] = "deadline infeasible: no extra speculation"
                elif out.get("forced"):
                    extra = []
                    for i, branch in enumerate(plan.branches):
                        if i == 0 or i in kept or not branch.speculation_safe:
                            continue
                        names = {f"alt{i}_{a.action_id}" for a in branch.actions}
                        if names & set(out["forced"]):
                            remaining = self._remaining_budget()
                            need = len(plan.primary.actions) + sum(len(plan.branches[j].actions) for j in kept)
                            if remaining is None or remaining - need - len(branch.actions) >= 0:
                                extra.append(i)
                    kept = kept + extra
                    record["decision"] = f"forced branches added: {[plan.branches[i].name for i in extra]}"
                    record["changed"] = bool(extra)
            except (PlanInvalid, KeyError, ValueError, TypeError, AttributeError) as exc:
                record.update(status="UNSUPPORTED", reason=f"{type(exc).__name__}: {exc}"[:200],
                              decision="fallback to B6 choice")
            self._decision.setdefault("speculation", {})["phase4"] = record
            return kept

    return Phase4PlanExecutor


@contextlib.contextmanager
def phase4_plan_executor(profile: dict[str, Any] | None = None):
    # ``harness.PlanController`` imports ``controller.PlanExecutor`` at call time, so the
    # module attribute is swapped for the duration of one B7 run (runs are sequential
    # within a process; the original class is always restored).
    from .. import controller

    original = controller.PlanExecutor
    controller.PlanExecutor = _phase4_executor_class(profile)
    try:
        yield
    finally:
        controller.PlanExecutor = original


@contextlib.contextmanager
def plan_encouraged():
    """E01P: append ``PLAN_ENCOURAGEMENT`` to the plan-protocol prompt for one run.

    ``harness.attach_plan_mode`` reads ``harness.PLAN_PROMPT`` at attach time, so the module
    attribute is swapped for the duration of one run (runs are sequential within a process;
    the original is always restored). No answer, label or tool outcome is part of the text.
    """
    from .. import harness

    original = harness.PLAN_PROMPT, harness.SIMPLE_PLAN_PROMPT
    harness.PLAN_PROMPT = f"{original[0]} {PLAN_ENCOURAGEMENT}"
    harness.SIMPLE_PLAN_PROMPT = f"{original[1]} {PLAN_ENCOURAGEMENT}"
    try:
        yield
    finally:
        harness.PLAN_PROMPT, harness.SIMPLE_PLAN_PROMPT = original


def plan_prompt_identity() -> str:
    import hashlib

    from .. import harness

    return hashlib.sha256(f"{harness.PLAN_PROMPT} {PLAN_ENCOURAGEMENT}".encode()).hexdigest()


# ------------------------------------------------------------------ execution
def model_reachable() -> dict:
    from .live_tools import service_status

    status = service_status()
    return {"model": status["model"], "tools": {k: v["reachable"] for k, v in status["tools"].items()},
            "router": status["router"]}


def run_one(example: dict, method: str, out_dir: Path, *, workers: int = 2, fixture: bool = False,
            run_id: str, agent_config: str | None = None, estimates_profile: str | None = None,
            plan_enabled: bool = False) -> dict[str, Any]:
    """One natural rollout; returns a measurement dict (no scoring).

    ``estimates_profile`` (frozen E0 ``duration_estimates.json``) is consumed only by the
    B7 Phase-4 plan executor; the other methods have no hook that reads duration estimates.
    """
    if method not in METHODS:
        raise ValueError(f"unknown natural method {method}")
    if plan_enabled and method not in PLAN_ENABLED:
        raise ValueError(f"plan-enabled evaluation compares {sorted(PLAN_ENABLED)}, not {method}")
    if not fixture and not agent_config:
        # Both runners would otherwise fall back to a profile path that does not exist
        # (BenchmarkSpec has no tool_profile; the studio default is configs/benchmarks/visual_tools.yaml).
        raise ValueError("natural LIVE runs require an explicit agent_config (identical for every method)")
    from .live_tools import _env

    for key, value in _env().items():   # deployment endpoints from the repository .env (local only)
        os.environ.setdefault(key, value)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    began = time.monotonic()
    profile = profile_estimates(estimates_profile) if method == "B7" else None
    if fixture:
        return _fixture_run(example, method, out_dir, run_id=run_id, workers=workers, profile=profile,
                            plan_enabled=plan_enabled)
    if method in ("B0", "B1"):
        return _single_agent(example, method, out_dir, run_id=run_id, agent_config=agent_config, began=began)
    script = _load_studio_runner()
    scheduler = PLAN_ENABLED[method] if plan_enabled else ORCHESTRATED[method]
    argv = ["--dataset", example["dataset"], "--row", str(example["row_position"]), "--num-agents", str(workers),
            "--tool-scheduler", scheduler, "--output-dir", str(out_dir), "--run-id", run_id,
            "--mode", "concurrent"]
    if agent_config:
        argv += ["--agent-config", agent_config]
    with contextlib.ExitStack() as stack:
        if plan_enabled:
            stack.enter_context(plan_encouraged())
        if method == "B7":
            stack.enter_context(phase4_plan_executor(profile))
        code = script.main(argv)
    out = _collect(out_dir / run_id, method, time.monotonic() - began, exit_code=code)
    out["plan_condition"] = "PROMPT_ENABLED" if plan_enabled else "NATURAL"
    out["scheduler_policy"] = scheduler
    return out


def _load_studio_runner():
    import importlib.util

    spec = importlib.util.spec_from_file_location("run_studio_dataset_task", REPO / "scripts" / "run_studio_dataset_task.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _single_agent(example, method, out_dir, *, run_id, agent_config, began) -> dict[str, Any]:
    from openvlharness.bootstrap import build_agent, load_agent_config

    cwd = os.getcwd()
    os.chdir(REPO)
    try:
        config = load_agent_config(agent_config)
        if method == "B0":
            config["capabilities"]["tools"] = {}
        prompt, meta = ds.public_example(example["dataset"], example["row_position"], out_dir / ".images")
        agent = build_agent(config)
        result = agent.generate(prompt, dataset=example["dataset"], task_id=str(meta["dataset_index"]))
    finally:
        os.chdir(cwd)
    elapsed = time.monotonic() - began
    path = out_dir / f"{run_id}.json"
    path.write_text(json.dumps(result, indent=1, default=str))
    usage = single_agent_usage(result)
    prediction = result.get("prediction")
    failed = isinstance(prediction, str) and prediction.startswith("Error:")
    return {"status": "MODEL_ERROR" if failed else "COMPLETED", "final_answer": None if failed else prediction,
            "latency_s": elapsed, "evidence_ready_s": None, "drain_s": elapsed, "agents": 1,
            "tool_calls": usage["tool_calls"], "model_requests": usage["model_requests"],
            "tokens": usage["completion_tokens"], "prompt_tokens": usage["prompt_tokens"],
            "usage_source": usage["source"], "scheduler": None, "trace": str(path), "fallback": None}


def single_agent_usage(result: dict) -> dict[str, Any]:
    """Tool calls, model requests and tokens of an original single-agent (B0/B1) result.

    2026-12-07 correction: the single agent stores its trajectory and token usage under
    ``extra_records`` (``trajectory.chat_history`` turns, ``usage.total``); the previous extraction
    read top-level keys that do not exist and reported 0 tool calls and no tokens for every B1 run.
    Values the result does not expose stay None (unavailable), never 0.
    """
    extra = result.get("extra_records") or {}
    traj = extra.get("trajectory") if isinstance(extra.get("trajectory"), dict) else result.get("trajectory")
    turns = (traj or {}).get("chat_history") if isinstance(traj, dict) else None
    tool_calls = model_requests = None
    if isinstance(turns, list):
        model_requests = sum(1 for t in turns if isinstance(t, dict) and t.get("assistant") is not None)
        tool_calls = sum(len((t.get("assistant") or {}).get("tool_calls") or []) for t in turns if isinstance(t, dict))
    total = ((extra.get("usage") or {}).get("total") or result.get("usage") or {})
    return {"tool_calls": tool_calls, "model_requests": model_requests,
            "completion_tokens": total.get("completion_tokens"), "prompt_tokens": total.get("prompt_tokens"),
            "source": "extra_records (trajectory.chat_history, usage.total)" if extra else "top-level result"}


def _collect(run_dir: Path, method: str, elapsed: float, *, exit_code: int | None) -> dict[str, Any]:
    final = _read(run_dir / "final_result.json") or {}
    state = _read(run_dir / "run_state.json") or {}
    sched = final.get("scheduler") or {}
    budgets = (final.get("budgets") or {}).get("global", {})
    status = state.get("status")
    plans = []
    for path in run_dir.glob("**/events.jsonl"):
        for line in path.read_text().splitlines():
            if '"phase4"' in line or "speculation" in line and "plan" in line:
                try:
                    plans.append(json.loads(line))
                except ValueError:
                    pass
    phase4 = [e for e in plans if "phase4" in json.dumps(e)]
    records = []
    for e in phase4:
        dec = (e.get("payload") or e.get("data") or e).get("decision") if isinstance(e, dict) else None
        rec = ((dec or {}).get("speculation") or {}).get("phase4") if isinstance(dec, dict) else None
        if rec is None:
            text = json.dumps(e)
            i = text.find('"phase4"')
            rec = {"raw": text[i:i + 400]} if i >= 0 else None
        if rec is not None:
            records.append(rec)
    events_text = "".join(p.read_text() for p in run_dir.glob("**/events.jsonl"))
    configured = None
    cfg_path = run_dir / "config.resolved.yaml"
    if cfg_path.is_file():
        import yaml

        def find(node):
            if isinstance(node, dict):
                sched = node.get("scheduler")
                if isinstance(sched, dict) and "policy" in sched:
                    return sched["policy"]
                for v in node.values():
                    hit = find(v)
                    if hit is not None:
                        return hit
            return None
        try:
            configured = find(yaml.safe_load(cfg_path.read_text()))
        except Exception:  # noqa: BLE001
            configured = None
    return {"status": "COMPLETED" if status == "COMPLETED" else ("TIMEOUT" if status == "TIMED_OUT" else "MODEL_ERROR"),
            "final_answer": final.get("final_answer"), "latency_s": elapsed,
            "evidence_ready_s": None, "drain_s": sched.get("makespan"), "agents": (final.get("execution_summary") or {}).get("workers"),
            "tool_calls": (budgets.get("tool_calls") or {}).get("used"),
            "model_requests": (budgets.get("model_requests") or {}).get("used"),
            "tokens": (final.get("cost_summary") or {}).get("generated_tokens"),
            "queue_wait_mean_s": (sched.get("queue_wait") or {}).get("mean"),
            "scheduler_overhead_s": sched.get("scheduler_decision_seconds"),
            "scheduler": {**{k: sched.get(k) for k in ("tasks", "peak_concurrency", "makespan", "status")},
                          "dispatch_order": sched.get("policy"), "configured_policy": configured},
            "phase4_events": len(phase4), "phase4_records": records[:20],
            "declared_plans": events_text.count('"PLAN_SELECTED"'),
            "configured_policy": configured, "trace": str(run_dir), "exit_code": exit_code,
            "fallback": final.get("final_status") if final.get("final_status") not in (None, "answered") else None}


def _read(path: Path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def _fixture_run(example, method, out_dir, *, run_id, workers, profile=None, plan_enabled=False) -> dict[str, Any]:
    """Plumbing test on scripted fixture agents/tools (never a scientific result)."""
    from openvlharness.multi_agent import MultiAgentOrchestrator
    from openvlharness.multi_agent.config import apply_run_options
    from openvlharness.multi_agent.testing import ScriptedAgentBuilder, create_scene, fixture_config

    began = time.monotonic()
    image = create_scene(out_dir / "fixture_scene.png")
    builder = ScriptedAgentBuilder(image)
    config = fixture_config(out_dir, workers=max(1, workers), memory=True, peer=False, mode="concurrent",
                            estimate_updates=False)
    config = apply_run_options(config, tool_scheduler=(PLAN_ENABLED if plan_enabled else ORCHESTRATED).get(method, "off"))
    task = "How many red squares are in the image?"
    with contextlib.ExitStack() as stack:
        if plan_enabled:
            stack.enter_context(plan_encouraged())
        if method == "B7":
            stack.enter_context(phase4_plan_executor(profile))
        orchestrator = MultiAgentOrchestrator(config, factory=builder.factory(), run_id=run_id, output_directory=out_dir)
        orchestrator.run(task, [{"type": "image", "value": str(image)}, {"type": "text", "value": task}])
    result = _collect(orchestrator.run_dir, method, time.monotonic() - began, exit_code=0)
    result["fixture"] = True
    return result


def controlled_plan_run(image: str, task: str, method: str, out_dir: Path, *, run_id: str, agent_config: str,
                        workers: int = 2) -> dict[str, Any]:
    """Hook verification on the REAL agent (Qwen3-VL through the orchestrator, physical tools).

    Not a benchmark rollout: the task text is researcher-written and asks the workers to use a
    declared action plan with an alternative branch, so the plan path (``Execute_Action_Plan``
    -> ``PlanExecutor._choose_speculation``) is reached. Everything else - model, prompts,
    tools, scheduler, budgets - is the deployed configuration. Never scored.
    """
    from openvlharness.multi_agent import MultiAgentOrchestrator, load_multi_agent_config
    from openvlharness.multi_agent.actors import AgentFactory
    from openvlharness.multi_agent.config import apply_run_options

    from .live_tools import _env

    if method not in ("B6", "B7"):
        raise ValueError("controlled plan runs compare B6 (e5) and B7 (e5 + Phase-4 plan executor)")
    for key, value in _env().items():
        os.environ.setdefault(key, value)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cwd = os.getcwd()
    os.chdir(REPO)
    began = time.monotonic()
    try:
        config = apply_run_options(load_multi_agent_config("configs/multi_agent.yaml"), num_agents=workers,
                                   tool_scheduler=ORCHESTRATED[method], mode="concurrent")
        resolved = str((REPO / agent_config).resolve())
        config["coordinator"]["agent_config"] = resolved
        config["workers"]["default"]["agent_config"] = resolved
        for override in config["workers"]["overrides"].values():
            override["agent_config"] = resolved
        context = phase4_plan_executor() if method == "B7" else contextlib.nullcontext()
        with context:
            orchestrator = MultiAgentOrchestrator(config, factory=AgentFactory(exclude_local_coding=True),
                                                  run_id=run_id, output_directory=out_dir)
            orchestrator.run(task, [{"type": "image", "value": str(image)}, {"type": "text", "value": task}])
    finally:
        os.chdir(cwd)
    result = _collect(orchestrator.run_dir, method, time.monotonic() - began, exit_code=0)
    result["controlled_task"] = task
    return result
