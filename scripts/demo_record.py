#!/usr/bin/env python3
"""Execute the bounded advisor-demonstration recording manifest (one attempt per run).

Reads outputs/parsec_vl/demos/execution_manifest.json and runs every entry that has no
run directory yet, sequentially, through the real PARSEC-VL runtime:

* ``dataset`` entries use scripts/run_studio_dataset_task.py (official benchmark input,
  frozen prompt identity, sealed labels).
* ``custom`` entries use ``python -m openvlharness.multi_agent.run`` (task text + image).

Outcomes (status, wall time, return code) are appended to ``recording_log.jsonl``; failed
runs are kept and never retried automatically.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMOS = ROOT / "outputs" / "parsec_vl" / "demos"
RUNS = DEMOS / "runs"


def command(entry: dict, manifest: dict) -> list[str]:
    limits = manifest["limits"]
    options = ["--num-agents", str(entry["workers"]), "--tool-scheduler", entry["tool_scheduler"],
               "--worker-memory", "--estimate-updates", "--follow-up-rounds", "0",
               "--agent-config", limits["agent_config"], "--output-dir", str(RUNS), "--run-id", entry["run_id"]]
    if entry["workers"] > 1:
        options.append("--peer-communication")
    if entry.get("performance_profile"):
        options += ["--performance-profile", entry["performance_profile"]]
    if entry["kind"] == "dataset":
        return [sys.executable, str(ROOT / "scripts/run_studio_dataset_task.py"), "--dataset", entry["dataset"],
                "--row", str(entry["row"]), "--expect-prompt-sha256", entry["prompt_sha256"],
                "--config", limits["multi_agent_config"], *options]
    return [sys.executable, "-m", "openvlharness.multi_agent.run", "--config", limits["multi_agent_config"],
            "--task", entry["task"], "--image", entry["image"], *options]


SIGN_IMAGE = DEMOS / "inputs" / "sign_scene.png"
FIXED_METHODS = ("raw", "sequential", "parallel", "critical-path", "e5-further")
SPECULATION_METHODS = {"raw": ("off", None), "planning": ("e3", None), "fixed-speculation": ("e4", None),
                       "e5-baseline": ("e5", "baseline"), "e5-optimized": ("e5", "optimized"), "e5-further": ("e5", "further")}


def sign_reference(run_id: str, evidence: str) -> None:
    """Evaluator-only reference: the text the repository's scene generator draws on the sign."""
    from openvlharness.parsec_vl.fixture import SIGN_TEXT

    store = RUNS / ".references"
    store.mkdir(mode=0o700, exist_ok=True)
    (store / f"{run_id}.json").write_text(json.dumps({
        "schema_version": "studio.reference.v1", "run_id": run_id, "reference": SIGN_TEXT,
        "answer_type": "exact_text", "normalization_rule": "normalized_exact_text",
        "dataset": "sign scene (synthetic)", "reference_source": "text drawn by openvlharness.parsec_vl.fixture.create_sign_scene",
        "note": f"{evidence}: synthetic scene, not a benchmark row"}) + "\n")


def record_fixed(trials: int) -> None:
    """Demo 1 fixed workload: researcher-authored plan, REAL tools, five dispatch methodologies."""
    from openvlharness.parsec_vl.demo_replay import run_fixed_workload

    for trial in range(1, trials + 1):
        for method in FIXED_METHODS:  # interleaved per trial so drift affects every method alike
            run_id = f"demo1_fixed_{method}_t{trial}"
            if (RUNS / run_id).exists():
                continue
            _, result, wall = run_fixed_workload(RUNS, SIGN_IMAGE, method, run_id=run_id)
            sign_reference(run_id, "CONTROLLED PLAN + REAL TOOLS")
            print(f"{run_id}: {result['prediction']} {result['extra_records']['status']} {wall:.2f}s", flush=True)


