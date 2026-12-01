"""PARSEC dataset discovery and public prompt preparation around the existing registry."""

from __future__ import annotations

import base64
import binascii
import hashlib
import io
import json
import os
import re
import shlex
import string
from copy import copy
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

from PIL import Image

from . import DATASET_CLASSES, build_dataset
from .benchmark_catalog import BENCHMARKS, DOMAINS, TIERS, tool_profile as catalog_tool_profile
from .hf_release import HF_SPLITS, hf_tsv_url
from .local_access import local_only

MAIN = {
    "perception": "FSC147_val CountQA FSCD_147_bbox_val FSCD_LVIS_bbox_val ODinW13_bbox_val_qwen3",
    "search": "MMSearch MMSearchPlus RealXBench FVQA_test hle BrowseCompVL",
    "vqa": "RealWorldQA SimpleVQA HallusionBench FREAK_VQA FREAK_MCQ VStarBench",
    "spatial": "MMSIBench_wo_circular ERQA EmbSpatialBench SparBench_tiny MindCubeBench_tiny_raw_qa",
}
MAIN_DOMAINS = {name: domain for domain, names in MAIN.items() for name in names.split()}
APPENDIX = frozenset(["MMBrowseComp", "VDRBench", "VisBrowseBench", "Infoseek_GDM_test", "EncyclopedicVQA_test"])
SEARCH_SUBSETS = frozenset(["FVQA_test_300", "Infoseek_GDM_test_300", "EncyclopedicVQA_test_300"])
LOADERS = {}
for cls in DATASET_CLASSES:
    for name in cls.supported_datasets():
        LOADERS.setdefault(name, cls)

SPECIAL = {
    "index", "question", "image", "image_path", "hint", *string.ascii_uppercase,
}
LOADER_PUBLIC_FIELDS = {
    "FREAKMCQDataset": {"prompt"},
    "FREAKVQADataset": {"prompt"},
    "ERQABench": {"visual_indices"},
    "EmbSpatialBench": {"options"},
    "MindCubeBench": {"input_prompt"},
    "SparBench": {"task"},
}
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")
SCHEMA = "studio.dataset-task.v2"


@dataclass(frozen=True)
class Benchmark:
    dataset_id: str
    display_name: str
    research_domain: str
    task_type: str
    split: str | None
    paper_membership: str
    loader_class: str
    input_modality: str
    answer_type: str
    official_metrics: str
    judge_requirement: str
    tool_profile: str
    service_dependencies: tuple[str, ...]
    source: str | None
    display_tier: str = "INHERITED"
    answer_format: str = "text"
    evaluation_method: str = "loader-specific"
    required_capabilities: tuple[str, ...] = ()
    optional_capabilities: tuple[str, ...] = ()
    supports_multiple_images: bool = False
    license_information: str = "See the original dataset terms"
    parent: str | None = None


_MEMBERSHIP = {"TABLE1": "PAPER_MAIN", "EXTENDED": "PAPER_APPENDIX", "SUBSET": "OFFICIAL_SUBSET"}
_ANSWER_TYPES = {"bounding_boxes": "boxes", "category_labeled_boxes": "boxes", "multiple_choice": "choice"}


