"""Reverify a clean extraction of the final tree artifact."""

import multiprocessing as mp
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from tree_audit import verify_frozen
from tree_exhibits import render

from openvlharness.parsec_vl.research import information_tree
from openvlharness.parsec_vl.research.normalform_cases import survival
from openvlharness.parsec_vl.research.progressive_study import read, sha
from openvlharness.parsec_vl.research.tree_certificate import certify, verify
from openvlharness.parsec_vl.research.tree_study import PHASE2, source_identity

ROOT = Path(__file__).resolve().parents[1]


def import_id():
    src = Path(information_tree.__file__).resolve()
    if not src.is_relative_to(ROOT):
        raise ValueError("Reproduction imported outside extraction")
    return sha(src)


def run():
    out = Path("reference")
    prior = read(out / "independent_audit.json")
    assert read(out / "source_identity.json")["source"] == source_identity()
    with ProcessPoolExecutor(max_workers=1, mp_context=mp.get_context("spawn")) as pool:
        assert pool.submit(import_id).result() == import_id()
    print("Independent parent and worker source identity verified", flush=True)
    subprocess.run(
        (
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "tests/test_information_tree.py",
            "tests/test_normalform.py",
            "tests/test_progressive.py",
        ),
        check=True,
    )
    assert verify(survival(), certify(survival()))["objective"] == 11
    verify_frozen(out, PHASE2)
    assert read(out / "independent_audit.json") == prior
    render(out)
    for path in (out / "tables").glob("*"):
        assert (
            path.read_bytes()
            == (Path("expected-exhibits") / "tables" / path.name).read_bytes()
        ), path.name
    assert len(list((out / "figures").glob("*.pdf"))) == 16
    for stage in (
        "smoke",
        "legacy_regression",
        "frontiers",
        "historical_certification",
        "check-original",
    ):
        args = [sys.executable, "scripts/tree_cli.py", stage, "--out", "reproduced"]
        if stage == "check-original":
            args += ["--archived-id", "pub-heldout-000"]
        subprocess.run(args, check=True)
    for stage, fields in (
        ("legacy_regression", ("id", "floors", "queries")),
        ("frontiers", ("id", "alpha", "mode", "objective", "frontier")),
        ("historical_certification", ("id", "lower", "disposition")),
    ):

        def projection(path, stage=stage, fields=fields):
            return [
                tuple(r[k] for k in fields)
                for r in read(path / stage / "results.json")["rows"]
            ]

        assert projection(out) == projection(Path("reproduced"))
    print(
        "Clean extraction reproduced tree cases, 1,188 frontiers, 348 historical bounds, audit and exhibits",
        flush=True,
    )


if __name__ == "__main__":
    run()
