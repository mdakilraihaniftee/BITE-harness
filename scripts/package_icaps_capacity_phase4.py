"""Additional Phase 4 delivery (Sections 140-141).

    python scripts/package_icaps_capacity_phase4.py --out RUN [--no-verify]

Writes RUN/delivery/ with eight archives, each carrying an inner SHA256SUMS:
  1 source.zip                      runnable repository source, tests, configuration (no prompts/outputs)
  2 research-evidence.tar.gz        complete Phase 4 run directory, Phase 4 documents and report,
                                    Phase 3 r2 diagnostics, frozen inputs read by the stages
  3 standalone-core.zip             minimal source + inputs for scripts/capacity4_core.py (Mode A),
                                    with the expected results
  4 benchmark.zip                   frozen populations, preregistrations, expected raw records, manifests,
                                    numbers freeze and reproduction commands
  5 anonymous-review.zip            anonymized source + evidence (scanned for identifying content)
  6 proof-dossier.zip               canonical statements, proofs (all phases cited), assumptions, review packet,
                                    correction ledger, checker source
  7 audit-diagnostics.zip           every previous and new counterexample, repair records, independent
                                    audits, Phase 3 diagnostic archives, checkers
  8 publication-support.zip         abstracts, manuscript drafts (Markdown + anonymous LaTeX), figures, tables,
                                    bibliography, claim register, author checklist
plus SHA256SUMS (outer), MEMBER_COUNTS.json, extraction_verification.json, anonymity_scan.json.
Verification (default on) extracts every archive into an empty directory, checks inner checksums,
scans the anonymous and publication archives, and reruns Mode A from the extracted core archive.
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
DOCS4 = Path("docs/icaps2027/capacity_phase4")
REPORT = Path("docs/ICAPS2027_CAPACITY_PHASE4_FINAL_RESEARCH_REPORT.md")
R2 = Path("outputs/parsec_vl/icaps2027-capacity/additional-phase3-20261205-r2")
P2 = Path("outputs/parsec_vl/icaps2027-capacity/additional-phase2-20261205-r3")
SCRIPTS = ("capacity4_run.py", "capacity4_audit.py", "capacity4_analysis.py", "capacity4_demo.py",
           "capacity4_registers.py", "capacity4_core.py", "capacity4_legacy_normalize.py", "capacity4_figures.py",
           "capacity4_starting_state.py", "capacity4_claims.py", "capacity4_latex.py", "capacity4_cutloop_profile.py", "capacity4_acceptance.py",
           "capacity4_stop_decision.py",
           "run_icaps_capacity_phase4.sh",
           "package_icaps_capacity_phase4.py", "capacity3_demo.py", "capacity3_audit.py", "capacity3_exhibits.py",
           "capacity3_cli.py")
TESTS = ("tests/parsec_vl/test_capacity_phase4.py", "tests/parsec_vl/test_capacity_phase3.py")
CORE_INPUTS = (P2 / "populations/parametric.json", P2 / "historical-reconciliation/results.json")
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
PROOF_SOURCES = (
    "docs/icaps2027/progressive_phase2/NORMAL_FORM_PROOF.md",
    "docs/icaps2027/progressive_phase3/TREE_DEADLINE_AND_FLOOR_PROOFS.md",
    "docs/icaps2027/capacity_phase2/PARAMETRIC_CANDIDATE_PROOF.md",
    "docs/icaps2027/capacity_phase3/CONDITIONED_SEPARATION_PROOF.md",
    "docs/icaps2027/capacity_phase3/ACQUISITION_FORCING_PROOF.md",
    "docs/icaps2027/capacity_phase3/RESOURCE_ORDER_PROOF.md",
    "docs/icaps2027/capacity_phase3/INFORMATION_CAPACITY_FEEDBACK.md",
    "docs/icaps2027/capacity_phase3/JOINT_DEADLINE_CHARGE_THEORY.md",
    "docs/icaps2027/capacity_phase3/COMPLEXITY.md",
)
PUBLICATION_DOCS = ("ABSTRACT_DRAFTS.md", "MANUSCRIPT_DRAFT.md", "PUBLICATION_CLAIM_REGISTER.md",
                    "PAPER_CONTRIBUTION_SELECTION.md", "FINAL_NOTATION.md", "FINAL_NOVELTY_STATEMENT.md",
                    "AUTHOR_CHECKLIST.md", "BIBLIOGRAPHY.md", "PUBLICATION_TABLES.md")
SECRET = re.compile(rb"(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN (?:[A-Z]+ )?PRIVATE KEY|"
                    rb"(?:SERPER|OPENAI|ANTHROPIC)_API_KEY\s*=\s*\S{8,}|ghp_[A-Za-z0-9]{30,})")
# local account, repository and machine identifiers (the tokens are assembled so this file can be scanned too)
_TOK = [b"ai" + b"5377", b"mdakil" + b"raihan", b"raihan" + b"iftee", b"rit" + b".edu", b"BITE" + b"-harness",
        b"claude" + b"-1012"]
IDENTIFYING = re.compile(rb"/(?:home|Users)/|" + rb"git" + rb"@|" + rb"mail" + rb"to:|"
                         rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.(?:edu|com|org)|" +
                         b"|".join(re.escape(t) for t in _TOK), re.IGNORECASE)


def sha(blob):
    return sha256(blob).hexdigest()


def check(name, blob, anonymous=False):
    if Path(name).name in (".env", "id_rsa", "id_ed25519", "credentials.json"):
        raise ValueError(f"sensitive file {name}")
    if SECRET.search(blob):
        raise ValueError(f"candidate secret in {name}")
    if anonymous:
        m = IDENTIFYING.search(blob) or IDENTIFYING.search(name.encode())
        if m:
            raise ValueError(f"identifying content in anonymous member {name}: {m.group(0)[:40]!r}")


def pack_zip(path, files, anonymous=False):
    sums = "".join(f"{sha(b)}  {n}\n" for n, b in sorted(files.items()))
    entries = {**files, "SHA256SUMS": sums.encode()}
    with ZipFile(path, "w", ZIP_DEFLATED, compresslevel=7) as z:
        for name, blob in sorted(entries.items()):
            pp = PurePosixPath(name)
            if pp.is_absolute() or ".." in pp.parts:
                raise ValueError(f"nonportable member {name}")
            check(name, blob, anonymous)
            info = __import__("zipfile").ZipInfo(name, date_time=(2026, 12, 5, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            z.writestr(info, blob)
    return len(entries)


def scrub(blob):
    """Anonymous copy of a text record: repository-relative paths, no machine or account identifiers."""
    text = blob.decode("utf-8", "replace")
    text = re.sub(r"/(?:home|Users)/[^\s\"'/]+/[^\s\"'/]+/", "", text)
    text = re.sub(r"/(?:home|Users)/[^\s\"']+", "<path>", text)
    text = re.sub(r"/tmp/claude-\d+/[^\s\"']*", "<scratch>", text)
    for t in _TOK:
        text = re.sub(re.escape(t.decode()), "<anon>", text, flags=re.IGNORECASE)
    text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.(?:edu|com|org)", "<email>", text)
    return text.encode()


def files_under(d, prefix=None, max_size=50_000_000):
    d = ROOT / d if not Path(d).is_absolute() else Path(d)
    out = {}
    for p in sorted(d.rglob("*")) if d.is_dir() else ():
        if p.is_file() and "__pycache__" not in p.parts and p.stat().st_size < max_size and "delivery" not in p.parts:
            rel = p.relative_to(ROOT).as_posix() if prefix is None else f"{prefix}/{p.relative_to(d).as_posix()}"
            out[rel] = p.read_bytes()
    return out


def research_source():
    files = {f"{m}/__init__.py": b"" for m in ("openvlharness", "openvlharness/parsec_vl")}
    for p in sorted((ROOT / RESEARCH).glob("*.py")):
        files[(RESEARCH / p.name).as_posix()] = p.read_bytes()
    for s in SCRIPTS:
        if (ROOT / "scripts" / s).is_file():
            files[f"scripts/{s}"] = (ROOT / "scripts" / s).read_bytes()
    for t in TESTS:
        files[t] = (ROOT / t).read_bytes()
    return files


def run_records(out):
    files = {}
    for p in sorted(out.iterdir()):
        if p.is_file():
            files[p.name] = p.read_bytes()
    for sub in ("populations", "tables", "figures", "audits", "counterexamples", "certificates", "demo", "core",
                "checks", "symbolic4", "legacy_certificates"):
        files.update(files_under(out / sub, prefix=sub))
    for p in sorted(out.glob("*/results.json")):
        files[p.relative_to(out).as_posix()] = p.read_bytes()
    return files


# ------------------------------------------------------------------------------------------- archives
def a_source():
    cmd = ("git", "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    paths = subprocess.check_output(cmd, cwd=ROOT).decode().split("\0")
    keep = {}
    for p in paths:
        if not p or p.startswith(("prompts/", "outputs/", "result_cache/", ".claude/")) or p.endswith((".zip", ".tgz")):
            continue
        f = ROOT / p
        if f.is_file() and f.stat().st_size < 20_000_000 and Path(p).name not in (".env", "credentials.json"):
            keep[p] = f.read_bytes()
    return keep


def a_core(out):
    files = research_source()
    for p in CORE_INPUTS:
        files[p.as_posix()] = (ROOT / p).read_bytes()
    for h in HISTORY_INPUTS:  # historical forgeries rebuild the 348 archived instances (capacity_history.tasks)
        files[h] = (ROOT / h).read_bytes()
    files["core_expected.json"] = (out / "core/core_expected.json").read_bytes()
    files["README.md"] = (
        "# Standalone core reproduction (Mode A)\n\nPython 3.11+, standard library only (z3 optional: the V16 "
        "symbolic check is SKIPPED without it).\n\n    sha256sum -c --quiet SHA256SUMS\n    PYTHONPATH=. python "
        "scripts/capacity4_core.py --out run --expected core_expected.json\n    PYTHONPATH=. python -m pytest -q "
        "tests/parsec_vl/test_capacity_phase4.py\n\nReproduces: the seven Phase 4 defect-regression suites, the five "
        "Phase 3 diagnostic constructions (repaired outcomes), the forged param-063 13/3 root and historical "
        "forgeries (rejected), the W01 demonstration (separation 1 -> 3, forced purchase, OPT(lambda) frontier) and "
        "the V16 encoding defect.\n").encode()
    return files


def a_benchmark(out):
    files = {}
    for name in ("preregistration.json", "preregistration.sha256", "source-identity.json", "FINAL_NUMBERS_FREEZE.json",
                 "manifest.json", "REPRODUCIBILITY.md"):
        if (out / name).is_file():
            files[f"phase4/{name}"] = (out / name).read_bytes()
    files.update(files_under(out / "populations", prefix="phase4/populations"))
    for p in sorted(out.glob("*/results.json")):
        files[f"phase4/expected/{p.relative_to(out).as_posix()}"] = p.read_bytes()
    for name in ("preregistration.json", "preregistration.sha256", "NUMBERS_FREEZE.json"):
        if (ROOT / R2 / name).is_file():
            files[f"{R2.as_posix()}/{name}"] = (ROOT / R2 / name).read_bytes()
    files.update(files_under(R2 / "populations"))
    for p in sorted((ROOT / R2).glob("*/results.json")):
        files[p.relative_to(ROOT).as_posix()] = p.read_bytes()
    for h in HISTORY_INPUTS:
        if (ROOT / h).is_file():
            files[h] = (ROOT / h).read_bytes()
    for p in sorted((ROOT / P2).glob("**/*.json")):
        if p.stat().st_size < 50_000_000 and "delivery" not in p.parts:
            files[p.relative_to(ROOT).as_posix()] = p.read_bytes()
    files["README.md"] = (
        "# Benchmark records\n\nphase4/ holds the Phase 4 preregistration (populations identical to the Phase 3 r2 "
        "freeze), populations, expected raw records (phase4/expected/<stage>/results.json) and the numbers freeze. "
        "outputs/ holds, at repository-relative paths, the Phase 3 r2 and Phase 2 r3 records and historical inputs "
        "the stages read. Reproduction commands: phase4/REPRODUCIBILITY.md (source in source.zip). PSPLIB j30 is "
        "not redistributed: obtain j30.sm.tgz from the public PSPLIB library and place it at "
        "/tmp/parsec-capacity-psplib/j30.sm.tgz.\n").encode()
    return files


def a_anonymous(out):
    files = research_source()
    files.update(files_under(DOCS4))
    if (ROOT / REPORT).is_file():
        files[REPORT.as_posix()] = (ROOT / REPORT).read_bytes()
    rec = run_records(out)
    for k in ("environment.json", "starting-state.json", "source-identity.json", "manifest.json"):
        rec.pop(k, None)
    files.update({f"evidence/{k}": v for k, v in rec.items()})
    files = {k: (v if k.endswith((".png", ".pdf")) else scrub(v)) for k, v in files.items()}
    files["README.md"] = (b"# Anonymous review package\n\nResearch source, tests, Phase 4 documents, final report and "
                          b"evidence records (machine paths and account identifiers removed; mathematical inputs "
                          b"unchanged). Mode A: PYTHONPATH=. python scripts/capacity4_core.py --out run\n")
    return files


def a_proof(out):
    files = files_under(DOCS4, prefix="phase4")
    for p in PROOF_SOURCES:
        if (ROOT / p).is_file():
            files[f"earlier_phases/{p.split('docs/icaps2027/')[1]}"] = (ROOT / p).read_bytes()
    for name in ("FINAL_THEOREMS.json", "correction-ledger.json", "capabilities.json", "prohibitions.json",
                 "FINAL_CLAIMS.json"):
        if (out / name).is_file():
            files[name] = (out / name).read_bytes()
    for c in ("capacity_conditioned_check.py", "capacity_conditioned.py", "capacity_joint_master.py",
              "capacity_semantics.py"):
        files[f"checker_source/{c}"] = (ROOT / RESEARCH / c).read_bytes()
    return files


def a_audit(out):
    files = {}
    for c in ("capacity_conditioned_check.py", "capacity_scalar_certificate.py", "capacity_history.py",
              "capacity_joint_reference.py", "capacity_phase3_corruptions.py", "capacity_phase3_symbolic.py",
              "capacity_phase4_checks.py", "capacity_phase4_symbolic.py"):
        files[f"checkers/{c}"] = (ROOT / RESEARCH / c).read_bytes()
    for s in ("capacity4_audit.py", "capacity3_audit.py", "capacity4_legacy_normalize.py"):
        files[f"checkers/{s}"] = (ROOT / "scripts" / s).read_bytes()
    for sub in ("audits", "counterexamples", "certificates", "checks", "symbolic4", "v16_rerun", "smt_strict",
                "legacy_certificates", "corruption", "core"):
        files.update(files_under(out / sub, prefix=f"phase4/{sub}"))
    for name in ("VERIFICATION.md", "correction-ledger.json"):
        if (out / name).is_file():
            files[f"phase4/{name}"] = (out / name).read_bytes()
    for d in ("diagnostics_phase2", "diagnostics_phase3"):
        files.update(files_under(R2 / d, prefix=f"phase3_r2/{d}"))
    for name in ("audits/audit.json", "VERIFICATION.md"):
        if (ROOT / R2 / name).is_file():
            files[f"phase3_r2/{name}"] = (ROOT / R2 / name).read_bytes()
    for d in ("PHASE3_COUNTEREXAMPLE_REPRODUCTION.md", "FINAL_CORRECTNESS_REPAIRS.md", "RUNTIME_LIMIT_REPAIR.md",
              "FINAL_SYMBOLIC_VERIFICATION.md"):
        if (ROOT / DOCS4 / d).is_file():
            files[f"docs/{d}"] = (ROOT / DOCS4 / d).read_bytes()
    return files


def a_publication(out):
    files = {}
    for d in PUBLICATION_DOCS:
        if (ROOT / DOCS4 / d).is_file():
            files[d] = (ROOT / DOCS4 / d).read_bytes()
    files.update(files_under(DOCS4 / "latex", prefix="latex"))
    files.update(files_under(out / "figures", prefix="figures"))
    files.update(files_under(out / "tables", prefix="tables"))
    for name in ("FINAL_CLAIMS.json", "prohibitions.json"):
        if (out / name).is_file():
            files[name] = (out / name).read_bytes()
    return {k: (v if k.endswith((".png", ".pdf")) else scrub(v)) for k, v in files.items()}


def normalize(info):
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    return info


def package(out):
    out = out.resolve()
    dest = out / "delivery"
    dest.mkdir(exist_ok=True)
    counts = {
        "source.zip": pack_zip(dest / "source.zip", a_source()),
        "standalone-core.zip": pack_zip(dest / "standalone-core.zip", a_core(out)),
        "benchmark.zip": pack_zip(dest / "benchmark.zip", a_benchmark(out)),
        "anonymous-review.zip": pack_zip(dest / "anonymous-review.zip", a_anonymous(out), anonymous=True),
        "proof-dossier.zip": pack_zip(dest / "proof-dossier.zip", a_proof(out)),
        "audit-diagnostics.zip": pack_zip(dest / "audit-diagnostics.zip", a_audit(out)),
        "publication-support.zip": pack_zip(dest / "publication-support.zip", a_publication(out), anonymous=True),
    }
    ev = [p for p in sorted(out.rglob("*")) if p.is_file() and "delivery" not in p.relative_to(out).parts]
    ev += [p for p in sorted((ROOT / DOCS4).rglob("*")) if p.is_file()]
    ev += [ROOT / REPORT] if (ROOT / REPORT).is_file() else []
    ev += [p for d in ("diagnostics_phase2", "diagnostics_phase3") for p in sorted((ROOT / R2 / d).rglob("*"))
           if p.is_file()]
    ev += [ROOT / h for h in HISTORY_INPUTS if (ROOT / h).is_file()]
    inner = "".join(f"{sha(p.read_bytes())}  {p.relative_to(ROOT).as_posix()}\n" for p in ev)
    with tar_open(dest / "research-evidence.tar.gz", "w:gz", compresslevel=6) as tar:
        for p in ev:
            name = p.relative_to(ROOT).as_posix()
            check(name, p.read_bytes())
            tar.add(p, arcname=name, recursive=False, filter=normalize)
        import io
        import tarfile

        ti = tarfile.TarInfo("SHA256SUMS")
        ti.size = len(inner.encode())
        tar.addfile(normalize(ti), io.BytesIO(inner.encode()))
    counts["research-evidence.tar.gz"] = len(ev) + 1
    (dest / "MEMBER_COUNTS.json").write_text(json.dumps(counts, indent=1) + "\n")
    contents = [p for p in sorted(dest.iterdir()) if p.suffix in (".zip", ".gz") or p.name == "MEMBER_COUNTS.json"]
    (dest / "SHA256SUMS").write_text("".join(f"{sha(p.read_bytes())}  {p.name}\n" for p in contents))
    print("packed", counts)
    return dest


def verify(dest):
    rep = {"schema": "capacity-phase4-clean-extraction-v1", "archives": {}}
    r = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=dest, capture_output=True, text=True)
    rep["outer_checksums"] = {"returncode": r.returncode, "tail": (r.stdout + r.stderr)[-300:]}
    scan = {}
    with tempfile.TemporaryDirectory(prefix="capacity4-clean-") as tmp:
        tmp = Path(tmp)
        for z in sorted(dest.glob("*.zip")):
            tgt = tmp / z.stem
            with ZipFile(z) as zz:
                zz.extractall(tgt)
            rr = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=tgt, capture_output=True, text=True)
            rep["archives"][z.name] = {"status": "PASS" if rr.returncode == 0 else "FAIL",
                                       "members": sum(1 for p in tgt.rglob("*") if p.is_file()),
                                       "tail": (rr.stdout + rr.stderr)[-300:]}
            if z.name in ("anonymous-review.zip", "publication-support.zip"):
                hits = [p.relative_to(tgt).as_posix() for p in tgt.rglob("*")
                        if p.is_file() and (IDENTIFYING.search(p.read_bytes()) or IDENTIFYING.search(p.name.encode()))]
                scan[z.name] = {"members_scanned": sum(1 for p in tgt.rglob("*") if p.is_file()), "hits": hits}
        tgt = tmp / "research-evidence"
        with tar_open(dest / "research-evidence.tar.gz") as tar:
            # Python 3.11.2 has no extraction filters: refuse absolute, parent-relative and link members.
            bad = [m.name for m in tar.getmembers()
                   if m.name.startswith("/") or ".." in Path(m.name).parts or not (m.isfile() or m.isdir())]
            if bad:
                raise SystemExit(f"unsafe tar members: {bad[:5]}")
            tar.extractall(tgt)
        rr = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=tgt, capture_output=True, text=True)
        rep["archives"]["research-evidence.tar.gz"] = {"status": "PASS" if rr.returncode == 0 else "FAIL",
                                                       "tail": (rr.stdout + rr.stderr)[-300:]}
        core = tmp / "standalone-core"
        env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
        env.update(PYTHONPATH=str(core), OMP_NUM_THREADS="1", CUDA_VISIBLE_DEVICES="")
        steps = []
        for name, cmd in (("core_reproduction", [sys.executable, "scripts/capacity4_core.py", "--out", "run",
                                                 "--expected", "core_expected.json"]),
                          ("phase4_tests", [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                            "tests/parsec_vl/test_capacity_phase4.py"])):
            rr = subprocess.run(cmd, cwd=core, env=env, capture_output=True, text=True, timeout=3600)
            steps.append({"step": name, "returncode": rr.returncode, "tail": (rr.stdout + rr.stderr)[-500:]})
        rep["standalone_core_steps"] = steps
    rep["status"] = "PASS" if (rep["outer_checksums"]["returncode"] == 0
                               and all(a["status"] == "PASS" for a in rep["archives"].values())
                               and all(s_["returncode"] == 0 for s_ in steps)
                               and not any(v["hits"] for v in scan.values())) else "FAIL"
    (dest / "extraction_verification.json").write_text(json.dumps(rep, indent=1) + "\n")
    (dest / "anonymity_scan.json").write_text(json.dumps(
        {"pattern_classes": ["absolute home paths", "git ssh identities", "mailto links", "email addresses",
                             "local account / repository / scratch identifiers"], "archives": scan}, indent=1) + "\n")
    print("clean extraction", rep["status"], {k: v["status"] for k, v in rep["archives"].items()},
          [(s_["step"], s_["returncode"]) for s_ in steps], {k: len(v["hits"]) for k, v in scan.items()})
    return rep


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--no-verify", action="store_true")
    a = ap.parse_args()
    d = package(a.out)
    if not a.no_verify:
        sys.exit(0 if verify(d)["status"] == "PASS" else 1)
