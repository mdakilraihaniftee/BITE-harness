"""Benchmark data preparation, readiness, and reproducible example selection.

Preparation copies files from the pinned official release
(``benchmark_catalog.RELEASE_REVISION``) into ``$LMUData``. It never overwrites an
existing local TSV whose content differs from the release copy, and it extracts an
image archive only when its folder is missing. Network access happens only when
``allow_download=True``; listing and status checks read the local filesystem only.

Selection is a pure function of (dataset rows, seed, rule): candidate order is a
seeded permutation, optionally stratified by the catalog's subtype column, and
grouped benchmarks (HallusionBench) select complete evaluation groups. Examples
whose input cannot be materialized (missing image) are skipped *in that frozen
order* and recorded as exclusions; they are never skipped for being hard.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import shutil
import zipfile
from pathlib import Path
from typing import Any

from .benchmark_catalog import BENCHMARKS, RELEASE_ONLY, RELEASE_REPO, RELEASE_REVISION, BenchmarkSpec

DATA_STATES = (
    "PREPARED", "PARTIALLY_PREPARED", "NOT_PRESENT", "REQUIRES_ANNOTATIONS",
    "REQUIRES_EXTERNAL_DATA", "REQUIRES_AUTHORIZATION", "UNSUPPORTED", "LOCAL_DIFFERS",
)
DEFAULT_SEED = 654
# Benchmarks that warrant wider than five-example coverage (domains or task subtypes).
COVERAGE_TARGETS = {"ODinW13_bbox_val_qwen3": 13, "SparBench_tiny": 10}
LVIS_ANNOTATION_URL = "https://dl.fbaipublicfiles.com/LVIS/lvis_v1_val.json.zip"


def data_root() -> Path:
    return Path(os.environ.setdefault("LMUData", "data")).expanduser().resolve()


def _sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _release_file(filename: str, allow_download: bool) -> Path | None:
    from huggingface_hub import hf_hub_download, try_to_load_from_cache

    cached = try_to_load_from_cache(RELEASE_REPO, filename, revision=RELEASE_REVISION, repo_type="dataset")
    if isinstance(cached, str) and Path(cached).is_file():
        return Path(cached)
    if not allow_download:
        return None
    return Path(hf_hub_download(RELEASE_REPO, filename, repo_type="dataset", revision=RELEASE_REVISION))


def _safe_extract(archive: Path, destination: Path) -> int:
    """Extract a zip without absolute paths, parent references or links."""
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()
    count = 0
    with zipfile.ZipFile(archive) as bundle:
        for member in bundle.infolist():
            name = member.filename
            target = (root / name).resolve()
            if name.startswith("/") or ".." in Path(name).parts or not target.is_relative_to(root):
                raise ValueError(f"Unsafe archive member in {archive.name}: {name!r}")
            if (member.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError(f"Archive member is a symbolic link: {name!r}")
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                continue
            with bundle.open(member) as source, open(target, "wb") as sink:
                shutil.copyfileobj(source, sink)
            count += 1
    return count


def _archive_folder(spec: BenchmarkSpec) -> Path | None:
    if not spec.image_archive:
        return None
    return data_root() / "images" / Path(spec.image_archive).stem


def local_status(name: str) -> dict[str, Any]:
    """Cheap filesystem-only readiness (no dataset loading, no network)."""
    spec = BENCHMARKS.get(name)
    root = data_root()
    if spec is None:
        tsv = root / f"{name}.tsv"
        return {"local_data_status": "PREPARED" if tsv.is_file() else "NOT_PRESENT", "tsv": str(tsv)}
    if spec.preparation == "lvis_federated":
        tsv = root / f"{name}.tsv"
        annotations = root / "lvis-api" / "data" / "lvis_v1_val.json"
        if not annotations.is_file():
            return {"local_data_status": "REQUIRES_ANNOTATIONS", "tsv": str(tsv),
                    "reason": f"Needs {annotations} from {LVIS_ANNOTATION_URL}"}
        if not tsv.is_file():
            return {"local_data_status": "PARTIALLY_PREPARED", "tsv": str(tsv),
                    "reason": "Annotations present; federated TSV not built"}
        return {"local_data_status": "REQUIRES_EXTERNAL_DATA", "tsv": str(tsv),
                "reason": "COCO images are fetched per selected row (no full image archive)"}
    tsv = root / spec.release_tsv
    if not tsv.is_file():
        return {"local_data_status": "NOT_PRESENT", "tsv": str(tsv)}
    folder = _archive_folder(spec)
    if folder is not None and not folder.is_dir():
        return {"local_data_status": "PARTIALLY_PREPARED", "tsv": str(tsv),
                "reason": f"Image folder {folder} missing"}
    if spec.dataset_id.startswith("ODinW") and not (root / "GLIP").is_dir():
        return {"local_data_status": "REQUIRES_ANNOTATIONS", "tsv": str(tsv), "reason": "GLIP ground truth missing"}
    return {"local_data_status": "PREPARED", "tsv": str(tsv)}


def prepare(name: str, *, allow_download: bool = False) -> dict[str, Any]:
    """Place one benchmark's official release files under $LMUData."""
    spec = BENCHMARKS.get(name)
    if spec is None:
        raise ValueError(f"{name} is not in the PARSEC benchmark catalog")
    if spec.preparation == "lvis_federated":
        return prepare_lvis_federated(allow_download=allow_download)
    root = data_root()
    root.mkdir(parents=True, exist_ok=True)
    record: dict[str, Any] = {"dataset_id": name, "release_repo": RELEASE_REPO, "release_revision": RELEASE_REVISION}
    source = _release_file(spec.release_tsv, allow_download)
    if source is None:
        record.update(local_data_status="NOT_PRESENT", reason="Release TSV not cached; rerun with --download")
        return record
    target = root / spec.release_tsv
    release_sha = _sha256(source)
    if target.is_file():
        local_sha = _sha256(target)
        if local_sha != release_sha:
            record.update(local_data_status="LOCAL_DIFFERS", tsv_sha256=local_sha, release_sha256=release_sha,
                          reason="Existing local TSV differs from the pinned release; it was not overwritten")
            return record
    else:
        shutil.copyfile(source, target)
    record.update(tsv=str(target), tsv_sha256=release_sha)
    folder = _archive_folder(spec)
    if folder is not None and not folder.is_dir():
        archive = _release_file(spec.image_archive, allow_download)
        if archive is None:
            record.update(local_data_status="PARTIALLY_PREPARED", reason="Image archive not cached; rerun with --download")
            return record
        record["extracted_files"] = _safe_extract(archive, folder.parent)
    if folder is not None:
        record["image_folder"] = str(folder)
    if name.startswith("ODinW") and not (root / "GLIP").is_dir():
        glip = _release_file("GLIP.zip", allow_download)
        if glip is None:
            record.update(local_data_status="REQUIRES_ANNOTATIONS", reason="GLIP.zip not cached")
            return record
        _safe_extract(glip, root)
    record["local_data_status"] = local_status(name)["local_data_status"]
    return record


