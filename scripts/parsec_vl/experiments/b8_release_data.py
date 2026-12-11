#!/usr/bin/env python3
"""Extract release calibration and exposure identities without starting services."""

import argparse
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic import datasets as ds
from openvlharness.parsec_vl.agentic.checkpoints import (
    atomic_write_json,
    read_json,
    read_jsonl,
)
from openvlharness.parsec_vl.agentic.investigations import FAMILIES
from openvlharness.parsec_vl.agentic.run_identity import file_sha256, fingerprint

CAL_EXPERIMENTS = {"E02L", "E01F", "E03L", "E04L", "E08L"}


def source_files(paths):
    files = set()
    for path in paths:
        if not path.exists():
            raise FileNotFoundError(path)
        if path.is_file():
            files.add(path.resolve())
        else:
            for pattern in ("raw_results.jsonl", "tool_profile.json", "index.json", "population.json"):
                files.update(file.resolve() for file in path.rglob(pattern))
    return sorted(files)


def records(file):
    if file.suffix == ".jsonl":
        return read_jsonl(file)
    data = read_json(file)
    if isinstance(data, list):
        return data
    if not isinstance(data, dict):
        raise TypeError(f"Unreadable identity source: {file}")
    for field in ("plans", "examples", "rows", "candidates", "records"):
        if isinstance(data.get(field), list):
            return data[field]
    raise ValueError(f"No recognized identity records in {file}")


class IdentityReader:
    def __init__(self, scratch):
        self.scratch = scratch
        self.datasets = {}
        self.cache = {}
        self.image_hashes = {}

    def public(self, dataset, question):
        key = dataset, str(question)
        if key in self.cache:
            return self.cache[key]
        if dataset not in self.datasets:
            position = {}
            for i, value in enumerate(ds.metadata_frame(dataset)["index"]):
                identity = str(value)
                position[identity] = -1 if identity in position else i
            self.datasets[dataset] = position, ds.load(dataset)
        index, loaded = self.datasets[dataset]
        pos = index[str(question)]
        if pos < 0:
            raise ValueError(f"Ambiguous source question ID in {dataset}: {question}")
        items, _ = ds.public_example(dataset, pos, self.scratch, dataset=loaded)
        images = []
        for item in items:
            if item["type"] == "image":
                path = Path(item["value"])
                if path not in self.image_hashes:
                    self.image_hashes[path] = file_sha256(path)
                images.append(self.image_hashes[path])
        text = [" ".join(str(item["value"]).split()).casefold() for item in items if item["type"] == "text"]
        if not images:
            raise ValueError(f"No original images for {key}")
        result = {"dataset": dataset, "question_id": str(question),
                  "content_sha256": fingerprint((text, images), 64), "original_image_sha256": images,
                  "row_position": pos}
        self.cache[key] = result
        return result


def exposure(args, out):
    reader = IdentityReader(out / "scratch")
    found, gaps, sources = {}, Counter(), {}
    for file in source_files(args.input):
        sources[str(file)] = file_sha256(file)
        try:
            entries = records(file)
        except (TypeError, ValueError):
            gaps[f"unknown_format:{file}"] += 1
            continue
        for record in entries:
            source = record.get("source") or record
            dataset, question = source.get("dataset"), source.get("question_id")
            if not dataset or question is None:
                gaps[f"no_identity:{file}"] += 1
                continue
            dataset = ds.resolve(dataset)
            revision = source.get("dataset_revision")
            try:
                if revision and revision != ds.revision(dataset):
                    raise ValueError("dataset revision changed")
                row = reader.public(dataset, question)
            except (ValueError, LookupError, OSError, RuntimeError) as exc:
                gaps[f"{dataset}:{type(exc).__name__}:{exc!s}"] += 1
                continue
            investigation = record.get("investigation_id") or record.get("plan_id")
            found[(dataset, str(question), investigation or "")] = {**row, "investigation_id": investigation}
    atomic_write_json(out / "identities.json", list(found.values()))
    atomic_write_json(out / "coverage.json", {"sources": sources, "gaps": dict(gaps), "identities": len(found),
                                             "scope": "only the explicitly enumerated source files"})


def candidates(args, out):
    reader = IdentityReader(out / "scratch")
    rows, gaps = [], Counter()
    for family, names in FAMILIES.items():
        for dataset in names:
            questions = ds.metadata_frame(dataset)["index"]
            if args.per_dataset:
                questions = sorted(questions, key=lambda q: (fingerprint((args.seed, dataset, str(q)), 64), str(q)))
                questions = questions[:args.per_dataset]
            for question in questions:
                try:
                    row = reader.public(dataset, question)
                except (OSError, ValueError, LookupError, RuntimeError) as exc:
                    gaps[f"{dataset}:{type(exc).__name__}"] += 1
                    continue
                rows.append({**row, "family": family,
                             "investigation_id": "b8-" + fingerprint((dataset, str(question)), 20)})
    atomic_write_json(out / "candidates.json", rows)
    atomic_write_json(out / "coverage.json", {"candidates": len(rows), "gaps": dict(gaps),
                                             "per_dataset_cap": args.per_dataset, "selection_seed": args.seed,
                                             "dataset_revisions": {n: ds.revision(n) for ns in FAMILIES.values() for n in ns}})