def benchmark(name: str) -> Benchmark:
    if not NAME.fullmatch(name):
        raise ValueError("Invalid dataset identifier")
    spec = BENCHMARKS.get(name)
    if spec is not None:
        cls = LOADERS.get(name)
        searchy = spec.domain == "search" or "text_search" in spec.optional_capabilities
        return Benchmark(
            name, spec.display_name, spec.domain, spec.task_type, spec.official_split,
            _MEMBERSHIP[spec.tier], cls.__name__ if cls else "custom TSV", getattr(cls, "MODALITY", "IMAGE"),
            _ANSWER_TYPES.get(spec.answer_format, spec.answer_format), spec.official_metrics,
            spec.judge_requirement, catalog_tool_profile(name),
            ("model", "tool router") + (("text search", "webpage visit") if searchy else ()),
            spec.dataset_source, spec.tier, spec.answer_format, spec.evaluation_method,
            spec.required_capabilities, spec.optional_capabilities, spec.supports_multiple_images,
            spec.license_information, spec.parent,
        )
    cls = LOADERS.get(name)
    loader = cls.__name__ if cls else "custom TSV"
    task = getattr(cls, "TYPE", "VQA")
    domain = MAIN_DOMAINS.get(name, "additional")
    membership = "PAPER_MAIN" if name in MAIN_DOMAINS else "INHERITED_UNTESTED"
    answer, metric, judge = "text", "loader-specific", "loader-specific"
    if loader in {"FSC147Dataset", "PixmoCount", "CountQA"}:
        domain, answer, metric, judge = "perception", "integer_count", "exact match, MAE, RMSE", "none"
    elif loader in {"LVISBBoxDataset", "LVISMaskDataset", "ODinWBBoxDataset", "FSCD147BBoxDataset", "FSCDLVISBBoxDataset"}:
        domain, answer, metric, judge = "perception", "boxes", "box AP", "none"
        if loader == "LVISMaskDataset":
            answer, metric = "masks", "mask and bbox IoU metrics"
        if loader == "ODinWBBoxDataset":
            metric = "per-domain box AP and mean across domains"
    elif domain == "search" or name in APPENDIX | SEARCH_SUBSETS:
        domain, metric, judge = "search", "judged accuracy", "required"
    elif loader in {"SparBench", "MindCubeBench", "MMSIBench", "ERQABench", "EmbSpatialBench"}:
        domain = "spatial"
        answer, metric, judge = ("mixed", "task accuracy or MRA", "optional") if loader == "SparBench" else (
            "choice", "option accuracy", "optional"
        )
    elif task in {"MCQ", "Y/N"}:
        answer, metric, judge = ("choice", "option accuracy", "fallback") if task == "MCQ" else (
            "yes_no", "grouped aAcc/fAcc/qAcc" if name == "HallusionBench" else "loader-specific yes/no", "fallback"
        )
    elif loader in {"SimpleVQA", "SimpleVQA_300", "FREAKVQADataset"}:
        domain, metric, judge = "vqa", "judged accuracy", "required"
    if name in APPENDIX:
        membership = "PAPER_APPENDIX"
    elif name not in MAIN_DOMAINS and (domain != "additional" or name in HF_SPLITS):
        membership = "ADDITIONAL_SUPPORTED"
    if cls is None:
        membership, metric, judge = "CUSTOM", "unavailable unless supplied", "not applicable"
    scope = re.search(r"(?:^|_)(train|val|test|dev)(?:_|$)", name, flags=re.IGNORECASE)
    source = getattr(cls, "DATASET_URL", {}).get(name) or (hf_tsv_url(name) if name in HF_SPLITS else None)
    source = {"CountQA": "https://huggingface.co/datasets/Jayant-Sravan/CountQA"}.get(name, source)
    if loader == "PixmoCount":
        source = "https://huggingface.co/datasets/allenai/pixmo-count"
    profile = "configs/local_qwen_search.yaml" if domain == "search" else "examples/local_grounding_tools.yaml"
    dependencies = ("model", "text search", "reverse image search", "webpage extraction") if domain == "search" else ("model",)
    task_type = "ocr" if name.startswith(("TextVQA", "DocVQA", "OCRVQA")) else answer
    if name.startswith("ChartQA"):
        task_type = "chart"
    return Benchmark(name, name, domain, task_type, scope[1].lower() if scope else None, membership,
                     loader, getattr(cls, "MODALITY", "IMAGE"), answer, metric, judge, profile, dependencies, source)


def dataset_root() -> Path:
    return Path(os.environ.setdefault("LMUData", "data")).expanduser().resolve()


def table_path(name: str) -> Path:
    benchmark(name)
    return dataset_root() / f"{'MMStar' if name == 'MMStar_v2' else name}.tsv"


def catalog(domain: str | None = None) -> list[dict]:
    root = dataset_root()
    names = sorted(set(LOADERS) | {p.stem for p in root.glob("*.tsv") if NAME.fullmatch(p.stem)})
    records = []
    for name in names:
        info = benchmark(name)
        if domain and info.research_domain != domain:
            continue
        path = table_path(name)
        from .benchmark_suite import local_status

        records.append({
            **asdict(info),
            "domain_label": DOMAINS.get(info.research_domain, info.research_domain),
            "tier_label": TIERS.get(info.display_tier, info.display_tier),
            "data_status": "TABLE_PRESENT" if path.is_file() else "DATA_MISSING",
            "local_data_status": local_status(name)["local_data_status"],
            "eval_status": "EXPERIMENTAL" if info.paper_membership == "INHERITED_UNTESTED" else "REQUIRES_PREDICTIONS",
        })
    return records


