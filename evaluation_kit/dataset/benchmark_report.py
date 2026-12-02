"""Coverage, quality, and runtime-behavior reports for frozen benchmark suites.

Every number is computed from recorded artifacts: the suite manifest and per-example
states, each run's events/final result/budgets, and the official evaluator summaries.
Figures are labelled REAL (recorded model and tool executions). Quality numbers are
subset diagnostics on the selected rows, never reproductions of the paper's Table 1.
"""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .benchmark_catalog import BENCHMARKS, DOMAINS
from .benchmark_evaluation import final_runs
from .benchmark_runs import SEARCH_TOOLS, _read, _write, load_status, suite_dir

CAPABILITY = {
    "Visual_Grounding_Tool": "Grounding", "OCR_Tool": "OCR", "Zoom_In_Tool": "Zoom", "Depth_Estimation_Tool": "Depth",
    "Camera_Trajectory_Tool": "Camera trajectory", "Text_Search_Tool": "Text search", "Image_Search_Tool": "Image search",
    "Webpage_Visit_Tool": "Webpage visit", "Python_Coding_Agent_Tool": "Coding", "Execute_Action_Plan": "Action plan",
}
CAPABILITY_ORDER = ["Grounding", "OCR", "Zoom", "Depth", "Camera trajectory", "Text search", "Image search",
                    "Webpage visit", "Coding"]
DOMAIN_ORDER = ["perception", "search", "vqa", "spatial"]
DOMAIN_COLORS = {"perception": "#257de0", "search": "#f47230", "vqa": "#00b894", "spatial": "#f2a600"}
PLAN_TOOL = "Execute_Action_Plan"
PLAN_EVENTS = ("PLAN_CANDIDATES_GENERATED", "PLAN_SELECTED", "PLAN_REJECTED", "PLAN_EXECUTION_COMPLETED",
               "PLAN_EVALUATION_COMPLETED", "PLAN_EVALUATION_SKIPPED", "REPLAN_TRIGGERED", "PLAN_DEPENDENCY_READY",
               "SPECULATIVE_TASK_ADMITTED", "SPECULATIVE_TASK_STARTED", "SPECULATIVE_RESULT_ADOPTED",
               "SPECULATIVE_TASK_PRUNED", "SPECULATIVE_TASK_CANCEL_REQUESTED")


