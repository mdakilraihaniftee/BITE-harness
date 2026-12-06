"""Phase 4 campaign driver (final controlled reproduction).

Usage:
  python scripts/capacity4_run.py freeze --out RUN
  python scripts/capacity4_run.py stage NAME --out RUN [--workers N] [--limit K]
  python scripts/capacity4_run.py all --out RUN [--workers N] [--only a,b,c]
  python scripts/capacity4_run.py list

Stages: see openvlharness.parsec_vl.research.capacity_phase4_study.STAGES.
Every stage is resumable (identity-bound checkpoints) and refuses to run in a
directory frozen with a different source identity.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openvlharness.parsec_vl.research import capacity_phase4_study as S4  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("freeze", "stage", "all", "list"))
    ap.add_argument("name", nargs="?")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--only", default=None)
    a = ap.parse_args(argv)
    if a.command == "list":
        print("\n".join(S4.STAGES))
        return 0
    if a.out is None:
        ap.error("--out is required")
    if a.command == "freeze":
        S4.freeze(a.out)
        print("frozen", a.out)
    elif a.command == "stage":
        if a.name not in S4.STAGES:
            ap.error(f"unknown stage {a.name}")
        r = S4.run(a.name, a.out, workers=a.workers, limit=a.limit)
        print(a.name, r["status"], "rows", len(r["rows"]), "errors", r["errors"], "process_limited",
              r.get("process_limited"))
    else:
        only = set(a.only.split(",")) if a.only else None
        S4.run_all(a.out, workers=a.workers, only=only)
    return 0


if __name__ == "__main__":
    sys.exit(main())
