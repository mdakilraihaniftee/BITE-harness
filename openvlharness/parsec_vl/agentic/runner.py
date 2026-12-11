"""Command-line layer shared by every script in scripts/parsec_vl/experiments/."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from . import OUTPUT_ROOT
from .checkpoints import atomic_write_json, read_json
from .registry import EXPERIMENTS, PRIORITY_ORDER, allowed, experiment
from .run_identity import REPO


def common_parser(description: str, *, master: bool = False, default_mode: str = "smoke") -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=description, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mode", choices=("smoke", "minor", "full"), default=default_mode,
                   help="sample-size mode (configs/parsec_vl/experiments/<mode>.yaml)")
    p.add_argument("--execute", action="store_true",
                   help="execute (master runners print the plan only for minor/full without this flag)")
    p.add_argument("--plan-only", action="store_true", help="print and save the execution plan; execute nothing")
    p.add_argument("--output-dir", help=f"output root (default {OUTPUT_ROOT})")
    p.add_argument("--run-id", help="run directory name (default: generated, never reused implicitly)")
    p.add_argument("--resume", action="store_true", help="continue a compatible interrupted run (--run-id required)")
    p.add_argument("--datasets", help="comma-separated dataset ids (natural experiments)")
    p.add_argument("--samples-per-dataset", type=int, help="override per-dataset sample count (natural experiments)")
    p.add_argument("--methods", help="comma-separated methods, e.g. B2,B3,B5,B6,B7")
    p.add_argument("--variants", help="comma-separated ablation variants, e.g. A0,A1,A4")
    p.add_argument("--models", help="comma-separated backbone ids (E09)")
    p.add_argument("--workers", help="comma-separated worker counts (E07)")
    p.add_argument("--seeds", help="comma-separated seeds")
    p.add_argument("--execution-mode", choices=("LIVE", "FIXED_PLAN_LIVE", "TRACE_REPLAY", "FIXTURE_TEST"),
                   help="override: FIXED_PLAN_LIVE runs conditional plans on physical tools when reachable; "
                        "FIXTURE_TEST runs natural/profiling plumbing on fixtures (never a result)")
    p.add_argument("--max-wall-seconds", type=float, help="campaign wall budget; remaining jobs become NOT_EXECUTED")
    p.add_argument("--per-task-timeout", type=float, help="per tool call timeout in live execution (s)")
    p.add_argument("--max-workers", type=int, help="upper bound on concurrent live executions (default sequential)")
    p.add_argument("--strict", action="store_true", help="raise on any job exception or schema error")
    p.add_argument("--include-optional", action="store_true", help="include optional experiments/configs")
    p.add_argument("--allow-external-search", action="store_true",
                   help="permit authorized external search (still requires the recorded authorization file and caps)")
    p.add_argument("--split", choices=("test", "development"), default="test",
                   help="test: the confirmatory populations; development: disjoint pilot examples (readiness runs)")
    p.add_argument("--estimates-profile",
                   help="frozen E0 duration_estimates.json from a development profiling run; consumed by every "
                        "scheduler and deadline (required by physical FIXED_PLAN_LIVE experiments)")
    p.add_argument("--record-artifact-timing", action="store_true", help="record calibration-grade fixed-plan timestamps")
    p.add_argument("--b8-inventory", type=Path, help="frozen B8 physical inventory")
    p.add_argument("--b8-shard", type=int, help="independent worker index in the frozen B8 inventory")
    p.add_argument("--duration-profile", type=Path, help="hardware-bound B8 empirical duration profile")
    p.add_argument("--duration-regime", choices=("warm_sequential", "warm_fixed_plan"), default="warm_fixed_plan")
    p.add_argument("--duration-vector", choices=("nominal", "conservative"), default="nominal")
    p.add_argument("--plans", help="directory of frozen plan JSON files with index.json (exp02_generate_plans.py or a "
                                   "frozen diagnostic set); replaces the generated conditional population")
    p.add_argument("--agent-plans", help="(E01F) frozen agent-plan manifest directory written by "
                                         "agent_plans.py (contains FROZEN.json and index.json)")
    p.add_argument("--live-counterpart", action="store_true",
                   help="(E02/E03/E04/E08) run the physical counterpart E02L/E03L/E04L/E08L on its declared live "
                        "subpopulation")
    p.add_argument("--priority", choices=("P0", "P1", "P2", "all"), default="all",
                   help="P0 only, P0+P1, or all priorities")
    p.add_argument("--gpus", help="GPUs of the deployment to use, e.g. 2,3 (two_gpu_shared) or 0,1,2,3 "
                                  "(four_gpu_replicated); must match a deployment in services.yaml")
    p.add_argument("--deployment", help="deployment name in configs/parsec_vl/experiments/services.yaml "
                                        "(default: its default_deployment)")
    p.add_argument("--replicas", help="restrict the deployment to these replicas, e.g. A")
    p.add_argument("--concurrent-offline", action="store_true",
                   help="run CPU-only experiments (replay, exact references, retained evidence) in one bounded "
                        "background thread while physical experiments run")
    if master:
        p.add_argument("--main-run", help="(supplementary) reuse this main-paper run directory")
        p.add_argument("--campaign-profile", choices=("practical", "replay", "supplementary", "supplementary_essential", "mixed"),
                       help="configs/parsec_vl/experiments/campaign_profiles.yaml (default: practical for the "
                            "main-paper runner, supplementary for the supplementary runner)")
        p.add_argument("--experiments", help="comma-separated subset, e.g. E01,E02")
        p.add_argument("--skip-experiments", help="comma-separated experiments to skip")
        p.add_argument("--dispatch", choices=("prepare", "worker", "cpu", "merge"))
        p.add_argument("--shard-count", type=int)
        p.add_argument("--shard-index", type=int)
        p.add_argument("--protocol-freeze", type=Path)
        p.add_argument("--comparability", type=Path)
    return p


def _print_plan(ctx, plans: dict, skipped: dict) -> dict:
    total_new = sum(p["new"] for p in plans.values())
    total_reused = sum(p["reused"] for p in plans.values())
    services = ctx.services()
    lines = ["=" * 78, f"Execution plan — run {ctx.run_dir.name} ({ctx.mode}, suite {ctx.suite or 'single'})", "=" * 78]
    for eid, p in plans.items():
        lines.append(f"{eid:5s} {EXPERIMENTS[eid].title[:44]:44s} jobs={p['total']:5d} new={p['new']:5d} "
                     f"reused={p['reused']:4d} done={p['already_done']:4d} blocked={sum(p['blocked'].values()):4d}")
        if p["blocked"]:
            lines.append(f"      blocked dispositions: {p['blocked']}")
        if p.get("identical_within_plan"):
            lines.append(f"      identical configurations within the plan (run once, reused): {p['identical_within_plan']}")
        lines.append(f"      execution modes: {p.get('execution_modes')}")
        lines.append(f"      distinct examples/plans: {p['distinct_examples']}; methods/variants: {', '.join(p['methods'])}")
        mc = p["model_calls_estimate"]
        mc_text = (f"final-answer {mc['final_answer_calls']}; natural-agent {mc['natural_agent_calls']}"
                   f"{'' if not mc['natural_agent_rollouts'] else ' over ' + str(mc['natural_agent_rollouts']) + ' rollouts'}"
                   f"; planner {mc['planner_calls']}; judge {mc['judge_calls']}") if isinstance(mc, dict) else mc
        lines.append(f"      expected tool calls: {p['tool_calls_estimate']}; model calls: {mc_text}")
    for eid, why in skipped.items():
        lines.append(f"{eid:5s} SKIPPED: {why}")
    lines += ["-" * 78, f"Deployment: {ctx.deployment} (replicas {ctx.replicas}); physical rollouts run one investigation "
              f"at a time per replica, all arms of a question/plan on the same replica",
              f"New rollouts: {total_new}; reused rollouts: {total_reused}",
              f"Seeds: {ctx.seeds or ctx.config['replay']['seeds']}; budget levels: {list(ctx.config['budgets']['levels'])}; "
              f"deadline levels: {list(ctx.config['deadlines']['levels'])}",
              f"Resources: {ctx.config['resources']['default']} (logical), workers {ctx.config['resources']['workers']}",
              f"Services: router={services['router']['reachable']} model={services['model']['reachable']} tools="
              f"{ {k: v['reachable'] for k, v in services['tools'].items()} }",
              "External services: none (search disabled unless --include-optional --allow-external-search + authorization)",
              f"Duration estimates: {_estimates_line(ctx)}",
              "Runtime estimate: not stated (no profiling evidence in this run yet)" if not _profiled(ctx) else
              "Runtime estimate: see E00 tool_latency_summary.csv (tool time only)",
              f"Output directory: {ctx.run_dir}", "=" * 78]
    print("\n".join(lines), flush=True)
    return {"experiments": {e: {k: v for k, v in p.items() if k != "jobs"} for e, p in plans.items()},
            "skipped": skipped, "new": total_new, "reused": total_reused}


def _profiled(ctx) -> bool:
    return bool(ctx.estimates_profile) or any(ctx.run_dir.glob("*/E00_system_profile/duration_estimates.json"))


def _estimates_line(ctx) -> str:
    ctx.estimates()
    m = ctx.estimates_meta or {}
    if m.get("source") == "priors":
        return "declared priors (montecarlo.PROBE_PRIORS); no frozen E0 profile given"
    return f"{m.get('source')} {m.get('profile')} (fingerprint {str(m.get('fingerprint'))[:12]}); priors for " \
           f"{m.get('fallback_priors')}"


def campaign_requirements(ctx, selected: list[str]) -> dict:
    """What the selected experiments need, and what is missing now (read-only probes)."""
    import yaml

    from .suite import search_authorized

    prof = yaml.safe_load((REPO / "configs/parsec_vl/experiments/campaign_profiles.yaml").read_text())
    services = ctx.services()
    missing = []
    natural = [e for e in selected if e in prof["natural_live"]]
    if "E10b" in natural and not search_authorized(ctx)[0]:
        natural.remove("E10b")
    physical = [e for e in selected if e in prof["physical"]]
    needs_profile = [e for e in selected if e in prof["needs_profile"]]
    answering = [e for e in selected if e in ((ctx.config.get("answer_generation") or {}).get("experiments") or [])]
    if (natural or answering) and not services["model"]["reachable"]:
        missing.append(f"model endpoint {services['model']['url']} unreachable (needed by {natural + answering})")
    if physical:
        down = [t for t, v in services["tools"].items() if not v["reachable"]]
        if down:
            missing.append(f"tool services unreachable: {down} (needed by {physical})")
    if needs_profile:
        ctx.estimates()
        if (ctx.estimates_meta or {}).get("source") == "priors":
            missing.append(f"no frozen E0 development profile: pass --estimates-profile <E0 run>/main/"
                           f"E00_system_profile/duration_estimates.json (needed by {needs_profile})")
    return {"selected": selected, "modes": {e: prof["execution_modes"].get(e) for e in selected},
            "natural_live": natural, "physical": physical, "needs_profile": needs_profile, "missing": missing,
            "services": {"model": services["model"], "router": services["router"],
                         "tools": {k: v["reachable"] for k, v in services["tools"].items()}},
            "remedy": ["python scripts/parsec_vl/experiments/services.py status",
                       "python scripts/parsec_vl/experiments/services.py start --authorize-gpus 2,3",
                       "python scripts/parsec_vl/experiments/services.py verify",
                       "python scripts/parsec_vl/experiments/exp00_system_profile.py --mode full --run-id e00-<date>",
                       "or run an offline campaign: --campaign-profile replay"] if missing else []}


def run_experiments(ctx, selected: list[str], *, plan_only: bool, suite: str | None) -> int:
    from . import reporting, suite as S

    skipped = {}
    runnable = []
    for eid in selected:
        exp = EXPERIMENTS[eid]
        if not allowed(eid, ctx.priority):
            skipped[eid] = f"SKIPPED_BY_PRIORITY ({exp.priority} > {ctx.priority})"
        elif exp.optional and suite is not None and not ctx.include_optional:
            skipped[eid] = "optional: pass --include-optional (search additionally needs --allow-external-search)"
        else:
            runnable.append(eid)
    runnable.sort(key=lambda e: (PRIORITY_ORDER[EXPERIMENTS[e].priority], selected.index(e)))
    plans = {}
    for eid in runnable:
        if eid == "E06":   # analysis of records produced by earlier experiments of this run
            plans[eid] = S.plan(ctx, eid)
            continue
        plans[eid] = S.plan(ctx, eid)
    plan_doc = _print_plan(ctx, plans, skipped)
    S.write_run_identity(ctx, runnable, plans)
    ctx.run_dir.mkdir(parents=True, exist_ok=True)
    with open(ctx.run_dir / "planned_rollouts.jsonl", "w", encoding="utf-8") as fh:
        for eid, p in plans.items():
            for j in p["jobs"]:
                fh.write(json.dumps({"experiment": eid, "rollout_key": j.rollout_key,
                                     "execution_mode": j.key.get("execution_mode"), "method": j.key.get("method"),
                                     "variant": j.key.get("variant"), "plan_id": j.key.get("plan_id"),
                                     "dataset": j.key.get("dataset"), "question_id": j.key.get("question_id"),
                                     "disposition": j.disposition or "RUN", "reason": j.reason}, default=str) + "\n")
    atomic_write_json(ctx.run_dir / "execution_plan.json", plan_doc)
    if plan_only:
        print("Plan only: nothing executed. Re-run with --execute to run it.")
        return 0
    from . import progress as progress_state
    from .display import LiveDisplay

    progress_state.campaign_begin(ctx, plans, skipped)
    view = LiveDisplay().start()   # terminal progress (TTY panel, or periodic lines in a log)
    try:
        code = _execute_campaign(ctx, runnable, plans, suite)
    except BaseException:
        progress_state.campaign_end(ok=False)
        view.stop()
        raise
    progress_state.campaign_end(ok=True)
    view.stop()
    return code


# Trace analyses of this run's records: planned when they start, never in the concurrent offline thread.
# 2026-12-07 correction: E02F runs after every physical and natural experiment of the chain; E06 runs
# last, after the offline thread has joined (it analyses natural, physical AND replay populations).
# Before, E06 ran inside the physical chain in profile order, i.e. before E01P had executed.
AFTER_PHYSICAL = ("E06", "E02F")
ANALYSIS_ORDER = ("E02F", "E06")      # dependency order of the final analyses


def execution_order(runnable: list[str], offline: list[str]) -> dict[str, list[str]]:
    """Execution order: the physical/natural chain, the concurrent offline chain, then the analyses."""
    chain = [e for e in runnable if e not in offline and e not in AFTER_PHYSICAL]
    analyses = [e for e in ANALYSIS_ORDER if e in runnable]
    return {"chain": chain, "offline": [e for e in offline if e not in AFTER_PHYSICAL],
            "after_chain": [e for e in analyses if e == "E02F"],
            "after_all": [e for e in analyses if e != "E02F"]}


def _execute_campaign(ctx, runnable: list[str], plans: dict, suite: str | None) -> int:
    from . import progress as progress_state, reporting, suite as S

    results = {}
    ctx._campaign_planned = sum(p["total"] for p in plans.values())
    import threading

    lock = threading.Lock()

    def run_one(eid: str) -> None:
        if ctx.wall_exhausted():
            print(f"[{eid}] wall budget reached: remaining jobs recorded as NOT_EXECUTED", flush=True)
        planned = S.plan(ctx, eid) if eid in AFTER_PHYSICAL else plans[eid]
        print(f"[{eid}] executing {planned['total']} job(s) ...", flush=True)
        try:
            counts = S.execute(ctx, eid, planned)
        except BaseException as exc:
            progress_state.experiment_failed(eid, exc)
            raise
        exp_dir = S.experiment_dir(ctx, EXPERIMENTS[eid])
        with lock:   # report generation (matplotlib) is not thread-safe
            results[eid] = reporting.finalize(ctx, eid, exp_dir, command=ctx.command)
        a = results[eid]["audit"]
        print(f"[{eid}] {counts} -> {exp_dir.relative_to(ctx.run_dir)}/REPORT.md "
              f"(audit {a['passed']} pass / {a['failed']} fail / {a['warnings']} warn; "
              f"{results[eid]['summary']['verification_level']})", flush=True)

    offline = [e for e in runnable if e not in AFTER_PHYSICAL and plans[e]["jobs"] and not any(S.is_physical(j) or
               j.key.get("execution_mode") in ("LIVE", "FIXED_PLAN_LIVE") for j in plans[e]["jobs"])]
    order = execution_order(runnable, offline)
    errors: list = []
    if ctx.concurrent_offline and order["offline"] and order["chain"]:
        print(f"Concurrent offline thread (1 worker): {order['offline']}; physical chain: {order['chain']}; "
              f"then {order['after_chain']}; after all: {order['after_all']}", flush=True)

        def offline_chain():
            try:
                for e in order["offline"]:
                    run_one(e)
            except BaseException as exc:  # noqa: BLE001 - surfaced after the physical chain
                errors.append(exc)
        th = threading.Thread(target=offline_chain, name="offline-experiments", daemon=True)
        th.start()
        for eid in order["chain"] + order["after_chain"]:
            run_one(eid)
        th.join()
        if errors:
            raise errors[0]
    else:
        for eid in order["chain"] + order["offline"] + order["after_chain"]:
            run_one(eid)
    for eid in order["after_all"]:
        run_one(eid)
    paths = reporting.aggregate(ctx, results, suite=suite)
    for name, path in paths.items():
        print(f"wrote {path}")
    audit = read_json(ctx.run_dir / "audits" / "run_audit.json") or {}
    from . import progress as progress_state

    disposition = progress_state.audit_disposition(audit)
    progress_state.set_disposition(disposition, audit)
    print(f"Campaign disposition: {disposition} (audit {audit.get('passed')} pass / {audit.get('failed')} fail / "
          f"{audit.get('warnings')} warn)", flush=True)
    return 1 if audit.get("failed") else 0


def main_experiment(eid: str, argv: list[str] | None = None, *, extra=None, description: str = "") -> int:
    from .suite import new_context

    exp = experiment(eid)
    p = common_parser(description or f"{exp.id}: {exp.title}. {exp.question}")
    if extra:
        extra(p)
    args = p.parse_args(argv)
    if getattr(args, "live_counterpart", False):
        if f"{exp.id}L" not in EXPERIMENTS:
            raise SystemExit(f"{exp.id} has no physical counterpart (available: E02, E03, E04, E08)")
        exp = EXPERIMENTS[f"{exp.id}L"]
    args._argv = [f"scripts/parsec_vl/experiments/{exp.script}"] + list(argv if argv is not None else sys.argv[1:])
    ctx = new_context(args, suite=None)
    if getattr(args, "input_run", None):
        ctx.input_run = Path(args.input_run)
    if getattr(args, "plans", None):
        ctx.config["plans_dir"] = str(args.plans)
    if getattr(args, "agent_plans", None):
        ctx.config["agent_plans_dir"] = str(args.agent_plans)
    return run_experiments(ctx, [exp.id], plan_only=args.plan_only, suite=None)


def main_suite(suite: str, argv: list[str] | None = None) -> int:
    from .suite import new_context

    desc = {"main_paper": "Main-paper master runner: preflight, E0, E1, E2, E3 (A0-A5), E4, E5/E5b, E6, E8 "
                          "principal demonstration, aggregation, statistics, tables, figures, report, audit.",
            "supplementary": "Supplementary master runner: E0 summaries, E6, supplementary E3, E4b, E7, E8, E9, E10, "
                             "E11, optional E10b/E12/E13b, E13, mathematical summaries, report, audit."}[suite]
    p = common_parser(desc + "\n\nWithout --execute, minor/full modes print the plan only; smoke executes.", master=True)
    args = p.parse_args(argv)
    args._argv = [f"scripts/parsec_vl/experiments/run_all_{'main_paper' if suite == 'main_paper' else 'supplementary'}.py"] \
        + list(argv if argv is not None else sys.argv[1:])
    if args.main_run and not args.run_id:
        args.resume = True   # supplementary results are added to the main-paper run directory
    import yaml

    profiles = yaml.safe_load((REPO / "configs/parsec_vl/experiments/campaign_profiles.yaml").read_text())
    profile_name = args.campaign_profile or ("practical" if suite == "main_paper" else "supplementary")
    profile = profiles["profiles"][profile_name]
    if profile["suite"] != suite and profile_name != "mixed":   # mixed: a declared list for either runner
        raise SystemExit(f"campaign profile {profile_name} belongs to the {profile['suite']} runner")
    if profile_name == "mixed" and not args.experiments:
        raise SystemExit("--campaign-profile mixed requires --experiments (a prospectively declared list)")
    ctx = new_context(args, suite=suite)
    ctx.campaign_profile = profile_name
    if getattr(args, "agent_plans", None):
        ctx.config["agent_plans_dir"] = str(args.agent_plans)
    if args.main_run:
        main_dir = Path(args.output_dir or REPO / OUTPUT_ROOT) / args.main_run
        if not main_dir.is_dir():
            raise SystemExit(f"--main-run {args.main_run}: {main_dir} does not exist")
        ctx.input_run = main_dir
        ctx.reuse_run = main_dir
    selected = list(profile["experiments"] or ctx.config["experiments"])
    if args.experiments:
        selected = [experiment(e).id for e in args.experiments.split(",")]
    if args.skip_experiments:
        skip = {experiment(e).id for e in args.skip_experiments.split(",")}
        selected = [e for e in selected if e not in skip]
    if args.dispatch:
        from .distributed import dispatch

        return dispatch(ctx, selected, args)
    plan_only = args.plan_only or (args.mode != "smoke" and not args.execute)
    print(_preflight_banner(ctx), flush=True)
    req = campaign_requirements(ctx, [e for e in selected if allowed(e, ctx.priority)])
    req["campaign_profile"] = profile_name
    print(f"Campaign profile: {profile_name} — modes: {req['modes']}", flush=True)
    if req["missing"]:
        ctx.run_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_json(ctx.run_dir / "campaign_preflight.json", req)
        print("Campaign preflight: MISSING REQUIREMENTS\n  - " + "\n  - ".join(req["missing"]) +
              "\nRemedy:\n  " + "\n  ".join(req["remedy"]), flush=True)
        if not plan_only:
            print(f"Stopped before launching anything (see {ctx.run_dir / 'campaign_preflight.json'}).", flush=True)
            return 2
        print("Plan only: the plan below marks the affected rollouts as blocked.", flush=True)
    return run_experiments(ctx, selected, plan_only=plan_only, suite=suite)


def _preflight_banner(ctx) -> str:
    s = ctx.services()
    blockers = [k for k, v in s["tools"].items() if not v["reachable"]]
    return (f"Preflight: router {'up' if s['router']['reachable'] else 'DOWN'}; model "
            f"{'up' if s['model']['reachable'] else 'DOWN (natural LIVE runs -> MISSING_DEPENDENCY)'}; "
            f"unreachable tools: {blockers or 'none'} (nothing is started by this runner)")


# ------------------------------------------------------------------ utilities on existing runs
def context_for_run(run_dir: Path):
    import yaml

    from .suite import Context

    run_dir = Path(run_dir)
    config = yaml.safe_load((run_dir / "resolved_config.yaml").read_text())
    plan = read_json(run_dir / "experiment_manifest.json") or {}
    return Context(run_dir=run_dir, mode=config.get("mode", plan.get("mode", "smoke")), suite=plan.get("suite"),
                   config=config)


def refinalize(run_dir: Path, *, only: list[str] | None = None) -> dict[str, Any]:
    """Regenerate summaries, statistics, tables, figures and reports from stored records."""
    from . import reporting

    ctx = context_for_run(run_dir)
    results = {}
    for d in sorted(Path(run_dir).glob("*/E*_*")):
        eid = d.name.split("_")[0]
        if (d / "raw_results.jsonl").is_file() and (not only or eid in only):
            results[eid] = reporting.finalize(ctx, eid, d, command="(regenerated from stored records)")
    return {"ctx": ctx, "results": results}


def latest_run() -> Path | None:
    root = REPO / OUTPUT_ROOT
    runs = sorted((p for p in root.glob("*") if (p / "resolved_config.yaml").is_file()), key=lambda p: p.stat().st_mtime)
    return runs[-1] if runs else None


def run_arg(p: argparse.ArgumentParser) -> None:
    p.add_argument("--run-dir", help="existing run directory (default: most recent run under the output root)")


def resolve_run(args) -> Path:
    run = Path(args.run_dir) if args.run_dir else latest_run()
    if run is None or not (run / "resolved_config.yaml").is_file():
        raise SystemExit("no run directory found; pass --run-dir")
    return run


def dump(value) -> str:
    return json.dumps(value, indent=1, default=str)
