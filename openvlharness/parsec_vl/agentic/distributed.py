"""File-backed dispatch for independent TIGRIS jobs using the existing experiment runner."""

from __future__ import annotations

import argparse
import fcntl
import math
import os
import subprocess
import sys
import time
from collections import defaultdict
from contextlib import ExitStack, contextmanager
from pathlib import Path

from . import OUTPUT_ROOT
from .checkpoints import (
    Checkpoint,
    ReuseIndex,
    atomic_write_json,
    atomic_write_text,
    read_json,
    read_jsonl,
)
from .replicas import group_key
from .result_schema import scientific_terminal
from .run_identity import (
    REPO,
    file_sha256,
    fingerprint,
    job_hardware,
    source_identity,
    utc_now,
)

DEFERRED = {"E02F", "E06"}
SCRIPTS = {
    "main_paper": "scripts/parsec_vl/experiments/run_all_main_paper.py",
    "supplementary": "scripts/parsec_vl/experiments/run_all_supplementary.py",
}
MANIFEST = "tigris_dispatch.json"
TIGRIS_DEPLOYMENT = "tigris_gh200_colocated"


def compare_profiles(paths: list[Path]) -> dict:
    from .reporting import REPLICA_TOLERANCE

    if len(paths) < 2:
        raise ValueError("Compare at least two full TIGRIS E0 profiles")
    profiles = [read_json(path) or {} for path in paths]
    hardware = profiles[0].get("hardware") or {}
    if hardware.get("cluster") != "tigris" or hardware.get("deployment") != TIGRIS_DEPLOYMENT:
        raise RuntimeError("Comparability requires a TIGRIS single-GH200 hardware class")
    nodes = {profile.get("allocation", {}).get("node") for profile in profiles}
    if len(nodes) != len(paths) or None in nodes:
        raise RuntimeError("Compare full development profiles from different compute nodes")
    estimates = []
    for profile in profiles:
        if profile.get("pilot", True) or profile.get("hardware") != hardware or profile.get("replicas") != ["A"]:
            raise RuntimeError("Profile differs from the full TIGRIS single-GH200 configuration")
        estimates.append(profile.get("estimates") or {})
    tools = set(estimates[0])
    if not tools or any(set(rows) != tools for rows in estimates):
        raise RuntimeError("Profiles must cover the same physical tool population")
    ratios = {}
    for tool in sorted(tools):
        values = [row[tool].get("median_s") for row in estimates]
        if any(not isinstance(value, (float, int)) or value <= 0 or not math.isfinite(value) for value in values):
            raise RuntimeError(f"Missing warm development measurements for {tool}")
        ratios[tool] = max(values) / min(values)
    return {"cluster": "tigris", "hardware": hardware["fingerprint"], "nodes": sorted(nodes),
            "profiles": [file_sha256(path) for path in paths], "tolerance": REPLICA_TOLERANCE,
            "ratios": ratios, "passed": all(ratio <= REPLICA_TOLERANCE for ratio in ratios.values())}


def allocate(jobs, count: int) -> dict[str, int]:
    """Keep matched groups and identical reusable configurations together, then balance their size."""
    if type(count) is not int or count < 1:
        raise ValueError("Shard count must be a positive integer")
    parents: dict[str, str] = {}
    fingerprints: dict[str, str] = {}

    def root(group):
        while parents[group] != group:
            group = parents[group]
        return group

    groups = {}
    for job in jobs:
        group = group_key(job)
        parents.setdefault(group, group)
        rollout = job.rollout_key
        groups[rollout] = group
        first = fingerprints.setdefault(job.rollout_fingerprint, group)
        a, b = sorted((root(first), root(group)))
        parents[b] = a
    components = defaultdict(list)
    for rollout, group in groups.items():
        components[root(group)].append(rollout)
    loads = [0] * count
    assignment = {}
    for _, keys in sorted(components.items(), key=lambda item: (-len(item[1]), item[0])):
        shard = min(range(count), key=loads.__getitem__)
        assignment.update(dict.fromkeys(keys, shard))
        loads[shard] += len(keys)
    return assignment


@contextmanager
def lock(run: Path, name: str):
    state = run / "dispatch"
    state.mkdir(parents=True, exist_ok=True)
    with (state / f"{name}.lock").open("a") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError(f"TIGRIS {name} is already active for {run.name}") from exc
        yield


