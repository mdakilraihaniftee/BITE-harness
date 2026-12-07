"""Centralized dataset registry over the existing OpenVLHarness evaluation kit.

No new loaders: metadata, splits, scorers and licenses come from
``evaluation_kit.dataset.benchmark_catalog.BENCHMARKS``; readiness from
``benchmark_suite.local_status``; prompts and images from ``parsec.build_public_task``
(the public projection that seals evaluator-only columns). This module adds the
experiment-specific roles (main / supplementary / search), the per-experiment full
targets, cached dataset revisions (TSV sha256) and a light metadata frame (all columns
except embedded base64 images) used for deterministic sampling.

Ground-truth columns are present in the metadata frame only so that scoring can read
them; sampling never uses them and nothing derived from them reaches a scheduler.
"""

from __future__ import annotations

import ast
import json
import os
from pathlib import Path
from typing import Any

from .checkpoints import atomic_write_json, read_json
from .run_identity import REPO, file_sha256

MAIN = ("CountQA", "FREAK_MCQ", "VStarBench", "RealWorldQA", "SparBench_tiny", "MMSIBench_wo_circular")
SUPPLEMENTARY = ("FSC147_val", "FSCD_LVIS_bbox_val", "ERQA", "MindCubeBench_tiny_raw_qa", "EmbSpatialBench",
                 "HallusionBench", "FREAK_VQA", "PixmoCount_val", "ODinW13_bbox_val_qwen3")
SEARCH = ("FVQA_test", "RealXBench", "MMSearch", "MMSearchPlus", "BrowseCompVL")
CANONICAL = {
    "CountQA": "CountQA", "FREAK_MCQ": "FREAK-MCQ", "VStarBench": "V* Bench", "RealWorldQA": "RealWorldQA",
    "SparBench_tiny": "SparBench-Tiny", "MMSIBench_wo_circular": "MMSI-Bench", "FSC147_val": "FSC-147",
    "FSCD_LVIS_bbox_val": "FSCD-LVIS", "ERQA": "ERQA", "MindCubeBench_tiny_raw_qa": "MindCube-Tiny",
    "EmbSpatialBench": "EmbSpatial-Bench", "HallusionBench": "HallusionBench", "FREAK_VQA": "FREAK-VQA",
    "PixmoCount_val": "PixMoCount", "ODinW13_bbox_val_qwen3": "ODinW-13", "FVQA_test": "FVQA",
    "RealXBench": "RealX-Bench", "MMSearch": "MMSearch", "MMSearchPlus": "MMSearch-Plus",
    "BrowseCompVL": "BrowseComp-VL",
}
SHORT = {"vstar": "VStarBench", "erqa": "ERQA", "countqa": "CountQA", "realworldqa": "RealWorldQA",
         "freak_mcq": "FREAK_MCQ", "sparbench": "SparBench_tiny", "mmsi": "MMSIBench_wo_circular",
         "hallusionbench": "HallusionBench", "fsc147": "FSC147_val", "mindcube": "MindCubeBench_tiny_raw_qa"}
# Datasets whose every row has at least two images (verified on the local TSVs).
MULTI_IMAGE = {"SparBench_tiny": None, "MMSIBench_wo_circular": 2, "ERQA": 2, "MindCubeBench_tiny_raw_qa": 2,
               "EmbSpatialBench": 2}
CACHE = REPO / "outputs" / "parsec_vl" / "icaps2027-agentic-experiments" / "_cache"


# The evaluation kit defaults LMUData to the RELATIVE path "data" (dataset/parsec.py); datasets
# whose image paths are rebuilt from LMUDataRoot() (MindCube) then resolve against the wrong
# directory. scripts/env.sh exports an absolute path; this makes plain `python` runs agree.
_lmu = os.environ.get("LMUData")
if not _lmu:
    os.environ["LMUData"] = str(REPO / "data")
elif not os.path.isabs(os.path.expanduser(_lmu)):
    os.environ["LMUData"] = str((REPO / _lmu).resolve())


def resolve(name: str) -> str:
    return SHORT.get(name.lower(), name)


def data_root() -> Path:
    return Path(os.environ.get("LMUData") or REPO / "data")


def spec(name: str):
    from evaluation_kit.dataset.benchmark_catalog import BENCHMARKS

    return BENCHMARKS.get(name)


def role(name: str) -> str:
    return "main" if name in MAIN else "supplementary" if name in SUPPLEMENTARY else "search" if name in SEARCH else "other"


def tsv_path(name: str) -> Path:
    s = spec(name)
    return data_root() / (s.release_tsv if s is not None and s.release_tsv else f"{name}.tsv")


def revision(name: str) -> str | None:
    """sha256 of the local TSV, cached by (size, mtime)."""
    path = tsv_path(name)
    if not path.is_file():
        return None
    stat = path.stat()
    cache_path = CACHE / "revisions.json"
    cache = read_json(cache_path, {}) or {}
    key = f"{name}|{stat.st_size}|{int(stat.st_mtime)}"
    if key not in cache:
        cache[key] = file_sha256(path)
        try:
            atomic_write_json(cache_path, cache)
        except OSError:
            pass
    return cache[key]


