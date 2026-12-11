"""FIXED_PLAN_LIVE executor: a declared investigation on the physical tool services.

The same ``Policy`` objects used in TRACE_REPLAY make every decision; only the executor
differs. Tool calls go through the harness's own capability layer
(``bootstrap.build_capabilities`` -> capability ``prepare``/``run_backend``/``finish``),
i.e. through the configured tool router to the real backends, with images registered in
an ordinary question ``MemoryStore``. ``run_backend`` runs on worker threads (it does not
touch memory); ``prepare`` and ``finish`` run on the dispatching thread, as in the agent.

Observation outcomes are *measured*: a probe is ``ok`` when its real result satisfies the
action's ``expect`` rule (the harness's ``satisfied`` semantics: detections, text, image),
otherwise ``failed``. The realized world is whichever declared world matches the measured
outcomes; nothing about it is known to the policy before the observation completes.

If any tool required by an investigation has no reachable backend, nothing is executed and
the disposition is ``MISSING_DEPENDENCY`` naming the unreachable services. Mocked tools are
never substituted.
"""

from __future__ import annotations

import os
import threading
import time
import urllib.request
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path
from typing import Any

from .investigations import Investigation, PlanInvalid, validate
from .policies import PolicyConfig, TimedPolicyConfig, View, create_policy
from .replay import ReplaySettings
from .run_identity import REPO

AGENT_CONFIG = "configs/benchmarks/paper_tools_no_image_search.yaml"
# Tool -> environment variable holding its backend URL (None: computed inside the router).
BACKEND_ENV = {"Visual_Grounding_Tool": "SAM3_SERVER_URL", "OCR_Tool": "OCR_SERVER_URL",
               "Depth_Estimation_Tool": "DEPTH_ESTIMATION_SERVER_URL",
               "Camera_Trajectory_Tool": "DEPTH_ESTIMATION_SERVER_URL", "Zoom_In_Tool": None}
LIVE_TOOLS = tuple(BACKEND_ENV)


def _env() -> dict[str, str]:
    values = dict(os.environ)
    path = REPO / ".env"
    if os.environ.get("PARSEC_SPORC") != "1" and path.is_file():
        try:
            from dotenv import dotenv_values

            for k, v in dotenv_values(path).items():
                if v is not None:
                    values.setdefault(k, v)
        except ImportError:
            pass
    return values


def _healthy(url: str, timeout: float = 2.0) -> bool:
    try:
        with urllib.request.urlopen(url.rstrip("/") + "/health", timeout=timeout) as response:  # noqa: S310 - localhost
            return 200 <= response.status < 300
    except Exception:  # noqa: BLE001
        return False


def router_url(agent_config: str = AGENT_CONFIG) -> str | None:
    import yaml

    raw = yaml.safe_load((REPO / agent_config).read_text())
    url = str(raw.get("services", {}).get("client", {}).get("base_url", ""))
    if url.startswith("${"):
        url = _env().get(url.strip("${}"), "")
    return url or None


def service_status(agent_config: str = AGENT_CONFIG) -> dict[str, Any]:
    """Reachability of the router and each backend (read-only health probes; starts nothing)."""
    env = _env()
    router = router_url(agent_config)
    router_ok = bool(router) and _healthy(router)
    tools = {}
    for tool, var in BACKEND_ENV.items():
        if var is None:
            tools[tool] = {"backend": "in-router (CPU)", "reachable": router_ok}
        else:
            url = env.get(var)
            tools[tool] = {"backend": url, "reachable": bool(router_ok and url and _healthy(url))}
    model = env.get("MODEL_BASE_URL")
    model_ok = False
    if model:
        try:
            with urllib.request.urlopen(model.rstrip("/") + "/models", timeout=2.0) as r:  # noqa: S310
                model_ok = r.status == 200
        except Exception:  # noqa: BLE001
            model_ok = False
    return {"router": {"url": router, "reachable": router_ok}, "tools": tools,
            "model": {"url": model, "reachable": model_ok}, "checked_at": time.time()}


def missing_tools(inv: Investigation, status: dict) -> list[str]:
    return sorted({a.tool for a in inv.actions if not status["tools"].get(a.tool, {}).get("reachable")})


