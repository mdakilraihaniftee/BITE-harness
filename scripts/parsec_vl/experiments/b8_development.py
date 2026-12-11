#!/usr/bin/env python3
"""Run a CPU-only, world-complete B8 study on a frozen development plan index."""

import argparse
import csv
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.checkpoints import (
    atomic_write_json,
    read_json,
)
from openvlharness.parsec_vl.agentic.config import load_config
from openvlharness.parsec_vl.agentic.investigations import (
    Investigation,
    budget_for,
    validate,
)
from openvlharness.parsec_vl.agentic.policies import BASELINES
from openvlharness.parsec_vl.agentic.replay import ReplaySettings
from openvlharness.parsec_vl.agentic.run_identity import REPO, file_sha256
from openvlharness.parsec_vl.agentic.timed_reference import (
    operating_points,
    paired_operating_points,
)
from openvlharness.parsec_vl.agentic.world_complete import evaluate_worlds

METHODS = ("B3", "B6R", "B7", "VTO", "B8", "B8-EarlyCommit", "B8-NoDelayRefine", "B8-NoWait", "B8-LevelB")


def source_provenance():
    module = REPO / "openvlharness/parsec_vl/agentic"
    paths = [Path(__file__).resolve(), *(module / (name + ".py") for name in (
        "commit_late", "investigations", "policies", "replay", "timed_reference", "world_complete"))]
    return {"base_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
            "source_sha256": {str(p.relative_to(REPO)): file_sha256(p) for p in paths}}


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["operating_point"], row["method"]].append(row)
    out = []
    for (point, method), records in sorted(groups.items()):
        feasible = [r for r in records if r["robust_deadline_met"] and r["budget_respected_all_worlds"]]
        out.append({"point": point, "method": method, "plans": len(records), "robust_success": len(feasible),
                    "budget_violations": sum(not r["budget_respected_all_worlds"] for r in records),
                    "mean_paid_credits_on_success": mean(r["expected_paid_credits"] for r in feasible) if feasible else None,
                    "mean_unnecessary_credits_on_success": (
                        mean(r["expected_unnecessary_credits"] for r in feasible) if feasible else None),
                    "dispatch_refusals": sum(w["dispatch_refusals"] for r in records for w in r["worlds"]),
                    "mean_common_policy_construction_s_per_plan": mean(r["policy_construction_s"] for r in records),
                    "mean_online_decision_s_per_world": mean(w["scheduler_s"] for r in records for w in r["worlds"]
                                                      if w["scheduler_s"] is not None)})
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plans", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--methods", nargs="+", choices=tuple(BASELINES), default=METHODS)
    parser.add_argument("--reference-seconds", type=float, default=0.5)
    parser.add_argument("--paired-grid", action="store_true", help="also evaluate OP1 and OP2 against exact references")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--cpu-slots", type=int, default=2)
    parser.add_argument("--worker-cap", type=int, default=2)
    parser.add_argument("--control-margin-s", type=float, default=0.05)
    args = parser.parse_args(argv)
    if min(args.workers, args.cpu_slots, args.worker_cap, args.control_margin_s, args.reference_seconds) <= 0:
        parser.error("capacities, margins and solver limit must be positive")
    index_path = args.plans / "index.json"
    index = read_json(index_path) or {}
    if index.get("split") != "development" or not index.get("plans"):
        parser.error("A nonempty frozen development plan index is required")
    inventories = []
    for entry in index["plans"]:
        path = (args.plans / entry["file"]).resolve()
        if not path.is_relative_to(args.plans.resolve()):
            parser.error("Plan file is outside the frozen directory")
        plan = Investigation.from_dict(read_json(path))
        validate(plan)
        if plan.plan_id != entry.get("plan_id"):
            parser.error(f"Plan does not match the frozen index: {path}")
        inventories.append((plan, file_sha256(path)))
    if len({p.plan_id for p, _ in inventories}) != len(inventories):
        parser.error("Plan index contains duplicate identities")

    args.output.mkdir(parents=True, exist_ok=False)
    capacities = {"gpu_sam3": 1, "gpu_ocr": 1, "gpu_depth": 1, "cpu_local": args.cpu_slots}
    measurements = []
    inventory = []
    budgets = load_config("full")["budgets"]["levels"]
    settings = {"capacities": capacities, "workers": args.workers, "per_worker": args.worker_cap}
    atomic_write_json(args.output / "manifest.json", {
        "protocol": "b8-world-complete-dev-v2", "split": "development", "methods": args.methods,
        "inventory_sha256": file_sha256(index_path), "plan_hashes": {p.plan_id: sha for p, sha in inventories},
        "resources": settings, "alpha": "1/2", "control_margin_s": args.control_margin_s,
        "reference_seconds": args.reference_seconds, "paired_grid": args.paired_grid, "source": source_provenance(),
    })
    with (args.output / "world_results.jsonl").open("x", encoding="utf-8") as raw:
        for plan, _ in inventories:
            durations = {action.id: action.estimate for action in plan.actions}
            budget = plan.mandatory_charge_worst()
            points = operating_points(plan, durations, **settings, budget=budget,
                                      seconds=args.reference_seconds, control_margin_s=args.control_margin_s)
            grid = {}
            if args.paired_grid:
                grid = paired_operating_points(plan, vectors={"nominal": durations}, **settings,
                                               tight=budget_for("TIGHT", plan, budgets),
                                               moderate=budget_for("MODERATE", plan, budgets),
                                               seconds=args.reference_seconds,
                                               control_margin_s=args.control_margin_s)
            inventory.append({"plan": plan.plan_id, "family": plan.family, "worlds": len(plan.worlds),
                              **points, "paired_operating_points": grid})
            cases = {}
            if points["deadline_s"] is not None:
                cases["joint_anchor"] = points
                if points["status"] == "JOINTLY_FEASIBLE":
                    cases["slack_control"] = {**points,
                        "deadline_s": points["waiting"]["robust_completion_s"] + args.control_margin_s}
            cases.update({name: case for name, case in grid.items() if case["deadline_s"] is not None})
            for point, case in cases.items():
                deadline, cap = case["deadline_s"], case["budget"]
                replay = ReplaySettings(capacities, args.workers, args.worker_cap, deadline, cap)
                for method in args.methods:
                    result = evaluate_worlds(plan, BASELINES[method], replay, durations=durations)
                    result.update(operating_point=point, reference_status=case["status"], budget=cap,
                                  deadline_s=deadline)
                    measurements.append(result)
                    raw.write(json.dumps(result, allow_nan=False, sort_keys=True) + "\n")
            raw.flush()
    atomic_write_json(args.output / "operating_points.json", inventory)
    summary = summarize(measurements)
    if summary:
        with (args.output / "development_summary.csv").open("x", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(summary[0]))
            writer.writeheader()
            writer.writerows(summary)
    atomic_write_json(args.output / "summary.json", {"plans": len(inventory), "rows": len(measurements),
                                                    "reference_statuses": dict(Counter(r["status"] for r in inventory)),
                                                    "summary": summary})
    print(f"{len(inventory)} plans, {len(measurements)} plan/method/point records. Receipts at {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
