"""Create checksummed source, evidence, benchmark and anonymous review archives."""

import argparse
from pathlib import Path
from tarfile import open as tar_open

from package_icaps_budgeted import normalize_owner, pack_zip
from package_icaps_closeout import ROOT, source_files, verify_no_secrets, walk
from package_icaps_tree_final import archive_inputs

from openvlharness.parsec_vl.research.capacity_study import DOC, HERE, PRIOR, source
from openvlharness.parsec_vl.research.progressive_study import RETAINED, sha

REPORT = Path("docs/ICAPS2027_CAPACITY_PHASE1_RESEARCH_REPORT.md")
SCRIPTS = (
    "capacity_cli.py",
    "capacity_audit.py",
    "capacity_exhibits.py",
    "capacity_reproduce.py",
)
PORTABLE_RECORDS = (
    "manifest.json",
    "protocol.json",
    "preregistration.json",
    "source_identity.json",
    "external-preregistration.json",
    "external-preflight.json",
    "NUMBERS_FREEZE.json",
    "theorem-register.json",
    "CLAIMS.json",
    "REQUIREMENTS_ACCEPTANCE.json",
)
README = """# Finite-capacity scheduling, reproducible research artifact

Use Python 3.11, the pinned pip packages in docs/icaps2027/capacity_phase1/requirements-comparator.txt,
and system libz3. From the extraction root run:

    sha256sum -c --quiet SHA256SUMS
    export PYTHONPATH=.:scripts
    python scripts/capacity_reproduce.py

The command independently executes exact mathematical fixtures, rechecks the original recorded
intervals, and regenerates publication tables and figures. Pass --psplib DIR to additionally
bind the official external file bytes to the recorded optimum and source digests. The dataset
can be obtained using the two public URLs in reference/external-preflight.json.

The original and overlay scopes are separate. Validation uses archived numeric records and local
scheduling models, with no external service or credentials.
"""


def base(out, anonymous=False):
    bundle = {
        module + "/__init__.py": b""
        for module in (
            "openvlharness",
            "openvlharness/parsec_vl",
            "openvlharness/parsec_vl/research",
        )
    }
    for name in set(source()) | set(RETAINED) | {"instances.py"}:
        bundle[f"openvlharness/parsec_vl/research/{name}"] = (HERE / name).read_bytes()
    archives = [*archive_inputs(), PRIOR / "delivery/SHA256SUMS"]
    for archive in archives:
        bundle[archive.as_posix()] = (ROOT / archive).read_bytes()
    for name in SCRIPTS:
        bundle["scripts/" + name] = (ROOT / "scripts" / name).read_bytes()
    test = "test_capacity_phase1.py"
    bundle[f"tests/{test}"] = (ROOT / "tests/parsec_vl" / test).read_bytes()
    for doc in walk(ROOT / DOC) + [ROOT / REPORT]:
        bundle[doc.relative_to(ROOT).as_posix()] = doc.read_bytes()
    for name in PORTABLE_RECORDS:
        if (out / name).is_file():
            bundle["reference/" + name] = (out / name).read_bytes()
    for item in out.glob("*/results.json"):
        bundle[f"reference/{item.relative_to(out)}"] = item.read_bytes()
    audit = out / "audits/independent.json"
    bundle[f"reference/{audit.relative_to(out)}"] = audit.read_bytes()
    for item in sorted((out / "tables").glob("*.csv")):
        bundle[f"expected-tables/{item.name}"] = item.read_bytes()
    if anonymous:
        for item in sorted((out / "figures").glob("*.pdf")):
            bundle[f"figures/{item.name}"] = item.read_bytes()
    bundle["README.md"] = README.encode()
    bundle["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    return bundle


def package(out):
    out = out.resolve()
    dest = out / "delivery"
    dest.mkdir(exist_ok=True)
    portable = base(out)
    pack_zip(dest / "benchmark-suite.zip", portable)
    pack_zip(dest / "review-evidence.zip", base(out, anonymous=True), anonymous=True)
    excluded = {
        "advisor_ui_demo_kit.zip",
        "scripts/start_live_services.sh",
        ".env.example",
    }
    full = {
        x.relative_to(ROOT).as_posix(): x.read_bytes()
        for x in source_files()
        if x.relative_to(ROOT).as_posix() not in excluded
    }
    # Full source keeps native checkout initializers and the repository README.
    pack_zip(dest / "source.zip", portable | full)
    evidence = walk(out, ("delivery", ".matplotlib"))
    evidence.extend(
        ROOT / p for p in (*archive_inputs(), PRIOR / "delivery/SHA256SUMS")
    )
    evidence.extend(walk(ROOT / DOC))
    evidence.append(ROOT / REPORT)
    with tar_open(dest / "research-evidence.tar.gz", "w:gz", compresslevel=5) as tar:
        for path in sorted(set(evidence)):
            name = path.relative_to(ROOT).as_posix()
            verify_no_secrets(name, path.read_bytes())
            tar.add(path, arcname=name, recursive=False, filter=normalize_owner)
    (dest / "environment.json").write_bytes((out / "environment.json").read_bytes())
    contents = [p for p in sorted(dest.iterdir()) if p.name != "SHA256SUMS"]
    (dest / "SHA256SUMS").write_text("".join(f"{sha(x)}  {x.name}\n" for x in contents))
    print(
        f"Packed {len(full)} repository source files and {len(set(evidence))} evidence records"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, type=Path)
    package(p.parse_args().out)