def prepare_lvis_federated(*, allow_download: bool = False) -> dict[str, Any]:
    """Build LVIS_bbox_val_federated.tsv from the official LVIS v1 val annotations."""
    root = data_root()
    annotations = root / "lvis-api" / "data" / "lvis_v1_val.json"
    record: dict[str, Any] = {"dataset_id": "LVIS_bbox_val_federated", "annotation_source": LVIS_ANNOTATION_URL}
    if not annotations.is_file():
        if not allow_download:
            record.update(local_data_status="REQUIRES_ANNOTATIONS", reason=f"Missing {annotations}")
            return record
        import urllib.request

        annotations.parent.mkdir(parents=True, exist_ok=True)
        archive = annotations.parent / "lvis_v1_val.json.zip"
        urllib.request.urlretrieve(LVIS_ANNOTATION_URL, archive)  # noqa: S310 - fixed official HTTPS URL
        _safe_extract(archive, annotations.parent)
        archive.unlink()
    record["annotation_sha256"] = _sha256(annotations)
    tsv = root / "LVIS_bbox_val_federated.tsv"
    if not tsv.is_file():
        import pandas as pd

        from .scripts.prepare_lvis_federated import COLUMNS, build_federated_rows
        from .scripts.prepare_lvis_positive_only import load_lvis_annotations

        images, anns, categories = load_lvis_annotations(str(annotations))
        rows, _stats = build_federated_rows(images, anns, categories, "val")
        pd.DataFrame(rows, columns=COLUMNS).to_csv(tsv, sep="\t", index=False)
    record.update(tsv=str(tsv), tsv_sha256=_sha256(tsv), local_data_status=local_status("LVIS_bbox_val_federated")["local_data_status"])
    return record


