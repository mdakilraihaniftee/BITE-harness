#!/usr/bin/env python3
"""Run matched BICAS-VL scheduling methods on one frozen benchmark plan and operating point."""

import argparse
import json
import os
from copy import deepcopy
from pathlib import Path
from uuid import uuid4

from run_studio_bicas_task import DEFAULT_CAMPAIGN, NATIVE_REVISION, ROOT, enter_native_checkout

PRIMARY = ("B3", "B6R", "B7", "B8", "B9", "B9-EarlyCommit")
ELICITED = ("B3", "B7", "B8", "B9", "B9-EarlyCommit")
MODELED = ("B9-ReleaseOnly", "B9-AdvanceOnly", "B9-TranslateOnly", "VTO-Elastic")
CONDITIONS = ("s0.00", "s0.25", "s0.50", "s0.75", "s0.90", "s1.00", "env1.25")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def plans(campaign, setting):
    if setting == "development":
        plan_dirs = sorted(campaign.glob("native/inventories/main/wave-*/plans"))
    elif setting == "held-out":
        plan_dirs = [campaign / "independent/plans"]
    else:
        plan_dirs = [campaign / "agents/expB/plans"]
    for directory in plan_dirs:
        for entry in read(directory / "index.json")["plans"]:
            path = directory / entry["file"]
            yield path, read(path), directory.parent


def operating_point(directory, setting, plan_id, point):
    if setting == "elicited":
        path = directory / "points/inventory.json"
        manifest = read(path)
        task = next((row for row in manifest["tasks"] if row["plan_id"] == plan_id and row["point"] == point), None)
        if not task or task["disposition"] != "READY":
            raise ValueError(f"{plan_id} {point} has no ready elicited operating point.")
        vectors = {"nominal": task["nominal_s"], "conservative": task["conservative_s"]}
        return task, vectors, manifest, path

    path = directory / "points/operating_points.json"
    row = next(row for row in read(path) if row["plan"] == plan_id)
    limits = row["paired_operating_points"][point]
    if limits["status"] not in ("JOINTLY_FEASIBLE", "NO_IMPROVEMENT_CONTROL") or limits["deadline_s"] is None:
        raise ValueError(f"{plan_id} {point} has no ready operating point ({limits['status']}).")
    return limits, row["vectors"], read(path.with_name("manifest.json")), path


def live_inputs(inv, output):
    from PIL import Image

    from openvlharness.parsec_vl.agentic.live_tools import example_images

    images, task = example_images(inv.source["dataset"], inv.source["row_position"], output / "images")
    if (task["dataset_index"] != str(inv.source["question_id"])
            or task["dataset_revision"] != inv.source["dataset_revision"]):
        raise ValueError("The local dataset revision or question ID differs from the frozen plan.")
    pixels = {}
    for alias, path in images.items():
        with Image.open(path) as image:
            pixels[alias] = image.width * image.height
    return images, pixels