def load_local_dataset(name: str):
    path = table_path(name)
    explicit_jsonl = name == "MMBrowseComp" and os.environ.get("MMBROWSECOMP_JSONL")
    if not path.is_file() and not explicit_jsonl:
        raise FileNotFoundError(f"{name}: local TSV missing at {path}. Run datasets prepare explicitly.")
    with local_only():
        return build_dataset(name)


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


_FILE_DIGESTS: dict[tuple[str, int, int], str] = {}


def _file_digest(path: Path) -> str:
    """SHA-256 of a file, cached by (path, size, mtime) for large dataset tables."""
    stat = path.stat()
    key = (str(path.resolve()), stat.st_size, stat.st_mtime_ns)
    if key not in _FILE_DIGESTS:
        with path.open("rb") as stream:
            _FILE_DIGESTS[key] = hashlib.file_digest(stream, "sha256").hexdigest()
    return _FILE_DIGESTS[key]


def _image_size(value: str) -> tuple[int, int] | None:
    try:
        if value.startswith("data:"):
            source = io.BytesIO(base64.b64decode(value.split(",", 1)[1]))
        elif value.startswith(("http://", "https://")):
            return None
        else:
            source = value
        with Image.open(source) as image:
            return image.size
    except (OSError, ValueError, binascii.Error):
        return None


def _image(value: str, image_root: Path, embedded_dir: Path | None) -> tuple[str, str]:
    if value.startswith(("http://", "https://")):
        url = urlsplit(value)
        if not url.hostname or url.username or url.password:
            raise ValueError("Dataset image URL must be HTTP(S) without user information")
        return value, "url:" + _digest(value.encode())
    if not value.startswith("data:"):
        path = Path(value)
        # Encoded images can exceed the filesystem's single-name limit.
        if len(value) < 4096:
            for candidate in (path, image_root / path):
                if candidate.is_file():
                    candidate = candidate.resolve()
                    with Image.open(candidate) as image:
                        image.verify()
                    return str(candidate), "sha256:" + _file_digest(candidate)
    try:
        payload = value.removeprefix("base64:")
        if value.startswith("data:"):
            header, payload = value.split(",", 1)
            if not (header.startswith("data:image/") and header.endswith(";base64")):
                raise ValueError("Unsupported data image encoding")
        raw = base64.b64decode(payload, validate=True)
        with Image.open(io.BytesIO(raw)) as image:
            kind = image.format
            image.verify()
    except (OSError, ValueError, binascii.Error) as exc:
        raise ValueError("Dataset image is missing or is not a supported image") from exc
    digest = _digest(raw)
    mime = {"JPEG": "jpeg", "PNG": "png", "WEBP": "webp", "GIF": "gif"}.get(kind)
    if mime is None:
        raise ValueError(f"Unsupported embedded image format: {kind}")
    if embedded_dir is None:
        return f"data:image/{mime};base64,{payload}", "sha256:" + digest
    embedded_dir.mkdir(parents=True, exist_ok=True)
    path = (embedded_dir / f"{digest}.{mime}").resolve()
    if not path.exists():
        with NamedTemporaryFile(dir=embedded_dir, delete=False) as stream:
            stream.write(raw)
        Path(stream.name).replace(path)
    return str(path), "sha256:" + digest


