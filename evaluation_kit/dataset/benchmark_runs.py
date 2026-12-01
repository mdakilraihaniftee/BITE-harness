"""Frozen benchmark suites: manifests, per-example state, batch execution, and resume.

Layout (all under the Git-ignored ``outputs/``)::

    outputs/parsec_vl/benchmarks/<suite_id>/
        manifest.json            frozen configuration identity + selected datasets
        service_readiness.json   capability probes taken when the suite was frozen
        runs/                    every investigation run directory (Studio --runs-dir)
        <dataset>/selected_examples.json
        <dataset>/status.json    per-example state history (attempts are never deleted)
        <dataset>/evaluation/    official evaluator outputs (evaluator-only)

Each example runs in its own subprocess through ``scripts/run_studio_dataset_task.py``
(the PARSEC-VL multi-agent runtime). Retries are only for infrastructure failures
(service connection errors) and are bounded and recorded; a completed run is never
re-run because its answer was wrong.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .benchmark_catalog import BENCHMARKS, RELEASE_REVISION, SUITES

ROOT = Path(__file__).resolve().parents[2]
SUITES_ROOT = ROOT / "outputs" / "parsec_vl" / "benchmarks"
SUITE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,40}\Z")
STATES = (
    "NOT_PREPARED", "PREPARED", "READY", "RUNNING", "COMPLETED", "FAILED", "TIMED_OUT",
    "BUDGET_EXHAUSTED", "BLOCKED_BY_SERVICE", "BLOCKED_BY_DATA", "BLOCKED_BY_AUTHORIZATION",
    "EVALUATION_PENDING", "EVALUATED",
)
TERMINAL_RUN = {"COMPLETED", "FAILED", "CANCELLED", "BUDGET_EXHAUSTED"}
SEARCH_TOOLS = {"Text_Search_Tool", "Image_Search_Tool", "Webpage_Visit_Tool"}
INFRASTRUCTURE_ERRORS = re.compile(
    r"Connection(Error|RefusedError)|ConnectTimeout|Max retries exceeded|Service Unavailable|"
    r"RemoteDisconnected|status code 50[234]", re.IGNORECASE)

DEFAULT_RUN_CONFIG = {
    "num_agents": 1,
    "mode": "concurrent",
    "tool_scheduler": "e5",
    "performance_profile": "further",
    "worker_memory": True,
    "peer_communication": True,
    "estimate_updates": True,
    "follow_up_rounds": 0,
    "agent_config": "configs/benchmarks/paper_tools_no_image_search.yaml",
    "multi_agent_config": "configs/multi_agent.yaml",
    "python_sandbox": "required",
    "run_timeout_seconds": 900,
    "max_infrastructure_retries": 1,
}


def suite_dir(suite_id: str) -> Path:
    if not SUITE_ID.fullmatch(suite_id):
        raise ValueError("Suite IDs use letters, digits, '_' or '-' (max 41 characters)")
    return SUITES_ROOT / suite_id


def _sha(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def _write(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    temporary.replace(path)


def _read(path: Path, default: Any = None) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def _file_sha(path: Path) -> str | None:
    try:
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()
    except OSError:
        return None


def configuration_identity(config: dict[str, Any]) -> dict[str, Any]:
    """Everything that, if changed, makes outputs incomparable within one suite."""
    agent_config = ROOT / config["agent_config"]
    multi = ROOT / config["multi_agent_config"]
    identity = {
        "run_config": {k: v for k, v in config.items() if k not in {"run_timeout_seconds", "max_infrastructure_retries"}},
        "agent_config_sha256": _file_sha(agent_config),
        "multi_agent_config_sha256": _file_sha(multi),
        "model": "Qwen/Qwen3-VL-8B-Instruct",
        "release_revision": RELEASE_REVISION,
    }
    identity["fingerprint"] = _sha(identity)
    return identity


def freeze_suite(suite_id: str, datasets: list[str], selections: dict[str, dict], *, config: dict[str, Any],
                 readiness: dict[str, Any] | None, search_call_cap: int, suite_name: str) -> Path:
    """Write the frozen manifest. Refuses to change an existing suite's identity."""
    directory = suite_dir(suite_id)
    identity = configuration_identity(config)
    existing = _read(directory / "manifest.json")
    if existing is not None and existing["configuration"]["fingerprint"] != identity["fingerprint"]:
        raise ValueError(f"Suite {suite_id} was frozen with a different configuration; use a new suite ID")
    manifest = existing or {
        "schema_version": "parsec.benchmark-suite.v1",
        "suite_id": suite_id,
        "suite": suite_name,
        "created_at": datetime.now(UTC).isoformat(),
        "configuration": identity,
        "run_config": config,
        "search_call_cap": search_call_cap,
        "datasets": {},
    }
    for name in datasets:
        selection = selections[name]
        path = directory / name / "selected_examples.json"
        previous = _read(path)
        if previous is not None and [e["formatted_prompt_hash"] for e in previous["examples"]] != [
                e["formatted_prompt_hash"] for e in selection["examples"]]:
            raise ValueError(f"{name}: frozen selection differs from the recorded one; use a new suite ID")
        _write(path, selection)
        manifest["datasets"][name] = {
            "selected": len(selection["examples"]),
            "selection_sha256": _sha([e["formatted_prompt_hash"] for e in selection["examples"]]),
            "tier": BENCHMARKS[name].tier,
            "domain": BENCHMARKS[name].domain,
        }
    if readiness is not None:
        _write(directory / "service_readiness.json", readiness)
    _write(directory / "manifest.json", manifest)
    (directory / "runs").mkdir(parents=True, exist_ok=True)
    return directory


