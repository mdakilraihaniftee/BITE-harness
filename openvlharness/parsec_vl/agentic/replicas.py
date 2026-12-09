"""Multi-replica execution of physical experiments (four-GPU replicated deployment).

The existing experiment code is unchanged: a replica *worker* is the same experiment executor
running in its own process, bound to one replica's endpoints (model URL, router URL, tool
backends from ``configs/parsec_vl/experiments/replicas/replica_<R>.env``), writing its records to
its own shard (``<experiment>/shards/<R>/raw_results.jsonl`` + checkpoint). The *controller*
(the normal runner process):

1. plans the experiment once (deterministic: same keys in every process);
2. disposes blocked jobs and reuses identical prior results in-process;
3. assigns every remaining physical rollout to a replica by **group**: all methods, ablations
   and budget levels of one question/plan run on the same replica (paired latency comparisons
   are never split across replicas); groups are dealt round-robin in the planned order over
   the healthy replicas, and a group that already has results stays on its replica;
4. starts one worker per replica (one investigation at a time per replica: the physical
   resource contract inside an investigation equals the single-replica deployment);
5. publishes progress from the shard files while the workers run;
6. merges the shards into the experiment's ``raw_results.jsonl`` (duplicate detection by
   rollout key; the first record wins and duplicates are reported in ``merge_report.json``);
7. records rollouts that no healthy replica could run as NOT_EXECUTED (a blocked status, so
   ``--resume`` retries them; a partially executed group waits for its own replica).

A worker checks its replica's health before every rollout and stops taking work (exit code 3)
when the replica is unavailable; completed records are never lost (append + fsync per record).
Interrupting the controller terminates the workers and merges what they finished.
"""

from __future__ import annotations

import json
import os
import pickle
import signal
import subprocess
import sys
import time
import urllib.request
from collections import Counter
from dataclasses import replace
from pathlib import Path
from typing import Any

from .checkpoints import Checkpoint, append_jsonl, atomic_write_json, read_json, read_jsonl
from .result_schema import BLOCKED_STATUSES, COMPLETED_STATUSES, scientific_terminal
from .run_identity import REPO, fingerprint, utc_now

UNAVAILABLE_EXIT = 3


# ------------------------------------------------------------------ deployment
def deployment(name: str | None = None) -> dict[str, Any]:
    from .services import load

    cfg = load()
    name = name or os.environ.get("PARSEC_SPORC_DEPLOYMENT") or cfg.get("default_deployment") or "two_gpu_shared"
    deps = cfg.get("deployments") or {}
    if name not in deps:
        raise SystemExit(f"unknown deployment {name!r}; configured: {sorted(deps)}")
    reps = {r: {"env_file": cfg["replicas"][r]["env_file"], "services": cfg["replicas"][r]["services"],
                "gpus": cfg["replicas"][r]["gpus"]} for r in deps[name]["replicas"]}
    if "gpu_slots" in deps[name]:
        for replica in reps.values():
            replica["gpus"] = deps[name]["gpu_slots"]
    return {"name": name, "architecture": deps[name].get("architecture", name), "replicas": reps,
            "description": deps[name].get("description")}


def deployment_for_gpus(gpus: list[int]) -> str:
    """The deployment whose replicas use exactly these GPUs (wrapper --gpus)."""
    from .services import load

    cfg = load()
    want = sorted(gpus)
    for name, dep in (cfg.get("deployments") or {}).items():
        used = sorted(dep["gpu_slots"]) if "gpu_slots" in dep else sorted(
            g for r in dep["replicas"] for g in cfg["replicas"][r]["gpus"])
        if used == want:
            return name
    raise SystemExit(f"no deployment uses exactly GPUs {want}; configured: "
                     f"{ {n: sorted(g for r in d['replicas'] for g in cfg['replicas'][r]['gpus']) for n, d in cfg['deployments'].items()} }")


def replica_env(replica: str) -> dict[str, str]:
    from .services import load, replica_env as configured_env

    return configured_env(load(), replica)


def _ok(url: str | None, timeout: float = 3.0) -> bool:
    if not url:
        return False
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 - localhost only
            return r.status == 200
    except Exception:  # noqa: BLE001
        return False


def replica_health(replica: str) -> dict[str, Any]:
    """Read-only health of one replica's endpoints (model, router, tool backends)."""
    env = replica_env(replica)
    model = env.get("MODEL_BASE_URL", "").rstrip("/")
    checks = {"model": _ok(model + "/models") if model else False,
              "router": _ok(env.get("PARSEC_TOOL_ROUTER_URL", "").rstrip("/") + "/health"),
              "sam3": _ok(env.get("SAM3_SERVER_URL", "").rstrip("/") + "/health"),
              "ocr": _ok(env.get("OCR_SERVER_URL", "").rstrip("/") + "/health"),
              "depth": _ok(env.get("DEPTH_ESTIMATION_SERVER_URL", "").rstrip("/") + "/health")}
    return {"replica": replica, "healthy": all(checks.values()), "checks": checks,
            "endpoints": {k: v for k, v in env.items() if k.endswith("_URL")}}


