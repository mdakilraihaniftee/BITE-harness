#!/usr/bin/env python3
"""Recompute headline quantities directly from raw checkpoints and check delivery scope."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from statistics import mean


def read(path):
    return json.loads(path.read_bytes())


def verify(base):
    results = {}
    for directory in sorted(base.iterdir()):
        if not (directory / "results.json").is_file():
            continue
        group = read(directory / "results.json")
        raw = [read(directory / "raw" / (row["name"] + ".json")) for row in group["results"]]
        for snapshot, row in zip(raw, group["results"]):
            assert snapshot["result"] == row and snapshot["identity"] == group["identity"]
            encoded = (json.dumps(row, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
            assert hashlib.sha256(encoded).hexdigest() == snapshot["sha256"]
        results[group["tier"]] = [record["result"] for record in raw]
    counts = {k: len(v) for k, v in results.items()}
    expected = dict(smoke=2, historical=4, analytical=20, development=60, heldout=240, larger=60,
                    generation=48, timing=24, robustness=48, sensitivity=48, production=18, monte_carlo=6)
    assert counts == expected, (counts, expected)
    held = results["heldout"]
    differences = []
    paths = Counter()
    matches = 0
    for case in held:
        rows = case["rows"]
        differences.append(rows["base"]["objective_ms"] - rows["selected"]["objective_ms"])
        assert rows["selected"]["completion"] == 1
        for key in ("private", "adopted", "root_only"):
            if rows[key]["status"] == "EXACT":
                assert rows[key]["completion"] == 1
        for paid, union, generic, special in zip(*(rows["roots"][key] for key in (
                "bound_critical_paid", "bound_critical_union", "bound_resource_generic", "bound_resource_union"))):
            all_finished = all(not r["status"].startswith("deadline") for r in (paid, union, generic, special))
            if all_finished:
                match = {(tuple(r["batch"]), r["predicted_selected"]) for r in (paid, union, generic, special)}
                assert len(match) == 1
                assert generic["worlds_evaluated"] == special["worlds_evaluated"]
                matches += 1
            paths["paid"] += paid["worlds_evaluated"]
            paths["union"] += union["worlds_evaluated"]
    assert matches == 720
    generation = results["generation"]
    assert all(len({row["feasible"] for row in case["rows"].values()}) == 1 for case in generation)
    assert all({str(v) for v in (0, 50, 125, 250, 500, 1000)} == set(case["rows"]) for case in results["sensitivity"])
    fixtures = Counter((row["policy"], row["status"]) for case in results["production"] for row in case["rows"])
    assert fixtures[("selected", "completed")] == 54
    preflight = read(base / "real-tools/preflight.json")
    assert len(preflight["plans"]) == 6 and preflight["declared_max_calls"] == 72 and preflight["executed_calls"] == 0
    output = {"coverage": counts, "matched_root_trials": matches, "continuations": dict(paths),
              "relative_work_reduction": 1 - paths["union"] / paths["paid"],
              "operational_mean_saved_ms": mean(differences), "production_selected_completions": 54,
              "source": "raw checkpoint records, recomputed without report statistics"}
    summary = read(base / "publication/summary.json")
    assert abs(output["relative_work_reduction"] - summary["primary"]["mandatory_paths"]["relative_reduction"]) < 1e-10
    return output


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("root", type=Path)
    args = arg.parse_args()
    report = verify(args.root)
    output = args.root / "independent-audit.json"
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))