class LiveTools:
    """Capability instances + memory factory from the deployment's agent configuration."""

    def __init__(self, agent_config: str = AGENT_CONFIG) -> None:
        from openvlharness.bootstrap import build_capabilities, load_agent_config, memory_factory

        for key, value in _env().items():   # deployment settings from the repository .env (local only)
            os.environ.setdefault(key, value)
        cwd = os.getcwd()
        os.chdir(REPO)
        try:
            self.config = load_agent_config(agent_config)
        finally:
            os.chdir(cwd)
        self.capabilities = build_capabilities(self.config)
        self.memory_factory = memory_factory(self.config["memory"])
        self.agent_config = agent_config

    def new_memory(self, images: dict[str, str]):
        from openvlharness.media import local_image_to_data_url

        memory = self.memory_factory()
        memory.start("fixed-plan live execution")
        for alias, path in images.items():
            memory.register_image(local_image_to_data_url(str(path)), aliases=[alias], provenance="input")
        return memory


def satisfied(expect: str | None, result) -> bool:
    if not getattr(result, "ok", False):
        return False
    data = result.data or {}
    if expect == "text":
        return bool(str(data.get("text") or "").strip())
    if expect == "detections":
        return bool(data.get("boxes_normalized") or data.get("boxes"))
    if expect == "image":
        return bool(data.get("image") or data.get("rendered_image"))
    return True


def _resolve(action, results: dict) -> tuple[dict | None, str | None]:
    args = {k: v for k, v in action.arguments.items()}
    for key, producer, path in action.bindings():
        value = getattr(results.get(producer), "data", None)
        for part in path.split("."):
            if isinstance(value, (list, tuple)) and part.isdigit():
                value = value[int(part)] if int(part) < len(value) else None
            elif isinstance(value, dict):
                value = value.get(part)
            else:
                value = None
        if value in (None, []):
            return None, f"${producer}.{path} produced no value"
        args[key] = [round(float(v), 3) for v in value] if key in ("coords", "bbox") else value
    return args, None


