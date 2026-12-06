"""Seal the scientific source and anonymous Phase 3 review supplement."""

from pathlib import Path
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
from package_icaps_normalform import ARCHIVAL as EARLIER

from openvlharness.parsec_vl.research.progressive_study import RETAINED, sha
from openvlharness.parsec_vl.research.tree_study import (
    DOC,
    HERE,
    PHASE2,
    source_identity,
)

OUTPUTS = (
    "source.zip",
    "research-evidence.tar.gz",
    "benchmark-suite.zip",
    "review-evidence.zip",
    "environment.json",
)
REPORT = Path("docs/ICAPS2027_FINAL_LONG_PAPER_RESEARCH_REPORT.md")
SCRIPTS = (
    "tree_cli.py",
    "tree_audit.py",
    "tree_publish.py",
    "tree_exhibits.py",
    "tree_reproduce.py",
    "normalform_exhibits.py",
)
PHASE2_EVIDENCE = tuple(
    PHASE2 / p
    for p in (
        "delivery/SHA256SUMS",
        "generation_manifest.json",
        "fresh_benchmarks/results.json",
        "frontier/results.json",
        "phase1_regression/results.json",
        "historical/results.json",
        "capacity_repair/results.json",
        "workflows/results.json",
    )
)
README = """# Independently verify the compact information-tree scheduling artifact

Use Python 3.11 and install the pinned comparator dependencies in docs/icaps2027/progressive_phase3/requirements-comparator.txt.

~~~sh
sha256sum -c --quiet SHA256SUMS
python -m pip install -r docs/icaps2027/progressive_phase3/requirements-comparator.txt
export PYTHONPATH=.
export MPLCONFIGDIR=/tmp/parsec-tree-matplotlib
python scripts/tree_reproduce.py
~~~

The script verifies imports from this archive, executes the permanent mathematical tests, independently verifies retained evidence, regenerates exhibits, runs a fresh smoke suite and reproduces tree equivalence, scalar frontiers and original-event certificates. Deterministic mathematical evidence is matched independently of wall time.

The archive retains earlier mathematical inputs for those comparisons. The historical experimental generators and synthetic fixture operation records need no credentials, services, GPUs or account-specific endpoint access. Corpus limitations and negative findings are reported in the documentation.
"""


def archive_inputs():
    extra = tuple(
        p.relative_to(ROOT) for p in (ROOT / PHASE2 / "unsupported").glob("*.json")
    )
    return (*EARLIER, *PHASE2_EVIDENCE, *extra)


def portable(out, with_figures):
    files = {
        p + "/__init__.py": b""
        for p in (
            "openvlharness",
            "openvlharness/parsec_vl",
            "openvlharness/parsec_vl/research",
        )
    }
    for name in set(source_identity()) | set(RETAINED) | {"instances.py"}:
        files["openvlharness/parsec_vl/research/" + name] = (HERE / name).read_bytes()
    for p in archive_inputs():
        files[p.as_posix()] = (ROOT / p).read_bytes()
    for name in SCRIPTS:
        files["scripts/" + name] = (ROOT / "scripts" / name).read_bytes()
    for name in (
        "test_information_tree.py",
        "test_normalform.py",
        "test_progressive.py",
    ):
        files["tests/" + name] = (ROOT / "tests/parsec_vl" / name).read_bytes()
    for path in (
        *walk(ROOT / DOC),
        *walk(ROOT / "docs/icaps2027/progressive_phase2"),
        ROOT / REPORT,
    ):
        files[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    for path in sorted(out.glob("*.json")):
        files["reference/" + path.name] = path.read_bytes()
    for path in sorted(out.glob("*/*.json")):
        if path.parent.name not in ("delivery", "logs", "tables"):
            files[f"reference/{path.relative_to(out)}"] = path.read_bytes()
    for path in sorted((out / "tables").glob("*")):
        files[f"expected-exhibits/{path.relative_to(out)}"] = path.read_bytes()
    if with_figures:
        for path in sorted((out / "figures").glob("*.pdf")):
            files[f"reference/{path.relative_to(out)}"] = path.read_bytes()
    files["README.md"] = README.encode()
    files["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    return files


def package(out):
    root = out.resolve()
    for required in (
        "independent_audit.json",
        "GATE_PHASE3.json",
        "REPORT.md",
        "VERIFICATION.md",
    ):
        if not (root / required).is_file():
            raise ValueError(f"Required evidence missing: {required}")
    dest = root / "delivery"
    dest.mkdir(exist_ok=True)
    pack_zip(dest / "benchmark-suite.zip", portable(root, False))
    pack_zip(dest / "review-evidence.zip", portable(root, True), anonymous=True)
    exclude = {
        "advisor_ui_demo_kit.zip",
        "scripts/start_live_services.sh",
        ".env.example",
    }
    choices = [
        p for p in source_files() if p.relative_to(ROOT).as_posix() not in exclude
    ]
    add_source(dest / "source.zip", choices)
    with ZipFile(dest / "source.zip") as source:
        assert source.testzip() is None
    retained = (
        walk(root, ("delivery", ".matplotlib")) + walk(ROOT / DOC) + [ROOT / REPORT]
    )
    retained.extend(ROOT / p for p in archive_inputs())
    with tar_open(dest / "research-evidence.tar.gz", "w:gz", compresslevel=6) as bundle:
        for path in sorted(set(retained)):
            name = path.relative_to(ROOT).as_posix()
            verify_no_secrets(name, path.read_bytes())
            bundle.add(path, arcname=name, recursive=False, filter=normalize_owner)
    (dest / "environment.json").write_bytes((root / "environment.json").read_bytes())
    (dest / "SHA256SUMS").write_text(
        "".join(f"{sha(dest / name)}  {name}\n" for name in OUTPUTS)
    )
    print(
        f"Packaged {len(choices)} source files and {len(set(retained))} internal evidence records",
        flush=True,
    )