def calibration(args, out):
    hardware = read_json(args.hardware) or {}
    if not hardware.get("fingerprint") or not hardware.get("deployment"):
        raise ValueError("A real hardware receipt is required")
    allocations = {}
    for path in args.logs.rglob("allocation.json"):
        row = read_json(path) or {}
        if row.get("job_id"):
            allocations[str(row["job_id"])] = (path, row)
    reader = IdentityReader(out / "scratch")
    seen, sources, measurements, counts = set(), {}, [], Counter()
    for file in source_files(args.input):
        if file.name == "tool_profile.json":
            sources[str(file)] = file_sha256(file)
            counts["e0_calls_separate_contract"] += len(records(file))
            continue
        if file.name != "raw_results.jsonl" or not any(
                parent.name.split("_")[0] in CAL_EXPERIMENTS for parent in file.parents):
            continue
        sources[str(file)] = file_sha256(file)
        run = next((directory for directory in file.parents if directory.name in ("main", "supplementary")), None)
        if run is None:
            raise ValueError(f"Missing run root for {file}")
        for row in read_jsonl(file):
            if row.get("_corrupt_line"):
                counts["corrupt_records"] += 1
                continue
            if row.get("reused_from"):
                counts["reused_rows"] += 1
                continue
            counts[f"scientific_status:{row.get('status')}"] += 1
            job = str(row.get("slurm_job_id") or "")
            if not job:
                worker = read_json(run.parent / "b8-worker.json") or {}
                job = str(worker.get("job_id") or "")
                if job:
                    sources[str(run.parent / "b8-worker.json")] = file_sha256(run.parent / "b8-worker.json")
            allocation = allocations.get(job)
            trace_rel = row.get("trace_path")
            path = (run.parent / trace_rel).resolve() if trace_rel else None
            if path is None or not path.is_relative_to(run.parent.resolve()) or not path.is_file():
                counts["missing_trace_rows"] += 1
                continue
            sources[str(path)] = file_sha256(path)
            trace = read_json(path) or {}
            eligible = (row.get("timing") or {}).get("measurement_contract") == "commitment_to_artifact_ready-v1"
            for event in trace.get("timeline", []):
                if not eligible:
                    counts["incompatible_legacy_action_timings"] += 1
                    continue
                if not allocation or allocation[1].get("fingerprint") != hardware["fingerprint"]:
                    counts["hardware_unverified_action_timings"] += 1
                    continue
                sources[str(allocation[0])] = file_sha256(allocation[0])
                key = (job, row.get("rollout_key"), event.get("action"), event.get("attempt"))
                if any(item is None for item in key):
                    counts["missing_action_identity"] += 1
                    continue
                if key in seen:
                    counts["duplicate_actions"] += 1
                    continue
                seen.add(key)
                try:
                    identity = reader.public(row["dataset"], row["question_id"])
                except (ValueError, LookupError, OSError, RuntimeError):
                    counts["unresolved_original_image"] += 1
                    continue
                start, finish = event.get("credit_committed_s"), event.get("artifact_ready_s")
                # A synthetic timeout or a failed preparation has no measured artifact endpoint.
                censored = (not all(isinstance(t, (int, float)) and math.isfinite(t) for t in (start, finish))
                            or finish <= start or event.get("submitted_s") is None
                            or event.get("backend_started_s") is None or event.get("timing_censored", False))
                counts["censored_actions" if censored else "measured_actions"] += 1
                if event.get("failed"):
                    counts["failed_actions"] += 1
                measurements.append({"physical_id": fingerprint(key, 64), "question": [identity["dataset"], identity["question_id"]],
                    "image_hashes": identity["original_image_sha256"], "deployment": hardware["deployment"],
                    "regime": "warm_fixed_plan", "tool": event["tool"], "input_kind": event.get("input_kind", "unknown"),
                    "pixels": event.get("input_pixels"), "image_count": event.get("input_count"),
                    "seconds": None if censored else finish-start, "split": "historical_accessed", "censored": censored,
                    "failed": bool(event.get("failed"))})
    # Connect every shared original image or question, including multi-image tasks.
    parent = {}
    def root(key):
        parent.setdefault(key, key)
        while parent[key] != key:
            key = parent[key]
        return key
    for row in measurements:
        keys = [":".join(row["question"]), *row["image_hashes"]]
        for key in keys[1:]:
            a, b = sorted((root(keys[0]), root(key)))
            parent[b] = a
    for row in measurements:
        row["group"] = root(":".join(row["question"]))
    atomic_write_json(out / "corpus.json", {"schema": "b8-fixed-plan-calibration-v2", "hardware": hardware,
        "measurement": "commitment_to_artifact_ready", "sources": sources,
        "measurements": measurements, "dispositions": dict(counts)})


