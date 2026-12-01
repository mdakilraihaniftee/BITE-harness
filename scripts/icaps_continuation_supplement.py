#!/usr/bin/env python3
"""Historical compatibility audit, actual Further E5 fixtures and planning microbenchmark."""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from pathlib import Path
from statistics import mean, median
from time import perf_counter
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.multi_agent.budget import BudgetManager
from openvlharness.parsec_vl.controller import FURTHER_PLANNING, PlanExecutor, PlanningConfig
from openvlharness.parsec_vl.fixture import SIGN_TEXT, TASK, FixtureOCRClient
from openvlharness.parsec_vl.harness import PlanController, ToolScheduling, attach_plan_mode
from openvlharness.parsec_vl.montecarlo import PlanEvaluator
from openvlharness.parsec_vl.research.continuation_fixture import POOLS, _actors, fixture_specs, single_fallback
from openvlharness.parsec_vl.research.experiments import digest, save
from openvlharness.parsec_vl.research.instances import decode
from openvlharness.parsec_vl.research.policies import production_components
from openvlharness.parsec_vl.research.reference import Reference
from openvlharness.parsec_vl.research.reporting import load_verified
from openvlharness.parsec_vl.resources import BudgetAdapter, ResourcePools
from openvlharness.parsec_vl.scheduler import Scheduler


def historical(previous, output):
    import json

    exact = load_verified(previous)["results"]
    instances = {item.name: item for item in decode(json.loads((previous / "manifest.json").read_bytes()))}
    mapping = []
    for row in exact:
        if row["policies"]["lead_only_projection"]["completion"] == 1:
            continue
        case = instances[row["name"]]
        cross_actor = [(case.operations[parent].name, op.name) for op in case.operations
                       for parent in op.dependencies if case.operations[parent].actor != op.actor]
        mapping.append({"case": case.name, "family": case.family, "e5_exact_mapping": False,
                        "historical_completion_probability": row["policies"]["lead_only_projection"]["completion"],
                        "e5_mismatch": "a categorical observation selects distinct independently named obligations",
                        "new_contract_graph_mapping": not cross_actor, "cross_actor_dependencies": cross_actor,
                        "translation": ("binary relabel A as ok and B as failed on actor-local graph"
                                        if not cross_actor else "cross-actor data dependencies are unsupported"),
                        "physical_replay": "unmeasured, historical instance has no tool/input/observation semantics"})
    save(output, {"source": str(previous / "results.json"), "rows": mapping})


def further(path, spec):
    delay = spec["delay"]
    actors, events, calls = _actors(path, spec["readable"], True, (delay, 0.045, 0.045))
    agent, _ = actors["left_actor"]
    agent.capabilities["OCR_Tool"].client = (FixtureOCRClient(delay, calls) if spec["readable"]
                                           else FixtureOCRClient(0.045, calls, delay))
    manager = BudgetManager({"tool_calls": 4}, {"left_actor": {"tool_calls": 4}})
    profile = PlanningConfig.for_mode("e5", **FURTHER_PLANNING, plan_selection=False,
                                     heuristic_alternatives=False, cost_weight=0.015,
                                     planning_processes=0, rollouts=150)
    with Scheduler(policy="e2", workers=2, capacities=dict.fromkeys(POOLS.values(), 1),
                   budget=BudgetAdapter(manager), run_id=spec["name"]) as scheduler:
        agent.tool_scheduler = ToolScheduling(scheduler, "left_actor", overrides=POOLS)
        controller = PlanController(scheduler, "left_actor", profile, run_id=spec["name"],
                                    budget=manager, overrides=POOLS)
        attach_plan_mode(agent, controller)
        began = perf_counter()
        result = agent.generate([{"type": "image", "value": str(path / "early.png")}, {"type": "text", "value": TASK}])
        answer_seconds = perf_counter() - began
        scheduler.wait()
        tasks = scheduler.records()
    return {"answer": result["prediction"], "completed": result["prediction"] == SIGN_TEXT,
            "agent_answer_seconds": answer_seconds, "calls": calls, "tasks": tasks, "events": events,
            "physical_span_ms": 1000 * (max(row["end"] for row in calls) - min(row["start"] for row in calls)),
            "ledger": manager.snapshot(), "report": controller.reports}