def _events(run: Path) -> list[dict[str, Any]]:
    events = []
    try:
        with (run / "events.jsonl").open(encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    events.append(json.loads(line))
    except OSError:
        pass
    return events


def _intervals(events: list[dict[str, Any]]) -> list[tuple[float, float, str]]:
    """Physical tool execution intervals (seconds since run start).

    Scheduled runs (E0-E5) use the scheduler's own task records: public TOOL_CALL events
    follow the deterministic observation-commit order, and a dependency-ready action may be
    dispatched before any public start event. Runs without the scheduler (OFF) use the tool
    call events, which there coincide with execution.
    """
    from datetime import datetime

    def stamp(value):
        return datetime.fromisoformat(value).timestamp()

    if not events:
        return []
    origin = stamp(events[0]["timestamp"])
    spans = []
    for event in events:
        if event["event_type"] != "SCHEDULER_TASK_FINISHED":
            continue
        payload = event.get("payload") or {}
        if payload.get("operation") == PLAN_TOOL or payload.get("start_time") is None or payload.get("finish_time") is None:
            continue
        duration = payload["finish_time"] - payload["start_time"]
        begin = stamp(payload["start_wall"]) - origin if payload.get("start_wall") else None
        if begin is None:
            continue
        spans.append((begin, begin + duration, payload.get("operation") or "tool"))
    if spans:
        return spans
    started: dict[str, tuple[float, str]] = {}
    for event in events:
        key = (event.get("payload") or {}).get("invocation_id")
        # Execute_Action_Plan is a container for the plan's actions, not a physical tool call.
        if event["event_type"] == "TOOL_CALL_STARTED" and key and event.get("tool_name") != PLAN_TOOL:
            started[key] = (stamp(event["timestamp"]) - origin, event.get("tool_name") or "tool")
        elif event["event_type"] in ("TOOL_CALL_COMPLETED", "TOOL_CALL_FAILED") and key in started:
            begin, name = started.pop(key)
            spans.append((begin, stamp(event["timestamp"]) - origin, name))
    return spans


def _model_spans(events: list[dict[str, Any]]) -> list[tuple[float, float, str]]:
    from datetime import datetime

    if not events:
        return []
    origin = datetime.fromisoformat(events[0]["timestamp"]).timestamp()
    open_requests: dict[tuple[str, str], float] = {}
    spans = []
    for event in events:
        payload = event.get("payload") or {}
        key = (event.get("agent_id"), payload.get("request_id") or payload.get("model_request_id") or "")
        at = datetime.fromisoformat(event["timestamp"]).timestamp() - origin
        if event["event_type"] == "MODEL_REQUEST_STARTED":
            open_requests[key] = at
        elif event["event_type"] == "MODEL_RESPONSE_RECEIVED":
            begin = open_requests.pop(key, None)
            if begin is None and open_requests:
                candidates = [k for k in open_requests if k[0] == event.get("agent_id")]
                if candidates:
                    begin = open_requests.pop(candidates[0])
            if begin is not None:
                spans.append((begin, at, event.get("agent_id") or "agent"))
    return spans


def _overlap_pairs(spans: list[tuple[float, float, str]]) -> int:
    spans = sorted(spans)
    return sum(1 for i, a in enumerate(spans) for b in spans[i + 1:] if b[0] < a[1] - 1e-6)


def run_metrics(run: Path) -> dict[str, Any]:
    """Behavior of one recorded investigation, computed only from its artifacts."""
    from openvlharness.parsec_vl.profiling import profile_run

    task = _read(run / "inputs" / "dataset_task.json", {}) or {}
    final = _read(run / "final_result.json", {}) or {}
    state = _read(run / "run_state.json", {}) or {}
    budgets = _read(run / "budgets.json", {}) or {}
    events = _events(run)
    counts = Counter(event["event_type"] for event in events)
    # Completion (or failure) events exist for every dispatched call, including dependency-ready
    # actions that never emit a public start event; the plan container is excluded.
    started = [e for e in events if e["event_type"] in ("TOOL_CALL_COMPLETED", "TOOL_CALL_FAILED")
               and e.get("tool_name") != PLAN_TOOL]
    tools = Counter(CAPABILITY.get(e.get("tool_name"), e.get("tool_name") or "?") for e in started)
    spans = _intervals(events)
    try:
        profile = profile_run(run)
    except Exception as exc:  # noqa: BLE001 - profiling is optional for partial runs
        profile = {"error": f"{type(exc).__name__}: {exc}"}
    planning = final.get("planning") or {}
    stats = [entry.get("stats") or {} for entry in planning.values() if isinstance(entry, dict)]
    performance = final.get("performance") or {}
    used = {key: (value or {}).get("used") for key, value in (budgets.get("global") or {}).items()}
    worker_decisions = sum(1 for e in events if e["event_type"] == "MODEL_RESPONSE_PARSED"
                           and str(e.get("agent_id", "")).startswith("worker"))
    return {
        "run_id": run.name, "dataset": task.get("dataset"), "row_position": task.get("row_position"),
        "official_sample_id": task.get("dataset_index"), "domain": task.get("domain"), "task_type": task.get("task_type"),
        "answer_format": task.get("answer_format"), "image_count": task.get("image_count"),
        "status": state.get("status"), "final_answer": final.get("final_answer"),
        "failure_reason": final.get("failure_reason"),
        "workers": (final.get("execution_summary") or {}).get("workers") or len(final.get("worker_results") or []),
        "answer_ready_seconds": performance.get("answer_ready_seconds"),
        "resource_drained_seconds": performance.get("resource_drained_seconds"),
        "model_requests": used.get("model_requests"), "model_request_events": counts["MODEL_REQUEST_STARTED"],
        "logical_tool_calls": sum(1 for e in events if e["event_type"] == "TOOL_CALL_REQUESTED" and e.get("tool_name") != PLAN_TOOL),
        "physical_tool_calls": len(started), "declared_plan_calls": sum(
            1 for e in events if e["event_type"] == "TOOL_CALL_REQUESTED" and e.get("tool_name") == PLAN_TOOL),
        "capabilities": dict(tools), "distinct_capabilities": len(tools),
        "search_calls": sum(1 for e in started if e.get("tool_name") in SEARCH_TOOLS),
        "eligible_worker_decisions": worker_decisions,
        "plan_proposals": sum(s.get("plans", 0) for s in stats), "valid_plans": sum(s.get("valid", 0) for s in stats),
        "invalid_plans": sum(s.get("invalid", 0) for s in stats),
        "no_independent_work_plans": sum(s.get("no_independent_work", 0) for s in stats),
        "plan_events": {name: counts[name] for name in PLAN_EVENTS if counts[name]},
        "executed_plans": counts["PLAN_EXECUTION_COMPLETED"],
        "speculative_admitted": counts["SPECULATIVE_TASK_ADMITTED"], "speculative_adopted": counts["SPECULATIVE_RESULT_ADOPTED"],
        "speculative_pruned": counts["SPECULATIVE_TASK_PRUNED"],
        "overlapping_tool_pairs": _overlap_pairs(spans),
        "peak_concurrent_tool_calls": profile.get("peak_concurrent_tool_calls"),
        "multi_call_turns": (profile.get("dependencies") or {}).get("multi_call_turns"),
        "turns_with_tools": (profile.get("dependencies") or {}).get("turns_with_tools"),
        "T1": (profile.get("dependencies") or {}).get("T1"), "Tinf": (profile.get("dependencies") or {}).get("Tinf_current"),
        "available_parallelism_ideal": (profile.get("dependencies") or {}).get("available_parallelism_ideal"),
        "tool_seconds": (profile.get("tool_calls") or {}).get("total"),
        "model_seconds": (profile.get("model_requests") or {}).get("total"),
        "scheduler_queue_wait_seconds": (profile.get("scheduler_queue_wait") or {}).get("total"),
        "planning_residual": performance.get("planning_residual"),
    }


def _mean(values):
    values = [v for v in values if isinstance(v, (int, float))]
    return round(statistics.fmean(values), 3) if values else None


def _stdev(values):
    values = [v for v in values if isinstance(v, (int, float))]
    return round(statistics.stdev(values), 3) if len(values) > 1 else None


def _summary_row(record: dict) -> bool:
    label = str(record.get("split", record.get("Split", record.get("Domain", "")))).lower()
    return label in {"overall", "none"} or "average" in label or label.startswith("overall")


def _flatten_metrics(metrics) -> tuple[dict[str, float], str]:
    """Normalize the evaluators' metric shapes into named numbers plus a scope note."""
    note = ""
    record: dict = {}
    if isinstance(metrics, list) and metrics:
        if all(isinstance(m, dict) and set(m) == {"0", "1"} for m in metrics):
            record = {str(m["0"]): m["1"] for m in metrics}
        else:
            record = next((m for m in metrics if _summary_row(m)), metrics[0])
            if "Domain" in record:
                note = "sampled-domain mean"
    elif isinstance(metrics, dict):
        if isinstance(metrics.get("total"), dict):
            record = dict(metrics["total"])
            judge = metrics.get("llm_judge")
            if isinstance(judge, dict) and isinstance(judge.get("total"), dict):
                record.update({f"judge_{k}": v for k, v in judge["total"].items()})
        else:
            record = metrics
    values = {str(k): float(v) for k, v in record.items()
              if isinstance(v, (int, float)) and not isinstance(v, bool) and k not in {"index"}}
    return values, note


def headline(dataset: str, summary: dict[str, Any] | None) -> str:
    """Compact official subset metrics string with their names (no cross-benchmark mixing)."""
    if not summary or summary.get("status") != "EVALUATED":
        return (summary or {}).get("status", "NOT_EVALUATED")
    values, note = _flatten_metrics(summary.get("metrics"))
    parts = [note] if note else []
    for key, value in list(values.items())[:6]:
        parts.append(f"{key}={value:.3g}")
    return ", ".join(parts) or "EVALUATED"


def collect(suite_ids: list[str]) -> dict[str, Any]:
    datasets: dict[str, dict[str, Any]] = {}
    runs: list[dict[str, Any]] = []
    for suite_id in suite_ids:
        directory = suite_dir(suite_id)
        manifest = _read(directory / "manifest.json")
        if manifest is None:
            raise ValueError(f"Suite {suite_id} not found")
        for name in manifest["datasets"]:
            selection = _read(directory / name / "selected_examples.json", {"examples": []})
            status = load_status(directory, name)
            states = [status["examples"].get(str(e["row_position"]), {}).get("state", "READY") for e in selection["examples"]]
            chosen, _missing = final_runs(directory, name)
            all_attempts = [a for item in status["examples"].values() for a in item.get("attempts", []) if a.get("run_id")]
            entry = datasets.setdefault(f"{suite_id}:{name}", {
                "suite_id": suite_id, "dataset": name, "selected": len(selection["examples"]),
                "selection": selection, "states": Counter(states),
                "attempted_runs": len({a["run_id"] for a in all_attempts}),
                "evaluation": _read(directory / name / "evaluation" / "summary.json"),
                "run_config": manifest["run_config"],
            })
            for run in chosen:
                metrics = run_metrics(run)
                metrics["suite_id"] = suite_id
                metrics["final_state"] = next(
                    (a["state"] for a in reversed(all_attempts) if a.get("run_id") == run.name and a.get("state") != "RUNNING"),
                    metrics["status"])
                runs.append(metrics)
                entry.setdefault("runs", []).append(metrics)
    return {"datasets": datasets, "runs": runs}


def _browser_manifest(directory: Path) -> dict[str, Any]:
    return _read(directory / "browser" / "browser-benchmark-report.json", {}) or {}


def coverage(data: dict[str, Any], directory: Path) -> list[dict[str, Any]]:
    browser = _browser_manifest(directory)
    verified = Counter(item["dataset"] for item in browser.get("runs", []) if item.get("passed"))
    previewed = Counter(item["dataset"] for item in browser.get("examples", []) if item.get("passed"))
    rows = []
    for key, entry in data["datasets"].items():
        name = entry["dataset"]
        spec = BENCHMARKS[name]
        evaluation = entry["evaluation"] or {}
        completed = entry["states"].get("COMPLETED", 0)
        blocked = sum(v for k, v in entry["states"].items() if k.startswith("BLOCKED"))
        failed = sum(entry["states"].get(k, 0) for k in ("FAILED", "TIMED_OUT", "BUDGET_EXHAUSTED"))
        not_run = entry["states"].get("READY", 0) + entry["states"].get("RUNNING", 0)
        status = ("COMPLETE" if completed + failed == entry["selected"] and evaluation.get("status") == "EVALUATED"
                  else "BLOCKED" if blocked else "IN_PROGRESS" if not_run else "NEEDS_EVALUATION")
        rows.append({
            "suite_id": entry["suite_id"], "dataset": name, "display_name": spec.display_name, "tier": spec.tier,
            "domain": spec.domain, "selected": entry["selected"], "prepared": entry["selected"],
            "real_runs_completed": completed, "failed_or_timed_out": failed, "blocked": blocked, "not_run": not_run,
            "evaluated_rows": evaluation.get("rows") if evaluation.get("status") == "EVALUATED" else 0,
            "evaluation_status": evaluation.get("status", "NOT_EVALUATED"),
            "studio_examples_verified": previewed.get(name, 0), "studio_runs_verified": verified.get(name, 0),
            "status": status,
        })
    return rows


def quality(data: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for entry in data["datasets"].values():
        name = entry["dataset"]
        spec = BENCHMARKS[name]
        runs = entry.get("runs", [])
        completed = [r for r in runs if r["status"] == "COMPLETED"]
        evaluation = entry["evaluation"] or {}
        rows.append({
            "suite_id": entry["suite_id"], "dataset": name, "display_name": spec.display_name, "domain": spec.domain,
            "distinct_examples": entry["selected"], "completed_investigations": len(completed),
            "official_metric": spec.official_metrics, "observed_subset_score": headline(name, evaluation),
            "judge": evaluation.get("judge_model") or "rule-based", "judge_matches_paper": evaluation.get("judge_matches_paper"),
            "mean_answer_ready_s": _mean(r["answer_ready_seconds"] for r in completed),
            "sd_answer_ready_s": _stdev(r["answer_ready_seconds"] for r in completed),
            "mean_model_requests": _mean(r["model_requests"] for r in runs),
            "mean_physical_tool_calls": _mean(r["physical_tool_calls"] for r in runs),
            "plan_proposals": sum(r["plan_proposals"] for r in runs),
            "executed_parallel_plans": sum(r["executed_plans"] for r in runs),
            "overlapping_tool_pairs": sum(r["overlapping_tool_pairs"] for r in runs),
            "speculation_admitted": sum(r["speculative_admitted"] for r in runs),
            "workers": sorted({r["workers"] for r in runs}),
            "evaluation_scope": evaluation.get("scope"),
        })
    return rows


def domains(data: dict[str, Any]) -> list[dict[str, Any]]:
    grouped = defaultdict(list)
    for run in data["runs"]:
        grouped[run["domain"]].append(run)
    rows = []
    for domain in DOMAIN_ORDER:
        runs = grouped.get(domain, [])
        if not runs:
            continue
        capabilities = Counter()
        for run in runs:
            capabilities.update(run["capabilities"])
        rows.append({
            "domain": domain, "label": DOMAINS[domain], "runs": len(runs),
            "completed": sum(r["status"] == "COMPLETED" for r in runs),
            "completion_rate": round(sum(r["status"] == "COMPLETED" for r in runs) / len(runs), 3),
            "mean_model_requests": _mean(r["model_requests"] for r in runs),
            "mean_logical_tool_calls": _mean(r["logical_tool_calls"] for r in runs),
            "mean_physical_tool_calls": _mean(r["physical_tool_calls"] for r in runs),
            "runs_without_tools": sum(r["physical_tool_calls"] == 0 for r in runs),
            "runs_with_2plus_capabilities": sum(r["distinct_capabilities"] >= 2 for r in runs),
            "multi_image_runs": sum((r["image_count"] or 0) > 1 for r in runs),
            "capabilities": dict(capabilities),
            "mean_model_seconds": _mean(r["model_seconds"] for r in runs),
            "mean_tool_seconds": _mean(r["tool_seconds"] for r in runs),
            "mean_answer_ready_s": _mean(r["answer_ready_seconds"] for r in runs if r["status"] == "COMPLETED"),
            "worker_decisions": sum(r["eligible_worker_decisions"] for r in runs),
            "plan_proposals": sum(r["plan_proposals"] for r in runs),
            "valid_plans": sum(r["valid_plans"] for r in runs),
            "invalid_plans": sum(r["invalid_plans"] for r in runs),
            "executed_plans": sum(r["executed_plans"] for r in runs),
            "plan_proposal_rate_per_run": round(sum(r["plan_proposals"] for r in runs) / len(runs), 3),
            "multi_call_turns": sum(r["multi_call_turns"] or 0 for r in runs),
            "turns_with_tools": sum(r["turns_with_tools"] or 0 for r in runs),
            "overlapping_tool_pairs": sum(r["overlapping_tool_pairs"] for r in runs),
            "max_peak_concurrent_tool_calls": max((r["peak_concurrent_tool_calls"] or 0) for r in runs),
            "speculative_admitted": sum(r["speculative_admitted"] for r in runs),
            "speculative_adopted": sum(r["speculative_adopted"] for r in runs),
            "speculative_pruned": sum(r["speculative_pruned"] for r in runs),
            "mean_scheduler_queue_wait_s": _mean(r["scheduler_queue_wait_seconds"] for r in runs),
            "search_calls": sum(r["search_calls"] for r in runs),
        })
    return rows


# ---------------------------------------------------------------------------- figures
def _figures(data, cover, qual, dom, out: Path, label: str) -> dict[str, str]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#666666", "axes.labelcolor": "#191919", "xtick.color": "#666666",
                         "ytick.color": "#666666", "axes.grid": True, "grid.color": "#efefef", "grid.linewidth": 0.8,
                         "axes.axisbelow": True})
    files: dict[str, str] = {}

    def save(fig, name, note):
        fig.text(0.01, 0.005, f"{label} · {note}", fontsize=7, color="#666666")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        path = out / f"{name}.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        files[name] = str(path)

    def bars(ax, labels, values, color, fmt="{:.0f}"):
        positions = range(len(labels))
        rects = ax.bar(positions, values, color=color, width=0.6, edgecolor="white", linewidth=1)
        for rect, value in zip(rects, values):
            if value is not None:
                ax.annotate(fmt.format(value), (rect.get_x() + rect.get_width() / 2, rect.get_height()),
                            ha="center", va="bottom", fontsize=7, color="#191919", xytext=(0, 2), textcoords="offset points")
        ax.set_xticks(list(positions), labels, rotation=0)

    # 1-2. Coverage and pipeline stages by domain.
    stages = [("selected", "Selected", "#257de0"), ("real_runs_completed", "Completed", "#f47230"),
              ("evaluated_rows", "Evaluated rows", "#00b894")]
    order = [d for d in DOMAIN_ORDER if any(r["domain"] == d for r in cover)]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    width = 0.26
    for index, (key, name, color) in enumerate(stages):
        values = [sum(r[key] or 0 for r in cover if r["domain"] == d) for d in order]
        positions = [i + (index - 1) * width for i in range(len(order))]
        rects = ax.bar(positions, values, width=width - 0.02, color=color, label=name)
        for rect, value in zip(rects, values):
            ax.annotate(str(value), (rect.get_x() + rect.get_width() / 2, value), ha="center", va="bottom", fontsize=7,
                        xytext=(0, 2), textcoords="offset points")
    ax.set_xticks(range(len(order)), [DOMAINS[d] for d in order])
    ax.set_ylabel("Examples")
    ax.set_title("Benchmark coverage by domain: selected, completed, evaluated")
    ax.legend(frameon=False, loc="upper right")
    save(fig, "01_coverage_by_domain", "all tiers in the suite")

    # 3. Capability distribution (sequential blue heatmap, numbers in cells).
    dom_order = [d["domain"] for d in dom]
    matrix = [[d["capabilities"].get(cap, 0) for d in dom] for cap in CAPABILITY_ORDER]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    peak = max([v for row in matrix for v in row] + [1])
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list("seq", ["#ffffff", "#cce3fd", "#6aabf1", "#257de0", "#0e3d7e"])
    ax.imshow(matrix, cmap=cmap, vmin=0, vmax=peak, aspect="auto")
    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            ax.text(j, i, str(value), ha="center", va="center", fontsize=8,
                    color="#ffffff" if value > peak * 0.55 else "#191919")
    ax.set_xticks(range(len(dom_order)), [DOMAINS[d] for d in dom_order], rotation=15, ha="right")
    ax.set_yticks(range(len(CAPABILITY_ORDER)), CAPABILITY_ORDER)
    ax.grid(False)
    ax.set_title("Physical tool calls by capability and domain (counts)")
    save(fig, "03_tool_capability_distribution", "Image search withheld (no public image host)")

    # 4-5, 8. Per-task-type strip plots with the mean marked.
    by_type = defaultdict(list)
    for run in data["runs"]:
        by_type[(run["domain"], run["task_type"])].append(run)
    keys = sorted(by_type, key=lambda k: (DOMAIN_ORDER.index(k[0]) if k[0] in DOMAIN_ORDER else 9, k[1]))

    def strip(metric, name, title, ylabel, only_completed=False):
        fig, ax = plt.subplots(figsize=(9, 3.8))
        for index, key in enumerate(keys):
            values = [r[metric] for r in by_type[key] if isinstance(r[metric], (int, float))
                      and (not only_completed or r["status"] == "COMPLETED")]
            if not values:
                continue
            jitter = [index + ((i % 7) - 3) * 0.04 for i in range(len(values))]
            ax.scatter(jitter, values, s=18, color=DOMAIN_COLORS.get(key[0], "#666666"), edgecolor="white", linewidth=0.6, zorder=3)
            mean = statistics.fmean(values)
            ax.hlines(mean, index - 0.3, index + 0.3, color="#191919", linewidth=2, zorder=4)
            ax.annotate(f"{mean:.1f}", (index + 0.32, mean), fontsize=7, va="center")
        ax.set_xticks(range(len(keys)), [k[1].replace("_", " ") for k in keys], rotation=25, ha="right")
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        handles = [plt.Line2D([], [], marker="o", linestyle="", color=DOMAIN_COLORS[d], label=DOMAINS[d]) for d in DOMAIN_ORDER
                   if any(k[0] == d for k in keys)]
        ax.legend(handles=handles, frameon=False, fontsize=7, loc="upper left")
        save(fig, name, "dots = runs, bar = mean")

    strip("model_requests", "04_model_requests_by_task", "Model requests per investigation by task type", "Model requests")
    strip("physical_tool_calls", "05_tool_calls_by_task", "Physical tool calls per investigation by task type", "Tool calls")
    strip("answer_ready_seconds", "08_answer_latency_by_task", "Answer-ready latency by task type (completed runs)",
          "Seconds", only_completed=True)

    # 6-7, 9. Plans, overlap, planning/speculation activity per domain.
    def domain_bars(series, name, title, ylabel, note):
        fig, ax = plt.subplots(figsize=(8, 3.4))
        width = 0.8 / len(series)
        colors = ["#257de0", "#f47230", "#00b894", "#f2a600"]
        for index, (key, legend) in enumerate(series):
            values = [d[key] for d in dom]
            positions = [i + (index - (len(series) - 1) / 2) * width for i in range(len(dom))]
            rects = ax.bar(positions, values, width=width - 0.02, color=colors[index], label=legend)
            for rect, value in zip(rects, values):
                ax.annotate(f"{value:g}", (rect.get_x() + rect.get_width() / 2, value), ha="center", va="bottom",
                            fontsize=7, xytext=(0, 2), textcoords="offset points")
        ax.set_xticks(range(len(dom)), [d["label"] for d in dom])
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        if len(series) > 1:
            ax.legend(frameon=False, fontsize=7)
        ax.set_ylim(bottom=0, top=max([d[k] for d in dom for k, _ in series] + [1]) * 1.25)
        save(fig, name, note)

    domain_bars([("plan_proposals", "Plans proposed"), ("valid_plans", "Valid plans"), ("executed_plans", "Plans executed")],
                "06_plan_adoption_by_domain", "Model-declared action plans by domain", "Plans",
                "plans are counted only when the model declared them")
    domain_bars([("multi_call_turns", "Multi-call turns"), ("overlapping_tool_pairs", "Overlapping tool pairs"),
                 ("max_peak_concurrent_tool_calls", "Peak concurrent tool calls")],
                "07_tool_overlap_by_domain", "Available and realized tool parallelism by domain", "Count",
                "overlap measured from recorded tool start/finish times")
    domain_bars([("speculative_admitted", "Speculative tasks admitted"), ("speculative_adopted", "Adopted"),
                 ("speculative_pruned", "Pruned")],
                "09_planning_speculation_by_domain", "Speculative execution activity by domain", "Tasks",
                "E5 further profile")

    # 10-11. Representative timelines (model requests and tool calls).
    def timeline(run_record, name, title):
        if run_record is None:
            return
        events = _events(suite_dir(run_record["suite_id"]) / "runs" / run_record["run_id"])
        model = _model_spans(events)
        tool = _intervals(events)
        fig, ax = plt.subplots(figsize=(9, 2.8))
        lanes = sorted({a for _, _, a in model}) + sorted({t for _, _, t in tool})
        for begin, end, agent in model:
            ax.barh(lanes.index(agent), end - begin, left=begin, height=0.5, color="#257de0")
        for begin, end, tool_name in tool:
            ax.barh(lanes.index(tool_name), max(end - begin, 0.05), left=begin, height=0.5, color="#f47230")
        ax.set_yticks(range(len(lanes)), [lane.replace("_Tool", "").replace("_", " ") for lane in lanes])
        ax.set_xlabel("Seconds since run start")
        ax.set_title(title)
        ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color="#257de0", label="Model request"),
                           plt.Rectangle((0, 0), 1, 1, color="#f47230", label="Tool call")], frameon=False, fontsize=7,
                  loc="lower right")
        save(fig, name, f"run {run_record['run_id']}")

    multi = [r for r in data["runs"] if (r["image_count"] or 0) > 1 and r["status"] == "COMPLETED" and r["physical_tool_calls"]]
    multi.sort(key=lambda r: (-r["physical_tool_calls"], r["run_id"]))
    timeline(multi[0] if multi else None, "10_multi_image_timeline", "Representative multi-image investigation timeline")
    search = [r for r in data["runs"] if r["search_calls"] and r["status"] == "COMPLETED"]
    search.sort(key=lambda r: (-r["search_calls"], r["run_id"]))
    timeline(search[0] if search else None, "11_search_investigation_timeline", "Representative search investigation timeline")

    # 12. Quality diagnostics: separate panels per metric family (never one mixed axis).
    families = {"Accuracy-type (%)": [], "Counting MAE": [], "Detection AP": []}
    for entry in data["datasets"].values():
        evaluation = entry["evaluation"] or {}
        if evaluation.get("status") != "EVALUATED":
            continue
        values = _numeric_metrics(evaluation.get("metrics"))
        name = f"{BENCHMARKS[entry['dataset']].display_name} (n={evaluation.get('rows')})"
        spec = BENCHMARKS[entry["dataset"]]
        mae = values.get("MAE", values.get("mae"))
        if spec.answer_format == "integer_count" and mae is not None:
            families["Counting MAE"].append((name, mae))
        elif spec.answer_format in {"bounding_boxes", "category_labeled_boxes"}:
            ap = next((values[k] for k in ("AP", "ap", "bbox_AP", "mAP", "ODinW13_average_AP") if k in values), None)
            if ap is not None:
                families["Detection AP"].append((name, ap))
        else:
            acc = next((values[k] for k in ("Overall", "overall", "judge_accuracy", "accuracy", "Accuracy", "acc", "is_correct",
                                            "aAcc", "Acc", "average_f1") if k in values), None)
            if acc is not None:
                families["Accuracy-type (%)"].append((name, acc * 100 if acc <= 1 else acc))
    panels = [(k, v) for k, v in families.items() if v]
    if panels:
        fig, axes = plt.subplots(1, len(panels), figsize=(4.2 * len(panels) + 2, 3.8), squeeze=False)
        for ax, (family, values) in zip(axes[0], panels):
            labels = [n for n, _ in values]
            bars(ax, labels, [v for _, v in values], "#257de0", fmt="{:.1f}")
            ax.set_xticklabels(labels, rotation=40, ha="right", fontsize=7)
            ax.set_title(family, fontsize=9)
        fig.suptitle("Official subset diagnostics (selected rows only; not Table 1 reproductions)", fontsize=10)
        save(fig, "12_quality_diagnostics", "each panel uses its own benchmark metric")
    return files