def run_live(inv: Investigation, config: PolicyConfig, settings: ReplaySettings, *, tools: LiveTools,
             images: dict[str, str], per_call_timeout: float = 300.0) -> dict[str, Any]:
    """Execute ``inv`` once on the physical tools under ``config``; returns a replay-shaped result."""
    from openvlharness.contracts import VirtualCall

    from .answering import legal_evidence, render_evidence

    try:
        validate(inv)
    except PlanInvalid as exc:
        return {"status": "INVALID_PLAN", "failure_reason": str(exc)}
    by = inv.by_id()
    memory = tools.new_memory(images)
    policy = create_policy(config, inv, settings)
    timed = isinstance(config, TimedPolicyConfig)
    instrumented = timed or settings.extra.get("record_artifact_timing", False)
    wakeup = None
    status = {a: "pending" for a in by}
    started: dict[str, float] = {}
    finish: dict[str, float] = {}
    attempts = {a: 0 for a in by}
    speculative_launch: dict[str, bool] = {}
    adopted: set[str] = set()
    outcomes: dict[str, str] = {}
    results: dict[str, Any] = {}
    errors: dict[str, str] = {}
    support = list(range(len(inv.worlds)))
    pools = {p: max(1, int(settings.capacities.get(p, 1))) for p in {a.pool for a in by.values()}}
    in_use = {p: 0 for p in pools}
    peak = {p: 0 for p in pools}
    worker_inflight: dict[str, int] = {}
    committed = 0
    charges = {"necessary": 0, "speculative": 0, "retry": 0, "failed": 0}
    timeline: list[dict] = []
    decisions: list[dict] = []
    prevented = 0
    futures: dict = {}
    prepared_of: dict[str, Any] = {}
    lock = threading.Lock()
    began = time.monotonic()
    evidence_ready = None
    scheduler_seconds = 0.0

    def now() -> float:
        return time.monotonic() - began

    def free_slots() -> int:
        return settings.workers - sum(1 for s in status.values() if s == "running")

    def view() -> View:
        return View(now(), inv, dict(status), dict(started), dict(outcomes), list(support), settings.deadline,
                    settings.budget_cap, committed, {p: pools[p] - in_use[p] for p in pools}, free_slots(),
                    dict(worker_inflight), settings.per_worker_cap,
                    settings.extra.get("nominal_durations_s") or {a: by[a].estimate for a in by})

    def needed() -> frozenset | None:
        return inv.required(inv.worlds[support[0]]) if len(support) == 1 else None

    def timed_backend(capability, call, prepared):
        started_at = now()
        try:
            result = capability.run_backend(call, memory, prepared)
        except Exception as exc:  # noqa: BLE001 - keep this attempt charged and report the exception
            result = (None, None, f"{type(exc).__name__}: {exc}"[:300])
        return started_at, now(), result

    def dispatch(aid: str, spec: bool, reason: str) -> bool:
        nonlocal committed, prevented
        a = by[aid]
        legal = (status[aid] == "pending" and all(status[d] == "done" for d in a.depends_on)
                 and in_use[a.pool] < pools[a.pool] and free_slots() > 0
                 and (not settings.per_worker_cap or worker_inflight.get(a.worker, 0) < settings.per_worker_cap)
                 and (settings.budget_cap is None or committed + a.charge <= settings.budget_cap))
        if not legal:
            prevented += 1
            return False
        stop = policy.protected_finish_at(aid) if timed else None
        if stop is not None and now() >= stop:
            prevented += 1
            policy.invalidate("PROTECTED_START_MISSED")
            return False
        args, problem = _resolve(a, results)
        t0 = now()
        status[aid] = "running"
        started[aid] = t0
        attempts[aid] += 1
        in_use[a.pool] += 1
        peak[a.pool] = max(peak[a.pool], in_use[a.pool])
        worker_inflight[a.worker] = worker_inflight.get(a.worker, 0) + 1
        committed += a.charge
        kind = "retry" if attempts[aid] > 1 else ("speculative" if spec else "necessary")
        charges[kind] += a.charge
        speculative_launch[aid] = spec
        call = VirtualCall(f"{inv.plan_id}.{aid}.{attempts[aid]}", a.tool, args or {})
        capability = tools.capabilities[a.tool]
        if instrumented:
            try:
                prepared = capability.prepare(call, memory) if problem is None else None
            except Exception as exc:  # noqa: BLE001 - preparation is a recorded attempt
                prepared = None
                problem = f"{type(exc).__name__}: {exc}"[:300]
        else:
            prepared = capability.prepare(call, memory) if problem is None else None
        timeline.append({"action": aid, "tool": a.tool, "worker": a.worker, "pool": a.pool, "start": round(t0, 6),
                         "finish": None, "speculative": spec, "reason": reason, "attempt": attempts[aid],
                         "probe": a.probe, "charge": a.charge,
                         "depends_on": list(a.depends_on), "guards": [list(g) for g in a.guards]})
        if instrumented:
            aliases = a.arguments.get("image_ids") or [a.arguments.get("image_id")]
            derived = any(isinstance(alias, str) and alias.startswith("$") for alias in aliases)
            timeline[-1].update(credit_committed_s=t0, prepare_finished_s=now(), protected_available_s=stop,
                                input_kind="derived" if derived else "original",
                                input_count=sum(isinstance(alias, str) for alias in aliases) or None,
                                input_pixels=settings.extra.get("input_pixels", {}).get(aliases[0])
                                if len(aliases) == 1 and isinstance(aliases[0], str) and not derived else None)
        if problem is not None or not hasattr(prepared, "args"):
            message = problem or str(getattr(prepared, "error", "prepare failed"))
            result = (call, None, message)
            futures[_done_future((None, now(), result) if instrumented else result)] = aid
            return True
        prepared_of[aid] = (call, prepared)
        future = (pool_exec.submit(timed_backend, capability, call, prepared) if instrumented else
                  pool_exec.submit(capability.run_backend, call, memory, prepared))
        futures[future] = aid
        if instrumented:
            timeline[-1]["submitted_s"] = now()
        return True

    def decide() -> None:
        nonlocal scheduler_seconds, wakeup
        if evidence_ready is not None:
            wakeup = None
            return
        observed = view()
        decision_began = observed.t
        if timed and policy.mode == "UNINITIALIZED":
            policy.prepare(observed, clock=now)
            observed = view()
        d = policy.decide(observed)
        if instrumented:
            decided_at = now()
            d.trace.update(decision_started_s=decision_began, decision_finished_s=decided_at,
                           scheduled_timer_s=wakeup, next_timer_s=d.wakeup,
                           scheduler_seconds=decided_at - decision_began)
        if wakeup is not None and wakeup <= observed.t:
            d.trace["timer_wakeup_delay_s"] = observed.t - wakeup
        wakeup = d.wakeup
        scheduler_seconds += d.trace["scheduler_seconds"]
        verified_batch = timed and policy.witness is not None
        executed = []
        for aid, spec, reason in d.selected:
            if dispatch(aid, spec, reason):
                executed.append(aid)
            elif verified_batch:
                if policy.witness is not None:
                    policy.invalidate("PROTECTED_DISPATCH_REFUSED")
                wakeup = now()
                break
        d.trace["dispatched"] = executed
        decisions.append(d.trace)

    def complete(aid: str, payload, actual_finish: float | None = None) -> None:
        nonlocal support
        a = by[aid]
        t1 = now() if actual_finish is None else actual_finish
        release = policy.protected_finish_at(aid) if timed else None
        finish[aid] = t1
        in_use[a.pool] -= 1
        worker_inflight[a.worker] -= 1
        entry = max(i for i, e in enumerate(timeline) if e["action"] == aid)
        timeline[entry]["finish"] = round(t1, 6)
        if instrumented:
            release_time = now()
            timeline[entry].update(observable_s=release_time, resource_released_s=release_time,
                                   protected_hold_s=max(0.0, release_time - t1))
            if release is not None and t1 > release:
                policy.counters["duration_envelope_violation"] += 1
                policy.invalidate("ARTIFACT_AVAILABILITY_OVERRUN")
        if isinstance(payload, tuple):            # binding/prepare failure
            result, message = None, payload[2]
        else:
            call, prepared = prepared_of[aid]
            result = payload if hasattr(payload, "ok") and not isinstance(payload, dict) else \
                tools.capabilities[a.tool].finish(call, payload, memory, prepared)
            message = None if result.ok else str(result.error)[:300]
        ok = satisfied(a.expect, result) if result is not None else False
        timeline[entry]["ok"] = ok
        if a.probe and result is not None and result.ok:
            # A completed observation: its *measured* outcome selects the world.
            results[aid] = result
            status[aid] = "done"
            outcomes[aid] = "ok" if ok else "failed"
        elif result is not None and result.ok and (ok or a.expect is None):
            results[aid] = result
            status[aid] = "done"
        else:
            charges["failed"] += a.charge
            timeline[entry]["failed"] = True
            errors[aid] = message or "unsatisfied result"
            status[aid] = "pending" if attempts[aid] <= settings.retry_limit else "failed"
            if timed:
                policy.invalidate("RETRY_REQUIRED" if status[aid] == "pending" else "REQUIRED_EVIDENCE_UNAVAILABLE")
        if outcomes:
            compatible = [i for i, w in enumerate(inv.worlds)
                          if all(w.outcomes.get(p) == v for p, v in outcomes.items())]
            support = compatible if timed else compatible or support
        for sid in list(speculative_launch):
            if speculative_launch[sid] and status[sid] == "done" and sid not in adopted:
                if all(outcomes.get(p) == v for p, v in by[sid].guards):
                    adopted.add(sid)
                    if timed:
                        next(e for e in reversed(timeline) if e["action"] == sid)["adopted_s"] = now()

    def accept_evidence() -> None:
        nonlocal evidence_ready
        req = needed()
        if evidence_ready is None and req is not None and all(
                status[x] == "done" and (not speculative_launch.get(x) or x in adopted) for x in req):
            evidence_ready = now()

    def get_timed_result(aid, future, timeout=None):
        try:
            backend_start, response, payload = future.result(timeout=timeout)
        except Exception as exc:  # noqa: BLE001
            backend_start, response, payload = None, now(), (None, None, f"{type(exc).__name__}: {exc}"[:300])
        if isinstance(payload, dict):
            call, prepared = prepared_of[aid]
            try:
                payload = tools.capabilities[by[aid].tool].finish(call, payload, memory, prepared)
            except Exception as exc:  # noqa: BLE001 - invalid artifact is a recorded failure
                payload = (None, None, f"{type(exc).__name__}: {exc}"[:300])
        ready = now()
        entry = next(e for e in reversed(timeline) if e["action"] == aid)
        entry.update(backend_started_s=backend_start, backend_responded_s=response, artifact_ready_s=ready,
                     timing_censored=isinstance(payload, tuple) or getattr(payload, "ok", None) is False)
        return ready, payload

    def timed_loop(deadline_wall: float) -> None:
        held = {}
        events = 0
        while (futures or held or wakeup is not None) and time.monotonic() < deadline_wall:
            events += 1
            if events > settings.max_events:
                policy.invalidate("TIMER_EVENT_LIMIT")
                break
            elapsed = now()
            next_release = min((policy.release_at(aid) or elapsed for aid in held), default=float("inf"))
            next_wake = wakeup if wakeup is not None else float("inf")
            timeout = max(0.0, min(deadline_wall - time.monotonic(), next_release - elapsed,
                                   next_wake - elapsed, per_call_timeout))
            if futures:
                wait(tuple(futures), timeout=timeout, return_when=FIRST_COMPLETED)
                for future in sorted((item for item in futures if item.done()), key=futures.__getitem__):
                    aid = futures.pop(future)
                    held[aid] = get_timed_result(aid, future)
            elif timeout:
                time.sleep(timeout)
            for aid, (finished_at, payload) in sorted(held.items()):
                release = policy.release_at(aid)
                if release is None or release <= now() or isinstance(payload, tuple):
                    complete(aid, payload, finished_at)
                    del held[aid]
            accept_evidence()
            decide()
            if evidence_ready is not None:
                break
        # No further purchases after readiness or the wall limit.
        for aid, (finished_at, payload) in sorted(held.items()):
            complete(aid, payload, finished_at)

    with ThreadPoolExecutor(max_workers=max(1, settings.workers)) as pool_exec:
        decide()
        deadline_wall = began + max(60.0, per_call_timeout * max(1, len(by)))
        if timed:
            timed_loop(deadline_wall)
        else:
            while futures and time.monotonic() < deadline_wall:
                done, _ = wait(list(futures), timeout=per_call_timeout, return_when=FIRST_COMPLETED)
                if not done:
                    break
                for fut in sorted(done, key=lambda f: futures[f]):
                    aid = futures.pop(fut)
                    with lock:
                        if instrumented:
                            available, payload = get_timed_result(aid, fut)
                            complete(aid, payload, available)
                        else:
                            try:
                                payload = fut.result()
                            except Exception as exc:  # noqa: BLE001
                                payload = (None, None, f"{type(exc).__name__}: {exc}"[:300])
                            complete(aid, payload)
                accept_evidence()
                decide()
                if evidence_ready is not None:
                    break
        # Drain in-flight work (speculation is not cancellable on these backends): record it.
        for fut in list(futures):
            aid = futures.pop(fut)
            if instrumented:
                finished_at, payload = get_timed_result(aid, fut, timeout=per_call_timeout)
                complete(aid, payload, finished_at)
            else:
                try:
                    payload = fut.result(timeout=per_call_timeout)
                except Exception as exc:  # noqa: BLE001
                    payload = (None, None, f"{type(exc).__name__}: {exc}"[:300])
                complete(aid, payload)
    drain = now()
    req = needed()
    realized = inv.worlds[support[0]].name if len(support) == 1 else None
    status_label, reason = "COMPLETED", None
    if evidence_ready is None:
        failed = [a for a in by if status[a] == "failed" and (req is None or a in req)]
        if timed and not support:
            status_label, reason = "TOOL_ERROR", "UNSUPPORTED_OBSERVATION_OUTCOME"
        elif failed:
            status_label, reason = "TOOL_ERROR", "; ".join(f"{a}: {errors.get(a)}" for a in failed)[:500]
        elif time.monotonic() >= began + max(60.0, per_call_timeout * max(1, len(by))):
            status_label, reason = "TIMEOUT", "live investigation exceeded its wall limit"
        else:
            status_label, reason = "PARTIAL", "no admissible action remained" + (
                f"; errors: {errors}" if errors else "")
    spec_launched = [a for a in speculative_launch if any(e["action"] == a and e["speculative"] for e in timeline)]
    unused = [a for a in spec_launched if a not in adopted]
    completion = None if evidence_ready is None else evidence_ready + settings.coordination_seconds
    deadline_met = None if settings.deadline is None or completion is None else completion <= settings.deadline
    budget_ok = settings.budget_cap is None or committed <= settings.budget_cap
    measured = {e["action"] + f"#{e['attempt']}": round((e["finish"] or drain) - e["start"], 6) for e in timeline}
    return {
        "status": status_label, "failure_reason": reason, "realized_world": realized,
        "measured_outcomes": dict(outcomes), "evidence_complete": evidence_ready is not None,
        "timing": {"evidence_ready_s": evidence_ready, "completion_s": completion, "drain_s": round(drain, 6),
                   **({"clock": "monotonic seconds since investigation start",
                       "measurement_contract": "commitment_to_artifact_ready-v1"} if instrumented else {}),
                   "scheduler_seconds": round(scheduler_seconds, 6),
                   "scheduler_time_included_in_wall_clock": True,
                   "coordination_seconds": settings.coordination_seconds,
                   "service_seconds": round(sum(measured.values()), 6), "measured_durations": measured,
                   "observation_times": {e["action"]: [e["start"], e["finish"]] for e in timeline if e["probe"]},
                   "deadline_s": settings.deadline},
        "cost": {"committed_credits": committed, "budget_cap": settings.budget_cap, "calls": len(timeline),
                 "necessary_credits": charges["necessary"], "speculative_credits": charges["speculative"],
                 "retry_credits": charges["retry"], "failed_credits": charges["failed"],
                 "speculative_calls": len(spec_launched), "adopted_speculative": len(adopted),
                 "unused_speculative": len(unused), "unused_speculative_credits": sum(by[a].charge for a in unused),
                 "credit_unit": "local tool credit (not billed currency)"},
        "resources": {"peak_in_use": peak, "capacities": pools, "workers": settings.workers,
                      "per_worker_cap": settings.per_worker_cap,
                      "capacity_violations": sum(1 for p in pools if peak[p] > pools[p])},
        "scheduling": {**policy.summary(), "invalid_dispatch_prevented": prevented},
        "deadline_met": deadline_met, "budget_respected": budget_ok,
        "joint_success_evidence": bool(evidence_ready is not None and budget_ok and deadline_met is not False),
        "timeline": timeline, "decisions": decisions, "tool_errors": errors,
        # Legal adopted evidence for final-answer generation (answering.py). "_evidence" holds the
        # rendered parts (may include image data) and is removed before the record is written.
        "legal_evidence": (legal := legal_evidence(inv, status, speculative_launch, adopted, outcomes)),
        "_evidence": render_evidence(inv, legal, results),
    }


