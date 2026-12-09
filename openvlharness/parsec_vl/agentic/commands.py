"""Implementations of the non-experiment commands (dataset/manifest preparation, preflight,
plan generation/validation, aggregation, tables, figures, reports, audit)."""

from __future__ import annotations

import json
import sys
import types
from pathlib import Path

from . import OUTPUT_ROOT
from . import datasets as ds
from .checkpoints import atomic_write_json, read_json
from .run_identity import REPO, new_run_id, source_identity, utc_now
from .runner import common_parser, refinalize, resolve_run, run_arg


def _out(path: str | None, default: str) -> Path:
    out = Path(path) if path else REPO / OUTPUT_ROOT / default
    out.mkdir(parents=True, exist_ok=True)
    return out


# ------------------------------------------------------------------ datasets
def prepare_datasets(argv=None) -> int:
    import argparse

    p = argparse.ArgumentParser(description="Build the dataset registry from the evaluation kit (no downloads: "
                                            "missing datasets are reported with the kit's preparation status).")
    p.add_argument("--datasets", help="comma-separated ids (default: main + supplementary + search)")
    p.add_argument("--output-dir", help="where DATASET_REGISTRY.{json,md} are written")
    p.add_argument("--no-counts", action="store_true", help="skip reading TSVs (faster; no sample counts/revisions)")
    a = p.parse_args(argv)
    names = [ds.resolve(n) for n in a.datasets.split(",")] if a.datasets else None
    out = _out(a.output_dir, "_registry")
    rows = ds.registry(names, with_counts=not a.no_counts)
    atomic_write_json(out / "DATASET_REGISTRY.json", {"generated": utc_now(), "datasets": rows})
    (out / "DATASET_REGISTRY.md").write_text("# Dataset registry\n\n" + ds.registry_markdown(rows))
    missing = [r["local_dataset_id"] for r in rows if r["preparation_status"] != "PREPARED"]
    print(ds.registry_markdown(rows))
    print(f"wrote {out / 'DATASET_REGISTRY.json'}; not prepared: {missing or 'none'}")
    if missing:
        print("Missing datasets are not downloaded here; prepare them with the evaluation kit's own preparation "
              "command after authorization (pinned release revision in benchmark_catalog).")
    return 0


# ------------------------------------------------------------------ manifests
def prepare_manifests(argv=None) -> int:
    from . import sampling
    from .config import load_config
    from .suite import Context, conditional_population, selection_population

    p = common_parser("Write frozen, outcome-blind sample manifests (development, smoke, minor, full, conditional, "
                      "ablation, budget, contention, robustness, backbone).")
    a = p.parse_args(argv)
    out = _out(a.output_dir, f"_manifests/{a.mode}")
    cfg = load_config(a.mode)
    ctx = Context(run_dir=out, mode=a.mode, suite=None, config=cfg)
    main = cfg["datasets"]["main"]
    s = cfg["samples"]
    manifests = {
        "development": sampling.development(main + ["ERQA", "FSC147_val"], per_dataset=4),
        "natural_E01": sampling.population(main, a.samples_per_dataset or s["E01"].get("per_dataset", 2)),
        "natural_E10": sampling.population(cfg["datasets"]["supplementary"], s["E10"].get("per_dataset", 2)),
        "backbone_E09": sampling.population(main, s["E09"].get("per_dataset", 2)),
    }
    for name, n in (("conditional_E02", None), ("ablation_E03", s["E03"]["investigations"]),
                    ("budget_E04", s["E04"]["investigations"]), ("contention_E08", s["E08"]["investigations"]),
                    ("robustness_E11", s["E11"]["investigations"])):
        invs = conditional_population(ctx, s["E02"].get("per_family", 3)) if n is None else selection_population(ctx, n)
        manifests[name] = {"investigations": [{"plan_id": i.plan_id, "investigation_id": i.investigation_id,
                                               "family": i.family, "structure": i.structure, "source": i.source}
                                              for i in invs],
                           "selection_rule": "family x case; structure = FAMILY_SCHEDULE[case]; subsets: family k mod 4, "
                                             "case k mod 12 (outcome-blind)"}
    dev_ids = {(e["dataset"], e["question_id"]) for e in manifests["development"]["examples"]}
    full_ids = {(e["dataset"], e["question_id"]) for e in sampling.population(main, 50)["examples"]}
    overlap = dev_ids & full_ids
    for name, body in manifests.items():
        atomic_write_json(out / f"{name}.json", body)
    atomic_write_json(out / "index.json", {"mode": a.mode, "generated": utc_now(), "files": sorted(manifests),
                                           "development_disjoint_from_full": not overlap})
    print(f"wrote {len(manifests)} manifests to {out}; development disjoint from full E01: {not overlap}")
    return 0 if not overlap else 1


