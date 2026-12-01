"""Advisor demonstrations for the Studio: frozen manifest and comparable run timelines.

The manifest (``<runs-dir>/../manifest.json``, schema ``parsec.demo-manifest.v1``) is the
single source of truth for which recordings exist for each demonstration and methodology.
Timelines are computed only from a run's recorded events. Nothing here reveals reference
answers: evaluation outcomes are attached by the server only for evaluator sessions.
"""

from __future__ import annotations

import json
import threading
from datetime import datetime
from pathlib import Path
from typing import Any

from .replay import read_json, safe_run_dir

SCHEMA = "parsec.demo-manifest.v1"
PLAN_TOOL = "Execute_Action_Plan"


def _stamp(value: str) -> float:
    return datetime.fromisoformat(value).timestamp()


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


def run_timeline(run: Path) -> dict[str, Any]:
    """Elapsed-time view of one recorded run (seconds since its first event)."""
    events = _events(run)
    if not events:
        return {"available": False}
    origin = _stamp(events[0]["timestamp"])
    at = lambda event: round(_stamp(event["timestamp"]) - origin, 4)  # noqa: E731
    model, tools, planning, markers = [], [], [], []
    open_model: dict[str, list[float]] = {}
    for event in events:
        kind, payload = event["event_type"], event.get("payload") or {}
        agent = event.get("agent_id") or "agent"
        if kind == "MODEL_REQUEST_STARTED":
            open_model.setdefault(agent, []).append(at(event))
        elif kind == "MODEL_RESPONSE_RECEIVED" and open_model.get(agent):
            model.append({"agent": agent, "start": open_model[agent].pop(0), "end": at(event)})
        elif kind == "SCHEDULER_TASK_FINISHED" and payload.get("operation") != PLAN_TOOL and payload.get("start_wall") \
                and payload.get("start_time") is not None and payload.get("finish_time") is not None:
            start = round(_stamp(payload["start_wall"]) - origin, 4)
            metadata = payload.get("metadata") or {}
            queued = (payload["start_time"] - payload["enqueue_time"]) if payload.get("enqueue_time") is not None else 0.0
            tools.append({"agent": payload.get("agent_id") or agent, "tool": payload.get("operation"),
                          "start": start, "end": round(start + payload["finish_time"] - payload["start_time"], 4),
                          "queue_wait": round(max(queued, 0.0), 4), "pool": payload.get("resource_pool"),
                          "action": metadata.get("action_id"), "speculative": bool(metadata.get("speculative")),
                          "status": payload.get("status")})
        elif kind == "PLAN_EVALUATION_COMPLETED":
            seconds = payload.get("wall_seconds") or 0.0
            processes = payload.get("processes")
            planning.append({"agent": agent, "start": round(at(event) - seconds, 4), "end": at(event),
                             "backend": f"{processes} CPU processes" if processes else "in-process",
                             "rollouts": payload.get("rollouts_completed"), "stop_reason": payload.get("stop_reason"),
                             "outcome_model": payload.get("outcome_model"), "purpose": payload.get("purpose"),
                             "candidates": len(payload.get("estimates") or [])})
        elif kind in ("PLAN_DEPENDENCY_READY", "PLAN_OBSERVATION_COMMITTED", "SPECULATIVE_TASK_ADMITTED",
                      "SPECULATIVE_RESULT_ADOPTED", "SPECULATIVE_TASK_CANCEL_REQUESTED", "PLAN_TASK_PRUNED",
                      "FINAL_ANSWER_RECORDED"):
            markers.append({"kind": kind, "at": at(event), "agent": agent, "action": payload.get("action_id")})
    if not tools:  # no scheduler (OFF): tool call events coincide with execution
        started: dict[str, tuple[float, str, str]] = {}
        for event in events:
            payload = event.get("payload") or {}
            key = payload.get("invocation_id")
            if event["event_type"] == "TOOL_CALL_STARTED" and key and event.get("tool_name") != PLAN_TOOL:
                started[key] = (at(event), event.get("tool_name"), event.get("agent_id") or "agent")
            elif event["event_type"] in ("TOOL_CALL_COMPLETED", "TOOL_CALL_FAILED") and key in started:
                start, tool, agent = started.pop(key)
                tools.append({"agent": agent, "tool": tool, "start": start, "end": at(event), "queue_wait": 0.0,
                              "pool": None, "action": None, "speculative": False,
                              "status": "FAILED" if event["event_type"] == "TOOL_CALL_FAILED" else "COMPLETED"})
    final = read_json(run / "final_result.json", {}) or {}
    performance = final.get("performance") or {}
    tools.sort(key=lambda item: item["start"])
    overlap = sum(1 for i, a in enumerate(tools) for b in tools[i + 1:] if b["start"] < a["end"] - 1e-6)
    answer = next((m["at"] for m in markers if m["kind"] == "FINAL_ANSWER_RECORDED"), None)
    return {
        "available": True, "model": model, "tools": tools, "planning": planning, "markers": markers,
        "answer_ready_at": answer, "duration": round(_stamp(events[-1]["timestamp"]) - origin, 4),
        "answer_ready_seconds": performance.get("answer_ready_seconds"),
        "resource_drained_seconds": performance.get("resource_drained_seconds"),
        "overlapping_tool_pairs": overlap, "physical_tool_calls": len(tools),
        "queue_wait_seconds": round(sum(item["queue_wait"] for item in tools), 4),
        "planning_seconds": round(sum(item["end"] - item["start"] for item in planning), 4),
        "speculative": {kind: sum(1 for m in markers if m["kind"] == kind) for kind in (
            "SPECULATIVE_TASK_ADMITTED", "SPECULATIVE_RESULT_ADOPTED", "SPECULATIVE_TASK_CANCEL_REQUESTED", "PLAN_TASK_PRUNED")},
        "dependency_ready": sum(1 for m in markers if m["kind"] == "PLAN_DEPENDENCY_READY"),
        "model_requests": len(model), "final_answer": final.get("final_answer"),
        "status": (read_json(run / "run_state.json", {}) or {}).get("status"),
    }


class DemoIndex:
    """Manifest access and cached timelines for one Studio runs directory."""

    def __init__(self, runs_root: Path) -> None:
        self.root = runs_root
        self.path = runs_root.parent / "manifest.json"
        self._lock = threading.Lock()
        self._timelines: dict[tuple[str, float], dict[str, Any]] = {}

    def manifest(self) -> dict[str, Any] | None:
        data = read_json(self.path, None)
        return data if isinstance(data, dict) and data.get("schema_version") == SCHEMA else None

    def timeline(self, run_id: str) -> dict[str, Any]:
        run = safe_run_dir(self.root, run_id)
        try:
            stamp = (run / "events.jsonl").stat().st_mtime
        except OSError:
            stamp = 0.0
        key = (run_id, stamp)
        with self._lock:
            if key in self._timelines:
                return self._timelines[key]
        value = {"run_id": run_id, **run_timeline(run)}
        with self._lock:
            self._timelines[key] = value
        return value
