#!/usr/bin/env python3
"""Archive the frozen source and research evidence, with SHA-256 manifests."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.research.experiments import digest
from openvlharness.parsec_vl.research.final_study import TIERS, verify
from package_submission import build


def pack(root, prior, out):
    for tier in TIERS:
        verify(root / tier)
    out = out.resolve()
    if out.exists():
        raise FileExistsError("Choose a fresh archive directory")
    docs = root / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "docs/ICAPS2027_FINAL_RESEARCH_REPORT.md", docs / "ICAPS2027_FINAL_RESEARCH_REPORT.md")
    shutil.copytree(ROOT / "docs/icaps2027/final", docs / "icaps2027/final", dirs_exist_ok=True)
    out.mkdir(parents=True)
    source = out / "source.zip"
    build(ROOT, source)
    identity = json.loads((root / "heldout/identity.json").read_bytes())
    with zipfile.ZipFile(source) as archive:
        if archive.testzip() is not None:
            raise ValueError("Source archive CRC check failed")
        for path, sha in identity["source_files"].items():
            if digest(archive.read(f"parsec-vl/{path}")) != sha:
                raise ValueError(f"Packaged source differs from frozen source for {path}")
    with tarfile.open(out / "evidence.tar.gz", "w:gz") as archive:
        for path in sorted(root.iterdir()):
            if not out.is_relative_to(path.resolve()) and not (path / "SHA256SUMS").is_file():
                archive.add(path, f"outputs/parsec_vl/icaps2027-last-stand/{path.name}")
        for tier in ("heldout", "analytical", "fixtures"):
            archive.add(prior / tier, f"outputs/parsec_vl/icaps2027-continuation/{tier}")
    with zipfile.ZipFile(out / "review-evidence.zip", "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted((root / "publication").rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(root))
        for tier in ("analytical", "pilot", "heldout", "stress", "planning", "robustness"):
            for name in ("manifest.json", "settings.json", "results.json"):
                archive.write(root / tier / name, f"{tier}/{name}")
    entries = [p for p in sorted(out.iterdir()) if not p.name.endswith(".sha256")]
    (out / "SHA256SUMS").write_text("".join(f"{digest(p.read_bytes())}  {p.name}\n" for p in entries))
    print(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--prior", type=Path, default=Path("outputs/parsec_vl/icaps2027-continuation"))
    args = parser.parse_args()
    pack(args.root, args.prior, args.out)


if __name__ == "__main__":
    main()
