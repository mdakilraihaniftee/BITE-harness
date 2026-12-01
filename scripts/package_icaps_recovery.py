#!/usr/bin/env python3
"""Package Track A or Track D delivery archives.

    python scripts/package_icaps_recovery.py RUN OUT

Writes OUT/source.zip, OUT/research-evidence.tar.gz, OUT/review-evidence.zip,
OUT/environment.json and OUT/SHA256SUMS. The review export replaces the local
home path with <ROOT> and omits environment files (anonymity).
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
import tarfile
import zipfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIRS = ("openvlharness", "scripts", "tests", "docs", "evaluation_kit")
SOURCE_FILES = ("pyproject.toml", "README.md")
TEXT = {".py", ".md", ".json", ".csv", ".txt", ".sh", ".log"}


def source_files():
    proc = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                          capture_output=True, text=True)
    if proc.returncode == 0:
        listed = proc.stdout.split()
    else:  # not a git checkout (e.g. an extracted archive or a mirror): walk the source directories
        listed = [str(p.relative_to(ROOT)) for d in SOURCE_DIRS if (ROOT / d).exists()
                  for p in (ROOT / d).rglob("*") if p.is_file()]
        listed += [f for f in SOURCE_FILES if (ROOT / f).exists()]
    keep = [p for p in listed if (p.split("/")[0] in SOURCE_DIRS or p in SOURCE_FILES) and (ROOT / p).is_file()
            and "__pycache__" not in p]
    return sorted(set(keep))


def anonymise(raw: bytes) -> bytes:
    home = str(Path.home()).encode()
    return raw.replace(str(ROOT).encode(), b"<ROOT>").replace(home, b"<HOME>")


def main(run, out):
    run, out = Path(run), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    files = source_files()
    with zipfile.ZipFile(out / "source.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(ROOT / p, f"parsec-vl/{p}")
    with tarfile.open(out / "research-evidence.tar.gz", "w:gz") as t:
        for path in sorted(run.rglob("*")):
            if path.is_file() and out not in path.parents:
                t.add(path, arcname=str(path.relative_to(run.parent)))
    with zipfile.ZipFile(out / "review-evidence.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for sub in ("analysis", "figures", "tables", "runtime/analysis.json", "CLAIMS.json", "analysis_protocol.json",
                    "preregistration.json"):
            target = run / sub
            items = [target] if target.is_file() else sorted(p for p in target.rglob("*") if p.is_file()) if target.exists() else []
            for p in items:
                raw = p.read_bytes()
                z.writestr(str(p.relative_to(run)), anonymise(raw) if p.suffix in TEXT else raw)
        for doc in ("docs/ICAPS2027_HEADROOM_RESEARCH_REPORT.md", "docs/ICAPS_RECOVERABLE_SCHEDULING_RESEARCH_REPORT.md"):
            if (ROOT / doc).exists():
                z.writestr(doc, anonymise((ROOT / doc).read_bytes()))
        for p in sorted((ROOT / "docs/icaps2027/headroom_recovery").glob("*")):
            z.writestr(f"docs/icaps2027/headroom_recovery/{p.name}", anonymise(p.read_bytes()))
    env = {"written": datetime.now(UTC).isoformat(), "python": sys.version, "platform": platform.platform(),
           "cpus": os.cpu_count(), "load_average": os.getloadavg(),
           "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
           "source_files": len(files),
           "source_fingerprint": hashlib.sha256("".join(f"{p}:{hashlib.sha256((ROOT / p).read_bytes()).hexdigest()}\n"
                                                        for p in files).encode()).hexdigest()}
    (out / "environment.json").write_text(json.dumps(env, indent=1) + "\n")
    lines = []
    for name in ("source.zip", "research-evidence.tar.gz", "review-evidence.zip", "environment.json"):
        lines.append(f"{hashlib.sha256((out / name).read_bytes()).hexdigest()}  {name}")
    (out / "SHA256SUMS").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:3])
