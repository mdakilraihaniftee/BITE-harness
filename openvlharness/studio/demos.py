"""Advisor demonstrations for the Studio: frozen manifest and comparable run timelines.

The manifest (``<runs-dir>/../manifest.json``, schema ``parsec.demo-manifest.v1``) is the
single source of truth for which recordings exist for each demonstration and methodology.
Timelines are computed only from a run's recorded events. Nothing here reveals reference
answers: evaluation outcomes are attached by the server only for evaluator sessions.
"""

from __future__ import annotations

import json
import re
import threading
from datetime import datetime
from pathlib import Path
from typing import Any

from .replay import read_json, safe_run_dir

SCHEMA = "parsec.demo-manifest.v1"
SESSION_SCHEMA = "parsec.live-session.v1"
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


TOOL_NAMES = {
    "OCR_Tool": "OCR", "Visual_Grounding_Tool": "Grounding", "Zoom_In_Tool": "Crop", "Depth_Estimation_Tool": "Depth",
    "Camera_Trajectory_Tool": "Camera trajectory", "Python_Coding_Agent_Tool": "Python (sandbox)",
    "Text_Search_Tool": "Text search", "Webpage_Visit_Tool": "Webpage visit", "Image_Search_Tool": "Image search",
}
_SOURCE = re.compile(r"^\s*\d+\.\s+(?P<title>.+?)\n\s*Source:\s*(?P<site>\S+)\s+(?P<url>https?://\S+)", re.MULTILINE)


def _agent_label(agent: str | None) -> str:
    if not agent:
        return "agent"
    if agent.startswith("worker_"):
        return f"Worker {int(agent.split('_')[1])}" if agent.split("_")[1].isdigit() else agent
    return agent.capitalize()


def _clip(text: Any, limit: int = 140) -> str:
    value = " ".join(str(text).split())
    return value if len(value) <= limit else value[: limit - 1] + "…"


def _qualifier(tool: str, arguments: dict[str, Any], multi_image: bool) -> str:
    image = str(arguments.get("image_id") or "")
    if tool == "Visual_Grounding_Tool" and arguments.get("query"):
        where = f" · image {image.rsplit('_', 1)[-1]}" if multi_image and image.startswith("input_image_") else ""
        return f"“{_clip(arguments['query'], 30)}”{where}"
    if tool == "Zoom_In_Tool":
        return f"image {image.rsplit('_', 1)[-1]}" if multi_image and image.startswith("input_image_") else ""
    if image.startswith("input_image_"):
        return f"image {image.rsplit('_', 1)[-1]}" if multi_image else "full image"
    if image.startswith("tool_generated_image"):
        return "crop"
    return ""


def _result_summary(tool: str, arguments: dict[str, Any], result: Any, error: Any) -> tuple[str, list[dict[str, str]]]:
    """A short, literal description of what one recorded tool call returned."""
    if error:
        message = error.get("message") if isinstance(error, dict) else error
        return f"failed: {_clip(message, 100)}", []
    sources: list[dict[str, str]] = []
    if tool == "OCR_Tool" and isinstance(result, dict):
        text = (result.get("text") or "").strip()
        return (f"read “{_clip(text, 80)}”" if text else "read no legible text"), sources
    if tool == "Visual_Grounding_Tool" and isinstance(result, dict):
        boxes = result.get("pred_boxes") or []
        return f"located {len(boxes)} region(s) for “{_clip(result.get('prompt') or arguments.get('query') or '', 40)}”", sources
    if tool == "Zoom_In_Tool":
        coords = arguments.get("coords") or arguments.get("bbox_2d")
        return (f"cropped region {[round(c) for c in coords]}" if isinstance(coords, list) else "produced a crop"), sources
    if tool == "Depth_Estimation_Tool":
        return "estimated a depth map", sources
    if tool == "Camera_Trajectory_Tool" and isinstance(result, dict):
        return f"estimated camera poses for {result.get('num_images') or len(result.get('cameras') or [])} views", sources
    if tool == "Python_Coding_Agent_Tool" and isinstance(result, dict):
        output = next((result[k] for k in ("output", "stdout", "result", "printed_output") if result.get(k)), None)
        if result.get("execution_error"):
            return f"code raised an error: {_clip(result['execution_error'], 90)}", sources
        return (f"computed: {_clip(output, 110)}" if output else "ran sandboxed code over the recorded evidence"), sources
    if tool in ("Text_Search_Tool", "Image_Search_Tool"):
        text = result if isinstance(result, str) else json.dumps(result) if result is not None else ""
        sources = [{"title": _clip(m["title"], 90), "site": m["site"], "url": m["url"]} for m in _SOURCE.finditer(text)][:8]
        query = arguments.get("query")
        return (f"searched “{_clip(query, 70)}” · {len(sources)} source(s)" if query else f"{len(sources)} source(s)"), sources
    if tool == "Webpage_Visit_Tool":
        return f"visited {_clip(arguments.get('url') or arguments.get('webpage_url') or 'a page', 80)}", sources
    return "returned evidence", sources


