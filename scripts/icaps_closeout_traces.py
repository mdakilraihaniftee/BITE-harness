#!/usr/bin/env python3
"""Extract aggregate scheduling evidence from existing logs, without new calls."""

from collections import Counter, defaultdict
from itertools import combinations
from statistics import mean, median

from icaps_closeout import DATA, TRACK_A, read
from openvlharness.parsec_vl.research.experiments import save

SUITES = ("bm654", "bm654w2", "icaps27m")
SUBSETS = {"SimpleVQA_300": "SimpleVQA", "FVQA_test_300": "FVQA_test",
           "Infoseek_GDM_test_300": "Infoseek_GDM_test", "EncyclopedicVQA_test_300": "EncyclopedicVQA_test"}


def overlap(a0, a1, b0, b1):
    return all(x is not None for x in (a0, a1, b0, b1)) and max(a0, b0) < min(a1, b1)


def investigation(path, suite):
    root = path.parent
    main = read(root / "run_manifest.json")
    task = read(root / "inputs/dataset_task.json")
    final = read(path)
    events = [__import__("json").loads(x) for x in (root / "events.jsonl").read_text().splitlines()]
    kinds = Counter(row["event_type"] for row in events)
    idx = {event["event_id"]: event for event in events}
    requests = [event for event in events if event["event_type"] == "TOOL_CALL_REQUESTED"]
    worker_model = [e for e in events if e["event_type"] == "MODEL_RESPONSE_PARSED" and str(e["agent_id"]).startswith("worker")]
    # TOOL_CALL_REQUESTED is parented by a request-specific causal event.
    # Group requests by actual parent where present and count unmapped records.
    tool_decisions = {e["parent_event_id"] for e in requests if e["parent_event_id"] in idx}
    plan_stats = [row["stats"] for row in final["planning"].values()]
    tasks = [e["payload"] for e in events if e["event_type"] == "SCHEDULER_TASK_FINISHED"]
    scheduler = final["scheduler"]
    timers = [t for t in tasks if t.get("start_time") is not None and t.get("finish_time") is not None]
    authorized = [t for t in timers if t.get("enqueue_time") is not None]
    intervals = list(combinations(timers, 2))
    cross = [(a, b) for a, b in intervals if a["agent_id"] != b["agent_id"]]
    pending = list(combinations(authorized, 2))
    budget = scheduler["budget"]["scheduler"]
    return {
        "suite": suite, "run_id": main["run_id"], "benchmark": task["dataset"], "domain": task["domain"],
        "example": [SUBSETS.get(task["dataset"], task["dataset"]), task["split"], str(task["dataset_index"])],
        "model_decisions": kinds["MODEL_RESPONSE_PARSED"], "worker_model_decisions": len(worker_model),
        "eligible_planning_decisions": None, "tool_decision_parent_groups": len(tool_decisions),
        "tool_requests_unlinked": sum(e["parent_event_id"] not in idx for e in requests),
        "logical_tool_requests": scheduler["logical_requests"], "physical_tool_invocations": scheduler["physical_invocations"],
        "tool_free": not requests, "multiple_tool_request_trace": len(requests) > 1,
        "worker_count": main["worker_count"], "scheduler_records": len(tasks),
        "missing_physical_interval": scheduler["physical_invocations"] - len(timers),
        "observed_cross_worker_overlap_pairs": sum(overlap(a["start_time"], a["finish_time"], b["start_time"], b["finish_time"]) for a,b in cross),
        "simultaneously_pending_enqueued_pairs": sum(overlap(a["enqueue_time"], a["start_time"], b["enqueue_time"], b["start_time"]) for a,b in pending),
        "enqueued_wait_overlaps_same_pool": sum(a["resource_pool"] == b["resource_pool"] and overlap(
            a["enqueue_time"], a["start_time"], b["start_time"], b["finish_time"]) for a in authorized for b in timers if a is not b),
        "scheduler_denied_tasks": budget.get("denied_tasks"), "shared_budget_contention": None,
        "plan_proposals": sum(x["plans"] for x in plan_stats), "valid_plans": sum(x["valid"] for x in plan_stats),
        "invalid_plans": sum(x["invalid"] for x in plan_stats),
        "advanced_plan_scheduler_decisions": sum(len(row["plans"]) for row in final["planning"].values()),
        "retrospective_semantic_independence": None, "counterfactual_opportunities": None,
    }