def _done_future(value):
    from concurrent.futures import Future

    fut: Future = Future()
    fut.set_result(value)
    return fut


def zoom_only_diagnostic(image_count: int = 1) -> Investigation:
    """Researcher-authored live-path diagnostic using only the CPU Zoom tool.

    Used to exercise FIXED_PLAN_LIVE end-to-end when GPU services are unavailable.
    It has no conditional structure (all actions mandatory, one world) and is excluded
    from every confirmatory population.
    """
    from .investigations import QUADRANTS, TOOLS, Action, World

    img2 = "input_image_2" if image_count >= 2 else "input_image_1"
    acts = [Action("z1", "Zoom_In_Tool", {"image_id": "input_image_1", "coords": QUADRANTS["top_left"]}, (),
                   "worker_1", False, (), False, 0.064, 1, TOOLS["Zoom_In_Tool"]["pool"], "image"),
            Action("z2", "Zoom_In_Tool", {"image_id": img2, "coords": QUADRANTS["bottom_right"]}, (),
                   "worker_2", False, (), False, 0.064, 1, TOOLS["Zoom_In_Tool"]["pool"], "image"),
            Action("z3", "Zoom_In_Tool", {"image_id": "$z1.image", "coords": QUADRANTS["center"]}, ("z1",),
                   "worker_1", False, (), False, 0.064, 1, TOOLS["Zoom_In_Tool"]["pool"], "image")]
    return Investigation("diagnostic-live-zoom", "diagnostic", "independent_parallel", "human_diagnostic",
                         {"dataset": None}, "Live-path diagnostic (CPU Zoom only).", acts, [World("only", 1, {})],
                         notes="Exercises the physical capability path; not a scientific population.",
                         estimates_source="montecarlo.PROBE_PRIORS (zoom median 0.064 s)")


def example_images(dataset: str, position: int, directory: Path) -> tuple[dict[str, str], dict]:
    """Materialize a benchmark example's images (public projection) -> {input_image_k: path}."""
    from .datasets import public_example

    prompt, meta = public_example(dataset, position, directory)
    paths = [item["value"] for item in prompt if item.get("type") == "image"]
    return {f"input_image_{i + 1}": p for i, p in enumerate(paths)}, meta