def manifest(run: Path) -> dict:
    doc = read_json(run / MANIFEST) or {}
    key = doc.pop("fingerprint", None)
    if doc.get("schema") != 1 or fingerprint(doc, 64) != key or doc.get("run") != run.name:
        raise RuntimeError(f"Missing or invalid TIGRIS dispatch manifest at {run / MANIFEST}")
    return {**doc, "fingerprint": key}


def verify_inputs(doc: dict) -> None:
    from .freeze import verify

    if doc["source"] != source_identity()["aggregate"]:
        raise RuntimeError("Campaign source differs from the dispatch manifest")
    for filename, digest in doc["inputs"].items():
        if file_sha256(Path(filename)) != digest:
            raise RuntimeError(f"Frozen input changed: {filename}")
    result = verify(Path(doc["freeze"]))
    if not result["matches"]:
        raise RuntimeError(f"Protocol freeze changed: {result['differences']}")


def relevant(ctx, selected) -> list[str]:
    from .registry import EXPERIMENTS, PRIORITY_ORDER, allowed

    experiments = [eid for eid in selected if allowed(eid, ctx.priority) and not EXPERIMENTS[eid].optional]
    return sorted(experiments, key=lambda eid: (PRIORITY_ORDER[EXPERIMENTS[eid].priority], selected.index(eid)))


def job_spec(job) -> dict:
    from .suite import is_physical

    return {"key": job.rollout_key, "config": job.rollout_fingerprint, "physical": is_physical(job)}


def prepare(ctx, selected, args) -> None:
    from . import suite as S
    from .launch import profile_problems

    if not (args.shard_count and args.shard_count > 0 and args.protocol_freeze and args.estimates_profile and args.execute
            and ctx.mode == "full" and ctx.split == "test" and "E00" not in selected):
        raise RuntimeError("Preparing independent execution requires an approved full campaign and frozen E0")
    if issues := profile_problems(Path(args.estimates_profile), ctx.deployment):
        raise RuntimeError(f"Invalid TIGRIS development profile: {issues}")
    freeze = args.protocol_freeze.resolve(strict=True)
    protocol = read_json(freeze) or {}
    agent_plans = protocol.get("agent_plan_manifest")
    if "E01F" in selected and (not protocol.get("stage1_freeze") or not agent_plans or not args.agent_plans):
        raise RuntimeError("E01F requires the stage-2 protocol freeze and its pinned agent plans")
    health = ctx.services()
    if not health["model"]["reachable"] or not health["router"]["reachable"] or any(
            not tool["reachable"] for tool in health["tools"].values()):
        raise RuntimeError("Preparing distributed execution requires a healthy local replica")
    experiments = relevant(ctx, selected)
    plans = {eid: S.plan(ctx, eid) for eid in experiments if eid not in DEFERRED}
    physical = [job for plan in plans.values() for job in plan["jobs"] if S.is_physical(job)]
    if not physical:
        raise RuntimeError("Dispatch contains no independent physical work")
    inputs = {str(freeze): file_sha256(freeze), str(Path(args.estimates_profile).resolve()): file_sha256(Path(args.estimates_profile))}
    if args.shard_count > 1:
        if not args.comparability:
            raise RuntimeError("Multiple independent jobs require an E0 comparability report")
        comparison = read_json(args.comparability) or {}
        if not (comparison.get("passed") and comparison.get("cluster") == "tigris"
                and comparison.get("hardware") == job_hardware()["fingerprint"]
                and len(comparison.get("nodes", [])) == args.shard_count
                and file_sha256(Path(args.estimates_profile)) in comparison.get("profiles", [])):
            raise RuntimeError("Comparability report does not cover these workers and their chosen E0")
        inputs[str(args.comparability.resolve())] = file_sha256(args.comparability)
    if stage1 := protocol.get("stage1_freeze"):
        stage1_path = Path(stage1["path"]).resolve(strict=True)
        if (read_json(stage1_path) or {}).get("freeze_fingerprint") != stage1["freeze_fingerprint"]:
            raise RuntimeError("Stage-1 protocol does not match the stage-2 link")
        inputs[str(stage1_path)] = file_sha256(stage1_path)
    if args.agent_plans:
        plans_dir = Path(args.agent_plans).resolve(strict=True)
        if Path(agent_plans["path"]).resolve() != plans_dir:
            raise RuntimeError("Runner agent plans do not match the stage-2 freeze")
        for name in ("FROZEN.json", "index.json"):
            inputs[str(plans_dir / name)] = file_sha256(plans_dir / name)
    assignment = allocate(physical, args.shard_count)
    doc = {
        "schema": 1,
        "run": ctx.run_dir.name,
        "source": source_identity()["aggregate"],
        "hardware": job_hardware(),
        "freeze": str(freeze),
        "inputs": inputs,
        "suite": ctx.suite,
        "argv": args._argv[1:],
        "services": health,
        "experiments": experiments,
        "count": args.shard_count,
        "jobs": {eid: [job_spec(job) for job in plan["jobs"]] for eid, plan in plans.items()},
        "assignment": assignment,
    }
    verify_inputs(doc)
    if (ctx.run_dir / MANIFEST).exists():
        if manifest(ctx.run_dir)["fingerprint"] != fingerprint(doc, 64):
            raise RuntimeError("TIGRIS dispatch manifests are immutable; use the existing worker commands")
        return
    S.write_run_identity(ctx, experiments, plans)
    atomic_write_json(ctx.run_dir / MANIFEST, {**doc, "fingerprint": fingerprint(doc, 64)})
    print(f"Prepared {len(physical)} physical configurations in {args.shard_count} shards", flush=True)


