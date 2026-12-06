"""Build the standalone, anonymous, source and full Phase 1 evidence archives."""

from pathlib import Path
from tarfile import open as tar_open
from zipfile import ZipFile

from package_icaps_budgeted import normalize_owner, pack_zip
from package_icaps_closeout import ROOT, add_source, source_files, verify_no_secrets, walk
from openvlharness.parsec_vl.research.progressive_study import DOC, HERE, PRIOR, identity, sha

PORTABLE=("progressive_audit.py","progressive_reproduce.py","progressive_support.py")
STAGES=("witnesses","development","deadline_audit","exhaustive","frozen_validation","binding_stress","dynamic_reference",
        "compatibility","information","scaling","workflows","unsupported","expanded_controls","historical_preflight")
INPUTS=("source_identity","generation_manifest","benchmark_protocol","preregistration","environment")
OUTPUTS=("source.zip","research-evidence.tar.gz","review-evidence.zip","benchmark-suite.zip","environment.json")

README = """# Progressive deadline scheduling reproduction

Use Python 3.11 and install the pinned comparator dependencies into an environment of your choice. This scientific artifact requires no repository checkout, credentials, models, external services or datasets.

```sh
sha256sum -c --quiet SHA256SUMS
python -m pip install -r requirements-comparator.txt
export PYTHONPATH=".${PYTHONPATH:+:$PYTHONPATH}"
python progressive_audit.py reference --portable
python -m openvlharness.parsec_vl.research.progressive_study freeze --protocol reference/benchmark_protocol.json --out reproduced
python -m openvlharness.parsec_vl.research.progressive_study witnesses --protocol reference/benchmark_protocol.json --out reproduced
```

The audit rechecks original-instance hashes, witness flows and deadline proofs, exact objectives, budget accounting and 22 deliberate corruptions. The two study commands produce a fresh smoke run.

For independent principal reproduction, continue in the same directory:

```sh
for stage in deadline-audit exhaustive optimize compatibility; do
  python -m openvlharness.parsec_vl.research.progressive_study "$stage" --protocol reference/benchmark_protocol.json --prior prior-single-reveal --out reproduced || exit
done
python progressive_reproduce.py reproduced reference
```

All frozen model and principal outcome records are matched exactly. Timings and bounded dynamic reference completions are host-dependent. The archived reference retains original limit statuses. Run additional stages with the same arguments for supporting experiments. The historical preflight holds separately identified archival classifications. The fixture data are declared synthetic.
"""


def portable_files(run,anonymous):
    files={}
    for pkg in ("openvlharness","openvlharness/parsec_vl","openvlharness/parsec_vl/research"):
        files[pkg+"/__init__.py"]=b""
    for name in identity():
        files["openvlharness/parsec_vl/research/"+name]=(HERE/name).read_bytes()
    for name in PORTABLE:
        files[name]=(ROOT/"scripts"/name).read_bytes()
    for stage in STAGES:
        files[f"reference/{stage}/results.json"]=(run/stage/"results.json").read_bytes()
    for path in ("workflows/physical_floor_supplement.json","information/minimum_cap_refinement.json"):
        files[f"reference/{path}"]=(run/path).read_bytes()
    for name in INPUTS:
        for extension in (".json",".sha256"):
            files[f"reference/{name}{extension}"]=(run/f"{name}{extension}").read_bytes()
    for name in ("independent_audit.json","BENCHMARK_MANIFEST.json","COVERAGE_REPORT.json","CLAIMS.json",
                 "REQUIREMENTS_ACCEPTANCE.json","GATE_PHASE1.json"):
        if (run/name).exists():
            files["reference/"+name]=(run/name).read_bytes()
    for name in ("THEORY.md","THEOREM_REGISTER.md","MODEL_CONFORMANCE.md","BENCHMARK_SPECIFICATION.md",
                 "LITERATURE_MATRIX.md","PHASE2_HANDOFF.md","requirements-comparator.txt","instance-schema.json"):
        files[name]=(ROOT/DOC/name).read_bytes()
    for name in ("generation_manifest.json","frozen_validation/results.json"):
        files["prior-single-reveal/"+name]=(ROOT/PRIOR/name).read_bytes()
    files["README.md"]=README.encode()
    files["LICENSE"]=(ROOT/"LICENSE").read_bytes()
    files["tests/test_progressive.py"]=(ROOT/"tests/parsec_vl/test_progressive.py").read_bytes()
    if anonymous:
        for path in (run/"figures").glob("*.pdf"):
            files["figures/"+path.name]=path.read_bytes()
        for path in (run/"tables").glob("*.csv"):
            if "historical" not in path.name:
                files["tables/"+path.name]=path.read_bytes()
    return files


def package(run,*, portable_only=False):
    run=run.resolve()
    dest=run/"delivery"
    dest.mkdir(exist_ok=True)
    pack_zip(dest/"benchmark-suite.zip",portable_files(run,False))
    pack_zip(dest/"review-evidence.zip",portable_files(run,True),anonymous=True)
    if portable_only:
        return
    required=("GATE_PHASE1.json","NUMBERS_FREEZE.json","REQUIREMENTS_ACCEPTANCE.json","REPORT.md","VERIFICATION.md")
    if any(not (run/item).is_file() for item in required):
        raise ValueError("Final evidence publication must precede packaging")
    paths=[p for p in source_files() if p.relative_to(ROOT).as_posix() not in {
        "advisor_ui_demo_kit.zip","scripts/start_live_services.sh"}]
    add_source(dest/"source.zip",paths)
    with ZipFile(dest/"source.zip") as packed:
        bad=packed.testzip()
        if bad is not None:
            raise ValueError(f"Source ZIP failed at {bad}")
    evidence=walk(run,("delivery","checkpoints",".matplotlib"))+walk(ROOT/DOC)
    main=ROOT/"docs/ICAPS2027_PROGRESSIVE_PHASE1_RESEARCH_REPORT.md"
    evidence.extend((main,ROOT/PRIOR/"generation_manifest.json",ROOT/PRIOR/"frozen_validation/results.json"))
    with tar_open(dest/"research-evidence.tar.gz","w:gz",compresslevel=6) as folder:
        for path in sorted(set(evidence)):
            relative=path.relative_to(ROOT)
            if path.suffix in (".json",".md",".txt",".log",".csv",".sh",".py"):
                verify_no_secrets(relative.as_posix(),path.read_bytes())
            folder.add(path,arcname=relative,recursive=False,filter=normalize_owner)
    (dest/"environment.json").write_bytes((run/"environment.json").read_bytes())
    (dest/"SHA256SUMS").write_text("".join(f"{sha(dest/name)}  {name}\n" for name in OUTPUTS))
    print("Packaged",len(paths),"source members and",len(set(evidence)),"evidence members",flush=True)


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    p.add_argument("--portable-only",action="store_true")
    cli=p.parse_args()
    package(cli.run,portable_only=cli.portable_only)