# ------------------------------------------------------------------ preflight
def preflight(argv=None) -> int:
    import argparse
    import importlib

    from .config import load_config
    from .live_tools import service_status

    p = argparse.ArgumentParser(description="Read-only preflight: services, datasets, configuration, frozen research "
                                            "modules, GPU visibility. Starts or stops nothing.")
    p.add_argument("--mode", choices=("smoke", "minor", "full"), default="smoke")
    p.add_argument("--output-dir")
    p.add_argument("--strict", action="store_true", help="exit 1 when a P0 dependency is unavailable")
    a = p.parse_args(argv)
    out = _out(a.output_dir, "_preflight")
    checks = {}
    try:
        cfg = load_config(a.mode, "main_paper")
        checks["configuration"] = {"ok": True, "fingerprint": cfg["_fingerprint"]}
    except Exception as exc:  # noqa: BLE001
        checks["configuration"] = {"ok": False, "error": str(exc)}
    for mod in ("capacity_conditioned", "capacity_flexible", "capacity_bounds", "normalform_model"):
        try:
            importlib.import_module(f"openvlharness.parsec_vl.research.{mod}")
            checks[f"research.{mod}"] = {"ok": True}
        except Exception as exc:  # noqa: BLE001
            checks[f"research.{mod}"] = {"ok": False, "error": str(exc)}
    services = service_status()
    checks["services"] = services
    reg = ds.registry(None)
    checks["datasets"] = {r["local_dataset_id"]: r["preparation_status"] for r in reg}
    from .suite import Context, environment

    checks["environment"] = environment(Context(run_dir=out, mode=a.mode, suite=None, config={}, _services=services))
    checks["source_identity"] = source_identity()["aggregate"]
    p0_blockers = []
    if not services["model"]["reachable"]:
        p0_blockers.append("model endpoint (E01 natural LIVE)")
    for tool, st in services["tools"].items():
        if not st["reachable"] and tool != "Camera_Trajectory_Tool":
            p0_blockers.append(f"{tool} (E00 profiling; E02/E08 FIXED_PLAN_LIVE)")
    checks["p0_blockers"] = p0_blockers
    checks["replay_and_reference_available"] = all(checks[f"research.{m}"]["ok"] for m in
                                                   ("capacity_conditioned", "capacity_flexible"))
    atomic_write_json(out / "preflight.json", checks)
    print(json.dumps({k: v for k, v in checks.items() if k not in ("environment",)}, indent=1, default=str)[:4000])
    print(f"wrote {out / 'preflight.json'}")
    return 1 if (a.strict and p0_blockers) else 0