def documented_plans(ctx, doc: dict) -> dict:
    from .suite import plan

    plans = {eid: plan(ctx, eid) for eid in doc["jobs"]}
    for eid, bundle in plans.items():
        if [job_spec(job) for job in bundle["jobs"]] != doc["jobs"][eid]:
            raise RuntimeError(f"{eid}: worker population differs from the frozen dispatch")
    return plans


def worker(ctx, doc: dict, index: int, plans: dict) -> None:
    from . import suite as S
    from .registry import EXPERIMENTS
    from .replicas import replica_health

    if not 0 <= index < doc["count"]:
        raise ValueError("Shard index is outside the frozen dispatch")
    shard = f"tigris-{index}"
    reuse = ReuseIndex(ctx.run_dir, source=ctx.reuse_run, shard=shard)
    status_path = ctx.run_dir / "dispatch" / f"worker-{index}.json"
    now = time.monotonic()
    position = 0
    done = 0
    failures = 0
    total = sum(value == index for value in doc["assignment"].values())
    progress = {"shard": index, "job_id": os.environ["SLURM_JOB_ID"], "state": "RUNNING",
                "queued_start": None, "total": total}
    try:
        for eid in doc["experiments"]:
            if eid not in plans:
                continue
            jobs = [job for job in plans[eid]["jobs"] if doc["assignment"].get(job.rollout_key) == index]
            if not jobs:
                continue
            exp_dir = S.experiment_dir(ctx, EXPERIMENTS[eid])
            cp = Checkpoint(exp_dir / "shards" / shard, ctx.config["_fingerprint"], resume=True,
                            identity={"sample_manifest": fingerprint([job.rollout_key for job in jobs]),
                                      "source_practical_aggregate": doc["source"]})
            for job in jobs:
                if cp.completed(job.rollout_key):
                    done += 1
                    continue
                health = replica_health("A")
                if not health["healthy"]:
                    raise RuntimeError(f"Replica A lost readiness: {health['checks']}")
                rec, kind = S.run_job(ctx, eid, job, exp_dir, reuse)
                rec["shard"] = index
                rec["slurm_job_id"] = progress["job_id"]
                if kind == "reused":
                    rec["served_by_replica"] = "A"
                else:
                    rec["replica"] = "A"
                    rec["replica_endpoints"] = health["endpoints"]
                cp.record(S._jsonable(rec))
                reuse.add([rec])
                valid = scientific_terminal(rec)
                done += int(valid)
                failures += int(not valid)
                position += int(valid and kind != "reused")
                elapsed = time.monotonic() - now
                progress.update(experiment=eid, completed=done, remaining=total - done, infra_attempts=failures,
                                attempts_per_min=round(position * 60 / elapsed, 2) if position else None,
                                eta_seconds=round((total - done) * elapsed / position) if position else None,
                                service_health=health["checks"], updated=utc_now())
                atomic_write_json(status_path, progress)
            cp.close("COMPLETE" if all(cp.completed(job.rollout_key) for job in jobs) else "PARTIAL")
        if done != total:
            raise RuntimeError(f"Shard {index} has {total - done} retryable configurations")
    except BaseException:
        progress.update(state="FAILED", completed=done, remaining=total - done, updated=utc_now())
        atomic_write_json(status_path, progress)
        raise
    progress.update(state="COMPLETED", completed=done, remaining=0, eta_seconds=0, updated=utc_now())
    atomic_write_json(status_path, progress)


