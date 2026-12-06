"""Run the pending tasks of one Phase 3 stage under an external per-task wall budget.

Why this exists (correction record C-11, protocol deviation PD-1): the exact
reference used by the scenario-group bound X10 (``capacity_joint_reference.search``)
checks its time budget only between search nodes, while one node enumerates every
subset of the eligible operations.  On the larger historical models one call
therefore ran for more than 30 minutes although ``group_reference_seconds`` is 10.
The stage runner has no per-task timeout, so the frozen run would stall until its
global wall limit and lose every later stage.

Repairing the reference would change the frozen source identity of the run.  This
driver leaves every frozen source untouched.  It reproduces the stage identity of
``capacity_phase3_study.run`` exactly, writes checkpoints in the runner's format,
and executes each pending task in its own process:

* a task that finishes within the budget gets the identical row the runner writes
  (same function, same input, same code);
* a task that exceeds the budget is terminated and recorded with
  ``status = LIMIT_EXTERNAL_TASK_BUDGET`` and no bound values; it counts as
  *not evaluated*, never as "no gain".

Afterwards the ordinary ``phase3 full --out RUN`` resumes and assembles the stage
from the checkpoints.

Usage:
    python scripts/capacity3_task_budget.py --out RUN --stage historical --budget 1800 --workers 8
"""

import argparse
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from openvlharness.parsec_vl.research import capacity_phase3_study as S  # noqa: E402
from openvlharness.parsec_vl.research.capacity_runner import _guard  # noqa: E402
from openvlharness.parsec_vl.research.progressive_study import fingerprint, read, write  # noqa: E402

REASON = ("C-11: non-cooperative time limit in capacity_joint_reference.search (subset enumeration inside one "
          "node); task terminated by the external per-task wall budget of PD-1")


def _child(fn, key, task, queue):
    queue.put(_guard(fn, key, task))


def identity_of(name, out, pops, limit=None):
    return {"stage": name, "protocol": S.PROTOCOL, "method": S.METHOD, "sources": S.source_identity(),
            "populations": S.digest(S.jsonable(S.freeze_ids(pops))), "limit": limit}


def limit_row(name, key, task, budget):
    row = {"key": key, "status": "LIMIT_EXTERNAL_TASK_BUDGET", "budget_seconds": budget, "reason": REASON}
    if name == "historical":
        record = task[0]
        row.update({"id": record["id"], "population": record.get("population"),
                    "known": record.get("known_optimal_value"),
                    "lower": record.get("verified_lower_after_reconciliation") or record.get("verified_lower_bound"),
                    "upper": record.get("verified_policy_upper_bound"),
                    "improves_lower": False, "violation": False, "closes_interval": False})
    else:
        row["id"] = key
    return row


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--stage", required=True, choices=S.STAGES)
    ap.add_argument("--budget", type=float, default=1800.0)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args(argv)
    out = a.out
    pops = S.freeze(out)
    tasks, fn, keys = S.stage_tasks(a.stage, out, pops)
    keys = keys or [f"{i:05}" for i in range(len(tasks))]
    run_id = fingerprint(identity_of(a.stage, out, pops))
    path = out / a.stage
    if (path / "results.json").exists():
        print("stage already complete; nothing to do")
        return 0
    pending = []
    for key, task in zip(keys, tasks):
        seg = path / "checkpoints" / f"{key}.json"
        if seg.exists():
            if read(seg)["identity"] != run_id:
                raise ValueError("Checkpoint identity mismatch")
        else:
            pending.append((key, task))
    print(f"{a.stage}: {len(pending)} pending of {len(keys)}; budget {a.budget:g} s; workers {a.workers}", flush=True)
    ctx = mp.get_context("fork")
    job = S.Job(fn)
    running, log = {}, []
    queue_of = {}
    while pending or running:
        while pending and len(running) < a.workers:
            key, task = pending.pop(0)
            q = ctx.Queue()
            p = ctx.Process(target=_child, args=(job, key, task, q), daemon=True)
            p.start()
            running[key] = (p, task, time.monotonic())
            queue_of[key] = q
        time.sleep(0.2)
        for key in list(running):
            p, task, t0 = running[key]
            q = queue_of[key]
            got = None
            if not q.empty():
                got = q.get()
            elif not p.is_alive():
                try:
                    got = q.get(timeout=2)
                except Exception:  # noqa: BLE001
                    got = (key, None, f"worker exited with code {p.exitcode} without a result", time.monotonic() - t0)
            elif time.monotonic() - t0 > a.budget:
                p.terminate()
                p.join(5)
                if p.is_alive():
                    p.kill()
                rows, sec = [limit_row(a.stage, key, task, a.budget)], time.monotonic() - t0
                write(path / "checkpoints" / f"{key}.json",
                      {"identity": run_id, "key": key, "rows": rows, "seconds": sec,
                       "external_budget": {"budget_seconds": a.budget, "terminated": True}})
                log.append({"key": key, "status": "LIMIT_EXTERNAL_TASK_BUDGET", "seconds": sec})
                print(f"LIMIT {key} after {sec:.0f} s", flush=True)
                del running[key]
                continue
            if got is not None:
                k, rows, error, sec = got
                p.join(5)
                write(path / "checkpoints" / f"{key}.json",
                      {"identity": run_id, "key": key,
                       "rows": rows if error is None else [{"key": key, "status": "ERROR", "traceback": error}],
                       "seconds": sec})
                log.append({"key": key, "status": "ERROR" if error else "DONE", "seconds": sec})
                print(f"{'ERROR' if error else 'DONE '} {key} {sec:.1f} s", flush=True)
                del running[key]
    (out / "logs").mkdir(exist_ok=True)
    rec = out / "logs" / f"task_budget_{a.stage}.json"
    prev = json.loads(rec.read_text()) if rec.exists() else []
    rec.write_text(json.dumps(prev + [{"stage": a.stage, "budget_seconds": a.budget, "workers": a.workers,
                                       "tasks": log}], indent=1) + "\n")
    print("done", len(log), "tasks;", sum(1 for x in log if x["status"].startswith("LIMIT")), "limited")
    return 0


if __name__ == "__main__":
    sys.exit(main())