# ------------------------------------------------------------------ plans
def generate_plans(argv=None) -> int:
    from .config import load_config
    from .suite import Context, conditional_population

    p = common_parser("Generate the benchmark-grounded conditional investigation plans for E2 (controlled, declared "
                      "templates on frozen benchmark examples) and write one JSON per plan.")
    p.add_argument("--plans-dir", help="output directory for plan JSON files")
    p.add_argument("--per-family", type=int, help="override investigations per family")
    p.add_argument("--structures", help="comma-separated declared structures (default: the mode's E02 setting)")
    p.add_argument("--families", help="comma-separated families (default: the mode's E02 setting)")
    p.add_argument("--only", help="comma-separated investigation ids to keep (frozen diagnostic sets)")
    p.add_argument("--selection-note", help="how this plan set was chosen (recorded in index.json)")
    a = p.parse_args(argv)
    cfg = load_config(a.mode)
    out = Path(a.plans_dir) if a.plans_dir else REPO / OUTPUT_ROOT / "_plans" / a.mode
    out.mkdir(parents=True, exist_ok=True)
    if (out / "index.json").is_file():
        raise SystemExit(f"{out} already holds a frozen plan set; choose a new --plans-dir (plans are never overwritten)")
    ctx = Context(run_dir=out, mode=a.mode, suite=None, config=cfg, split=a.split, estimates_profile=a.estimates_profile,
                  deployment=a.deployment or "two_gpu_shared")
    e2 = cfg["samples"]["E02"]
    invs = conditional_population(ctx, a.per_family or e2.get("per_family", 3),
                                  structures=a.structures.split(",") if a.structures else e2.get("structures"),
                                  families=a.families.split(",") if a.families else e2.get("families"))
    if a.only:
        keep = a.only.split(",")
        invs = [i for i in invs if i.investigation_id in keep]
        missing = sorted(set(keep) - {i.investigation_id for i in invs})
        if missing:
            raise SystemExit(f"requested investigations not generated: {missing}")
    index = []
    for inv in invs:
        atomic_write_json(out / f"{inv.investigation_id}.json", inv.to_dict())
        index.append({"file": f"{inv.investigation_id}.json", "plan_id": inv.plan_id, "category": inv.category,
                      "family": inv.family, "structure": inv.structure, "source": inv.source,
                      "plan_generation": {"generator": "investigations.generate (declared template)",
                                          "tokens": 0, "seconds": None,
                                          "note": "controlled workload: no model call; agent-generated plans are "
                                                  "reported separately"}})
    atomic_write_json(out / "index.json", {"generated": utc_now(), "plans": index, "estimates_source": ctx.estimates()[1],
                                           "estimates": ctx.estimates_meta, "split": a.split,
                                           "selection": a.selection_note or "declared population of the mode",
                                           "command": " ".join(["exp02_generate_plans.py"] + list(argv or sys.argv[1:]))})
    print(f"wrote {len(index)} plans to {out}")
    return 0


def validate_plans(argv=None) -> int:
    import argparse

    from .config import load_config
    from .investigations import Investigation, PlanInvalid, applicability, to_capacity_problem, validate
    from .reference import exact_optimum

    p = argparse.ArgumentParser(description="Validate plan files: structure, bindings, guards, depth, world closure, "
                                            "applicability class, capacity-model conversion and exact-reference "
                                            "solvability (complete action enumeration).")
    p.add_argument("--plans-dir", required=True)
    p.add_argument("--reference-seconds", type=float, default=10.0)
    a = p.parse_args(argv)
    cfg = load_config("smoke")
    res = cfg["resources"]
    rows, bad = [], 0
    for path in sorted(Path(a.plans_dir).glob("*.json")):
        if path.name == "index.json":
            continue
        row = {"file": path.name}
        try:
            inv = Investigation.from_dict(json.loads(path.read_text()))
            validate(inv)
            app = applicability(inv)
            problem = to_capacity_problem(inv, capacities=res["default"], workers=res["workers"],
                                          per_worker=res["per_worker_cap"])
            ref = exact_optimum(problem, {"objective": "robust"}, seconds=a.reference_seconds)
            row.update(valid=True, plan_id=inv.plan_id, applicability=app["class"], exact_reference=ref.get("status"),
                       robust_optimum=None if ref.get("value") is None else str(ref["value"]))
        except (PlanInvalid, KeyError, TypeError, ValueError) as exc:
            bad += 1
            row.update(valid=False, error=f"{type(exc).__name__}: {exc}"[:300])
        rows.append(row)
    atomic_write_json(Path(a.plans_dir) / "validation.json", {"validated": utc_now(), "plans": rows, "invalid": bad})
    for r in rows:
        print(json.dumps(r))
    print(f"{len(rows) - bad} valid, {bad} invalid -> {Path(a.plans_dir) / 'validation.json'}")
    return 1 if bad else 0


