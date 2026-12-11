#!/usr/bin/env python3
"""Build a versioned B8 inventory preview without starting any worker."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.b8_registry import (
    REGISTRY,
    build_inventory,
    merge_physical,
    read_inventory,
    run_modeled_companion,
    write_inventory,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=(*REGISTRY, "merge", "modeled", "status"))
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--run-root", type=Path)
    parser.add_argument("--run-id")
    parser.add_argument("--merged", type=Path)
    parser.add_argument("--plans", type=Path)
    parser.add_argument("--points", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--e0", type=Path)
    parser.add_argument("--duration-profile", type=Path)
    parser.add_argument("--population-receipt", type=Path)
    parser.add_argument("--replicas", type=int, default=1)
    parser.add_argument("--order-seed", default="b8-v2")
    parser.add_argument("--compute-allowance-s", type=float, default=0.0)
    parser.add_argument("--timing-margin-s", type=float, default=0.0)
    args = parser.parse_args()
    if args.mode != "status" and not args.output:
        parser.error("--output required")
    if args.mode == "status":
        from openvlharness.parsec_vl.agentic.b8_registry import physical_status

        if not args.inventory or not args.run_root or not args.run_id:
            parser.error("status requires --inventory, --run-root and --run-id")
        print(json.dumps(physical_status(read_inventory(args.inventory), args.run_root, args.run_id, args.merged), indent=2))
        return 0
    if args.mode == "modeled":
        if not args.inventory:
            parser.error("modeled requires an approved, frozen core --inventory")
        print(json.dumps(run_modeled_companion(read_inventory(args.inventory), args.output), indent=2))
        return 0
    if args.mode == "merge":
        if not args.inventory or not args.run_root or not args.run_id:
            parser.error("merge requires --inventory, --run-root and --run-id")
        receipt = merge_physical(read_inventory(args.inventory), args.run_root, args.run_id, args.output)
        print(json.dumps(receipt, indent=2))
        return 0 if receipt["status"] == "PASSED" else 1
    if not args.plans or not args.points:
        parser.error("preview requires --plans and --points")
    receipt = build_inventory(args.mode, args.plans, args.points, estimates_profile=args.e0,
                              duration_profile=args.duration_profile, population_receipt=args.population_receipt,
                              replicas=args.replicas, order_seed=args.order_seed,
                              timing_margin_s=args.timing_margin_s, compute_allowance_s=args.compute_allowance_s)
    write_inventory(args.output, receipt)
    print(json.dumps({key: receipt[key] for key in ("mode", "planned_by_lane", "dispositions", "fingerprint")}, indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
