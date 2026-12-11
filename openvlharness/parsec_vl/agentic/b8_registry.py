"""Versioned B8 experiment inventory and frozen physical ordering."""

from collections import Counter
from pathlib import Path

from .b8_endpoints import ANALYSIS_RULE
from .checkpoints import atomic_write_json, read_json
from .investigations import FAMILIES, Investigation, validate
from .run_identity import file_sha256, fingerprint, source_identity

PRIMARY = ("B3", "B6R", "B7", "VTO", "B8", "B8-EarlyCommit")
ABLATIONS = ("B8-NoDelayRefine", "B8-NoWait", "B8-LevelB")
POINTS = ("OP1", "OP2")
REGISTRY = {
    "development": {
        "M01": ("cpu", "nominal", "B8 development replay and exact reference comparisons"),
        "M02": ("cpu", "physical calibration", "grouped duration validation from retained timings"),
    },
    "physical-pilot": {"M03": ("gpu", "nominal", "development pilot")},
    "core": {
        "M04": ("gpu", "nominal", "independent physical confirmation"),
        "M05": ("cpu", "nominal and conservative", "prospective modeled companion"),
        "M06": ("cpu", "timing contrasts", "EarlyCommit mechanism and cancellation analysis"),
    },
    "essential": {f"S{i:02d}": ("cpu", "analysis", name) for i, name in enumerate((
        "joint sensitivity", "exact reference", "waiting and delay", "structural guidance", "duration calibration",
        "replay fidelity", "runtime validity", "regression evidence",
    ), 1)},
    "complete": {
        "S09": ("gpu", "timing repetition", "three total timing repeats on a frozen subset"),
        "S10": ("cpu", "analysis", "additional fidelity and event reference"),
        "S11": ("gpu", "frozen agent plans", "agent-generated plans"),
        "S12": ("gpu", "resource contention", "resource and topology sensitivity"),
        "S13": ("gpu", "replication", "additional validated populations/platforms"),
    },
}


def load_plans(directory: Path) -> tuple[dict, list[Investigation]]:
    index = read_json(directory / "index.json") or {}
    if not index.get("plans"):
        raise ValueError("A frozen plan index is required")
    plans = []
    for entry in index["plans"]:
        path = (directory / entry["file"]).resolve()
        if not path.is_relative_to(directory.resolve()):
            raise ValueError("Plan outside the frozen directory")
        plan = Investigation.from_dict(read_json(path))
        validate(plan)
        if entry.get("plan_id") != plan.plan_id:
            raise ValueError(f"Frozen plan identity differs: {path}")
        plans.append(plan)
    if len({p.plan_id for p in plans}) != len(plans):
        raise ValueError("Duplicate frozen plan identities")
    return index, plans


def balanced_order(index: int) -> tuple[str, ...]:
    """Even-sized balanced Latin square, with each arm occupying every position."""
    row = (0, 1, 5, 2, 4, 3)
    return tuple(PRIMARY[(index + value) % len(PRIMARY)] for value in row)


def _check_population(mode, index, plans, population_receipt):
    split = "test" if mode == "core" else "development"
    if index.get("split") != split:
        raise ValueError(f"{mode} requires a frozen {split} population")
    if mode == "physical-pilot" and Counter(p.family for p in plans) != dict.fromkeys(FAMILIES, 2):
        raise ValueError("M03 requires exactly two development plans from each of four families")
    if mode == "core":
        if population_receipt is None:
            raise ValueError("M04 requires a verified independent population receipt")
        receipt = read_json(population_receipt) or {}
        candidates = population_receipt.with_name("population.json")
        if receipt.get("protocol") != "b8-population-selection-v1" or (
                file_sha256(candidates) != receipt.get("population_sha256")):
            raise ValueError("Independent population receipt does not match its frozen identities")
        frozen = {(item["dataset"], item["question_id"], item["investigation_id"])
                  for item in read_json(candidates)}
        actual = {(p.source["dataset"], p.source["question_id"], p.investigation_id) for p in plans}
        counts = Counter(p.source["dataset"] for p in plans)
        if len(plans) != 64 or actual != frozen or counts != {dataset: 8 for names in FAMILIES.values() for dataset in names}:
            raise ValueError("M04 requires the frozen 64 identities and eight plans in each declared dataset")


