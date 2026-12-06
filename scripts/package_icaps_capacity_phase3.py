"""Additional Phase 3 delivery (task sections 184, 225-227).

    python scripts/package_icaps_capacity_phase3.py --out RUN [--verify]

Archives written to RUN/delivery/:
  source.zip                       repository sources (no prompts/outputs/archives)
  research-evidence.tar.gz         complete run directory + Phase 2 inputs + docs + report
  benchmark-suite.zip              standalone suite (research source, scripts, tests, frozen inputs,
                                   frozen records under reference/, Phase 2 inputs under history/)
  review-evidence-anonymous.zip    the suite without machine paths, git identity or history inputs
  proof-dossier.zip                theorems, proofs, assumption ledger, register, certificate examples
  audit-package.zip                independent checkers, audits, corruptions, counterexamples, Phase 2
                                   diagnostic archive (retained) and the Phase 3 diagnostic package
  environment.json, REPRODUCIBILITY.md, advisor_demo.md, SHA256SUMS
--verify extracts every archive into an empty directory, checks inner checksums, scans the
anonymous archive for identifying content and reruns representative experiments from the suite.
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
DOCS = Path("docs/icaps2027/capacity_phase3")
REPORT = Path("docs/ICAPS2027_CAPACITY_PHASE3_RESEARCH_REPORT.md")
SCRIPTS = ("capacity3_cli.py", "capacity3_audit.py", "capacity3_exhibits.py", "capacity3_demo.py",
           "capacity3_manifests.py", "capacity3_task_budget.py", "capacity3_psplib_supplement.py", "run_icaps_capacity_phase3.sh", "package_icaps_capacity_phase3.py")
TESTS = ("tests/parsec_vl/test_capacity_phase3.py",)
P2 = "outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3"
PHASE2_INPUTS = tuple(f"{P2}/{x}" for x in (
    "populations/parametric.json", "populations/flexible.json", "populations/fresh.json",
    "flexible/results.json", "fresh/results.json", "historical-reconciliation/results.json",
    "psplib/results.json", "preregistration.json", "NUMBERS_FREEZE.json"))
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
           "source-identity.json", "starting-state.json", "theorem-register.json", "literature-matrix.json", "CLAIMS.json",
           "REQUIREMENTS_ACCEPTANCE.json", "manifest.json", "VERIFICATION.md", "REPORT.md",
           "REPRODUCIBILITY.md", "PHASE4_HANDOFF.md", "FINAL_STOP_DECISION.md")
PROOF_DOCS = ("THEORY.md", "ASSUMPTION_LEDGER.md", "THEOREM_REGISTER.md", "RESOURCE_ORDER_PROOF.md",
              "CONDITIONED_SEPARATION_PROOF.md", "ACQUISITION_FORCING_PROOF.md", "INFORMATION_CAPACITY_FEEDBACK.md",
              "JOINT_DEADLINE_CHARGE_THEORY.md", "EXPECTED_COUPLING_RELAXATION.md", "SCENARIO_GROUP_BOUNDS.md",
              "CERTIFICATE_SOUNDNESS.md", "COMPLEXITY.md", "PHASE2_CORRECTNESS_REPAIRS.md", "PHASE3_DEFECTS_AND_DEVIATIONS.md",
              "REFERENCE_EXACTNESS_CONTRACT.md", "EXPECTED_EXACTNESS_STATUS.md", "PARAMETER_SYMBOLIC_VERIFICATION.md",
              "FIXED_DEADLINE_CHARGE_REFERENCE.md", "ANALYTICAL_WITNESSES.md", "LITERATURE_MATRIX.md")
CHECKERS = ("capacity_conditioned_check.py", "capacity_scalar_certificate.py", "capacity_history.py",
            "capacity_joint_reference.py", "capacity_phase3_corruptions.py", "capacity_phase3_symbolic.py",
            "causal_capacity.py", "capacity_reference.py")
SECRET = re.compile(rb"(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN (?:[A-Z]+ )?PRIVATE KEY|SERPER_API_KEY\s*=\s*\S{8,})")
IDENTIFYING = re.compile(rb"/(?:home|Users)/|" + rb"git" + rb"@|" + rb"mail" + rb"to:|"
                         rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.(?:edu|com|org)")
README = """# Information-capacity scheduling: Additional Phase 3 benchmark suite