# ------------------------------------------------------------------ post-processing on existing runs
def _post_parser(description: str):
    import argparse

    p = argparse.ArgumentParser(description=description)
    run_arg(p)
    p.add_argument("--experiments", help="comma-separated subset (default: all in the run)")
    return p


def aggregate_results(argv=None) -> int:
    from .metrics import coverage
    from .reporting import records

    a = _post_parser("Recompute per-experiment summaries, metrics and paired statistics from stored records, and "
                     "write a run-level aggregate (statistics/aggregate.json).").parse_args(argv)
    run = resolve_run(a)
    out = refinalize(run, only=a.experiments.split(",") if a.experiments else None)
    agg = {}
    for eid, res in out["results"].items():
        agg[eid] = {"coverage": res["summary"]["coverage"], "verification": res["summary"]["verification_level"]}
    atomic_write_json(run / "statistics" / "aggregate.json", agg)
    print(json.dumps(agg, indent=1))
    return 0


def generate_tables(argv=None) -> int:
    a = _post_parser("Regenerate CSV/JSON/Markdown/LaTeX tables (per experiment and main-paper tables).").parse_args(argv)
    run = resolve_run(a)
    out = refinalize(run, only=a.experiments.split(",") if a.experiments else None)
    from .reporting import _main_tables

    _main_tables(out["ctx"])
    tables = sorted(str(p.relative_to(run)) for p in run.glob("**/tables/*.tex"))
    print("\n".join(tables) or "no tables")
    return 0


def generate_figures(argv=None) -> int:
    a = _post_parser("Regenerate headless PDF/PNG figures from stored records (no display needed).").parse_args(argv)
    run = resolve_run(a)
    refinalize(run, only=a.experiments.split(",") if a.experiments else None)
    figs = sorted(str(p.relative_to(run)) for p in run.glob("**/figures/*") if p.suffix in (".pdf", ".png", ".md"))
    print("\n".join(figs) or "no figures")
    return 0


def generate_reports(argv=None) -> int:
    from .reporting import aggregate

    a = _post_parser("Regenerate every REPORT.md / VERIFICATION.md / PAPER_FINDINGS.md and the aggregate "
                     "MAIN_PAPER_RESULTS.md, SUPPLEMENTARY_RESULTS.md, PAPER_RESULTS_INDEX.md.").parse_args(argv)
    run = resolve_run(a)
    out = refinalize(run, only=a.experiments.split(",") if a.experiments else None)
    paths = aggregate(out["ctx"], out["results"], suite=None)
    print("\n".join(paths.values()))
    return 0


def audit_results(argv=None) -> int:
    from .audit import audit_run
    from .reporting import run_verification_md

    p = _post_parser("Independent audit of a run's records and traces (budgets, occupancy, causality, timing, "
                     "scoring, denominators, exact-reference scope, table correspondence, labelling).")
    p.add_argument("--strict", action="store_true", help="exit 1 on any failed check")
    a = p.parse_args(argv)
    run = resolve_run(a)
    audit = audit_run(run)
    atomic_write_json(run / "audits" / "run_audit.json", audit)
    (run / "VERIFICATION.md").write_text(run_verification_md(audit))
    for e, ea in audit["experiments"].items():
        fails = [c["check"] for c in ea["checks"] if not c["ok"] and not c["warning"]]
        print(f"{e}: {ea['passed']} pass, {ea['failed']} fail, {ea['warnings']} warn" + (f" FAILED: {fails}" if fails else ""))
    print(f"total: {audit['passed']} pass, {audit['failed']} fail, {audit['warnings']} warn -> {run / 'VERIFICATION.md'}")
    from .progress import audit_disposition, set_disposition

    disposition = audit_disposition(audit)
    set_disposition(disposition, audit, run_dir=run)
    print(f"campaign disposition: {disposition}")
    return 1 if (a.strict and audit["failed"]) else 0
