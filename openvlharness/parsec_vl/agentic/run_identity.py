"""Stable fingerprints, source identity and run identities."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[3]

# Source files whose content defines the practical method and its experiments.
SOURCE_GLOBS = ("openvlharness/parsec_vl/agentic/*.py", "openvlharness/parsec_vl/*.py",
                "configs/parsec_vl/experiments/*.yaml", "scripts/parsec_vl/experiments/*.py")
# Frozen research modules the practical adapter imports (read-only).
RESEARCH_DEPENDENCIES = (
    "openvlharness/parsec_vl/research/capacity_conditioned.py",
    "openvlharness/parsec_vl/research/capacity_bounds.py",
    "openvlharness/parsec_vl/research/normalform_model.py",
    "openvlharness/parsec_vl/research/capacity_flexible.py",
    "openvlharness/parsec_vl/research/capacity_semantics.py",
    "openvlharness/parsec_vl/research/causal_capacity.py",
)


def _default(value: Any):
    if isinstance(value, Fraction):
        return {"__fraction__": f"{value.numerator}/{value.denominator}"}
    if isinstance(value, (set, frozenset)):
        return sorted(value, key=str)
    if isinstance(value, Path):
        return str(value)
    if hasattr(value, "item"):
        return value.item()
    if isinstance(value, float) and value != value:
        return None
    return str(value)


def canonical(value: Any) -> str:
    """Canonical JSON (sorted keys, exact fractions) used for every fingerprint."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=_default, ensure_ascii=False)


def fingerprint(value: Any, length: int = 16) -> str:
    return hashlib.sha256(canonical(value).encode()).hexdigest()[:length]


def job_hardware() -> dict | None:
    path = os.environ.get("PARSEC_SPORC_HARDWARE")
    return json.loads(Path(path).read_text()) if path else None


def profile_fingerprint(profile: dict) -> str:
    estimates = profile["estimates"]
    hardware = profile.get("hardware")
    return fingerprint({"estimates": estimates, "hardware": hardware["fingerprint"]}) if hardware else fingerprint(estimates)


def profile_hardware_error(profile: dict) -> str | None:
    measured = profile.get("hardware")
    current = job_hardware()
    if current and not measured:
        return "E0 profile has no compatible SPORC hardware provenance"
    if measured and (not current or measured.get("fingerprint") != current["fingerprint"]):
        return "E0 profile hardware and service settings differ from the current allocation"
    return None


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def source_identity() -> dict[str, Any]:
    """Content hashes of the practical framework and of the research modules it uses."""
    files = {}
    for pattern in SOURCE_GLOBS:
        for path in sorted(REPO.glob(pattern)):
            files[str(path.relative_to(REPO))] = file_sha256(path)
    research = {name: file_sha256(REPO / name) for name in RESEARCH_DEPENDENCIES if (REPO / name).is_file()}
    return {
        "schema": "agentic-source-identity-v1",
        "aggregate": fingerprint({"files": files, "research": research}, 64),
        "practical_aggregate": fingerprint(files, 64),
        "research_aggregate": fingerprint(research, 64),
        "files": files,
        "research_dependencies": research,
        "git_commit": _git("rev-parse", "HEAD"),
        "git_branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
    }


def git_state() -> dict[str, Any]:
    return {
        "branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "commit": _git("rev-parse", "HEAD"),
        "staged": _git("diff", "--cached", "--name-only").splitlines(),
        "unstaged": _git("diff", "--name-only").splitlines(),
        "untracked_count": len(_git("ls-files", "--others", "--exclude-standard").splitlines()),
        "merge_in_progress": (REPO / ".git" / "MERGE_HEAD").exists(),
    }


def new_run_id(mode: str, label: str = "agentic") -> str:
    return f"{label}-{mode}-{time.strftime('%Y%m%d-%H%M%S', time.gmtime())}"


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
