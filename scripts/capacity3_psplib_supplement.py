"""Supplementary recomputation for correction record C-12 (PSPLIB stage reporting defect).

``capacity_phase3_study.psplib_job`` compares the Phase 3 lower bound (a Fraction)
with the retained Phase 2 lower bound read from JSON.  A fractional Phase 2 value
is stored as a string, so the comparison raises ``TypeError`` *after* every bound
has been computed, and the runner records the whole task (both overlays) as one
ERROR row.  In r2 this happened for j3013_6 and j3029_8.

The frozen sources are not changed (that would break the run identity).  This
script re-runs the unchanged ``psplib_job`` for the failed tasks only, with the
Phase 2 prior values parsed as exact rationals (``_phase2_psplib`` is wrapped; no
other code path is touched).  The rows are written to
``<run>/audits/psplib_supplement.json``, never into the stage directory, so the
stage keeps its two ERROR rows.

Usage:
    python scripts/capacity3_psplib_supplement.py --out RUN
"""

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from openvlharness.parsec_vl.research import capacity_phase3_study as S  # noqa: E402

SIGNATURE = "TypeError: '>' not supported between instances of 'Fraction' and 'str'"


def typed(value):
    return Fraction(value) if isinstance(value, str) else value


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    stage = json.loads((a.out / "psplib" / "results.json").read_text())
    failed = [r for r in stage["rows"] if r.get("status") == "ERROR"]
    if not all(SIGNATURE in r.get("traceback", "") for r in failed):
        raise SystemExit("an ERROR row does not match the C-12 signature; not handled by this supplement")
    keys = {r["key"] for r in failed}
    original = S._phase2_psplib

    def phase2_typed():
        return {k: {f: typed(v) if f in ("phase2_lower", "upper") else v for f, v in row.items()}
                for k, row in original().items()}

    S._phase2_psplib = phase2_typed
    try:
        tasks, fn, names = S.stage_tasks("psplib", a.out, S.freeze(a.out))
        rows = []
        for name, task in zip(names, tasks):
            if name in keys:
                rows += [r | {"key": name, "supplement": "C-12"} for r in S.jsonable(fn(task))]
    finally:
        S._phase2_psplib = original
    result = {"schema": "capacity-phase3-psplib-supplement-v1", "correction": "C-12", "failed_keys": sorted(keys),
              "signature": SIGNATURE, "rows": rows,
              "note": "unchanged psplib_job; only the Phase 2 prior values are parsed as exact rationals"}
    (a.out / "audits").mkdir(exist_ok=True)
    (a.out / "audits" / "psplib_supplement.json").write_text(json.dumps(result, indent=1, default=str) + "\n")
    for r in rows:
        print(r["id"], r["overlay"], "root", r.get("root_W3"), "B", r.get("lower_B"), "E", r.get("lower_E"),
              "phase2", r.get("phase2_lower"), "improves_phase2", r.get("improves_phase2"),
              "violation", r.get("violation_vs_retained_upper") or r.get("violation_vs_deterministic"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
