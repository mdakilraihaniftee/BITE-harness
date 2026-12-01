#!/usr/bin/env python3
"""Real Further E5 comparison on the shared single-fallback fixture class."""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from icaps_continuation_supplement import further
from openvlharness.parsec_vl.conditional_rollout import Planning
from openvlharness.parsec_vl.research.continuation_fixture import fixture_specs, single_fallback
from openvlharness.parsec_vl.research.experiments import save
from openvlharness.parsec_vl.research.final_study import read_selection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--selection", required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a new result file")
    settings = replace(Planning(**read_selection(args.selection)["planning"]), seconds=0.025)
    records = []
    for case in fixture_specs():
        if case["category"] != "A":
            continue
        rows = []
        for repeat in range(3):
            runs = {}
            arms = ("further", "rollout")
            for label in arms[::(-1 if repeat % 2 else 1)]:
                path = args.out.parent / "category-a-images" / case["name"] / f"{repeat}-{label}"
                if label == "further":
                    runs[label] = further(path, case)
                else:
                    runs[label] = single_fallback(path, case, label, planning=settings)
            rows.append(runs)
        records.append({"case": case, "rows": rows})
    flat = [row for case in records for row in case["rows"]]
    completed = [row for row in flat if row["further"]["completed"] and row["rollout"]["status"] == "completed"]
    summary = {"distinct_fixtures": len(records), "pairs": len(flat), "both_completed": len(completed),
               "mean_span_savings_ms": mean(row["further"]["physical_span_ms"] - 1000 * row["rollout"]["span_seconds"]
                                            for row in completed),
               "mean_call_savings": mean(len(row["further"]["calls"]) - len(row["rollout"]["calls"])
                                         for row in completed)}
    save(args.out, {"scope": "Further E5 fixed lead, authorized fixture tools, local transports",
                    "summary": summary, "raw": records})


if __name__ == "__main__":
    main()
