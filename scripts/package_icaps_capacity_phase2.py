"""Additional Phase 2 delivery: checksummed source, evidence, benchmark-suite and anonymous
review archives, plus a clean-extraction verification.

    python scripts/package_icaps_capacity_phase2.py --out RUN [--verify]
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from hashlib import sha256
from pathlib import Path, PurePosixPath
from tarfile import open as tar_open
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = Path("openvlharness/parsec_vl/research")
DOCS = Path("docs/icaps2027/capacity_phase2")
REPORT = Path("docs/ICAPS2027_CAPACITY_PHASE2_RESEARCH_REPORT.md")
SCRIPTS = ("capacity2_cli.py", "capacity2_audit.py", "capacity2_exhibits.py", "capacity2_demo.py",
           "run_icaps_capacity_phase2.sh", "package_icaps_capacity_phase2.py")
TESTS = ("tests/parsec_vl/test_capacity_phase2.py",)
PILOTS = ("outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r1",
          "outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r2")
HISTORY_INPUTS = (
    "outputs/parsec_vl/icaps2027-publication/final/heldout/manifest.json",
    "outputs/parsec_vl/icaps2027-publication/final/larger/manifest.json",
    "outputs/parsec_vl/icaps2027-publication/final/heldout/results.json",
    "outputs/parsec_vl/icaps2027-closeout/run-20261202/structural_generalization/manifest.json",
    "outputs/parsec_vl/icaps2027-closeout/run-20261202/structural_generalization/results.json",
    "outputs/parsec_vl/icaps2027-closeout/run-20261202/tables/instance_certificates.csv",
    "outputs/parsec_vl/icaps2027-closeout/run-20261202/references_heldout/results.json",
    "outputs/parsec_vl/icaps2027-closeout/run-20261202/references_larger/results.json",
    "outputs/parsec_vl/icaps2027-capacity/additional-phase1-20261205-r4/historical/results.json",
)
RECORDS = ("preregistration.json", "preregistration.sha256", "NUMBERS_FREEZE.json", "environment.json",
           "source-identity.json", "starting-state.json", "theorem-register.json", "CLAIMS.json",
           "REQUIREMENTS_ACCEPTANCE.json", "manifest.json", "VERIFICATION.md", "REPORT.md",
           "REPRODUCIBILITY.md", "PHASE3_HANDOFF.md")
SECRET = re.compile(rb"(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN (?:[A-Z]+ )?PRIVATE KEY|SERPER_API_KEY\s*=\s*\S{8,})")
IDENTIFYING = re.compile(rb"/(?:home|Users)/|" + rb"git" + rb"@|" + rb"mail" + rb"to:|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.(?:edu|com|org)")
README = """# Information-capacity scheduling: Additional Phase 2 benchmark suite

Python 3.11+, OR-Tools on PYTHONPATH (only for the Phase 1 comparator), system libz3.

    sha256sum -c --quiet SHA256SUMS
    export PYTHONPATH=.
    python -m pytest -q tests/test_capacity_phase2.py
    python scripts/capacity2_cli.py stage interval --out run
    python scripts/capacity2_cli.py stage parametric --out run
    python scripts/capacity2_cli.py audit --out reference   # re-audits the frozen records