# ------------------------------------------------------------------ assignment
def group_key(job) -> str:
    k = job.key
    if k.get("replica"):                       # E0: one profile per replica
        return f"replica:{k['replica']}"
    return json.dumps({x: k.get(x) for x in ("backbone", "dataset", "question_id", "plan_id", "investigation_id")},
                      sort_keys=True, default=str)


def assign(jobs: list, healthy: list[str], previous: dict[str, str], started_groups: set[str]) -> dict[str, str]:
    """rollout_key -> replica. Groups keep their replica once any of their rollouts finished."""
    groups: dict[str, list] = {}
    for j in jobs:
        groups.setdefault(group_key(j), []).append(j)
    out, i = {}, 0
    for g, members in groups.items():
        if g.startswith("replica:"):
            r = g.split(":", 1)[1]
        elif g in started_groups and previous.get(g):
            r = previous[g]                    # matched arms stay on the replica that began them
        elif healthy:
            r = healthy[i % len(healthy)]
            i += 1
        else:
            r = None
        for j in members:
            out[j.rollout_key] = r
    return out


# ------------------------------------------------------------------ controller
def execute_replicated(ctx, eid: str, planned: dict) -> dict[str, int]:
    from . import suite as S
    from .progress import Progress

    exp_dir, cp = S.prepare_experiment(ctx, eid, planned)
    shards = exp_dir / "shards"
    shards.mkdir(exist_ok=True)
    _merge(cp, shards)                  # leftovers of an interrupted attempt (counted below as already done)
    reuse = ctx.reuse()
    counts = Counter({"new": 0, "reused": 0, "skipped_done": 0, "blocked": 0, "not_executed": 0})
    progress = Progress(ctx, eid, planned, replicas=ctx.replicas)
    pending = []
    for job in planned["jobs"]:
        if cp.completed(job.rollout_key):
            counts["skipped_done"] += 1
            continue
        if S.is_physical(job) and reuse.find(job.rollout_fingerprint) is None and not ctx.wall_exhausted():
            pending.append(job)
            continue
        rec, kind = S.run_job(ctx, eid, job, exp_dir, reuse)
        counts[kind] += 1
        cp.record(S._jsonable(rec))
        progress.tick(rec, kind)
    health = {r: replica_health(r) for r in ctx.replicas}
    healthy = [r for r in ctx.replicas if health[r]["healthy"]]
    _event(ctx, eid, "replica_health", {r: h["checks"] for r, h in health.items()})
    state_path = exp_dir / "replica_assignment.json"
    prev = read_json(state_path) or {}
    started = {group_key(j) for j in planned["jobs"] if cp.completed(j.rollout_key) and S.is_physical(j)}
    mapping = assign(pending, healthy, prev.get("groups", {}), started)
    groups = {group_key(j): mapping[j.rollout_key] for j in pending}
    atomic_write_json(state_path, {"deployment": ctx.deployment, "replicas": ctx.replicas, "healthy": healthy,
                                   "assigned_at": utc_now(), "groups": {**prev.get("groups", {}), **groups},
                                   "rollouts": mapping})
    runnable = {r: [j for j in pending if mapping[j.rollout_key] == r] for r in ctx.replicas}
    waiting = {j.rollout_key for j in pending if mapping[j.rollout_key] not in healthy}
    procs = {}
    baseline = {row.get("rollout_key") for path in shards.glob("*/raw_results.jsonl") for row in read_jsonl(path)}
    for stale in shards.glob("*/current.json"):
        stale.unlink(missing_ok=True)
    if any(runnable[r] for r in healthy):
        blob = shards / "context.pickle"
        blob.write_bytes(pickle.dumps(_portable(ctx)))
        for r in healthy:
            if not runnable[r]:
                continue
            log = (shards / r / "worker.log")
            log.parent.mkdir(parents=True, exist_ok=True)
            env = {**os.environ, **replica_env(r)}
            cmd = [sys.executable, "-m", "openvlharness.parsec_vl.agentic.replicas", "worker", "--context", str(blob),
                   "--experiment", eid, "--replica", r]
            procs[r] = subprocess.Popen(cmd, cwd=REPO, env=env, stdout=log.open("a"), stderr=subprocess.STDOUT)
            _event(ctx, eid, "worker_started", {"replica": r, "pid": procs[r].pid, "rollouts": len(runnable[r])})
    try:
        while any(p.poll() is None for p in procs.values()):
            _publish(progress, shards, counts, procs, health, baseline)
            time.sleep(3)
    except KeyboardInterrupt:
        for p in procs.values():
            if p.poll() is None:
                p.send_signal(signal.SIGTERM)
        for p in procs.values():
            try:
                p.wait(timeout=60)
            except subprocess.TimeoutExpired:
                p.kill()
        _merge(cp, shards)
        cp.close("INTERRUPTED")
        raise
    if procs:
        _publish(progress, shards, counts, procs, health, baseline)   # final shard state
    exits = {r: p.returncode for r, p in procs.items()}
    _event(ctx, eid, "workers_finished", exits)
    merge = _merge(cp, shards)
    counts["new"] += merge["merged"]
    counts["reused"] += merge.get("merged_reused", 0)
    blockers = [f"replica {r} unavailable (worker exit {c})" for r, c in exits.items() if c == UNAVAILABLE_EXIT]
    blockers += [f"replica {r} worker failed (exit {c}; see {shards / r / 'worker.log'})"
                 for r, c in exits.items() if c not in (0, UNAVAILABLE_EXIT)]
    for job in pending:   # nothing ran it: a blocked disposition, retried by --resume
        if cp.completed(job.rollout_key):
            continue
        r = mapping.get(job.rollout_key)
        why = (f"assigned replica {r} unavailable; group waits for its replica (matched arms are never split "
               f"across replicas)" if job.rollout_key in waiting else f"replica {r} stopped before this rollout ({exits.get(r)})")
        rec = {**S.base_record(ctx, eid, job), "status": "NOT_EXECUTED", "failure_reason": why, "replica": r}
        cp.record(S._jsonable(rec))
        counts["not_executed"] += 1
    cp.close("COMPLETE" if not blockers else "PARTIAL")
    progress.blockers = blockers
    progress.finish(dict(counts))
    return dict(counts)


