"""Helpers for the four master wrappers (scripts/parsec_vl/experiments/launchers/*.sh).

Read-only resolution steps; nothing here starts services, installs packages or runs rollouts.

    python -m openvlharness.parsec_vl.agentic.launch ortools-path
    python -m openvlharness.parsec_vl.agentic.launch resolve-profile --deployment four_gpu_replicated
    python -m openvlharness.parsec_vl.agentic.launch validate-profile <duration_estimates.json> --deployment D
    python -m openvlharness.parsec_vl.agentic.launch resolve-main-run --scale small
    python -m openvlharness.parsec_vl.agentic.launch deployment --gpus 0,1,2,3
    python -m openvlharness.parsec_vl.agentic.launch full-dataset-counts
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import OUTPUT_ROOT
from .checkpoints import read_json
from .run_identity import REPO, profile_hardware_error

ROOT = REPO / OUTPUT_ROOT


def ortools_path() -> str | None:
    from .reference import ortools_candidates

    for cand in ortools_candidates():
        if os.path.isdir(os.path.join(cand, "ortools")):
            return cand
    return None


def architecture(deployment: str | None) -> str:
    from .replicas import deployment as dep

    return dep(deployment).get("architecture") or "shared_tool_gpu_v1"


def profile_problems(path: Path, deployment: str | None) -> list[str]:
    data = read_json(path) or {}
    out = []
    if not data.get("estimates"):
        out.append("no estimates")
    if data.get("pilot", True):
        out.append("pilot profile (smoke/minor E0): the campaign requires the full E0 profile (--mode full)")
    comp = data.get("replica_comparability") or {}
    if comp.get("comparable") is False:
        out.append(f"replicas disagree beyond tolerance {comp.get('tolerance_ratio')}: {comp.get('tools')}")
    arch = data.get("architecture")
    if arch and arch != architecture(deployment):
        out.append(f"measured on architecture {arch}, deployment needs {architecture(deployment)}")
    if not arch:
        out.append("profile predates the architecture field (cannot be matched to a deployment)")
    if error := profile_hardware_error(data):
        out.append(error)
    return out


def resolve_profile(deployment: str | None) -> Path | None:
    """Newest full, comparable E0 profile of the deployment's architecture (never a pilot)."""
    cands = sorted(ROOT.glob("*/*/E00_system_profile/duration_estimates.json"), key=lambda p: p.stat().st_mtime,
                   reverse=True)
    for p in cands:
        if p.parts[-4].startswith("_"):
            continue
        if not profile_problems(p, deployment):
            return p
    return None


def resolve_main_run(scale: str) -> Path | None:
    prefix = {"small": "main-small-", "full": "main-full-"}[scale]
    runs = [d for d in ROOT.glob(f"{prefix}*") if (d / "main").is_dir() and any(d.glob("main/*/raw_results.jsonl"))]
    return max(runs, key=lambda d: d.stat().st_mtime) if runs else None


def full_dataset_counts(names: list[str] | None = None, methods: list[str] | None = None) -> dict:
    """Exact available questions per dataset (frozen order = every prepared official item)."""
    from . import datasets as ds
    from . import sampling
    from .config import load_config

    cfg = load_config("full", "supplementary")
    names = [ds.resolve(n) for n in (names or cfg["datasets"]["compact_full_expansion"])]
    methods = methods or ["B1", "B3", "B7"]
    out, questions = {}, 0
    for name in names:
        entry = ds.registry_entry(name)
        if entry["preparation_status"] != "PREPARED":
            out[name] = {"status": entry["preparation_status"], "questions": 0, "units": 0}
            continue
        units = sampling.frozen_order(name)
        q = sum(len(u["rows"]) for u in units)
        questions += q
        out[name] = {"status": "PREPARED", "questions": q, "units": len(units), "revision": ds.revision(name)}
    return {"datasets": out, "questions": questions, "methods": methods,
            "matched_configurations": questions * len(methods),
            "physical_executions": questions * len([m for m in methods if m not in ("B0",)]),
            "scoring": "scoring.rule_score per dataset (exact/MCQ/numeric rules); items without a rule scorer are "
                       "recorded with correct=None and need a judge (none authorized; no external judge is enabled)"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ortools-path")
    r = sub.add_parser("resolve-profile")
    r.add_argument("--deployment")
    v = sub.add_parser("validate-profile")
    v.add_argument("path")
    v.add_argument("--deployment")
    m = sub.add_parser("resolve-main-run")
    m.add_argument("--scale", choices=["small", "full"], required=True)
    d = sub.add_parser("deployment")
    d.add_argument("--gpus")
    d.add_argument("--deployment")
    f = sub.add_parser("full-dataset-counts")
    f.add_argument("--datasets")
    f.add_argument("--methods")
    a = ap.parse_args(argv)
    if a.cmd == "ortools-path":
        p = ortools_path()
        if p is None:
            from .reference import ORTOOLS_RECOVERY

            print(f"OR-Tools not found. Recovery (manual, once): {ORTOOLS_RECOVERY}", file=sys.stderr)
            return 1
        print(p)
    elif a.cmd == "resolve-profile":
        p = resolve_profile(a.deployment)
        if p is None:
            return 1
        print(p)
    elif a.cmd == "validate-profile":
        probs = profile_problems(Path(a.path), a.deployment)
        for x in probs:
            print(f"  - {x}", file=sys.stderr)
        return 1 if probs else 0
    elif a.cmd == "resolve-main-run":
        p = resolve_main_run(a.scale)
        if p is None:
            return 1
        print(p.name)
    elif a.cmd == "deployment":
        from .replicas import deployment, deployment_for_gpus

        name = a.deployment or (deployment_for_gpus([int(g) for g in a.gpus.split(",")]) if a.gpus else None)
        dep = deployment(name)
        print(f"{dep['name']} {','.join(dep['replicas'])}")
    elif a.cmd == "full-dataset-counts":
        c = full_dataset_counts(a.datasets.split(",") if a.datasets else None,
                                a.methods.split(",") if a.methods else None)
        print("FULL_DATASET population (every prepared official item; NOT the 300-question FULL_PLANNED sample):")
        for n, v in c["datasets"].items():
            print(f"  {n:22s} {v['status']:10s} questions={v['questions']:6d} units={v['units']:6d}")
        print(f"  total questions: {c['questions']}; methods {c['methods']} -> matched configurations "
              f"{c['matched_configurations']}; physical (live agent) executions {c['physical_executions']}")
        print(f"  scoring: {c['scoring']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