def save_result(path, method, world, result):
    result.pop("_evidence", None)
    with path.open("x", encoding="utf-8") as stream:
        json.dump({"method": method, "world": world, **result}, stream, indent=2, default=str)
        stream.write("\n")
    ready = (result.get("timing") or {}).get("evidence_ready_s")
    credits = (result.get("cost") or {}).get("committed_credits")
    print(f"{method:18} {world:15} {result['status']:10} "
          f"ready={ready} s  credits={credits}  joint={result.get('joint_success_evidence')}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", nargs="?", help="Registered dataset ID, e.g. CountQA")
    parser.add_argument("question_id", nargs="?", help="Stable dataset index, e.g. countqa_0016_q2")
    parser.add_argument("--setting", choices=("development", "held-out", "elicited"), default="development")
    parser.add_argument("--point", choices=("OP1", "OP2"), default="OP1")
    parser.add_argument("--methods", nargs="+", choices=PRIMARY + MODELED)
    parser.add_argument("--condition", choices=CONDITIONS, help="Modeled durations (default: s0.00, nominal)")
    parser.add_argument("--world", type=int, help="Zero-based modeled world (default: all declared worlds)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="List frozen datasets and question IDs")
    mode.add_argument("--inspect-only", action="store_true", help="Print the matched inputs without executing")
    mode.add_argument("--live-tools", action="store_true", help="Run physical tools on PI using the declared plan")
    parser.add_argument("--out", type=Path, help="Fresh output directory (default: outputs/bicas-examples/<unique name>)")
    parser.add_argument("--campaign-dir", type=Path,
                        default=Path(os.getenv("STUDIO_CAMPAIGN_DIR", DEFAULT_CAMPAIGN)))
    args = parser.parse_args()
    campaign = args.campaign_dir.resolve()
    if not args.list and (args.dataset is None or args.question_id is None):
        parser.error("Specify a dataset and question ID, or use --list.")
    if args.live_tools and (args.condition is not None or args.world is not None):
        parser.error("Physical execution observes the world and durations. Use --world and --condition for modeling.")
    methods = tuple(dict.fromkeys(args.methods or (ELICITED if args.setting == "elicited" else PRIMARY)))
    if args.live_tools and not set(methods).issubset(ELICITED if args.setting == "elicited" else PRIMARY):
        parser.error("Choose a physical arm from this setting's frozen protocol.")

    try:
        records = [(path, plan, directory) for path, plan, directory in plans(campaign, args.setting)
                   if args.dataset is None or plan["source"]["dataset"] == args.dataset]
        if args.list:
            print("Dataset\tQuestion ID\tRow\tPlan ID")
            for _, plan, _ in sorted(records, key=lambda item: (item[1]["source"]["dataset"], item[1]["source"]["row_position"])):
                src = plan["source"]
                print(f"{src['dataset']}\t{src['question_id']}\t{src['row_position']}\t{plan['plan_id']}")
            return 0
        matches = [record for record in records if str(record[1]["source"]["question_id"]) == args.question_id]
        if len(matches) != 1:
            raise ValueError(f"Expected one frozen plan for {args.dataset} {args.question_id}. See --list.")
        plan_path, raw_plan, directory = matches[0]
        limits, vectors, manifest, points_path = operating_point(directory, args.setting, raw_plan["plan_id"], args.point)
        condition = args.condition or CONDITIONS[0]
        output = (args.out or ROOT / "outputs/bicas-examples" / f"{raw_plan['plan_id']}-{uuid4().hex[:8]}").resolve()
        if output.is_relative_to(campaign):
            raise ValueError("Choose an output directory outside the frozen campaign.")
        if args.world is not None and not 0 <= args.world < len(raw_plan["worlds"]):
            raise ValueError(f"--world must be between 0 and {len(raw_plan['worlds']) - 1} for this plan.")
        enter_native_checkout(campaign)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    from openvlharness.parsec_vl.agentic.investigations import Investigation, PlanInvalid, validate
    from openvlharness.parsec_vl.agentic.policies import policy_for
    from openvlharness.parsec_vl.agentic.replay import ReplaySettings, run
    from openvlharness.parsec_vl.agentic.world_complete import prepare_common_policy

    inv = Investigation.from_dict(raw_plan)
    try:
        validate(inv)
    except PlanInvalid as exc:
        parser.error(str(exc))
    resources = manifest["resources"]
    receipt = {"execution": "physical_tools" if args.live_tools else "modeled", "setting": args.setting,
               "revision": NATIVE_REVISION, "dataset": args.dataset, "question_id": args.question_id,
               "plan_id": inv.plan_id, "plan_path": str(plan_path), "points_path": str(points_path),
               "point": args.point, "budget": limits["budget"], "deadline_s": limits["deadline_s"],
               "methods": methods, "resources": resources, "timing": manifest["timing"],
               "condition": None if args.live_tools else condition, "world": args.world,
               "worlds": [world.name for world in inv.worlds], "vectors": vectors}
    if args.inspect_only:
        print(json.dumps(receipt, indent=2))
        return 0

    extras = {**manifest["timing"], "nominal_durations_s": vectors["nominal"],
              "witness_durations_s": vectors["conservative"]}
    if args.live_tools:
        from openvlharness.parsec_vl.agentic.live_tools import LiveTools, missing_tools, run_live, service_status

        config = "configs/parsec_vl/experiments/agent_local_tools.yaml"
        if missing := missing_tools(inv, service_status(config)):
            parser.error(f"Tool services are unavailable for: {', '.join(missing)}")
        tools = LiveTools(config)
    else:
        from scripts.parsec_vl.experiments.b9_modeled import conditions

        durations = next(vector for name, vector, _ in conditions({"vectors": vectors}, inv, {"stress"})
                         if name == condition)
        receipt["modeled_durations_s"] = durations

    try:
        output.mkdir(parents=True, exist_ok=False)
        if args.live_tools:
            images, pixels = live_inputs(inv, output)
            extras.update(witness_model=manifest.get("conservative_model", "investigation_calibrated_empirical_p90"),
                          input_pixels=pixels, record_artifact_timing=True)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    settings = ReplaySettings(resources["capacities"], resources["workers"], resources["per_worker"],
                              deadline=limits["deadline_s"], budget_cap=limits["budget"], extra=extras)
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"{args.dataset} {args.question_id} {args.point} · {receipt['execution']}\nOutput: {output}", flush=True)
    for method in methods:
        policy = policy_for(method)
        if args.live_tools:
            result = run_live(inv, policy, settings, tools=tools, images=images)
            save_result(output / f"{method}.json", method, result.get("realized_world") or "unresolved", result)
        else:
            prepared, _ = prepare_common_policy(inv, policy, settings)
            worlds = range(len(inv.worlds)) if args.world is None else (args.world,)
            for world in worlds:
                result = run(inv, policy, settings, world=world, durations=durations,
                             prepared_policy=deepcopy(prepared), capture_observable=True)
                save_result(output / f"{method}-world{world}.json", method, inv.worlds[world].name, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