def fixture_comparison(output):
    rows = []
    for spec in fixture_specs():
        if spec["category"] != "A":
            continue
        repeats = []
        for repeat in range(3):
            arms = {}
            root = output.parent / "supplement-scenes" / spec["name"] / str(repeat)
            engines = (("further_e5", further), ("lookahead", lambda path, case: single_fallback(path, case, "lookahead")))
            for label, run in engines if repeat % 2 == 0 else reversed(engines):
                arms[label] = run(root / label, spec)
            repeats.append(arms)
        rows.append({"case": spec, "repeats": repeats,
                     "mean_ms_saved": mean(r["further_e5"]["physical_span_ms"] - r["lookahead"]["span_seconds"] * 1000
                                           for r in repeats),
                     "mean_calls_saved": mean(len(r["further_e5"]["calls"]) - len(r["lookahead"]["calls"])
                                              for r in repeats)})
    save(output, {"scope": "actual Further E5 fixed lead, same capabilities and explicit tool capacity",
                  "rows": rows,
                  "mean_ms_saved": mean(row["mean_ms_saved"] for row in rows),
                  "mean_calls_saved": mean(row["mean_calls_saved"] for row in rows)})


def planning(previous, output):
    import json

    instances = decode(json.loads((previous / "manifest.json").read_bytes()))
    candidates = [item for item in instances if item.family in {"fallback", "unfavorable"}]
    cases = (candidates[0], max(candidates, key=lambda item: len(item.operations)), candidates[-1])
    rows = []
    for item in cases:
        ref = Reference(item)
        schedule = SimpleNamespace(workers=item.workers,
                                   pools=ResourcePools({f"pool{i}": cap for i, cap in enumerate(item.capacities)}),
                                   speculative_limits={}, necessary_slot_reserve=0)
        for seed in (13, 27, 71):
            for count in (64, 256, 1024):
                for mode in ("heuristic", "sequential", "adaptive_cold", "adaptive_warm"):
                    plan, config, manager, _, runtime, _ = production_components(ref, "further", seed=seed, rollouts=count)
                    processes = 2 if mode.startswith("adaptive") else 0
                    config = replace(config, planning_processes=processes, planning_time_budget=0.20,
                                     random_seed=seed, min_stakes_s=0.08)
                    events = []

                    class AuditedExecutor(PlanExecutor):
                        def _gate(self, choices):
                            if mode in ("heuristic", "sequential"):
                                return mode, {"candidates": len(choices), "reason": "forced study arm"}
                            return super()._gate(choices)

                    evaluator = PlanEvaluator(processes=processes, batch_size=32)
                    try:
                        startup = evaluator.start(warm=True) if mode == "adaptive_warm" else 0
                        impl = AuditedExecutor(schedule, runtime, config, agent_id="actor", budget=manager,
                                               evaluator=evaluator, emit=lambda k, p: events.append((k, p)))
                        impl._planning = {"wall_seconds": 0, "cpu_seconds": 0, "evaluations": 0}
                        from itertools import count as counter

                        impl._decision_ids = counter()
                        impl._decision = {}
                        began = perf_counter()
                        selected = impl._choose_speculation(plan)
                        blocking = (perf_counter() - began) * 1000
                        rows.append({"instance": item.name, "operations": len(item.operations),
                                     "rollouts_limit": count, "seed": seed, "mode": mode, "choice": selected,
                                     "blocking_ms": blocking, "prewarm_ms": startup * 1000,
                                     "events": events, "telemetry": impl._planning})
                    finally:
                        evaluator.shutdown()
    save(output, {"rows": rows, "median_blocking_ms": {mode: median(row["blocking_ms"] for row in rows
                                                                     if row["mode"] == mode)
                                                        for mode in {row["mode"] for row in rows}}})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tier", choices=("historical", "further", "planning"))
    parser.add_argument("--previous", type=Path, default=ROOT / "outputs/parsec_vl/icaps2027/heldout-final")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a new output path to preserve previous evidence")
    if args.tier == "historical":
        historical(args.previous, args.out)
    elif args.tier == "further":
        fixture_comparison(args.out)
    else:
        planning(args.previous, args.out)
    save(args.out.with_suffix(".provenance.json"), {"command": sys.argv,
                                                  "script_sha256": digest(Path(__file__).read_bytes()),
                                                  "raw_sha256": digest(args.out.read_bytes())})
    print(args.out)


if __name__ == "__main__":
    main()