Python 3.11+, system libz3 (symbolic checks), OR-Tools on PYTHONPATH only for the Phase 1 comparator.

    sha256sum -c --quiet SHA256SUMS
    export PYTHONPATH=.
    python -m pytest -q tests/test_capacity_phase3.py
    python scripts/capacity3_cli.py stage witness --out run
    python scripts/capacity3_cli.py stage corruption --out run
    python scripts/capacity3_cli.py audit --out reference     # re-audits the frozen records

reference/ holds the frozen records of the final run (preregistration, populations, raw results,
audits, tables, certificates, counterexamples). history/ holds the Phase 1/2 inputs the
retrospective stages read: run from a directory where history/outputs is linked as outputs/
(the suite ships that link's target, so `ln -s history/outputs outputs` is enough).
The PSPLIB stage needs the public j30 archive at /tmp/parsec-capacity-psplib/j30.sm.tgz.
"""


def sha(blob):
    return sha256(blob).hexdigest()


def check(name, blob, anonymous=False):
    if Path(name).name in (".env", "id_rsa", "id_ed25519"):
        raise ValueError(f"sensitive file {name}")
    if SECRET.search(blob):
        raise ValueError(f"candidate secret in {name}")
    if anonymous and IDENTIFYING.search(blob):
        raise ValueError(f"identifying content in anonymous archive member {name}: "
                         f"{IDENTIFYING.search(blob).group(0)[:40]!r}")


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
    return len(entries)


def scrub(blob):
    """Anonymous copy of a JSON/text record: drop absolute machine paths."""
    text = blob.decode("utf-8", "replace")
    text = re.sub(r"/(?:home|Users)/[^\s\"']*?/BITE-harness/", "", text)
    text = re.sub(r"/(?:home|Users)/[^\s\"']+", "<path>", text)
    return text.encode()


def run_records(out, anonymous):
    files = {}
    for r in RECORDS:
        if (out / r).is_file():
            files[f"reference/{r}"] = (out / r).read_bytes()
    for sub in ("populations", "tables", "audits", "examples", "counterexamples", "certificates", "demo"):
        for p in sorted((out / sub).rglob("*")) if (out / sub).is_dir() else ():
            if p.is_file():
                files[f"reference/{p.relative_to(out).as_posix()}"] = p.read_bytes()
    for p in sorted(out.glob("*/results.json")):
        files[f"reference/{p.relative_to(out).as_posix()}"] = p.read_bytes()
    if anonymous:
        for k in ("reference/environment.json", "reference/starting-state.json", "reference/source-identity.json",
                  "reference/manifest.json"):
            files.pop(k, None)
        files = {k: scrub(v) for k, v in files.items()}
    return files


def portable(out, anonymous=False):
    files = {f"{m}/__init__.py": b"" for m in ("openvlharness", "openvlharness/parsec_vl",
                                                "openvlharness/parsec_vl/research")}
    for p in sorted((ROOT / RESEARCH).glob("*.py")):
        if p.name != "__init__.py":
            files[(RESEARCH / p.name).as_posix()] = p.read_bytes()
    for s in SCRIPTS:
        files[f"scripts/{s}"] = (ROOT / "scripts" / s).read_bytes()
    for t in TESTS:
        files[f"tests/{Path(t).name}"] = (ROOT / t).read_bytes()
    for d in sorted((ROOT / DOCS).glob("*.md")):
        files[(DOCS / d.name).as_posix()] = d.read_bytes()
    files[REPORT.as_posix()] = (ROOT / REPORT).read_bytes()
    files.update(run_records(out, anonymous))
    if anonymous:
        for p in sorted((out / "figures").glob("*")):
            files[f"figures/{p.name}"] = p.read_bytes()
        files = {k: (scrub(v) if not k.endswith((".png", ".zip")) else v) for k, v in files.items()}
    else:
        for h in HISTORY_INPUTS + PHASE2_INPUTS:
            if (ROOT / h).is_file():
                files[f"history/{h}"] = (ROOT / h).read_bytes()
    files["README.md"] = README.encode()
    if (ROOT / "LICENSE").is_file():
        files["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    return files


def proof_dossier(out):
    files = {}
    for d in PROOF_DOCS:
        if (ROOT / DOCS / d).is_file():
            files[f"proofs/{d}"] = (ROOT / DOCS / d).read_bytes()
    for r in ("theorem-register.json", "CLAIMS.json"):
        if (out / r).is_file():
            files[r] = (out / r).read_bytes()
    for p in sorted((out / "certificates").rglob("*")) if (out / "certificates").is_dir() else ():
        if p.is_file():
            files[f"certificate-examples/{p.relative_to(out / 'certificates').as_posix()}"] = p.read_bytes()
    for c in ("capacity_conditioned_check.py", "capacity_conditioned.py"):
        files[f"source/{c}"] = (ROOT / RESEARCH / c).read_bytes()
    return files


def audit_package(out):
    files = {}
    for c in CHECKERS:
        files[f"checkers/{c}"] = (ROOT / RESEARCH / c).read_bytes()
    files["checkers/capacity3_audit.py"] = (ROOT / "scripts/capacity3_audit.py").read_bytes()
    for sub in ("audits", "counterexamples", "certificates"):
        for p in sorted((out / sub).rglob("*")) if (out / sub).is_dir() else ():
            if p.is_file():
                files[p.relative_to(out).as_posix()] = p.read_bytes()
    for stage in ("corruption", "repair_scalar", "repair_flexible", "repair_fresh", "repair_history", "witness",
                  "lambda", "gaps", "flexible", "development", "tiny", "interaction", "broad", "symbolic",
                  "historical", "psplib", "scaling"):
        if (out / stage / "results.json").is_file():
            files[f"diagnostics_phase3/{stage}/results.json"] = (out / stage / "results.json").read_bytes()
    if (out / "VERIFICATION.md").is_file():
        files["VERIFICATION.md"] = (out / "VERIFICATION.md").read_bytes()
    # retained Phase 2 independent diagnostic archive (section 226)
    d2 = out / "diagnostics_phase2"
    for p in sorted(d2.rglob("*")) if d2.is_dir() else ():
        if p.is_file() and p.stat().st_size < 50_000_000:
            files[f"diagnostics_phase2/{p.relative_to(d2).as_posix()}"] = p.read_bytes()
    if (ROOT / DOCS / "DIAGNOSTICS.md").is_file():
        files["DIAGNOSTICS.md"] = (ROOT / DOCS / "DIAGNOSTICS.md").read_bytes()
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
    counts = {"benchmark-suite.zip": pack_zip(dest / "benchmark-suite.zip", portable(out)),
              "review-evidence-anonymous.zip": pack_zip(dest / "review-evidence-anonymous.zip",
                                                        portable(out, anonymous=True), anonymous=True),
              "proof-dossier.zip": pack_zip(dest / "proof-dossier.zip", proof_dossier(out)),
              "audit-package.zip": pack_zip(dest / "audit-package.zip", audit_package(out))}
    src = repository_sources()
    for k, b in list(src.items()):
        check(k, b)
    counts["source.zip"] = pack_zip(dest / "source.zip", src)
    evidence = walk(out) + [ROOT / h for h in HISTORY_INPUTS + PHASE2_INPUTS if (ROOT / h).is_file()]
    evidence += sorted((ROOT / DOCS).glob("*.md")) + [ROOT / REPORT]
    with tar_open(dest / "research-evidence.tar.gz", "w:gz", compresslevel=6) as tar:
        for p in sorted(set(evidence)):
            name = p.relative_to(ROOT).as_posix()
            check(name, p.read_bytes())
            tar.add(p, arcname=name, recursive=False, filter=normalize)
    counts["research-evidence.tar.gz"] = len(set(evidence))
    for name, src_path in (("advisor_demo.md", out / "demo/advisor_demo.md"), ("environment.json", out / "environment.json"),
                           ("REPRODUCIBILITY.md", out / "REPRODUCIBILITY.md")):
        if src_path.is_file():
            (dest / name).write_bytes(src_path.read_bytes())
    (dest / "MEMBER_COUNTS.json").write_text(json.dumps(counts, indent=1) + "\n")  # before the checksums
    contents = [p for p in sorted(dest.iterdir())
                if p.is_file() and p.name not in ("SHA256SUMS", "CLEAN_EXTRACTION.json")]
    (dest / "SHA256SUMS").write_text("".join(f"{sha(p.read_bytes())}  {p.name}\n" for p in contents))
    print("packed", counts)
    return dest


def inner_checksums(zpath, tmp):
    target = tmp / zpath.stem
    with ZipFile(zpath) as z:
        z.extractall(target)
    r = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=target, capture_output=True, text=True)
    return target, r.returncode, (r.stdout + r.stderr)[-400:]


def verify(dest):
    """Clean extraction of every archive plus representative reruns from the standalone suite."""
    report = {"schema": "capacity-phase3-clean-extraction-v1", "archives": {}, "steps": []}
    r = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=dest, capture_output=True, text=True)
    report["outer_checksums"] = {"returncode": r.returncode, "tail": (r.stdout + r.stderr)[-400:]}
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH",)}
    ortools = "/tmp/parsec-budgeted-ortools"
    with tempfile.TemporaryDirectory(prefix="capacity3-clean-") as tmp:
        tmp = Path(tmp)
        roots = {}
        for z in ("benchmark-suite.zip", "review-evidence-anonymous.zip", "proof-dossier.zip", "audit-package.zip",
                  "source.zip"):
            target, rc, tail = inner_checksums(dest / z, tmp)
            roots[z] = target
            report["archives"][z] = {"inner_checksums_returncode": rc, "tail": tail}
        with tar_open(dest / "research-evidence.tar.gz") as tar:
            names = tar.getnames()
        report["archives"]["research-evidence.tar.gz"] = {"members": len(names), "readable": True}
        # anonymous scan of every extracted member
        hits = []
        for p in roots["review-evidence-anonymous.zip"].rglob("*"):
            if p.is_file() and IDENTIFYING.search(p.read_bytes()):
                hits.append(p.relative_to(roots["review-evidence-anonymous.zip"]).as_posix())
        report["anonymous_identifying_members"] = hits
        suite = roots["benchmark-suite.zip"]
        (suite / "outputs").symlink_to(suite / "history" / "outputs", target_is_directory=True)
        env["PYTHONPATH"] = f"{suite}:{ortools}"
        env["OMP_NUM_THREADS"], env["CUDA_VISIBLE_DEVICES"] = "1", ""
        steps = [
            ("import", [sys.executable, "-c", "import openvlharness.parsec_vl.research.capacity_phase3_study"]),
            ("targeted_tests", [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x",
                                "tests/test_capacity_phase3.py"]),
            ("witness_stage", [sys.executable, "scripts/capacity3_cli.py", "stage", "witness", "--out", "run"]),
            ("corruption_stage", [sys.executable, "scripts/capacity3_cli.py", "stage", "corruption", "--out", "run"]),
            ("gaps_stage_limited", [sys.executable, "scripts/capacity3_cli.py", "stage", "gaps", "--out", "run",
                                    "--limit", "6"]),
            ("reaudit_frozen_records", [sys.executable, "scripts/capacity3_cli.py", "audit", "--out", "reference"]),
            ("regenerate_exhibits", [sys.executable, "scripts/capacity3_cli.py", "tables", "--out", "reference"]),
        ]
        for name, cmd in steps:
            rr = subprocess.run(cmd, cwd=suite, env=env, capture_output=True, text=True, timeout=5400)
            report["steps"].append({"step": name, "returncode": rr.returncode, "tail": (rr.stdout + rr.stderr)[-700:]})
        cmp = {}
        for stage, keys in (("witness", ("X6", "LD", "LE", "X10", "X11", "expected_optimum", "checks_passed")),
                            ("corruption", ("class", "outcome", "detected")),
                            ("gaps", ("X6", "LE", "X11", "expected_optimum", "gap_class"))):
            mine_p = suite / "run" / stage / "results.json"
            ref_p = suite / "reference" / stage / "results.json"
            if not (mine_p.exists() and ref_p.exists()):
                cmp[stage] = {"status": "MISSING"}
                continue
            mine = json.loads(mine_p.read_text())["rows"]
            ref = json.loads(ref_p.read_text())["rows"]
            key = (lambda r: (r.get("id"), r.get("class"), r.get("artifact"))) if stage == "corruption" else \
                (lambda r: r.get("id"))
            refd = {key(r): r for r in ref}
            same = sum(1 for r in mine if key(r) in refd and all(r.get(k) == refd[key(r)].get(k) for k in keys))
            cmp[stage] = {"rows": len(mine), "identical_on_keys": same}
        report["frozen_comparison"] = cmp
        pre = sha((suite / "run/preregistration.json").read_bytes())
        report["preregistration_sha256"] = pre
        report["preregistration_matches"] = pre == (suite / "reference/preregistration.sha256").read_text().split()[0]
    report["passed"] = (report["outer_checksums"]["returncode"] == 0
                        and all(a.get("inner_checksums_returncode", 0) == 0 for a in report["archives"].values())
                        and not report["anonymous_identifying_members"]
                        and all(s["returncode"] == 0 for s in report["steps"])
                        and report["preregistration_matches"]
                        and all(v.get("rows") == v.get("identical_on_keys") for v in report["frozen_comparison"].values()))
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
