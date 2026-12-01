#!/usr/bin/env python3
"""PARSEC-VL advisor demonstrations: five curated investigations, methodology switching, replay and live.

  python scripts/advisor_demo.py --presentation               Studio with all five demonstrations (offline replay)
  python scripts/advisor_demo.py --example 1                  open demonstration 1 (recorded replay)
  python scripts/advisor_demo.py --example 1 --method raw     a specific recorded methodology
  python scripts/advisor_demo.py --example 1 --compare raw,e5-further [--kind fixed|adaptive]
  python scripts/advisor_demo.py --example 3 --live --method e5-further [--workers 2]
  python scripts/advisor_demo.py --list | --check | --freeze

Recorded replay needs no GPU, model, search or dataset download. Live execution checks the
required services first and keeps a failed live run's record instead of substituting a
recording. The frozen manifest (outputs/parsec_vl/demos/manifest.json) is the single source
for which recordings exist; ``--freeze`` rebuilds it from the recordings themselves.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import statistics
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
DEMOS = ROOT / "outputs" / "parsec_vl" / "demos"
RUNS = DEMOS / "runs"
MANIFEST = DEMOS / "manifest.json"
DEFAULT_PORT = 8820
AGENT_CONFIG = "configs/benchmarks/paper_tools_no_image_search.yaml"
SIGN_TASK = ("What does the sign say? Answer with the exact text. Use Execute_Action_Plan: read the whole image with OCR "
             "and, in parallel, ground the sign, zoom into it, and read the zoomed crop.")

# Display name -> (tool scheduler, E5 performance profile). Meanings are the runtime's own.
METHODS = {
    "raw": ("Raw / Original (OFF)", "off", None),
    "sequential": ("Sequential Scheduler (E0)", "e0", None),
    "parallel": ("Parallel FIFO (E1)", "e1", None),
    "critical-path": ("Critical-Path Scheduling (E2)", "e2", None),
    "planning": ("Planning Without Speculation (E3)", "e3", None),
    "fixed-speculation": ("Fixed Speculation (E4)", "e4", None),
    "e5-baseline": ("Original PARSEC-VL (E5 baseline)", "e5", "baseline"),
    "e5-optimized": ("Optimized PARSEC-VL (E5 optimized)", "e5", "optimized"),
    "e5-further": ("Further Optimized PARSEC-VL (E5 further)", "e5", "further"),
}
FIXED_NOTE = ("For a fixed declared plan, Sequential / Parallel FIFO / Critical-Path select the plan dispatch order "
              "(execution.scheduler.plan_dispatch = e0 / e1 / e2 under the plan protocol); Raw issues the same four "
              "calls one per model turn.")

DEMO_DEFINITIONS = [
    {
        "id": 1, "key": "visual-dependency", "title": "Visual Dependency Graph",
        "contribution": "Dependency-aware parallel tool scheduling and dependency-ready execution",
        "benchmark": "Sign-reading scene (synthetic image from the repository's fixture generator; not a benchmark row)",
        "question": "What does the sign say? Answer with the exact text.",
        "comparisons": {
            "fixed": {"label": "Fixed workload: one researcher-authored plan on the real tools",
                      "evidence": "CONTROLLED PLAN + REAL TOOLS", "pattern": "demo1_fixed_{method}_t{trial}",
                      "methods": ["raw", "sequential", "parallel", "critical-path", "e5-further"],
                      "default": ["sequential", "e5-further"], "primary": "e5-further", "note": FIXED_NOTE},
            "adaptive": {"label": "Natural investigation: real Qwen3-VL-8B explicitly asked to plan",
                         "evidence": "REAL (explicitly prompted to declare a plan)",
                         "runs": {"raw": ["demo1_sign_real_off_t1"], "e5-further": ["demo1_sign_real_e5further_t1"]},
                         "default": ["raw", "e5-further"], "primary": "e5-further",
                         "note": "The model chooses its own trajectory under each methodology; differences are not pure scheduler effects."},
        },
        "annotation": [
            "Researcher annotation (not model output): OCR on the whole image and visual grounding are independent, so the scheduler runs them at the same time.",
            "The crop depends on grounding's box and the crop OCR depends on the crop; each waits only for its own inputs.",
            "With the further profile the crop starts as soon as grounding's output is privately ready, before the grounding observation is committed; observations are still committed in deterministic order.",
            "When Qwen was explicitly asked to plan, it declared a valid parallel plan itself (its zoom used its own coordinates rather than grounding's box).",
        ],
        "limitation": "Natural benchmark investigations (226 runs) declared no plans; this plan was explicitly requested or researcher-authored.",
        "services": {"replay": [], "live": ["Qwen (8222)", "SAM3 (8086)", "OCR (8085)", "tool router (18103)"]},
    },
    {
        "id": 2, "key": "visual-search", "title": "Visual Search and Research",
        "contribution": "Multi-step visual search and deep research; worker-level concurrency of remote requests",
        "dataset": "VisBrowseBench", "row": 24,
        "comparisons": {
            "adaptive": {"label": "Natural investigation (official benchmark row)", "evidence": "REAL",
                         "runs": {"raw": ["demo2_visbrowse24_off_w1"], "e5-further": ["demo2_visbrowse24_e5further_w1"],
                                  "e5-further-2w": ["demo2_visbrowse24_e5further_w2"],
                                  "e5-further-reused": ["bm654__VisBrowseBench__r00024__a1"]},
                         "default": ["e5-further", "e5-further-2w"], "primary": "e5-further",
                         "note": "Each search depends on the previous answer, so one worker's searches are sequential; overlap appears only between workers."},
        },
        "annotation": [
            "Researcher annotation (not model output): the worker recognizes a book title in the image, grounds the book by that title, then follows a chain of four text searches.",
            "Each query uses the previous search result, so these remote requests are a genuine dependency chain inside one worker.",
            "With two workers, independent remote searches from different workers overlap freely; local GPU tools (one SAM3 slot) cannot.",
            "Search results and visited pages are shown exactly as returned; the auxiliary-model summary is labelled as model-generated.",
        ],
        "limitation": "Reverse image search is disabled on this host; the search judge is a local Qwen3-VL-8B, not the paper's GPT-4o. VisBrowse-Bench asks that decrypted questions not be published.",
        "services": {"replay": [], "live": ["Qwen (8222)", "SAM3 (8086)", "OCR (8085)", "tool router (18103)", "Serper (paid search)"]},
    },
    {
        "id": 3, "key": "spatial-reasoning", "title": "Multi-Image Spatial Reasoning",
        "contribution": "Multi-image spatial investigation: camera trajectory, depth, per-image grounding and sandboxed computation",
        "dataset": "SparBench_tiny", "row": 974,
        "comparisons": {
            "adaptive": {"label": "Natural investigation (official benchmark row)", "evidence": "REAL",
                         "runs": {"raw": ["demo3_spar974_off_w1"], "e5-further": ["demo3_spar974_e5further_w1"],
                                  "raw-reused": ["cmpoff__SparBenchtiny__r00974__a1"],
                                  "fixed-speculation-reused": ["cmpe4__SparBenchtiny__r00974__a1"],
                                  "e5-optimized-reused": ["cmpe5opt__SparBenchtiny__r00974__a1"],
                                  "e5-further-reused": ["cmpe5fur__SparBenchtiny__r00974__a1", "bm654__SparBenchtiny__r00974__a1"]},
                         "default": ["raw", "e5-further"], "primary": "raw",
                         "note": ("The model chooses its own trajectory under each methodology. In the fresh E5-further run it answered "
                                  "after a single tool call; the Raw run carried out the full multi-image investigation. The latency "
                                  "difference reflects that difference in work, not scheduling.")},
        },
        "annotation": [
            "Researcher annotation (not model output): three ordered views of one room; the camera trajectory relates the views.",
            "Grounding runs on the specific image each object appears in (Image 1: refrigerator and table; Image 2: chair and trash can).",
            "Those groundings are mutually independent, but the model requested them one per turn, so they ran sequentially.",
            "The final relation is computed by sandboxed Python over the recorded boxes, depth and camera poses; the computation waits for that evidence.",
        ],
        "limitation": "The model issued every call in its own turn; no plan was declared, so the spatial operations did not overlap.",
        "services": {"replay": [], "live": ["Qwen (8222)", "SAM3 (8086)", "Depth/camera (8087)", "tool router (18103)", "bubblewrap sandbox"]},
    },
    {
        "id": 4, "key": "planning-speculation", "title": "Planning and Speculation",
        "contribution": "Monte Carlo plan evaluation and budget-aware fixed versus selective speculation",
        "benchmark": "Sign-reading fallback scenario (deterministic FIXTURE: scripted model, rule-based tools)",
        "question": "What does the sign say? Answer with the exact text.",
        "comparisons": {
            "adopt": {"label": "Scenario A — the alternative is needed (sign unreadable at full resolution)",
                      "evidence": "FIXTURE", "pattern": "demo4_adopt_{method}_t{trial}",
                      "methods": ["raw", "planning", "fixed-speculation", "e5-baseline", "e5-optimized", "e5-further"],
                      "default": ["planning", "fixed-speculation", "e5-further"], "primary": "e5-further",
                      "note": "Same declared fallback plan and inputs; injected tool delays (0.3 s, 0.6 s full-image OCR)."},
            "negative": {"label": "Scenario B — negative control (sign readable; the alternative is wasted)",
                         "evidence": "FIXTURE", "pattern": "demo4_negative_{method}_t{trial}",
                         "methods": ["raw", "planning", "fixed-speculation", "e5-baseline", "e5-optimized", "e5-further"],
                         "default": ["raw", "fixed-speculation", "e5-further"], "primary": "fixed-speculation",
                         "note": "Speculative work started for an alternative that turned out to be unnecessary is cancelled and counted as waste."},
        },
        "annotation": [
            "Researcher annotation (not model output): the primary branch reads the full image; the alternative grounds the sign, crops it and reads the crop.",
            "Planning evaluates the candidate plans with Monte Carlo rollouts; E5 optimized/further stop early once the ranking is stable.",
            "Fixed speculation (E4) always starts the alternative; selective speculation (E5) decides from the evaluation and the remaining budget.",
            "In scenario B the speculative alternative is cancelled after the primary succeeds — the cost side of speculation.",
        ],
        "limitation": "FIXTURE: the plan is scripted, not generated by Qwen. For this two-candidate decision the measured gate kept planning in-process; CPU-process Monte Carlo scaling is shown in the Monte Carlo view.",
        "services": {"replay": [], "live": []},
    },
    {
        "id": 5, "key": "multi-agent", "title": "Multi-Agent Investigation",
        "contribution": "Coordinator and workers sharing models, tools and budgets; resource contention",
        "comparisons": {},
        "annotation": [
            "Researcher annotation (not model output): the coordinator assigns scopes, workers investigate in parallel, and the coordinator reconciles their reports.",
            "Workers run concurrently, but they share one SAM3 grounding slot: their grounding requests queue (see queue waiting in the timeline).",
            "More workers means more total computation (model requests and tool calls); it is not a fixed-workload speedup.",
        ],
        "limitation": "Worker responsibilities are chosen by the coordinator at run time; the 1- and 2-worker runs do different amounts of work.",
        "services": {"replay": [], "live": ["Qwen (8222)", "SAM3 (8086)", "tool router (18103)"]},
    },
]

HISTORICAL_RESULTS = [
    ("Independent waiting-task scheduling", "28.48× speedup at 32 scheduler workers", "SYNTHETIC", "docs/REPORT.md"),
    ("CPU-bound Monte Carlo evaluation", "≈12× speedup at 16 warm CPU processes (300,000 rollouts)", "SYNTHETIC",
     "results/reference/planning/multicore.json"),
    ("Fixed visual-tool dependency graph", "≈1.30–1.31× tool-span speedup", "FIXTURE", "docs/REPORT.md"),
    ("Initial E5 optimization", "14.2–19.2% lower four-worker fixture latency", "FIXTURE", "docs/PERFORMANCE_OPTIMIZATION.md"),
    ("Further E5 optimization", "7.0–8.1% lower one-worker parallel fixture latency", "FIXTURE", "docs/PERFORMANCE_OPTIMIZATION.md"),
    ("Dependency-ready execution", "Grounding-to-crop enqueue delay 424 ms → 1.7 ms", "FIXTURE", "docs/PERFORMANCE_OPTIMIZATION.md"),
    ("Corresponding answer-ready latency", "724 ms → 680 ms", "FIXTURE", "docs/PERFORMANCE_OPTIMIZATION.md"),
]


# ------------------------------------------------------------------------------------- freeze
def _sha(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def _source_identity() -> dict:
    from package_submission import submission_files

    files = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in submission_files(ROOT)}
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return {"git_head": head, "working_tree_source_sha256": hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest(),
            "files": len(files)}


def _evaluation(run_id: str) -> dict | None:
    """Evaluator-only outcome for the manifest (the manifest is read by the launcher, not by agents)."""
    from openvlharness.studio.reference import ReferenceResolver

    status = ReferenceResolver(RUNS / ".references").status(RUNS, run_id, evaluator=True)
    if status.get("official_evaluation"):
        official = status["official_evaluation"]
        row = official.get("row") or {}
        verdict = next((row[k] for k in ("hit", "exact_match", "correct", "score") if isinstance(row.get(k), (bool, int))
                        and (isinstance(row[k], bool) or row[k] in (0, 1))), None)
        return {"kind": "official", "correct": None if verdict is None else bool(verdict), "judge": official.get("judge_model"),
                "scope": official.get("evaluation_scope_note")}
    if status.get("evaluation"):
        return {"kind": "rule", "correct": status["evaluation"].get("correct"), "rule": status["evaluation"].get("rule")}
    return {"kind": status.get("state", "NOT_AVAILABLE").lower(), "correct": None}


def _summary(run_ids: list[str]) -> dict:
    from openvlharness.studio.demos import run_timeline

    rows = []
    for run_id in run_ids:
        timeline = run_timeline(RUNS / run_id)
        if not timeline.get("available"):
            continue
        task = json.loads((RUNS / run_id / "inputs" / "dataset_task.json").read_text()) \
            if (RUNS / run_id / "inputs" / "dataset_task.json").is_file() else {}
        manifest = json.loads((RUNS / run_id / "run_manifest.json").read_text())
        rows.append({"run_id": run_id, "status": timeline["status"], "final_answer": timeline["final_answer"],
                     "answer_ready_seconds": timeline["answer_ready_seconds"],
                     "resource_drained_seconds": timeline["resource_drained_seconds"],
                     "model_requests": timeline["model_requests"], "physical_tool_calls": timeline["physical_tool_calls"],
                     "tools": sorted({t["tool"] for t in timeline["tools"]}),
                     "overlapping_tool_pairs": timeline["overlapping_tool_pairs"],
                     "queue_wait_seconds": timeline["queue_wait_seconds"], "planning_seconds": timeline["planning_seconds"],
                     "speculative": timeline["speculative"], "dependency_ready": timeline["dependency_ready"],
                     "workers": manifest.get("worker_count"), "evaluation": _evaluation(run_id),
                     "dataset": task.get("dataset"), "official_sample_id": task.get("dataset_index")})
    if not rows:
        return {"runs": []}
    latencies = [r["answer_ready_seconds"] for r in rows if isinstance(r["answer_ready_seconds"], (int, float))]
    return {"runs": rows, "trials": len(rows),
            "answer_ready_mean": round(statistics.fmean(latencies), 4) if latencies else None,
            "answer_ready_sd": round(statistics.stdev(latencies), 4) if len(latencies) > 1 else None,
            "correct": sum(1 for r in rows if (r["evaluation"] or {}).get("correct")), }


def _demo5_runs() -> dict:
    """Demo 5: the successful fresh two-worker candidate with the most tool work (all attempts listed)."""
    attempts = [("mmsi222", "MMSIBench_wo_circular", 222), ("countqa0211", "CountQA", "countqa_0211_q2"),
                ("spar974", "SparBench_tiny", 974)]
    candidates = []
    for key, dataset, sample in attempts:
        two = f"demo5_{key}_e5further_w2"
        one = f"demo5_{key}_e5further_w1" if key != "spar974" else "demo3_spar974_e5further_w1"
        if not (RUNS / two).is_dir():
            continue
        summary = _summary([two])["runs"]
        if not summary:
            continue
        row = summary[0]
        candidates.append({"key": key, "dataset": dataset, "sample": sample, "two_worker": two, "one_worker": one,
                           "correct": (row["evaluation"] or {}).get("correct"), "tools": row["physical_tool_calls"],
                           "queue_wait": row["queue_wait_seconds"], "overlap": row["overlapping_tool_pairs"]})
    # Resource contention (scheduler queue waiting) is the mechanism this demonstration explains.
    chosen = sorted([c for c in candidates if c["correct"]], key=lambda c: (-c["queue_wait"], -c["overlap"], -c["tools"]))
    return {"attempts": candidates, "chosen": chosen[0] if chosen else None}


def freeze() -> dict:
    """Build the authoritative manifest from the recordings on disk."""
    demos = []
    for definition in DEMO_DEFINITIONS:
        demo = {k: v for k, v in definition.items() if k not in ("comparisons",)}
        comparisons = {}
        if definition["id"] == 5:
            selection = _demo5_runs()
            demo["selection"] = selection
            if selection["chosen"]:
                chosen = selection["chosen"]
                demo["dataset"], demo["sample"] = chosen["dataset"], chosen["sample"]
                ordered = [chosen] + [c for c in selection["attempts"] if c is not chosen and c["correct"]]
                labels = {"spar974": "SparBench 974 (3 views): concurrency between workers",
                          "countqa0211": "CountQA countqa_0211_q2: workers queue for one SAM3 slot",
                          "mmsi222": "MMSI-Bench 222 (6 views): two workers on a multi-image question"}
                kinds = {}
                for candidate in ordered:
                    runs = {"e5-further-1w": [candidate["one_worker"]], "e5-further-2w": [candidate["two_worker"]]}
                    if candidate["key"] == "countqa0211":
                        runs["e5-further-2w-reused"] = ["bm654w2__CountQA__r00315__a1"]
                    kinds[candidate["key"]] = {
                        "label": labels.get(candidate["key"], candidate["key"]), "evidence": "REAL", "runs": runs,
                        "default": ["e5-further-1w", "e5-further-2w"], "primary": "e5-further-2w",
                        "dataset": candidate["dataset"], "sample": candidate["sample"],
                        "note": "Two workers do more total work (model requests and tool calls); this is not a fixed-workload speedup."}
                definition = {**definition, "comparisons": kinds}
        for kind, spec in definition["comparisons"].items():
            methods = {}
            if "pattern" in spec:
                for method in spec["methods"]:
                    ids = sorted(p.name for p in RUNS.glob(spec["pattern"].format(method=method, trial="*")))
                    if ids:
                        methods[method] = _summary(ids)
            else:
                for method, ids in spec["runs"].items():
                    present = [i for i in ids if (RUNS / i).is_dir()]
                    if present:
                        methods[method] = _summary(present)
            comparison = {k: v for k, v in spec.items() if k not in ("runs", "pattern")}
            comparison["recorded"] = methods
            first = next((r["run_id"] for v in methods.values() for r in v["runs"]
                          if (RUNS / r["run_id"] / "inputs" / "dataset_task.json").is_file()), None)
            if first:
                task = json.loads((RUNS / first / "inputs" / "dataset_task.json").read_text())
                comparison["identity"] = {k: task.get(k) for k in ("dataset", "row_position", "dataset_index", "prompt_sha256",
                                                                    "image_count", "task_type", "answer_format")}
                comparison["identity"]["input_images"] = [i.get("identity") for i in task.get("images", [])]
            if comparison.get("primary") not in methods:
                comparison["primary"] = next(iter(methods), None)
            comparison["comparison_type"] = "fixed_workload" if kind in ("fixed", "adopt", "negative") else "adaptive"
            measured = {m: v["answer_ready_mean"] for m, v in methods.items() if v.get("answer_ready_mean") is not None}
            comparison["fastest_measured"] = min(measured, key=measured.get) if measured else None
            comparisons[kind] = comparison
        demo["comparisons"] = comparisons
        if definition.get("dataset"):
            task_files = [RUNS / r / "inputs" / "dataset_task.json" for c in comparisons.values() for v in c["recorded"].values()
                          for r in [x["run_id"] for x in v["runs"]]]
            task = next((json.loads(p.read_text()) for p in task_files if p.is_file()), {})
            demo["identity"] = {k: task.get(k) for k in ("dataset", "split", "row_position", "dataset_index", "prompt_sha256",
                                                         "dataset_revision", "image_count", "task_type", "answer_format")}
            demo["identity"]["input_images"] = [i.get("identity") for i in task.get("images", [])]
        else:
            demo["identity"] = {"input_images": [f"sha256:{_sha(DEMOS / 'inputs' / 'sign_scene.png')}"],
                                "image": "outputs/parsec_vl/demos/inputs/sign_scene.png"}
        demos.append(demo)
    montecarlo = {"reference": json.loads((ROOT / "results/reference/planning/multicore.json").read_text())}
    fresh = sorted((ROOT / "outputs/parsec_vl/verification").glob("*/planning/multicore.json"))
    if fresh:
        montecarlo["fresh_verification"] = {"path": str(fresh[-1].relative_to(ROOT)), **json.loads(fresh[-1].read_text())}
    manifest = {
        "schema_version": "parsec.demo-manifest.v1", "frozen_at": datetime.now(UTC).isoformat(),
        "purpose": "Curated advisor demonstrations (selected for presentation quality; not representative held-out evaluation).",
        "methods": {k: {"label": v[0], "tool_scheduler": v[1], "performance_profile": v[2]} for k, v in METHODS.items()},
        "demos": demos, "montecarlo": montecarlo,
        "historical_results": [{"contribution": c, "result": r, "evidence": e, "source": s} for c, r, e, s in HISTORICAL_RESULTS],
        "source_identity": _source_identity(), "runs_dir": str(RUNS.relative_to(ROOT)),
        "configuration_differences": ["Image Search withheld (no public image host)",
                                      "Search judge: local Qwen3-VL-8B instead of GPT-4o",
                                      "Qwen served on one GPU at a 131,072-token context"],
    }
    MANIFEST.write_text(json.dumps(manifest, indent=1, ensure_ascii=False, default=str) + "\n")
    return manifest


# ------------------------------------------------------------------------------------- studio
def _manifest() -> dict:
    if not MANIFEST.is_file():
        raise SystemExit("The demonstration manifest is missing. Run `python scripts/advisor_demo.py --freeze` "
                         "after recording (see docs/ADVISOR_DEMONSTRATION.md).")
    manifest = json.loads(MANIFEST.read_text())
    missing = [r["run_id"] for d in manifest["demos"] for c in d["comparisons"].values() for v in c["recorded"].values()
               for r in v["runs"] if not (RUNS / r["run_id"] / "events.jsonl").is_file()]
    if missing:
        raise SystemExit(f"{len(missing)} recorded run(s) listed in the manifest are missing, e.g. {missing[0]}.")
    return manifest


def _studio(port: int):
    from run_with_live_studio import ensure_studio

    session, process, notes = ensure_studio(RUNS, "127.0.0.1", port)
    for note in notes:
        print(note)
    return session, process


def _link(session, **fragment) -> str:
    from openvlharness.studio import lifecycle

    link, _ = lifecycle.launch_link(session, fragment.pop("run", None))
    extra = urlencode({k: v for k, v in fragment.items() if v})
    return f"{link}&{extra}" if extra else link


def _check(services: list[str]) -> list[str]:
    """Return human-readable blockers for the named services (no paid calls)."""
    from urllib.request import urlopen

    ports = {"Qwen (8222)": "http://127.0.0.1:8222/health", "SAM3 (8086)": "http://127.0.0.1:8086/health",
             "OCR (8085)": "http://127.0.0.1:8085/health", "Depth/camera (8087)": "http://127.0.0.1:8087/health",
             "tool router (18103)": "http://127.0.0.1:18103/health"}
    blockers = []
    for service in services:
        if service in ports:
            try:
                with urlopen(ports[service], timeout=3) as response:
                    if response.status != 200:
                        blockers.append(f"{service} returned HTTP {response.status}")
            except OSError:
                blockers.append(f"{service} is not reachable")
        elif service.startswith("Serper"):
            from dotenv import dotenv_values

            if not dotenv_values(ROOT / ".env").get("SERPER_API_KEY"):
                blockers.append("SERPER_API_KEY is not configured")
        elif service.startswith("bubblewrap") and shutil.which("bwrap") is None:
            blockers.append("bubblewrap (bwrap) is not installed")
    return blockers


def _search_usage() -> int:
    from evaluation_kit.dataset.benchmark_runs import search_calls

    total = sum(search_calls(run) for run in RUNS.iterdir() if run.is_dir())
    for suite in (ROOT / "outputs/parsec_vl/benchmarks").glob("*/runs"):
        total += sum(search_calls(run) for run in suite.iterdir() if run.is_dir())
    return total + 2  # readiness probe


def live(demo: dict, method: str, workers: int, session, kind: str | None = None, pace: float | None = None) -> int:
    from openvlharness.studio import lifecycle

    if method not in METHODS:
        raise SystemExit(f"Unknown methodology {method!r}; choose one of {', '.join(METHODS)}")
    services = demo["services"]["live"]
    if demo["id"] == 1 and kind == "fixed":
        services = [s for s in services if not s.startswith("Qwen")]
    blockers = _check(services)
    if demo["id"] == 2:
        used = _search_usage()
        if used + 12 * workers > 1500:
            blockers.append(f"Paid search allowance: {used} of 1,500 used")
    if blockers:
        print("Live execution is unavailable:\n  - " + "\n  - ".join(blockers))
        print(f"Use the verified recorded replay instead: python scripts/advisor_demo.py --example {demo['id']}")
        return 3
    _, scheduler, profile = METHODS[method]
    stamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    if pace and demo["id"] != 4:
        raise SystemExit("--pace applies only to the scripted speculation fixture (04_planning_speculation.sh)")
    run_id = f"live_demo{demo['id']}_{method}_w{workers}_{stamp}{'_paced' if pace else ''}"
    environment = dict(os.environ, OPENVLHARNESS_PYTHON_SANDBOX="required", TRANSFORMERS_NO_ADVISORY_WARNINGS="1")
    options = ["--num-agents", str(workers), "--tool-scheduler", scheduler, "--worker-memory", "--estimate-updates",
               "--follow-up-rounds", "0", "--agent-config", AGENT_CONFIG, "--output-dir", str(RUNS), "--run-id", run_id]
    if profile:
        options += ["--performance-profile", profile]
    if workers > 1:
        options.append("--peer-communication")
    if demo["id"] == 1 and kind == "fixed":
        from openvlharness.parsec_vl.demo_replay import METHOD_SETTINGS

        if method not in METHOD_SETTINGS:
            raise SystemExit(f"The fixed workload supports: {', '.join(METHOD_SETTINGS)}")
        command = [sys.executable, str(ROOT / "scripts/demo_record.py"), "--fixed-live", method, run_id]
    elif demo["id"] == 4:
        command = [sys.executable, str(ROOT / "scripts/demo_record.py"), "--speculation-live", method, run_id] + ([str(pace)] if pace else [])
    elif demo["id"] == 1:
        command = [sys.executable, "-m", "openvlharness.multi_agent.run", "--task", SIGN_TASK, "--image",
                   str(DEMOS / "inputs" / "sign_scene.png"), *options]
    else:
        identity = (demo["comparisons"].get(kind) or {}).get("identity") or demo["identity"]
        command = [sys.executable, str(ROOT / "scripts/run_studio_dataset_task.py"), "--dataset", identity["dataset"],
                   "--row", str(identity["row_position"]), "--expect-prompt-sha256", identity["prompt_sha256"], *options]
    link, _ = lifecycle.launch_link(session, run_id)
    print(f"Live investigation {run_id} ({METHODS[method][0]}, {workers} worker(s)).\nWatch it live: {link}", flush=True)
    log = DEMOS / "logs" / f"{run_id}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    began = time.monotonic()
    with log.open("w") as stream:
        try:
            code = subprocess.run(command, cwd=ROOT, env=environment, stdout=stream, stderr=subprocess.STDOUT, timeout=900).returncode
        except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
            code = "timeout" if isinstance(exc, subprocess.TimeoutExpired) else "interrupted"
    state = json.loads((RUNS / run_id / "run_state.json").read_text()).get("status") if (RUNS / run_id / "run_state.json").is_file() else "NOT_STARTED"
    print(f"Live run finished: status {state}, exit {code}, {time.monotonic() - began:.1f}s; log {log.relative_to(ROOT)}")
    evaluation = evaluate_live(demo, run_id, kind) if state in ("COMPLETED", "FAILED", "BUDGET_EXHAUSTED") else None
    record = {"run_id": run_id, "demo": demo["id"], "method": method, "workers": workers, "status": state, "exit": code,
              "evaluation": evaluation, "finished_at": datetime.now(UTC).isoformat()}
    with (DEMOS / "live_runs.jsonl").open("a") as stream:
        stream.write(json.dumps(record) + "\n")
    print(f"Evaluation: {evaluation}" if evaluation else "No evaluation (run did not reach a terminal state).")
    if state != "COMPLETED":
        print(f"The failed live record is kept. Recorded replay: python scripts/advisor_demo.py --example {demo['id']}")
    return 0 if state == "COMPLETED" else 1


def evaluate_live(demo: dict, run_id: str, kind: str | None = None) -> dict | None:
    if demo.get("dataset"):
        from evaluation_kit.dataset.parsec_evaluate import evaluate_runs

        identity = (demo["comparisons"].get(kind) or {}).get("identity") or demo["identity"]
        from demo_record import judge_for

        result = evaluate_runs(identity["dataset"], [RUNS / run_id], DEMOS / "evaluations" / run_id,
                               judge_config=judge_for(identity["dataset"]), publish_studio=True, accept_nonterminal=True)
        return {"status": result["status"], "per_row": result.get("per_row"), "judge": result.get("judge_model")}
    from demo_record import sign_reference

    sign_reference(run_id, {1: "LIVE", 4: "FIXTURE"}.get(demo["id"], "LIVE"))
    return _evaluation(run_id)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--presentation", action="store_true", help="Start the Studio with all demonstrations (default)")
    parser.add_argument("--example", type=int, choices=range(1, 6), metavar="1-5")
    parser.add_argument("--method", help=f"Methodology: {', '.join(METHODS)}")
    parser.add_argument("--compare", help="Comma-separated methodologies to show side by side")
    parser.add_argument("--kind", help="Comparison within the demonstration (e.g. fixed, adaptive, adopt, negative, workers)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", action="store_true", help="Recorded replay (default)")
    mode.add_argument("--live", action="store_true", help="Run the investigation now with the current runtime")
    parser.add_argument("--workers", type=int, default=1, choices=(1, 2, 3, 4))
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--list", action="store_true", help="List demonstrations and recorded methodologies")
    parser.add_argument("--check", action="store_true", help="Check live-execution services (no paid calls)")
    parser.add_argument("--freeze", action="store_true", help="Rebuild the manifest from the recordings")
    parser.add_argument("--section", choices=("montecarlo", "summary"), help="Open a supplementary view")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--technical", action="store_true", help="Open the full Technical View instead of the Advisor View")
    parser.add_argument("--play", action="store_true", help="Start the Advisor View replay from the beginning automatically")
    parser.add_argument("--pace", type=float, help="Live speculation fixture only: seconds per scripted model/tool step (viewing aid)")
    args = parser.parse_args(argv)
    os.chdir(ROOT)
    if args.freeze:
        manifest = freeze()
        print(f"Manifest written: {MANIFEST.relative_to(ROOT)} ({len(manifest['demos'])} demonstrations)")
        return 0
    manifest = _manifest()
    demos = {d["id"]: d for d in manifest["demos"]}
    if args.list:
        for demo in manifest["demos"]:
            print(f"{demo['id']}. {demo['title']} — {demo['contribution']}")
            for kind, comparison in demo["comparisons"].items():
                recorded = ", ".join(f"{m} ×{v.get('trials', 0)}" for m, v in comparison["recorded"].items())
                print(f"   [{kind}] {comparison['label']} ({comparison['evidence']}): {recorded}")
        return 0
    if args.check:
        for demo in manifest["demos"]:
            blockers = _check(demo["services"]["live"])
            print(f"{demo['id']}. {demo['title']}: {'live ready' if not blockers else '; '.join(blockers)}")
        print(f"Paid search calls used: {_search_usage()} of 1,500 authorized")
        return 0
    demo = demos.get(args.example) if args.example else None
    kind = args.kind
    if demo and kind and kind not in demo["comparisons"]:
        raise SystemExit(f"Demonstration {demo['id']} has comparisons: {', '.join(demo['comparisons'])}")
    if demo and not kind:
        kind = next(iter(demo["comparisons"]), None)
    requested = [m.strip() for m in (args.compare or args.method or "").split(",") if m.strip()]
    if demo and requested and not args.live:
        recorded = demo["comparisons"][kind]["recorded"]
        unknown = [m for m in requested if m not in recorded]
        if unknown:
            available = ", ".join(recorded)
            hint = " Run it live with --live --method <m>." if all(m in METHODS for m in unknown) else ""
            raise SystemExit(f"No recording of {', '.join(unknown)} for demonstration {demo['id']} [{kind}]. "
                             f"Recorded: {available}.{hint}")
    session, process = _studio(args.port)
    if args.live:
        if not demo:
            raise SystemExit("--live needs --example N")
        method = requested[0] if requested else "e5-further"
        return live(demo, method, args.workers, session, kind, args.pace)
    fragment = {"demo": str(demo["id"]) if demo else "", "kind": kind or "",
                "section": args.section or "", "view": "technical" if args.technical else "",
                "play": "1" if args.play else ""}
    if demo and len(requested) > 1:
        fragment["compare"] = ",".join(requested)
    elif demo and requested:
        fragment["method"] = requested[0]
    elif demo and kind:  # default: the verified recorded replay of this demonstration
        fragment["method"] = demo["comparisons"][kind].get("primary") or ""
    link = _link(session, **fragment)
    print("PARSEC-VL Advisor Demonstration — recorded replay (no GPU, model or search needed)")
    print(f"Opens in {'Technical' if args.technical else 'Advisor'} View; switch views with the "
          "Advisor View | Technical View control at the top right.\n")
    for line in ("1 · Dependency-aware execution   bash scripts/demos/01_visual_dependency.sh",
                 "2 · Planning & speculation      bash scripts/demos/04_planning_speculation.sh",
                 "3 · Multicore Monte Carlo       bash scripts/demos/monte_carlo.sh",
                 "4 · Multi-image spatial         bash scripts/demos/03_spatial_reasoning.sh",
                 "5 · Multi-agent resources       bash scripts/demos/05_multi_agent.sh",
                 "+ Visual search (extra)         bash scripts/demos/02_visual_search.sh"):
        print(f"  {line}")
    print()
    print(f"Open: {link}")
    if process is not None:
        print(f"(Studio started on port {session.port}; stop it with "
              f"`python scripts/studio_ctl.py --runs-dir {RUNS.relative_to(ROOT)} stop --port {session.port}`)")
    if not args.no_browser and os.environ.get("DISPLAY"):
        from openvlharness.studio import lifecycle

        lifecycle.open_in_browser(link)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
