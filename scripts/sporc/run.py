"""Run RIT readiness and campaigns from a tracked rc-kit Slurm job."""

import argparse
import fcntl
import math
import os
import platform
import re
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

from openvlharness.parsec_vl.agentic import OUTPUT_ROOT, services
from openvlharness.parsec_vl.agentic.checkpoints import (
    atomic_write_json,
    read_json,
    read_jsonl,
)
from openvlharness.parsec_vl.agentic.run_identity import (
    REPO,
    file_sha256,
    fingerprint,
    utc_now,
)
from scripts.download_models import MODELS
from scripts.sporc import assets, gpus
from scripts.sporc.supervisor import Supervisor

ROOT = REPO / OUTPUT_ROOT
EXPERIMENTS = "scripts/parsec_vl/experiments"
LAUNCHERS = f"{EXPERIMENTS}/launchers"
PROFILE_PATH = Path("main/E00_system_profile/duration_estimates.json")
RUN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
ARCHITECTURES = {"sporc": "x86_64", "tigris": "aarch64"}
TIGRIS_GCC_BIN = Path(
    "/.autofs/tools/spack/opt/spack/linux-rhel9-neoverse_v2/gcc-11.4.1/"
    "gcc-12.3.1-py4r4jme2e4tmltm6j3n2gcpzl5oamtk/bin"
)
TIGRIS_SMOKE_STRUCTURE = "resource_delayed_observation"
TIGRIS_SMOKE_EXAMPLE = "countqa_0170_q0"
TIGRIS_SMOKE_SELECTION = (
    "TIGRIS smoke-only positive control on the development vent image: use object and vent grounding, "
    "then require a depth image if vents are detected or a center crop otherwise."
)

SERVICE_IMPORTS = {
    "vllm": "import torch, torchvision, vllm, transformers, huggingface_hub",
    "sam3": "import torch, torchvision, sam3, pycocotools.mask, cv2",
    "da3": "import torch, torchvision, depth_anything_3.api, xformers.ops, cv2",
    "ortools": """
from ortools import __version__
from ortools.sat.python import cp_model
assert __version__ == '9.14.6206'
model = cp_model.CpModel()
x = model.new_bool_var('x')
model.maximize(x)
solver = cp_model.CpSolver()
assert solver.solve(model) == cp_model.OPTIMAL and solver.value(x) == 1
""",
}
TIGRIS_DA3_EXPORT_CHECK = """
from importlib.util import find_spec
from depth_anything_3.utils.export import export

assert find_spec("pycolmap") is None, "Unexpected PyCOLMAP in the locked TIGRIS environment"
assert find_spec("open3d") is None, "Unexpected Open3D in the locked TIGRIS environment"
try:
    export(object(), "colmap", ".")
except RuntimeError as exc:
    assert str(exc) == "COLMAP export requires the optional pycolmap package", str(exc)
else:
    raise RuntimeError("COLMAP export must reject a missing optional PyCOLMAP")
try:
    import depth_anything_3.bench
except RuntimeError as exc:
    assert "requires the optional Open3D package" in str(exc), str(exc)
else:
    raise RuntimeError("DA3 benchmarks must report a missing optional Open3D")
"""


def checked_job() -> tuple[int, Path]:
    cluster = os.environ.get("CLUSTER")
    job = os.environ.get("SLURM_JOB_ID", "")
    restart = os.environ.get("SLURM_RESTART_COUNT", "0")
    if os.environ.get("PARSEC_SPORC") != "1" or not job.isdecimal() or not restart.isdecimal():
        raise RuntimeError("Submit this operation through rc/submit.sh on RIT")
    if cluster not in ARCHITECTURES or platform.machine() != ARCHITECTURES[cluster]:
        raise RuntimeError("Job CPU architecture does not match the rc-kit target")
    if subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"], text=True).strip():
        raise RuntimeError("RIT jobs require a clean tracked checkout at the reviewed commit")
    output = REPO / "logs" / cluster / "parsec" / f"{job}-{restart}"
    output.mkdir(parents=True, exist_ok=False)
    return int(os.environ["RC_EXPECTED_GPUS"]), output