def record_speculation(trials: int) -> None:
    """Demo 4 FIXTURE: fallback plan, adoption scenario and negative control, six methodologies."""
    from openvlharness.parsec_vl.controller import FURTHER_PLANNING, OPTIMIZED_PLANNING
    from openvlharness.parsec_vl.fixture import run_plan_fixture

    reset = {"planning_gate": "auto", "bounded_planning": False, "adaptive_rollouts": False, "calibrated_speculation": False,
             "dependency_ready": False, "structural_fast_paths": False, "speculation_uncertainty": 0.0}
    profiles = {"baseline": {}, "optimized": OPTIMIZED_PLANNING, "further": FURTHER_PLANNING}
    for trial in range(1, trials + 1):
        for scenario, readable in (("adopt", False), ("negative", True)):
            for method, (policy, profile) in SPECULATION_METHODS.items():
                run_id = f"demo4_{scenario}_{method}_t{trial}"
                if (RUNS / run_id).exists():
                    continue
                extra = ({"planning_config": {**reset, **profiles[profile]}, "duration_feedback": profile != "baseline"}
                         if profile else {})
                _, _, result, _ = run_plan_fixture(RUNS, policy=policy, workers=1, plan="fallback", readable=readable,
                                                   tool_delay=0.3, original_ocr_delay=0.6, rollouts=4000,
                                                   planning_processes=2, run_id=run_id, **extra)
                sign_reference(run_id, "FIXTURE")
                print(f"{run_id}: {result['prediction']} {result['extra_records']['status']}", flush=True)


REUSED = {  # benchmark-suite recordings shown alongside the fresh ones (copied; originals untouched)
    "bm654": ["bm654__VisBrowseBench__r00024__a1", "bm654__SparBenchtiny__r00974__a1"],
    "cmpoff": ["cmpoff__SparBenchtiny__r00974__a1"], "cmpe4": ["cmpe4__SparBenchtiny__r00974__a1"],
    "cmpe5opt": ["cmpe5opt__SparBenchtiny__r00974__a1"], "cmpe5fur": ["cmpe5fur__SparBenchtiny__r00974__a1"],
    "bm654w2": ["bm654w2__CountQA__r00315__a1"],
}


def reuse() -> None:
    import shutil

    store = RUNS / ".references"
    store.mkdir(mode=0o700, exist_ok=True)
    for suite, run_ids in REUSED.items():
        source = ROOT / "outputs" / "parsec_vl" / "benchmarks" / suite / "runs"
        for run_id in run_ids:
            if not (RUNS / run_id).exists():
                shutil.copytree(source / run_id, RUNS / run_id)
            record = source / ".references" / f"{run_id}.evaluation.json"
            if record.is_file():
                shutil.copy2(record, store / record.name)
            print(f"reused {suite}/{run_id}", flush=True)


# Spatial multiple-choice evaluators grade every row with the LLM when a judge is configured,
# even bare option letters. One demonstration run (MMSI-Bench 222, two workers: prediction "D",
# reference "A") was graded correct that way, so these benchmarks use the evaluators' own
# rule-based option matching here. Earlier suites gave identical results under both paths.
RULE_BASED = {"MMSIBench_wo_circular", "ERQA", "EmbSpatialBench", "MindCubeBench_tiny_raw_qa"}


def judge_for(dataset: str) -> str | None:
    return None if dataset in RULE_BASED else "configs/benchmarks/judge_local_qwen.yaml"


def evaluate() -> None:
    """Official evaluation of every fresh dataset demonstration run (one row per call)."""
    from evaluation_kit.dataset.parsec_evaluate import evaluate_runs

    for run in sorted(RUNS.glob("demo1_sign_real_*")):
        if not (RUNS / ".references" / f"{run.name}.json").is_file():
            sign_reference(run.name, "REAL")
            print(f"{run.name}: sign reference written", flush=True)
    for run in sorted(RUNS.glob("demo*_*")):
        task = run / "inputs" / "dataset_task.json"
        if not task.is_file() or (RUNS / ".references" / f"{run.name}.evaluation.json").is_file():
            continue
        dataset = json.loads(task.read_text())["dataset"]
        result = evaluate_runs(dataset, [run], DEMOS / "evaluations" / run.name, judge_config=judge_for(dataset),
                               publish_studio=True, accept_nonterminal=True)
        print(f"{run.name}: {result['status']} {result.get('per_row')}", flush=True)


