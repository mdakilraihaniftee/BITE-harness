"""Inventory and verify prepared campaign assets without making network requests."""

import argparse
import json
import os
from pathlib import Path

from evaluation_kit.dataset.benchmark_suite import local_status
from openvlharness.parsec_vl.agentic import datasets
from openvlharness.parsec_vl.agentic.run_identity import REPO, file_sha256
from openvlharness.parsec_vl.agentic.suite import RETAINED_RUN
from scripts.download_models import MODELS

MODEL_FILES = {
    "qwen": ("config.json", "tokenizer.json", "model.safetensors.index.json"),
    "ocr": ("config.json", "tokenizer.json", "model.safetensors"),
    "depth": ("config.json", "model.safetensors"),
    "sam3": ("config.json", "sam3.pt"),
}


def roots():
    return {
        "data": datasets.data_root(),
        "hub": Path(os.environ.get("HF_HUB_CACHE") or REPO / ".cache/huggingface/hub"),
        "retained": RETAINED_RUN,
    }


def model_snapshot(hub: Path, name: str) -> Path:
    repo, revision = MODELS[name]
    return hub / ("models--" + repo.replace("/", "--")) / "snapshots" / revision


def selected_paths(root: dict[str, Path]) -> dict[str, set[Path]]:
    paths = {group: set() for group in root}
    for name in ("FINAL_NUMBERS_FREEZE.json", "FINAL_CLAIMS.json"):
        evidence = root["retained"] / name
        if not evidence.is_file():
            raise RuntimeError(f"Missing retained mathematical evidence: {evidence}")
        paths["retained"].add(evidence)
    for name in (*datasets.MAIN, *datasets.SUPPLEMENTARY):
        status = local_status(name)
        if status["local_data_status"] != "PREPARED":
            raise RuntimeError(f"{name}: {status}")
        paths["data"].add(datasets.tsv_path(name))
        spec = datasets.spec(name)
        if spec and spec.image_archive:
            image_dir = root["data"] / "images" / Path(spec.image_archive).stem
            paths["data"].update(p for p in image_dir.rglob("*") if p.is_file())
    paths["data"].update(p for p in (root["data"] / "GLIP").rglob("*") if p.is_file())

    for name, (repo, revision) in MODELS.items():
        snapshot = model_snapshot(root["hub"], name)
        base = snapshot.parent.parent
        ref = base / "refs/main"
        if not ref.is_file() or ref.read_text().strip() != revision:
            raise RuntimeError(f"{repo} requires an offline main ref at {revision}: {ref}")
        paths["hub"].add(ref)
        required = list(MODEL_FILES[name])
        if name == "qwen" and (index := snapshot / "model.safetensors.index.json").is_file():
            required.extend(set(json.loads(index.read_text())["weight_map"].values()))
        for filename in required:
            if not (snapshot / filename).is_file():
                raise RuntimeError(f"Incomplete {repo} snapshot: {snapshot / filename}")
        for p in snapshot.rglob("*"):
            if p.is_symlink():
                resolved = p.resolve(strict=True)
                if not resolved.is_relative_to(base / "blobs") or not resolved.is_file():
                    raise RuntimeError(f"Unexpected Hugging Face blob location for {p}")
                paths["hub"].add(resolved)
            if p.is_file():
                paths["hub"].add(p)
    return paths


def inventory(root: dict[str, Path], manifest: Path) -> None:
    result = {}
    for group, paths in selected_paths(root).items():
        records = {}
        for path in sorted(paths):
            record = {"link": os.readlink(path)} if path.is_symlink() else {
                "bytes": path.stat().st_size, "sha256": file_sha256(path),
            }
            records[path.relative_to(root[group]).as_posix()] = record
        result[group] = records
    manifest.write_text(json.dumps(result, indent=2) + "\n")


def verify_manifest(root: dict[str, Path], manifest: Path) -> None:
    payload = json.loads(manifest.read_text())
    for group, paths in selected_paths(root).items():
        records = payload[group]
        if any(path.relative_to(root[group]).as_posix() not in records for path in paths):
            raise RuntimeError(f"Asset manifest does not cover required {group} paths")
        for name, record in records.items():
            relative = Path(name)
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError(f"Invalid manifest path {name}")
            path = root[group] / relative
            if "link" in record:
                valid = path.is_symlink() and path.is_file() and os.readlink(path) == record["link"]
            else:
                valid = (path.is_file() and path.stat().st_size == record["bytes"]
                         and file_sha256(path) == record["sha256"])
            if not valid:
                raise RuntimeError(f"Missing or changed asset: {path}")


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("list", "inventory", "verify", "files"))
    cli.add_argument("--manifest", type=Path)
    cli.add_argument("--group", choices=("data", "hub", "retained"))
    args = cli.parse_args()
    if args.mode != "list" and args.manifest is None:
        cli.error("--manifest is required")
    if args.mode == "files" and args.group is None:
        cli.error("files requires --group")
    root = roots()
    if args.mode == "inventory":
        inventory(root, args.manifest)
    elif args.mode == "verify":
        verify_manifest(root, args.manifest)
    elif args.mode == "files":
        for path in json.loads(args.manifest.read_text())[args.group]:
            print(path)
    else:
        for group, paths in selected_paths(root).items():
            total = sum(p.stat().st_size for p in paths if not p.is_symlink())
            print(f"{group}: {len(paths)} entries, {total} bytes at {root[group]}")


if __name__ == "__main__":
    main()