def check_cpu(output: Path, *, checksums: bool) -> None:
    root = assets.roots()
    if checksums:
        manifest = REPO / "data" / "sporc-assets.json"
        assets.verify_manifest(root, manifest)
    tigris = os.environ.get("CLUSTER") == "tigris"
    for component, code in SERVICE_IMPORTS.items():
        if tigris and component == "da3":
            code += TIGRIS_DA3_EXPORT_CHECK
        if tigris and component == "vllm":
            qwen = str(assets.model_snapshot(root["hub"], "qwen"))
            ocr = str(assets.model_snapshot(root["hub"], "ocr"))
            code += f"""
from transformers import AutoProcessor, AutoTokenizer
AutoTokenizer.from_pretrained({qwen!r}, local_files_only=True)
AutoTokenizer.from_pretrained({ocr!r}, local_files_only=True, trust_remote_code=True)
AutoProcessor.from_pretrained({qwen!r}, local_files_only=True)
AutoProcessor.from_pretrained({ocr!r}, local_files_only=True, trust_remote_code=True)
"""
        python = Path(os.environ["PARSEC_SERVICE_ENVS"]) / component / "bin/python"
        subprocess.run([str(python), "-c", code], check=True, timeout=180)
    selected = assets.selected_paths(root)
    atomic_write_json(output / "assets.json", {group: {"root": str(root[group]), "files": len(paths)}
                    for group, paths in selected.items()})


def tigris_compiler() -> dict:
    identity = {"spack_hash": "py4r4jm", "version": "12.3.1", "target": "aarch64-unknown-linux-gnu"}
    paths = {"CC": str(TIGRIS_GCC_BIN / "gcc"), "CXX": str(TIGRIS_GCC_BIN / "g++")}
    for path in paths.values():
        for field, flag in (("version", "-dumpfullversion"), ("target", "-dumpmachine")):
            actual = subprocess.check_output([path, flag], text=True, timeout=15).strip()
            if actual != identity[field]:
                raise RuntimeError(f"TIGRIS compiler {path} {field}: expected {identity[field]}, got {actual}")
    os.environ.update(paths)
    return {**identity, **paths}


def job_provenance(output: Path, gpu: dict, runtimes: dict, deployment: str, replicas: dict,
                   memory_fractions: dict, compiler: dict | None = None) -> dict:
    venv = Path(os.environ["PARSEC_MAIN_ENV"])
    cfg = services.load()
    compatibility = {
        "deployment": deployment,
        "cluster": os.environ["CLUSTER"],
        "gpus": [{k: row[k] for k in ("slot", "name", "memory_mib", "driver")} for row in gpu["mapping"]],
        "services": cfg["services"],
        "model": cfg["model"],
        "model_revisions": MODELS,
        "cuda_runtimes": runtimes,
        "replica_slots": replicas,
        "native_abi": platform.libc_ver(),
        "environment": (venv / ".rc_lock_sha").read_text().strip(),
    }
    if memory_fractions:
        compatibility["memory_fractions"] = memory_fractions
    if compiler is not None:
        compatibility["compiler"] = compiler
    hardware = {**compatibility, "fingerprint": fingerprint(compatibility, 64)}
    record = {**hardware, "node": socket.gethostname(), "job_id": os.environ["SLURM_JOB_ID"],
              "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
              "python": platform.python_version(), "telemetry_path": str((output / "gpu.jsonl").relative_to(REPO)),
              **gpu}
    atomic_write_json(output / "hardware.json", hardware)
    atomic_write_json(output / "allocation.json", record)
    return record


def runner(mode: str, ids: str, run_id: str, deployment: str, *extra) -> list[str]:
    return [sys.executable, f"{EXPERIMENTS}/run_all_main_paper.py", "--mode", mode, "--split", "development",
            "--campaign-profile", "mixed", "--experiments", ids, "--deployment", deployment,
            "--run-id", run_id, "--execute", *extra]


