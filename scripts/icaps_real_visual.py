#!/usr/bin/env python3
"""Validate or run a bounded real-tool experiment using an authorized tool router."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.agent.agent import MainAgent
from openvlharness.capabilities import grounding, ocr, zoom
from openvlharness.input import normalize_input
from openvlharness.memory.store import MemoryStore
from openvlharness.multi_agent.budget import BudgetManager
from openvlharness.parsec_vl.contingent import ConditionalAction, ConditionalWorld, _validate
from openvlharness.parsec_vl.harness import execute_contingent_plan
from openvlharness.parsec_vl.plans import PlanAction, PlanLimits
from openvlharness.parsec_vl.research.experiments import digest, save
from openvlharness.parsec_vl.resources import BudgetAdapter
from openvlharness.parsec_vl.scheduler import Scheduler
from openvlharness.services.client import ToolClient

TOOLS = {
    "OCR_Tool": (ocr.Capability, "ocr"),
    "Visual_Grounding_Tool": (grounding.Capability, "sam3_segment"),
    "Zoom_In_Tool": (zoom.Capability, "zoom_in_image_by_bbox"),
}
POLICIES = ("legacy", "wait", "lookahead")


def prepare(spec, image_root, client):
    actors = {}
    for actor, references in spec["images"].items():
        images = [image_root / ref for ref in references]
        for image in images:
            if not image.resolve().is_relative_to(image_root.resolve()) or not image.is_file():
                raise ValueError(f"Image must be a local file beneath --image-root: {image}")
        capabilities = {name: cls(backend=backend, client_config={}, client=client)
                        for name, (cls, backend) in TOOLS.items()}
        agent = MainAgent(SimpleNamespace(model="host-declared-no-model"), capabilities, MemoryStore,
                          "", "{user_query}")
        memory = MemoryStore()
        question, _ = normalize_input([{"type": "image", "value": str(image)} for image in images], "")
        memory.start(question)
        actors[actor] = agent, memory
    actions = tuple(
        ConditionalAction(item["actor"], PlanAction(item["id"], item["tool"], item["args"],
                                                    tuple(item.get("dependencies", ())), item.get("expect")),
                          item["estimate_seconds"], tuple(item.get("guards", {}).items()),
                          item.get("speculate", False), item.get("probe", False))
        for item in spec["actions"]
    )
    worlds = tuple(ConditionalWorld(row["weight"], row["outcomes"]) for row in spec["worlds"])
    _validate(actions, worlds, {key: SimpleNamespace(agent=agent, memory=memory)
                               for key, (agent, memory) in actors.items()}, "preflight", PlanLimits())
    return actors, actions, worlds


def execute(spec, image_root, client, policy, *, planning=None):
    actors, actions, worlds = prepare(spec, image_root, client)
    ledger = BudgetManager({"tool_calls": spec["budget"]},
                           {actor: {"tool_calls": cap} for actor, cap in spec["actor_budgets"].items()})
    with Scheduler(policy="e2", workers=spec["workers"], capacities=spec["capacities"],
                   budget=BudgetAdapter(ledger), run_id=spec["name"]) as scheduler:
        result = execute_contingent_plan(scheduler, actors, actions, worlds, policy=policy,
                                         call_penalty=spec["call_penalty_seconds"], overrides=spec["pools"],
                                         planning=planning)
        resource_summary = scheduler.summary()
    return {"policy": policy, "result": asdict(result), "ledger": ledger.snapshot(), "scheduler": resource_summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("validate", "run"))
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--image-root", type=Path, required=True)
    parser.add_argument("--router-url")
    parser.add_argument("--max-calls", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--policies", choices=(*POLICIES, "protected", "rollout"), nargs="+", default=POLICIES)
    parser.add_argument("--rollout-selection", type=Path, help="Use the verified final study pilot configuration")
    parser.add_argument("--publication-selection", type=Path, help="Use the frozen publication policy")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a new output to preserve prior results")
    manifest = json.loads(args.manifest.read_bytes())
    plans = manifest["plans"]
    if manifest["schema"] != 1 or not plans or len({plan["name"] for plan in plans}) != len(plans):
        parser.error("Expected nonempty uniquely named schema-1 plans")
    if len(set(args.policies)) != len(args.policies):
        parser.error("List each policy once")
    planning = None
    if args.publication_selection is not None:
        from dataclasses import replace

        from openvlharness.parsec_vl.conditional_rollout import Planning

        identity = args.publication_selection
        sibling = identity.with_suffix(".sha256")
        if sibling.read_text().split()[0] != digest(identity.read_bytes()):
            parser.error("Publication preregistration checksum differs")
        planning = replace(Planning(**json.loads(identity.read_bytes())["selection"]), seconds=0.025)
    if args.rollout_selection is not None:
        if planning is not None:
            parser.error("Choose one planning manifest")
        from dataclasses import replace

        from openvlharness.parsec_vl.conditional_rollout import Planning
        from openvlharness.parsec_vl.research.final_study import read_selection

        planning = replace(Planning(**read_selection(args.rollout_selection)["planning"]), seconds=0.025)
    maximum = len(args.policies) * sum(plan["budget"] for plan in plans)
    if maximum > args.max_calls:
        parser.error(f"Declared maximum {maximum} exceeds --max-calls")
    if args.mode == "run" and not args.router_url:
        parser.error("Run mode requires an authorized HTTP tool router URL")
    client = ToolClient(args.router_url or "http://127.0.0.1:1", retry=0, timeout_seconds=90)
    for plan in plans:
        prepare(plan, args.image_root, client)
    report = {"mode": args.mode, "manifest_sha256": digest(args.manifest.read_bytes()),
              "declared_max_calls": maximum, "executed_calls": 0, "plans": list(plan["name"] for plan in plans),
              "policies": args.policies, "planning": asdict(planning) if planning is not None else None,
              "activation": "binary predicates on validated actual returned OCR and grounding evidence"}
    save(args.out, report)
    if args.mode == "run":
        report["results"] = []
        for plan in plans:
            for policy in args.policies:
                run = execute(plan, args.image_root, client, policy, planning=planning)
                report["executed_calls"] += run["ledger"]["global"]["tool_calls"]["used"]
                report["results"].append({"plan": plan["name"], **run})
                save(args.out, report)
    print(f"Validated {len(plans)} plans, maximum {maximum} calls, charged {report['executed_calls']}")


if __name__ == "__main__":
    main()