def _numeric_metrics(metrics) -> dict[str, float]:
    return _flatten_metrics(metrics)[0]


# ---------------------------------------------------------------------------- markdown
def _table(rows: list[dict[str, Any]], columns: list[tuple[str, str]]) -> str:
    head = "| " + " | ".join(title for _, title in columns) + " |"
    rule = "|" + "|".join("---" for _ in columns) + "|"
    body = ["| " + " | ".join("" if row.get(key) is None else str(row.get(key)).replace("|", "/") for key, _ in columns) + " |"
            for row in rows]
    return "\n".join([head, rule, *body])


def write_report(suite_id: str, extra_suites: list[str] | None = None) -> dict[str, Path]:
    directory = suite_dir(suite_id)
    suites = [suite_id, *(extra_suites or [])]
    data = collect(suites)
    cover = coverage(data, directory)
    qual = quality(data)
    dom = domains(data)
    label = "REAL — recorded Qwen3-VL-8B investigations through the PARSEC-VL runtime"
    figures = _figures(data, cover, qual, dom, directory / "figures", label)
    manifest = _read(directory / "manifest.json")
    readiness = _read(directory / "service_readiness.json", {})
    _write(directory / "coverage.json", {"suite_id": suite_id, "suites": suites, "coverage": cover})
    _write(directory / "results.json", {"suites": suites, "quality": qual, "domains": dom, "runs": data["runs"]})
    tiers = {"TABLE1": "Table 1 benchmarks", "EXTENDED": "Extended and additional benchmarks", "SUBSET": "Official subset aliases"}
    lines = [f"# PARSEC-VL benchmark suite `{suite_id}`", "",
             f"Generated from recorded artifacts. Configuration: `{json.dumps(manifest['run_config'])}`.", "",
             "Scores are official-evaluator diagnostics on the selected rows only; they are not reproductions of the paper's full-split Table 1 numbers.", ""]
    for tier, title in tiers.items():
        rows = [r for r in cover if r["tier"] == tier and r["suite_id"] == suite_id]
        if rows:
            lines += [f"## Coverage: {title}", "", _table(rows, [
                ("display_name", "Benchmark"), ("dataset", "Identifier"), ("selected", "Selected"), ("prepared", "Prepared"),
                ("real_runs_completed", "Real runs completed"), ("failed_or_timed_out", "Failed/timed out"),
                ("blocked", "Blocked"), ("evaluated_rows", "Evaluated"), ("studio_examples_verified", "Studio examples verified"),
                ("studio_runs_verified", "Studio runs verified"), ("status", "Status")]), ""]
    lines += ["## Per-benchmark quality and behavior", "", _table(qual, [
        ("display_name", "Benchmark"), ("suite_id", "Suite"), ("workers", "Workers"), ("distinct_examples", "Examples"),
        ("completed_investigations", "Completed"), ("official_metric", "Official metric"),
        ("observed_subset_score", "Observed subset score"), ("judge", "Judge/extractor"),
        ("mean_answer_ready_s", "Mean answer-ready s"), ("sd_answer_ready_s", "SD s"),
        ("mean_model_requests", "Mean model requests"), ("mean_physical_tool_calls", "Mean physical tool calls"),
        ("plan_proposals", "Plan proposals"), ("executed_parallel_plans", "Executed plans"),
        ("overlapping_tool_pairs", "Overlapping tool pairs"), ("speculation_admitted", "Speculation")]), ""]
    lines += ["## Domain behavior", "", _table(dom, [
        ("label", "Domain"), ("runs", "Runs"), ("completion_rate", "Completion"), ("mean_model_requests", "Model requests"),
        ("mean_logical_tool_calls", "Logical tool calls"), ("mean_physical_tool_calls", "Physical tool calls"),
        ("runs_without_tools", "Runs without tools"), ("runs_with_2plus_capabilities", "Runs with ≥2 capabilities"),
        ("multi_image_runs", "Multi-image runs"), ("worker_decisions", "Worker decisions"),
        ("plan_proposals", "Plans proposed"), ("valid_plans", "Valid"), ("executed_plans", "Executed"),
        ("multi_call_turns", "Multi-call turns"), ("overlapping_tool_pairs", "Overlapping pairs"),
        ("speculative_admitted", "Speculative tasks"), ("mean_scheduler_queue_wait_s", "Mean queue wait s"),
        ("search_calls", "Paid search calls")]), ""]
    overlaps = []
    for name, spec in BENCHMARKS.items():
        if spec.parent and name in (manifest["datasets"] or {}) and spec.parent in manifest["datasets"]:
            child = _read(directory / name / "selected_examples.json", {"examples": []})["examples"]
            parent = {e["formatted_prompt_hash"]: e for e in _read(directory / spec.parent / "selected_examples.json", {"examples": []})["examples"]}
            shared = [e["official_sample_id"] for e in child if e["formatted_prompt_hash"] in parent]
            overlaps.append({"subset": name, "parent": spec.parent, "shared_examples": ", ".join(shared) or "none",
                             "independent_examples": len(child) - len(shared)})
    if overlaps:
        lines += ["## Subset aliases and their parents", "",
                  "Examples present in both a subset alias and its parent are the same official question; they are "
                  f"not independent evidence. The suite's {sum(len(_read(directory / n / 'selected_examples.json', {'examples': []})['examples']) for n in manifest['datasets'])} "
                  f"example selections contain {sum(len(_read(directory / n / 'selected_examples.json', {'examples': []})['examples']) for n in manifest['datasets']) - sum(len(o['shared_examples'].split(', ')) for o in overlaps if o['shared_examples'] != 'none')} "
                  "distinct official questions.", "",
                  _table(overlaps, [("subset", "Subset alias"), ("parent", "Parent"), ("shared_examples", "Shared examples"),
                                    ("independent_examples", "Independent examples")]), ""]
    cap_rows = [{"capability": cap, **{d["label"]: d["capabilities"].get(cap, 0) for d in dom}} for cap in CAPABILITY_ORDER]
    lines += ["## Measured capability use (physical tool calls)", "",
              _table(cap_rows, [("capability", "Capability"), *[(d["label"], d["label"]) for d in dom]]), "",
              "## Service readiness at freeze time", "", "```json", json.dumps(readiness, indent=1)[:4000], "```", "",
              "## Figures (REAL)", ""]
    lines += [f"- [{name}](figures/{Path(path).name})" for name, path in figures.items()]
    report = directory / "REPORT.md"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    total = sum(r["selected"] for r in cover if r["suite_id"] == suite_id)
    done = sum(r["real_runs_completed"] for r in cover if r["suite_id"] == suite_id)
    summary = [f"# Suite `{suite_id}` summary", "",
               f"- Benchmarks: {sum(1 for r in cover if r['suite_id'] == suite_id)} (Table 1: {sum(1 for r in cover if r['tier'] == 'TABLE1' and r['suite_id'] == suite_id)})",
               f"- Selected examples: {total}; real investigations completed: {done}; failed/timed out: "
               f"{sum(r['failed_or_timed_out'] for r in cover if r['suite_id'] == suite_id)}; blocked: "
               f"{sum(r['blocked'] for r in cover if r['suite_id'] == suite_id)}; not yet run: {sum(r['not_run'] for r in cover if r['suite_id'] == suite_id)}",
               f"- Benchmarks evaluated: {sum(r['evaluation_status'] == 'EVALUATED' for r in cover if r['suite_id'] == suite_id)}",
               f"- Paid search calls recorded in runs: {sum(r['search_calls'] for r in data['runs'] if r['suite_id'] == suite_id)}",
               f"- Model-declared plans: {sum(r['plan_proposals'] for r in data['runs'])}; executed plans: {sum(r['executed_plans'] for r in data['runs'])}",
               "", "See REPORT.md for tables and figures."]
    (directory / "SUMMARY.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    return {"report": report, "summary": directory / "SUMMARY.md", "coverage": directory / "coverage.json",
            "results": directory / "results.json", **{f"figure_{k}": Path(v) for k, v in figures.items()}}