def audit(supervisor: Supervisor, run_id: str) -> None:
    supervisor.run(f"audit-{run_id}", [
        sys.executable, f"{EXPERIMENTS}/audit_results.py", "--strict", "--run-dir", str(ROOT / run_id)
    ])


def require_tigris_smoke_profile(estimates: dict, *, cluster: str = "tigris") -> None:
    from openvlharness.parsec_vl.agentic.live_tools import LIVE_TOOLS

    missing = []
    for tool in LIVE_TOOLS:
        estimate = estimates.get(tool, {})
        count, median = estimate.get("n"), estimate.get("median_s")
        if (estimate.get("source") != "development_profile" or type(count) is not int or count < 1
                or type(median) not in (int, float) or not math.isfinite(median) or median <= 0):
            missing.append(tool)
    if missing:
        raise RuntimeError(f"{cluster.upper()} smoke E0 lacks positive measured warm durations for {', '.join(missing)}")


def smoke(supervisor: Supervisor, deployment: str, output: Path, args, record: dict) -> None:
    from openvlharness.parsec_vl.agentic.result_schema import (
        COMPLETED_STATUSES,
        validate_record,
    )

    cluster = record["cluster"]
    b8_pilot = getattr(args, "b8_pilot", False)
    controlled = cluster == "tigris" or b8_pilot
    fixed_methods = ["B3", "B6R", "B7", *(["VTO", "B8", "B8-EarlyCommit"] if b8_pilot else [])]
    prefix = args.run_id or f"{cluster}-smoke-{output.name}"
    run = ROOT / prefix
    identity = {"hardware": record["fingerprint"], "commit": record["commit"], "mode": "smoke"}
    if b8_pilot:
        identity["b8_pilot"] = True
    marker = run / f"{cluster}_smoke.json"
    if args.resume:
        if read_json(marker) != identity:
            raise RuntimeError(f"Smoke resume identity differs from {marker}")
    elif run.exists():
        raise RuntimeError(f"Smoke run already exists: {run}")
    else:
        run.mkdir(parents=True)
        atomic_write_json(marker, identity)
    e0 = f"{prefix}-e0"
    profile = ROOT / e0 / PROFILE_PATH
    resume = ["--resume"] if args.resume else []
    if not profile.is_file():
        repetitions = ["--samples-per-dataset", "3"] if controlled else []
        supervisor.run("smoke-e0", runner("smoke", "E00", e0, deployment, "--replicas", "A",
                                          *repetitions, *resume), timeout=900)
    estimates = (read_json(profile) or {}).get("estimates", {})
    if controlled:
        require_tigris_smoke_profile(estimates, cluster=cluster)
    elif not estimates:
        raise RuntimeError("Development smoke did not produce its pilot E0 profile")
    if controlled:
        selection = TIGRIS_SMOKE_SELECTION.replace("TIGRIS", cluster.upper(), 1)
        plans = run / "development-plan"
        if not (plans / "index.json").is_file():
            supervisor.run("smoke-plan", [
                sys.executable, f"{EXPERIMENTS}/exp02_generate_plans.py", "--mode", "smoke", "--split", "development",
                "--families", "grounding_counting", "--per-family", "1", "--plans-dir", str(plans),
                "--structures", TIGRIS_SMOKE_STRUCTURE, "--selection-note", selection,
                "--estimates-profile", str(profile), "--deployment", deployment,
            ], timeout=300)
        index = read_json(plans / "index.json") or {}
        entries = index.get("plans", [])
        if (index.get("split") != "development" or index.get("selection") != selection
                or len(entries) != 1 or entries[0].get("structure") != TIGRIS_SMOKE_STRUCTURE
                or entries[0].get("source", {}).get("question_id") != TIGRIS_SMOKE_EXAMPLE):
            raise RuntimeError(f"Expected the frozen {cluster.upper()} development smoke positive control")
        pilot_replica = ["--replicas", "A"] if b8_pilot else []
        supervisor.run("smoke-natural", runner(
            "smoke", "E01", prefix, deployment, "--methods", "B7", "--estimates-profile", str(profile),
            "--datasets", "CountQA", "--samples-per-dataset", "1", *pilot_replica, *resume,
        ), timeout=2100)
        fixed = prefix + "-fixed"
        supervisor.run("smoke-fixed", [
            sys.executable, f"{EXPERIMENTS}/exp02_conditional_execution.py", "--mode", "smoke", "--split", "development",
            "--deployment", deployment, "--live-counterpart", "--plans", str(plans), "--methods", ",".join(fixed_methods),
            "--run-id", fixed, "--estimates-profile", str(profile), "--execute", *pilot_replica, *resume,
        ], timeout=2100)
        audit(supervisor, fixed)
    else:
        supervisor.run("smoke-rollouts", runner(
            "smoke", "E01,E02L", prefix, deployment, "--methods", "B7", "--estimates-profile", str(profile), *resume,
        ), timeout=2100)
        fixed = prefix
    audit(supervisor, prefix)
    for result_run, directory in ((prefix, "E01_natural_vqa"), (fixed, "E02L_conditional_execution_live")):
        paths = list((ROOT / result_run).glob(f"main/{directory}*/raw_results.jsonl"))
        if not paths:
            raise RuntimeError(f"Missing smoke results for {directory}")
        records = read_jsonl(paths[0])
        if not records or any(validate_record(row) for row in records):
            raise RuntimeError(f"Invalid smoke result schema for {directory}")
        scored = {row["method"] for row in records if row["status"] in COMPLETED_STATUSES and row.get("final_answer")
                  and row.get("official_score") is not None}
        fixed_population = controlled and result_run == fixed
        required = set(fixed_methods) if fixed_population else {"B7"}
        if required - scored:
            raise RuntimeError(f"Missing completed native-scored answers in {directory}: {sorted(required - scored)}")
        if b8_pilot and fixed_population:
            timed = {row["method"] for row in records if (row.get("scheduling") or {}).get("timed_mode")}
            if {"B8", "VTO", "B8-EarlyCommit"} - timed:
                raise RuntimeError("Missing B8 timed scheduling receipts")
    atomic_write_json(output / "smoke-passed.json", {"run": prefix, "profile": str(profile), "at": utc_now(),
                                                    "hardware": record["fingerprint"], "commit": record["commit"],
                                                    **({"b8_pilot": True} if b8_pilot else {})})