_PLAN_ACTION = re.compile(r"\.plan\d+\.")
_STATUS_EVENTS = {"WORKER_STARTED": "started", "WORKER_FINISHED": "finished", "PEER_REVIEW_STARTED": "reviewing peers",
                  "PEER_REVIEW_FINISHED": "finished peer review", "HYPOTHESIS_UPDATED": "finding"}


def _flow(events: list[dict[str, Any]], at, calls: dict[str, dict[str, Any]], multi_image: bool) -> list[dict[str, Any]]:
    """Ordered framework-level events for the Advisor View animation.

    Classified with the Technical View's prefix-only activity mapper (``topology.ActivityMapper``)
    so both views agree on what each event means. Physical tool intervals are not here: they come
    from scheduler records (``tools``); these are the agent-visible events (model calls, decisions,
    requests, committed observations, memory, messages, coordinator synthesis).
    """
    from .topology import annotate_events

    flow: list[dict[str, Any]] = []
    scheduled = any(e["event_type"] == "SCHEDULER_CONFIGURED" for e in events)
    # The mapper correlates by event_id (always present in recorded runs); tolerate hand-made logs without it.
    events = [e if e.get("event_id") else {**e, "event_id": f"_flow_{i}"} for i, e in enumerate(events)]
    for event in annotate_events(events):
        kind = (event.get("activity") or {}).get("kind")
        etype, payload = event["event_type"], event.get("payload") or {}
        agent = event.get("agent_id") or "agent"
        item: dict[str, Any] = {"at": at(event), "agent": agent, "event": etype, "kind": kind}
        tool = event.get("tool_name")
        if etype == "MESSAGE_SENT":
            item.update(type="message", to=payload.get("recipient_id"), message=str(payload.get("message_type") or "").lower())
        elif kind in ("model_request", "model_response", "model_failure"):
            item.update(type="model_start" if kind == "model_request" else "model_end", request=payload.get("request_id"))
        elif etype == "DECISION_SUMMARY_RECORDED":
            item.update(type="decision", text=_clip(payload.get("action_intent") or event.get("summary") or "", 140),
                        rationale=_clip(payload["rationale"], 200) if payload.get("rationale_recorded") and payload.get("rationale") else None)
        elif etype == "TOOL_CALL_REQUESTED":
            call = calls.get(payload.get("invocation_id") or "") or {}
            arguments = payload.get("arguments") or call.get("arguments") or {}
            if tool == PLAN_TOOL:
                actions = arguments.get("actions") or []
                item.update(type="plan_request", tool=tool, invocation=payload.get("invocation_id"),
                            label=f"Action plan · {len(actions)} actions" if actions else "Action plan")
            else:
                qualifier = _qualifier(tool or "", arguments, multi_image)
                # Plan actions publish their request when their observation is committed (commit order);
                # their physical dispatch comes from scheduler records, so the UI must not animate these twice.
                item.update(type="tool_request", tool=tool, invocation=payload.get("invocation_id"),
                            plan_action=bool(_PLAN_ACTION.search(str(payload.get("invocation_id") or ""))),
                            label=f"{TOOL_NAMES.get(tool, str(tool))}{f' · {qualifier}' if qualifier else ''}")
        elif etype in ("TOOL_CALL_COMPLETED", "TOOL_CALL_FAILED", "TOOL_CALL_CANCELLED"):
            call = calls.get(payload.get("invocation_id") or "") or {}
            item.update(type="plan_result" if tool == PLAN_TOOL else "observation", tool=tool, invocation=payload.get("invocation_id"),
                        ok=etype == "TOOL_CALL_COMPLETED", summary=call.get("summary") if tool != PLAN_TOOL else
                        f"plan {'satisfied' if (payload.get('result') or {}).get('satisfied') else 'finished'}")
        elif etype == "EVIDENCE_OBSERVED":
            item.update(type="memory", memory="working", tool=tool)
        elif etype == "MEMORY_WRITTEN":
            item.update(type="memory", memory="working", tool=payload.get("tool_name") or tool)
        elif etype == "OPTIONAL_MEMORY_WRITTEN":
            item.update(type="memory", memory="notebook")
        elif etype in _STATUS_EVENTS:
            text = payload.get("hypothesis") if etype == "HYPOTHESIS_UPDATED" else payload.get("candidate_answer") or payload.get("scope")
            item.update(type="agent_status", status=_STATUS_EVENTS[etype], text=_clip(text, 120) if text else None)
        elif etype == "COORDINATOR_PLAN_RECORDED":
            item.update(type="coordinator", status="planned assignments", text=f"{len(payload.get('assignments') or [])} assignment(s)")
        elif etype == "COORDINATOR_ESTIMATE_UPDATED":
            item.update(type="coordinator", status="revised its estimate", text=_clip(payload.get("estimate"), 60))
        elif etype == "COORDINATOR_SYNTHESIS":
            item.update(type="coordinator", status="synthesized worker evidence", text=None)
        elif etype == "FINAL_ANSWER_RECORDED":
            item.update(type="final", text=_clip(payload.get("final_answer"), 80))
        elif etype == "TASK_RECEIVED":
            item.update(type="task")
        elif etype == "SCHEDULER_TASK_STARTED" and payload.get("operation") != PLAN_TOOL:
            # Physical start (also visible while the run is live, before the finished record exists).
            item.update(type="tool_started", tool=payload.get("operation"), task=payload.get("task_id"), agent=payload.get("agent_id") or agent)
        elif etype == "TOOL_CALL_STARTED" and not scheduled and tool != PLAN_TOOL:
            item.update(type="tool_started", tool=tool, invocation=payload.get("invocation_id"))
        elif etype == "PLAN_CANDIDATES_GENERATED":
            plan = payload.get("plan") or {}
            item.update(type="plan_declared", proposer=(plan.get("estimates") or {}).get("proposer"),
                        rationale=_clip(plan.get("rationale") or "", 160) or None,
                        branches=[b.get("name") for b in plan.get("branches") or []])
        elif etype == "PLAN_SELECTED":
            execution = ((payload.get("decision") or {}).get("execution") or {})
            chosen = ((payload.get("decision") or {}).get("speculation") or {}).get("chosen") or []
            item.update(type="plan_selected", path=execution.get("selected_execution_path"), speculative=len(chosen))
        else:
            continue
        flow.append(item)
    return flow