def ledger(args, out):
    from openvlharness.parsec_vl.agentic.confirmation import REQUIRED_INVENTORIES

    reviewed = read_json(args.review) or {}
    if reviewed.get("decision") != "COMPLETE_EXPOSURE_REVIEW" or set(reviewed.get("sources", {})) != REQUIRED_INVENTORIES:
        raise ValueError("Explicit complete coverage review is required for all exposure classes")
    final = {}
    for name, entry in sorted(reviewed["sources"].items()):
        base = Path(entry["directory"])
        coverage = read_json(base / "coverage.json") or {}
        identities = base / "identities.json"
        if not coverage.get("sources") or coverage.get("gaps") or not entry.get("scope"):
            raise ValueError(f"Unresolved exposure coverage in {name}")
        if entry.get("coverage_sha256") != file_sha256(base / "coverage.json"):
            raise ValueError(f"Unreviewed coverage receipt in {name}")
        if entry.get("identities_sha256") != file_sha256(identities):
            raise ValueError(f"Unreviewed identity rows in {name}")
        rows = read_json(identities)
        target = out / f"{name}.json"
        atomic_write_json(target, rows)
        final[name] = {"file": target.name, "sha256": file_sha256(target), "scope": entry["scope"],
                       "coverage_sha256": entry["coverage_sha256"], "empty_reason": entry.get("empty_reason")}
    atomic_write_json(out / "exclusion-ledger.json", {"sources": final,
                                                     "review_sha256": file_sha256(args.review)})


def plans(args, out):
    from openvlharness.parsec_vl.agentic.workloads import (
        REFINED_SCHEDULE,
        generate_refined,
    )

    receipt = read_json(args.population.with_name("population_receipt.json")) or {}
    if (receipt.get("protocol") != "b8-population-selection-v1"
            or receipt.get("population_sha256") != file_sha256(args.population)):
        raise ValueError("Bind test plans to the reviewed independent population")
    e0 = read_json(args.e0) or {}
    estimates = {tool: entry["median_s"] for tool, entry in e0.get("estimates", {}).items()
                 if entry.get("source") == "development_profile"}
    if e0.get("pilot", True) or not e0.get("hardware") or len(estimates) < 5:
        raise ValueError("Core generation requires a hardware-bound full E0")
    reader = IdentityReader(out / "scratch")
    counters = Counter()
    index = []
    for row in read_json(args.population):
        family = row["family"]
        public = reader.public(row["dataset"], row["question_id"])
        if any(row[name] != public[name] for name in ("content_sha256", "original_image_sha256")):
            raise ValueError("Frozen question/image identity differs from the current dataset")
        question = str(ds.metadata_frame(row["dataset"]).iloc[public["row_position"]]["question"])
        example = {**row, **public, "question": question, "image_count": len(public["original_image_sha256"]),
                   "dataset_revision": ds.revision(row["dataset"])}
        case = counters[family]
        counters[family] += 1
        inv = generate_refined(family, REFINED_SCHEDULE[case % len(REFINED_SCHEDULE)], case,
                               example, estimates, "e0-sha256:" + file_sha256(args.e0))
        from dataclasses import replace

        inv = replace(inv, investigation_id=row["investigation_id"])
        path = out / f"{inv.investigation_id}.json"
        atomic_write_json(path, inv.to_dict())
        index.append({"file": path.name, "plan_id": inv.plan_id, "family": inv.family,
                      "structure": inv.structure, "source": inv.source})
    atomic_write_json(out / "index.json", {"split": "test", "plans": index,
                                           "population_sha256": receipt["population_sha256"]})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("calibration", "exposure", "candidates", "ledger", "plans"):
        p = commands.add_parser(name)
        p.add_argument("--output", required=True, type=Path)
        if name in ("calibration", "exposure"):
            p.add_argument("--input", action="append", required=True, type=Path)
        if name == "candidates":
            p.add_argument("--per-dataset", type=int)
            p.add_argument("--seed", default="b8-candidate-preview")
        if name == "ledger":
            p.add_argument("--review", required=True, type=Path)
        if name == "plans":
            p.add_argument("--population", required=True, type=Path)
            p.add_argument("--e0", required=True, type=Path)
        if name == "calibration":
            p.add_argument("--logs", required=True, type=Path)
            p.add_argument("--hardware", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "candidates" and args.per_dataset is not None and args.per_dataset < 1:
        parser.error("--per-dataset must be positive")
    args.output.mkdir(parents=True, exist_ok=False)
    {"calibration": calibration, "exposure": exposure, "candidates": candidates, "ledger": ledger, "plans": plans}[args.command](args, args.output)


if __name__ == "__main__":
    main()