def build_public_task(
    dataset, name: str, position: int, *, embedded_dir: Path | None = None, seal=False
):
    """Build an ordered official prompt from a projection of just the public data."""
    if dataset is None or not 0 <= position < len(dataset.data):
        raise ValueError(f"Row {position} is outside the available positions for {name}")
    cls = type(dataset).__name__
    spec = BENCHMARKS.get(name)
    allow = SPECIAL | LOADER_PUBLIC_FIELDS.get(cls, set()) | set(spec.public_fields if spec else ())
    public_columns = [field for field in dataset.data.columns if field in allow]
    public = dataset if seal else copy(dataset)
    public.data = dataset.data.loc[:, public_columns]
    row = public.data.iloc[position]
    with local_only():
        raw = public.build_prompt(row if cls == "SparBench" else position)
    if not isinstance(raw, list) or not raw:
        raise ValueError("The dataset returned an empty or unsupported prompt")
    prompt, identity, images = [], [], []
    for part in raw:
        kind = part.get("type")
        value = part["value"]
        if kind == "image":
            value, fingerprint = _image(str(value), Path(getattr(dataset, "img_root", ".")), embedded_dir)
            images.append({"alias": f"input_image_{len(images) + 1}", "identity": fingerprint})
            size = _image_size(value)
            if size is not None:
                images[-1]["width"], images[-1]["height"] = size
            identity.append((kind, fingerprint))
        elif kind == "text" and isinstance(value, str):
            identity.append((kind, value))
        else:
            raise ValueError(f"Unsupported dataset prompt item: {kind!r}")
        prompt.append({"type": kind, "value": value})
    text = "\n".join(p["value"] for p in prompt if p["type"] == "text")
    if not text.strip():
        raise ValueError("The dataset prompt contains no question or instructions")
    info = benchmark(name)
    source = getattr(dataset, "data_path", None) or getattr(dataset, "_jsonl_path", None)
    if not source and name == "MMBrowseComp":
        source = os.environ.get("MMBROWSECOMP_JSONL")
    if not source and cls in {item.__name__ for item in DATASET_CLASSES}:
        source = table_path(name)
    task_type = info.task_type
    if info.paper_membership == "CUSTOM" and cls == "CustomMCQDataset":
        task_type = "choice"
    return prompt, {
        "schema_version": SCHEMA,
        "dataset": name, "split": info.split, "row_position": position,
        "dataset_index": str(row.get("index", position)), "question": text,
        "prompt_sha256": _digest(json.dumps(identity, ensure_ascii=False).encode()),
        "dataset_revision": _file_digest(Path(source)) if source and Path(source).is_file() else None,
        "images": images, "image_count": len(images),
        "domain": info.research_domain, "task_type": task_type,
        "display_name": info.display_name, "tier": info.display_tier,
        "answer_format": info.answer_format if info.paper_membership != "CUSTOM" else task_type,
        "evaluation_protocol": info.evaluation_method, "official_metrics": info.official_metrics,
        "judge_requirement": info.judge_requirement,
        "eligible_capabilities": sorted(set(info.required_capabilities) | set(info.optional_capabilities)),
        "public_question": str(row["question"]) if "question" in row and isinstance(row["question"], str) else None,
        "interleaving": [part["type"] for part in prompt],
        "ground_truth_policy": "sealed_not_passed_to_runtime_or_persisted_run",
    }


def verify_public_task(dataset, task: dict) -> None:
    _, rebuilt = build_public_task(dataset, task["dataset"], int(task["row_position"]))
    fields = ("dataset_index", "prompt_sha256", "dataset_revision")
    keys = ("alias", "identity")
    images = [{key: item.get(key) for key in keys} for item in task.get("images", [])]
    expected = [{key: item.get(key) for key in keys} for item in rebuilt["images"]]
    if any(task.get(key) != rebuilt[key] for key in fields) or images != expected:
        raise ValueError("Dataset revision, row, or public prompt does not match the recorded task.")


def public_preview(dataset, name: str, position: int, index: str | None = None) -> dict:
    if dataset is None:
        raise ValueError("Dataset is not prepared")
    if index is not None:
        if "index" not in dataset.data:
            raise ValueError("This dataset has no stable index column")
        positions = [i for i, value in enumerate(dataset.data["index"]) if str(value) == index]
        if len(positions) != 1:
            raise ValueError("The stable index is missing or ambiguous")
        position = positions[0]
    prompt, task = build_public_task(dataset, name, position)
    preview = []
    for part in prompt:
        value = part["value"]
        if part["type"] == "text":
            preview.append(part)
            continue
        if value.startswith(("http://", "https://")):
            preview.append({"type": "image", "value": None})
            continue
        source = io.BytesIO(base64.b64decode(value.split(",", 1)[1])) if value.startswith("data:") else value
        with Image.open(source) as image:
            image.thumbnail((400, 400))
            buffer = io.BytesIO()
            image.convert("RGB").save(buffer, format="JPEG", quality=85)
        encoded = base64.b64encode(buffer.getvalue()).decode()
        preview.append({"type": "image", "value": f"data:image/jpeg;base64,{encoded}"})
    return {
        "task": task, "parts": preview, "rows": len(dataset.data),
        "command": f"bash scripts/run_studio_dataset_task.sh {shlex.quote(name)} {position}",
    }


def materialize_remote_images(prompt, metadata, embedded_dir: Path) -> None:
    """Use the core input normalizer once, then give all workers the same bytes."""
    from openvlharness.input import normalize_input

    index = 0
    for part in prompt:
        if part["type"] != "image":
            continue
        image = metadata["images"][index]
        index += 1
        if not part["value"].startswith(("http://", "https://")):
            continue
        normalized, _ = normalize_input([part], "")
        path, content = _image(normalized[0]["value"], Path("."), embedded_dir)
        part["value"] = path
        image["content_identity"] = content