def run_timeline(run: Path) -> dict[str, Any]:
    """Elapsed-time view of one recorded run (seconds since its first event)."""
    events = _events(run)
    if not events:
        return {"available": False}
    origin = _stamp(events[0]["timestamp"])
    at = lambda event: round(_stamp(event["timestamp"]) - origin, 4)  # noqa: E731
    artifacts = (read_json(run / "artifacts.json", {}) or {}).get("artifacts", {})
    images = {k for k, v in artifacts.items() if str(v.get("mime_type", "")).startswith("image/") and v.get("width")}
    inputs = next((e.get("artifact_refs") or [] for e in events if e["event_type"] == "TASK_RECEIVED"), [])
    inputs = [ref for ref in inputs if ref in images]
    multi_image = len(inputs) > 1
    # Recorded tool calls by invocation: arguments, result and artifacts (scheduler records link to them).
    calls: dict[str, dict[str, Any]] = {}
    by_task: dict[str, str] = {}
    for event in events:
        payload = event.get("payload") or {}
        key = payload.get("invocation_id")
        if not key or event.get("tool_name") == PLAN_TOOL:
            continue
        call = calls.setdefault(key, {"tool": event.get("tool_name"), "agent": event.get("agent_id"), "arguments": {}})
        if event["event_type"] == "TOOL_CALL_REQUESTED":
            call["arguments"] = payload.get("arguments") or {}
            call["requested_at"] = at(event)
        elif event["event_type"] == "TOOL_CALL_STARTED" and payload.get("scheduler_task_id"):
            by_task[payload["scheduler_task_id"]] = key
        elif event["event_type"] in ("TOOL_CALL_COMPLETED", "TOOL_CALL_FAILED"):
            summary, sources = _result_summary(call["tool"], call["arguments"], payload.get("result"), payload.get("error"))
            call.update(summary=summary, sources=sources, ok=event["event_type"] == "TOOL_CALL_COMPLETED",
                        artifacts=[ref for ref in event.get("artifact_refs") or [] if ref in images], observed_at=at(event))
            result = payload.get("result")
            if isinstance(result, dict) and isinstance(result.get("pred_boxes"), list):
                # Boxes exactly as the tool returned them (source pixels of the image it was given).
                call["boxes"] = [[round(float(v), 1) for v in box[:4]] for box in result["pred_boxes"][:24] if isinstance(box, list)]
                call["image_size"] = [result.get("orig_img_w"), result.get("orig_img_h")]

    def detail(entry: dict[str, Any], key: str | None) -> dict[str, Any]:
        call = calls.get(key or "") or next((c for k, c in calls.items() if entry.get("action") and k.endswith(f".{entry['action']}")
                                              and c.get("agent") == entry["agent"]), None) or {}
        tool = entry["tool"]
        qualifier = _qualifier(tool, call.get("arguments") or {}, multi_image)
        image = str((call.get("arguments") or {}).get("image_id") or "")
        return {"label": f"{TOOL_NAMES.get(tool, tool.replace('_Tool', '').replace('_', ' '))}{f' · {qualifier}' if qualifier else ''}",
                "summary": call.get("summary"), "sources": call.get("sources") or [], "artifacts": call.get("artifacts") or [],
                "ok": call.get("ok", entry.get("status") != "FAILED"), "requested_at": call.get("requested_at"),
                "observed_at": call.get("observed_at"), "boxes": call.get("boxes"), "image_size": call.get("image_size"),
                "input_index": int(image.rsplit("_", 1)[1]) if image.startswith("input_image_") and image.rsplit("_", 1)[1].isdigit() else None}

    model, tools, planning, markers, steps = [], [], [], [], []
    dependencies: list[dict[str, str]] = []
    branches: dict[str, Any] = {}
    assignments: list[dict[str, str]] = []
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
            parts = str(payload.get("task_id") or "").split(".")  # plan tasks: <agent>.<branch>.<action>.<tNNN>
            if len(parts) == 4 and not metadata.get("action_id"):
                metadata = {**metadata, "branch": parts[1], "action_id": parts[2]}
            queued = (payload["start_time"] - payload["enqueue_time"]) if payload.get("enqueue_time") is not None else 0.0
            entry = {"agent": payload.get("agent_id") or agent, "tool": payload.get("operation"),
                     "start": start, "end": round(start + payload["finish_time"] - payload["start_time"], 4),
                     "queue_wait": round(max(queued, 0.0), 4), "pool": payload.get("resource_pool"),
                     "action": metadata.get("action_id"), "speculative": bool(metadata.get("speculative")),
                     "branch": metadata.get("branch") or (parts[1] if len(parts) == 4 else None), "status": payload.get("status"),
                     "task": payload.get("task_id")}
            entry.update(detail(entry, by_task.get(payload.get("task_id") or "")))
            if entry["speculative"] and not entry["summary"]:
                entry["summary"] = "result not used (speculative work was not needed)"
            tools.append(entry)
        elif kind == "PLAN_EVALUATION_COMPLETED":
            seconds = payload.get("wall_seconds") or 0.0
            processes = payload.get("processes")
            planning.append({"agent": agent, "start": round(at(event) - seconds, 4), "end": at(event),
                             "backend": f"{processes} CPU processes" if processes else "in-process",
                             "rollouts": payload.get("rollouts_completed"), "stop_reason": payload.get("stop_reason"),
                             "outcome_model": payload.get("outcome_model"), "purpose": payload.get("purpose"),
                             "candidates": len(payload.get("estimates") or [])})
        elif kind == "PLAN_CANDIDATES_GENERATED":
            plan = payload.get("plan") or {}
            for branch in plan.get("branches") or []:
                branches.setdefault(branch.get("name"), {"name": branch.get("name"), "goal": branch.get("goal"),
                                                         "actions": [a.get("id") for a in branch.get("actions") or []]})
                for action in branch.get("actions") or []:
                    for parent in action.get("depends_on") or []:
                        edge = {"from": parent, "to": action.get("id"), "branch": branch.get("name")}
                        if edge not in dependencies:
                            dependencies.append(edge)
        elif kind == "PLAN_EXECUTION_COMPLETED":
            for name, branch in branches.items():
                branch["outcome"] = "winning" if name == payload.get("winning_branch") else branch.get("outcome")
            steps.append({"at": at(event), "agent": agent, "kind": "plan",
                          "text": f"{_agent_label(agent)} completed its plan; the {payload.get('winning_branch') or 'unknown'} branch satisfied the goal"})
        elif kind == "COORDINATOR_PLAN_RECORDED":
            assignments = [{"worker": a.get("worker_id"), "scope": _clip(a.get("scope") or "", 160)} for a in payload.get("assignments") or []]
        elif kind in ("PLAN_DEPENDENCY_READY", "PLAN_OBSERVATION_COMMITTED", "SPECULATIVE_TASK_ADMITTED",
                      "SPECULATIVE_RESULT_ADOPTED", "SPECULATIVE_TASK_CANCEL_REQUESTED", "PLAN_TASK_PRUNED",
                      "FINAL_ANSWER_RECORDED"):
            parts = str(payload.get("task_id") or "").split(".")
            action = payload.get("action_id") or ", ".join(payload.get("adopted_actions") or []) or (parts[2] if len(parts) == 4 else None)
            markers.append({"kind": kind, "at": at(event), "agent": agent, "action": action,
                            "backend_cancelled": payload.get("backend_cancelled")})
            cancel = ("requested cancellation of speculative action “{a}” because it was not needed"
                      + ("; the backend call was already running, so it finished, was charged and its result discarded"
                         if payload.get("backend_cancelled") is False else ""))
            text = {"PLAN_DEPENDENCY_READY": "output of action “{a}” was ready; its dependent action could start",
                    "SPECULATIVE_TASK_ADMITTED": "started speculative action “{a}”",
                    "SPECULATIVE_RESULT_ADOPTED": "adopted the speculative result of “{a}”",
                    "SPECULATIVE_TASK_CANCEL_REQUESTED": cancel,
                    "PLAN_TASK_PRUNED": "pruned action “{a}”"}.get(kind)
            if text:
                steps.append({"at": at(event), "agent": agent, "kind": kind.lower(),
                              "text": f"{_agent_label(agent)} {text.format(a=action or 'unnamed')}"})
            elif kind == "FINAL_ANSWER_RECORDED":
                steps.append({"at": at(event), "agent": agent, "kind": "final",
                              "text": f"Coordinator recorded the final answer “{_clip(payload.get('final_answer'), 80)}”"})
        elif kind == "HYPOTHESIS_UPDATED" and agent.startswith("worker_"):
            steps.append({"at": at(event), "agent": agent, "kind": "worker_answer",
                          "text": _clip((event.get("summary") or "").replace(agent, _agent_label(agent), 1), 140)})
    if not tools:  # no scheduler (OFF): tool call events coincide with execution
        started: dict[str, tuple[float, str, str]] = {}
        for event in events:
            payload = event.get("payload") or {}
            key = payload.get("invocation_id")
            if event["event_type"] == "TOOL_CALL_STARTED" and key and event.get("tool_name") != PLAN_TOOL:
                started[key] = (at(event), event.get("tool_name"), event.get("agent_id") or "agent")
            elif event["event_type"] in ("TOOL_CALL_COMPLETED", "TOOL_CALL_FAILED") and key in started:
                start, tool, agent = started.pop(key)
                entry = {"agent": agent, "tool": tool, "start": start, "end": at(event), "queue_wait": 0.0, "invocation": key,
                         "pool": None, "action": None, "speculative": False, "branch": None,
                         "status": "FAILED" if event["event_type"] == "TOOL_CALL_FAILED" else "COMPLETED"}
                entry.update(detail(entry, key))
                tools.append(entry)
    final = read_json(run / "final_result.json", {}) or {}
    performance = final.get("performance") or {}
    tools.sort(key=lambda item: item["start"])
    for index, item in enumerate(tools):
        item["index"] = index
        steps.append({"at": item["end"], "agent": item["agent"], "kind": "tool" if item["ok"] else "tool_failed", "tool": index,
                      "text": f"{_agent_label(item['agent'])} · {item['label']}: {item.get('summary') or 'completed'}"
                              f"{' (speculative)' if item['speculative'] else ''}"})
    for item in planning:
        steps.append({"at": item["end"], "agent": item["agent"], "kind": "planning",
                      "text": f"{_agent_label(item['agent'])} evaluated {item['candidates']} candidate(s) with "
                              f"{item['rollouts'] or 0:,} Monte Carlo rollouts ({item['backend']}"
                              f"{', ' + item['purpose'].replace('_', ' ') if item.get('purpose') else ''})"})
    if assignments and len(assignments) > 1:
        first = next((e for e in events if e["event_type"] == "COORDINATOR_PLAN_RECORDED"), None)
        steps.append({"at": at(first) if first else 0.0, "agent": "coordinator", "kind": "assignment",
                      "text": f"Coordinator assigned {len(assignments)} workers: "
                              + "; ".join(f"{_agent_label(a['worker'])} — {a['scope']}" for a in assignments)})
    steps.sort(key=lambda s: s["at"])
    flow = _flow(events, at, calls, multi_image)
    overlap = sum(1 for i, a in enumerate(tools) for b in tools[i + 1:] if b["start"] < a["end"] - 1e-6)
    answer = next((m["at"] for m in markers if m["kind"] == "FINAL_ANSWER_RECORDED"), None)
    task = (read_json(run / "inputs" / "original_task.json", {}) or {}).get("task") or ""
    configured = next((e.get("payload") or {} for e in events if e["event_type"] == "PLANNING_CONFIGURED"), {})
    scheduler = next((e.get("payload") or {} for e in events if e["event_type"] == "SCHEDULER_CONFIGURED"), {})
    workers = sorted({e.get("agent_id") for e in events if str(e.get("agent_id") or "").startswith("worker_")})
    return {
        "available": True, "model": model, "tools": tools, "planning": planning, "markers": markers,
        "steps": steps, "flow": flow, "dependencies": dependencies, "branches": list(branches.values()), "assignments": assignments,
        "question": task.strip(), "inputs": inputs, "workers": workers, "event_count": len(events),
        "planning_mode": configured.get("mode"), "speculation_policy": configured.get("speculation"),
        "capacities": scheduler.get("capacities") or {},
        "answer_ready_at": answer, "duration": round(_stamp(events[-1]["timestamp"]) - origin, 4),
        "answer_ready_seconds": performance.get("answer_ready_seconds"),
        "resource_drained_seconds": performance.get("resource_drained_seconds"),
        "overlapping_tool_pairs": overlap, "physical_tool_calls": len(tools),
        "tool_span_seconds": round(max(t["end"] for t in tools) - min(t["start"] for t in tools), 4) if tools else 0.0,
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

    def sessions(self, limit: int = 30) -> list[dict[str, Any]]:
        """Live comparison sessions written by ``scripts/live_compare.py`` (newest first).

        A session pairs runs of one example made now with a chosen methodology and with the
        original runtime (Raw, OFF). Evaluation outcomes inside are stripped for viewers by the server.
        """
        folder = self.root.parent / "live_sessions"
        found = []
        for path in folder.glob("*.json") if folder.is_dir() else ():
            data = read_json(path, None)
            if isinstance(data, dict) and data.get("schema_version") == SESSION_SCHEMA and data.get("id") == path.stem:
                found.append(data)
        found.sort(key=lambda s: str(s.get("created_at") or ""), reverse=True)
        return found[:limit]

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