def cpu_phase(ctx, doc: dict, plans: dict) -> None:
    from . import reporting
    from . import suite as S

    finished = []
    for eid in doc["experiments"]:
        if eid in plans and not any(job["physical"] for job in doc["jobs"][eid]):
            S.execute(ctx, eid, plans[eid])
            directory = S.experiment_dir(ctx, S.EXPERIMENTS[eid])
            result = reporting.finalize(ctx, eid, directory, command=ctx.command)
            finished.append((eid, (directory / "REPORT.md").relative_to(ctx.run_dir), result["audit"]["failed"]))
    table = ["# Interim TIGRIS results (incomplete campaign)", "", "| Experiment | Report | Audit failures |",
             "| --- | --- | --- |"]
    table.extend(f"| {eid} | [CPU results](../{path}) | {failed} |" for eid, path, failed in finished)
    atomic_write_text(ctx.run_dir / "dispatch" / "INTERIM.md", "\n".join(table) + "\n")


def merge(ctx, doc: dict, plans: dict, selected) -> int:
    from . import suite as S
    from .registry import EXPERIMENTS
    from .runner import run_experiments

    gathered = {}
    for eid in doc["jobs"]:
        exp_dir = S.experiment_dir(ctx, EXPERIMENTS[eid])
        expected = {job["key"]: job["config"] for job in doc["jobs"][eid] if job["physical"]}
        if not expected:
            continue
        actual = {}
        for shard in range(doc["count"]):
            name = f"tigris-{shard}"
            for row in read_jsonl(exp_dir / "shards" / name / "raw_results.jsonl"):
                if not scientific_terminal(row) or "_corrupt_line" in row:
                    continue
                key = row.get("rollout_key")
                if doc["assignment"].get(key) != shard or expected.get(key) != row.get("rollout_fingerprint"):
                    raise RuntimeError(f"{eid}: out-of-shard or changed rollout {key}")
                if key in actual:
                    raise RuntimeError(f"{eid}: duplicate scientific outcome {key}")
                actual[key] = row
        if expected.keys() != actual.keys():
            raise RuntimeError(f"{eid}: {len(expected.keys() - actual.keys())} physical configurations require resume")
        gathered[eid] = actual
    for eid, records in gathered.items():
        _, cp = S.prepare_experiment(ctx, eid, plans[eid])
        for key, row in records.items():
            if not cp.completed(key):
                cp.record(row)
    # Every physical rollout is now checkpointed. Preserve the existing dependency chain,
    # figure generation and independent audit in the ordinary campaign runner.
    code = run_experiments(ctx, selected, plan_only=False, suite=ctx.suite)
    if code == 0:
        atomic_write_json(ctx.run_dir / "tigris_complete.json", {"at": utc_now(), "manifest": doc["fingerprint"]})
    return code


def dispatch(ctx, selected, args) -> int:
    action = args.dispatch
    if os.environ.get("CLUSTER") != "tigris" or not os.environ.get("SLURM_JOB_ID"):
        raise RuntimeError("Run TIGRIS dispatch phases inside the tracked allocation")
    if action == "prepare":
        with lock(ctx.run_dir, "prepare"):
            if not job_hardware():
                raise RuntimeError("Prepare requires a validated GH200 service stack")
            prepare(ctx, selected, args)
        return 0
    doc = manifest(ctx.run_dir)
    with ExitStack() as stack:
        if action in ("cpu", "merge"):
            stack.enter_context(lock(ctx.run_dir, "cpu"))
            if action == "merge":
                for idx in range(doc["count"]):
                    stack.enter_context(lock(ctx.run_dir, f"worker-{idx}"))
            hardware = ctx.run_dir / "dispatch" / "frozen-hardware.json"
            atomic_write_json(hardware, doc["hardware"])
            os.environ["PARSEC_SPORC_HARDWARE"] = str(hardware)
            # Planning uses the preparation job's verified availability. No live job is
            # executed by either CPU phase.
            ctx._services = doc["services"]
        elif action == "worker":
            if args.shard_index is None:
                raise ValueError("Specify a worker shard index")
            stack.enter_context(lock(ctx.run_dir, f"worker-{args.shard_index}"))
        if job_hardware() != doc["hardware"]:
            raise RuntimeError("Allocation does not match the frozen TIGRIS hardware class")
        if relevant(ctx, selected) != doc["experiments"]:
            raise RuntimeError("Selected experiments differ from the frozen dispatch")
        verify_inputs(doc)
        plans = documented_plans(ctx, doc)
        ctx.resume = True
        if action == "worker":
            worker(ctx, doc, args.shard_index, plans)
        elif action == "cpu":
            cpu_phase(ctx, doc, plans)
        elif action == "merge":
            return merge(ctx, doc, plans, selected)
    return 0


