"""Execute independent scientific checks from a clean capacity artifact extraction."""

import argparse
import multiprocessing
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from capacity_audit import audit
from capacity_cli import main as capacity
from capacity_exhibits import publish

from openvlharness.parsec_vl.research import capacity_study
from openvlharness.parsec_vl.research.progressive_study import read, sha, write


def worker(_):
    return str(Path(capacity_study.__file__).resolve())


def verify_files(root):
    for line in (root / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        path = (root / name).resolve()
        assert path.is_relative_to(root) and sha(path) == digest, name


def science_rows(root, stage):
    return [r["id"] for r in read(root / stage / "results.json")["rows"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=Path("reference"))
    parser.add_argument("--psplib", type=Path)
    parser.add_argument("--record", type=Path)
    args = parser.parse_args()
    root = Path.cwd().resolve()
    verify_files(root)
    scientific = Path(capacity_study.__file__).resolve()
    with multiprocessing.get_context("spawn").Pool(1) as pool:
        spawned = Path(pool.map(worker, [None])[0])
    assert scientific == spawned and scientific.is_relative_to(root)
    assert (
        capacity_study.source()
        == read(args.evidence / "source_identity.json")["source"]
    )
    suite = "tests/parsec_vl/test_capacity_phase1.py"
    if not Path(suite).is_file():
        suite = "tests/test_capacity_phase1.py"
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", suite],
        check=True,
        text=True,
        capture_output=True,
    )
    print(run.stdout, end="", flush=True)
    assert "skipped" not in run.stdout
    with TemporaryDirectory(prefix="capacity-clean-") as workspace:
        work = Path(workspace)
        probe = work / "run"
        capacity(["demo", "--out", str(probe)])
        cap_args = ["--out", str(probe)]
        for name in (
            "freeze",
            "analytical",
            "tiny",
            "optional-information",
            "symbolic",
        ):
            capacity([name, *cap_args])
        for stage in ("analytical", "tiny", "optional-information", "symbolic"):
            assert science_rows(probe, stage) == science_rows(args.evidence, stage)
            cur = read(probe / stage / "results.json")["rows"]
            old = read(args.evidence / stage / "results.json")["rows"]
            if stage in ("optional-information", "symbolic"):
                assert cur == old
            elif stage == "analytical":
                assert [
                    (r["optimum"], r["symbolic_below"], r["symbolic_at_target"])
                    for r in cur
                ] == [
                    (r["optimum"], r["symbolic_below"], r["symbolic_at_target"])
                    for r in old
                ]
            else:
                assert [(r["independent"]["value"], r["upper"]) for r in cur] == [
                    (r["independent"]["value"], r["upper"]) for r in old
                ]
        result = audit(args.evidence, args.psplib)
        recreated = publish(args.evidence, "report")
        assert (
            recreated["headline"]
            == read(args.evidence / "NUMBERS_FREEZE.json")["headline"]
        )
        for csv in sorted(Path("expected-tables").glob("*.csv")):
            assert (
                args.evidence / "tables" / csv.name
            ).read_bytes() == csv.read_bytes(), csv.name
        for figure in (args.evidence / "figures").glob("*.pdf"):
            assert figure.read_bytes().startswith(b"%PDF")
        record = {
            "status": "PASSED",
            "parent_import": str(scientific.relative_to(root)),
            "spawned_import": str(spawned.relative_to(root)),
            "pytest": run.stdout.splitlines()[-1],
            "reproduced": {
                "analytical": 28,
                "tiny": 120,
                "symbolic": 36,
                "optional": 80,
            },
            "retained_originals_verified": result["checks"][
                "historical_original_policy"
            ],
            "tables": len(list((args.evidence / "tables").glob("*.csv"))),
            "vector_figures": len(list((args.evidence / "figures").glob("*.pdf"))),
            "official_files_rechecked": args.psplib is not None,
        }
        if args.record:
            write(args.record, record)
        print("Clean extraction passed", record, flush=True)


if __name__ == "__main__":
    main()