def _portable(ctx):
    """A picklable copy of the context: dataclass fields only (live tool handles, warm-up state
    and service probes are per process), without the service and reuse caches."""
    return replace(ctx, _services=None, _reuse=None)


def _merge(cp: Checkpoint, shards: Path) -> dict[str, Any]:
    """Shard records -> the experiment's raw_results.jsonl (first record per rollout key wins)."""
    merged, merged_reused, duplicates, seen = 0, 0, [], {}
    latest = {row.get("rollout_key"): row for row in read_jsonl(cp.results)}
    for path in sorted(shards.glob("*/raw_results.jsonl")):
        for row in read_jsonl(path):
            key = row.get("rollout_key")
            if not key or row.get("_corrupt_line"):
                continue
            if row.get("status") in BLOCKED_STATUSES:
                continue
            if key in seen and seen[key] != path.parent.name:
                duplicates.append({"rollout_key": key, "kept_from": seen[key], "duplicate_in": path.parent.name})
                continue
            seen.setdefault(key, path.parent.name)
            if cp.completed(key) or latest.get(key) == row:
                continue
            cp.record(row)
            latest[key] = row
            if not scientific_terminal(row):
                continue
            if row.get("reused_from"):
                merged_reused += 1      # reused by the worker (cross-experiment identical configuration)
            else:
                merged += 1
    report = {"merged_at": utc_now(), "merged": merged, "merged_reused": merged_reused, "duplicates": duplicates,
              "shards": sorted(p.parent.name for p in shards.glob("*/raw_results.jsonl"))}
    old = read_json(shards / "merge_report.json") or {"merges": []}
    old["merges"].append(report)
    old["total_duplicates"] = sum(len(m["duplicates"]) for m in old["merges"])
    atomic_write_json(shards / "merge_report.json", old)
    return report


def _publish(progress, shards: Path, counts: Counter, procs: dict, health: dict, baseline: set | None = None) -> None:
    """Fold the replica shard files into the campaign progress (counts, rates, current jobs)."""
    from .progress import _rate

    baseline = baseline or set()
    status, times, durs, executed, reused = Counter(), [], [], 0, 0
    per: dict[str, dict] = {}
    current = []
    for r in health:
        d = shards / r
        rtimes, done = [], 0
        for row in read_jsonl(d / "raw_results.jsonl"):
            if row.get("rollout_key") in baseline:
                continue
            status[row.get("status")] += 1
            if row.get("reused_from"):
                reused += 1     # no physical execution: never in the throughput window
                continue
            executed += 1
            done += 1
            t = (row.get("timing") or {}).get("finished_monotonic")
            if t:
                times.append(t)
                rtimes.append(t)
            w = (row.get("timing") or {}).get("wall_seconds_harness")
            if w is not None:
                durs.append(float(w))
        cur = read_json(d / "current.json")
        alive = r in procs and procs[r].poll() is None
        if cur and alive:
            current.append({"replica": r, **{k: cur.get(k) for k in ("dataset", "question_id", "plan_id", "method",
                                                                      "variant", "tool", "since")}})
        per[r] = {"status": "UNAVAILABLE" if not health[r]["healthy"] else ("BUSY" if alive else "IDLE"),
                  "completed": done, "rate_per_min": _rate(sorted(rtimes)[-50:]),
                  "current": current[-1] if cur and alive else None}
    c = dict(counts)
    c["new"] = c.get("new", 0) + executed
    c["reused"] = c.get("reused", 0) + reused
    progress.replicas = [r for r, p in procs.items() if p.poll() is None]
    progress.set_external(c, status, times, [f"replica {r} unhealthy" for r, h in health.items() if not h["healthy"]],
                          per_replica=per, current=current, durations=durs)