def metadata_frame(name: str):
    """All TSV columns except embedded images (fast; used for sampling and scoring)."""
    import pandas as pd

    path = tsv_path(name)
    frame = pd.read_csv(path, sep="\t", usecols=lambda c: c != "image", low_memory=False, keep_default_na=False)
    frame["index"] = frame["index"].astype(str)
    return frame


VARIABLE_IMAGE = ("ERQA",)   # per-item image counts vary (ERQA: 287 of 400 items have one image)
_COUNTS: dict[str, dict[str, int]] = {}


def _variable_counts(name: str) -> dict[str, int]:
    """True per-item image counts from the dataset's image column, cached (computed once)."""
    if name in _COUNTS:
        return _COUNTS[name]
    path = CACHE / f"image_counts_{name}.json"
    data = None
    if path.is_file():
        data = json.loads(path.read_text())
    if not data:
        frame = load(name).data
        data = {}
        for idx, raw in zip(frame["index"], frame["image"]):
            text = str(raw).strip()
            try:
                data[str(idx)] = max(1, len(ast.literal_eval(text))) if text.startswith("[") else 1
            except (ValueError, SyntaxError):
                data[str(idx)] = 1
        atomic_write_json(path, data)
    _COUNTS[name] = data
    return data


def image_count(name: str, row) -> int:
    if name in VARIABLE_IMAGE:
        n = _variable_counts(name).get(str(row.get("index")))
        if n:
            return int(n)
    if name in MULTI_IMAGE:
        if name == "SparBench_tiny":
            return 1 if str(row.get("img_type", "")) == "single_view" else 2
        return MULTI_IMAGE[name] or 2
    raw = str(row.get("image_path", "") or "")
    if raw.strip().startswith("["):
        try:
            return max(1, len(ast.literal_eval(raw)))
        except (ValueError, SyntaxError):
            return 1
    return 1


def registry_entry(name: str, *, with_counts: bool = False) -> dict[str, Any]:
    from evaluation_kit.dataset.benchmark_catalog import RELEASE_REPO, RELEASE_REVISION
    from evaluation_kit.dataset.benchmark_suite import local_status

    s = spec(name)
    status = local_status(name)
    entry = {
        "canonical_name": CANONICAL.get(name, name),
        "local_dataset_id": name,
        "role": role(name),
        "upstream_repository": RELEASE_REPO,
        "release_revision": RELEASE_REVISION,
        "release_revision_note": "pinned in benchmark_catalog; local TSV identity is its sha256 (revision field)",
        "split": getattr(s, "official_split", None),
        "task_category": getattr(s, "task_type", None),
        "domain": getattr(s, "domain", None),
        "input_modality": "multi_image" if (s and s.supports_multiple_images) or name in MULTI_IMAGE else "image",
        "answer_format": getattr(s, "answer_format", None),
        "scorer": getattr(s, "evaluation_method", None),
        "official_metrics": getattr(s, "official_metrics", None),
        "judge_requirement": getattr(s, "judge_requirement", None),
        "required_tools": list(getattr(s, "required_capabilities", ()) or ()),
        "optional_tools": list(getattr(s, "optional_capabilities", ()) or ()),
        "external_service_requirements": ["text_search", "web_visit"] if name in SEARCH else [],
        "grouping_requirement": getattr(s, "group_rule", None),
        "subtype_column": getattr(s, "subtype_column", None),
        "license": getattr(s, "license_information", None),
        "local_cache": str(tsv_path(name)),
        "preparation_status": status.get("local_data_status"),
        "preparation_note": status.get("reason"),
    }
    if with_counts and status.get("local_data_status") == "PREPARED":
        frame = metadata_frame(name)
        entry["available_sample_count"] = int(len(frame))
        entry["revision"] = revision(name)
    return entry


def registry(names=None, *, with_counts: bool = False) -> list[dict[str, Any]]:
    names = names or (*MAIN, *SUPPLEMENTARY, *SEARCH)
    return [registry_entry(n, with_counts=with_counts) for n in names]


def load(name: str):
    from evaluation_kit.dataset.parsec import load_local_dataset

    return load_local_dataset(name)


def public_example(name: str, position: int, embedded_dir: Path, dataset=None) -> tuple[list, dict]:
    """(prompt items with local image paths, public task metadata) — ground truth sealed."""
    from evaluation_kit.dataset.parsec import build_public_task

    dataset = dataset if dataset is not None else load(name)
    return build_public_task(dataset, name, position, embedded_dir=Path(embedded_dir))


def write_registry(path: Path, names=None) -> list[dict]:
    rows = registry(names, with_counts=True)
    atomic_write_json(path, {"datasets": rows})
    return rows


def registry_markdown(rows: list[dict]) -> str:
    head = "| Benchmark | Local id | Role | Split | Samples | Answer format | Scorer | Judge | Grouping | Status |\n"
    head += "|---|---|---|---|---:|---|---|---|---|---|\n"
    for r in rows:
        head += (f"| {r['canonical_name']} | `{r['local_dataset_id']}` | {r['role']} | {r['split']} | "
                 f"{r.get('available_sample_count', '-')} | {r['answer_format']} | {str(r['scorer'])[:48]} | "
                 f"{r['judge_requirement']} | {r['grouping_requirement'] or '-'} | {r['preparation_status']} |\n")
    return head


def dumps(value) -> str:
    return json.dumps(value, indent=1, default=str)
