#!/usr/bin/env python3
"""Check historical delivery manifests and record recoverable execution sources."""

import subprocess
from pathlib import Path
from tarfile import open as tar_open
from zipfile import ZipFile

from icaps_closeout import DATA, PUBLICATION, ROOT, TRACK_A, TRACK_D, read
from icaps_closeout_audit import checkpoints, require
from openvlharness.parsec_vl.research.experiments import digest, save


def inspect(run):
    archives = [DATA / "icaps2027-headroom/delivery-20261130", DATA / "icaps2027-recovery/delivery-20261130",
                PUBLICATION / "delivery"]
    file_sets = {}
    for directory in archives:
        sums = directory / "SHA256SUMS"
        if not sums.exists():
            continue
        file_sets[str(sums.relative_to(ROOT))] = {}
        for line in sums.read_text().splitlines():
            sha, name = line.split(maxsplit=1)
            path = directory / name.removeprefix("*")
            require(path.is_file(), "Historical checksum target unavailable")
            calculated = digest(path.read_bytes())
            require(sha == calculated, f"Historical delivery checksum failed for {path.name}")
            file_sets[str(sums.relative_to(ROOT))][path.name] = sha

    examined = ("admission", "headroom", "headroom_study")
    details = {}
    archive_path = archives[0] / "source.zip"
    with ZipFile(archive_path) as archive:
        for item in examined:
            name = f"openvlharness/parsec_vl/research/{item}.py"
            run_hashes = {t: read(TRACK_A / t / "identity.json")["sources"][name]
                          for t in ("bounds_heldout","bounds_larger","offline_heldout","offline_larger",
                                    "admission_heldout","admission_larger","admission_development","model_error")}
            member = next(m for m in archive.namelist() if m.endswith("/" + name))
            archived = archive.read(member)
            git = subprocess.run(("git", "show", f"HEAD:{name}"), check=False, capture_output=True)
            versions = {"historical_delivery": digest(archived), "closeout": digest((ROOT / name).read_bytes())}
            if git.returncode == 0:
                versions["merge_base"] = digest(git.stdout)
            matches = {tier: [k for k, hash_value in versions.items() if hash_value == sha]
                       for tier, sha in run_hashes.items()}
            details[name] = {"execution_fingerprints": run_hashes, "recoverable_versions": versions,
                             "exact_execution_matches": matches,
                             "unavailable_execution_bytes": sorted(k for k,v in matches.items() if not v)}
            (run / "provenance/historical-delivery-source" / name).parent.mkdir(parents=True, exist_ok=True)
            (run / "provenance/historical-delivery-source" / name).write_bytes(archived)
    recovery = {}
    evidence = archives[1] / "research-evidence.tar.gz"
    with tar_open(evidence) as original:
        entries = {Path(member.name).as_posix(): member for member in original.getmembers() if member.isfile()}
        for path in sorted(TRACK_D.rglob("*")):
            if not path.is_file():
                continue
            name = f"{TRACK_D.name}/{path.relative_to(TRACK_D).as_posix()}"
            if name in entries:
                require(digest(path.read_bytes()) == digest(original.extractfile(entries[name]).read()),
                        f"Historical Track D archive disagreement: {name}")
                recovery[name] = digest(path.read_bytes())
    recovery_checkpoints = {tier: len(checkpoints(TRACK_D / tier)) for tier in ("analytical","development","heldout","stress")}
    save(run / "provenance/audit.json", {"archive_checksums": file_sets, "track_a_source_comparison": details,
         "track_d_original_artifacts_matching_archive": recovery,
         "track_d_checkpoints_verified": recovery_checkpoints,
         "limitations": ["Availability of hashes does not establish the original freeze chronology.",
                         "Source locations match at byte level only where recorded.",
                         "Current experiments receive separate identities."]})