def profile_stage(supervisor: Supervisor, args, deployment: str) -> None:
    from openvlharness.parsec_vl.agentic.launch import profile_problems

    for attempt in (1, 2):
        run_id = f"{args.run_id}-r{attempt}"
        run = ROOT / run_id
        path = run / PROFILE_PATH
        if not path.exists():
            supervisor.run(f"profile-{attempt}", runner(
                "full", "E00", run_id, deployment, *(["--resume"] if args.resume else []),
            ))
        problems = profile_problems(path, deployment)
        if not problems:
            audit(supervisor, run_id)
            print(f"{os.environ['CLUSTER'].upper()} E0 profile: {path}", flush=True)
            return
        if len(problems) != 1 or not problems[0].startswith("replicas disagree") or attempt == 2:
            raise RuntimeError(f"{path}: {problems}")
        print(f"Preserved {path}; running the one declared reprofile", flush=True)


def campaign(supervisor: Supervisor, args, deployment: str, record: dict) -> None:
    from openvlharness.parsec_vl.agentic.launch import profile_problems

    cluster = record["cluster"]
    profile = args.profile.resolve(strict=True)
    if not profile.is_relative_to(ROOT):
        raise RuntimeError(f"RIT campaign profile must be under {ROOT}")
    if problems := profile_problems(profile, deployment):
        raise RuntimeError(f"{profile}: {problems}")
    group = "main" if args.action == "main" else "supplementary"
    command = ["bash", f"{LAUNCHERS}/run_{group}_full.sh", "--execute", "--yes",
               "--run-id", args.run_id, "--profile", str(profile),
               "--gpus", {"four_gpu_replicated": "0,1,2,3", "two_gpu_shared": "2,3",
                          "tigris_gh200_colocated": "0"}[deployment]]
    if args.main_run:
        main = ROOT / args.main_run
        source = read_json(main / f"{cluster}_campaign.json") or {}
        audit_result = read_json(main / "audits" / "run_audit.json") or {}
        if not (source.get("action") == "main" and source.get("hardware") == record["fingerprint"]
                and source.get("commit") == record["commit"] and source.get("profile_sha256") == file_sha256(profile)
                and (main / f"{cluster}_complete.json").is_file() and audit_result.get("failed") == 0):
            raise RuntimeError(f"Main campaign {main} needs a successful audit on this deployment and E0 profile")
        command += ["--main-run", args.main_run]
    if args.action == "essential":
        command += ["--essential"]
    if args.action == "remaining":
        command += ["--experiments", "E09,E10"]
    if args.experiments:
        command += ["--experiments", args.experiments]
    if args.full_dataset:
        # The full-dataset runner is separate from FULL_PLANNED and uses the catalog's
        # predefined expansion. It never writes to a completed principal campaign.
        command = [sys.executable, f"{EXPERIMENTS}/exp13b_full_dataset.py", "--mode", "full",
                   "--run-id", args.run_id, "--deployment", deployment,
                   "--estimates-profile", str(profile), "--execute"]
        if args.action == "main":
            command += ["--datasets", "CountQA,FREAK_MCQ,VStarBench,RealWorldQA,SparBench_tiny,MMSIBench_wo_circular",
                        "--methods", "B1,B2,B3,B6,B7"]
    if args.resume:
        command += ["--resume"]
    if args.prepare_shards:
        command += ["--prepare-shards", str(args.prepare_shards)]
        if args.comparability:
            command += ["--comparability", str(args.comparability.resolve(strict=True))]
    run = ROOT / args.run_id
    run.mkdir(parents=True, exist_ok=True)
    identity = {"action": args.action, "main_run": args.main_run, "full_dataset": args.full_dataset,
                "profile": str(profile), "profile_sha256": file_sha256(profile), "commit": record["commit"],
                "hardware": record["fingerprint"]}
    if args.prepare_shards:
        identity["shards"] = args.prepare_shards
    if args.experiments:
        identity["experiments"] = args.experiments
    previous = run / f"{cluster}_campaign.json"
    if args.resume:
        if read_json(previous) != identity:
            raise RuntimeError(f"Resume identity differs from {previous}")
    elif previous.exists() or any(run.glob("*/*/raw_results.jsonl")):
        raise RuntimeError(f"Run ID already in use: {args.run_id}")
    else:
        atomic_write_json(previous, identity)
    atomic_write_json(run / f"{cluster}_allocation_{supervisor.output.name}.json", record)
    supervisor.run("campaign", command)
    if args.prepare_shards:
        print(f"TIGRIS dispatch manifest: {run / 'tigris_dispatch.json'}", flush=True)
        return
    if args.full_dataset:
        audit(supervisor, args.run_id)
    progress = read_json(run / "campaign_progress.json") or {}
    result_audit = read_json(run / "audits" / "run_audit.json") or {}
    incomplete = [eid for eid, exp in progress.get("experiments", {}).items() if exp["state"] in ("FAILED", "PARTIAL")]
    if result_audit.get("failed") != 0 or not progress.get("finished_ok") or incomplete:
        raise RuntimeError(f"Campaign is incomplete or did not pass the strict audit: {run}; incomplete={incomplete}")
    if progress.get("current_blockers"):
        raise RuntimeError(f"Campaign blockers remain: {progress['current_blockers']}")
    atomic_write_json(run / f"{cluster}_complete.json", {"at": utc_now(), "job": record["job_id"]})


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prep", "check", "smoke", "e0", "main", "essential", "complete",
                                            "remaining", "worker", "cpu", "merge", "b8-worker", "b8-calibration"))
    parser.add_argument("--run-id")
    parser.add_argument("--main-run")
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--full-dataset", action="store_true")
    parser.add_argument("--b8-pilot", action="store_true", help="add VTO, B8 and EarlyCommit to the development smoke")
    parser.add_argument("--prepare-shards", type=int)
    parser.add_argument("--shard-index", type=int)
    parser.add_argument("--b8-inventory", type=Path)
    parser.add_argument("--b8-calibration-plans", type=Path)
    parser.add_argument("--b8-pilot-receipt", type=Path)
    parser.add_argument("--comparability", type=Path)
    parser.add_argument("--experiments")
    args = parser.parse_args(argv)
    has_campaign = args.action in ("main", "essential", "complete", "remaining")
    dispatch = args.action in ("worker", "cpu", "merge")
    if (has_campaign or dispatch or args.action == "e0" or args.resume) and not args.run_id:
        parser.error("Provide a stable --run-id")
    if args.action == "b8-calibration" and (not args.b8_calibration_plans or not args.profile or not args.run_id):
        parser.error("b8-calibration requires --b8-calibration-plans, --profile and --run-id")
    if args.action == "b8-worker":
        if args.b8_inventory is None or args.shard_index is None or not args.run_id:
            parser.error("b8-worker requires --b8-inventory, --shard-index and --run-id")
    elif args.b8_inventory is not None:
        parser.error("--b8-inventory requires b8-worker")
    if args.b8_pilot and args.action != "smoke":
        parser.error("--b8-pilot is available only for smoke")
    if args.run_id and not RUN_ID.fullmatch(args.run_id):
        parser.error("Invalid --run-id")
    if has_campaign and args.profile is None:
        parser.error("Provide the validated full SPORC E0 --profile")
    needs_main = has_campaign and args.action != "main" and not args.full_dataset
    if needs_main and not (args.main_run and RUN_ID.fullmatch(args.main_run) and args.main_run != args.run_id):
        parser.error("Provide the separate completed --main-run ID")
    if args.main_run and args.action not in ("essential", "complete", "remaining"):
        parser.error("--main-run is only for supplementary campaigns")
    if args.full_dataset and args.action not in ("main", "complete"):
        parser.error("--full-dataset requires main or complete")
    if args.experiments and (args.action not in ("main", "complete") or args.full_dataset):
        parser.error("--experiments requires a planned main or complete supplementary campaign")
    expected, output = checked_job()
    cluster = os.environ["CLUSTER"]
    if cluster == "tigris":
        os.environ["PARSEC_TIGRIS_QWEN_SNAPSHOT"] = str(assets.model_snapshot(assets.roots()["hub"], "qwen"))
    if args.prepare_shards and (cluster != "tigris" or not has_campaign or args.full_dataset):
        parser.error("--prepare-shards applies only to the full planned TIGRIS campaigns")
    if args.prepare_shards is not None and args.prepare_shards < 1:
        parser.error("Shard count must be positive")
    if (args.prepare_shards or 0) > 1 and not args.comparability:
        parser.error("Multiple workers require a successful TIGRIS --comparability report")
    if dispatch and cluster != "tigris":
        parser.error("Independent dispatch requires TIGRIS")
    dispatch_cmd = None
    if dispatch:
        from openvlharness.parsec_vl.agentic.distributed import invocation

        if args.action == "worker":
            if args.shard_index is None or expected != 1:
                parser.error("worker needs one GH200 and a shard index")
        elif expected or args.shard_index is not None:
            parser.error("cpu and merge use zero GPUs and no shard index")
        dispatch_cmd = invocation(ROOT / args.run_id, args.action, args.shard_index)
        if not expected:
            env = {**os.environ, "PYTHONPATH": os.pathsep.join((str(REPO), os.environ["PARSEC_ORTOOLS_PATH"]))}
            return subprocess.run(dispatch_cmd, cwd=REPO, env=env, check=False).returncode
    if args.action == "prep" and expected:
        parser.error("prep requires a CPU allocation")
    if args.action in ("prep", "check") and not expected:
        check_cpu(output, checksums=args.action == "prep")
        print(f"CPU readiness passed, evidence at {output}")
        return 0
    compiler = tigris_compiler() if cluster == "tigris" else None
    devices = gpus.job_allocation()
    assets.selected_paths(assets.roots())
    if cluster == "tigris" and args.action == "smoke":
        from scripts.tigris.platform_probe import check_cpu_abi, collect

        platform_record = collect(gpu=True)
        atomic_write_json(output / "platform.json", platform_record)
        check_cpu_abi(platform_record)
        if (platform_record["cuda_driver_api"] or 0) < 12090:
            raise RuntimeError("The CUDA driver on this GH200 does not expose the CUDA 12.9 API")
    gpu = gpus.probe(devices)
    runtimes = gpus.torch_probes(devices)
    deployment, replicas = ("four_gpu_replicated", {"A": (2, 3), "B": (0, 1)}) if expected == 4 else (
        "two_gpu_shared", {"A": (0, 1)})
    memory_fractions = {}
    if cluster == "tigris":
        from scripts.tigris.bundle import TORCH

        deployment, replicas = "tigris_gh200_colocated", {"A": (0, 0)}
        if (runtimes["vllm"]["torch"] != TORCH["torch"] or runtimes["vllm"]["cuda"] != "12.9"
                or runtimes["vllm"]["cuda_runtime_api"] != 12090):
            raise RuntimeError("TIGRIS vLLM/OCR requires the locked CUDA 12.9 PyTorch build")
        memory = gpu["mapping"][0]["memory_mib"]
        # Keep absolute vLLM budgets at least as large as the working split-GPU PI settings.
        memory_fractions = {"qwen": round(44 * 1024 / memory, 6), "ocr": round(13 * 1024 / memory, 6)}
        if sum(memory_fractions.values()) >= 1:
            raise RuntimeError("The allocated GH200 cannot reserve the model and OCR memory budgets")
        if args.action == "smoke":
            os.environ["PARSEC_TIGRIS_LONG_CONTEXT"] = "1"
    record = job_provenance(output, gpu, runtimes, deployment, replicas, memory_fractions, compiler)
    print(f"{cluster.upper()} allocation evidence: {output}", flush=True)
    if args.action == "check":
        return 0
    if cluster == "tigris" and args.action != "smoke":
        smoke_reports = output.parent.glob("*/smoke-passed.json")
        if not any((report := read_json(path) or {}).get("hardware") == record["fingerprint"]
                   and report.get("commit") == record["commit"]
                   and (args.action not in ("b8-worker", "b8-calibration") or report.get("b8_pilot") is True) for path in smoke_reports):
            raise RuntimeError("Run a successful TIGRIS physical smoke for this hardware and commit first")
    os.environ["PARSEC_SPORC_HARDWARE"] = str(output / "hardware.json")
    os.environ["PARSEC_SPORC_DEPLOYMENT"] = deployment
    lock_id = args.run_id or f"smoke-{output.name}"
    if args.action in ("worker", "b8-worker"):
        lock_id += f"-worker-{args.shard_index}"
    b8_command = None
    if args.action == "b8-worker":
        from openvlharness.parsec_vl.agentic.b8_registry import (
            check_pilot_release,
            read_inventory,
            shard_tasks,
            worker_command,
        )

        if cluster == "tigris" and expected != 1:
            parser.error("Each TIGRIS B8 worker requires one GH200")
        inventory = read_inventory(args.b8_inventory)
        assigned = shard_tasks(inventory, args.shard_index)
        if (inventory.get("hardware") or {}).get("fingerprint") != record["fingerprint"]:
            raise RuntimeError("B8 worker hardware differs from its frozen references")
        if not assigned or any(task["disposition"] != "READY" for task in assigned):
            raise RuntimeError("B8 shard requires verified operating points and hardware-bound calibration")
        if inventory["replicas"] > 1 and cluster == "tigris":
            comparison = read_json(args.comparability) if args.comparability else {}
            if (not comparison or not comparison.get("passed") or comparison.get("cluster") != cluster
                    or comparison.get("hardware") != record["fingerprint"]
                    or len(set(comparison.get("nodes", []))) != inventory["replicas"]
                    or record["node"] not in comparison.get("nodes", [])
                    or inventory["profiles"]["estimates"]["sha256"] not in comparison.get("profiles", [])):
                raise RuntimeError("B8 independent workers require matching distinct-node E0 comparability")
        if inventory["mode"] == "core":
            pilot = (read_json(args.b8_pilot_receipt) or {}) if args.b8_pilot_receipt else {}
            check_pilot_release(pilot, inventory, record["fingerprint"])
        phase_run = f"{args.run_id}-shard-{args.shard_index}"
        b8_command = worker_command(inventory, args.b8_inventory, args.shard_index, args.run_id, deployment,
                                    python=sys.executable, entrypoint=f"{EXPERIMENTS}/exp02_conditional_execution.py",
                                    resume=args.resume)
        worker_receipt = ROOT / phase_run / "b8-worker.json"
        worker_record = {"inventory": inventory["fingerprint"], "source": inventory["source"],
                         "hardware": record["fingerprint"], "node": record["node"], "job_id": record["job_id"],
                         "shard": args.shard_index}
        previous = read_json(worker_receipt) or {}
        if args.resume and previous and any(
                previous.get(key) != worker_record[key] for key in ("inventory", "source", "hardware", "node", "shard")):
            raise RuntimeError("B8 resume requires the original shard and qualified node")
    if args.action == "b8-calibration":
        from openvlharness.parsec_vl.agentic.launch import profile_problems

        problems = profile_problems(args.profile, deployment)
        if problems:
            raise RuntimeError(f"Invalid B8 calibration E0: {problems}")
        calibration_command = [
            sys.executable, f"{EXPERIMENTS}/exp02_conditional_execution.py", "--mode", "full",
            "--split", "development", "--deployment", deployment, "--replicas", "A",
            "--run-id", args.run_id, "--live-counterpart", "--execute", "--record-artifact-timing",
            "--plans", str(args.b8_calibration_plans), "--estimates-profile", str(args.profile),
        ]
        if args.resume:
            calibration_command.append("--resume")
    lock_dir = REPO / "logs" / cluster / "campaign-locks"
    lock_dir.mkdir(exist_ok=True)
    with (lock_dir / f"{lock_id}.lock").open("a") as lock, tempfile.TemporaryDirectory(prefix="parsec-sporc-") as runtime:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with Supervisor(output, Path(runtime), gpu["mapping"], replicas, memory_fractions) as supervisor:
            atomic_write_json(output / "supervisor.json", {"pid": os.getpid(), "run_id": args.run_id})
            supervisor.start()
            if args.action == "worker":
                supervisor.verify_placement()
            else:
                supervisor.verify()
            if args.action == "smoke":
                smoke(supervisor, deployment, output, args, record)
            elif args.action == "e0":
                profile_stage(supervisor, args, deployment)
            elif args.action == "worker":
                atomic_write_json(ROOT / args.run_id / "dispatch" / f"allocation-{args.shard_index}.json", record)
                supervisor.run(f"worker-{args.shard_index}", dispatch_cmd)
            elif args.action == "b8-calibration":
                atomic_write_json(ROOT / args.run_id / "b8-worker.json",
                                  {"job_id": record["job_id"], "hardware": record["fingerprint"]})
                supervisor.run("b8-calibration", calibration_command)
                audit(supervisor, args.run_id)
            elif args.action == "b8-worker":
                atomic_write_json(worker_receipt, {**worker_record, "state": "RUNNING"})
                try:
                    supervisor.run(f"b8-worker-{args.shard_index}", b8_command)
                    audit(supervisor, phase_run)
                except (RuntimeError, OSError, InterruptedError, subprocess.SubprocessError):
                    atomic_write_json(worker_receipt, {**worker_record, "state": "FAILED"})
                    raise
            else:
                campaign(supervisor, args, deployment, record)
    if b8_command:
        atomic_write_json(worker_receipt, {**worker_record, "state": "COMPLETED",
                                          "strict_audit": True, "services_verified": True})
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except InterruptedError as exc:
        print(f"Interrupted: {exc}", file=sys.stderr)
        raise SystemExit(130) from exc
