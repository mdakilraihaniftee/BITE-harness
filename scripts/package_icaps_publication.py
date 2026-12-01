#!/usr/bin/env python3
"""Assemble checksummed source, complementary evidence and a blind results export."""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.research.experiments import digest, save
from openvlharness.parsec_vl.research.publication_study import TIERS, environment, verified
from package_submission import build


def package(out, delivery):
    out, delivery = out.resolve(), delivery.resolve()
    for tier in TIERS:
        verified(out, tier)
    if not (out / "independent-audit.json").is_file():
        raise ValueError("Run the independent publication audit first")
    directory = out / "docs/icaps2027"
    directory.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "docs/icaps2027/final", directory / "final", dirs_exist_ok=True)
    for name in ("CONTINUATION_LITERATURE.md", "LITERATURE.md"):
        shutil.copyfile(ROOT / "docs/icaps2027" / name, directory / name)
    shutil.copyfile(ROOT / "docs/ICAPS2027_PUBLICATION_RESEARCH_REPORT.md", out / "REPORT.md")
    prereg = json.loads((out / "preregistration.json").read_bytes())
    versions = subprocess.check_output([sys.executable, "-m", "pip", "list", "--format=freeze"],
                                       text=True, env={**os.environ, "PIP_NO_INDEX": "1",
                                                       "PIP_DISABLE_PIP_VERSION_CHECK": "1"}).splitlines()
    flags = (Path("/proc/cpuinfo").read_text() if Path("/proc/cpuinfo").exists() else "")
    mem = (Path("/proc/meminfo").read_text() if Path("/proc/meminfo").exists() else "")
    save(out / "environment.json", {**environment(), "versions": versions, "machine": platform.machine(),
         "logical_cpus": os.cpu_count(), "cpu_model": next((line.split(":",1)[1].strip()
                    for line in flags.splitlines() if line.startswith("model name")), None),
         "memory": [line for line in mem.splitlines() if line.startswith(("MemAvailable:", "MemTotal:"))],
         "gpu_state": "NVIDIA driver inaccessible; zero external calls or new GPU inference",
         "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
         "preregistration_sha256": digest((out / "preregistration.json").read_bytes()),
         "frozen_source_entries": len(prereg["source"])})
    delivery.mkdir(parents=True, exist_ok=False)
    source = delivery / "source.zip"
    build(ROOT, source)
    with zipfile.ZipFile(source) as archive:
        assert archive.testzip() is None
        for path, expected in prereg["source"].items():
            assert digest(archive.read("parsec-vl/" + path)) == expected, path
    shutil.copyfile(out / "environment.json", delivery / "environment.json")
    prior = ROOT / "outputs/parsec_vl"
    with tarfile.open(delivery / "research-evidence.tar.gz", "w:gz") as archive:
        for path in sorted(out.iterdir()):
            if not delivery.is_relative_to(path) and not (path / "SHA256SUMS").is_file():
                archive.add(path, arcname=f"outputs/parsec_vl/icaps2027-publication/final/{path.name}")
        for name, groups in (("icaps2027-continuation", ("stress", "analytical", "fixtures", "heldout")),
                             ("icaps2027-last-stand", ("stress", "analytical", "heldout"))):
            for group in groups:
                archive.add(prior / name / group, arcname=f"outputs/parsec_vl/{name}/{group}")
    with zipfile.ZipFile(delivery / "review-evidence.zip", "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted((out / "publication").rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(out))
        for tier in ("heldout", "sensitivity", "larger", "robustness", "generation", "timing", "analytical"):
            path = out / tier
            for name in ("manifest.json", "results.json"):
                archive.write(path / name, f"{tier}/{name}")
    (delivery / "SHA256SUMS").write_text("".join(f"{digest(p.read_bytes())}  {p.name}\n"
        for p in sorted(delivery.iterdir()) if p.suffix != ".sha256"))
    print(delivery)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("delivery", type=Path)
    args = parser.parse_args()
    package(args.out, args.delivery)