def fetch_lvis_images(positions: list[int], dataset, *, allow_download: bool) -> list[dict[str, Any]]:
    """Fetch the COCO image of each selected federated row by its official coco_url."""
    root = data_root()
    folder = root / "images" / "LVIS"
    folder.mkdir(parents=True, exist_ok=True)
    annotations = root / "lvis-api" / "data" / "lvis_v1_val.json"
    urls: dict[str, str] = {}
    with annotations.open() as stream:
        for image in json.load(stream)["images"]:
            urls[Path(image["coco_url"]).name] = image["coco_url"]
    results = []
    for position in positions:
        name = str(dataset.data.iloc[position]["image_path"])
        target = folder / name
        entry = {"row_position": position, "image": name, "source": urls.get(name)}
        if not target.is_file():
            if not allow_download or entry["source"] is None:
                entry["status"] = "MISSING"
                results.append(entry)
                continue
            import urllib.request

            temporary = target.with_suffix(".part")
            urllib.request.urlretrieve(entry["source"], temporary)  # noqa: S310 - official COCO URL
            temporary.replace(target)
        entry["status"] = "PRESENT"
        entry["sha256"] = _sha256(target)
        results.append(entry)
    return results


def release_only_inventory() -> list[dict[str, Any]]:
    return [{"dataset_id": name, "image_archive": archive, "status": "UNSUPPORTED",
             "reason": "Present in the official release, but no registered loader in this codebase"}
            for name, archive in RELEASE_ONLY.items()]


# ---------------------------------------------------------------------------
# Example selection
# ---------------------------------------------------------------------------

def _hallusion_group(index: str, l2: str) -> str:
    parts = str(index).split("_")
    return f"{l2}|set{parts[3]}"


def candidate_order(name: str, data, seed: int = DEFAULT_SEED) -> list[dict[str, Any]]:
    """Seeded candidate order; stratified round-robin over the subtype column."""
    spec = BENCHMARKS[name]
    rng = random.Random(f"{seed}:{name}")
    positions = list(range(len(data)))
    if spec.group_rule == "hallusion_set":
        groups: dict[str, list[int]] = {}
        for pos in positions:
            row = data.iloc[pos]
            groups.setdefault(_hallusion_group(row["index"], row["l2-category"]), []).append(pos)
        keys = sorted(groups)
        rng.shuffle(keys)
        return [{"group_id": key, "positions": groups[key], "subtype": str(data.iloc[groups[key][0]]["category"])}
                for key in keys]
    column = spec.subtype_column
    if column and "|" in column:
        columns = column.split("|")

        def subtype(pos):
            row = data.iloc[pos]
            return "+".join(c for c in columns if str(row.get(c)).lower() in {"1", "true", "yes"}) or "none"
    elif column and column in data.columns:
        def subtype(pos):
            return str(data.iloc[pos][column])
    else:
        def subtype(pos):
            return None
    buckets: dict[Any, list[int]] = {}
    for pos in positions:
        buckets.setdefault(subtype(pos), []).append(pos)
    keys = sorted(buckets, key=str)
    rng.shuffle(keys)
    for key in keys:
        rng.shuffle(buckets[key])
    order = []
    while any(buckets[key] for key in keys):
        for key in keys:
            if buckets[key]:
                pos = buckets[key].pop()
                order.append({"group_id": None, "positions": [pos], "subtype": key})
    return order


def _full_row_signature(dataset, name: str, position: int) -> list:
    """Ordered (type, text) list of the loader's prompt built from the complete row."""
    from copy import copy

    from .local_access import local_only

    full = copy(dataset)
    with local_only():
        raw = full.build_prompt(dataset.data.iloc[position] if type(dataset).__name__ == "SparBench" else position)
    return [(part["type"], part["value"] if part["type"] == "text" else None) for part in raw]