# ---------------------------------------------------------------------------- matched comparison
def _row_outcome(directory: Path, dataset: str, sample: str):
    summary = _read(directory / dataset / "evaluation" / "summary.json", {}) or {}
    row = (summary.get("per_row") or {}).get(str(sample)) or {}
    for key in ("hit", "exact_match", "correct", "score"):
        value = row.get(key)
        if isinstance(value, bool) or (isinstance(value, (int, float)) and value in (0, 1)):
            return int(value)
    return None


def write_comparison(suite_ids: list[str], out: Path) -> dict[str, Path]:
    """Paired comparison of policy suites frozen on identical examples."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    data = collect(suite_ids)
    by_example: dict[tuple, dict[str, dict]] = defaultdict(dict)
    configs = {}
    for run in data["runs"]:
        by_example[(run["dataset"], run["official_sample_id"])][run["suite_id"]] = run
    for suite_id in suite_ids:
        configs[suite_id] = (_read(suite_dir(suite_id) / "manifest.json") or {}).get("run_config", {})
    rows = []
    for (dataset, sample), runs in sorted(by_example.items()):
        if len(runs) != len(suite_ids):
            continue
        row = {"dataset": dataset, "sample": sample, "domain": BENCHMARKS[dataset].domain}
        for suite_id in suite_ids:
            run = runs[suite_id]
            row[suite_id] = {
                "answer_ready_s": run["answer_ready_seconds"], "model_requests": run["model_requests"],
                "physical_tool_calls": run["physical_tool_calls"], "plan_proposals": run["plan_proposals"],
                "executed_plans": run["executed_plans"], "overlapping_tool_pairs": run["overlapping_tool_pairs"],
                "speculative_admitted": run["speculative_admitted"], "status": run["status"],
                "correct": _row_outcome(suite_dir(suite_id), dataset, sample), "final_answer": run["final_answer"],
            }
        rows.append(row)
    labels = {s: f"{configs[s].get('tool_scheduler', '?').upper()}"
              + (f" {configs[s].get('performance_profile')}" if configs[s].get("tool_scheduler") in {"e3", "e4", "e5"} else "")
              for s in suite_ids}
    summary = []
    for suite_id in suite_ids:
        values = [r[suite_id] for r in rows]
        latencies = [v["answer_ready_s"] for v in values if isinstance(v["answer_ready_s"], (int, float))]
        correct = [v["correct"] for v in values if v["correct"] is not None]
        summary.append({
            "suite_id": suite_id, "policy": labels[suite_id], "examples": len(values),
            "completed": sum(v["status"] == "COMPLETED" for v in values),
            "mean_answer_ready_s": _mean(latencies), "median_answer_ready_s": round(statistics.median(latencies), 3) if latencies else None,
            "mean_model_requests": _mean(v["model_requests"] for v in values),
            "mean_physical_tool_calls": _mean(v["physical_tool_calls"] for v in values),
            "plan_proposals": sum(v["plan_proposals"] for v in values), "executed_plans": sum(v["executed_plans"] for v in values),
            "overlapping_tool_pairs": sum(v["overlapping_tool_pairs"] for v in values),
            "speculative_admitted": sum(v["speculative_admitted"] for v in values),
            "rows_with_binary_outcome": len(correct), "correct_rows": sum(correct),
        })
    base = suite_ids[0]
    for item in summary:
        deltas = [r[item["suite_id"]]["answer_ready_s"] - r[base]["answer_ready_s"] for r in rows
                  if isinstance(r[item["suite_id"]]["answer_ready_s"], (int, float)) and isinstance(r[base]["answer_ready_s"], (int, float))]
        item["paired_mean_latency_delta_vs_" + base] = _mean(deltas)
        same = sum(1 for r in rows if r[item["suite_id"]]["physical_tool_calls"] == r[base]["physical_tool_calls"]
                   and r[item["suite_id"]]["model_requests"] == r[base]["model_requests"])
        item["examples_with_identical_request_and_tool_counts_as_" + base] = same
    out.mkdir(parents=True, exist_ok=True)
    _write(out / "comparison.json", {"suites": suite_ids, "policies": labels, "summary": summary, "examples": rows})
    fig, ax = plt.subplots(figsize=(9, 3.8))
    colors = ["#257de0", "#f47230", "#00b894", "#f2a600"]
    width = 0.8 / len(suite_ids)
    for index, suite_id in enumerate(suite_ids):
        values = [r[suite_id]["answer_ready_s"] or 0 for r in rows]
        positions = [i + (index - (len(suite_ids) - 1) / 2) * width for i in range(len(rows))]
        ax.bar(positions, values, width=width - 0.02, color=colors[index % 4], label=labels[suite_id])
    ax.set_xticks(range(len(rows)), [f"{BENCHMARKS[r['dataset']].display_name}\n#{r['sample']}" for r in rows], fontsize=7, rotation=20, ha="right")
    ax.set_ylabel("Answer-ready seconds")
    ax.set_title("Matched policy comparison per example (paired inputs; trajectories may differ)")
    ax.legend(frameon=False, fontsize=7, ncol=len(suite_ids))
    fig.text(0.01, 0.005, "REAL — one run per policy per example; not a pure scheduler speedup when trajectories differ", fontsize=7, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    figure = out / "13_policy_comparison_latency.png"
    fig.savefig(figure, dpi=150)
    plt.close(fig)
    lines = ["# Matched multi-domain policy comparison", "",
             "Same frozen examples, prompts, model, tool profile (8 tools), budgets, 1 worker; one run per policy per example, "
             "interleaved per example. Eight examples cannot establish statistically significant differences, and differing model "
             "trajectories mean latency differences are not pure scheduler effects.", "",
             _table(summary, [("policy", "Policy"), ("suite_id", "Suite"), ("examples", "Examples"), ("completed", "Completed"),
                              ("mean_answer_ready_s", "Mean answer-ready s"), ("median_answer_ready_s", "Median s"),
                              (f"paired_mean_latency_delta_vs_{base}", f"Paired mean Δ vs {labels[base]} s"),
                              ("mean_model_requests", "Model requests"), ("mean_physical_tool_calls", "Tool calls"),
                              (f"examples_with_identical_request_and_tool_counts_as_{base}", "Same counts as baseline"),
                              ("plan_proposals", "Plans"), ("executed_plans", "Executed plans"),
                              ("overlapping_tool_pairs", "Overlapping pairs"), ("speculative_admitted", "Speculation"),
                              ("correct_rows", "Correct rows"), ("rows_with_binary_outcome", "Rows with binary outcome")]),
             "", f"![latency]({figure.name})"]
    (out / "COMPARISON.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"comparison": out / "comparison.json", "markdown": out / "COMPARISON.md", "figure": figure}