def grouping(rows, fields):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in fields)].append(row)
    sums = ("model_decisions", "worker_model_decisions", "tool_decision_parent_groups", "tool_requests_unlinked",
            "logical_tool_requests", "physical_tool_invocations", "tool_free", "multiple_tool_request_trace",
            "observed_cross_worker_overlap_pairs", "simultaneously_pending_enqueued_pairs",
            "enqueued_wait_overlaps_same_pool", "scheduler_denied_tasks", "plan_proposals", "valid_plans",
            "invalid_plans", "advanced_plan_scheduler_decisions")
    return [{**dict(zip(fields, key)), "investigations": len(items),
             "unique_examples": len({tuple(row["example"]) for row in items}),
             "workers": dict(Counter(row["worker_count"] for row in items)),
             **{k: sum(row[k] for row in items) for k in sums}} for key, items in sorted(groups.items())]


def production():
    pairs = []
    for path in sorted((TRACK_A / "runtime/raw").glob("*.json")):
        case = read(path)["result"]
        blocks = defaultdict(list)
        for row in case["rows"]:
            blocks[row["block"], row["policy"]].append(row)
        for block in sorted({key[0] for key in blocks}):
            for selected, base in zip(blocks[block, "selected"], blocks[block, "protected"], strict=True):
                a, b = selected["model"], base["model"]
                pairs.append({
                    "case": path.stem, "block": block, "first_modeled_batch_equal": a["batches"][0] == b["batches"][0],
                    "modeled_dispatches_equal": a["batches"] == b["batches"],
                    "modeled_evidence_time_equal": a["time_ms"] == b["time_ms"],
                    "modeled_charge_equal": a["charges"] == b["charges"],
                    "physical_charge_equal": selected["charges"] == base["charges"],
                    "logical_status_equal": selected["status"] == base["status"],
                    "answer_ms_difference": selected["answer_ms"] - base["answer_ms"],
                    "planning_ms_difference": selected["planning_ms"] - base["planning_ms"],
                    "drain_ms_difference": selected["drain_ms"] - base["drain_ms"],
                })
    keys = ("first_modeled_batch_equal", "modeled_dispatches_equal", "modeled_evidence_time_equal",
            "modeled_charge_equal", "physical_charge_equal", "logical_status_equal")
    residual = [p["answer_ms_difference"] - p["planning_ms_difference"] for p in pairs]
    return {"pairs": pairs, "n": len(pairs), "equal": {k: sum(p[k] for p in pairs) for k in keys},
            "answer_delta_mean_ms": mean(p["answer_ms_difference"] for p in pairs),
            "answer_delta_median_ms": median(p["answer_ms_difference"] for p in pairs),
            "planning_delta_mean_ms": mean(p["planning_ms_difference"] for p in pairs),
            "unexplained_answer_delta_mean_ms": mean(residual), "unexplained_answer_delta_median_ms": median(residual),
            "unavailable": ["physical dispatch order", "physical adoption identity", "comparable physical contention",
                            "queue and dispatch decomposition in this archive"]}


def run_trace_audit(run):
    rows = [investigation(path, suite) for suite in SUITES
            for path in sorted((DATA / "benchmarks" / suite / "runs").glob("*/final_result.json"))]
    save(run / "real_trace_audit/summary.json", {
        "by_suite": grouping(rows, ("suite",)), "by_domain": grouping(rows, ("suite", "domain")),
        "by_benchmark": grouping(rows, ("suite", "benchmark")), "unique_examples_across_suites": len({tuple(r["example"]) for r in rows}),
        "limitations": ["Pending left endpoint is the recorded scheduler enqueue, not initial authorization.",
                        "Readiness of never-enqueued work and semantic independence of past calls are unknown.",
                        "A worker model-response count does not identify invocation of the natural plan interface.",
                        "Shared resource overlap uses observed intervals; causation and counterfactual improvement are unknown.",
                        "Subset de-duplication uses canonical benchmark, split and the official record identity."],
        "rows": rows})
    save(run / "production_timing/summary.json", production())
