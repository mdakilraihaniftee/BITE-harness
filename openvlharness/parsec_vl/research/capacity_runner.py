"""Resumable, identity-bound stage execution for Additional Phase 2.

Unlike the Phase 1 checkpoint helper, a failing task never aborts the stage and
is never silently dropped: it produces an ``ERROR`` row with its traceback, which
the audit counts.  Every checkpoint binds the stage identity (source, protocol,
manifest and method configuration); resuming with a different identity fails.
"""

import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path
from time import perf_counter

from .progressive_study import fingerprint, read, write

HERE = Path(__file__).resolve().parent
PHASE2_SOURCES = (
    "capacity_objective.py",
    "capacity_history.py",
    "capacity_runner.py",
    "capacity_energy.py",
    "capacity_windows.py",
    "capacity_parametric.py",
    "capacity_expected.py",
    "capacity_scalar_certificate.py",
    "capacity_flexible.py",
    "capacity_symbolic.py",
    "capacity_realization.py",
    "capacity_phase2_cases.py",
    "capacity_phase2_study.py",
    "capacity_bounds.py",
    "capacity_certificate.py",
    "causal_capacity.py",
    "capacity_reference.py",
    "capacity_cases.py",
    "capacity_psplib.py",
    "normalform_model.py",
    "normalform_bottleneck.py",
    "normalform_historical.py",
    "tree_deadline.py",
    "tree_thresholds.py",
    "information_tree.py",
    "progressive_model.py",
    "progressive_oracle.py",
    "matched_reference.py",
    "reference.py",
)


def source_identity():
    return {
        name: sha256((HERE / name).read_bytes()).hexdigest()
        for name in PHASE2_SOURCES
        if (HERE / name).exists()
    }


def _guard(fn, key, task):
    began = perf_counter()
    try:
        rows = fn(task)
        return key, rows, None, perf_counter() - began
    except Exception:  # noqa: BLE001 - every failure is recorded, never hidden
        return key, None, traceback.format_exc(), perf_counter() - began


def _child(fn, key, task, queue):
    queue.put(_guard(fn, key, task))


def _run_with_task_budget(path, pending, fn, run_id, workers, task_seconds, limit_row):
    """Phase 4 (C-11 defense in depth): each task in its own forked process,
    terminated after ``task_seconds`` of wall time and recorded as a limited row.
    Cooperative internal budgets remain the primary mechanism."""
    import multiprocessing as mp
    import time

    ctx = mp.get_context("fork")
    running, queues = {}, {}
    pending = list(pending)
    while pending or running:
        while pending and len(running) < workers:
            key, task = pending.pop(0)
            q = ctx.Queue()
            proc = ctx.Process(target=_child, args=(fn, key, task, q), daemon=True)
            proc.start()
            running[key] = (proc, task, time.monotonic())
            queues[key] = q
        time.sleep(0.05)
        for key in list(running):
            proc, task, t0 = running[key]
            q = queues[key]
            got = None
            if not q.empty():
                got = q.get()
            elif not proc.is_alive():
                try:
                    got = q.get(timeout=2)
                except Exception:  # noqa: BLE001
                    got = (key, None, f"worker exited with code {proc.exitcode} without a result",
                           time.monotonic() - t0)
            elif time.monotonic() - t0 > task_seconds:
                proc.terminate()
                proc.join(5)
                if proc.is_alive():
                    proc.kill()
                row = limit_row(key, task) if limit_row else {"key": key, "id": key}
                row.update(status="LIMIT_PROCESS_TASK_BUDGET", budget_seconds=task_seconds)
                write(path / "checkpoints" / f"{key}.json",
                      {"identity": run_id, "key": key, "rows": [row], "seconds": time.monotonic() - t0,
                       "process_budget": {"budget_seconds": task_seconds, "terminated": True}})
                del running[key]
                continue
            if got is not None:
                _, rows, error, sec = got
                proc.join(5)
                write(path / "checkpoints" / f"{key}.json",
                      {"identity": run_id, "key": key,
                       "rows": rows if error is None else [{"key": key, "status": "ERROR", "traceback": error}],
                       "seconds": sec})
                del running[key]


def stage(out, name, tasks, fn, *, identity, workers, keys=None, task_seconds=None, limit_row=None):
    """Run ``fn`` on each task with resumable per-task checkpoints.

    ``task_seconds`` (Phase 4): optional process-level per-task wall budget;
    a task exceeding it is terminated and recorded as LIMIT_PROCESS_TASK_BUDGET
    (``limit_row(key, task)`` may supply identifying fields).  Default None keeps
    the Phase 2/3 behaviour (a shared process pool, no per-task timeout).
    """
    path = out / name
    result = path / "results.json"
    run_id = fingerprint(identity)
    if result.exists():
        stored = read(result)
        if stored["identity"] != run_id:
            raise ValueError(f"Stage {name} exists with a different execution identity")
        return stored
    keys = keys or [f"{i:05}" for i in range(len(tasks))]
    pending = []
    for key, task in zip(keys, tasks):
        segment = path / "checkpoints" / f"{key}.json"
        if segment.exists():
            if read(segment)["identity"] != run_id:
                raise ValueError("Checkpoint identity mismatch")
        else:
            pending.append((key, task))
    began = perf_counter()
    if task_seconds is not None:
        _run_with_task_budget(path, pending, fn, run_id, workers, task_seconds, limit_row)
        pending = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_guard, fn, key, task) for key, task in pending]
        for future in as_completed(futures):
            key, rows, error, seconds = future.result()
            write(
                path / "checkpoints" / f"{key}.json",
                {
                    "identity": run_id,
                    "key": key,
                    "rows": rows
                    if error is None
                    else [{"key": key, "status": "ERROR", "traceback": error}],
                    "seconds": seconds,
                },
            )
    rows = []
    errors = limited = 0
    for key in keys:
        data = read(path / "checkpoints" / f"{key}.json")
        for r in data["rows"]:
            errors += r.get("status") == "ERROR"
            limited += str(r.get("status", "")).startswith("LIMIT_PROCESS")
            rows.append(r)
    content = {
        "identity": run_id,
        "identity_fields": identity,
        "rows": rows,
        "errors": errors,
        **({"process_limited": limited, "task_seconds": task_seconds} if task_seconds is not None else {}),
        "wall_seconds": perf_counter() - began,
        "status": "COMPLETE" if not errors else "COMPLETE_WITH_ERRORS",
    }
    write(result, content)
    return content
