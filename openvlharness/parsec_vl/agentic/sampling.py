"""Deterministic, outcome-blind sample manifests.

Order: ``evaluation_kit.dataset.benchmark_suite.candidate_order`` (seed 654,
stratified round-robin over the catalog's subtype column; complete
(l2-category, set) groups for HallusionBench; ODinW stratified by domain). Units are
taken in that frozen order:

* ``full``        — the first N units of each dataset (per-experiment target);
* ``minor``       — the first k units of the *same* order (a subset of full);
* ``smoke``       — the first 1-2 units of selected datasets (subset of minor);
* ``development`` — units taken from the block *after* the largest full target, hence
                    disjoint from every confirmatory population.

Nothing here reads answers, model outputs, scheduler outcomes or speedups. The
conditional/ablation/budget/contention/robustness populations draw their benchmark
examples from the same frozen order and assign them to declared structure templates
(``investigations.FAMILY_SCHEDULE``); selection uses only the family's datasets and the
case index.
"""

from __future__ import annotations

from typing import Any

from . import datasets as ds
from .run_identity import fingerprint

SEED = 654
FULL_BLOCK = 60   # development units start after this many units of the frozen order


def frozen_order(name: str, seed: int = SEED) -> list[dict[str, Any]]:
    from evaluation_kit.dataset.benchmark_suite import candidate_order

    frame = ds.metadata_frame(name)
    units = candidate_order(name, frame, seed)
    out = []
    for unit in units:
        rows = []
        for pos in unit["positions"]:
            row = frame.iloc[pos]
            rows.append({"dataset": name, "row_position": int(pos), "question_id": str(row["index"]),
                         "question": str(row.get("question", ""))[:500], "image_count": ds.image_count(name, row)})
        out.append({"group_id": unit.get("group_id"), "subtype": None if unit.get("subtype") is None else str(unit["subtype"]),
                    "rows": rows})
    return out


def take(units: list[dict], count: int, grouped: bool) -> list[dict]:
    """First units of the order until ``count`` examples (whole groups when grouped)."""
    chosen, n = [], 0
    for unit in units:
        if n >= count:
            break
        chosen.append(unit)
        n += len(unit["rows"]) if grouped else 1
    return chosen


def population(names: list[str], per_dataset: int, *, offset_units: int = 0, seed: int = SEED,
               orders: dict | None = None) -> dict[str, Any]:
    examples, missing = [], {}
    revisions = {}
    for name in names:
        status = ds.registry_entry(name)["preparation_status"]
        if status != "PREPARED":
            missing[name] = status
            continue
        units = (orders or {}).get(name) or frozen_order(name, seed)
        grouped = ds.spec(name) is not None and ds.spec(name).group_rule is not None
        for unit in take(units[offset_units:], per_dataset, grouped):
            for row in unit["rows"]:
                examples.append({**row, "group_id": unit["group_id"], "subtype": unit["subtype"]})
        revisions[name] = ds.revision(name)
    body = {"examples": examples, "seed": seed, "per_dataset": per_dataset, "offset_units": offset_units,
            "datasets": list(names), "unavailable": missing, "dataset_revisions": revisions,
            "selection_rule": "benchmark_suite.candidate_order (seed 654; stratified; group-preserving); "
                              "first units in frozen order; outcome-blind"}
    body["manifest_fingerprint"] = fingerprint({k: v for k, v in body.items() if k != "examples"} |
                                               {"ids": [(e["dataset"], e["question_id"]) for e in examples]})
    return body


def development(names: list[str], per_dataset: int = 4, *, orders: dict | None = None) -> dict[str, Any]:
    return population(names, per_dataset, offset_units=FULL_BLOCK, orders=orders)


def family_examples(per_family: int, *, orders: dict | None = None, offset_units: int = 0) -> dict[str, list[dict]]:
    """Benchmark examples for the conditional families, alternating the family's two datasets."""
    from .investigations import FAMILIES

    out: dict[str, list[dict]] = {}
    for family, names in FAMILIES.items():
        per = (per_family + len(names) - 1) // len(names)
        pools = {}
        for name in names:
            if ds.registry_entry(name)["preparation_status"] != "PREPARED":
                pools[name] = []
                continue
            units = (orders or {}).get(name) or frozen_order(name)
            pools[name] = [r for u in take(units[offset_units:], per, False) for r in u["rows"]]
        merged = []
        for i in range(per):
            for name in names:
                if i < len(pools[name]):
                    merged.append(pools[name][i])
        out[family] = merged[:per_family]
    return out