def run_id_for(suite_id: str, dataset: str, row: int, attempt: int) -> str:
    slug = re.sub(r"[^A-Za-z0-9]", "", dataset)[:40]
    return f"{suite_id}__{slug}__r{row:05d}__a{attempt}"


def run_outcome(run_dir: Path) -> dict[str, Any]:
    state = _read(run_dir / "run_state.json", {}) or {}
    final = _read(run_dir / "final_result.json")
    status = state.get("status")
    outcome: dict[str, Any] = {"run_status": status, "has_final_result": isinstance(final, dict)}
    if isinstance(final, dict):
        outcome["final_answer"] = final.get("final_answer")
        outcome["failure_reason"] = final.get("failure_reason")
        outcome["answer_ready_seconds"] = (final.get("performance") or {}).get("answer_ready_seconds")
    return outcome


def search_calls(run_dir: Path) -> int:
    """Dispatched paid-search tool calls recorded in a run's event stream."""
    count = 0
    try:
        with (run_dir / "events.jsonl").open(encoding="utf-8") as stream:
            for line in stream:
                if '"TOOL_CALL_STARTED"' not in line:
                    continue
                event = json.loads(line)
                if event.get("event_type") == "TOOL_CALL_STARTED" and event.get("tool_name") in SEARCH_TOOLS:
                    count += 1
    except OSError:
        return 0
    return count


def suite_search_usage(directory: Path) -> int:
    runs = directory / "runs"
    return sum(search_calls(run) for run in runs.iterdir() if run.is_dir()) if runs.is_dir() else 0


def load_status(directory: Path, dataset: str) -> dict[str, Any]:
    return _read(directory / dataset / "status.json", {"dataset": dataset, "examples": {}})


def _record(directory: Path, dataset: str, row: int, entry: dict[str, Any]) -> None:
    status = load_status(directory, dataset)
    item = status["examples"].setdefault(str(row), {"row_position": row, "attempts": []})
    item["attempts"].append(entry)
    item["state"] = entry["state"]
    _write(directory / dataset / "status.json", status)


def example_state(directory: Path, dataset: str, row: int) -> str:
    item = load_status(directory, dataset)["examples"].get(str(row))
    return item["state"] if item else "READY"


def _classify(returncode: int | None, outcome: dict[str, Any], timed_out: bool, log_tail: str) -> str:
    if timed_out:
        return "TIMED_OUT"
    status = outcome.get("run_status")
    if status == "COMPLETED":
        return "COMPLETED"
    if status == "BUDGET_EXHAUSTED":
        return "BUDGET_EXHAUSTED"
    reason = f"{outcome.get('failure_reason') or ''} {log_tail}"
    if INFRASTRUCTURE_ERRORS.search(reason):
        return "BLOCKED_BY_SERVICE"
    return "FAILED"


