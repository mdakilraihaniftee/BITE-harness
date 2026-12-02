"""Build candidate or switched-on final closure archives without secret material."""

import importlib.metadata
import json
import os
import platform
import re
import sys
from datetime import datetime, UTC
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from gated_tail_verify import ROOT, STAGES, read
from openvlharness.parsec_vl.research.experiments import digest, save
from openvlharness.parsec_vl.research.gated_tail_relaxation import CLOSEOUT, PUB
from openvlharness.parsec_vl.research.gated_tail_study import DOC
from package_icaps_closeout import add_source, archive_evidence, eligible, source_files, verify_no_secrets, walk

from gated_tail_publish import check_claims

ANNON = ("gated_tail_model.py","gated_tail_closure.py","gated_tail_bruteforce.py","gated_tail_cases.py",
         "gated_tail_budget.py","gated_tail_parametric.py","gated_tail_audit.py","reference.py","matched_reference.py")
OUTS = ("source.zip","research-evidence.tar.gz","review-evidence.zip","environment.json","run-path.txt")


def science_files(run):
    files=[run/"SUMMARY.json",run/"independent_audit.json",run/"GATE_A.json",run/"protocol.json"]
    files.extend(p for p in walk(run/"tables") if p.name!="verification.csv")
    files.extend(walk(run/"figures"))
    files.extend(run/stage/"results.json" for stage in STAGES)
    return sorted(files)


def selected_evidence(run):
    used=[PUB/"heldout/manifest.json",PUB/"larger/manifest.json",CLOSEOUT/"tables/instance_certificates.csv",
          CLOSEOUT/"structural_generalization/manifest.json",CLOSEOUT/"structural_generalization/results.json"]
    log=(run/"logs/full-verifier.log").read_text()
    match=re.search(r"^Artifacts: (.+)$",log,re.M)
    if match:
        external=ROOT/match[1]
        used.extend(p for p in external.iterdir() if p.suffix in (".log",".xml") or p.name in ("summary.json","SUMMARY.md"))
    used.extend(walk(run,("delivery","delivery-candidate",".matplotlib")))
    used.extend(walk(DOC))
    used.append(ROOT/"docs/ICAPS2027_GATED_TAIL_CLOSURE_REPORT.md")
    return sorted({p for p in used if eligible(p)})


def review_archive(path,run):
    files={f"openvlharness/parsec_vl/research/{f}":(ROOT/"openvlharness/parsec_vl/research"/f).read_bytes() for f in ANNON}
    for d in ("openvlharness","openvlharness/parsec_vl","openvlharness/parsec_vl/research"):
        files[f"{d}/__init__.py"]=b""
    files["verify.py"]=(ROOT/"scripts/gated_tail_review.py").read_bytes()
    files["protocol.json"]=(run/"protocol.json").read_bytes()
    files["THEORY.md"]=(DOC/"THEORY.md").read_bytes()
    files["SUMMARY.json"]=(run/"SUMMARY.json").read_bytes()
    files["witness_certificates.json"]=(run/"witnesses/results.json").read_bytes()
    for p in walk(run/"tables"):
        if p.name not in ("claims.csv","verification.csv","historical_instances.csv"):
            files[f"tables/{p.name}"]=p.read_bytes()
    for p in sorted((run/"figures").glob("*.pdf")):
        files[f"figures/{p.name}"]=p.read_bytes()
    files["README.md"]=b"""# Anonymous structural scheduling supplement

Use Python 3.11 or later. The verification script uses only the standard library.

Run python verify.py to reconstruct all 5,000 tiny graphs, independent physical
replay, the dense and compact optimum, and 200 dynamic-reference graphs.
Use --count 0 --event 0 to run only the 16 analytical witnesses. Timed search
coverage depends on hardware and reproduced unknowns remain unknown.

The mathematical dossier states the exact scope and reductions. The summary
describes the independent data reduction. Fixture timing is not a measured
physical speedup. Progressive revelation remains outside the theorem.
"""
    files["SHA256SUMS"]="".join(f"{digest(blob)}  {name}\n" for name,blob in sorted(files.items())).encode()
    with ZipFile(path,"w",ZIP_DEFLATED,compresslevel=6) as z:
        for name,blob in files.items():
            verify_no_secrets(name,blob)
            if re.search(rb"/(?:home|Users)/|git@|/Author\s*\(|\bai5377\b|BITE-harness",blob):
                raise ValueError(f"Anonymous evidence contains identifying material in {name}")
            z.writestr(name,blob)
    if path.stat().st_size>=100_000_000:
        raise ValueError("Anonymous supplement exceeds conference allowance")


def package(run, *, candidate=False):
    run=run.resolve()
    check_claims(run,read(run/"CLAIMS.json"))
    if not candidate:
        ledger=read(run/"REQUIREMENTS_ACCEPTANCE.json")
        expected={"PASS":26,"NEGATIVE_SCIENTIFIC_RESULT":1}
        if ledger["mandatory"]!=expected:
            raise ValueError(f"Release gate incomplete: {ledger['mandatory']}")
    directory=run/("delivery-candidate" if candidate else "delivery")
    directory.mkdir(exist_ok=True)
    env={"python":platform.python_version(),"platform":platform.platform(),"cpu_visible":len(os.sched_getaffinity(0)),
         "packages":{x:importlib.metadata.version(x) for x in ("matplotlib","pytest","ruff")},
         "network":"offline CPU scope"}
    save(directory/"environment.json",env)
    (directory/"run-path.txt").write_text(run.relative_to(ROOT).as_posix()+"\n")
    save(run/"environment.json",env)
    sources=source_files()
    hashes={f.relative_to(ROOT).as_posix():digest(f.read_bytes()) for f in sources if f.suffix in (".py",".sh")}
    save(run/"source_identity.json",hashes)
    frozen={"utc":datetime.now(UTC).isoformat(),"scope":"Attempt 1; no constrained policy or external services",
            "protocol":digest((run/"protocol.json").read_bytes()),"source_identity":digest(json.dumps(hashes,sort_keys=True).encode()),
            "artifacts":{f.relative_to(run).as_posix():digest(f.read_bytes()) for f in science_files(run)},
            "raw_checkpoints":{f.relative_to(run).as_posix():digest(f.read_bytes()) for stage in STAGES for f in walk(run/stage/"raw")},
            "claim_manifest":digest((run/"CLAIMS.json").read_bytes()),
            "limits":["Historical subtype recognition is conservative","Historical closure bound rarely tighter","Human review pending"]}
    if not candidate:
        freeze_path=run/"NUMBERS_FREEZE.json"
        if freeze_path.exists():
            old=read(freeze_path)
            frozen["utc"]=old["utc"]
            if frozen!=old:
                raise ValueError("Final number freeze changed")
        else:
            save(freeze_path,frozen)
    save(directory/"science-sha256.json",frozen["artifacts"])
    add_source(directory/"source.zip",sources)
    archive_evidence(directory/"research-evidence.tar.gz",selected_evidence(run))
    review_archive(directory/"review-evidence.zip",run)
    checksums="".join(f"{digest((directory/f).read_bytes())}  {f}\n" for f in (*OUTS,"science-sha256.json"))
    (directory/"SHA256SUMS").write_text(checksums)
    print(f"{'Candidate' if candidate else 'Final'} source and evidence packaged, with anonymous review archive",flush=True)


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    p.add_argument("--candidate",action="store_true")
    args=p.parse_args()
    package(args.run,candidate=args.candidate)