def select_examples(name: str, dataset, *, count: int | None = None, seed: int = DEFAULT_SEED,
                    embedded_dir: Path | None = None) -> dict[str, Any]:
    """Freeze >= count genuine examples (complete groups for grouped benchmarks)."""
    from .parsec import build_public_task

    spec = BENCHMARKS[name]
    count = count or COVERAGE_TARGETS.get(name, 5)
    selected, excluded = [], []
    for candidate in candidate_order(name, dataset.data, seed):
        if sum(len(item["positions"]) for item in selected) >= count and not (
                spec.group_rule and len(selected) < 2):
            break
        entries = []
        try:
            for position in candidate["positions"]:
                prompt, task = build_public_task(dataset, name, position, embedded_dir=embedded_dir)
                matches = _full_row_signature(dataset, name, position) == [
                    (part["type"], part["value"] if part["type"] == "text" else None) for part in prompt]
                if not matches:
                    raise ValueError("Public projection changes the official prompt; a required public field is missing")
                entries.append({
                    "row_position": position,
                    "official_sample_id": task["dataset_index"],
                    "input_image_hashes": [image["identity"] for image in task["images"]],
                    "image_sizes": [[image.get("width"), image.get("height")] for image in task["images"]],
                    "image_count": task["image_count"],
                    "formatted_prompt_hash": task["prompt_sha256"],
                    "interleaving": task["interleaving"],
                    "task_type": task["task_type"],
                    "answer_format": task["answer_format"],
                    "prompt_matches_full_row": True,
                })
        except (OSError, ValueError, KeyError, TypeError) as exc:
            excluded.append({"positions": candidate["positions"], "group_id": candidate["group_id"],
                             "reason": f"{type(exc).__name__}: {exc}"[:300]})
            continue
        selected.append({"group_id": candidate["group_id"], "subtype": candidate["subtype"],
                         "positions": candidate["positions"], "examples": entries})
        if spec.group_rule and sum(len(item["positions"]) for item in selected) >= count and len(selected) >= 2:
            break
    examples = []
    for item in selected:
        for entry in item["examples"]:
            examples.append({**entry, "group_id": item["group_id"], "subtype": item["subtype"]})
    multi_image_note = None
    if spec.supports_multiple_images and examples and max(e["image_count"] for e in examples) < 2:
        # Coverage rule (fixed before any inference): add the first multi-image row in
        # the same frozen candidate order, so the multi-image path is exercised.
        chosen = {e["row_position"] for e in examples}
        for candidate in candidate_order(name, dataset.data, seed):
            position = candidate["positions"][0]
            if position in chosen or len(candidate["positions"]) != 1:
                continue
            raw_paths = str(dataset.data.iloc[position].get("image_path", "")) if "image_path" in dataset.data else ""
            if raw_paths and not raw_paths.lstrip().startswith("["):
                continue
            try:
                prompt, task = build_public_task(dataset, name, position, embedded_dir=embedded_dir)
            except (OSError, ValueError, KeyError, TypeError):
                continue
            if task["image_count"] < 2:
                continue
            examples.append({
                "row_position": position, "official_sample_id": task["dataset_index"],
                "input_image_hashes": [image["identity"] for image in task["images"]],
                "image_sizes": [[image.get("width"), image.get("height")] for image in task["images"]],
                "image_count": task["image_count"], "formatted_prompt_hash": task["prompt_sha256"],
                "interleaving": task["interleaving"], "task_type": task["task_type"],
                "answer_format": task["answer_format"],
                "prompt_matches_full_row": _full_row_signature(dataset, name, position) == [
                    (part["type"], part["value"] if part["type"] == "text" else None) for part in prompt],
                "group_id": None, "subtype": candidate["subtype"], "added_for": "multi_image_coverage",
            })
            multi_image_note = f"Added row {position} (first multi-image row in the frozen order)"
            break
        else:
            multi_image_note = "No multi-image row found in this split"
    subtypes_all = sorted({str(c["subtype"]) for c in candidate_order(name, dataset.data, seed)}) if spec.subtype_column else []
    represented = sorted({str(e["subtype"]) for e in examples}) if spec.subtype_column else []
    return {
        "dataset_id": name,
        "display_name": spec.display_name,
        "tier": spec.tier,
        "domain": spec.domain,
        "split": spec.official_split,
        "selection_seed": seed,
        "selection_rule": ("complete HallusionBench (l2-category, set_id) groups in seeded order"
                           if spec.group_rule else
                           f"seeded stratified round-robin over '{spec.subtype_column}'" if spec.subtype_column
                           else "seeded permutation"),
        "requested_count": count,
        "dataset_rows": len(dataset.data),
        "examples": examples,
        "selected_question_count": len(examples),
        "complete_group_count": len(selected) if spec.group_rule else None,
        "subtype_column": spec.subtype_column,
        "subtypes_represented": represented,
        "subtypes_untested": [s for s in subtypes_all if s not in represented],
        "exclusions": excluded,
        "multi_image_coverage": multi_image_note,
        "selection_independent_of_outcomes": True,
        "purpose": "benchmark coverage and functionality (development examples, not held-out performance evidence)",
    }
