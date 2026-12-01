"""Actual scheduler, controller, capability and memory executions with local visual transports."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from time import monotonic

from PIL import Image

from ...input import normalize_input
from ...multi_agent.budget import BudgetManager
from ...multi_agent.visual_fixture import LocalZoomClient, PixelDetectorClient
from ..contingent import ConditionalAction, ConditionalWorld
from ..controller import PlanningConfig
from ..fixture import (
    FALLBACK_PLAN, SIGN_TEXT, TASK, FixtureOCRClient, PlanAgentBuilder, _Timed, create_sign_scene,
)
from ..harness import PlanController, ToolScheduling, attach_plan_mode, execute_contingent_plan
from ..plans import PlanAction
from ..resources import BudgetAdapter
from ..scheduler import Scheduler
from .continuation_cases import progressive
from .reference import FAIL

POOLS = {"OCR_Tool": "ocr", "Visual_Grounding_Tool": "detect", "Zoom_In_Tool": "crop"}
WORLD_VALUES = (("ok", "ok"), ("ok", FAIL), (FAIL, "ok"), (FAIL, FAIL))


def fixture_specs():
    for kind in ("matched", "tight", "artifact"):
        for world in range(4):
            yield {"name": f"v2-fixture-{kind}-{world}", "category": "B", "kind": kind, "world": world}
    for delay in (0.035, 0.095, 0.155):
        for readable in (False, True):
            yield {"name": f"v2-e5-{int(delay * 1000)}-{int(readable)}", "category": "A",
                   "delay": delay, "readable": readable}


def _actors(path, early, late, pace):
    path.mkdir(parents=True, exist_ok=True)
    first = create_sign_scene(path / "early.png", readable=early)
    if late:
        second = create_sign_scene(path / "late.png", readable=True)
    else:
        second = path / "late.png"
        Image.new("RGB", (140, 90), "#14211c").save(second)
    small = create_sign_scene(path / "crop-source.png")
    builder = PlanAgentBuilder(small)
    actors = {}
    events = []
    for actor, initial in (("left_actor", first), ("right_actor", second)):
        agent = builder(None, actor, True)
        agent.capabilities["OCR_Tool"].client = FixtureOCRClient(pace[0] if actor == "left_actor" else 0, builder.log)
        agent.capabilities["Visual_Grounding_Tool"].client = _Timed(PixelDetectorClient(pace[1]), "grounding", builder.log)
        agent.capabilities["Zoom_In_Tool"].client = _Timed(LocalZoomClient(pace[2]), "zoom", builder.log)
        agent.event_sink = lambda kind, payload, actor=actor, **metadata: (
            events.append({"event": kind, "actor": actor, "payload": payload,
                           "time": monotonic(), **metadata}), {"event_id": f"f{len(events)}"})[1]
        memory = agent.memory_factory()
        question, _ = normalize_input([{"type": "image", "value": str(image)} for image in (initial, small)],
                                      agent.system_prompt)
        memory.start(question)
        actors[actor] = (agent, memory)
    return actors, events, builder.log


def extended(path: Path, spec, policy, *, call_penalty=0.015, planning=None, supported_worlds=None, fail_backend=False):
    early, late = WORLD_VALUES[spec["world"]]
    kind = spec["kind"]
    scale = spec.get("scale", 1)
    pace = tuple(scale * value for value in (0.055, 0.130, 0.113))
    actors, events, calls = _actors(path, early == "ok", late == "ok", pace)
    if fail_backend:
        class FailingTransport:
            def execute(self, *args, **kwargs):
                raise RuntimeError("fixture injected transport failure")
        actors["left_actor"][0].capabilities["OCR_Tool"].client = FailingTransport()
    ledger_events = []
    spare = int(kind != "tight")
    limit = (4 if kind == "artifact" else 3) + spare
    actor_caps = {"left_actor": 2 + spare, "right_actor": 2 + spare}
    if kind == "artifact":
        actor_caps = {actor: cap + 1 for actor, cap in actor_caps.items()}
    # Estimates include a fixed local setup allowance for the pixel detector.
    estimates = (0.055 * scale + 0.010, 0.130 * scale + 0.080,
                 0.113 * scale + 0.012, 0.113 * scale + 0.012)
    actions = [
        ConditionalAction("left_actor", PlanAction("early", "OCR_Tool", {"image_id": "input_image_1"},
                                                  expect="text"), estimates[0], probe=True),
        ConditionalAction("right_actor", PlanAction("late", "Visual_Grounding_Tool",
                                                   {"image_id": "input_image_1", "query": "sign"},
                                                   expect="detections"), estimates[1], probe=True),
    ]
    for actor, side, value, estimate in zip(actors, ("left", "right"), ("ok", FAIL), estimates[2:]):
        if kind == "reuse" and side == "right":
            continue
        guards = (("late", "ok"),) if kind == "reuse" else (("early", value), ("late", "ok"))
        crop = PlanAction(side, "Zoom_In_Tool", {"image_id": "input_image_2", "coords": [62, 100, 320, 278]},
                          expect="image")
        actions.append(ConditionalAction(actor, crop, estimate, guards, speculate=kind != "no_speculation"))
        if kind == "artifact":
            ocr = PlanAction(f"{side}_read", "OCR_Tool", {"image_id": f"${side}.image"}, (side,), "text")
            actions.append(ConditionalAction(actor, ocr, 0.02, guards))
        if kind == "reuse":
            for j in range(spec["width"]):
                guard = guards if j == 0 else (*guards, ("early", "ok" if j % 2 else FAIL))
                ocr = PlanAction(f"{side}_reuse_{j}", "OCR_Tool", {"image_id": "$" + side + ".image"}, (side,), "text")
                actions.append(ConditionalAction(actor, ocr, estimates[0], guard))
    if "width" in spec and kind != "reuse":
        for j in range(spec["width"] - 1):
            actor = ("left_actor", "right_actor")[j % 2]
            extra = PlanAction(f"mandatory_{j}", "Zoom_In_Tool",
                               {"image_id": "input_image_2", "coords": [60, 96, 320, 278]}, expect="image")
            actions.append(ConditionalAction(actor, extra, estimates[2], () if j == 0 else (("late", FAIL),)))
    worlds = tuple(ConditionalWorld(weight, dict(zip(("early", "late"), values)))
                   for weight, values in zip((4, 1, 4, 1), WORLD_VALUES))
    if supported_worlds is not None:
        worlds = tuple(worlds[i] for i in supported_worlds)
    if "width" in spec or supported_worlds is not None:
        required = [[a for a in actions if all(w.outcomes[p] == v for p, v in a.guards)] for w in worlds]
        limit = max(map(len, required)) + spare
        actor_caps = {actor: max(sum(a.actor == actor for a in row) for row in required) + spare for actor in actors}
    ledger = BudgetManager({"tool_calls": limit}, {actor: {"tool_calls": cap} for actor, cap in actor_caps.items()},
                           lambda actor, kind, payload, **_: ledger_events.append(
                               {"event": kind, "actor": actor, "payload": payload, "time": monotonic()}))
    capacities = {"ocr": 1, "detect": 1, "crop": spec.get("capacity", 1)}
    with Scheduler(policy="e2", run_id=spec["name"], workers=2 + capacities["crop"], capacities=capacities,
                   budget=BudgetAdapter(ledger)) as scheduler:
        report = execute_contingent_plan(scheduler, actors, actions, worlds, policy=policy,
                                         call_penalty=call_penalty, overrides=POOLS, planning=planning)
        occupied = scheduler.summary()
    published = {actor: sorted(evidence) for actor, evidence in report.evidence.items()}
    bound_text = {actor: {key: value["text"] for key, value in evidence.items() if key.endswith("_read") or "_reuse_" in key}
                  for actor, evidence in report.evidence.items()}
    return {**asdict(report), "evidence": published, "bound_text": bound_text,
            "actor_registries": {actor: list(memory.state.images.registry) for actor, (_, memory) in actors.items()},
            "budget": ledger.snapshot(), "budget_events": ledger_events, "actor_events": events, "calls": calls,
            "scheduler": occupied, "contract": {"actions": [asdict(action) for action in actions],
                                                "worlds": [asdict(world) for world in worlds]},
            "reference_instance": (asdict(progressive(spec["name"], durations=tuple(round(d * 1000) for d in estimates),
                                                       spare=spare)) if kind == "matched" else None),
            "expected": {"early": early, "late": late, "text_if_ocr_branch": SIGN_TEXT},
            "evidence_class": "synthetic fixture transports through production capabilities"}


def single_fallback(path: Path, spec, policy, *, planning=None):
    delay = spec["delay"]
    pace = (delay, 0.045, 0.045)
    actors, events, calls = _actors(path, spec["readable"], True, pace)
    agent, memory = actors["left_actor"]
    agent.capabilities["OCR_Tool"].client = FixtureOCRClient(0.045, calls, delay)
    if spec["readable"]:
        agent.capabilities["OCR_Tool"].client = FixtureOCRClient(delay, calls)
    ledger = BudgetManager({"tool_calls": 4}, {"left_actor": {"tool_calls": 4}})
    scheduling = {"policy": "e2", "run_id": spec["name"], "workers": 2,
                  "capacities": dict.fromkeys(POOLS.values(), 1), "budget": BudgetAdapter(ledger)}
    if policy == "actual_e5":
        profile = PlanningConfig.for_mode("e5", planning_processes=0, rollouts=150)
        with Scheduler(**scheduling) as scheduler:
            agent.tool_scheduler = ToolScheduling(scheduler, "left_actor", overrides=POOLS)
            controller = PlanController(scheduler, "left_actor", profile, run_id=spec["name"],
                                        overrides=POOLS, budget=ledger)
            attach_plan_mode(agent, controller)
            result = agent.generate([{"type": "image", "value": str(path / "early.png")},
                                     {"type": "text", "value": TASK}])
            scheduler.wait()
            tasks = scheduler.records()
        prediction = result["prediction"]
        return {"status": "completed" if prediction == SIGN_TEXT else "failed", "answer": prediction,
                "span_seconds": max((p["end"] for p in calls), default=0) -
                min((p["start"] for p in calls), default=0),
                "calls": calls, "events": events, "tasks": tasks, "budget": ledger.snapshot(),
                "evidence_class": "actual E5 agent loop with synthetic fixture transports"}
    declaration = [FALLBACK_PLAN["actions"][0], *FALLBACK_PLAN["alternatives"][0]["actions"]]
    actions = [
        ConditionalAction("left_actor", PlanAction(row["id"], row["tool"], row["arguments"],
                                                  tuple(row.get("depends_on", [])), row.get("expect")),
                          delay if i == 0 else 0.065, () if i == 0 else (("ocr_full", FAIL),),
                          speculate=i > 0, probe=i == 0)
        for i, row in enumerate(declaration)
    ]
    with Scheduler(**scheduling) as scheduler:
        report = execute_contingent_plan(scheduler, {"left_actor": (agent, memory)}, actions,
                                         (ConditionalWorld(1, {"ocr_full": "ok"}),
                                          ConditionalWorld(1, {"ocr_full": FAIL})),
                                         policy=policy, call_penalty=0.015, overrides=POOLS, planning=planning)
    texts = report.evidence["left_actor"]
    answer = (texts.get("ocr_crop") or texts.get("ocr_full") or {}).get("text")
    return {**asdict(report), "answer": answer, "evidence": sorted(texts), "actor_events": events, "calls": calls,
            "span_seconds": max((p["end"] for p in calls), default=0) - min((p["start"] for p in calls), default=0),
            "budget": ledger.snapshot(), "evidence_class": "new policy with synthetic fixture transports"}