def run_example(directory: Path, dataset: str, example: dict[str, Any], config: dict[str, Any], *,
                attempt: int) -> dict[str, Any]:
    """Execute one frozen example in a subprocess and persist its state."""
    row = int(example["row_position"])
    run_id = run_id_for(directory.name, dataset, row, attempt)
    runs = directory / "runs"
    if (runs / run_id).exists():
        raise ValueError(f"Run directory {run_id} already exists; it is never overwritten")
    command = [
        sys.executable, str(ROOT / "scripts" / "run_studio_dataset_task.py"),
        "--dataset", dataset, "--row", str(row),
        "--config", config["multi_agent_config"], "--agent-config", config["agent_config"],
        "--num-agents", str(config["num_agents"]), "--mode", config["mode"],
        "--tool-scheduler", config["tool_scheduler"], "--performance-profile", config["performance_profile"],
        "--worker-memory" if config["worker_memory"] else "--no-worker-memory",
        "--peer-communication" if config["peer_communication"] else "--no-peer-communication",
        "--estimate-updates" if config["estimate_updates"] else "--no-estimate-updates",
        "--follow-up-rounds", str(config["follow_up_rounds"]),
        "--expect-prompt-sha256", example["formatted_prompt_hash"],
        "--output-dir", str(runs), "--run-id", run_id,
    ]
    environment = dict(os.environ, OPENVLHARNESS_PYTHON_SANDBOX=config["python_sandbox"],
                       TRANSFORMERS_NO_ADVISORY_WARNINGS="1")
    log_path = directory / dataset / "logs" / f"{run_id}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    _record(directory, dataset, row, {"state": "RUNNING", "run_id": run_id, "attempt": attempt,
                                      "started_at": datetime.now(UTC).isoformat()})
    began = time.monotonic()
    timed_out = False
    with log_path.open("w", encoding="utf-8") as log:
        process = subprocess.Popen(command, cwd=ROOT, env=environment, stdout=log, stderr=subprocess.STDOUT,
                                   start_new_session=True)
        try:
            returncode = process.wait(timeout=config["run_timeout_seconds"])
        except subprocess.TimeoutExpired:
            timed_out = True
            import signal

            os.killpg(process.pid, signal.SIGTERM)
            try:
                returncode = process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                returncode = process.wait()
    tail = log_path.read_text(encoding="utf-8", errors="replace")[-4000:]
    outcome = run_outcome(runs / run_id)
    state = _classify(returncode, outcome, timed_out, tail)
    entry = {
        "state": state, "run_id": run_id, "attempt": attempt, "returncode": returncode,
        "wall_seconds": round(time.monotonic() - began, 3), "search_calls": search_calls(runs / run_id),
        "finished_at": datetime.now(UTC).isoformat(), **outcome,
    }
    if state not in {"COMPLETED"}:
        entry["log_tail"] = tail[-1500:]
    _record(directory, dataset, row, entry)
    return entry


def run_suite(suite_id: str, datasets: list[str] | None = None, *, max_runs: int | None = None,
              progress=print) -> dict[str, Any]:
    """Run every not-yet-terminal example of a frozen suite (resumable)."""
    directory = suite_dir(suite_id)
    manifest = _read(directory / "manifest.json")
    if manifest is None:
        raise ValueError(f"Suite {suite_id} has not been frozen (run `benchmarks select` first)")
    config = manifest["run_config"]
    identity = configuration_identity(config)
    if identity["fingerprint"] != manifest["configuration"]["fingerprint"]:
        raise ValueError("The agent or multi-agent configuration changed since this suite was frozen; "
                         "freeze a new suite ID instead of resuming")
    cap = int(manifest.get("search_call_cap", 0))
    import yaml

    settings = yaml.safe_load((ROOT / config["multi_agent_config"]).read_text())["multi_agent"]
    per_run = int(settings["workers"]["default"]["tool_calls"]) * int(config["num_agents"])
    names = datasets or list(manifest["datasets"])
    summary = {"launched": 0, "skipped_terminal": 0, "blocked_by_search_cap": 0, "states": {}}
    for name in names:
        if name not in manifest["datasets"]:
            raise ValueError(f"{name} is not part of suite {suite_id}")
        selection = _read(directory / name / "selected_examples.json")
        for example in selection["examples"]:
            row = int(example["row_position"])
            state = example_state(directory, name, row)
            if state in {"COMPLETED", "FAILED", "BUDGET_EXHAUSTED", "TIMED_OUT", "EVALUATED", "EVALUATION_PENDING"}:
                summary["skipped_terminal"] += 1
                continue
            if max_runs is not None and summary["launched"] >= max_runs:
                return summary
            used = suite_search_usage(directory)
            if used + per_run > cap:
                _record(directory, name, row, {"state": "BLOCKED_BY_AUTHORIZATION", "reason":
                        f"Paid search cap {cap} would be exceeded (used {used}, up to {per_run} per run)"})
                summary["blocked_by_search_cap"] += 1
                continue
            history = load_status(directory, name)["examples"].get(str(row), {}).get("attempts", [])
            attempt = 1 + len({a["run_id"] for a in history if a.get("run_id")})
            retries = 0
            while True:
                progress(f"[{suite_id}] {name} row {row} attempt {attempt} ...")
                entry = run_example(directory, name, example, config, attempt=attempt)
                summary["launched"] += 1
                summary["states"][entry["state"]] = summary["states"].get(entry["state"], 0) + 1
                progress(f"    -> {entry['state']} in {entry['wall_seconds']}s answer={str(entry.get('final_answer'))[:80]!r}")
                if entry["state"] != "BLOCKED_BY_SERVICE" or retries >= config["max_infrastructure_retries"]:
                    break
                retries += 1
                attempt += 1
    return summary


