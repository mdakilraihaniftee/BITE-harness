#!/usr/bin/env python3
"""Run one real dataset row through the instrumented multi-agent runtime."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evaluation_kit.dataset.parsec import (
    benchmark,
    build_public_task,
    load_local_dataset,
    materialize_remote_images,
)
from openvlharness.multi_agent import MultiAgentOrchestrator, load_multi_agent_config
from openvlharness.multi_agent.actors import AgentFactory
from openvlharness.multi_agent.run import (
    add_run_option_arguments,
    apply_cli_run_options,
)


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--dataset", default="FSC147_val")
    result.add_argument(
        "--row",
        type=int,
        default=0,
        help="Zero-based row position in the prepared dataset (default: 0).",
    )
    result.add_argument("--config", default="configs/multi_agent.yaml")
    result.add_argument(
        "--agent-config",
        default=os.getenv("AGENT_CONFIG"),
        help="Agent/tool profile used by coordinator and workers.",
    )
    result.add_argument("--num-agents", type=int, default=2)
    result.add_argument(
        "--mode", choices=("concurrent", "cooperative"), default="concurrent"
    )
    result.add_argument(
        "--communication", action=argparse.BooleanOptionalAction, default=None,
        help="Message bus for reports and peer messages (assignments always delivered).",
    )
    result.add_argument(
        "--peer-communication", action=argparse.BooleanOptionalAction, default=None,
        help="Worker-to-worker messages; coordinator assignment/reporting stays on.",
    )
    add_run_option_arguments(result, include_basic=False)
    result.add_argument("--output-dir", type=Path, default=Path("outputs/multi_agent"))
    result.add_argument("--run-id")
    result.add_argument("--global-tool-calls", type=int, help="Cap physical tool calls across all actors")
    result.add_argument("--global-model-requests", type=int, help="Cap model requests across all actors")
    result.add_argument(
        "--expect-prompt-sha256",
        help="Refuse to run unless the rebuilt public prompt matches this frozen identity.",
    )
    result.add_argument(
        "--inspect-only",
        action="store_true",
        help="Resolve and print the label-sealed dataset input without inference.",
    )
    return result


def main(argv: list[str] | None = None, *, factory: Any = None, dataset_loader: Any = None,
         evidence_category: str = "REAL_AGENT") -> int:
    os.chdir(ROOT)
    load_dotenv(ROOT / ".env")
    args = parser().parse_args(argv)
    try:
        info = benchmark(args.dataset)
        for key in ("global_tool_calls", "global_model_requests"):
            if getattr(args, key) is not None and getattr(args, key) < 0:
                raise ValueError(f"--{key.replace('_', '-')} must be nonnegative")
        if args.row < 0:
            raise ValueError("--row must be nonnegative")
        if args.run_id and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", args.run_id):
            raise ValueError("Invalid run identifier")
        dataset = (dataset_loader or load_local_dataset)(args.dataset)
        image_cache = args.output_dir / ".embedded-dataset-images"
        prompt, metadata = build_public_task(
            dataset, args.dataset, args.row, seal=True,
            embedded_dir=None if args.inspect_only else image_cache,
        )
        if args.expect_prompt_sha256 and metadata["prompt_sha256"] != args.expect_prompt_sha256:
            raise ValueError("The rebuilt prompt does not match the frozen example identity "
                             "(dataset revision or row changed); refusing to run")
        if not args.inspect_only:
            materialize_remote_images(prompt, metadata, image_cache)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise SystemExit(str(exc)) from exc
    finally:
        # The runtime receives the sanitized prompt and public task identity only.
        dataset = None

    metadata["evidence_category"] = evidence_category
    # Generated code may run only inside the bubblewrap sandbox (no dataset, label,
    # repository or network access). Without bubblewrap the coding tool is removed.
    sandbox_mode = os.environ.get("OPENVLHARNESS_PYTHON_SANDBOX") or "required"
    sandboxed = shutil.which("bwrap") is not None and sandbox_mode in {"bwrap", "required"}
    metadata["coding_capability"] = "sandboxed_bubblewrap" if sandboxed else "excluded_no_sandbox"
    task = metadata["question"]
    run_id = args.run_id or (
        f"{args.dataset.lower()}_row_{args.row:04d}_"
        f"{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}_{uuid4().hex[:6]}"
    )
    print(f"Dataset: {args.dataset}", flush=True)
    print(f"Row position: {args.row}", flush=True)
    print(f"Dataset index: {metadata['dataset_index']}", flush=True)
    for number, image in enumerate((item["value"] for item in prompt if item["type"] == "image"), start=1):
        shown = image if not image.startswith(("http://", "https://", "data:")) else "<remote or embedded>"
        print(f"Image {number}: {shown}", flush=True)
    print(f"Task type: {metadata['task_type']} ({metadata['answer_format']}); interleaving: "
          f"{' '.join(metadata['interleaving'])}", flush=True)
    print(f"Prompt identity: {metadata['prompt_sha256']}", flush=True)
    print(f"Question: {task}", flush=True)
    print("Ground truth: sealed and not passed to the runtime", flush=True)
    print(f"Run ID: {run_id}", flush=True)
    if args.inspect_only:
        print("Inspect-only preflight completed; no model or tool call was made.")
        return 0

    args.agent_config = args.agent_config or info.tool_profile
    config = apply_cli_run_options(load_multi_agent_config(args.config), args)
    for key in ("global_tool_calls", "global_model_requests"):
        if getattr(args, key) is not None:
            config["budget"][key] = getattr(args, key)
    config["coordinator"]["agent_config"] = str(Path(args.agent_config).resolve())
    config["workers"]["default"]["agent_config"] = str(
        Path(args.agent_config).resolve()
    )
    for override in config["workers"]["overrides"].values():
        override["agent_config"] = str(Path(args.agent_config).resolve())

    orchestrator = MultiAgentOrchestrator(
        config,
        factory=factory or AgentFactory(exclude_local_coding=not sandboxed),
        run_id=run_id,
        output_directory=args.output_dir,
    )
    # Label-free row identity, written before inference so the Studio can show
    # the reference as sealed; the evaluator resolves the label after the run.
    metadata_path = orchestrator.run_dir / "inputs" / "dataset_task.json"
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    effective = orchestrator.effective_config
    print(
        f"Configuration: {effective['num_workers']} worker(s), optional memory "
        f"{'on' if effective['optional_worker_memory_enabled'] else 'off'}, peer communication "
        f"{'on' if effective['peer_communication_enabled'] else 'off'}, coordinator estimates "
        f"{'on' if effective['coordinator_estimate_updates']['enabled'] else 'off'}",
        flush=True,
    )
    # Scope the sandbox requirement to this investigation (callers may run main() in-process).
    previous = os.environ.get("OPENVLHARNESS_PYTHON_SANDBOX")
    os.environ["OPENVLHARNESS_PYTHON_SANDBOX"] = sandbox_mode
    try:
        result = orchestrator.run(task, prompt, public_task=metadata)
    finally:
        if previous is None:
            os.environ.pop("OPENVLHARNESS_PYTHON_SANDBOX", None)
        else:
            os.environ["OPENVLHARNESS_PYTHON_SANDBOX"] = previous

    print(f"Final answer: {result.get('prediction')}")
    print(f"Status: {result['extra_records']['status']}")
    print(f"Run directory: {orchestrator.run_dir.resolve()}")
    print(f"Dataset metadata: {metadata_path.resolve()}")
    return 0 if result["extra_records"]["status"] == "COMPLETED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
