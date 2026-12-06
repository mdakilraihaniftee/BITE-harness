"""Verify the extracted research evidence with portable Python research modules."""

import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from multiprocessing import get_context
from pathlib import Path

from normalform_audit import audit
from normalform_exhibits import render

from openvlharness.parsec_vl.research import normalform_model
from openvlharness.parsec_vl.research.normalform_study import read, source_hashes

ROOT = Path(__file__).resolve().parents[1]


def check_import():
    path = Path(normalform_model.__file__).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Imported from outside extraction: {path}")
    return sha256(path.read_bytes()).hexdigest()


def run():
    retained = Path("reference")
    assert source_hashes() == read(retained / "source_identity.json")["files"]
    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn")) as pool:
        assert pool.submit(check_import).result() == check_import()
    print("Source and spawned-worker identity verified", flush=True)
    subprocess.run(
        (
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "tests/test_normalform.py",
            "tests/test_progressive.py",
        ),
        check=True,
    )
    audited = read(retained / "independent_audit.json")
    audit(retained)
    assert read(retained / "independent_audit.json") == audited
    render(retained)
    for file in sorted((retained / "tables").glob("*")):
        expected = Path("expected-exhibits") / file.relative_to(retained)
        assert file.read_bytes() == expected.read_bytes(), file.name
    assert len(list((retained / "figures").glob("*.pdf"))) == 16
    for title in (
        "smoke",
        "normalization",
        "bottleneck",
        "historical",
        "hardness",
        "frontier",
    ):
        subprocess.run(
            (sys.executable, "scripts/normalform_cli.py", title, "--out", "reproduced"),
            check=True,
        )
    for stage, key in (
        ("historical", ("id", "normalized_lower", "status")),
        ("hardness", ("id", "clique_exists", "target")),
        ("frontier", ("id", "alpha", "arm", "objective", "breakpoints")),
    ):

        def scientific_rows(folder, stage=stage, key=key):
            return [
                tuple(r.get(k) for k in key)
                for r in read(folder / stage / "results.json")["rows"]
            ]

        assert scientific_rows(retained) == scientific_rows(Path("reproduced")), stage
    print(
        "Isolated deterministic scientific values, archived audit and regenerated tables verified",
        flush=True,
    )


if __name__ == "__main__":
    run()