def suite_overview(suite_id: str) -> dict[str, Any]:
    directory = suite_dir(suite_id)
    manifest = _read(directory / "manifest.json")
    if manifest is None:
        raise ValueError(f"Suite {suite_id} not found")
    rows = []
    for name in manifest["datasets"]:
        selection = _read(directory / name / "selected_examples.json", {"examples": []})
        status = load_status(directory, name)
        states = [status["examples"].get(str(e["row_position"]), {}).get("state", "READY") for e in selection["examples"]]
        evaluation = _read(directory / name / "evaluation" / "summary.json")
        rows.append({"dataset": name, "selected": len(selection["examples"]),
                     "states": {s: states.count(s) for s in sorted(set(states))},
                     "evaluation_status": (evaluation or {}).get("status", "NOT_EVALUATED")})
    return {"suite_id": suite_id, "datasets": rows, "search_calls_used": suite_search_usage(directory),
            "search_call_cap": manifest.get("search_call_cap")}


__all__ = ["DEFAULT_RUN_CONFIG", "STATES", "SUITES", "freeze_suite", "run_suite", "suite_dir", "suite_overview"]


READINESS_CALLS = {
    "grounding": ("Visual_Grounding_Tool", {"image_id": "input_image_1", "query": "person"}),
    "ocr": ("OCR_Tool", {"image_id": "input_image_1"}),
    "depth": ("Depth_Estimation_Tool", {"image_id": "input_image_1"}),
    "camera_pose": ("Camera_Trajectory_Tool", {"image_ids": ["input_image_1", "input_image_2"]}),
    "zoom": ("Zoom_In_Tool", {"image_id": "input_image_1", "coords": [100, 100, 600, 600]}),
    "text_search": ("Text_Search_Tool", {"query": "Eiffel Tower height in metres"}),
    "web_visit": ("Webpage_Visit_Tool", {"urls": ["https://en.wikipedia.org/wiki/Eiffel_Tower"],
                                          "goal": "Find the height of the Eiffel Tower"}),
    "coding": ("Python_Coding_Agent_Tool", {"objective": "Compute the sum of the integers from 1 to 10"}),
}


def readiness(agent_config: str, images: tuple[Path, Path]) -> dict[str, Any]:
    """Capability-level probes: one real call per configured capability (not router health)."""
    import base64
    import mimetypes

    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    previous = os.environ.get("OPENVLHARNESS_PYTHON_SANDBOX")
    os.environ["OPENVLHARNESS_PYTHON_SANDBOX"] = previous or "required"
    from openvlharness.bootstrap import build_capabilities, load_agent_config, memory_factory
    from openvlharness.contracts import VirtualCall

    config = load_agent_config(str(ROOT / agent_config))
    capabilities = build_capabilities(config)
    make_memory = memory_factory(config["memory"])
    urls = []
    for image in images:
        mime = mimetypes.guess_type(image.name)[0] or "image/jpeg"
        urls.append(f"data:{mime};base64,{base64.b64encode(image.read_bytes()).decode()}")
    report: dict[str, Any] = {"agent_config": agent_config, "probed_at": datetime.now(UTC).isoformat(),
                              "capabilities": {}, "paid_search_calls": 0}
    configured = {name for name in capabilities}
    for key, (name, arguments) in READINESS_CALLS.items():
        if name not in configured:
            report["capabilities"][key] = {"status": "NOT_CONFIGURED", "tool": name}
            continue
        memory = make_memory()
        for index, url in enumerate(urls, start=1):
            memory.register_image(url, aliases=(f"input_image_{index}",))
        began = time.monotonic()
        try:
            result = capabilities[name].invoke(VirtualCall(f"readiness_{key}", name, dict(arguments)), memory)
            entry = {"status": "HEALTHY" if result.ok else "UNHEALTHY", "tool": name,
                     "seconds": round(time.monotonic() - began, 3)}
            if not result.ok:
                entry["error"] = str((result.error or {}).get("message") or result.error)[:300]
        except Exception as exc:  # noqa: BLE001 - probe failures are reported, not raised
            entry = {"status": "UNHEALTHY", "tool": name, "error": f"{type(exc).__name__}: {exc}"[:300]}
        if name in SEARCH_TOOLS:
            report["paid_search_calls"] += 1
        report["capabilities"][key] = entry
    if "Image_Search_Tool" not in configured:
        report["capabilities"]["image_search"] = {
            "status": "BLOCKED", "tool": "Image_Search_Tool",
            "reason": "No public image host: IMAGE_UPLOAD_PUBLIC_BASE_URL needs a running tunnel "
                      "(cloudflared is not installed on this host)"}
    report["python_sandbox"] = "bubblewrap" if __import__("shutil").which("bwrap") else "unavailable"
    if previous is None:
        os.environ.pop("OPENVLHARNESS_PYTHON_SANDBOX", None)
    report["serper_key_configured"] = bool(os.environ.get("SERPER_API_KEY"))
    return report
