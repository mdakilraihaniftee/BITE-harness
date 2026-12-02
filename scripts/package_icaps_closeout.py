#!/usr/bin/env python3
"""Create internal and anonymous closeout reproduction archives."""

import argparse
import importlib.metadata
import json
import os
import platform
import re
import subprocess
import sys
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from tarfile import open as tar_open
from zipfile import ZIP_DEFLATED, ZipFile
from zoneinfo import ZoneInfo

from icaps_closeout import DATA, DOC, PUBLICATION, ROOT, TRACK_A, TRACK_D, read
from icaps_closeout_report import validate_claims
from openvlharness.parsec_vl.research.experiments import save

BAN_PARTS = {".git", ".env", ".aws", ".codex", ".agents", ".venv", ".venvs", "__pycache__", ".matplotlib"}
SECRET = re.compile(rb"(?i)(?:hf_[a-z0-9]{25,}|sk-(?:proj-)?[a-z0-9_-]{24,}|AKIA[A-Z0-9]{16})")


def checksum(data):
    return sha256(data).hexdigest()


def eligible(path):
    return path.is_file() and not path.is_symlink() and not any(
        part in BAN_PARTS or part.startswith(".env.") and part != ".env.example" for part in path.parts)


def source_files():
    command = ("git", "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    paths = subprocess.check_output(command, cwd=ROOT).decode().split("\0")
    return sorted({ROOT/p for p in paths if p and not p.startswith(("prompts/","outputs/","result_cache/"))
                   and eligible(ROOT/p)})


def verify_no_secrets(name, blob):
    if any(Path(name).name == p for p in (".env","id_rsa","id_ed25519")):
        raise ValueError(f"Unexpected sensitive file: {name}")
    if Path(name).suffix in (".py",".txt",".json",".yaml",".yml",".md",".sh",".log") and SECRET.search(blob):
        raise ValueError(f"Candidate secret in {name}")


def add_source(destination, files):
    with ZipFile(destination,"w",ZIP_DEFLATED,compresslevel=6) as z:
        for path in files:
            key = path.relative_to(ROOT).as_posix()
            blob = path.read_bytes()
            verify_no_secrets(key, blob)
            z.writestr(key, blob)


def walk(directory, exclude=()):
    return [p for p in directory.rglob("*") if eligible(p) and not set(exclude) & set(p.relative_to(directory).parts)]


def evidence_files(run):
    paths = walk(run, ("delivery","reproduction_workspace"))
    paths.extend(walk(TRACK_D))
    paths.extend(walk(TRACK_D.parent/"run-20261130-dev2"))
    paths.extend(walk(TRACK_D.parent/"delivery-20261130"))
    paths.extend(walk(TRACK_A, ("images",)))
    paths.extend(walk(TRACK_A.parent/"delivery-20261130"))
    for pop in ("development","heldout","larger","robustness"):
        paths.extend(walk(PUBLICATION/pop))
    paths.extend([PUBLICATION/"preregistration.json",PUBLICATION/"preregistration.sha256"])
    paths.extend(walk(DATA/"icaps2027-continuation/fixtures/fixture-images"))
    paths.extend(walk(DOC))
    paths.append(ROOT/"docs/ICAPS2027_FINAL_CLOSEOUT_REPORT.md")
    return sorted(set(paths))


def archive_evidence(destination, paths):
    with tar_open(destination, "w:gz", compresslevel=5) as out:
        for path in paths:
            key = path.relative_to(ROOT).as_posix()
            if path.suffix in (".txt",".log",".json",".md",".py"):
                verify_no_secrets(key, path.read_bytes())
            out.add(path, arcname=key, recursive=False)


def review_archive(destination, run):
    files = {f"tables/{p.name}": p.read_bytes() for p in (run/"tables").glob("*.csv")}
    files.update({f"figures/{p.name}": p.read_bytes() for p in (run/"figures").glob("*.pdf")})
    for name in ("headroom.tex","admission.tex"):
        files[f"tables/{name}"] = (run/"tables"/name).read_bytes()
    files["THEORY.md"] = (DOC/"THEORY_AND_ROADMAP.md").read_bytes()
    files["verify.py"] = (ROOT/"scripts/icaps_closeout_review_verify.py").read_bytes()
    files["README.md"] = ("# Anonymous numerical supplement\n\nRun `python verify.py` from this directory. "
                          "It recalculates rational endpoint classifications, price intervals and matched admission "
                          "denominators from the included tables. The source and recorded raw execution archive are internal.\n").encode()
    files["SHA256SUMS"] = "".join(f"{checksum(blob)}  {name}\n" for name,blob in sorted(files.items())).encode()
    with ZipFile(destination,"w",ZIP_DEFLATED,compresslevel=6) as z:
        for name,value in files.items():
            verify_no_secrets(name,value)
            if re.search(rb"/(?:home|Users)/|git@|/Author\s*\(",value):
                raise ValueError(f"Anonymous supplement contains identifying metadata in {name}")
            z.writestr(name,value)
    if destination.stat().st_size >= 100_000_000:
        raise ValueError("Anonymous supplement exceeds 100 MB")


def deliver(run):
    destination = run/"delivery"
    destination.mkdir(exist_ok=True)
    validate_claims(run, read(run/"CLAIMS.json"))
    inputs = source_files()
    verification_path = run/"logs/final-regression.log"
    assert "passed" in verification_path.read_text().splitlines()[-1]
    science_paths = ([run/"CLAIMS.json",run/"independent-audit.json",run/"portfolio_selector.json",run/"study_summary.json"]
                     + walk(run/"tables") + walk(run/"figures"))
    selected_raw = {p.relative_to(run).as_posix():checksum(p.read_bytes()) for p in walk(run)
                    if p.name in ("results.json","identity.json","protocol.json") or "raw" in p.relative_to(run).parts}
    frozen = {
        "timestamp_eastern": datetime.now(ZoneInfo("America/New_York")).isoformat(),
        "source_hashes": {p.relative_to(ROOT).as_posix():checksum(p.read_bytes()) for p in inputs if p.suffix in (".py",".sh")},
        "analysis_protocol_sha256": checksum((DOC/"analysis_protocol.json").read_bytes()),
        "results_and_figures": {p.relative_to(run).as_posix():checksum(p.read_bytes()) for p in science_paths},
        "raw_and_identity_sha256": selected_raw,
        "verification_transcript_sha256": checksum(verification_path.read_bytes()),
        "limitations": ["Post-freeze historical population reuse","Deadline-sensitive decisions and shared-host timing",
                        "Historical execution source gaps for three Track A files","No authorization-dependent tool execution"],
        "supplementary_only": ["Sequential route comparison","Fresh structural controls","Archived real trace exposure"]}
    if (run/"NUMBERS_FREEZE.json").exists():
        previous = read(run/"NUMBERS_FREEZE.json")
        frozen["timestamp_eastern"] = previous["timestamp_eastern"]
        if frozen != previous:
            raise ValueError("Numbers freeze differs. Preserve the prior freeze and use a revision.")
    else:
        save(run/"NUMBERS_FREEZE.json", frozen)
    env = {"python":platform.python_version(),"platform":platform.platform(),"visible_cpus":len(os.sched_getaffinity(0)),
           "dependencies":{name: importlib.metadata.version(name) for name in ("matplotlib","pytest","numpy","ruff")}}
    save(destination/"environment.json",env)
    add_source(destination/"source.zip", inputs)
    archive_evidence(destination/"research-evidence.tar.gz", evidence_files(run))
    review_archive(destination/"review-evidence.zip",run)
    names = ("source.zip","research-evidence.tar.gz","review-evidence.zip","environment.json")
    sums = "".join(f"{checksum((destination/name).read_bytes())}  {name}\n" for name in names)
    (destination/"SHA256SUMS").write_text(sums)
    print(f"Packaged {len(inputs)} source files and {len(evidence_files(run))} evidence files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    deliver(parser.parse_args().run.resolve())