def speculation_live(method: str, run_id: str, pace: float | None = None) -> None:
    """One live FIXTURE run of the Demo 4 adoption scenario (no model or GPU services).

    ``pace`` (seconds) slows the scripted model and tools so a live view can be watched
    mid-flight; it is a viewing aid, recorded in the run ID, and never used for measurements.
    """
    from openvlharness.parsec_vl.controller import FURTHER_PLANNING, OPTIMIZED_PLANNING
    from openvlharness.parsec_vl.fixture import run_plan_fixture

    scheduler, profile = {**SPECULATION_METHODS, "parallel": ("e1", None), "sequential": ("e0", None),
                          "critical-path": ("e2", None)}[method]
    reset = {"planning_gate": "auto", "bounded_planning": False, "adaptive_rollouts": False, "calibrated_speculation": False,
             "dependency_ready": False, "structural_fast_paths": False, "speculation_uncertainty": 0.0}
    profiles = {"baseline": {}, "optimized": OPTIMIZED_PLANNING, "further": FURTHER_PLANNING}
    extra = ({"planning_config": {**reset, **profiles[profile]}, "duration_feedback": profile != "baseline"}
             if profile else {})
    delays = {"tool_delay": pace, "original_ocr_delay": 2 * pace, "model_delay": pace} if pace else {"tool_delay": 0.3, "original_ocr_delay": 0.6}
    _, _, result, _ = run_plan_fixture(RUNS, policy=scheduler, workers=1, plan="fallback", readable=False,
                                       rollouts=4000, planning_processes=2, run_id=run_id, **delays, **extra)
    print(f"{run_id}: {result['prediction']} {result['extra_records']['status']}", flush=True)


def main(argv: list[str] | None = None) -> int:
    argv = list(argv or [])
    if argv[:1] == ["--reuse"]:
        reuse()
        return 0
    if argv[:1] == ["--evaluate"]:
        evaluate()
        return 0
    if argv[:1] == ["--fixed-live"]:
        from openvlharness.parsec_vl.demo_replay import run_fixed_workload

        _, result, wall = run_fixed_workload(RUNS, SIGN_IMAGE, argv[1], run_id=argv[2])
        print(f"{argv[2]}: {result['prediction']} {result['extra_records']['status']} {wall:.2f}s", flush=True)
        return 0
    if argv[:1] == ["--speculation-live"]:
        speculation_live(argv[1], argv[2], float(argv[3]) if len(argv) > 3 else None)
        return 0
    if argv[:1] == ["--fixed"]:
        record_fixed(int(argv[1]) if len(argv) > 1 else 5)
        return 0
    if argv[:1] == ["--speculation"]:
        record_speculation(int(argv[1]) if len(argv) > 1 else 3)
        return 0
    manifest = json.loads((DEMOS / "execution_manifest.json").read_text())
    selected = set(argv or [])
    log = DEMOS / "recording_log.jsonl"
    environment = dict(os.environ, OPENVLHARNESS_PYTHON_SANDBOX="required", TRANSFORMERS_NO_ADVISORY_WARNINGS="1")
    for entry in manifest["runs"]:
        if selected and entry["run_id"] not in selected:
            continue
        if (RUNS / entry["run_id"]).exists():
            print(f"skip {entry['run_id']} (already recorded)", flush=True)
            continue
        began = time.monotonic()
        output = DEMOS / "logs" / f"{entry['run_id']}.log"
        output.parent.mkdir(parents=True, exist_ok=True)
        print(f"run  {entry['run_id']} ...", flush=True)
        with output.open("w") as stream:
            try:
                code = subprocess.run(command(entry, manifest), cwd=ROOT, env=environment, stdout=stream,
                                      stderr=subprocess.STDOUT, timeout=manifest["limits"]["run_timeout_seconds"]).returncode
            except subprocess.TimeoutExpired:
                code = "timeout"
        state = json.loads((RUNS / entry["run_id"] / "run_state.json").read_text()).get("status") \
            if (RUNS / entry["run_id"] / "run_state.json").is_file() else None
        record = {"run_id": entry["run_id"], "returncode": code, "run_status": state,
                  "wall_seconds": round(time.monotonic() - began, 2), "finished_at": datetime.now(UTC).isoformat()}
        with log.open("a") as stream:
            stream.write(json.dumps(record) + "\n")
        print(f"     -> {record}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
