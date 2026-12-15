#!/usr/bin/env python3
"""Run one dataset item using a frozen autonomous-trajectory method."""

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE_REVISION = "ac55de934d034a0e5a0491fc35410fb186875c59"
DEFAULT_CAMPAIGN = ROOT / "outputs/b9-final-icaps-campaign"
AUTONOMOUS_METHODS = ("B1", "B3", "B7", "B8", "B9", "B9-EarlyCommit")


def enter_native_checkout(campaign: Path) -> Path:
    checkout = campaign / "b9-checkout"
    try:
        revision = subprocess.check_output(
            ["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ValueError(f"The frozen B9 source checkout is unavailable at {checkout}.") from exc
    if revision != NATIVE_REVISION:
        raise ValueError(f"Expected native revision {NATIVE_REVISION}, found {revision}.")
    clean = subprocess.run(["git", "-C", str(checkout), "diff", "--quiet", "HEAD", "--"], check=False)
    if clean.returncode != 0:
        raise ValueError(f"Could not verify an unmodified native checkout at {checkout}.")

    os.environ["LMUData"] = str(Path(os.getenv("LMUData", ROOT / "data")).resolve())
    os.chdir(checkout)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(checkout))
    # PI's native campaign uses this existing package cache when OR-Tools is outside the venv.
    solver_cache = Path.home() / ".cache/parsec-vl/ortools-9.14.6206"
    if importlib.util.find_spec("ortools") is None and solver_cache.is_dir():
        sys.path.append(str(solver_cache))
    return checkout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset")
    parser.add_argument("row", type=int)
    parser.add_argument("run_id")
    parser.add_argument("--method", choices=AUTONOMOUS_METHODS, default="B9")
    parser.add_argument("--runs-dir", default="outputs/multi_agent", type=Path)
    parser.add_argument("--campaign-dir", type=Path, default=Path(os.getenv(
        "STUDIO_CAMPAIGN_DIR", DEFAULT_CAMPAIGN)))
    parser.add_argument("--inspect-only", action="store_true")
    args = parser.parse_args()
    if args.row < 0 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", args.run_id):
        parser.error("Use a nonnegative row and a valid Studio run identifier.")
    campaign = args.campaign_dir.resolve()
    agents = campaign / "agents"
    runs = args.runs_dir.resolve()
    if runs.is_relative_to(campaign):
        parser.error("Choose a Studio runs directory outside the frozen campaign.")
    run_path = runs / args.run_id
    if not args.inspect_only and (run_path.exists() or run_path.is_symlink()):
        parser.error("The run identifier already exists.")
    try:
        enter_native_checkout(campaign)
    except ValueError as exc:
        parser.error(str(exc))
    sys.path.append(str(agents))
    from openvlharness.parsec_vl.agentic import natural

    print(f"Autonomous method: {args.method}", flush=True)
    if args.inspect_only:
        return natural._load_studio_runner().main(
            ["--dataset", args.dataset, "--row", str(args.row), "--run-id", args.run_id, "--inspect-only"])

    import exp_a

    example = {"dataset": args.dataset, "row_position": args.row}
    if args.method in exp_a.VERIFIED:
        freeze = json.loads((agents / "expA/FREEZE.json").read_text(encoding="utf-8"))
        result = exp_a.run_verified(example, args.method, runs, run_id=args.run_id,
                                    deadline_s=freeze["limits"]["trajectory_deadline_s"], began=time.monotonic())
    else:
        out = runs
        if args.method == "B1":
            run_path.mkdir(parents=True, exist_ok=False)
            out = run_path
        result = natural.run_one(example, args.method, out, workers=exp_a.WORKERS, run_id=args.run_id,
                                 agent_config=exp_a.AGENT_CONFIG,
                                 estimates_profile=str(exp_a.E0) if args.method == "B7" else None,
                                 plan_enabled=args.method != "B1")
    fields = ("status", "verified", "final_answer", "scheduler_policy", "trace")
    print(json.dumps({"method": args.method, **{key: result[key] for key in fields if key in result}}, default=str))
    return result.get("exit_code") or (0 if result["status"] == "COMPLETED" else 1)


if __name__ == "__main__":
    raise SystemExit(main())