def _event(ctx, eid: str, kind: str, data: Any) -> None:
    append_jsonl(Path(ctx.run_dir) / "logs" / "replica_events.jsonl",
                 {"at": utc_now(), "experiment": eid, "event": kind, "data": data})


# ------------------------------------------------------------------ worker
def worker(context: Path, eid: str, replica: str) -> int:
    from . import suite as S

    ctx = pickle.loads(Path(context).read_bytes())
    ctx.replica = replica
    ctx.resume = True
    planned = S.plan(ctx, eid)
    exp_dir = S.experiment_dir(ctx, S.EXPERIMENTS[eid])
    mapping = (read_json(exp_dir / "replica_assignment.json") or {}).get("rollouts", {})
    mine = {k for k, r in mapping.items() if r == replica}
    jobs = [j for j in planned["jobs"] if j.rollout_key in mine]
    missing = mine - {j.rollout_key for j in jobs}
    if missing:   # planning must be deterministic across processes
        print(f"[worker {replica}] {len(missing)} assigned rollout(s) absent from this process's plan; refusing",
              flush=True)
        return 2
    main_done = {r.get("rollout_key") for r in read_jsonl(exp_dir / "raw_results.jsonl") if scientific_terminal(r)}
    shard = exp_dir / "shards" / replica
    cp = Checkpoint(shard, ctx.config["_fingerprint"], resume=True,
                    identity={"replica": replica, "assignment": fingerprint(sorted(mine))})
    reuse = ctx.reuse()
    print(f"[worker {replica}] {len(jobs)} rollout(s); endpoints {replica_health(replica)['endpoints']}", flush=True)
    for job in jobs:
        if job.rollout_key in main_done or cp.completed(job.rollout_key):
            continue
        h = replica_health(replica)
        if not h["healthy"]:
            print(f"[worker {replica}] replica unavailable {h['checks']}; stopping (completed records are kept)",
                  flush=True)
            cp.close("REPLICA_UNAVAILABLE")
            return UNAVAILABLE_EXIT
        k = job.key
        atomic_write_json(shard / "current.json", {   # heartbeat for the progress view (cheap, atomic)
            "rollout_key": job.rollout_key, "dataset": k.get("dataset"), "question_id": k.get("question_id"),
            "plan_id": k.get("plan_id"), "method": k.get("method"),
            "variant": None if k.get("variant") in (None, "-") else k.get("variant"), "tool": k.get("tool"),
            "since": utc_now(), "pid": os.getpid()})
        rec, kind = S.run_job(ctx, eid, job, exp_dir, reuse)
        rec.setdefault("timing", {})["finished_monotonic"] = time.monotonic()
        if kind == "reused":
            # the physical execution's replica stays the source's (2026-12-07 correction)
            rec["served_by_replica"] = replica
        else:
            rec["replica"] = replica
            rec["replica_endpoints"] = h["endpoints"]
        cp.record(S._jsonable(rec))
        reuse.add([rec])
        print(f"[worker {replica}] {job.rollout_key} {rec['status']}", flush=True)
    (shard / "current.json").unlink(missing_ok=True)
    cp.close("COMPLETE")
    return 0


def main(argv=None) -> int:
    import argparse

    p = argparse.ArgumentParser(description="replica worker (started by the experiment controller)")
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("worker")
    w.add_argument("--context", required=True)
    w.add_argument("--experiment", required=True)
    w.add_argument("--replica", required=True)
    h = sub.add_parser("health", help="read-only health of every replica of a deployment")
    h.add_argument("--deployment")
    h.add_argument("--replica", help="check only this replica")
    a = p.parse_args(argv)
    if a.cmd == "worker":
        return worker(Path(a.context), a.experiment, a.replica)
    names = [a.replica] if a.replica else list(deployment(a.deployment)["replicas"])
    res = {r: replica_health(r) for r in names}
    print(json.dumps(res, indent=1))
    return 0 if all(v["healthy"] for v in res.values()) else 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
