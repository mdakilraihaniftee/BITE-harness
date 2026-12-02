#!/usr/bin/env python3
"""Live comparison: run one example now with a chosen methodology AND with the original runtime.

Every session runs the same example twice (or 2 x --trials times), live, with the same model, tools,
worker count and inputs. One run uses the methodology you choose. The other uses the original runtime
(Raw, OFF: no PARSEC-VL scheduler, one tool call per model turn). The Advisor View animates each run
while it executes and then shows them side by side in its Performance comparison tab.

  bash scripts/demos/live_compare.sh --dataset CountQA --example 211 --method e5-further --workers 2
  bash scripts/demos/live_compare.sh --dataset SparBench_tiny --example 974 --method parallel
  bash scripts/demos/live_compare.sh --dataset RealWorldQA --example 5 --inspect     # show the task; no inference
  bash scripts/demos/live_compare.sh --image photo.jpg --question "What does the sign say?" --method e5-further
  bash scripts/demos/live_compare.sh --list-datasets | --list-methods | --sessions

Nothing is pre-recorded: both runs execute now against the local Qwen3-VL-8B and tool services.
Runs execute one after the other (never at the same time) so they do not compete for the GPU.
The order alternates across trials; --original-first changes which one starts.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import advisor_demo as demo

RUNS = demo.RUNS
SESSIONS = demo.DEMOS / "live_sessions"
RESULTS = demo.DEMOS / "live_compare"
ORIGINAL = "raw"
LOCAL_SERVICES = ["Qwen (8222)", "SAM3 (8086)", "OCR (8085)", "Depth/camera (8087)", "tool router (18103)"]
SEARCH_CALLS_PER_WORKER = 15  # conservative upper estimate per run, used only for the paid-search cap check
SEARCH_CAP = 1500
# Fixed-workload scenarios: both runs must perform the same operations, so the difference is execution only.
SCENARIOS = {
    "sign-plan": {
        "label": "Sign scene · fixed 4-action plan on the real OCR and SAM3 tools",
        "flag": "--fixed-live", "evidence": "CONTROLLED PLAN + REAL TOOLS",
        "methods": ("sequential", "parallel", "critical-path", "e5-baseline", "e5-further"),
        "services": ["SAM3 (8086)", "OCR (8085)", "tool router (18103)"],
        "about": ("Researcher-authored plan (OCR the whole image; ground the sign, crop it, OCR the crop) executed now on the "
                  "real tools. Decisions are scripted; the original issues the same four calls one per turn."),
    },
    "speculation": {
        "label": "Sign fallback scenario · scripted fixture (alternative branch needed)",
        "flag": "--speculation-live", "evidence": "FIXTURE",
        "methods": ("sequential", "parallel", "critical-path", "planning", "fixed-speculation",
                    "e5-baseline", "e5-optimized", "e5-further"),
        "services": [],
        "about": ("Scripted model and rule-based tools with injected delays (0.3 s per tool, 0.6 s full-image OCR). The sign "
                  "is unreadable at full size, so the fallback branch (ground, crop, OCR) is needed."),
    },
}
TERMINAL = ("COMPLETED", "FAILED", "BUDGET_EXHAUSTED", "CANCELLED")


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def session_link(studio, session_id: str, **fragment) -> str:
    """Signed Advisor View link that opens one live comparison session."""
    from urllib.parse import urlencode

    from openvlharness.studio import lifecycle

    link, _ = lifecycle.launch_link(studio, None)
    return f"{link}&{urlencode({'session': session_id, **fragment})}"


# ------------------------------------------------------------------------------------- listing
def list_datasets() -> int:
    from evaluation_kit.dataset.benchmark_catalog import BENCHMARKS
    from evaluation_kit.dataset.parsec import table_path

    print(f"{'Dataset':32} {'Domain':12} {'Task':26} Notes")
    for name, spec in sorted(BENCHMARKS.items(), key=lambda kv: (kv[1].domain, kv[0])):
        if not table_path(name).is_file():
            continue
        note = "paid web search (needs --allow-search)" if spec.domain == "search" else ""
        print(f"{name:32} {spec.domain:12} {spec.task_type:26} {note}")
    print("\n--example is the zero-based row position in the prepared table (as in run_studio_dataset_task.py).")
    print("Use --inspect to see the question and row count before running.")
    return 0


def list_methods() -> int:
    print(f"{'Method':18} {'Scheduler':13} Name")
    for key, (name, scheduler, profile) in demo.METHODS.items():
        role = "  <- the original; every session runs it for comparison" if key == ORIGINAL else ""
        print(f"{key:18} {scheduler + ('/' + profile if profile else ''):13} {name}{role}")
    return 0


def list_sessions() -> int:
    sessions = sorted(SESSIONS.glob("*.json"), reverse=True)
    if not sessions:
        print("No live comparison sessions yet.")
    for path in sessions[:20]:
        s = json.loads(path.read_text())
        runs = ", ".join(f"{r['method']}:{r['status']}" for r in s["runs"])
        print(f"{s['id']}  {s['example_label']}  {s['method']} vs original, {s['workers']} worker(s)  [{runs}]")
    return 0


# ------------------------------------------------------------------------------------- example
def resolve_example(args) -> dict:
    """The public, label-sealed identity of the example (no inference, no ground truth)."""
    if args.scenario:
        scenario = SCENARIOS[args.scenario]
        if any(m not in scenario["methods"] for m in args.methods):
            raise SystemExit(f"Scenario {args.scenario} supports: {', '.join(scenario['methods'])}")
        if args.workers != 1:
            raise SystemExit("Scenarios use one worker")
        return {"kind": "scenario", "scenario": args.scenario, "label": scenario["label"], "question": scenario["about"],
                "domain": "scenario", "evaluated": True}
    if args.image:
        image = Path(args.image).expanduser().resolve()
        if not image.is_file():
            raise SystemExit(f"Image not found: {image}")
        if not args.question:
            raise SystemExit("--image needs --question")
        return {"kind": "custom", "image": str(image), "question": args.question, "label": f"custom image {image.name}",
                "domain": "custom", "evaluated": False}
    if not args.dataset:
        raise SystemExit("Choose an example: --dataset NAME --example ROW (see --list-datasets), or --image and --question.")
    from evaluation_kit.dataset.benchmark_catalog import spec
    from evaluation_kit.dataset.parsec import (
        benchmark,
        build_public_task,
        load_local_dataset,
    )

    try:
        benchmark(args.dataset)
        dataset = load_local_dataset(args.dataset)
        rows = len(dataset.data)
        if args.sample_id is not None:
            matches = [i for i, value in enumerate(dataset.data["index"].astype(str)) if value == args.sample_id] \
                if "index" in dataset.data.columns else []
            if not matches:
                raise SystemExit(f"{args.dataset} has no sample with dataset index {args.sample_id!r}")
            args.example = matches[0]
        if not 0 <= args.example < rows:
            raise SystemExit(f"--example must be between 0 and {rows - 1} for {args.dataset} ({rows} rows)")
        prompt, metadata = build_public_task(dataset, args.dataset, args.example, seal=True)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"{args.dataset}: {exc}") from exc
    finally:
        dataset = None
    info = spec(args.dataset)
    return {"kind": "dataset", "dataset": args.dataset, "row": args.example, "rows": rows,
            "dataset_index": metadata.get("dataset_index"), "prompt_sha256": metadata["prompt_sha256"],
            "question": metadata.get("question"), "images": sum(1 for p in prompt if p["type"] == "image"),
            "task_type": metadata.get("task_type"), "answer_format": metadata.get("answer_format"),
            "domain": info.domain if info else "unknown", "label": f"{args.dataset} · row {args.example}",
            "evaluated": True}


def blockers_for(example: dict, args, runs: int) -> list[str]:
    if example["kind"] == "scenario":
        return demo._check(SCENARIOS[example["scenario"]]["services"])
    services = list(LOCAL_SERVICES)
    if example["domain"] == "search":
        if not args.allow_search:
            return [(f"{example['dataset']} uses paid web search (Serper). Add --allow-search to permit it "
                     f"(capped at {SEARCH_CAP:,} calls in total).")]
        services.append("Serper (paid search)")
    blockers = demo._check(services)
    if shutil.which("bwrap") is None:
        blockers.append("bubblewrap (bwrap) is not installed (needed for the sandboxed Python tool)")
    used = demo._search_usage()
    worst = used + runs * args.workers * SEARCH_CALLS_PER_WORKER
    if worst > SEARCH_CAP:
        blockers.append(f"Paid search allowance: {used} of {SEARCH_CAP:,} used; this session could need up to "
                        f"{runs * args.workers * SEARCH_CALLS_PER_WORKER} more")
    return blockers


# ------------------------------------------------------------------------------------- running
def command_for(example: dict, method: str, workers: int, run_id: str) -> list[str]:
    if example["kind"] == "scenario":
        return [sys.executable, str(ROOT / "scripts/demo_record.py"), SCENARIOS[example["scenario"]]["flag"], method, run_id]
    _, scheduler, profile = demo.METHODS[method]
    options = ["--num-agents", str(workers), "--tool-scheduler", scheduler, "--worker-memory", "--estimate-updates",
               "--follow-up-rounds", "0", "--agent-config", demo.AGENT_CONFIG, "--output-dir", str(RUNS), "--run-id", run_id]
    if profile:
        options += ["--performance-profile", profile]
    if workers > 1:
        options.append("--peer-communication")
    if example["kind"] == "custom":
        return [sys.executable, "-m", "openvlharness.multi_agent.run", "--task", example["question"],
                "--image", example["image"], *options]
    return [sys.executable, str(ROOT / "scripts/run_studio_dataset_task.py"), "--dataset", example["dataset"],
            "--row", str(example["row"]), "--expect-prompt-sha256", example["prompt_sha256"], *options]


def run_one(entry: dict, example: dict, workers: int, timeout: int, save) -> None:
    run_id = entry["run_id"]
    environment = dict(os.environ, OPENVLHARNESS_PYTHON_SANDBOX="required", TRANSFORMERS_NO_ADVISORY_WARNINGS="1")
    log = demo.DEMOS / "logs" / f"{run_id}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    entry.update(status="RUNNING", started_at=_now(), log=str(log.relative_to(ROOT)))
    save()
    print(f"\n▶ {demo.METHODS[entry['method']][0]} — trial {entry['trial']} — {run_id}", flush=True)
    began = time.monotonic()
    with log.open("w") as stream:
        try:
            code = subprocess.run(command_for(example, entry["method"], workers, run_id), cwd=ROOT, env=environment,
                                  stdout=stream, stderr=subprocess.STDOUT, timeout=timeout, check=False).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    state_file = RUNS / run_id / "run_state.json"
    status = json.loads(state_file.read_text()).get("status") if state_file.is_file() else "NOT_STARTED"
    if status not in TERMINAL:
        status = "FAILED" if status in ("RUNNING", "CREATED") else status
    entry.update(status=status, exit=code, wall_seconds=round(time.monotonic() - began, 2), finished_at=_now())
    save()
    print(f"  {status} (exit {code}) in {entry['wall_seconds']:.1f} s · log {entry['log']}", flush=True)


def evaluate(example: dict, run_id: str) -> None:
    if example["kind"] == "scenario":
        if (RUNS / run_id / "events.jsonl").is_file():
            from demo_record import sign_reference

            sign_reference(run_id, "FIXTURE" if example["scenario"] == "speculation" else "LIVE")
        return
    if not example["evaluated"] or not (RUNS / run_id / "events.jsonl").is_file():
        return
    from demo_record import judge_for

    from evaluation_kit.dataset.parsec_evaluate import evaluate_runs

    try:
        evaluate_runs(example["dataset"], [RUNS / run_id], demo.DEMOS / "evaluations" / run_id,
                      judge_config=judge_for(example["dataset"]), publish_studio=True, accept_nonterminal=True)
    except Exception as exc:  # noqa: BLE001 — an evaluation failure must not hide the measured runs
        print(f"  evaluation of {run_id} failed: {exc}", flush=True)


def comparable(rows: list[dict], fixed_plan: bool = False) -> bool:
    """True when every run made the same tool calls (same tools, same count) and the same number of model turns.

    In a fixed-plan scenario the original issues the plan's calls one per model turn by design, so only
    the tool calls must match there.
    """
    shapes = {(tuple(sorted(r["tools_called"])), None if fixed_plan else r["model_requests"]) for r in rows}
    return len(shapes) == 1


def summarize(session: dict) -> dict:
    from openvlharness.studio.demos import run_timeline

    recorded: dict[str, dict] = {}
    for method in (ORIGINAL, *session_methods(session)):
        ids = [r["run_id"] for r in session["runs"] if r["method"] == method
               and (RUNS / r["run_id"] / "events.jsonl").is_file() and (RUNS / r["run_id"] / "run_manifest.json").is_file()]
        summary = demo._summary(ids)
        for row in summary.get("runs", []):
            timeline = run_timeline(RUNS / row["run_id"])
            row["tools_called"] = [t["tool"] for t in timeline.get("tools", [])]
            row["tool_span_seconds"] = timeline.get("tool_span_seconds")
        recorded[method] = summary
    return recorded


def print_table(session: dict, recorded: dict) -> None:
    def cell(value, digits=2):
        return f"{value:.{digits}f}" if isinstance(value, (int, float)) and not isinstance(value, bool) else str(value if value is not None else "—")

    print("\n" + "=" * 100)
    print(f"Live comparison {session['id']} · {session['example_label']} · {session['workers']} worker(s)")
    print("=" * 100)
    header = f"{'Methodology':42} {'Status':10} {'Answer-ready s':>14} {'Model req':>9} {'Tool calls':>10} {'Overlap':>7} {'Queue s':>7}  Answer / correct"
    print(header)
    for method in (ORIGINAL, *session_methods(session)):
        for row in recorded[method].get("runs", []):
            ev = row.get("evaluation") or {}
            correct = {True: "correct", False: "incorrect"}.get(ev.get("correct"), "not evaluated")
            name = f"{demo.METHODS[method][0]}{' (original)' if method == ORIGINAL else ''}"
            print(f"{name[:42]:42} {row['status'] or '—':10} {cell(row['answer_ready_seconds']):>14} {row['model_requests']:>9} "
                  f"{row['physical_tool_calls']:>10} {row['overlapping_tool_pairs']:>7} {cell(row['queue_wait_seconds']):>7}  "
                  f"{str(row['final_answer'])[:28]} / {correct}")
    base = recorded[ORIGINAL].get("answer_ready_mean")
    print()
    for method in session_methods(session):
        chosen = recorded[method].get("answer_ready_mean")
        rows = recorded[ORIGINAL].get("runs", []) + recorded[method].get("runs", [])
        if not (base and chosen):
            print(f"{demo.METHODS[method][0]}: no speed comparison (a run did not complete).")
            continue
        ratio = base / chosen
        verdict = f"{ratio:.2f}× faster than the original" if ratio >= 1 else f"{1 / ratio:.2f}× slower than the original"
        same = "" if comparable(rows, session.get("scripted", False)) else "  [different work: the model chose different actions]"
        print(f"{demo.METHODS[method][0]}: {chosen:.2f} s vs original {base:.2f} s (answer-ready, mean) → {verdict}.{same}")


def session_methods(session: dict) -> list[str]:
    return session.get("methods") or [session["method"]]


# ------------------------------------------------------------------------------------- main
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dataset", help="Prepared dataset name (see --list-datasets)")
    parser.add_argument("--example", type=int, default=0, help="Zero-based row position in the dataset (default 0)")
    parser.add_argument("--sample-id", help="Select the example by its official dataset index instead of --example")
    parser.add_argument("--scenario", choices=sorted(SCENARIOS),
                        help="Fixed-workload scenario instead of a dataset row: both runs do the same operations")
    parser.add_argument("--image", help="Custom image instead of a dataset row (not evaluated)")
    parser.add_argument("--question", help="Question for --image")
    parser.add_argument("--method", default="e5-further",
                        help="Methodology compared with the original, a comma-separated list, or 'all': "
                             f"{', '.join(m for m in demo.METHODS if m != ORIGINAL)}")
    parser.add_argument("--workers", type=int, default=1, choices=(1, 2, 3, 4), help="Workers (agents) in both runs")
    parser.add_argument("--trials", type=int, default=1, choices=range(1, 6), metavar="1-5",
                        help="Runs per methodology; the order alternates each trial (default 1)")
    parser.add_argument("--original-first", action="store_true", help="Start each session with the original run")
    parser.add_argument("--timeout", type=int, default=900, help="Seconds allowed per run (default 900)")
    parser.add_argument("--allow-search", action="store_true", help="Permit paid Serper web search for search datasets")
    parser.add_argument("--port", type=int, default=demo.DEFAULT_PORT)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--inspect", action="store_true", help="Show the example and the planned runs; run nothing")
    parser.add_argument("--list-datasets", action="store_true")
    parser.add_argument("--list-methods", action="store_true")
    parser.add_argument("--sessions", action="store_true", help="List earlier live comparison sessions")
    args = parser.parse_args(argv)
    os.chdir(ROOT)
    if args.list_datasets:
        return list_datasets()
    if args.list_methods:
        return list_methods()
    if args.sessions:
        return list_sessions()
    choices = [m for m in demo.METHODS if m != ORIGINAL]
    if args.method == "all":
        args.methods = list(SCENARIOS[args.scenario]["methods"]) if args.scenario else choices
    else:
        args.methods = list(dict.fromkeys(m.strip() for m in args.method.split(",") if m.strip()))
    if ORIGINAL in args.methods:
        raise SystemExit("raw is the original runtime, which every session already runs. Choose PARSEC-VL methodologies "
                         "(see --list-methods).")
    unknown = [m for m in args.methods if m not in demo.METHODS]
    if unknown or not args.methods:
        raise SystemExit(f"Unknown methodology {', '.join(unknown) or '(none)'}; choose from: {', '.join(choices)} or all")
    args.method = args.methods[0]

    example = resolve_example(args)
    method_name = (demo.METHODS[args.method][0] if len(args.methods) == 1
                   else f"{len(args.methods)} methods ({', '.join(args.methods)})")
    print(f"Example: {example['label']}" + (f" (dataset index {example['dataset_index']}, {example['rows']} rows)"
                                             if example["kind"] == "dataset" else ""))
    print(f"Question: {(example.get('question') or '').strip()[:600]}")
    if example["kind"] == "dataset":
        print(f"Images: {example['images']} · task: {example['task_type']} ({example['answer_format']}) · "
              f"ground truth sealed; it is used only to score after both runs finish")
    print(f"Compare: {method_name} vs {demo.METHODS[ORIGINAL][0]} · {args.workers} worker(s) · {args.trials} trial(s) each")

    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S")
    session_id = f"c{stamp}"
    order = []
    for trial in range(1, args.trials + 1):  # the original runs once per trial; its position alternates
        pair = [ORIGINAL, *args.methods] if args.original_first == (trial % 2 == 1) else [*args.methods, ORIGINAL]
        order += [(method, trial) for method in pair]
    runs = [{"run_id": f"live_{session_id}_{method}_w{args.workers}_t{trial}", "method": method, "trial": trial,
             "status": "PENDING"} for method, trial in order]
    print("Planned runs (one at a time):\n  " + "\n  ".join(f"{r['run_id']}  ({demo.METHODS[r['method']][0]})" for r in runs))
    if args.inspect:
        print("Inspect only: nothing was run.")
        return 0

    blockers = blockers_for(example, args, len(runs))
    if blockers:
        print("Live comparison is unavailable:\n  - " + "\n  - ".join(blockers))
        print("Start a missing service with: bash scripts/service.sh <qwen|sam3|ocr|depth|router>")
        return 3

    shown = {k: example[k] for k in ("kind", "dataset", "row", "dataset_index", "domain", "images", "task_type", "scenario") if k in example}
    argv_text = " ".join(argv if argv is not None else sys.argv[1:])
    session = {"schema_version": "parsec.live-session.v1", "id": session_id, "created_at": _now(), "status": "RUNNING",
               "example": shown, "example_label": example["label"], "method": args.method, "methods": args.methods, "method_label": method_name,
               "original": ORIGINAL, "workers": args.workers, "trials": args.trials,
               "command": f"bash scripts/demos/live_compare.sh {argv_text}".strip(), "runs": runs, "recorded": {},
               "evidence": SCENARIOS[example["scenario"]]["evidence"] if example["kind"] == "scenario" else "LIVE",
               "scripted": example["kind"] == "scenario"}
    path = SESSIONS / f"{session_id}.json"
    save = lambda: _write(path, session)
    save()

    try:
        studio, process = demo._studio(args.port)
        live_link = session_link(studio, session_id, mode="live")
    except (SystemExit, OSError, RuntimeError) as exc:  # the runs do not depend on the viewer
        studio = process = live_link = None
        print(f"\nStudio unavailable ({exc}); running anyway. Open it later with: bash scripts/advisor_demo.sh --presentation")
    if live_link:
        print(f"\nWatch live (Advisor View): {live_link}", flush=True)
    if live_link and not args.no_browser and os.environ.get("DISPLAY"):
        from openvlharness.studio import lifecycle

        lifecycle.open_in_browser(live_link)

    interrupted = False
    try:
        for entry in runs:
            run_one(entry, example, args.workers, args.timeout, save)
    except KeyboardInterrupt:
        interrupted = True
        for entry in runs:
            if entry["status"] in ("PENDING", "RUNNING"):
                entry["status"] = "CANCELLED"
        print("\nInterrupted; the runs so far are kept.")
    if example["evaluated"]:
        print("\nScoring both answers against the sealed reference (after all runs, so scoring never overlaps a run)…", flush=True)
        for entry in runs:
            evaluate(example, entry["run_id"])
    recorded = summarize(session)
    rows = [row for method in (ORIGINAL, *args.methods) for row in recorded[method].get("runs", [])]
    session.update(recorded=recorded, same_work=comparable(rows, session["scripted"]) if rows else None, status="FINISHED", finished_at=_now())
    save()
    _write(RESULTS / f"{session_id}.json", session)
    with (demo.DEMOS / "live_runs.jsonl").open("a") as stream:
        for entry in runs:
            stream.write(json.dumps({"run_id": entry["run_id"], "session": session_id, "method": entry["method"],
                                     "workers": args.workers, "status": entry["status"], "exit": entry.get("exit"),
                                     "finished_at": entry.get("finished_at")}) + "\n")
    print_table(session, recorded)
    if studio is not None:
        print(f"\nComparison (Advisor View → Performance comparison): {session_link(studio, session_id, tab='performance')}")
    print(f"Saved: {(RESULTS / f'{session_id}.json').relative_to(ROOT)}")
    if process is not None:
        print(f"(Studio started on port {studio.port}; stop it with "
              f"`python scripts/studio_ctl.py --runs-dir {RUNS.relative_to(ROOT)} stop --port {studio.port}`)")
    ok = all(r["status"] == "COMPLETED" for r in runs)
    return 130 if interrupted else 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
