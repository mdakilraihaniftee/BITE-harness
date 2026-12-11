#!/usr/bin/env python3
"""Evaluate grouped duration calibration from an existing warm E0 receipt."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.duration_profile import (
    e0_timings,
    evaluate_calibration,
    frozen_profile,
    grouped_split,
    physical_timings,
)
from openvlharness.parsec_vl.agentic.run_identity import file_sha256


def read_profile_fingerprints(args, e0):
    # Full E0 writes both artifacts together. New receipts also bind the tool-profile
    # bytes explicitly. Pre-existing receipts can support diagnostics only.
    standard = args.e0_receipt.with_name("tool_profile.json")
    if args.tool_profile.resolve() != standard.resolve():
        return set()
    return {e0["tool_profile_sha256"]} if e0.get("tool_profile_sha256") else set()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sources = parser.add_mutually_exclusive_group(required=True)
    sources.add_argument("--tool-profile", type=Path)
    sources.add_argument("--fixed-plan-corpus", type=Path)
    parser.add_argument("--deployment", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--e0-receipt", type=Path, help="full E0 duration receipt for native profile provenance")
    parser.add_argument("--hardware", type=Path, help="exact hardware receipt")
    parser.add_argument("--freeze-profile", type=Path, help="save a hardware-bound warm sequential E0 profile")
    args = parser.parse_args(argv)
    sample_file = args.tool_profile or args.fixed_plan_corpus
    hardware = json.loads(args.hardware.read_text()) if args.hardware else None
    document = json.loads(sample_file.read_text())
    if args.fixed_plan_corpus:
        if not hardware:
            parser.error("--fixed-plan-corpus requires --hardware")
        rows = physical_timings(document, hardware=hardware)
        regime = "warm_fixed_plan"
    else:
        rows = e0_timings(document, deployment=args.deployment)
        regime = "warm_sequential"
    if not rows:
        parser.error("No warm development measurements matched the requested deployment")
    if args.freeze_profile:
        if not hardware or hardware.get("deployment") != args.deployment:
            parser.error("--freeze-profile requires compatible hardware")
        provenance = {"training_sha256": file_sha256(sample_file), "regime": regime}
        if args.tool_profile:
            if not args.e0_receipt:
                parser.error("E0 profile freezing requires its full E0 receipt")
            e0 = json.loads(args.e0_receipt.read_text())
            if e0.get("pilot", True) or e0.get("hardware") != hardware or read_profile_fingerprints(args, e0) != {
                    provenance["training_sha256"]}:
                parser.error("Full E0 receipt, tool profile and hardware must describe the same calibration")
            provenance["e0_sha256"] = file_sha256(args.e0_receipt)
        train, _ = grouped_split(rows)
        calibration = Path(__file__).resolve().parents[3] / "openvlharness/parsec_vl/agentic/duration_profile.py"
        profile = frozen_profile(train, hardware=hardware,
                                 provenance={**provenance, "calibration_sha256": file_sha256(calibration)})
        with args.freeze_profile.open("x", encoding="utf-8") as output:
            json.dump(profile, output, indent=2, sort_keys=True)
    report = evaluate_calibration(rows)
    report.update(training_source_sha256=file_sha256(sample_file), deployment=args.deployment, regime=regime)
    if args.fixed_plan_corpus:
        report["censored_rows"] = sum(bool(row.get("censored")) for row in document["measurements"])
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(report, output, sort_keys=True, indent=2)
        output.write("\n")
    print(f"{report['heldout_n']} held-out calls. Receipt at {args.output}")


if __name__ == "__main__":
    main()
