"""Outcome-blind selection with an explicit immutable exclusion inventory."""

from collections.abc import Iterable
from hashlib import sha256
from pathlib import Path
from re import fullmatch

from .checkpoints import atomic_write_json, read_json
from .run_identity import file_sha256

FAMILIES = ("grounding_counting", "inspection_ocr", "spatial_depth", "multi_image")
REQUIRED_INVENTORIES = frozenset({"historical_main", "historical_supplementary", "development_and_calibration",
                                 "other_accessed_populations"})


def _hash(value):
    if not isinstance(value, str) or not fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError("Confirmation inventory requires a canonical SHA-256 identity")
    return value


def identities(row: dict) -> set[tuple]:
    """Match stable question and investigation IDs, content, and original image hashes."""
    dataset, question = row.get("dataset"), row.get("question_id")
    investigation = row.get("investigation_id")
    image_hashes = row.get("original_image_sha256")
    if not all(isinstance(x, str) and x and x.strip() == x for x in (dataset, question)):
        raise ValueError("Confirmation rows require stable dataset and question IDs")
    if not isinstance(image_hashes, list) or not image_hashes:
        raise ValueError("Confirmation rows require at least one original image hash")
    keys = {("question", dataset, question), ("content", _hash(row.get("content_sha256")))}
    keys.update(("image", _hash(value)) for value in image_hashes)
    if investigation:
        keys.add(("investigation", investigation))
    return keys


def select(candidates: Iterable[dict], exclusions: Iterable[dict], *, seed: str, per_family: int,
           per_dataset: int | None = None) -> tuple[list, dict]:
    if not seed or per_family < 1:
        raise ValueError("Provide a declared selection seed and a positive per-family count")
    dataset_counts = None
    if per_dataset is not None:
        from .investigations import FAMILIES as FAMILY_DATASETS

        if per_dataset < 1 or any(len(names) * per_dataset != per_family for names in FAMILY_DATASETS.values()):
            raise ValueError("Declared dataset quotas do not match family quotas")
        dataset_counts = dict.fromkeys((name for names in FAMILY_DATASETS.values() for name in names), 0)
    blocked = set().union(*(identities(row) for row in exclusions))
    rankable = []
    seen = set()
    for row in candidates:
        keys = identities(row)
        if row.get("family") not in FAMILIES or not row.get("investigation_id"):
            raise ValueError("Confirmation candidates require a declared family and investigation ID")
        if dataset_counts is not None and row["dataset"] not in FAMILY_DATASETS[row["family"]]:
            raise ValueError("Candidate is outside the declared family/dataset assignments")
        identity = row["dataset"], row["question_id"], row["investigation_id"]
        if identity in seen:
            raise ValueError(f"Duplicate candidate identity {identity}")
        seen.add(identity)
        rank = sha256("\0".join((seed, *identity)).encode()).digest()
        rankable.append((rank, identity, row, keys))
    selected, counts = [], dict.fromkeys(FAMILIES, 0)
    excluded = 0
    for _, _, row, keys in sorted(rankable, key=lambda item: item[:2]):
        family = row["family"]
        if keys & blocked:
            excluded += 1
            continue
        if counts[family] >= per_family:
            continue
        if dataset_counts is not None:
            if dataset_counts[row["dataset"]] >= per_dataset:
                continue
            dataset_counts[row["dataset"]] += 1
        selected.append({key: row[key] for key in ("dataset", "question_id", "investigation_id", "family",
                                                   "content_sha256", "original_image_sha256")})
        counts[family] += 1
        blocked.update(keys)
    if any(value != per_family for value in counts.values()):
        raise ValueError(f"Eligible population falls below the declared target: {counts}")
    return selected, {"candidates": len(rankable), "rejected_overlaps": excluded, "families": counts,
                      "datasets": dataset_counts}


def freeze(candidates: Path, inventory: Path, directory: Path, *, seed: str, per_family: int = 16, per_dataset: int | None = None) -> dict:
    """Consume reviewed, hashed source files and write a new freeze directory."""
    document = read_json(inventory) or {}
    sources = document.get("sources") or {}
    missing = REQUIRED_INVENTORIES - sources.keys()
    if missing:
        raise ValueError(f"Missing reviewed exclusion inventories: {', '.join(sorted(missing))}")
    exclusions = []
    source_hashes = {}
    for name, entry in sorted(sources.items()):
        path = inventory.parent / entry["file"]
        digest = file_sha256(path)
        if digest != _hash(entry["sha256"]):
            raise ValueError(f"Exclusion inventory checksum mismatch: {name}")
        rows = read_json(path)
        if not isinstance(rows, list) or not entry.get("scope"):
            raise ValueError(f"Missing coverage declaration or source rows: {name}")
        if not rows and not entry.get("empty_reason"):
            raise ValueError(f"Empty inventory requires a reviewed reason: {name}")
        exclusions.extend(rows)
        source_hashes[name] = {"sha256": digest, "scope": entry["scope"], "rows": len(rows)}
    selected, disposition = select(read_json(candidates), exclusions, seed=seed, per_family=per_family,
                                   per_dataset=per_dataset)
    directory.mkdir(parents=True, exist_ok=False)
    atomic_write_json(directory / "population.json", selected)
    receipt = {"protocol": "b8-population-selection-v1", "seed": seed, "per_family": per_family, "per_dataset": per_dataset,
               "population_sha256": file_sha256(directory / "population.json"),
               "candidates_sha256": file_sha256(candidates), "inventory_sha256": file_sha256(inventory),
               "sources": source_hashes, "disposition": disposition}
    atomic_write_json(directory / "population_receipt.json", receipt)
    return receipt
