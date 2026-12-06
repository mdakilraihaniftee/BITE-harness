"""Record the Phase 4 starting state before any source change.

Writes RUN/starting-state.json: git branch/commit/status, merge state, the
hashes of every capacity research module (including the 20 frozen Phase 3
modules), retained run identities, diagnostic archive checksums, dependency
versions and available resources.  Read-only with respect to everything else.

Usage: python scripts/capacity4_starting_state.py --out RUN
"""

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "openvlharness/parsec_vl/research"
RUNS = ROOT / "outputs/parsec_vl/icaps2027-capacity"
RETAINED = ("additional-phase1-20261205-r4", "additional-phase2-20261205-r3", "additional-phase3-20261205-r1",
            "additional-phase3-20261205-r2")


def sh(*cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip()


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    sys.path.insert(0, str(ROOT))
    from openvlharness.parsec_vl.research.capacity_phase3_study import PHASE3_SOURCES

    r2 = RUNS / "additional-phase3-20261205-r2"
    pre = json.loads((r2 / "preregistration.json").read_text())
    frozen = pre["source_identity"]
    current = {n: sha(RESEARCH / n) for n in PHASE3_SOURCES}
    status = sh("git", "status", "--short").splitlines()
    state = {
        "schema": "capacity-phase4-starting-state-v1",
        "git": {"branch": sh("git", "rev-parse", "--abbrev-ref", "HEAD"), "commit": sh("git", "rev-parse", "HEAD"),
                "staged": [x for x in status if x[:1] not in (" ", "?")],
                "unstaged_tracked": [x for x in status if x[:2].startswith(" ")],
                "untracked_count": sum(1 for x in status if x.startswith("??")),
                "merge_in_progress": (ROOT / ".git/MERGE_HEAD").exists(),
                "rebase_in_progress": (ROOT / ".git/rebase-merge").exists() or (ROOT / ".git/rebase-apply").exists()},
        "phase3_frozen_identity_matches": current == frozen,
        "phase3_frozen_identity": frozen,
        "capacity_module_hashes": {p.name: sha(p) for p in sorted(RESEARCH.glob("capacity*.py"))},
        "retained_runs": {},
        "diagnostics": {},
        "dependencies": {"python": platform.python_version()},
        "resources": {"cpus": os.cpu_count(), "platform": platform.platform()},
    }
    for name in RETAINED:
        d = RUNS / name
        p = d / "preregistration.sha256"
        state["retained_runs"][name] = {"exists": d.is_dir(),
                                        "preregistration_sha256": p.read_text().strip() if p.exists() else None}
    for sub in ("diagnostics_phase2", "diagnostics_phase3"):
        d = r2 / sub
        if d.is_dir():
            ok = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=d, capture_output=True).returncode == 0
            state["diagnostics"][sub] = {"path": str(d.relative_to(ROOT)), "inner_checksums_ok": ok,
                                         "SHA256SUMS": sha(d / "SHA256SUMS")}
    delivery = r2 / "delivery" / "SHA256SUMS"
    state["phase3_delivery_SHA256SUMS"] = sha(delivery) if delivery.exists() else None
    for mod in ("ortools", "z3", "matplotlib", "numpy"):
        try:
            m = __import__(mod)
            state["dependencies"][mod] = getattr(m, "__version__", None) or getattr(m, "get_version_string", lambda: "?")()
        except Exception as e:  # noqa: BLE001
            state["dependencies"][mod] = f"unavailable: {type(e).__name__}"
    try:
        state["resources"]["memory_gb"] = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30)
    except (ValueError, OSError):
        pass
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "starting-state.json").write_text(json.dumps(state, indent=1) + "\n")
    print("starting state written; frozen Phase 3 identity matches:", state["phase3_frozen_identity_matches"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
