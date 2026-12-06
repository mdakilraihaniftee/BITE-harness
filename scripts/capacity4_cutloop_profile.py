"""Explain the long scaling cut loop (Phase 3: 1,175.9 s on scale3-blocks-64-128-4-2).

Replicates the frozen scaling_job's cut loop call exactly (max_iter=5, seconds=60, node_limit=200000,
level-E engine_cuts oracle) and times every master solve and every oracle call separately by wrapping
them in this script (the research modules are not modified).

    python scripts/capacity4_cutloop_profile.py --out RUN [--id scale3-blocks-64-128-4-2]

Writes RUN/audits/cutloop_profile.json.
"""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--id", default="scale3-blocks-64-128-4-2")
    a = ap.parse_args(argv)
    from openvlharness.parsec_vl.research import capacity_joint_master as jm
    from openvlharness.parsec_vl.research.capacity_bounds import lower_bounds, read_problem
    from openvlharness.parsec_vl.research.capacity_expected import floors_of
    from openvlharness.parsec_vl.research.capacity_windows import prepare

    row = next(r for r in json.loads((a.out / "populations/scaling.json").read_text()) if r["id"] == a.id)
    problem = read_problem(row["problem"])
    prep = prepare(problem)
    ph = lower_bounds(problem, mode="expected", cp_seconds=0)
    floors = floors_of(prep, ph.get("floors"))
    imps = jm.normalized_implications(problem)
    events = []
    real_solve = jm.solve

    def timed_solve(*args, **kw):
        t = perf_counter()
        r = real_solve(*args, **kw)
        events.append({"call": "master_solve", "seconds": perf_counter() - t, "status": r["status"],
                       "value": str(r.get("value"))})
        return r

    def oracle(pr, so):
        t = perf_counter()
        r = jm.engine_cuts(pr, so, level="E", floors=floors)
        events.append({"call": "oracle_engine_cuts_E", "seconds": perf_counter() - t,
                       "new_conflicts": len(r[0]), "new_implications": len(r[1])})
        print(events[-1], flush=True)
        return r

    jm.solve = timed_solve
    t0 = perf_counter()
    try:
        r = jm.cut_loop(problem, floors, [], imps, oracle=oracle, max_iter=5, seconds=60, node_limit=200000)
    finally:
        jm.solve = real_solve
    total = perf_counter() - t0
    res = {"id": a.id, "worlds": row["worlds"], "identities": row["identities"], "total_seconds": total,
           "status": r["status"], "iterations": r["iterations"], "events": events,
           "master_seconds": sum(e["seconds"] for e in events if e["call"] == "master_solve"),
           "oracle_seconds": sum(e["seconds"] for e in events if e["call"].startswith("oracle")),
           "explanation": ("cut_loop checks its `seconds` limit only after a master solve and before the next "
                           "oracle call; the oracle (engine_cuts, level E) is an external call that is not "
                           "interruptible, so one oracle call can exceed the 60 s loop limit arbitrarily.")}
    (a.out / "audits").mkdir(exist_ok=True)
    (a.out / "audits/cutloop_profile.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "events"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
