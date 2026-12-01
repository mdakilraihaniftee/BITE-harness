"""Course Phase 2 controlled performance experiments and raw trial records."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import random
import shutil
import statistics
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
from pathlib import Path

from .controller import OPTIMIZED_PLANNING as OPTIMIZED
from .controller import FURTHER_PLANNING
from .controller import PlanningConfig, choose_planning_backend, planning_costs
from .dag import graph_metrics, lower_bound
from .experiments import PERFORMANCE_SCENARIOS, SCENARIOS, benchmark_candidates, speculation
from .fixture import SIGN_TEXT, run_plan_fixture
from .montecarlo import AdaptiveRollouts, PlanEvaluator, heuristic_estimate
from .profiling import run_performance
from .scheduler import Scheduler
from .workloads import WORKLOADS, run_workload

SEED = 654


def _write(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def _stats(values):
    values = [x for x in values if x is not None]
    if not values:
        return {"mean": None, "sd": None, "median": None, "n": 0}
    return {"mean": statistics.fmean(values), "sd": statistics.stdev(values) if len(values) > 1 else None,
            "median": statistics.median(values), "n": len(values)}


def _affinity() -> list[int]:
    return sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else list(range(os.cpu_count() or 1))


def _fixture_groups(full: bool):
    ablations = [
        ("E5 original", "e5", {}),
        ("B1 Duration feedback", "e5", {"duration_feedback": True}),
        ("B2 + Measured gate", "e5", {"duration_feedback": True, "planning": {"planning_gate": "measured"}}),
        ("B3 + Adaptive", "e5", {"duration_feedback": True,
                                  "planning": {k: v for k, v in OPTIMIZED.items() if k != "calibrated_speculation"}}),
        ("E5 optimized", "e5", {"duration_feedback": True, "planning": OPTIMIZED}),
        ("B5 + Guidance", "e5", {"duration_feedback": True, "planning": {**OPTIMIZED, "plan_guidance": True}}),
    ]
    modes = [("OFF", "off", {}), ("E0", "e0", {}), ("E1", "e1", {}), ("E2", "e2", {}),
             ("E3", "e3", {}), ("E4", "e4", {}), *ablations]
    for workers in (1, 2, 3, 4) if full else (1, 4):
        yield "fallback", workers, "adaptive", modes if full else [
            modes[0], modes[5], ablations[0], ablations[2], ablations[3], ablations[4]]
    for workload in ("parallel", "chain", "fallback", "single"):
        conditions = [("A Individual, sequential", "e0", {"legacy": True}),
                      ("B Plan, sequential", "e3", {"plan_dispatch": "e0"}),
                      ("C Plan, parallel", "e3", {"plan_dispatch": "e2"})]
        for _, _, settings in conditions:
            settings.update(model_delay=0.05, planning={"heuristic_alternatives": False})
        yield workload, 1, "matched", conditions
    yield "parallel", 1, "release", [
        ("Independent OCR slow", "e3", {"ocr_delay": 0.20, "planning": {"heuristic_alternatives": False}})]
    if full:
        yield "fallback", 4, "worker-capacity", [
            (f"Active {active}", "e5", {"active_workers": active, "planning": OPTIMIZED}) for active in (1, 2, 3, 4)]


def _fixtures(out: Path, trials: int, full: bool, conditions=None):
    raw, groups = [], []
    randomizer = random.Random(SEED)
    for workload, workers, regime, variants in _fixture_groups(full) if conditions is None else conditions:
        print(f"FIXTURE {regime} {workload}, {workers} worker(s)", flush=True)
        group_raw = []
        for trial in range(trials):
            ordered = list(variants)
            randomizer.shuffle(ordered)
            for order, (label, policy, settings) in enumerate(ordered):
                run_id = f"{regime}_{workload}_w{workers}_t{trial}_{order}"
                options = {"tool_delay": 0.04, "readable": workload in ("single", "declared_single"), "rollouts": 400}
                runtime, builder, outcome, events = run_plan_fixture(
                    out / "runs", workers=workers, plan=workload, policy=policy, run_id=run_id, **(options | settings))
                final = json.loads((runtime.run_dir / "final_result.json").read_text())
                p = run_performance(events)
                plans = [plan for actor in final.get("planning", {}).values() for plan in actor["plans"]]
                operations = [r["tool"] for r in builder.log]
                worker_counts = [len(policy.requests) for aid, policy in builder.policies.items() if aid != "coordinator"]
                model = p["activity"]["model_request"]
                tool = p["activity"]["tool"]
                predictions = [e["payload"] for e in events if e["event_type"] in (
                    "PLAN_EVALUATION_STARTED", "PLAN_EVALUATION_COMPLETED", "PLAN_EVALUATION_SKIPPED")]
                committed = {e["payload"].get("invocation_id") for e in events
                             if e["event_type"] in ("TOOL_CALL_COMPLETED", "TOOL_CALL_FAILED")}
                wasted = sum(bool((e["payload"].get("metadata") or {}).get("speculative")) and
                             (e["payload"].get("metadata") or {}).get("logical_request_id") not in committed
                             for e in events if e["event_type"] == "SCHEDULER_TASK_FINISHED" and
                             e["payload"].get("start_time") is not None)
                tool_intervals = [e["payload"] for e in events if e["event_type"] == "SCHEDULER_TASK_FINISHED"]
                release = p["tool_path"]["dependency_release"]
                indexed = {r["task_id"]: r for r in tool_intervals}
                crop_delays = [r["enqueue_time"] - indexed[parent]["backend_finish_time"]
                               for r in tool_intervals if r["operation"] == "Zoom_In_Tool" and "enqueue_time" in r
                               for parent in r.get("metadata", {}).get("published_prerequisite_tasks", [])
                               if parent in indexed and "backend_finish_time" in indexed[parent]]
                row = {"variant": label, "workload": workload, "workers": workers, "regime": regime, "trial": trial,
                       "order": order, "run_id": run_id, "evidence": "FIXTURE", "policy": policy, "settings": settings,
                       "answer_ready": p["answer_ready_seconds"], "resource_drained": p["resource_drained_seconds"],
                       "model_requests": p["model_requests"], "worker_model_requests": sum(worker_counts),
                       "tool_calls": len(operations), "tool_operations": sorted(operations),
                       "model_busy": model["busy_seconds"], "tool_busy": tool["busy_seconds"],
                       "planning": p["activity"]["planning"]["busy_seconds"], "speculative_waste": wasted,
                       "tool_span": max((r["end"] for r in builder.log), default=0) - min(
                           (r["start"] for r in builder.log), default=0),
                       "budget_used": final["budgets"]["global"]["tool_calls"]["used"],
                       "completion": outcome["extra_records"]["status"] == "COMPLETED",
                       "correct": outcome["prediction"] == SIGN_TEXT, "performance": p, "planning_events": predictions,
                       "model_queue": sum(builder.model_waits), "release_max": release["max"],
                       "crop_release": statistics.fmean(crop_delays) if crop_delays else None,
                       "early_crops": sum(r.get("metadata", {}).get("dependency_release_kind") == "validated_coordinates"
                                          for r in tool_intervals),
                       "setup": sum(plan["decision"].get("execution", {}).get("setup_seconds", 0) for plan in plans),
                       "tool_intervals": tool_intervals,
                       "plan_count": len(plans), "answer": outcome["prediction"],
                       "effective": runtime.effective_config}
                group_raw.append(row)
        if regime.startswith(("matched", "readiness", "fastpath")):
            expected = {(tuple(r["tool_operations"]), r["answer"], r["budget_used"]) for r in group_raw}
            if len(expected) != 1 or not all(r["correct"] for r in group_raw):
                raise ValueError(f"Protocol variants diverged for {workload}: {expected}")
        raw.extend(group_raw)
        for label, _, _ in variants:
            selected = [r for r in group_raw if r["variant"] == label]
            metrics = ("answer_ready", "resource_drained", "model_requests", "worker_model_requests", "tool_calls",
                       "planning", "model_busy", "tool_busy", "tool_span", "speculative_waste", "budget_used",
                       "completion", "correct", "model_queue", "release_max", "crop_release", "early_crops", "setup")
            groups.append({"variant": label, "workers": workers, "workload": workload, "regime": regime,
                           "metrics": {key: _stats([r[key] for r in selected]) for key in metrics},
                           "run_ids": [r["run_id"] for r in selected]})
        _write(out / "fixture.json", {"trials": raw, "groups": groups})
    return {"trials": raw, "groups": groups}


def _continuation_groups(full: bool, section: str):
    if section in ("continuation", "integrated"):
        for workload, slow_ocr in (("parallel", .2), ("fallback", None)):
            for workers in (1, 4):
                yield workload, workers, "integrated", [
                    (label, "e5", {"original_ocr_delay": slow_ocr, "model_delay": .05,
                     "duration_feedback": bool(flags), "planning": {**flags, "heuristic_alternatives": False}})
                    for label, flags in (("E5 original", {}), ("E5 optimized", OPTIMIZED), ("E5 further", FURTHER_PLANNING))]
    if section in ("continuation", "readiness"):
        for delay in (0, .05, .1, .2, .5) if full else (0, .2, .5):
            yield "parallel", 1, f"readiness-{delay:g}", [
                (label, "e5", {"original_ocr_delay": delay, "planning": {
                    **OPTIMIZED, "heuristic_alternatives": False, "dependency_ready": early}})
                for label, early in (("Ordered", False), ("Dependency ready", True))]
    if section in ("continuation", "fastpath"):
        for workload in ("declared_single", "chain", "parallel", "fallback"):
            yield workload, 1, "fastpath", [
                (label, "e5", {"tool_delay": 0, "planning": {
                    **OPTIMIZED, "heuristic_alternatives": False, "structural_fast_paths": fast}})
                for label, fast in (("Current path", False), ("Structural fast paths", True))]
    if section in ("continuation", "crossover"):
        modes = [("OFF", "off", {}), ("E4", "e4", {}), ("E5 original", "e5", {}),
                 ("E5 optimized", "e5", OPTIMIZED), ("E5 further", "e5", FURTHER_PLANNING)]
        for workers in (1, 4):
            for delay in (0, .05, .2, .5, 1.0) if full else (0, .05, .2):
                if workers == 4 and delay > .2:
                    continue
                yield "fallback", workers, f"crossover-{delay:g}", [
                    (label, policy, {"model_delay": delay, "planning": flags, "duration_feedback": bool(flags)})
                    for label, policy, flags in modes]
        for capacity in (1, 2):
            yield "parallel", 4, f"capacity-{capacity}", [
                (label, policy, {"model_delay": .05, "tool_delay": .1, "model_capacity": capacity,
                                "capacities": {"cpu": capacity},
                                "planning": {**flags, "heuristic_alternatives": False}, "duration_feedback": bool(flags)})
                for label, policy, flags in modes]
        for workload in ("parallel", "chain", "fallback", "single"):
            for delay in ((0, .05, .2) if full else (.05, .2)):
                yield workload, 1, f"matched-{delay:g}", [
                    (label, policy, {"model_delay": delay, "plan_dispatch": dispatch,
                                     "planning": {"heuristic_alternatives": False}})
                    for label, policy, dispatch in (("A Individual", "e0", "e0"), ("B Serial plan", "e4", "e0"),
                                                     ("C Parallel plan", "e4", "e2"))] if workload != "fallback" else [
                    (label, policy, {"model_delay": delay, "plan_dispatch": dispatch,
                                     "planning": {"heuristic_alternatives": False}})
                    for label, policy, dispatch in (("A Individual", "e0", "e0"), ("B Serial plan", "e3", "e0"),
                                                     ("C Parallel plan", "e3", "e2"))]
    if section == "continuation":
        yield "fallback", 4, "allocation", [
            (f"active {active} / process {processes}", "e5", {"active_workers": active, "model_capacity": 2,
                "planning_processes": processes, "model_delay": .05, "planning": FURTHER_PLANNING})
            for active, processes in ((1, 0), (2, 0), (2, 2), (4, 2), (4, 4))]


def _planning_stress(full: bool):
    candidates = benchmark_candidates()
    cases = []
    for warm in (False, True):
        for actors in (1, 2, 4):
            for ms in ((5, 30, 50, 100, 200) if full else (5, 30, 100)):
                with PlanEvaluator(2, batch_size=48) as pool:
                    if warm:
                        pool.start()
                    def attempt(index):
                        actor = index % actors
                        if index >= actors:
                            time.sleep(min(.02, ms / 4000))
                        result = pool.evaluate(candidates, 4000, SEED + index, ms / 1000, bounded=True)
                        return {"actor": actor, "decision_seconds": result.wall_seconds, "stop": result.stop_reason,
                                "detached": result.residual_batches, "cancelled": result.cancelled_batches,
                                "retained_futures": len(pool._residual), "overrun": max(0, result.wall_seconds - ms / 1000)}
                    began = time.perf_counter()
                    with ThreadPoolExecutor(max_workers=actors) as threads:
                        attempts = list(threads.map(attempt, range(32 if full else 8)))
                    residual = pool.drain_residual()
                    followup = pool.evaluate(candidates, 64, SEED, bounded=True)
                    cases.append({"actors": actors, "nominal_ms": ms, "warm": warm, "attempts": attempts,
                                  "elapsed_through_drain": time.perf_counter() - began - followup.wall_seconds,
                                  "residual": residual, "useful_followup_seconds": followup.wall_seconds})
    return cases


def _adaptive_ablation(full: bool):
    candidates = benchmark_candidates()
    spec = candidates[0][0]
    fixed = {**spec, "actions": {key: {**action, "p_ok": 1.0, "duration": ("fixed", 1.0)}
                                 for key, action in spec["actions"].items()}}
    rows = []
    for name, options in (("full slate", candidates), ("two options", candidates[:2]),
                          ("tie control", [candidates[0], candidates[0]]),
                          ("clear deterministic winner", [(fixed, ()), (fixed, (1,))])):
        for processes in (0, 2):
            with PlanEvaluator(processes, batch_size=64) as pool:
                if processes:
                    pool.start()
                score = lambda e: e.latency_mean + .25 * e.cost_mean  # noqa: E731
                reference = list(map(score, pool.evaluate(options, 4000, SEED).estimates))
                for index in range(5 if full else 2):
                    for adaptive in ((False, True) if index % 2 == 0 else (True, False)):
                        result = pool.evaluate(options, 1000, SEED + index, bounded=True,
                                               adaptive=AdaptiveRollouts() if adaptive else None)
                        winner = min(result.estimates, key=score).candidate
                        rows.append({"case": name, "processes": processes, "adaptive": adaptive, "trial": index,
                                     "seconds": result.wall_seconds, "cpu_seconds": result.cpu_seconds,
                                     "rollouts": result.estimates[0].rollouts, "timing": result.timing,
                                     "winner": winner, "agreement": reference[winner] == min(reference),
                                     "regret": reference[winner] - min(reference)})
    return rows


def _amortization(trials):
    name = "M_misestimated"
    tasks, caps = WORKLOADS[name]()
    calibration = run_workload(name, "e0", 1)
    by_operation = {}
    for row in calibration["records"]:
        by_operation.setdefault((row["resource_pool"], row["operation"]), []).append(
            row["backend_finish_time"] - row["backend_start_time"])
    priors = {key: statistics.median(samples) for key, samples in by_operation.items()}
    rows = []
    for mode, feedback, estimates in (("declared", False, None), ("passive", True, None),
                                     ("reused", False, priors), ("per_run", False, priors)):
        cumulative = calibration["makespan"] if mode == "reused" else 0.0
        with Scheduler(policy="e2", workers=4, capacities=caps, duration_feedback=feedback) as scheduler:
            for trial in range(trials):
                charge = 0.0
                if mode == "per_run":
                    fresh = run_workload(name, "e0", 1)
                    charge = fresh["makespan"]
                    measured = {}
                    for r in fresh["records"]:
                        measured.setdefault((r["resource_pool"], r["operation"]), []).append(
                            r["backend_finish_time"] - r["backend_start_time"])
                    estimates = {key: statistics.median(samples) for key, samples in measured.items()}
                instance = [replace(t, task_id=f"{trial}.{t.task_id}",
                                    dependency_ids=tuple(f"{trial}.{d}" for d in t.dependency_ids),
                                    estimated_cost=(estimates or {}).get((t.resource_type, t.operation), t.estimated_cost))
                            for t in tasks]
                began = time.perf_counter()
                ids = scheduler.submit(instance)
                if not scheduler.wait(ids, timeout=30):
                    raise TimeoutError("calibration fixture did not drain")
                seconds = time.perf_counter() - began
                cumulative += seconds + charge
                rows.append({"mode": mode, "trial": trial, "seconds": seconds, "calibration": charge,
                             "cumulative": cumulative})
    return {"rows": rows, "reusable_calibration_seconds": calibration["makespan"]}


def _planner(full: bool, repeats: int):
    candidates = benchmark_candidates()
    sizes = (50, 250, 1000, 5000, 10000, 50000) if full else (50, 250, 1000, 5000)
    capacity = min(4, len(_affinity()))
    def evaluation_row(method, result, **extra):
        details = asdict(result)
        details["estimates"] = [e.to_dict() for e in result.estimates if e.rollouts]
        return {"method": method, **details, **extra}

    rows, deadlines, selection = [], [], []
    with PlanEvaluator(capacity) as pool, PlanEvaluator(0) as sequential:
        cold_start = pool.start()
        for size in sizes:
            for trial in range(repeats):
                pair = {}
                backends = (sequential, pool) if trial % 2 == 0 else (pool, sequential)
                for backend in backends:
                    result = backend.evaluate(candidates, size, SEED + trial)
                    pair[backend.processes] = result
                    rows.append(evaluation_row("fixed", result, trial=trial, rollouts=size))
                if capacity and [e.to_dict() for e in pair[0].estimates] != [e.to_dict() for e in pair[capacity].estimates]:
                    raise ValueError("Fixed estimates differ across process counts")
        reference = sequential.evaluate(candidates, sizes[-1], SEED)
        ref_scores = [e.latency_mean + .25 * e.cost_mean for e in reference.estimates]
        for size in sizes:
            for gate in ("auto", "measured"):
                config = PlanningConfig.for_mode("e5", rollouts=size, planning_gate=gate, planning_time_budget=0.5)
                costs = planning_costs(config)
                for available in (PlanEvaluator(capacity), pool):
                    began = time.perf_counter()
                    backend, terms = choose_planning_backend(candidates, config, available, costs)
                    estimates = []
                    if backend == "heuristic":
                        scores = [t + .25 * calls for t, calls in (heuristic_estimate(s, o) for s, o in candidates)]
                    else:
                        chosen = available if backend == "parallel" else sequential
                        if chosen is None:
                            raise ValueError("Selected unavailable planning backend")
                        result = chosen.evaluate(candidates, size, SEED, config.planning_time_budget,
                                                 bounded=gate == "measured")
                        estimates = result.estimates
                        scores = [e.latency_mean + .25 * e.cost_mean for e in estimates] if estimates and estimates[0].rollouts else [
                            t + .25 * calls for t, calls in (heuristic_estimate(s, o) for s, o in candidates)]
                    idx = min(range(len(scores)), key=scores.__getitem__)
                    selection.append({"gate": gate, "size": size, "backend": backend, "decision_seconds": time.perf_counter() - began,
                                      "terms": terms, "winner": idx, "regret": ref_scores[idx] - min(ref_scores),
                                      "common_rollouts": estimates[0].rollouts if estimates else 0})
                    if available is not pool:
                        available.shutdown()
        adaptive = sequential.evaluate(candidates, sizes[-1], SEED, adaptive=AdaptiveRollouts())
        adaptive_row = evaluation_row("adaptive", adaptive, rollouts=sizes[-1])
        adaptive_winner = min(adaptive.estimates, key=lambda e: e.latency_mean + .25 * e.cost_mean).candidate
        adaptive_row.update(winner=adaptive_winner, regret=ref_scores[adaptive_winner] - min(ref_scores),
                            reference_wall_seconds=reference.wall_seconds)
    for budget in (0.005, 0.03, 0.10):
        for trial in range(repeats):
            for method in ("original", "bounded"):
                with PlanEvaluator(capacity, batch_size=64) as evaluator:
                    result = evaluator.evaluate(candidates, 10_000, SEED + trial, budget, bounded=method == "bounded")
                    residual = evaluator.drain_residual()
                deadlines.append(evaluation_row(method, result, trial=trial, budget=budget, residual=residual,
                                                overrun=max(0.0, result.wall_seconds - budget)))
    return {"evidence": "SYNTHETIC", "capacity": capacity, "cold_start_seconds": cold_start, "seed": SEED,
            "crossover": rows, "deadlines": deadlines, "selection": selection, "adaptive": adaptive_row}


def _runtime(trials: int):
    workloads = ("A_independent", "B_chain", "C_mixed", "D_contention", "M_misestimated")
    rows = []
    for name in workloads:
        tasks, caps = WORKLOADS[name]()
        reference = run_workload(name, "e0", 1)
        measured = {r["task_id"]: r["backend_finish_time"] - r["backend_start_time"] for r in reference["records"]}
        metrics = graph_metrics(tasks, durations=measured)
        cases = [(1, None), (4, None)]
        if name == "D_contention":
            cases.extend((4, {"gpu": c}) for c in (2, 4))
        for workers, override in cases:
            capacities = caps | (override or {})
            for trial in range(trials):
                row = run_workload(name, "e2", workers, capacities_override=override)
                row.update(evidence="SYNTHETIC", trial=trial, configured_capacities=capacities, duration_estimates="declared",
                           resource_bound=lower_bound(metrics, capacities, workers),
                           work=metrics["T1"], span=metrics["Tinf"], sequential=reference["makespan"])
                rows.append(row)
        if name == "M_misestimated":
            calibration: dict[tuple[str, str], list[float]] = {}
            for task in tasks:
                calibration.setdefault((task.resource_type, task.operation), []).append(measured[task.task_id])
            priors = {key: statistics.median(samples) for key, samples in calibration.items()}
            for trial in range(trials):
                row = run_workload(name, "e2", 4, duration_estimates=priors)
                row.update(evidence="SYNTHETIC", trial=trial, configured_capacities=caps,
                           resource_bound=lower_bound(metrics, caps, 4), work=metrics["T1"], span=metrics["Tinf"],
                           sequential=reference["makespan"], duration_estimates="independent calibration",
                           calibration_seconds=reference["makespan"])
                rows.append(row)
    return rows


def _source_identity() -> tuple[str | None, dict[str, str]]:
    root = Path(__file__).resolve().parents[2]
    head = None
    paths = []
    if shutil.which("git"):
        checkout = subprocess.run(["git", "rev-parse", "--show-toplevel", "HEAD"], cwd=root,
                                  capture_output=True, text=True)
        if checkout.returncode == 0:
            checkout_path, commit = checkout.stdout.splitlines()
            if Path(checkout_path) == root:
                head = commit
                proc = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                                      cwd=root, capture_output=True, text=True, check=True)
                paths = [root / p for p in set(proc.stdout.split("\0")) - {""}]
    if not paths:
        included = ("configs", "examples", "openvlharness", "scripts")
        paths = [p for directory in included for p in (root / directory).rglob("*")
                 if p.suffix not in (".pyc", ".pyo") and not any(part.startswith(".") for part in p.relative_to(root).parts)]
    files = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(paths) if p.is_file() and not p.is_symlink()}
    return head, files


def run(out: Path, *, full: bool, section: str) -> dict:
    out.mkdir(parents=True, exist_ok=False)
    head, files = _source_identity()
    trials = 5 if full else 2
    manifest = {"source_sha256": files, "head": head, "tier": "full" if full else "quick",
                "section": section, "trials": trials, "seed": SEED, "python": platform.python_version(),
                "cpu_affinity": _affinity(), "platform": platform.platform(),
                "optimized": {"planning": OPTIMIZED, "duration_feedback": True}, "fresh_real_workloads": 0}
    _write(out / "manifest.json", manifest)
    result = {"manifest": manifest}
    if section in ("continuation", "readiness", "fastpath", "crossover", "integrated"):
        repetitions = 10 if section in ("readiness", "fastpath", "integrated") and full else trials
        result["continuation"] = _fixtures(out, repetitions, full, _continuation_groups(full, section))
    if section in ("continuation", "stress"):
        print("SYNTHETIC bounded planning under sustained requests", flush=True)
        result["stress"] = _planning_stress(full)
    if section in ("continuation", "adaptive"):
        print("SYNTHETIC fixed versus adaptive evaluation and duration calibration", flush=True)
        result["adaptive_ablation"] = _adaptive_ablation(full)
        result["amortization"] = _amortization(10 if full else 3)
    if section in ("continuation", "uncertainty"):
        policies = [("S0", {"mode": "e3"}), ("S1", {"mode": "e4"}), ("S2 original", {"mode": "e5"}),
                    ("S2 calibrated", {"mode": "e5", "planning": {"calibrated_speculation": True}}),
                    ("S2 conservative", {"mode": "e5", "planning": {
                        "calibrated_speculation": True, "speculation_uncertainty": .25}})]
        print("SYNTHETIC paired outcome estimation error", flush=True)
        result["uncertainty"] = speculation(10 if full else 3, policies, processes=0, seed=SEED,
                                            scenarios=["A_speculation_helps", "B_speculation_wastes",
                                                       "C_limited_resources", "D_wrong_estimates", "E_small_budget"])
    if section in ("all", "planner"):
        print("SYNTHETIC planning crossover and deadlines", flush=True)
        result["planner"] = _planner(full, trials)
        _write(out / "planner.json", result["planner"])
    if section in ("all", "fixture"):
        result["fixture"] = _fixtures(out, trials, full)
    if section in ("all", "runtime"):
        print("SYNTHETIC fixed DAGs and contention", flush=True)
        result["runtime"] = _runtime(trials)
    if section in ("all", "speculation"):
        print("SYNTHETIC paired speculation and budget cases", flush=True)
        policies = [("S0", {"mode": "e3"}), ("S1", {"mode": "e4"}), ("S2 original", {"mode": "e5"}),
                    ("S2 calibrated", {"mode": "e5", "planning": {"calibrated_speculation": True}})]
        result["speculation"] = speculation(trials, policies, processes=0, seed=SEED,
                                            scenarios=list(SCENARIOS | PERFORMANCE_SCENARIOS))
        if full:
            result["budgets"] = speculation(trials, policies, processes=0, seed=SEED,
                                             scenarios=["E_small_budget"], budgets=[3, 4, 5, 8, 12])
    _write(out / "results.json", result)
    return result
