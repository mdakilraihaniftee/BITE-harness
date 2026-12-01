"""Reproducible exact-reference, development and frozen evaluation runner."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from .independent import exhaustive
from .instances import decode, diagnostic, encode, generated
from .policies import PROFILES, fixed_candidates, gates, list_policy, production_choice
from .reference import Reference

ROOT = Path(__file__).resolve().parents[3]
SIZES = {"smoke": (137, 1), "pilot": (1701, 4), "full": (11127, 8)}
REFINEMENTS = ("contingent_fixed", "contingent_selective", "contingent_static_prior")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(json_bytes(value))
    temporary.replace(path)


def source_identity():
    paths = list(Path(__file__).parent.glob("*.py"))
    paths.extend(ROOT / "openvlharness" / "parsec_vl" / p for p in (
        "controller.py", "montecarlo.py", "scheduler.py", "resources.py", "plans.py", "fixture.py",
    ))
    paths.append(ROOT / "openvlharness" / "multi_agent" / "budget.py")
    paths.append(ROOT / "scripts" / "parsec.py")
    return {str(path.relative_to(ROOT)): digest(path.read_bytes()) for path in sorted(paths)}


def metrics_row(result, instance):
    metric = result.metrics
    row = {"status": result.status, "states": result.states, "cache_hits": result.cache_hits,
           "offline_seconds": result.wall_seconds, "initial": result.initial}
    if metric:
        score = metric.objective(instance)
        row.update({key: float(getattr(metric, key)) for key in metric.__dataclass_fields__})
        row["objective_ms"] = float(score) if score is not None else None
        row["objective_fraction"] = str(score) if score is not None else None
    return row


def run_policy(ref, policy):
    root_ms = work_ms = 0

    def measured(state):
        nonlocal root_ms, work_ms
        began = perf_counter()
        result = policy(state)
        elapsed = (perf_counter() - began) * 1000
        work_ms += elapsed
        if state.time == 0:
            root_ms += elapsed
        return result

    result = metrics_row(ref.solve(policy=measured), ref.instance)
    result["root_blocking_ms"] = root_ms
    result["evaluation_decision_work_ms"] = work_ms
    if result.get("objective_ms") is not None:
        result["root_inclusive_ms"] = result["objective_ms"] + root_ms
    return result


def compare(instance, *, max_states, timeout, main_refinement=None):
    ref = Reference(instance)
    solution = ref.solve(max_states=max_states, timeout=timeout, retain_policy=True)
    exact = metrics_row(solution, instance)
    row = {"name": instance.name, "family": instance.family, "size": len(instance.operations),
           "budget": instance.budget, "actor_budgets": instance.actor_budgets,
           "workers": instance.workers, "capacities": instance.capacities, "policies": {"exact": exact}}
    if not solution.metrics:
        return row
    row["budget_slack"] = instance.budget - max(ref.vector(indices)[0] for indices in ref.required)
    reachable = [ref.initial()]
    exported, seen = [], set()
    while reachable:
        state = reachable.pop()
        if state in seen or state not in solution.policy:
            continue
        seen.add(state)
        dispatch = solution.policy[state]
        exported.append({"time_ms": state.time, "started": state.start, "observed": state.observed,
                         "compatible_scenarios": state.support, "dispatch": dispatch})
        reachable.extend(successor for _, successor in ref.advance(state, dispatch))
    row["exact_reachable_policy"] = exported
    optimum = exact["objective_ms"]
    lower = ref.clairvoyant(max_states=max_states, timeout=timeout)
    if lower:
        row["policies"]["clairvoyant"] = {**{key: float(getattr(lower, key)) for key in lower.__dataclass_fields__},
                                         "objective_ms": float(lower.objective(instance))}
    groups = gates(ref)
    all_spec = tuple(i for group in groups for i in group)
    first = groups[0] if groups else ()
    variants = {
        "sequential": list_policy(ref, sequential=True),
        "fifo": list_policy(ref),
        "critical_path": list_policy(ref, critical=True),
        "fixed_width_1": list_policy(ref, speculate=first),
        "hard_cap": list_policy(ref, speculate=all_spec, selective=True),
        "ready_protection": list_policy(ref, speculate=all_spec, selective=True, book="ready"),
        "summed_reservation": list_policy(ref, speculate=all_spec, selective=True, book="summed"),
        "lead_only_projection": list_policy(ref, speculate=all_spec, selective=True, book="probe"),
        "contingent_fixed": list_policy(ref, speculate=all_spec, book="scenario"),
        "contingent_selective": list_policy(ref, speculate=all_spec, selective=True, book="scenario"),
        "contingent_static_prior": list_policy(ref, speculate=all_spec, selective=True, book="scenario", prior="static"),
        "contingent_reversed_prior": list_policy(ref, speculate=all_spec, selective=True, book="scenario", prior="reverse"),
        "contingent_no_new_branch_after_root": list_policy(ref, speculate=all_spec, selective=True, book="scenario", recheck=False),
    }
    policies = row["policies"]
    policies.update({name: run_policy(ref, policy) for name, policy in variants.items()})
    fixed = {name: run_policy(ref, policy) for name, policy in fixed_candidates(ref)}
    best_fixed = min((name for name in fixed if fixed[name].get("objective_ms") is not None),
                     key=lambda name: fixed[name]["objective_ms"])
    row["fixed_candidates"] = fixed
    policies["best_fixed"] = {**fixed[best_fixed], "chosen": best_fixed, "root_blocking_ms": None}
    if lower:
        assert policies["clairvoyant"]["objective_ms"] <= optimum <= policies["best_fixed"]["objective_ms"]
    if instance.family in {"fallback", "misestimated", "unfavorable"} and len(groups) == 1:
        mapped_candidates = {"no_speculation": policies["fifo"], "one_fallback": policies["fixed_width_1"]}
        candidate = min(mapped_candidates, key=lambda n: (mapped_candidates[n]["objective_ms"], n != "no_speculation"))
        candidate_value = mapped_candidates[candidate]["objective_ms"]
        row["production_matched"] = {"best_candidate": candidate, "best_value_ms": candidate_value,
                                     "class_gap_ms": candidate_value - optimum}
        for name, profile, prior, budget, backend in (
            *((f"e5_{p}", p, "known", 2000, "profile") for p in PROFILES),
            ("e5_heuristic", "further", "known", 2000, "heuristic"),
            ("e5_reverse_prior", "further", "reverse", 2000, "profile"),
            ("e5_short_lead_prior", "further", "short_lead", 2000, "profile"),
            ("e5_mc_64", "further", "known", 64, "sequential"),
            ("e5_mc_512", "further", "known", 512, "sequential"),
        ):
            chosen, selection = production_choice(ref, profile, prior, rollouts=budget, backend=backend)
            selected = mapped_candidates["one_fallback" if chosen else "no_speculation"]
            blocking = selection["blocking_ms"]
            operational = selected["objective_ms"]
            policies[name] = {**selected, "root_blocking_ms": blocking,
                              "root_inclusive_ms": operational + blocking, "selector": selection,
                              "class_gap_ms": candidate_value - optimum,
                              "selection_regret_ms": operational - candidate_value,
                              "net_deliberation_ms": blocking}
        swapped = replace(instance, scenarios=tuple(
            replace(w, weight=instance.scenarios[1 - i].weight) for i, w in enumerate(instance.scenarios)
        ))
        alternate_ref = Reference(swapped)
        prior_best = min((False, True), key=lambda spec: alternate_ref.solve(
            policy=list_policy(alternate_ref, speculate=first if spec else ())
        ).metrics.objective(swapped))
        wrong_model_value = mapped_candidates["one_fallback" if prior_best else "no_speculation"]["objective_ms"]
        policies["e5_reverse_prior"]["model_regret_ms"] = wrong_model_value - candidate_value
        policies["e5_reverse_prior"]["selection_delta_at_wrong_model_ms"] = (
            policies["e5_reverse_prior"]["objective_ms"] - wrong_model_value
        )
        row["deliberation_sensitivity"] = [
            {"additional_blocking_ms": delay, "e5_vs_heuristic_ms":
             policies["e5_further"]["root_inclusive_ms"] + delay - policies["e5_heuristic"]["root_inclusive_ms"]}
            for delay in (0, 10, 50, 250)
        ]
    for name, policy in policies.items():
        value = policy.get("objective_ms")
        if value is not None and name != "clairvoyant":
            assert value >= optimum - 1e-8, (instance.name, name, value, optimum)
            policy["gap_fraction"] = (value - optimum) / optimum if optimum > 0 else None
            if policy.get("root_blocking_ms") is not None:
                policy["gap_with_root_fraction"] = (value + policy["root_blocking_ms"] - optimum) / optimum if optimum > 0 else None
    if main_refinement:
        row["selected_refinement"] = main_refinement
        new = policies[main_refinement].get("objective_ms")
        row["closure"] = {}
        for baseline in ("lead_only_projection", "e5_further", "best_fixed", "critical_path"):
            old = policies.get(baseline, {}).get("objective_ms")
            if old is not None and new is not None and old - optimum >= 1:
                row["closure"][baseline] = (old - new) / (old - optimum)
    return row


def validation():
    rows = []
    cases = [diagnostic(4), *generated(1901, 2, "validation")]
    for case in cases:
        tiny = replace(case, scenarios=tuple(replace(w, durations=tuple(max(1, d // 300) for d in w.durations))
                                             for w in case.scenarios), cost_weight=1)
        exact = Reference(tiny).solve()
        baseline = exhaustive(tiny)
        if exact.status != "EXACT" or exact.metrics.objective(tiny) != baseline:
            raise AssertionError(f"Independent exhaustive solver disagrees on {tiny.name}")
        rows.append({"name": tiny.name, "size": len(tiny.operations), "states": exact.states,
                     "wall_seconds": exact.wall_seconds, "exhaustive_objective": str(baseline),
                     "objective_fraction": str(exact.metrics.objective(tiny))})
    return rows


def select_refinement(rows):
    eligible = [row for row in rows if row["policies"]["exact"]["status"] == "EXACT"]
    assessment = {}
    for name in REFINEMENTS:
        values = [r["policies"][name] for r in eligible]
        assessment[name] = {"robust": sum(v["completion"] == 1 for v in values),
                            "objective_sum": sum(v["objective_ms"] for v in values) if
                            all(v["objective_ms"] is not None for v in values) else None}
    qualified = [p for p in REFINEMENTS if assessment[p]["robust"] == len(eligible)]
    if not eligible or not qualified:
        raise ValueError("Development suite did not establish a robust candidate")
    selected = min(qualified, key=lambda p: (assessment[p]["objective_sum"], REFINEMENTS.index(p)))
    return {"selected": selected, "assessment": assessment, "instances": len(eligible),
            "criterion": "Robust completion on every eligible development instance, then minimum sum of matched objectives",
            "alternatives": [name for name in REFINEMENTS if name != selected]}


def checkpoint(path, identity, item, evaluate):
    if path.exists():
        saved = json.loads(path.read_bytes())
        if saved["identity"] != identity or saved["instance"] != item.name or digest(json_bytes(saved["result"])) != saved["sha256"]:
            raise ValueError(f"Checkpoint identity mismatch: {path.name}")
        return saved["result"]
    began = datetime.now(UTC).isoformat()
    try:
        result = evaluate(item)
    except Exception as error:
        failure = path.with_name(f"{path.stem}.failure-{uuid4().hex[:8]}.json")
        save(failure, {"instance": item.name, "identity": identity, "start": began,
                       "end": datetime.now(UTC).isoformat(), "exit_status": 1, "failure": repr(error)})
        raise
    save(path, {"identity": identity, "instance": item.name, "start": began,
                "end": datetime.now(UTC).isoformat(), "exit_status": 0, "result": result,
                "sha256": digest(json_bytes(result))})
    return result


def run(args):
    seed, repeats = SIZES[args.tier]
    seed = args.seed if args.seed is not None else seed
    out = args.out or Path("outputs/parsec_vl/icaps2027") / f"{args.tier}-{datetime.now(UTC):%Y%m%dT%H%M%S}-{uuid4().hex[:6]}"
    out.mkdir(parents=True, exist_ok=args.resume)
    supplied = json.loads(args.manifest.read_bytes()) if args.manifest else None
    if args.tier == "full" and not args.selection:
        raise ValueError("Supply the frozen development decision via --selection")
    selection = json.loads(args.selection.read_bytes()) if args.selection else None
    if selection and selection.get("source_identity") != source_identity():
        raise ValueError("The selected policy must match the audited implementation")
    manifest = supplied or encode([diagnostic()] if args.tier == "smoke" else generated(seed, repeats, args.tier))
    instances = decode(manifest)
    config = {"tier": args.tier, "seed": seed, "max_states": args.max_states, "timeout": args.timeout,
              "primary_baseline": "lead_only_projection", "eligibility": "robust completion",
              "statistic": "paired instance bootstrap with fixed seed; diagnostic ratios conditional on eligible pairs",
              "primary_comparison": "lead_only_projection vs selected on the finite conditional graph",
              "selection": selection}
    sources = source_identity()
    env = {"python": sys.version, "platform": platform.platform(), "cpus": os.cpu_count()}
    identity = {"source": digest(json_bytes(sources)), "config": digest(json_bytes(config)),
                "manifest": digest(json_bytes(manifest)), "environment": digest(json_bytes(env))}
    header = out / "identity.json"
    if header.exists():
        if not args.resume or json.loads(header.read_bytes()) != identity:
            raise ValueError("Output identity mismatch, use a fresh output directory")
    else:
        for path, artefact in (("identity.json", identity), ("manifest.json", manifest),
                               ("effective_config.json", config), ("source.json", sources),
                               ("environment.json", env), ("validation.json", validation())):
            save(out / path, artefact)
        save(out / "invocation.json", {"command": sys.argv, "recorded_at": datetime.now(UTC).isoformat()})
    chosen = selection["selected"] if selection else None
    rows = [checkpoint(out / "raw" / f"{index:03d}.json", identity, item,
                       lambda item: compare(item, max_states=args.max_states, timeout=args.timeout, main_refinement=chosen))
            for index, item in enumerate(instances)]
    save(out / "results.json", {"identity": identity, "results": rows})
    if args.tier == "pilot":
        save(out / "selection.json", {**select_refinement(rows), "source_identity": sources,
                                     "development_results": digest((out / "results.json").read_bytes())})
    print(f"{out}: {len(rows)} instances, {sum(r['policies']['exact']['status'] == 'EXACT' for r in rows)} exact")
    if args.tier == "smoke":
        for name in ("fifo", "fixed_width_1", "lead_only_projection", "contingent_selective", "exact", "clairvoyant"):
            r = rows[0]["policies"][name]
            print(f"{name:24} objective={r.get('objective_ms')} ms  completion={r.get('completion')}  dispatch={r.get('initial')}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("run", help="Run smoke, development pilot or held-out full tier")
    p.add_argument("--tier", choices=SIZES, default="smoke")
    p.add_argument("--seed", type=int)
    p.add_argument("--out", type=Path)
    p.add_argument("--manifest", type=Path)
    p.add_argument("--selection", type=Path)
    p.add_argument("--max-states", type=int, default=100_000)
    p.add_argument("--timeout", type=float, default=10)
    p.add_argument("--resume", action="store_true")
    p = commands.add_parser("freeze", help="Write the predefined held-out manifest without evaluating it")
    p.add_argument("--out", type=Path, required=True)
    p = commands.add_parser("figures", help="Regenerate figures and tables from verified raw results")
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p = commands.add_parser("fixtures", help="Run bounded, CPU-only PARSEC execution fixtures")
    p.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "run":
        return run(args)
    if args.command == "freeze":
        seed, repeats = SIZES["full"]
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("xb") as stream:
            stream.write(json_bytes(encode(generated(seed, repeats, "full"))))
        return 0
    if args.command == "figures":
        from .reporting import build
        return build(args.run, args.out)
    from .reporting import fixtures
    return fixtures(args.out)