reference/ holds the frozen records of the final run (populations, results, audits, tables);
history/ holds the archived inputs that the historical stages read (run from a directory where
history/outputs is linked as outputs/).
"""


def sha(blob):
    return sha256(blob).hexdigest()


def check(name, blob, anonymous=False):
    if Path(name).name in (".env", "id_rsa", "id_ed25519"):
        raise ValueError(f"sensitive file {name}")
    if SECRET.search(blob):
        raise ValueError(f"candidate secret in {name}")
    if anonymous and IDENTIFYING.search(blob):
        raise ValueError(f"identifying content in anonymous archive member {name}")


def pack_zip(path, files, anonymous=False):
    sums = "".join(f"{sha(b)}  {n}\n" for n, b in sorted(files.items()))
    entries = {**files, "SHA256SUMS": sums.encode()}
    with ZipFile(path, "w", ZIP_DEFLATED, compresslevel=7) as z:
        for name, blob in sorted(entries.items()):
            pp = PurePosixPath(name)
            if pp.is_absolute() or ".." in pp.parts:
                raise ValueError(f"nonportable member {name}")
            check(name, blob, anonymous)
            z.writestr(name, blob)


def research_files():
    return sorted(p for p in (ROOT / RESEARCH).glob("*.py"))


def portable(out, anonymous=False):
    files = {f"{m}/__init__.py": b"" for m in ("openvlharness", "openvlharness/parsec_vl",
                                                "openvlharness/parsec_vl/research")}
    for p in research_files():
        if p.name != "__init__.py":
            files[(RESEARCH / p.name).as_posix()] = p.read_bytes()
    for s in SCRIPTS:
        files[f"scripts/{s}"] = (ROOT / "scripts" / s).read_bytes()
    for t in TESTS:
        files[f"tests/{Path(t).name}"] = (ROOT / t).read_bytes()
    for d in sorted((ROOT / DOCS).glob("*.md")):
        files[(DOCS / d.name).as_posix()] = d.read_bytes()
    files[REPORT.as_posix()] = (ROOT / REPORT).read_bytes()
    for r in RECORDS:
        if (out / r).is_file():
            files[f"reference/{r}"] = (out / r).read_bytes()
    for sub in ("populations", "tables", "audits", "examples", "counterexamples", "demo"):
        for p in sorted((out / sub).glob("*")):
            if p.is_file():
                files[f"reference/{sub}/{p.name}"] = p.read_bytes()
    for p in sorted(out.glob("*/results.json")):
        files[f"reference/{p.relative_to(out).as_posix()}"] = p.read_bytes()
    if anonymous:
        for p in sorted((out / "figures").glob("*")):
            files[f"figures/{p.name}"] = p.read_bytes()
        # environment and starting state carry machine paths and git identity: omit from review copy
        for k in ("reference/environment.json", "reference/starting-state.json", "reference/source-identity.json"):
            files.pop(k, None)
    else:
        for h in HISTORY_INPUTS:
            files[f"history/{h}"] = (ROOT / h).read_bytes()
    files["README.md"] = README.encode()
    if (ROOT / "LICENSE").is_file():
        files["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    return files


def repository_sources():
    cmd = ("git", "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    paths = subprocess.check_output(cmd, cwd=ROOT).decode().split("\0")
    keep = {}
    for p in paths:
        if not p or p.startswith(("prompts/", "outputs/", "result_cache/")) or p.endswith(".zip"):
            continue
        f = ROOT / p
        if f.is_file() and f.stat().st_size < 20_000_000 and Path(p).name not in (".env",):
            keep[p] = f.read_bytes()
    return keep


def walk(directory, exclude=("delivery", ".matplotlib", "__pycache__")):
    return sorted(p for p in directory.rglob("*") if p.is_file() and not set(exclude) & set(p.parts))


def normalize(info):
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    return info


def package(out):
    out = out.resolve()
    dest = out / "delivery"
    dest.mkdir(exist_ok=True)
    pack_zip(dest / "benchmark-suite.zip", portable(out))
    pack_zip(dest / "review-evidence-anonymous.zip", portable(out, anonymous=True), anonymous=True)
    src = repository_sources()
    for k, b in list(src.items()):
        check(k, b)
    pack_zip(dest / "source.zip", src)
    evidence = walk(out) + [p for pilot in PILOTS for p in walk(ROOT / pilot)]
    evidence += [ROOT / h for h in HISTORY_INPUTS] + sorted((ROOT / DOCS).glob("*.md")) + [ROOT / REPORT]
    with tar_open(dest / "research-evidence.tar.gz", "w:gz", compresslevel=6) as tar:
        for p in sorted(set(evidence)):
            name = p.relative_to(ROOT).as_posix()
            check(name, p.read_bytes())
            tar.add(p, arcname=name, recursive=False, filter=normalize)
    if (out / "demo/advisor_demo.md").is_file():
        (dest / "advisor_demo.md").write_bytes((out / "demo/advisor_demo.md").read_bytes())
    contents = [p for p in sorted(dest.iterdir()) if p.is_file() and p.name not in ("SHA256SUMS", "CLEAN_EXTRACTION.json")]
    (dest / "SHA256SUMS").write_text("".join(f"{sha(p.read_bytes())}  {p.name}\n" for p in contents))
    print(f"packed {len(src)} repository sources, {len(set(evidence))} evidence files")
    return dest


def verify(dest):
    """Extract the benchmark suite into an empty directory and rerun checks there."""
    report = {"schema": "capacity-phase2-clean-extraction-v1", "steps": []}
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH",)}
    ortools = "/tmp/parsec-budgeted-ortools"
    with tempfile.TemporaryDirectory(prefix="capacity2-clean-") as tmp:
        tmp = Path(tmp)
        with ZipFile(dest / "benchmark-suite.zip") as z:
            z.extractall(tmp)
        env["PYTHONPATH"] = f"{tmp}:{ortools}"
        env["OMP_NUM_THREADS"], env["CUDA_VISIBLE_DEVICES"] = "1", ""
        steps = [
            ("sha256sum", ["sha256sum", "-c", "--quiet", "SHA256SUMS"]),
            ("targeted_tests", [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                "tests/test_capacity_phase2.py"]),
            ("interval_stage", [sys.executable, "scripts/capacity2_cli.py", "stage", "interval", "--out", "run"]),
            ("parametric_stage_limited", [sys.executable, "scripts/capacity2_cli.py", "stage", "parametric",
                                          "--out", "run", "--limit", "12"]),
        ]
        for name, cmd in steps:
            r = subprocess.run(cmd, cwd=tmp, env=env, capture_output=True, text=True, timeout=3600)
            report["steps"].append({"step": name, "returncode": r.returncode,
                                    "tail": (r.stdout + r.stderr)[-600:]})
        # compare regenerated rows with the frozen records
        cmp = {}
        for stage in ("interval", "parametric"):
            mine = json.loads((tmp / "run" / stage / "results.json").read_text())["rows"]
            ref = {r["id"]: r for r in json.loads((tmp / "reference" / stage / "results.json").read_text())["rows"]}
            keys = ("complete", "reference") if stage == "interval" else ("S2_W3", "S4_W3", "certificate")
            cmp[stage] = {"rows": len(mine),
                          "identical_on_keys": sum(all(r.get(k) == ref[r["id"]].get(k) for k in keys) for r in mine)}
        report["frozen_comparison"] = cmp
        pre = sha((tmp / "run/preregistration.json").read_bytes())
        report["preregistration_sha256"] = pre
        report["preregistration_matches"] = pre == (tmp / "reference/preregistration.sha256").read_text().split()[0]
    report["passed"] = (all(s["returncode"] == 0 for s in report["steps"]) and report["preregistration_matches"]
                        and all(v["rows"] == v["identical_on_keys"] for v in report["frozen_comparison"].values()))
    (dest / "CLEAN_EXTRACTION.json").write_text(json.dumps(report, indent=1) + "\n")
    print("clean extraction", "PASSED" if report["passed"] else "FAILED")
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    d = package(a.out)
    if a.verify:
        verify(d)
