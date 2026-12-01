#!/usr/bin/env python3
"""Package and cross-check source, raw evidence and a blinded results export."""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.research.continuation import TIERS, verify
from openvlharness.parsec_vl.research.experiments import digest, save
from openvlharness.parsec_vl.research.reporting import load_verified
from package_submission import build

DOCS = (
    "ICAPS2027_CONTINUATION_REPORT.md", "ICAPS2027_RESEARCH_REPORT.md", "icaps2027/LITERATURE.md",
    "icaps2027/CONTINUATION_LITERATURE.md", "icaps2027/CONTINUATION_REPRODUCIBILITY.md",
    "icaps2027/REAL_VISUAL_CONTINUATION.json",
)


def verify_source(source, frozen):
    with zipfile.ZipFile(source) as archive:
        if archive.testzip() is not None:
            raise ValueError("Source archive CRC check failed")
        for name, sha in frozen["source_files"].items():
            if digest(archive.read(f"parsec-vl/{name}")) != sha:
                raise ValueError(f"Source archive differs from frozen execution for {name}")


def supplementary(evidence):
    entries = (
        ("Historical starvation mappings", "historical-supplement", "rows", "supplement historical"),
        ("Actual Further E5 fixture results", "further-supplement", "rows", "supplement further"),
        ("Planning cost and Monte Carlo choices", "planning-supplement", "rows", "supplement planning"),
        ("Analytical witnesses and actor-count sensitivity", "diagnostics-supplement",
         "observations", "diagnostics"),
        ("Real-tool plan validation", "real-visual-preflight", "declared_max_calls", "real visual validate"),
    )
    claims = []
    for claim, stem, field, command in entries:
        path = evidence / f"{stem}.json"
        check = evidence / f"{stem}.provenance.json"
        sha = digest(path.read_bytes())
        if check.exists() and json.loads(check.read_bytes())["raw_sha256"] != sha:
            raise ValueError(f"Supplement file digest mismatch for {stem}")
        claims.append({"claim": claim, "raw": f"../{path.name}", "field": field, "sha256": sha,
                       "derivation": command})
    save(evidence / "publication" / "supplemental-claim-manifest.json", claims)


def pack(evidence, previous, delivery, replay=None):
    evidence, previous, delivery = (item.resolve() for item in (evidence, previous, delivery))
    if delivery.exists():
        raise ValueError("Choose a new delivery directory")
    counts = {tier: len(verify(evidence / tier)["results"]) for tier in TIERS}
    counts["historical"] = len(load_verified(previous)["results"])
    if replay is not None:
        for tier in ("pilot", "heldout"):
            counts[f"historical_replay_{tier}"] = len(load_verified(replay / tier)["results"])
        replay_check = json.loads((replay / "replay-verification.json").read_bytes())
        if any(row["changes"] for row in replay_check["results"]):
            raise ValueError("Historical replay changed operational metrics")
    supplementary(evidence)
    for doc in DOCS:
        destination = evidence / "docs" / doc
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "docs" / doc, destination)
    packages = subprocess.check_output([sys.executable, "-m", "pip", "list", "--format=freeze"], text=True).splitlines()
    save(evidence / "environment.json", {"python": sys.version, "platform": platform.platform(),
                                        "architecture": platform.machine(), "packages": packages,
                                        "tier_counts": counts, "execution": "CPU, local fixture transports"})
    delivery.mkdir(parents=True)
    source = delivery / "source.zip"
    source_entries, _ = build(ROOT, source)
    frozen = json.loads((evidence / "heldout" / "freeze.json").read_bytes())
    verify_source(source, frozen)
    with tarfile.open(delivery / "research-evidence.tar.gz", "w:gz") as archive:
        for path in sorted(evidence.iterdir()):
            if path != delivery and not delivery.is_relative_to(path) and not (path / "SHA256SUMS").is_file():
                archive.add(path, arcname=f"outputs/parsec_vl/icaps2027-continuation/{path.name}")
        archive.add(previous, arcname="outputs/parsec_vl/icaps2027/heldout-final")
        if replay is not None:
            archive.add(replay, arcname="outputs/parsec_vl/icaps2027-baseline-replay")
            archive.add(previous.parent / "pilot-final", arcname="outputs/parsec_vl/icaps2027/pilot-final")
    with zipfile.ZipFile(delivery / "review-evidence.zip", "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted((evidence / "publication").rglob("*")):
            if path.is_file() and path.name not in {"claim-manifest.json", "supplemental-claim-manifest.json"}:
                archive.write(path, path.relative_to(evidence).as_posix())
        for tier in ("analytical", "pilot", "heldout", "frontier", "stress"):
            for name in ("manifest.json", "settings.json", "results.json"):
                path = evidence / tier / name
                archive.write(path, path.relative_to(evidence).as_posix())
    (delivery / "SHA256SUMS").write_text("".join(
        f"{digest(path.read_bytes())}  {path.name}\n" for path in sorted(delivery.iterdir())
        if path.suffix != ".sha256"))
    print(f"Verified {sum(counts.values())} checkpoints and {source_entries} source entries")
    print(delivery)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--prior-replay", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    pack(args.evidence, args.previous, args.out, args.prior_replay)


if __name__ == "__main__":
    main()
