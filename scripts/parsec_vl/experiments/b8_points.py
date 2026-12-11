#!/usr/bin/env python3
"""Prepare hardware-bound B8 duration vectors and paired references on CPU."""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.b8_registry import load_plans
from openvlharness.parsec_vl.agentic.checkpoints import atomic_write_json
from openvlharness.parsec_vl.agentic.config import load_config
from openvlharness.parsec_vl.agentic.duration_profile import (
    investigation_vectors,
    load_frozen_profile,
)
from openvlharness.parsec_vl.agentic.investigations import budget_for
from openvlharness.parsec_vl.agentic.live_tools import example_images
from openvlharness.parsec_vl.agentic.run_identity import file_sha256
from openvlharness.parsec_vl.agentic.timed_reference import paired_operating_points


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plans", required=True, type=Path)
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--hardware", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--seconds", type=float, default=2.0)
    parser.add_argument("--compute-allowance-s", type=float, required=True)
    parser.add_argument("--timing-margin-s", type=float, required=True)
    args = parser.parse_args()
    timing = {"compute_allowance_s": args.compute_allowance_s, "commitment_margin_s": args.timing_margin_s}
    if any(not 0 <= value < float("inf") for value in timing.values()):
        parser.error("Timing allowances must be finite and nonnegative")
    if args.seconds <= 0:
        parser.error("--seconds must be positive")
    hardware = json.loads(args.hardware.read_text())
    profile = load_frozen_profile(json.loads(args.profile.read_text()), hardware)
    _, plans = load_plans(args.plans)
    cfg = load_config("full")
    configured = cfg["resources"]
    resources = {"capacities": configured["default"], "workers": configured["workers"],
                 "per_worker": configured["per_worker_cap"]}
    budgets = cfg["budgets"]["levels"]
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    for plan in plans:
        images, _ = example_images(plan.source["dataset"], int(plan.source["row_position"]), args.output / "scratch")
        pixels = {}
        for alias, path in images.items():
            with Image.open(path) as image:
                pixels[alias] = image.width * image.height
        estimates = investigation_vectors(profile, plan, deployment=hardware["deployment"],
                                          regime="warm_fixed_plan", pixels_by_alias=pixels)
        if estimates["status"] == "EMPIRICAL":
            vectors = {key: estimates[f"{key}_s"] for key in ("nominal", "conservative")}
            paired = paired_operating_points(plan, vectors=vectors, tight=budget_for("TIGHT", plan, budgets),
                                             moderate=budget_for("MODERATE", plan, budgets),
                                             seconds=args.seconds, timing_allowance_s=sum(timing.values()) + cfg["replay"]["coordination_seconds"], **resources)
        else:
            vectors = {}
            paired = {point: {"budget": budget_for(level, plan, budgets),
                              "status": "INSUFFICIENT_CALIBRATION", "deadline_s": None}
                      for point, level in (("OP1", "TIGHT"), ("OP2", "MODERATE"))}
        rows.append({"plan": plan.plan_id, "paired_operating_points": paired, "vectors": vectors,
                     "duration_context": estimates})
    atomic_write_json(args.output / "operating_points.json", rows)
    atomic_write_json(args.output / "manifest.json", {"resources": resources, "hardware": hardware,
                      "duration_profile_sha256": file_sha256(args.profile),
                      "hardware_receipt_sha256": file_sha256(args.hardware),
                      "plan_index_sha256": file_sha256(args.plans / "index.json"),
                      "reference_seconds": args.seconds, "timing": timing})


if __name__ == "__main__":
    main()
