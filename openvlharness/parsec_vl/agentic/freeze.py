"""Versioned experimental-protocol freeze (``EXPERIMENT_FREEZE.json``).

Generated *before* the small evaluation is launched; read-only probes only (no model or
tool calls). It pins everything that determines what a campaign measures:

source and configuration fingerprints, dataset revisions, the small and full sample
manifests, the development population, model identities, prompts (agent profile, plan
protocol, E01P plan-encouraging instruction), methods, ablations, the frozen E0 profile
fingerprint, budget and deadline rules (and the calibration that inspected them),
logical resource capacities, GPU deployment, seeds, timeout policy, statistical protocol
and planned comparisons.

A correction after the small run is recorded by generating a *new* freeze id with
``--supersedes <old id> --correction "<what changed and why>"``; an existing freeze is
never overwritten. ``--verify <freeze>`` compares the current source/configuration with a
freeze and exits 1 on any difference (the master wrappers call it before executing).

    python -m openvlharness.parsec_vl.agentic.freeze --freeze-id freeze-20261206-v1 \
        --estimates-profile <E0 duration_estimates.json> [--calibration <calibration.json>]
    python -m openvlharness.parsec_vl.agentic.freeze --verify <dir>/EXPERIMENT_FREEZE.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

from .checkpoints import atomic_write_json, atomic_write_text, read_json
from .run_identity import REPO, fingerprint, git_state, source_identity, utc_now

OUT = REPO / "outputs/parsec_vl/icaps2027-agentic-experiments/freeze"
CHECKED = ("source_fingerprint", "config_fingerprints", "dataset_revisions", "prompts", "estimates_profile",
           "refinement_protocol")


def _sha(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def _contexts(estimates_profile: str | None, deployment: str | None):
    from .suite import new_context

    out = {}
    for mode in ("minor", "full"):
        for suite in ("main_paper", "supplementary"):
            ns = SimpleNamespace(mode=mode, run_id=f"_freeze-probe-{mode}-{suite}", output_dir=str(OUT / "_probe"),
                                 estimates_profile=estimates_profile, deployment=deployment, gpus=None, replicas=None)
            out[(mode, suite)] = new_context(ns, suite=suite)
    return out


def _manifest(pop: dict) -> dict:
    return {"manifest_fingerprint": pop["manifest_fingerprint"], "per_dataset": pop["per_dataset"],
            "offset_units": pop["offset_units"], "datasets": pop["datasets"], "unavailable": pop["unavailable"],
            "examples": [(e["dataset"], e.get("question_id"), e.get("row_position")) for e in pop["examples"]]}


def refinement_protocol(cfg: dict) -> dict:
    """Protocol elements added by the refinement (frozen before confirmatory plans are generated)."""
    from . import agent_plans as AP
    from . import answering as ANS
    from . import workloads as W
    from .policies import BASELINES, FACTORIAL
    from dataclasses import asdict

    return {
        "candidate_planning": {"family_datasets": AP.FAMILY_DATASETS, "max_attempts": AP.MAX_ATTEMPTS,
                               "transport_retries": AP.TRANSPORT_RETRIES,
                               "full_candidates_per_family": (cfg.get("samples", {}).get("E01F") or {}),
                               "selection_rule": "first cap units of the frozen order per family dataset; test split "
                                                 "(offset 0) confirmatory, development split (offset 60) pilot"},
        "planner_prompt_sha256": AP.prompt_identity(), "planner_prompt": AP.PLANNER_PROMPT,
        "planner_decoding": AP.PLANNER_DECODING, "eligibility_rules": AP.ELIGIBILITY_RULES,
        "agent_plan_p_ok_prior": AP.P_OK_PRIOR,
        "answer_prompt_sha256": ANS.prompt_identity(), "answer_prompt": ANS.ANSWER_PROMPT,
        "answer_decoding": ANS.ANSWER_DECODING, "evidence_limits": ANS.EVIDENCE_LIMITS,
        "answer_generation": cfg.get("answer_generation"), "replay_answer_policy": ANS.REPLAY_ANSWER_POLICY,
        "generator": {"version": W.GENERATOR_VERSION, "refined_schedule": list(W.REFINED_SCHEDULE),
                      "physical_cases": W.PHYSICAL_CASES, "contention_schedule": list(W.CONTENTION_SCHEDULE),
                      "contention_physical_cases": W.CONTENTION_PHYSICAL_CASES, "credit_rule": W.CREDIT_RULE,
                      "branch_world_weights": W.BRANCH_VARIANTS},
        "strata": {"definitions": {"S-BUD": "union charge > worst-case mandatory charge",
                                   "S-SPEC": "speculation-safe guarded action and T_wait > T_opt (robust objective)",
                                   "S-WAIT": "speculation decision exists and T_opt = T_wait (waiting attains optimum)",
                                   "S-PAR": "single outcome, no guarded speculation, >= 2 independent actions",
                                   "S-CONT": "mandatory work shares a unit-capacity service with an observation"},
                   "quotas": (cfg.get("workloads") or {}).get("quotas")},
        "operating_point": cfg.get("operating_point"),
        "factorial": {"cells": {f"{d}/{r}": m for (d, r), m in FACTORIAL.items()},
                      "definitions": {m: asdict(BASELINES[m]) for m in ("B6", "B6R", "B6D", "B6DR", "B7")},
                      "config": cfg.get("factorial")},
        "primary_endpoints": (cfg.get("statistics") or {}).get("primary_endpoints"),
        "development_confirmatory": {"development_offset_units": cfg["sampling"]["development_offset_units"],
                                     "small_campaigns": "development split (PILOT)",
                                     "full_campaigns": "test split (confirmatory)"},
    }


def agent_plan_manifest(path: str | None) -> dict | None:
    if not path:
        return None
    d = Path(path) if Path(path).is_absolute() else REPO / path
    frozen = read_json(d / "FROZEN.json")
    if not frozen:
        raise SystemExit(f"{d}: no FROZEN.json")
    index = read_json(d / "index.json") or {"plans": []}
    actual = {p["candidate_id"]: hashlib.sha256((d / p["file"]).read_bytes()).hexdigest()
              if (d / p["file"]).is_file() else None for p in index["plans"]}
    if actual != frozen["plan_files_sha256"]:
        raise SystemExit(f"{d}: plan files differ from FROZEN.json (frozen plans are immutable)")
    return {"path": str(d), "candidate_manifest_fingerprint": frozen["candidate_manifest_fingerprint"],
            "plan_manifest_fingerprint": frozen["plan_manifest_fingerprint"],
            "plan_files_sha256": actual, "summary": frozen["summary"]}


def build(estimates_profile: str | None, calibration: str | None, deployment: str | None) -> dict:
    from . import datasets as ds
    from . import sampling
    from .investigations import FAMILIES
    from .natural import PLAN_ENCOURAGEMENT, plan_prompt_identity
    from .. import harness

    ctxs = _contexts(estimates_profile, deployment)
    main_full = ctxs[("full", "main_paper")]
    cfg = main_full.config
    main = [ds.resolve(n) for n in cfg["datasets"]["main"]]
    names = sorted(set(main) | {n for f in FAMILIES.values() for n in f})
    orders = {n: main_full.order(n) for n in main if ds.registry_entry(n)["preparation_status"] == "PREPARED"}
    est, src = main_full.estimates()
    agent_cfg = REPO / cfg["live"]["agent_config"]
    from .services import load as load_services

    services = load_services()
    sid = source_identity()
    cal = read_json(Path(calibration)) if calibration else None
    small, full = (ctxs[("minor", "main_paper")].samples("E01").get("per_dataset", 2),
                   main_full.samples("E01").get("per_dataset", 50))
    doc = {
        "schema": "parsec-agentic-freeze-v1", "generated": utc_now(), "git": git_state(),
        "source_fingerprint": sid["aggregate"], "source_files": len(sid["files"]),
        "config_fingerprints": {f"{m}/{s}": c.config["_fingerprint"] for (m, s), c in ctxs.items()},
        "dataset_revisions": {n: ds.revision(n) for n in names},
        "sample_manifests": {
            "small_E01": _manifest(sampling.population(main, small, orders=orders)),
            "full_E01": _manifest(sampling.population(main, full, orders=orders)),
            "small_E01P": {"per_dataset": ctxs[("minor", "main_paper")].samples("E01P").get("per_dataset"),
                           "rule": "first units of the same frozen order as E01 (a prefix of the E01 manifest)"},
            "full_E01P": {"per_dataset": main_full.samples("E01P").get("per_dataset"),
                          "rule": "first units of the same frozen order as E01 (a prefix of the E01 manifest)"},
            "conditional": "benchmark examples per family from the same frozen orders (sampling.family_examples); "
                           "structure = FAMILY_SCHEDULE[case]"},
        "development_population": _manifest(sampling.development(main, 4, orders=orders)),
        "models": cfg["models"],
        "prompts": {"agent_config": str(agent_cfg.relative_to(REPO)), "agent_config_sha256": _sha(agent_cfg),
                    "plan_prompt_sha256": hashlib.sha256(harness.PLAN_PROMPT.encode()).hexdigest(),
                    "e01p_plan_encouragement": PLAN_ENCOURAGEMENT,
                    "e01p_prompt_sha256": plan_prompt_identity(),
                    "natural_prompts": "original benchmark question inputs (build_public_task, sealed labels)"},
        "methods": cfg["methods"], "ablations": cfg["ablations"],
        "estimates_profile": {"meta": main_full.estimates_meta, "source": src, "estimates_s": est,
                              "natural_b7": "consumed by the Phase-4 plan executor (fingerprint in B7 records)"},
        "budget_rule": {"levels": cfg["budgets"]["levels"],
                        "formula": "mandatory worst-case charge + fraction * (total charge - mandatory) + offset",
                        "identity": "rollout fingerprint uses the effective cap; coinciding levels are one "
                                    "configuration (reused), reported in budget_distinctness",
                        "units": "local tool credits (one per physical tool call); not monetary expenditure"},
        "deadline_rule": {"levels": cfg["deadlines"]["levels"],
                          "formula": "(T_opt + fraction * (T_wait - T_opt)) * multiplier + slack"},
        "calibration": {"path": calibration, "fingerprint": (cal or {}).get("fingerprint"),
                        "deadline_summary": (cal or {}).get("deadline_summary"),
                        "budget_summary": (cal or {}).get("budget_summary")} if cal else None,
        "resources": cfg["resources"],
        "deployment": {"name": main_full.deployment, "replicas": main_full.replicas,
                       "definition": services.get("deployments", {}).get(main_full.deployment),
                       "replica_services": {r: {n: {"gpus": services["services"][n].get("gpus"),
                                                    "port": services["services"][n].get("port")}
                                                for n in services["replicas"][r]["services"]}
                                            for r in main_full.replicas}},
        "seeds": {"sampling": cfg["sampling"]["seed"], "replay": cfg["replay"]["seeds"],
                  "E13": main_full.samples("E13").get("seeds")},
        "timeout_policy": {"per_call_timeout_seconds": cfg["live"]["per_call_timeout_seconds"],
                           "orchestrator_task_timeout_seconds": 600,
                           "failure_dispositions": ["CUDA_OOM", "TIMEOUT", "MODEL_UNAVAILABLE", "ROUTER_FAILURE",
                                                    "SERVICE_UNAVAILABLE", "INVALID_PLAN", "TOOL_PROCESS_FAILURE",
                                                    "UNCLASSIFIED_EXCEPTION"],
                           "retry": "blocked/NOT_EXECUTED rollouts are retried on --resume; completed ones never"},
        "statistical_protocol": cfg["statistics"],
        "planned_comparisons": {"treatments": {"default": "B7", "E03": "A0"},
                                "controls": __import__("openvlharness.parsec_vl.agentic.reporting",
                                                       fromlist=["CONTROLS"]).CONTROLS,
                                "pairing": "same question/plan, same seed, same replica (matched blocks)"},
        "experiments": {"main_paper": cfg["experiments"] if "experiments" in cfg else None,
                        "supplementary": ctxs[("full", "supplementary")].config.get("experiments")},
        "supersedes": None, "correction": None,
        "refinement_protocol": refinement_protocol(cfg),
        "agent_plan_manifest": None,
    }
    return doc


def verify(path: Path) -> dict:
    frozen = read_json(path) or {}
    meta = (frozen.get("estimates_profile") or {}).get("meta") or {}
    prof = meta.get("profile")
    now = build(str(REPO / prof) if prof else None, None, (frozen.get("deployment") or {}).get("name"))
    diffs = {k: {"frozen": frozen.get(k), "current": now.get(k)} for k in CHECKED
             if json.dumps(frozen.get(k), sort_keys=True, default=str) != json.dumps(now.get(k), sort_keys=True, default=str)}
    pinned = frozen.get("agent_plan_manifest")
    if pinned:                       # stage 2: the frozen plan files must be byte-identical
        try:
            cur = agent_plan_manifest(pinned["path"])
        except SystemExit as exc:
            cur = {"error": str(exc)}
        if cur.get("plan_files_sha256") != pinned.get("plan_files_sha256"):
            diffs["agent_plan_manifest"] = {"frozen": pinned.get("plan_manifest_fingerprint"),
                                            "current": cur.get("plan_manifest_fingerprint") or cur.get("error")}
    return {"freeze": str(path), "matches": not diffs, "differences": sorted(diffs),
            "detail": {k: v for k, v in diffs.items() if k != "source_fingerprint"}}


def render(doc: dict) -> str:
    est = doc["estimates_profile"]["meta"] or {}
    L = [f"# Experiment freeze `{doc['freeze_id']}`", "", f"Generated {doc['generated']} on branch "
         f"`{doc['git'].get('branch')}` at `{str(doc['git'].get('commit'))[:12]}` (uncommitted changes are part of "
         f"the source fingerprint).", "",
         f"- Source fingerprint: `{doc['source_fingerprint'][:16]}`",
         f"- Configuration fingerprints: {', '.join(f'{k} `{v[:12]}`' for k, v in doc['config_fingerprints'].items())}",
         f"- E0 profile: {est.get('profile')} (fingerprint `{str(est.get('fingerprint'))[:12]}`, source {est.get('source')})",
         f"- Calibration: {(doc.get('calibration') or {}).get('path')}",
         f"- Deployment: {doc['deployment']['name']} replicas {doc['deployment']['replicas']}",
         f"- Small E01 manifest `{doc['sample_manifests']['small_E01']['manifest_fingerprint'][:12]}` "
         f"({len(doc['sample_manifests']['small_E01']['examples'])} questions); full E01 manifest "
         f"`{doc['sample_manifests']['full_E01']['manifest_fingerprint'][:12]}` "
         f"({len(doc['sample_manifests']['full_E01']['examples'])} questions)",
         f"- Development population `{doc['development_population']['manifest_fingerprint'][:12]}` (disjoint offset "
         f"{doc['development_population']['offset_units']} units)",
         f"- Methods: {doc['methods']}", f"- Ablations: {doc['ablations']}",
         f"- Seeds: {doc['seeds']}", f"- Statistics: {doc['statistical_protocol']}",
         f"- Supersedes: {doc.get('supersedes')}; correction: {doc.get('correction')}",
         f"- Refinement: planner prompt `{doc['refinement_protocol']['planner_prompt_sha256'][:12]}`, answer prompt "
         f"`{doc['refinement_protocol']['answer_prompt_sha256'][:12]}`, generator "
         f"{doc['refinement_protocol']['generator']['version']}, operating point "
         f"{doc['refinement_protocol']['operating_point']}",
         f"- Agent-plan manifest: {(doc.get('agent_plan_manifest') or {}).get('plan_manifest_fingerprint')}", "",
         "Small-run outcomes must not be used to tune any frozen value; a correction creates a new freeze id.", ""]
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--freeze-id")
    ap.add_argument("--estimates-profile")
    ap.add_argument("--calibration")
    ap.add_argument("--deployment")
    ap.add_argument("--supersedes")
    ap.add_argument("--correction")
    ap.add_argument("--output-dir", help=f"default {OUT.relative_to(REPO)}/<freeze-id>")
    ap.add_argument("--verify", help="EXPERIMENT_FREEZE.json to compare with the current state")
    ap.add_argument("--agent-plans", help="stage 2: frozen E1P-F plan manifest directory (FROZEN.json) to pin "
                                          "before scheduling methods are compared")
    ap.add_argument("--stage1", help="stage 2: the protocol (stage-1) EXPERIMENT_FREEZE.json this freeze extends; "
                                     "it must still verify")
    args = ap.parse_args(argv)
    from .reference import ensure_ortools

    ensure_ortools()
    if args.verify:
        res = verify(Path(args.verify))
        print(json.dumps(res, indent=2, default=str))
        return 0 if res["matches"] else 1
    if not args.freeze_id:
        ap.error("--freeze-id is required (or --verify)")
    if args.supersedes and not args.correction:
        ap.error("--supersedes requires --correction")
    out = Path(args.output_dir) if args.output_dir else OUT / args.freeze_id
    if (out / "EXPERIMENT_FREEZE.json").exists():
        raise SystemExit(f"{out}/EXPERIMENT_FREEZE.json exists; a freeze is never overwritten (new --freeze-id)")
    stage1 = None
    if args.stage1:
        if not args.agent_plans:
            ap.error("--stage1 is used with --agent-plans (stage-2 freeze)")
        res = verify(Path(args.stage1))
        if not res["matches"]:
            raise SystemExit(f"stage-1 freeze {args.stage1} no longer matches: {res['differences']}")
        stage1 = {"path": str(args.stage1), "freeze_fingerprint": (read_json(Path(args.stage1)) or {}).get("freeze_fingerprint")}
    doc = build(args.estimates_profile, args.calibration, args.deployment)
    doc["stage1_freeze"] = stage1
    doc.update(freeze_id=args.freeze_id, supersedes=args.supersedes, correction=args.correction,
               agent_plan_manifest=agent_plan_manifest(args.agent_plans))
    doc["freeze_fingerprint"] = fingerprint({k: v for k, v in doc.items() if k not in ("generated", "git")})
    out.mkdir(parents=True, exist_ok=True)
    atomic_write_json(out / "EXPERIMENT_FREEZE.json", doc)
    atomic_write_text(out / "EXPERIMENT_FREEZE.md", render(doc))
    print(f"wrote {out / 'EXPERIMENT_FREEZE.json'} (fingerprint {doc['freeze_fingerprint'][:12]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