def invocation(run: Path, action: str, index: int | None = None) -> list[str]:
    doc = manifest(run)
    argv = list(doc["argv"])
    argv[argv.index("--dispatch") + 1] = action
    if "--resume" not in argv:
        argv.append("--resume")
    if index is not None:
        argv.extend(["--shard-index", str(index)])
    return [sys.executable, SCRIPTS[doc["suite"]], *argv]


def status_lines(run: Path) -> list[str]:
    doc = manifest(run)
    lines = []
    worker_states = []
    for idx in range(doc["count"]):
        record = read_json(run / "dispatch" / f"worker-{idx}.json") or {}
        submitted = read_json(run / "dispatch" / f"submission-{idx}.json") or {}
        if submitted and record.get("job_id") != submitted["job_id"]:
            record = {"state": "PENDING", "job_id": submitted["job_id"],
                      "completed": record.get("completed", 0)}
        total = sum(shard == idx for shard in doc["assignment"].values())
        job_id = record.get("job_id", "UNKNOWN")
        state = record.get("state", "MISSING")
        estimated_start = "UNKNOWN"
        allocation = read_json(run / "dispatch" / f"allocation-{idx}.json") or {}
        if str(job_id).isdecimal():
            job_id = str(job_id)
            try:
                result = subprocess.run(["squeue", "--noheader", "--jobs", job_id, "--format", "%T|%S"],
                                        capture_output=True, text=True, timeout=5, check=False)
                if result.returncode == 0 and "|" in result.stdout:
                    state, start = (field.strip() for field in result.stdout.strip().split("|", 1))
                    if state == "RUNNING" and not allocation and record.get("state") != "RUNNING":
                        state = "INITIALIZING"
                    if state == "PENDING" and start.upper() not in ("", "N/A", "UNKNOWN", "NONE"):
                        estimated_start = start
            except (OSError, subprocess.TimeoutExpired):
                pass
        worker_states.append(state)
        lines.append(f"shard={idx} job={job_id} state={state} estimated_start={estimated_start} "
              f"completed={record.get('completed', 0)}/{total} "
              f"rate_per_min={record.get('attempts_per_min') or 'UNKNOWN'} "
              f"runtime_eta_s={record.get('eta_seconds') if record.get('eta_seconds') is not None else 'UNKNOWN'} "
              f"infrastructure_attempts={record.get('infra_attempts', 0)} experiment={record.get('experiment', '-')} "
              f"services={record.get('service_health', 'UNKNOWN')} telemetry={allocation.get('telemetry_path', '-')}")
    merged = read_json(run / "tigris_complete.json") or {}
    audit = read_json(run / "audits/run_audit.json") or {}
    if merged.get("manifest") == doc["fingerprint"]:
        state = "COMPLETED" if audit.get("failed") == 0 else "AWAITING_STRICT_AUDIT"
    elif worker_states and all(state == "COMPLETED" for state in worker_states):
        state = "AWAITING_MERGE"
    elif any(state == "FAILED" for state in worker_states):
        state = "FAILED"
    else:
        state = "IN_PROGRESS"
    return [f"campaign={run.name} state={state}", *lines]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("status", "count", "register", "compare"))
    parser.add_argument("run", nargs="?")
    parser.add_argument("--shard-index", type=int)
    parser.add_argument("--job-id")
    parser.add_argument("--profile", action="append", type=Path, default=[])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    if args.action == "compare":
        if not args.output:
            parser.error("compare requires --output")
        result = compare_profiles(args.profile)
        if args.output.exists():
            parser.error("Choose a new comparison receipt")
        atomic_write_json(args.output, result)
        return 0 if result["passed"] else 1
    if not args.run or Path(args.run).name != args.run or args.run in (".", ".."):
        parser.error("Use a campaign run ID")
    run = REPO / OUTPUT_ROOT / args.run
    doc = manifest(run)
    if args.action == "count":
        print(doc["count"])
    elif args.action == "register":
        if args.shard_index not in range(doc["count"]) or not (args.job_id or "").isdecimal():
            parser.error("A valid shard index and Slurm job ID are required")
        atomic_write_json(run / "dispatch" / f"submission-{args.shard_index}.json",
                          {"job_id": args.job_id, "submitted": utc_now()})
    else:
        print("\n".join(status_lines(run)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
