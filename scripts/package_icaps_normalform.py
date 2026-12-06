"""Package the Phase 2 source and path-clean portable evidence."""

from tarfile import open as tar_open
from zipfile import ZipFile

from package_icaps_budgeted import normalize_owner, pack_zip
from package_icaps_closeout import (
    ROOT,
    add_source,
    source_files,
    verify_no_secrets,
    walk,
)

from openvlharness.parsec_vl.research.normalform_historical import ARCHIVE, PUB
from openvlharness.parsec_vl.research.normalform_study import (
    DOC,
    HERE,
    PRIOR,
    sha,
    source_hashes,
)
from openvlharness.parsec_vl.research.progressive_study import RETAINED

OUTPUTS = (
    "source.zip",
    "research-evidence.tar.gz",
    "review-evidence.zip",
    "benchmark-suite.zip",
    "environment.json",
)
README = """# Phase 2 mandatory-backbone scheduling evidence

Use Python 3.11 and install the pinned comparator modules. The package contains generated benchmark data, historical synthetic scheduling manifests and sanitized fixture summaries. It needs no credentials, model services or external data.

~~~sh
sha256sum -c --quiet SHA256SUMS
python -m pip install -r docs/icaps2027/progressive_phase2/requirements-comparator.txt
export PYTHONPATH=.
export MPLCONFIGDIR=/tmp/parsec-normalform-mpl
python scripts/normalform_reproduce.py
~~~

The command verifies parent and spawned worker imports, runs permanent tests, independently audits the provided original replays and proofs, regenerates tables and figures, and reruns core mathematical, flexible-normalization, scalar, historical and hardness stages. Original relative names are retained to allow exact primary-source input hashes. Timing and limited comparator outcomes can vary. The deterministic objective checks compare rational values.

To run all stages yourself, first copy the sanitized fixture trace controls into the new output directory at workflows/trace_inputs.json. Then call the full launcher through python scripts/normalform_cli.py full --out reproduced-full. See the report for conclusions and unresolved assumptions.
"""
SCRIPTS = (
    "normalform_cli.py",
    "normalform_support.py",
    "normalform_audit.py",
    "normalform_exhibits.py",
    "normalform_publish.py",
    "normalform_reproduce.py",
)
ARCHIVAL = (
    PUB / "heldout/manifest.json",
    PUB / "larger/manifest.json",
    PUB / "heldout/results.json",
    ARCHIVE / "structural_generalization/manifest.json",
    ARCHIVE / "structural_generalization/results.json",
    ARCHIVE / "references_heldout/results.json",
    ARCHIVE / "references_larger/results.json",
    ARCHIVE / "tables/instance_certificates.csv",
    PRIOR / "generation_manifest.json",
    PRIOR / "frozen_validation/results.json",
    PRIOR / "binding_stress/results.json",
    PRIOR / "dynamic_reference/results.json",
    PRIOR / "delivery/SHA256SUMS",
)
EXCLUDE_SOURCE = {
    "advisor_ui_demo_kit.zip",
    "scripts/start_live_services.sh",
    ".env.example",
}


def portable(run, review):
    z = {}
    for pkg in (
        "openvlharness",
        "openvlharness/parsec_vl",
        "openvlharness/parsec_vl/research",
    ):
        z[pkg + "/__init__.py"] = b""
    for name in set(source_hashes()) | set(RETAINED) | {"instances.py"}:
        z["openvlharness/parsec_vl/research/" + name] = (HERE / name).read_bytes()
    for name in SCRIPTS:
        z["scripts/" + name] = (ROOT / "scripts" / name).read_bytes()
    for local in ARCHIVAL:
        z[local.as_posix()] = (ROOT / local).read_bytes()
    for doc in walk(ROOT / DOC):
        z[doc.relative_to(ROOT).as_posix()] = doc.read_bytes()
    report = ROOT / "docs/ICAPS2027_PROGRESSIVE_PHASE2_RESEARCH_REPORT.md"
    z[report.relative_to(ROOT).as_posix()] = report.read_bytes()
    for name in ("test_normalform.py", "test_progressive.py"):
        z["tests/" + name] = (ROOT / "tests/parsec_vl" / name).read_bytes()
    for path in sorted(run.glob("*.json")):
        z[f"reference/{path.name}"] = path.read_bytes()
    for path in sorted(run.glob("*/*.json")):
        if path.parent.name not in ("delivery", "logs", "tables"):
            z[f"reference/{path.relative_to(run)}"] = path.read_bytes()
    for path in sorted((run / "tables").glob("*")):
        z[f"expected-exhibits/{path.relative_to(run)}"] = path.read_bytes()
    if review:
        for path in sorted((run / "figures").glob("*.pdf")):
            z[f"reference/{path.relative_to(run)}"] = path.read_bytes()
    z["README.md"] = README.encode()
    z["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    return z


def package(out):
    run = out.resolve()
    dest = run / "delivery"
    dest.mkdir(exist_ok=True)
    for name in (
        "NUMBERS_FREEZE.json",
        "VERIFICATION.md",
        "independent_audit.json",
        "REPORT.md",
    ):
        if not (run / name).is_file():
            raise ValueError(f"Required publication record missing: {name}")
    pack_zip(dest / "benchmark-suite.zip", portable(run, False))
    pack_zip(dest / "review-evidence.zip", portable(run, True), anonymous=True)
    paths = [
        p
        for p in source_files()
        if p.relative_to(ROOT).as_posix() not in EXCLUDE_SOURCE
    ]
    add_source(dest / "source.zip", paths)
    with ZipFile(dest / "source.zip") as z:
        if z.testzip() is not None:
            raise ValueError("Source ZIP integrity failure")
    evidence = walk(run, ("delivery", ".matplotlib")) + walk(ROOT / DOC)
    evidence.extend(ROOT / p for p in ARCHIVAL)
    with tar_open(dest / "research-evidence.tar.gz", "w:gz", compresslevel=6) as z:
        for path in sorted(set(evidence)):
            key = path.relative_to(ROOT).as_posix()
            verify_no_secrets(key, path.read_bytes())
            z.add(path, arcname=key, recursive=False, filter=normalize_owner)
    (dest / "environment.json").write_bytes((run / "environment.json").read_bytes())
    (dest / "SHA256SUMS").write_text(
        "".join(f"{sha(dest / name)}  {name}\n" for name in OUTPUTS)
    )
    print(
        f"Packaged {len(paths)} source entries and {len(set(evidence))} evidence files",
        flush=True,
    )
