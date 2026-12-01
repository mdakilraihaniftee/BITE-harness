"""Recorded benchmark results -> normalized comparison tables and figures.

One source of truth for the Studio's comparison view (``/api/parsec/experiments``),
``scripts/parsec.py figures``, and the course report. Only fixed files under the
results directory are read; nothing is executed. Every experiment carries its
evidence level: REAL, FIXTURE, or SYNTHETIC. Rows inside one experiment share a
workload (paired); different experiments are never mixed in one table.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _load(path: Path) -> Any:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def _first(base: Path, *candidates: str) -> tuple[Path | None, Any]:
    for rel in candidates:
        # Submission folders use experiment names. Older local recordings
        # retain their layout and remain readable.
        paths = [rel.split("/", 1)[1], rel] if rel.startswith(("phase2/", "phase3/")) else [rel]
        for name in paths:
            data = _load(base / name)
            if data is not None:
                return base / name, data
    return None, None


def _relative(source) -> str:
    """Show sources relative to the results directory (never an absolute home path)."""
    path = Path(str(source))
    for anchor in ("results", "parsec_vl"):
        if anchor in path.parts:
            return "/".join(path.parts[path.parts.index(anchor):])
    return path.name


def _variant_label(label: str) -> str:
    return label.replace(" (Phase 2)", "").replace(" (Phase 3 default)", " (default)")


def _experiment(eid, title, evidence, description, source, metrics, labels, units, rows, primary=None, notes=None, higher=None):
    return {"id": eid, "title": title, "evidence": evidence, "description": description, "source": _relative(source),
            "metrics": metrics, "metric_labels": labels, "units": units, "primary_metric": primary or metrics[0],
            "higher_is_better": higher or [], "rows": rows, "notes": notes or []}


def load_comparisons(base: str | Path = "outputs/parsec_vl") -> list[dict[str, Any]]:
    base = Path(base)
    out: list[dict[str, Any]] = []

    path, performance = _first(base, "results.json")
    continuation = performance.get("continuation") if isinstance(performance, dict) else None
    if isinstance(continuation, dict):
        groups = continuation.get("groups", [])
        raw = {r["run_id"]: r for r in continuation.get("trials", [])}
        metrics = ["answer_ready", "resource_drained", "model_requests", "tool_calls", "planning",
                   "speculative_waste", "correct"]
        labels = dict(zip(metrics, ("Answer ready", "Resources drained", "Model requests", "Physical tool calls",
                                    "Planning busy", "Unused speculative calls", "Exact answer rate")))
        for regime, workers in sorted({(r["regime"], r["workers"]) for r in groups
                                       if r["regime"].startswith(("crossover-", "readiness-"))}):
            selected = [r for r in groups if (r["regime"], r["workers"]) == (regime, workers)]
            experiments = [raw.get(run) for group in selected for run in group["run_ids"]]
            if not experiments or any(row is None for row in experiments):
                continue
            def signature(row):
                cfg = row["effective"]
                settings = row["settings"]
                return (row["workload"], row["workers"], cfg["budgets"], cfg["communication_enabled"],
                        cfg["optional_worker_memory_enabled"], cfg["max_concurrent_workers"],
                        cfg["peer_communication_enabled"], settings.get("model_delay"),
                        settings.get("original_ocr_delay"), settings.get("tool_delay"), settings.get("capacities"))
            if any(signature(row) != signature(experiments[0]) for row in experiments):
                continue
            out.append(_experiment(
                f"continuation_{regime}_{workers}", f"{regime.replace('-', ' ')} s, {workers} worker(s)",
                "FIXTURE", "Matched fixture inputs and resource settings. OFF uses individual decisions. Policy can alter the trajectory.",
                path, metrics, labels, {k: "s" for k in ("answer_ready", "resource_drained", "planning")},
                [{"label": r["variant"], "values": {m: r["metrics"][m]["mean"] for m in metrics},
                  "sd": {"answer_ready": r["metrics"]["answer_ready"]["sd"]}} for r in selected]))
        reference = Path(__file__).resolve().parents[2] / "results" / "reference"
        if base.resolve() != reference.resolve():
            out.extend(load_comparisons(reference))
    if isinstance(performance, dict) and isinstance(performance.get("fixture"), dict):
        groups = performance["fixture"].get("groups", [])
        raw = {r["run_id"]: r for r in performance["fixture"].get("trials", [])}
        keys = ["answer_ready", "resource_drained", "model_requests", "planning", "tool_calls",
                "speculative_waste", "budget_used", "completion", "correct"]
        labels = dict(zip(keys, ["Answer ready", "Resources drained", "Model requests", "Planning busy",
                                 "Physical tool calls", "Unused speculative calls", "Tool budget used",
                                 "Completion rate", "Exact sign answer rate"]))
        units = {k: "s" for k in ("answer_ready", "resource_drained", "planning")}
        for workers in sorted({r["workers"] for r in groups if r["regime"] == "adaptive"}):
            matched = [r for r in groups if r["workers"] == workers and r["regime"] == "adaptive"
                       and r["workload"] == "fallback" and r["variant"] in ("E5 original", "E5 optimized")]
            if len(matched) != 2 or any(r["metrics"]["answer_ready"]["mean"] is None for r in matched):
                continue
            paired = [[raw.get(run) for run in row["run_ids"]] for row in matched]
            if not paired[0] or len(paired[0]) != len(paired[1]) or any(r is None for pair in paired for r in pair):
                continue

            def conditions(row):
                config = row["effective"]
                return (row["trial"], row["evidence"], row["workload"], config["num_workers"],
                        config["max_concurrent_workers"], config["optional_worker_memory_enabled"],
                        config["communication_enabled"], config["peer_communication_enabled"],
                        config["execution_mode"], config["budgets"], config["tool_scheduler"]["workers"],
                        config["tool_scheduler"]["service_capacity"])

            if any(
                conditions(a) != conditions(b)
                for a, b in zip(*(sorted(pair, key=lambda r: r["trial"]) for pair in paired))
            ):
                continue
            rows = [{"label": r["variant"], "values": {k: r["metrics"][k]["mean"] for k in keys},
                     "sd": {"answer_ready": r["metrics"]["answer_ready"]["sd"]}} for r in matched]
            out.append(_experiment(
                f"performance_fallback_{workers}", f"Baseline and optimized E5, {workers} worker(s)", "FIXTURE",
                "Same sign scene, team size and budgets. Planning and speculation policies can change the tool trajectory.",
                path, keys, labels, units, rows, higher=["completion", "correct"]))
        reference = Path(__file__).resolve().parents[2] / "results" / "reference"
        if base.resolve() != reference.resolve():
            out.extend(load_comparisons(reference))

    # FIXTURE: whole multi-agent runs, OFF and E0-E5 (adaptive: E3-E5 use the plan protocol).
    path, data = _first(base, "phase3/whole/variants.json")
    if data:
        for n in sorted({r["workers"] for r in data["rows"]}):
            rows = [{"label": _variant_label(r["variant"]), "values": {"wall": r["wall_mean"], "planning": r["planning_seconds_mean"],
                                                       "pool": r["pool_startup_seconds_mean"], "calls": r["tool_calls_mean"],
                                                       "spec": r["speculative_calls_mean"]}, "sd": {"wall": r["wall_sd"]}}
                    for r in data["rows"] if r["workers"] == n]
            out.append(_experiment(f"whole_harness_n{n}", f"Whole harness, {n} worker(s): OFF and E0–E5", "FIXTURE",
                                   "Coordinator + workers on the sign task (scripted model, real agent loop and capabilities, injected tool "
                                   "latency). OFF/E0–E2 use the original one-call protocol; E3–E5 use declared action plans, so they change "
                                   "the decision protocol, not only the schedule.", path,
                                   ["wall", "planning", "pool", "calls", "spec"],
                                   {"wall": "Run wall time", "planning": "Planning time", "pool": "Pool start-up", "calls": "Tool calls",
                                    "spec": "Speculative calls"}, {"wall": "s", "planning": "s", "pool": "s"}, rows,
                                   notes=[data.get("label", "")]))

    # FIXTURE: planning overhead variants (eager / lazy / shared / sequential / heuristic / gate).
    path, data = _first(base, "phase3/overhead/variants.json")
    if data:
        for n in sorted({r["workers"] for r in data["rows"]}):
            rows = [{"label": _variant_label(r["variant"]), "values": {"wall": r["wall_mean"], "first": r["wall_first"], "rest": r["wall_rest_mean"],
                                                       "planning": r["planning_seconds_mean"], "pool": r["pool_startup_seconds_mean"],
                                                       "pool_runs": r["runs_with_pool_start"]}, "sd": {"wall": r["wall_sd"]}}
                    for r in data["rows"] if r["workers"] == n]
            out.append(_experiment(f"planning_overhead_n{n}", f"Planning overhead, {n} worker(s)", "FIXTURE",
                                   "Same sign task and plan; only the planner's pool lifecycle and overhead gate change. "
                                   "'shared' keeps one warm pool across consecutive runs (first run cold, rest warm).", path,
                                   ["wall", "first", "rest", "planning", "pool", "pool_runs"],
                                   {"wall": "Run wall (mean)", "first": "First run", "rest": "Later runs (mean)", "planning": "Planning time",
                                    "pool": "Pool start-up", "pool_runs": "Runs that started a pool"},
                                   {"wall": "s", "first": "s", "rest": "s", "planning": "s", "pool": "s"}, rows))

    # FIXTURE: resource contention (scheduler slots, tool-pool capacity).
    path, data = _first(base, "phase3/contention/variants.json")
    if data:
        for n in sorted({r["workers"] for r in data["rows"]}):
            rows = [{"label": _variant_label(r["variant"]), "values": {"wall": r["wall_mean"], "calls": r["tool_calls_mean"],
                                                       "spec": r["speculative_calls_mean"]}, "sd": {"wall": r["wall_sd"]}}
                    for r in data["rows"] if r["workers"] == n]
            out.append(_experiment(f"contention_n{n}", f"Resource contention, {n} worker(s)", "FIXTURE",
                                   "Same sign task; scheduler slots and the tool pool's capacity change. Fewer slots or a capacity-1 "
                                   "pool serialize the workers' tool calls.", path, ["wall", "calls", "spec"],
                                   {"wall": "Run wall time", "calls": "Tool calls", "spec": "Speculative calls"}, {"wall": "s"}, rows))

    # FIXTURE: one declared plan, dispatched by E0/E1/E2 (fixed workload).
    path, data = _first(base, "phase3/actions/actions.json", "phase2/actions/actions.json")
    if data:
        rows = [{"label": r["policy"], "values": {"span": r["tool_span_mean"], "speedup": r["speedup_vs_first"],
                                                  "wall": r["answer_wall_mean"], "overlaps": r["overlapping_pairs_mean"]},
                 "sd": {"span": r["tool_span_sd"]}} for r in data["rows"]]
        out.append(_experiment("fixed_plan", "Same declared plan: E0 vs E1 vs E2", "FIXTURE",
                               "OCR(original) ∥ Grounding → Zoom → OCR(crop) in the real agent loop with real capabilities and a "
                               "scripted model; identical plan and outcomes in every mode (fixed workload).", path,
                               ["span", "speedup", "wall", "overlaps"],
                               {"span": "Tool span", "speedup": "Speedup vs E0", "wall": "Answer wall", "overlaps": "Overlapping tool pairs"},
                               {"span": "s", "wall": "s"}, rows, higher=["speedup", "overlaps"]))

    # SYNTHETIC: scheduler workloads at 4 workers.
    path, data = _first(base, "phase3/bench/bench_summary.json", "bench/bench_summary.json")
    if data:
        for workload in sorted({r["workload"] for r in data["rows"]}):
            rows = [{"label": f"{r['policy'].upper()} ({r['workers']} worker{'s' if r['workers'] > 1 else ''})",
                     "values": {"makespan": r["makespan_mean"], "speedup": r["speedup_vs_e0"], "efficiency": r["efficiency"],
                                "lb": r["T_LB"], "ratio": r["observed_over_LB"]}, "sd": {"makespan": r["makespan_sd"]}}
                    for r in data["rows"] if r["workload"] == workload and r["workers"] in (1, 4)]
            out.append(_experiment(f"bench_{workload}", f"Scheduler workload {workload}", "SYNTHETIC",
                                   ("Pure-Python CPU-bound work on threads (negative control); same work for every policy."
                                    if workload == "X_cpu_bound" else
                                    "Sleep-based tasks with declared durations (waiting work, not CPU work); same DAG for every policy."),
                                   path, ["makespan", "speedup", "efficiency", "lb", "ratio"],
                                   {"makespan": "Makespan", "speedup": "Speedup vs E0", "efficiency": "Efficiency", "lb": "Lower bound T_LB",
                                    "ratio": "Makespan / T_LB"}, {"makespan": "s", "lb": "s"}, rows, higher=["speedup", "efficiency"]))

    # SYNTHETIC: multicore Monte Carlo.
    path, data = _first(base, "phase3/planning/multicore.json", "phase2/planning/multicore.json")
    if data:
        rows = [{"label": "in-process" if r["processes"] == 0 else f"{r['processes']} processes",
                 "values": {"wall": r["wall_mean"], "speedup": r["speedup_vs_1_process"], "efficiency": r["efficiency"],
                            "cpu": r["cpu_utilization"], "cold": r["cold_start_seconds"]}, "sd": {"wall": r["wall_sd"]}}
                for r in data["rows"]]
        out.append(_experiment("multicore_mc", "Monte Carlo planning: CPU processes", "SYNTHETIC",
                               f"{data['candidates']} candidate plans × {data['rollouts_per_candidate']} rollouts, identical estimates for every "
                               "process count; warm pool (cold start reported separately).", path,
                               ["wall", "speedup", "efficiency", "cpu", "cold"],
                               {"wall": "Planning wall", "speedup": "Speedup vs 1 process", "efficiency": "Efficiency",
                                "cpu": "CPU utilization", "cold": "Cold start"}, {"wall": "s", "cold": "s"}, rows,
                               higher=["speedup", "efficiency", "cpu"]))

    # SYNTHETIC: speculation scenarios.
    path, data = _first(base, "phase3/speculation/speculation.json", "phase2/speculation/speculation.json")
    if data:
        for scenario in dict.fromkeys(r["scenario"] for r in data["rows"]):
            rows = [{"label": r["policy"], "values": {"latency": r["latency_mean"], "calls": r["tool_calls_mean"],
                                                      "wasted": r["wasted_calls_mean"], "completion": r["completion_rate"],
                                                      "queue": r["necessary_queue_wait_mean"]}, "sd": {"latency": r["latency_sd"]}}
                    for r in data["rows"] if r["scenario"] == scenario]
            about = next(r["about"] for r in data["rows"] if r["scenario"] == scenario)
            out.append(_experiment(f"spec_{scenario}", f"Speculation: {scenario}", "SYNTHETIC",
                                   f"{about}. Same per-trial outcomes for every policy (common random numbers).", path,
                                   ["latency", "calls", "wasted", "completion", "queue"],
                                   {"latency": "Decision latency", "calls": "Tool calls", "wasted": "Wasted calls",
                                    "completion": "Completion rate", "queue": "Necessary queue wait"},
                                   {"latency": "s", "queue": "s"}, rows, higher=["completion"]))

    # REAL: bundled tool-service measurements are available in a clean checkout,
    # even when the original model-run recordings are absent.
    path, data = _first(base, "probe/probe.json")
    if data:
        for tool, result in data["results"].items():
            rows = [{"label": f"{level} concurrent requests",
                     "values": {"throughput": row["throughput_per_s"], "relative": row["throughput_vs_1"],
                                "latency": row["latency_median"], "failures": len(row["failures"])}}
                    for level, row in sorted(result["levels"].items(), key=lambda item: int(item[0]))]
            out.append(_experiment(f"real_tool_{tool}", f"Real tool service: {tool}", "REAL",
                                   "Recorded requests to real tool services at different client concurrencies. "
                                   "These measure service throughput, not model accuracy or whole-run speedup.", path,
                                   ["throughput", "relative", "latency", "failures"],
                                   {"throughput": "Throughput", "relative": "Throughput vs baseline", "latency": "Median latency",
                                    "failures": "Failed requests"}, {"throughput": "requests/s", "latency": "s"}, rows,
                                   notes=[data.get("measurement", "")], higher=["throughput", "relative"]))

    # REAL: small real runs (different trajectories: not a paired speedup comparison).
    real = []
    for rel, label in (("phase2/real_runs/real_row25_e2", "E2 (legacy protocol)"), ("phase2/real_runs/real_row25_e5", "E5 (plan tool offered)"),
                       ("phase2/real_runs/real_row25_e5_prompted", "E5 + plan prompt note")):
        final = _load(base / rel / "final_result.json")
        if final:
            real.append({"label": label, "values": {"calls": final["budgets"]["global"]["tool_calls"]["used"],
                                                    "plans": sum(v["stats"]["plans"] for v in (final.get("planning") or {}).values()),
                                                    "answer": final.get("final_answer")}})
    if real:
        out.append(_experiment("real_fsc147", "Real model, FSC-147 row 25 (2 workers)", "REAL",
                               "Qwen3-VL-8B with real tool services. Trajectories differ between runs, so wall-time differences are "
                               "not attributable to scheduling; the model never proposed a plan.", base / "phase2/real_runs",
                               ["calls", "plans", "answer"], {"calls": "Tool calls", "plans": "Plans proposed", "answer": "Final answer"},
                               {}, real, notes=["Reference answer for this row: 38 (all runs answered 46)."]))
    return out


def performance_report(result: dict, out: Path) -> None:
    """Render a short report and publication figures from measured performance records."""
    import statistics

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figures = out / "figures"
    figures.mkdir(exist_ok=True)
    lines = ["# PARSEC-VL Course Phase 2", "",
             f"Controlled {result['manifest']['tier']} tier, seed {result['manifest']['seed']}.", ""]

    def save(fig, filename):
        fig.savefig(figures / f"{filename}.png", dpi=200, bbox_inches="tight")
        plt.close(fig)
        lines.extend([f"![{filename.replace('_', ' ')}](figures/{filename}.png)", ""])

    def bars(filename, labels, values, *, title, ylabel, errors=None, legend=False):
        fig, ax = plt.subplots(figsize=(max(6, len(labels) * .8), 3.6), layout="constrained")
        width = .75 / len(values)
        for i, (key, ys) in enumerate(values.items()):
            offsets = [x + width * (i - (len(values) - 1) / 2) for x in range(len(labels))]
            ax.bar(offsets, ys, width, label=key, yerr=errors.get(key) if errors else None,
                   capsize=3 if errors else 0)
        ax.set(xticks=range(len(labels)), xticklabels=labels, title=title, ylabel=ylabel)
        ax.tick_params(axis="x", labelrotation=20 if len(labels) > 3 else 0)
        ax.grid(axis="y", alpha=.25)
        ax.set_axisbelow(True)
        if legend or len(values) > 1:
            ax.legend()
        save(fig, filename)

    fixture = result.get("fixture", {})
    groups = fixture.get("groups", [])
    if groups:
        lines.extend(["## FIXTURE matched protocol and integrated policy results", "",
                      "| Workload | Condition | Team size | Answer s (mean ± SD) | Drain s | Model requests | Physical calls | Correct |",
                      "|---|---|---:|---:|---:|---:|---:|---:|"])
        for r in groups:
            m = {k: s["mean"] for k, s in r["metrics"].items()}
            sd = r["metrics"]["answer_ready"]["sd"]
            ready = f"{m['answer_ready']:.3f} ± {sd:.3f}" if sd is not None else f"{m['answer_ready']:.3f}"
            lines.append(f"| {r['workload']} | {r['variant']} | {r['workers']} | {ready} | "
                         f"{m['resource_drained']:.3f} | {m['model_requests']:.1f} | {m['tool_calls']:.1f} | {m['correct']:.0%} |")
        lines.append("")
        modes = ("E5 original", "E5 optimized")
        integrated = {(r["workers"], r["variant"]): r for r in groups if r["regime"] == "adaptive"}
        teams = sorted({n for n, mode in integrated if mode in modes})
        bars("end_to_end", teams,
             {mode: [integrated[n, mode]["metrics"]["answer_ready"]["mean"] for n in teams] for mode in modes},
             title="FIXTURE · Answer-ready latency by team size", ylabel="Seconds",
             errors={mode: [integrated[n, mode]["metrics"]["answer_ready"]["sd"] or 0 for n in teams] for mode in modes})
        fig, ax = plt.subplots(figsize=(6, 3.6), layout="constrained")
        for mode in modes:
            ax.plot(teams, [integrated[n, mode]["metrics"]["resource_drained"]["mean"] for n in teams],
                    marker="o", label=mode)
        ax.set(xticks=teams, xlabel="Logical workers", ylabel="Seconds", title="FIXTURE · Resource-drained latency")
        ax.legend()
        ax.grid(alpha=.25)
        save(fig, "multi_agent_scaling")
        protocol = [r for r in groups if r["regime"] == "matched"]
        if protocol:
            matched = {(r["workload"], r["variant"][0]): r["metrics"] for r in protocol}
            names = list(dict.fromkeys(r["workload"] for r in protocol))
            bars("model_requests", names, {c: [matched[n, c]["model_requests"]["mean"] for n in names] for c in "ABC"},
                 title="FIXTURE · Same tools and answer, three decision protocols", ylabel="Model requests")
            bars("model_request_latency", names, {c: [matched[n, c]["model_busy"]["mean"] for n in names] for c in "ABC"},
                 title="FIXTURE · Busy time with scripted model delay", ylabel="Seconds")
        ablation = [r for (n, _), r in integrated.items() if n == max(teams)]
        bars("ablation", [r["variant"] for r in ablation],
             {"Answer ready": [r["metrics"]["answer_ready"]["mean"] for r in ablation]},
             title="FIXTURE · Whole-harness configurations", ylabel="Seconds")
        paths = {mode: [r["performance"]["tool_path"]["span_seconds"] for r in fixture["trials"]
                        if r["variant"] == mode and r["workers"] == 1 and r["performance"]["tool_path"]["span_seconds"] is not None]
                 for mode in modes}
        if all(paths.values()):
            bars("critical_path", list(modes), {"Recorded tool path": [statistics.fmean(paths[m]) for m in modes],
                                                "Total tool busy": [integrated[1, m]["metrics"]["tool_busy"]["mean"] for m in modes],
                                                "Model request busy": [integrated[1, m]["metrics"]["model_busy"]["mean"] for m in modes],
                                                "Planning busy": [integrated[1, m]["metrics"]["planning"]["mean"] for m in modes]},
                 title="FIXTURE · Recorded tool path and overlapping activity", ylabel="Seconds")
            lines += ["The tool path uses recorded dependency edges. Model, planning and tool busy times can overlap. "
                      "Full causal links for an end-to-end critical-path breakdown are unavailable.", ""]

    planner = result.get("planner")
    if planner:
        lines += ["## SYNTHETIC Monte Carlo crossover, adaptive sampling and deadlines", ""]
        crossover = planner["crossover"]
        sizes = sorted({r["rollouts"] for r in crossover})
        fig, ax = plt.subplots(figsize=(6, 4), layout="constrained")
        for p in sorted({r["processes"] for r in crossover}):
            ax.loglog(sizes, [statistics.median(r["wall_seconds"] for r in crossover if r["rollouts"] == size
                                              and r["processes"] == p) for size in sizes],
                      marker="o", label=f"{p} warm processes" if p else "In process")
        ax.set(xlabel="Rollouts per candidate", ylabel="Median seconds", title="SYNTHETIC · Identical Monte Carlo rollouts")
        ax.legend()
        ax.grid(alpha=.25, which="both")
        save(fig, "crossover")
        deadlines = planner["deadlines"]
        budgets = sorted({r["budget"] for r in deadlines})
        bars("deadlines", [f"{b * 1000:g}" for b in budgets],
             {m: [1000 * statistics.median(r["overrun"] for r in deadlines if r["budget"] == b and r["method"] == m)
                  for b in budgets] for m in ("original", "bounded")},
             title="SYNTHETIC · Cold planning deadline overrun", ylabel="Median overrun (ms)")
        lines += ["The horizontal labels are planning budgets in milliseconds.", ""]
        selections = planner["selection"]
        fig, ax = plt.subplots(figsize=(6, 3.6), layout="constrained")
        for i, (gate, warm) in enumerate((g, w) for g in ("auto", "measured") for w in (False, True)):
            points = [r for r in selections if r["gate"] == gate and r["terms"]["pool_warm"] == warm]
            code = {"heuristic": 0, "sequential": 1, "parallel": 2}
            ax.scatter([r["size"] * (1 + i * .06) for r in points], [code[r["backend"]] for r in points],
                       label=f"{gate} / {'warm' if warm else 'cold'}")
        ax.set(xscale="log", xlabel="Rollouts per candidate (slight offsets for readability)",
               yticks=[0, 1, 2], yticklabels=["Heuristic", "In process", "Pool"],
               title="SYNTHETIC · Planning backend decisions")
        ax.legend()
        save(fig, "backend_selection")

    specs = result.get("speculation")
    if specs:
        lines += ["## SYNTHETIC speculation and budget tradeoffs", ""]
        fig, ax = plt.subplots(figsize=(6, 4), layout="constrained")
        for policy in dict.fromkeys(r["policy"] for r in specs["rows"]):
            points = [r for r in specs["rows"] if r["policy"] == policy]
            ax.scatter([r["wasted_calls_mean"] for r in points], [r["latency_mean"] for r in points], label=policy)
        ax.set(xlabel="Mean unused physical calls", ylabel="Mean decision latency (s)",
               title="SYNTHETIC · Speculation latency and waste")
        ax.legend()
        save(fig, "speculation_waste")
    if result.get("budgets"):
        fig, ax = plt.subplots(figsize=(6, 3.6), layout="constrained")
        rows = result["budgets"]["rows"]
        for policy in dict.fromkeys(r["policy"] for r in rows):
            selected = [r for r in rows if r["policy"] == policy]
            ax.plot([r["budget"] for r in selected], [r["completion_rate"] for r in selected], marker="o", label=policy)
        ax.set(xlabel="Global tool budget", ylabel="Operational completion rate", ylim=(-.05, 1.05),
               title="SYNTHETIC · Budget sensitivity")
        ax.legend()
        save(fig, "budget_sensitivity")

    runtime = result.get("runtime")
    if runtime:
        lines += ["## SYNTHETIC resource contention", ""]
        selected = [r for r in runtime if r["workload"] == "D_contention" and r["workers"] == 4]
        caps = sorted({r["configured_capacities"]["gpu"] for r in selected})
        times = [[r["makespan"] for r in selected if r["configured_capacities"]["gpu"] == c] for c in caps]
        fig, (ax, other) = plt.subplots(1, 2, figsize=(8, 3.5), layout="constrained")
        ax.plot(caps, [statistics.median(t) for t in times], marker="o")
        other.plot(caps, [statistics.median(len(selected[0]["records"]) / x for x in t) for t in times], marker="o")
        ax.set(ylabel="Median makespan (s)")
        other.set(ylabel="Median completed tasks/s")
        for axis in (ax, other):
            axis.set(xlabel="Capacity of emulated shared service", xticks=caps)
            axis.grid(alpha=.2)
        fig.suptitle("SYNTHETIC · Resource concurrency")
        save(fig, "resource_concurrency")
    continuation = result.get("continuation", {})
    newer = continuation.get("groups", [])
    if newer:
        lines += ["## FIXTURE continuation", "",
                  "| Case | Plan | Team | Arm | Trials | Answer s ± SD | Drain s | Physical calls | Correct |",
                  "|---|---|---:|---|---:|---:|---:|---:|---:|"]
        for row in newer:
            m = row["metrics"]
            lines.append(f"| {row['regime']} | {row['workload']} | {row['workers']} | {row['variant']} "
                         f"| {m['answer_ready']['n']} | {m['answer_ready']['mean']:.3f} ± {m['answer_ready']['sd'] or 0:.3f} "
                         f"| {m['resource_drained']['mean']:.3f} | {m['tool_calls']['mean']:.1f} | {m['correct']['mean']:.0%} |")
        lines.append("")
        ready = [r for r in newer if r["regime"].startswith("readiness-")]
        if ready:
            delays = sorted({float(r["regime"].split("-")[1]) for r in ready})
            lookup = {(float(r["regime"].split("-")[1]), r["variant"]): r["metrics"] for r in ready}
            bars("publication_delay", [f"{d * 1000:g} ms" for d in delays],
                 {label: [1000 * lookup[d, label]["crop_release"]["median"] for d in delays]
                  for label in ("Ordered", "Dependency ready")},
                 title="FIXTURE · Grounding finished to Zoom enqueued", ylabel="Median wait (ms)")
            chosen = max(delays)
            fig, axes = plt.subplots(2, 1, figsize=(8, 5), sharex=True, layout="constrained")
            for ax, label in zip(axes, ("Ordered", "Dependency ready")):
                trace = next(r for r in continuation["trials"] if r["regime"] == f"readiness-{chosen:g}" and r["variant"] == label)
                tasks = trace["tool_intervals"]
                zero = min(t["backend_start_time"] for t in tasks)
                for i, task in enumerate(tasks):
                    ax.barh(i, task["backend_finish_time"] - task["backend_start_time"],
                            left=task["backend_start_time"] - zero)
                ax.set(yticks=range(len(tasks)), yticklabels=[t["metadata"]["action_id"] for t in tasks], title=label)
            axes[-1].set_xlabel("Seconds since first tool start")
            fig.suptitle("FIXTURE · Actual operation intervals")
            save(fig, "publication_timelines")
        fast = [r for r in newer if r["regime"] == "fastpath"]
        if fast:
            names = list(dict.fromkeys(r["workload"] for r in fast))
            values = {(r["workload"], r["variant"]): r["metrics"]["setup"]["median"] for r in fast}
            bars("structural_setup", names, {arm: [1000 * values[n, arm] for n in names]
                                            for arm in ("Current path", "Structural fast paths")},
                 title="FIXTURE · Controller setup", ylabel="Median milliseconds")
        cross = [r for r in newer if r["regime"].startswith("crossover-")]
        if cross:
            fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
            for ax, workers in zip(axes, (1, 4)):
                selected = [r for r in cross if r["workers"] == workers]
                for label in dict.fromkeys(r["variant"] for r in selected):
                    series = sorted((float(r["regime"].split("-")[1]), r["metrics"]["answer_ready"])
                                    for r in selected if r["variant"] == label)
                    ax.errorbar([x for x, _ in series], [m["mean"] for _, m in series],
                                yerr=[m["sd"] or 0 for _, m in series], marker="o", label=label)
                ax.set(title=f"{workers} worker(s)", xlabel="Injected model delay (s)", ylabel="Answer-ready seconds")
                ax.grid(alpha=.2)
            axes[0].legend()
            fig.suptitle("FIXTURE · Model-delay crossover")
            save(fig, "model_delay_crossover")
        integrated = [r for r in newer if r["regime"] == "integrated"]
        if integrated:
            cases = list(dict.fromkeys((r["workload"], r["workers"]) for r in integrated))
            arms = list(dict.fromkeys(r["variant"] for r in integrated))
            values = {(r["variant"], r["workload"], r["workers"]): r["metrics"]["answer_ready"] for r in integrated}
            bars("integrated_profiles", [f"{w} / {n} worker(s)" for w, n in cases],
                 {arm: [values[arm, w, n]["mean"] for w, n in cases] for arm in arms},
                 errors={arm: [values[arm, w, n]["sd"] or 0 for w, n in cases] for arm in arms},
                 title="FIXTURE · Integrated E5 profiles", ylabel="Mean answer-ready seconds")
        for prefix, filename in (("capacity-", "service_capacity"), ("allocation", "fixed_team_allocation")):
            selected = [r for r in newer if r["regime"].startswith(prefix)]
            if selected:
                bars(filename, [f"{r['regime']}\n{r['variant']}" for r in selected],
                     {"Answer ready": [r["metrics"]["answer_ready"]["mean"] for r in selected]},
                     title=f"FIXTURE · {filename.replace('_', ' ')}", ylabel="Seconds")

    if result.get("stress"):
        data = result["stress"]
        fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
        for warm in (False, True):
            rows = [r for r in data if r["warm"] == warm and r["actors"] == 4]
            label = "Warm" if warm else "Cold"
            left.plot([r["nominal_ms"] for r in rows],
                      [max(a["overrun"] for a in r["attempts"]) * 1000 for r in rows], marker="o", label=label)
            right.plot([r["nominal_ms"] for r in rows], [r["residual"]["cpu_seconds"] for r in rows], marker="o", label=label)
        left.set(ylabel="Maximum overshoot (ms)")
        right.set(ylabel="Residual process CPU seconds")
        for ax in (left, right):
            ax.set(xlabel="Decision budget (ms)")
            ax.legend()
        fig.suptitle("SYNTHETIC · Four actors, shared two-process evaluator")
        save(fig, "planning_stress")
    if result.get("adaptive_ablation"):
        data = result["adaptive_ablation"]
        labels = list(dict.fromkeys(f"{r['case']} / {r['processes']}p" for r in data))
        bars("adaptive_ablation", labels,
             {label: [statistics.median(r["seconds"] for r in data
                       if r["adaptive"] == adaptive and f"{r['case']} / {r['processes']}p" == key) for key in labels]
              for label, adaptive in (("Fixed", False), ("Adaptive", True))},
             title="SYNTHETIC · Matched rollout protocol", ylabel="Median seconds")
        rows = result["amortization"]["rows"]
        fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
        for mode in dict.fromkeys(r["mode"] for r in rows):
            group = [r for r in rows if r["mode"] == mode]
            ax.plot([r["trial"] + 1 for r in group], [r["cumulative"] for r in group], label=mode)
        ax.set(title="SYNTHETIC · Duration estimate calibration cost", xlabel="Repeated DAGs", ylabel="Total seconds")
        ax.legend()
        save(fig, "duration_amortization")
    if result.get("uncertainty"):
        rows = result["uncertainty"]["rows"]
        fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
        for label in dict.fromkeys(r["policy"] for r in rows):
            group = [r for r in rows if r["policy"] == label]
            ax.scatter([r["wasted_calls_mean"] for r in group], [r["latency_mean"] for r in group], label=label)
        ax.set(title="SYNTHETIC · Speculation under outcome error", xlabel="Mean wasted calls", ylabel="Mean seconds")
        ax.legend()
        save(fig, "speculation_uncertainty")
    lines += ["## REAL evidence", "", "Fresh inference was outside this controlled experiment. "
              "An empirical real-task answer-quality versus latency figure is unavailable.", ""]
    (out / "REPORT.md").write_text("\n".join(lines))


# ---- figures --------------------------------------------------------------------------------


def make_figures(base: str | Path, out: str | Path) -> list[str]:
    """Course figures from recorded results (matplotlib, Agg backend). Returns written paths."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    base, out = Path(base), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    style = {"E0": "#6b7280", "E1": "#2563eb", "E2": "#059669"}

    def save(fig, name):
        fig.tight_layout(rect=getattr(fig, "layout_rect", (0, 0, 1, 1)))
        path = out / name
        fig.savefig(path, dpi=150)
        plt.close(fig)
        written.append(str(path))

    _, bench = _first(base, "phase3/bench/bench_summary.json", "bench/bench_summary.json")
    _, scaling = _first(base, "phase3/scaling/bench_summary.json", "scaling/bench_summary.json")
    if scaling:
        rows = [r for r in scaling["rows"] if r["policy"] == "e1"]
        p = [r["workers"] for r in rows]
        fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
        axes[0].plot(p, [r["speedup_vs_e0"] for r in rows], "o-", label="measured (E1)")
        axes[0].plot(p, p, "--", color="#9ca3af", label="ideal")
        axes[0].set(xlabel="scheduler workers p", ylabel="speedup S(p)", title="SYNTHETIC: 32 independent waits")
        axes[0].legend()
        axes[1].plot(p, [r["efficiency"] for r in rows], "o-")
        axes[1].set(xlabel="scheduler workers p", ylabel="efficiency E(p)", ylim=(0, 1.1), title="Parallel efficiency")
        save(fig, "fig1_speedup_efficiency.png")
    if bench:
        workloads = [w for w in ["A_independent", "B_chain", "C_mixed", "D_contention", "M_misestimated", "V_visual_pipeline", "X_cpu_bound"]
                     if any(r["workload"] == w for r in bench["rows"])]
        fig, ax = plt.subplots(figsize=(10, 3.8))
        width = 0.26
        for k, policy in enumerate(["e0", "e1", "e2"]):
            vals = []
            for w in workloads:
                row = next((r for r in bench["rows"] if r["workload"] == w and r["policy"] == policy and r["workers"] == (1 if policy == "e0" else 4)), None)
                base_row = next((r for r in bench["rows"] if r["workload"] == w and r["policy"] == "e0"), None)
                vals.append(row["makespan_mean"] / base_row["makespan_mean"] if row and base_row else 0)
            ax.bar([i + (k - 1) * width for i in range(len(workloads))], vals, width, label=policy.upper(), color=style[policy.upper()])
        ax.axhline(1.0, color="#111827", lw=0.8)
        ax.set_xticks(range(len(workloads)), [w.replace("_", "\n", 1) for w in workloads], fontsize=8)
        ax.set(ylabel="makespan / E0 makespan", title="SYNTHETIC: scheduler policy vs makespan (4 workers; lower is better)")
        ax.legend()
        save(fig, "fig2_policy_makespan.png")
    _, multicore = _first(base, "phase3/planning/multicore.json", "phase2/planning/multicore.json")
    if multicore:
        rows = [r for r in multicore["rows"] if r["processes"] > 0]
        p = [r["processes"] for r in rows]
        fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
        axes[0].plot(p, [r["speedup_vs_1_process"] for r in rows], "o-", label="measured")
        axes[0].plot(p, p, "--", color="#9ca3af", label="ideal")
        axes[0].set(xlabel="CPU processes", ylabel="speedup vs 1 process", title="SYNTHETIC: Monte Carlo planning")
        axes[0].legend()
        axes[1].plot(p, [r["efficiency"] for r in rows], "o-", label="efficiency")
        axes[1].plot(p, [r["cpu_utilization"] for r in rows], "s--", label="CPU utilization")
        axes[1].set(xlabel="CPU processes", ylim=(0, 1.1), title=f"{multicore['candidates']}×{multicore['rollouts_per_candidate']} rollouts")
        axes[1].legend()
        save(fig, "fig3_montecarlo_scaling.png")
    _, quality = _first(base, "phase3/planning/decision_quality.json", "phase2/planning/decision_quality.json")
    if quality:
        fig, ax = plt.subplots(figsize=(7, 3.4))
        methods = list(dict.fromkeys(r["method"] for r in quality["rows"]))
        budgets = sorted({r["time_budget_s"] for r in quality["rows"] if r["time_budget_s"] > 0})
        styles = iter([("o", "-", 9), ("s", "--", 7), ("^", ":", 6), ("D", "-.", 5)])
        for method in methods:
            rows = [r for r in quality["rows"] if r["method"] == method]
            if method == "closed-form heuristic":
                ax.axhline(rows[0]["regret_mean"], ls="--", color="#9ca3af", label=method)
                continue
            marker, line, size = next(styles, ("o", "-", 5))  # distinct styles: identical results stay visible
            ax.plot([r["time_budget_s"] for r in rows], [r["regret_mean"] for r in rows], marker=marker, ls=line,
                    markersize=size, label=method)
        ax.set(xlabel="planning time budget (s)", ylabel="mean regret (synthetic score)", xticks=budgets,
               title="SYNTHETIC: planning usefulness vs time budget")
        ax.legend(fontsize=8)
        save(fig, "fig4_planning_budget.png")
    _, spec = _first(base, "phase3/speculation/speculation.json", "phase2/speculation/speculation.json")
    if spec:
        fig, ax = plt.subplots(figsize=(7.5, 4))
        markers = {"S0": "o", "S1 K=1": "s", "S1 K=2": "^", "S2": "D"}
        scenarios = list(dict.fromkeys(r["scenario"] for r in spec["rows"] if "budget_sweep" not in r.get("tag", "")))
        colors = ["#2563eb", "#dc2626", "#059669", "#d97706", "#7c3aed"]
        for i, scenario in enumerate(scenarios):
            for r in [r for r in spec["rows"] if r["scenario"] == scenario]:
                key = next((k for k in markers if r["policy"].startswith(k)), "S0")
                ax.scatter(r["wasted_calls_mean"], r["latency_mean"], marker=markers[key], color=colors[i % len(colors)], s=40)
            ax.scatter([], [], color=colors[i % len(colors)], label=scenario.split("_", 1)[1].replace("_", " "))
        for key, marker in markers.items():
            ax.scatter([], [], marker=marker, color="#374151", label=key)
        ax.set(xlabel="wasted (speculative, unused) tool calls per decision", ylabel="decision latency (s)",
               title="SYNTHETIC: speculation latency vs wasted work")
        ax.legend(fontsize=7, ncol=2)
        save(fig, "fig5_speculation_tradeoff.png")
    _, sweep = _first(base, "phase3/budget/speculation.json")
    if sweep:
        fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.4))
        for policy in dict.fromkeys(r["policy"] for r in sweep["rows"]):
            rows = sorted([r for r in sweep["rows"] if r["policy"] == policy], key=lambda r: r["budget"])
            axes[0].plot([r["budget"] for r in rows], [r["completion_rate"] for r in rows], "o-", label=policy)
            axes[1].plot([r["budget"] for r in rows], [r["latency_mean"] for r in rows], "o-", label=policy)
        axes[0].set(xlabel="global tool budget B", ylabel="completion rate", ylim=(0, 1.05), title="SYNTHETIC: budget sensitivity")
        axes[1].set(xlabel="global tool budget B", ylabel="decision latency (s)")
        axes[0].legend(fontsize=7)
        save(fig, "fig6_budget_sensitivity.png")
    _, whole = _first(base, "phase3/whole/variants.json")
    if whole:
        workers = sorted({r["workers"] for r in whole["rows"]})
        variants = list(dict.fromkeys(r["variant"] for r in whole["rows"]))
        fig, ax = plt.subplots(figsize=(10, 3.8))
        width = 0.8 / max(1, len(variants))
        for k, variant in enumerate(variants):
            rows = [next((r for r in whole["rows"] if r["workers"] == n and r["variant"] == variant), None) for n in workers]
            ax.bar([i + (k - len(variants) / 2 + 0.5) * width for i in range(len(workers))], [r["wall_mean"] if r else 0 for r in rows],
                   width, yerr=[r["wall_sd"] if r else 0 for r in rows], label=variant, capsize=2)
        ax.set_xticks(range(len(workers)), [f"{n} worker{'s' if n > 1 else ''}" for n in workers])
        ax.set(ylabel="run wall time (s)", title="FIXTURE: whole multi-agent runs (E3–E5 change the decision protocol)")
        ax.legend(fontsize=7, ncol=4, loc="upper left")
        ax.set_ylim(0, ax.get_ylim()[1] * 1.25)
        save(fig, "fig7_whole_harness.png")
    _, overhead = _first(base, "phase3/overhead/variants.json")
    if overhead:
        counts = sorted({r["workers"] for r in overhead["rows"]})
        fig, axes = plt.subplots(1, len(counts), figsize=(6.5 + 3.5 * len(counts), 4.2), sharey=True, squeeze=False)
        for ax, n in zip(axes[0], counts):
            rows = [r for r in overhead["rows"] if r["workers"] == n]
            labels = [_variant_label(r["variant"]) for r in rows]
            ax.barh(labels, [r["wall_mean"] for r in rows], xerr=[r["wall_sd"] for r in rows], color="#60a5fa",
                    label="run wall (mean ± sd)")
            ax.barh(labels, [r["pool_startup_seconds_mean"] for r in rows], color="#dc2626", label="pool start-up")
            ax.barh(labels, [r["planning_seconds_mean"] for r in rows], left=[r["pool_startup_seconds_mean"] for r in rows],
                    color="#f59e0b", label="planning time, summed over agents")
            off = next((r["wall_mean"] for r in rows if r["variant"].startswith("OFF")), None)
            if off:
                ax.axvline(off, color="#374151", ls=":", lw=1, label="OFF run wall")
            ax.set(xlabel="seconds", title=f"{n} agent{'s' if n > 1 else ''}")
            ax.tick_params(axis="y", labelsize=7)
        axes[0][0].invert_yaxis()
        handles, labels = axes[0][-1].get_legend_handles_labels()
        fig.legend(handles, labels, fontsize=8, loc="lower center", ncol=len(labels), frameon=False)
        fig.layout_rect = (0, 0.07, 1, 1)  # room for the shared legend below the panels
        fig.suptitle("FIXTURE: planning overhead (planning is summed over concurrent agents; it is not all on the critical path)",
                     fontsize=9)
        save(fig, "fig8_planning_overhead.png")
    return written