def build_inventory(mode, plans_dir, points_path, *, estimates_profile=None, duration_profile=None,
                    population_receipt=None, replicas=1, order_seed="b8-v2", timing_margin_s=0.0,
                    compute_allowance_s=0.0) -> dict:
    if not order_seed or type(replicas) is not int or replicas < 1:
        raise ValueError("Use a declared order seed and positive replica count")
    if mode not in REGISTRY:
        raise ValueError(f"Unknown B8 registry mode {mode}")
    if not (0 <= timing_margin_s < float("inf") and 0 <= compute_allowance_s < float("inf")):
        raise ValueError("B8 timing allowances must be finite and nonnegative")
    index, plans = load_plans(plans_dir)
    if replicas > len(plans):
        raise ValueError("A frozen B8 worker needs at least one complete plan group")
    if mode in ("physical-pilot", "core", "development"):
        _check_population(mode, index, plans, population_receipt)
    raw_points = read_json(points_path)
    points = {row["plan"]: row["paired_operating_points"] for row in raw_points}
    reference_receipt = points_path.with_name("manifest.json")
    reference = read_json(reference_receipt) or {}
    if not reference.get("resources"):
        raise ValueError("Operating-point table requires its scientific resource receipt")
    if len(raw_points) != len(points) or len(points) != len(plans) or set(points) != {p.plan_id for p in plans}:
        raise ValueError("Operating-point table must cover exactly the frozen plan population")
    profiles = {}
    for name, path in (("estimates", estimates_profile), ("duration", duration_profile),
                       ("population", population_receipt)):
        if path:
            profiles[name] = {"path": str(path.resolve()), "sha256": file_sha256(path)}
    timing = {"commitment_margin_s": timing_margin_s, "compute_allowance_s": compute_allowance_s}
    native_profile_bound = ("duration" in profiles and reference.get("timing") == timing and
                            reference.get("duration_profile_sha256") == profiles["duration"]["sha256"]
                            and reference.get("plan_index_sha256") == file_sha256(plans_dir / "index.json"))
    tasks = []
    execution_lanes = {
        "development": [("M01", "cpu", ("nominal",), PRIMARY + ABLATIONS)],
        "physical-pilot": [("M03", "gpu", ("nominal",), PRIMARY)],
        "core": [("M04", "gpu", ("nominal",), PRIMARY), ("M05", "cpu", ("nominal", "conservative"), PRIMARY)],
    }.get(mode, [])
    selection = sorted(plans, key=lambda plan: (fingerprint((order_seed, plan.plan_id), 64), plan.plan_id))
    for ordinal, plan in enumerate(selection):
        shard = ordinal % replicas
        point_order = POINTS if (ordinal // len(PRIMARY) + ordinal) % 2 == 0 else POINTS[::-1]
        for point_id in point_order:
            point = points[plan.plan_id][point_id]
            status = point["status"]
            paired = point.get("paired_references", {})
            for eid, lane, vectors, methods in execution_lanes:
                if lane == "gpu":
                    methods = balanced_order(ordinal)
                for vector in vectors:
                    for method in methods:
                        duration_verified = paired.get(vector, {}).get("timed", {}).get("witness_verified", False)
                        disposition = "READY" if duration_verified and point["deadline_s"] is not None else status
                        if disposition == "READY" and lane == "gpu":
                            if "estimates" not in profiles or not native_profile_bound:
                                disposition = "MISSING_NATIVE_CALIBRATION"
                            elif not all(point.get("physical_references", {}).get(label, {}).get("witness_verified")
                                         for label in ("nominal", "conservative")):
                                disposition = "MODEL_FEASIBILITY_UNVERIFIED_AFTER_ALLOWANCE"
                        task = {"experiment": eid, "lane": lane, "plan_id": plan.plan_id, "family": plan.family,
                                "dataset": plan.source["dataset"], "question_id": plan.source["question_id"],
                                "point": point_id, "method": method, "vector": vector, "budget": point["budget"],
                                "deadline_s": point["deadline_s"], "worlds": len(plan.worlds) if lane == "cpu" else None,
                                "disposition": disposition, "shard": shard, "reuse": False}
                        tasks.append({**task, "id": fingerprint(task, 32)})
    meta = {"schema": "b8-experiment-inventory-v2", "mode": mode, "order_seed": order_seed, "replicas": replicas,
            "modules": REGISTRY[mode], "plans": str(plans_dir.resolve()),
            "plan_index_sha256": file_sha256(plans_dir / "index.json"), "points": str(points_path.resolve()),
            "points_sha256": file_sha256(points_path),
            "reference_receipt": {"path": str(reference_receipt.resolve()), "sha256": file_sha256(reference_receipt)},
            "resources": reference["resources"],
            "plan_file_hashes": {entry["file"]: file_sha256(plans_dir / entry["file"]) for entry in index["plans"]},
            "timing": timing, "hardware": reference.get("hardware"), "analysis_rule": ANALYSIS_RULE,
            "source": source_identity()["aggregate"], "profiles": profiles, "tasks": tasks,
            "operating_point_contrast": dict(Counter(
                "identical" if (values["OP1"]["budget"], values["OP1"]["deadline_s"]) ==
                (values["OP2"]["budget"], values["OP2"]["deadline_s"]) else "distinct"
                for values in points.values())),
            "planned_by_lane": dict(Counter(task["lane"] for task in tasks)),
            "dispositions": dict(Counter(task["disposition"] for task in tasks))}
    return {**meta, "fingerprint": fingerprint(meta, 64)}


def write_inventory(path: Path, inventory: dict) -> None:
    if path.exists():
        raise FileExistsError(path)
    atomic_write_json(path, inventory)


def read_inventory(path: Path) -> dict:
    raw = read_json(path) or {}
    body = {key: value for key, value in raw.items() if key != "fingerprint"}
    if body.get("schema") != "b8-experiment-inventory-v2" or fingerprint(body, 64) != raw.get("fingerprint"):
        raise ValueError("Invalid frozen B8 inventory")
    checked = [(Path(raw["plans"]) / "index.json", raw["plan_index_sha256"]),
               (Path(raw["points"]), raw["points_sha256"])]
    checked.extend((Path(profile["path"]), profile["sha256"])
                   for profile in (*raw["profiles"].values(), raw["reference_receipt"]))
    checked.extend((Path(raw["plans"]) / name, sha) for name, sha in raw["plan_file_hashes"].items())
    if raw["source"] != source_identity()["aggregate"]:
        raise ValueError("B8 source differs from the frozen inventory")
    for name, expected in checked:
        if file_sha256(name) != expected:
            raise ValueError(f"Frozen B8 input changed: {name}")
    load_plans(Path(raw["plans"]))
    return raw


def shard_tasks(inventory, index):
    if type(index) is not int or not 0 <= index < inventory["replicas"]:
        raise ValueError("B8 shard index is outside the frozen inventory")
    return [task for task in inventory["tasks"] if task["lane"] == "gpu" and task["shard"] == index]


def merge_physical(inventory: dict, root: Path, run_id: str, output: Path) -> dict:
    """Verify physical shard audit, exact task coverage and limits without loading services."""
    from .checkpoints import read_jsonl
    from .result_schema import scientific_terminal, validate_record

    if Path(run_id).name != run_id or run_id in (".", "..", ""):
        raise ValueError("Use a stable B8 campaign run ID")
    if output.exists():
        raise FileExistsError(output)
    expected_total = [task for task in inventory["tasks"] if task["lane"] == "gpu"]
    if not expected_total or any(task["disposition"] != "READY" for task in expected_total):
        raise ValueError("Only complete READY physical inventories may be merged")
    merged, count, invalidated = [], 0, 0
    nodes, jobs = set(), set()
    timer_delays, dispatch_delays, planning_times = [], [], []
    infrastructure = Counter()
    hardware = (inventory.get("hardware") or {}).get("fingerprint")
    if not hardware:
        raise ValueError("Physical merge requires a frozen hardware fingerprint")
    required_timing = ("credit_committed_s", "backend_responded_s", "artifact_ready_s", "observable_s",
                       "resource_released_s")
    for shard in range(inventory["replicas"]):
        assigned = {task["id"]: task for task in shard_tasks(inventory, shard)}
        run = root / f"{run_id}-shard-{shard}"
        worker = read_json(run / "b8-worker.json") or {}
        node, job = worker.get("node"), worker.get("job_id")
        if (not node or not job or node in nodes or job in jobs or worker.get("hardware") != hardware
                or worker.get("inventory") != inventory["fingerprint"] or worker.get("source") != inventory["source"]
                or worker.get("state") != "COMPLETED" or worker.get("strict_audit") is not True
                or worker.get("services_verified") is not True or worker.get("shard") != shard):
            raise RuntimeError(f"Missing, incompatible or duplicate B8 worker allocation on shard {shard}")
        nodes.add(node)
        jobs.add(job)
        audit = read_json(run / "audits/run_audit.json") or {}
        source = read_json(run / "source_identity.json") or {}
        if source.get("aggregate") != inventory["source"]:
            raise RuntimeError(f"Wrong source identity for B8 shard {shard}")
        if audit.get("failed") != 0:
            raise RuntimeError(f"Missing successful strict audit for B8 shard {shard}")
        actual = {}
        for data in (run / "main").glob("E02L*/raw_results.jsonl"):
            for row in read_jsonl(data):
                if validate_record(row):
                    raise RuntimeError(f"Invalid record on B8 shard {shard}")
                identity = row.get("b8_task")
                task = assigned.get(identity)
                if task is None:
                    raise RuntimeError(f"Unknown or wrong-shard B8 task {identity}")
                if not scientific_terminal(row):
                    infrastructure[row.get("failure_class") or row["status"]] += 1
                    continue
                if identity in actual:
                    raise RuntimeError(f"Duplicate or wrong-shard B8 task {identity}")
                limits = row.get("limits") or {}
                if (row.get("operating_point"), row.get("plan_id"), row.get("method"), row.get("dataset"),
                        limits.get("budget_cap"), limits.get("deadline_s")) != (
                        task["point"], task["plan_id"], task["method"], task["dataset"],
                        task["budget"], task["deadline_s"]):
                    raise RuntimeError(f"B8 task differs from its frozen design: {identity}")
                if row.get("budget_respected") is not True:
                    raise RuntimeError(f"Missing budget compliance for B8 task {identity}")
                trace_path = (run / row.get("trace_path", "")).resolve()
                if not trace_path.is_relative_to(run.resolve()):
                    raise RuntimeError(f"Invalid B8 trace path: {identity}")
                trace = read_json(trace_path) or {}
                events = trace.get("timeline")
                timing = row.get("timing") or {}
                if (not isinstance(events, list) or "decisions" not in trace
                        or timing.get("measurement_contract") != "commitment_to_artifact_ready-v1"
                        or len(events) != (row.get("cost") or {}).get("calls")):
                    raise RuntimeError(f"Missing B8 action timing receipt: {identity}")
                for event in events:
                    stamps = [event.get(key) for key in required_timing]
                    if any(not isinstance(t, (float, int)) or not 0 <= t < float("inf") for t in stamps):
                        raise RuntimeError(f"Missing physical timing for B8 task {identity}")
                    if stamps != sorted(stamps):
                        raise RuntimeError(f"Out-of-order physical timing for B8 task {identity}")
                    if event.get("submitted_s") is not None:
                        dispatch_delays.append(event["submitted_s"] - event["credit_committed_s"])
                for choice in trace["decisions"]:
                    if "timer_wakeup_delay_s" in choice:
                        timer_delays.append(choice["timer_wakeup_delay_s"])
                if task["method"] in ("VTO", "B8", "B8-EarlyCommit"):
                    scheduling = row.get("scheduling") or {}
                    if not scheduling.get("timed_mode"):
                        raise RuntimeError(f"Missing timed-policy receipt for B8 task {identity}")
                    if task["method"] == "B8":
                        count += 1
                        invalidated += int(scheduling.get("witness_status") != "FEASIBLE_WITNESS")
                        planning = (scheduling.get("planning") or {}).get("physical_timing") or {}
                        if "compute_started_s" in planning and "verification_finished_s" in planning:
                            planning_times.append(planning["verification_finished_s"] - planning["compute_started_s"])
                actual[identity] = row
        if set(actual) != set(assigned):
            raise RuntimeError(f"Missing {len(set(assigned) - set(actual))} B8 tasks on shard {shard}")
        merged.extend(actual.values())
    pilot = inventory["mode"] == "physical-pilot"
    diagnostics = {"timer_wakeups": len(timer_delays), "max_timer_wakeup_s": max(timer_delays, default=None),
                   "b8_verified_computations": len(planning_times),
                   "max_b8_compute_and_verify_s": max(planning_times, default=None),
                   "submissions": len(dispatch_delays), "max_submission_delay_s": max(dispatch_delays, default=None),
                   "b3_evidence_deadline_misses": sum(row["method"] == "B3"
                       and row["operating_point"] == "OP2" and row.get("evidence_complete") is True
                       and row.get("deadline_met") is False for row in merged)}
    ready = bool(count and invalidated / count <= 0.2 and dispatch_delays
                 and max(dispatch_delays) <= inventory["timing"]["commitment_margin_s"]
                 and max(timer_delays, default=0) <= inventory["timing"]["commitment_margin_s"])
    receipt = {"schema": "b8-physical-merge-v3", "mode": inventory["mode"],
               "inventory": inventory["fingerprint"], "duration_profile": inventory["profiles"]["duration"]["sha256"],
               "source": inventory["source"], "hardware": hardware, "timing": inventory["timing"],
               "analysis_rule": inventory["analysis_rule"], "nodes": sorted(nodes), "strict_audit": True,
               "timing_instrumented": True, "budget_compliant": True, "operationally_ready": ready if pilot else None,
               "status": "PASSED" if not pilot or ready else "PILOT_GATE_FAILED",
               "configurations": len(merged), "b8_tasks": count, "b8_invalidated": invalidated,
               "diagnostics": diagnostics, "infrastructure_attempts": dict(infrastructure)}
    from .b8_endpoints import primary_endpoints

    endpoints = primary_endpoints(merged)
    output.mkdir(parents=True, exist_ok=False)
    atomic_write_json(output / "results.json", merged)
    atomic_write_json(output / "paired_endpoints.json", endpoints)
    from .b8_endpoints import physical_tables

    atomic_write_json(output / "physical_tables.json", physical_tables(merged))
    atomic_write_json(output / "merge_receipt.json", receipt)
    return receipt


def run_modeled_companion(inventory: dict, output: Path) -> dict:
    """Execute M05 from already frozen nominal/conservative vectors, retaining blocked cells."""
    import json

    from .policies import BASELINES
    from .replay import ReplaySettings
    from .world_complete import evaluate_worlds

    tasks = [task for task in inventory["tasks"] if task["experiment"] == "M05"]
    if not tasks or inventory["mode"] != "core":
        raise ValueError("The modeled companion requires a core inventory")
    _, plans = load_plans(Path(inventory["plans"]))
    by_id = {plan.plan_id: plan for plan in plans}
    points = {row["plan"]: row for row in read_json(Path(inventory["points"]))}
    resources = inventory["resources"]
    output.mkdir(parents=True, exist_ok=False)
    dispositions = Counter()
    with (output / "world_results.jsonl").open("x", encoding="utf-8") as handle:
        for task in tasks:
            disposition = task["disposition"]
            row = dict(task)
            if disposition == "READY":
                durations = points[task["plan_id"]]["vectors"][task["vector"]]
                plan = by_id[task["plan_id"]]
                settings = ReplaySettings(resources["capacities"], resources["workers"], resources["per_worker"],
                                          deadline=task["deadline_s"], budget_cap=task["budget"],
                                          extra={"nominal_durations_s": durations, "witness_durations_s": durations})
                row.update(evaluate_worlds(plan, BASELINES[task["method"]], settings, durations=durations))
                disposition = "EVALUATED"
            dispositions[disposition] += 1
            row["disposition"] = disposition
            handle.write(json.dumps(row, allow_nan=False, sort_keys=True) + "\n")
    receipt = {"inventory": inventory["fingerprint"], "experiment": "M05",
               "dispositions": dict(dispositions), "tasks": len(tasks)}
    atomic_write_json(output / "modeled_receipt.json", receipt)
    return receipt


def check_pilot_release(receipt: dict, inventory: dict, hardware: str) -> None:
    bindings = {"schema": "b8-physical-merge-v3", "mode": "physical-pilot", "status": "PASSED",
                "configurations": 96, "duration_profile": inventory["profiles"]["duration"]["sha256"],
                "source": inventory["source"], "hardware": hardware, "timing": inventory["timing"],
                "analysis_rule": inventory["analysis_rule"]}
    booleans = ("operationally_ready", "strict_audit", "timing_instrumented", "budget_compliant")
    if any(receipt.get(k) != v for k, v in bindings.items()) or any(receipt.get(k) is not True for k in booleans):
        raise RuntimeError("B8 confirmation requires a passed source-, hardware-, profile- and timing-bound pilot")


def worker_command(inventory, inventory_path, shard, run_id, deployment, *, python, entrypoint, resume=False):
    if not shard_tasks(inventory, shard):
        raise ValueError("Empty B8 shard")
    phase_run = f"{run_id}-shard-{shard}"
    return [python, entrypoint, "--mode", "full", "--split", "test" if inventory["mode"] == "core" else "development",
            "--deployment", deployment, "--replicas", "A", "--run-id", phase_run, "--live-counterpart", "--execute",
            "--b8-inventory", str(inventory_path), "--b8-shard", str(shard),
            "--estimates-profile", inventory["profiles"]["estimates"]["path"],
            "--duration-profile", inventory["profiles"]["duration"]["path"], *(["--resume"] if resume else [])]


def physical_status(inventory: dict, root: Path, run_id: str, merged: Path | None = None) -> dict:
    from .checkpoints import read_jsonl
    from .result_schema import scientific_terminal

    shards = []
    for i in range(inventory["replicas"]):
        run = root / f"{run_id}-shard-{i}"
        worker = read_json(run / "b8-worker.json") or {}
        assigned = {task["id"] for task in shard_tasks(inventory, i)}
        done = {row.get("b8_task") for p in (run / "main").glob("E02L*/raw_results.jsonl")
                for row in read_jsonl(p) if scientific_terminal(row)} & assigned
        shards.append({"shard": i, "state": worker.get("state", "NO_WORKER_RECEIPT"),
                       "job_id": worker.get("job_id"), "node": worker.get("node"),
                       "terminal": len(done), "expected": len(assigned)})
    receipt = (read_json(merged / "merge_receipt.json") or {}) if merged else {}
    if receipt.get("inventory") == inventory["fingerprint"]:
        state = receipt["status"]
    elif all(row["state"] == "COMPLETED" and row["terminal"] == row["expected"] for row in shards):
        state = "AWAITING_STRICT_MERGE"
    else:
        state = "UNRESOLVED"
    return {"campaign": run_id, "state": state, "shards": shards}
