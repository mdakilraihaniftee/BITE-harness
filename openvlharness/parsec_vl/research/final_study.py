"""Reproducible tiers for the matched conditional scheduling study."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from dataclasses import asdict, replace
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path
from statistics import mean, median
from time import perf_counter
from types import SimpleNamespace

from ..conditional_rollout import BatchSpace, Planning, select
from ..montecarlo import PlanEvaluator
from .continuation import source_files, verify as verify_prior
from .continuation_cases import adaptive, fixed_orders, protected_priority
from .continuation_fixture import POOLS, extended, fixture_specs
from .experiments import checkpoint, digest, json_bytes, metrics_row, run_policy, save
from .final_cases import SEEDS, advertised_model, suite, time_signal, width_case
from .independent import exhaustive
from .instances import decode, diagnostic, encode
from .matched_reference import MatchedReference, invariant_times
from .policies import list_policy
from .reference import Instance, Operation, Scenario

TIERS = ("smoke", "analytical", "pilot", "heldout", "stress", "robustness", "fixtures", "planning")
EXACT = {"max_states": 35_000, "timeout": 1.8}
PILOT = Planning(seconds=0.12)


def benchmark(tier):
    if tier == "fixtures":
        return {"fixtures": [spec for spec in fixture_specs() if spec["category"] == "B"], "repeats": 3}
    if tier == "smoke":
        return {"instances": encode([diagnostic(20), next(suite("analytical"))]),
                "fixtures": [spec for spec in fixture_specs() if spec["name"] == "v2-fixture-tight-2"], "repeats": 1,
                "unsupported_world_control": True}
    if tier == "planning":
        cases = (width_case(width, tight, worlds, actors) for width in (8, 16, 24, 30)
                 for tight in (True, False) for worlds, actors in ((2, 1), (4, 3)))
    elif tier == "analytical":
        cases = (*suite(tier), time_signal())
    else:
        cases = suite(tier)
    return {"instances": encode(cases)}


def _sources():
    root = Path(__file__).resolve().parents[3]
    paths = [*root.glob("scripts/*icaps_final*"), root / "tests/parsec_vl/test_conditional_rollout.py"]
    return {**source_files(), **{p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in sorted(paths)
                               if p.is_file()}}


def frozen(tier, out, selection, *, create):
    if selection is None and (out / "settings.json").exists():
        selection = json.loads((out / "settings.json").read_bytes())["selection"]
    if selection is None:
        if tier == "heldout":
            raise ValueError("The untouched held-out tier requires a completed pilot selection")
        selection = {"planning": asdict(PILOT), "criterion": "predeclared pilot settings"}
    declaration = benchmark(tier)
    settings = {"tier": tier, "seed": SEEDS.get(tier, 0), "objective": {"unit": "ms", "charge_weight": 250,
                "endpoint": "required evidence", "units": "global charged units", "planning": "separate"},
                "fixture_objective": {"unit": "ms", "charge_weight": 15, "duration_model": "nominal"},
                "exact_limits": EXACT, "selection": selection, "bootstrap": {"resamples": 4000, "seed": 11537},
                "production_decision_limit_ms": 25, "stress_decision_limit_ms": 12,
                "stopping_rule": "evaluate every case once and preserve limits and failures"}
    contents = {"schema": 1, "source_files": _sources(), "manifest": digest(json_bytes(declaration)),
                "settings": digest(json_bytes(settings))}
    key = digest(json_bytes(contents))
    if (out / "identity.json").exists():
        if json.loads((out / "identity.json").read_bytes()) != {"identity": key, **contents}:
            raise ValueError("Incompatible source, selection or experiment manifest")
        if digest((out / "manifest.json").read_bytes()) != contents["manifest"] or (
                digest((out / "settings.json").read_bytes()) != contents["settings"]):
            raise ValueError("Frozen artifacts were modified")
    elif create:
        save(out / "manifest.json", declaration)
        save(out / "settings.json", settings)
        save(out / "identity.json", {"identity": key, **contents})
    else:
        raise ValueError("Freeze the held-out evaluation before starting it")
    return key, declaration, Planning(**selection["planning"])


def ref_row(ref, result):
    return {**metrics_row(result, ref.instance), "actions": result.actions}


def online_row(ref, config, *, model=None, retain=False):
    rows = {}
    actual = model or ref

    def dispatch(state):
        surrogate = state
        if model is not None:
            days = model.instance.scenarios[0].durations
            starts = tuple(max(start, state.time - days[i] + 1) if i in state.running else start
                           for i, start in enumerate(state.start))
            surrogate = replace(state, start=starts)
        started = perf_counter()
        decision = select(actual, surrogate, config)
        rows[state] = {"milliseconds": 1000 * (perf_counter() - started), **asdict(decision)}
        return decision.batch

    result = ref.solve(policy=dispatch, max_states=20_000, timeout=25)
    summary = ref_row(ref, result)
    decisions = list(rows.values())
    summary.update(root_ms=rows.get(ref.initial(), {}).get("milliseconds", 0),
                   decision_ms=sum(r["milliseconds"] for r in decisions),
                   generation_ms=1000 * sum(r["generation_seconds"] for r in decisions),
                   evaluation_ms=1000 * sum(r["evaluation_seconds"] for r in decisions),
                   examined=sum(r["generation"]["examined"] for r in decisions),
                   budget_rejected=sum(r["generation"]["budget_rejected"] for r in decisions),
                   candidates=sum(r["candidates"] for r in decisions),
                   evaluations=sum(r["evaluated"] for r in decisions),
                   worlds_evaluated=sum(r["worlds_evaluated"] for r in decisions),
                   eliminated=sum(r["eliminated"] for r in decisions),
                   deadlines=sum(r["status"] == "deadline" for r in decisions),
                   decisions=len(decisions), root_choice=rows.get(ref.initial(), {}).get("batch"))
    if summary.get("objective_ms") is not None:
        expenses = []
        for w, scenario in enumerate(ref.instance.scenarios):
            state, wall_ms = ref.initial(), 0
            while state in rows:
                row = rows[state]
                wall_ms += row["milliseconds"]
                if not row["batch"] and not state.running:
                    break
                state = next(next_state for _, next_state in ref.advance(state, row["batch"])
                             if w in next_state.support)
            expenses.append(scenario.weight * wall_ms)
        summary["root_inclusive_ms"] = summary["objective_ms"] + summary["root_ms"]
        summary["serial_deliberation_ms"] = summary["objective_ms"] + sum(expenses) / ref.weight(ref.initial().support)
    if retain:
        summary["trace"] = [{**row, "public": asdict(state)} for state, row in rows.items()]
    return summary


def exact_rows(instance):
    invariant = all(w.durations == instance.scenarios[0].durations for w in instance.scenarios)
    private = MatchedReference(instance, invariant=invariant, supported_guards=True)
    adopted = MatchedReference(instance, invariant=invariant, supported_guards=True, adopted=True)
    root = MatchedReference(instance, invariant=invariant, supported_guards=True, adopted=True, root_only=True)
    rows = {key: ref_row(ref, ref.solve(**EXACT))
            for key, ref in (("private", private), ("adopted", adopted), ("root_only", root))}
    clair = MatchedReference(instance, invariant=invariant).clairvoyant(**EXACT)
    rows["clairvoyant"] = ({"status": "EXACT_RELAXATION", "objective_ms": float(clair.objective(instance)),
                           "objective_fraction": str(clair.objective(instance))}
                           if clair else {"status": "UNAVAILABLE"})
    return rows


def order_list(ref):
    optional = tuple(i for i, op in enumerate(ref.ops) if op.speculative)
    if len(optional) <= 3:
        return tuple(fixed_orders(ref)), True
    by_cost = tuple(sorted(optional, key=lambda i: (ref.ops[i].cost, i)))
    return tuple(dict.fromkeys(((), optional, optional[::-1], by_cost, by_cost[:1], optional[:1]))), False


def _analysis(instance):
    exact = exact_rows(instance)
    for name, adopted in (("private", False), ("adopted", True)):
        stats = {}
        start = perf_counter()
        value = exhaustive(instance, adopted=adopted, supported_guards=True, stats=stats)
        exact[name]["independent"] = str(value)
        exact[name]["independent_stats"] = {**stats, "wall_seconds": perf_counter() - start}
        if exact[name].get("objective_fraction") != str(value):
            raise AssertionError(f"Independent enumeration disagrees on {instance.name}")
    if instance.name == "timing-informative":
        exact["invariant_workload"] = exact_rows(invariant_times(instance))
    return {"name": instance.name, "stratum": "analytical", "rows": exact}


def _design(instance):
    ref = MatchedReference(instance, invariant=True, supported_guards=True, adopted=True)
    maximum = tuple(map(max, zip(*(ref.vector(row) for row in ref.required))))
    guards = set(j for op in ref.ops for j, _ in op.when)
    overlap = [len(set(a) & set(b)) / len(set(a) | set(b)) if set(a) | set(b) else 1
               for i, a in enumerate(ref.required) for b in ref.required[i + 1:]]
    nominal = instance.scenarios[0].durations
    speculative_durations = [nominal[i] for i, op in enumerate(ref.ops) if op.speculative]
    return {"worlds": len(instance.scenarios), "operations": len(instance.operations), "actors": len(instance.actor_budgets),
            "root_ready": len(ref.ready(ref.initial())), "budgets": ref.budgets, "max_obligations": maximum,
            "global_tightness": maximum[0] / ref.budgets[0], "capacities": instance.capacities,
            "workers": instance.workers, "guards": len(guards), "mean_required_jaccard": mean(overlap) if overlap else None,
            "early_to_optional_duration": min(nominal[i] for i in guards) /
            median(speculative_durations) if guards and speculative_durations else None}


def evaluate(instance, tier, config):
    if tier == "analytical":
        return _analysis(instance)
    ref = MatchedReference(instance, invariant=True, adopted=True, supported_guards=True)
    if tier == "stress":
        config = replace(config, seconds=0.012)
    small = tier in {"smoke", "pilot", "heldout"}
    rows = {}
    base = replace(config, evaluate=False)
    rows["protected_base"] = online_row(ref, base)
    rows["rollout"] = online_row(ref, config)
    rows["early_start"] = online_row(ref, replace(base, base="wait"))
    optional = tuple(i for i, op in enumerate(ref.ops) if op.speculative)
    rows["legacy_cap"] = run_policy(ref, list_policy(ref, speculate=optional, critical=True))
    rows["ready_only"] = run_policy(ref, list_policy(ref, speculate=optional, book="ready", critical=True))
    rows["summed_obligations"] = run_policy(ref, list_policy(ref, speculate=optional, book="summed", critical=True))
    rows["fixed_priority"] = run_policy(ref, protected_priority(ref, optional))
    if small:
        rows.update(exact_rows(instance))
        rows["serial"] = run_policy(ref, list_policy(ref, sequential=True))
        rows["root_only_base"] = online_row(MatchedReference(instance, adopted=True, invariant=True,
                                               supported_guards=True, root_only=True), base)
        rows["historical_deferral"] = run_policy(ref, adaptive(ref))
        rows["scenario_selective"] = run_policy(ref, list_policy(ref, speculate=optional, book="scenario",
                                                                  selective=True, critical=True))
        rows["conventional_rollout"] = online_row(ref, replace(config, generator="conventional", bounds=False))
        rows["unbounded_objective_rollout"] = online_row(ref, replace(config, bounds=False))
        rows["bounded_objective_rollout"] = online_row(ref, replace(config, bounds=True))
        rows["sampled_rollout"] = online_row(ref, replace(config, samples=32, bounds=False))
        rows["selective_effort"] = online_row(ref, replace(config, seconds=0.01))
        orders, complete = order_list(ref)
        rows["best_fixed"] = min((run_policy(ref, protected_priority(ref, order)) for order in orders),
                                 key=lambda row: row["objective_ms"] if row["objective_ms"] is not None else float("inf"))
        rows["best_fixed"].update(orders=len(orders), exhaustive=complete)
        if tier == "pilot":
            for method in ("wait", "posterior", "lookahead"):
                rows[f"base_{method}"] = online_row(ref, replace(base, base=method))
        if tier == "smoke":
            rows["runtime_policy_trace"] = online_row(ref, config, retain=True)
    if tier == "robustness":
        for name in ("flat_prior", "reverse_prior", "short", "long"):
            model = ref.view(advertised_model(instance, name))
            rows[name] = online_row(ref, config, model=model)
        for penalty in (0, 125, 500, 1000):
            new = ref.view(replace(instance, cost_weight=penalty))
            rows[f"penalty_{penalty}"] = online_row(new, config)
            rows[f"base_penalty_{penalty}"] = online_row(new, base)
    return {"name": instance.name, "stratum": instance.family, "factors": _design(instance), "rows": rows}


def choose(rows, provisional):
    options = {}
    for method in ("wait", "posterior", "lookahead"):
        scores = [r["rows"][f"base_{method}"]["objective_ms"] for r in rows]
        options[method] = mean(scores)
    base = min(options, key=options.get)
    compared = [r["rows"] for r in rows if not any(r["rows"][k]["deadlines"] for k in (
        "unbounded_objective_rollout", "bounded_objective_rollout"))]
    original = sum(r["unbounded_objective_rollout"]["worlds_evaluated"] for r in compared)
    bounded = sum(r["bounded_objective_rollout"]["worlds_evaluated"] for r in compared)
    consistent = all(r["unbounded_objective_rollout"]["objective_fraction"] ==
                     r["bounded_objective_rollout"]["objective_fraction"] for r in compared)
    if not consistent:
        raise AssertionError("Objective pruning changed a completed pilot objective")
    use_bounds = bool(original and bounded <= 0.85 * original)
    return {"planning": asdict(replace(provisional, base=base, bounds=use_bounds)),
            "criterion": "lowest robust pilot base objective; keep bounds when they reduce world paths by 15% without changing exact scores",
            "pilot_base_objectives_ms": options, "pilot_completed_bound_pairs": len(compared),
            "world_paths_unbounded": original, "world_paths_bounded": bounded}


def planning_profile(instance):
    ref = MatchedReference(instance, invariant=True, adopted=True, supported_guards=True)
    state = ref.initial()
    results = {}
    actual = {}
    for shield in (True, False):
        for generator in ("conventional", "structured"):
            readings = []
            for _ in range(3):
                space = BatchSpace(ref, state, shield=shield)
                began = perf_counter()
                batches = set(getattr(space, generator)())
                readings.append((perf_counter() - began) * 1000)
            actual[shield, generator] = batches
            results[f"{generator}_{shield}"] = {**asdict(space.stats), "median_ms": median(readings)}
        if actual[shield, "conventional"] != actual[shield, "structured"]:
            raise AssertionError("Structured root generator differs from conventional filtering")
    return {"name": instance.name, **_design(instance), "rows": results}


def monte_carlo(output):
    frozen_cases = tuple(suite("analytical"))[:3]
    rows = []
    for instance in frozen_cases:
        ref = MatchedReference(instance, invariant=True, adopted=True, supported_guards=True)
        for samples in (16, 128, 1024):
            for processes in (0, 2):
                for warm in (False, True) if processes else (False,):
                    for seed in (15, 94):
                        config = Planning(seconds=3, samples=samples, seed=seed)
                        with PlanEvaluator(processes=processes) as pool:
                            startup = pool.start(warm=True) if warm else 0
                            began = perf_counter()
                            result = select(ref, ref.initial(), config, evaluator=pool if processes else None)
                            record = {"wall_ms": (perf_counter() - began) * 1000, "prewarm_ms": startup * 1000,
                                      "result": asdict(result), "samples": samples, "seed": seed, "processes": processes,
                                      "warm": warm, "instance": instance.name}
                        rows.append(record)
    for row in rows:
        common = next(r for r in rows if all(r[k] == row[k] for k in ("samples", "seed", "instance"))
                      and r["processes"] == 0)
        if row["result"]["status"] == common["result"]["status"] == "sampled":
            if row["result"]["batch"] != common["result"]["batch"]:
                raise AssertionError("Common random numbers changed the selected batch")
    save(output, {"rows": rows})


def reference_fixture(row, name):
    contract = row["contract"]
    declared = contract["actions"]
    indices = {item["action"]["action_id"]: i for i, item in enumerate(declared)}
    actors = tuple(dict.fromkeys(item["actor"] for item in declared))
    pools = tuple(dict.fromkeys(POOLS.values()))
    ops = tuple(Operation(
        item["action"]["action_id"], pools.index(POOLS[item["action"]["tool"]]),
        actors.index(item["actor"]), 1, tuple(indices[d] for d in item["action"]["depends_on"]),
        tuple((indices[p], v) for p, v in item["guards"]), item["speculate"], not item["probe"])
        for item in declared)
    durations = tuple(round(a["estimate"] * 1000) for a in declared)
    scenarios = tuple(Scenario(world["weight"], durations,
                               tuple(world["outcomes"].get(op.name, "ok") for op in ops))
                      for world in contract["worlds"])
    limits = row["budget"]
    case = Instance(name, "production-fixture", ops, scenarios, (1, 1, 1), 3,
                    limits["global"]["tool_calls"]["limit"],
                    tuple(limits["actors"][actor]["tool_calls"]["limit"] for actor in actors), 15)
    return MatchedReference(case, invariant=True, adopted=True, supported_guards=True)


def fixture_result(out, spec, repeats, config, unexpected=False):
    result = []
    arms = ("legacy", "protected", "rollout", "lookahead")
    for repeat in range(repeats):
        for arm in arms[repeat % len(arms):] + arms[:repeat % len(arms)]:
            path = out / "images" / spec["name"] / f"{repeat}-{arm}"
            row = extended(path, spec, arm, call_penalty=0.015, planning=replace(config, seconds=0.025))
            # The controlled replay uses the same declaration and penalty.
            if arm in ("protected", "rollout"):
                ref = reference_fixture(row, spec["name"])
                state = ref.initial()
                jobs = []
                world = spec["world"]
                while not ref.complete(state):
                    choice = select(ref, state, replace(config, seconds=0.025, evaluate=arm == "rollout"))
                    if not choice.batch and not state.running:
                        break
                    jobs.append(list(choice.batch))
                    state = next(s for _, s in ref.advance(state, choice.batch) if world in s.support)
                row["model_comparison"] = {"dispatch": jobs, "evidence_ms": state.time,
                                           "charges": ref.vector(ref.dispatched(state))[0],
                                           "completed": ref.complete(state)}
            result.append({"repeat": repeat, "policy": arm, **row})
    if unexpected:
        row = extended(out / "images" / spec["name"] / "unsupported", spec, "rollout",
                       planning=replace(config, seconds=0.025), supported_worlds=(0, 1))
        if row["status"] != "observation_outside_support":
            raise AssertionError("An unexpected probe result must abort the declaration")
        result.append({"repeat": 0, "policy": "unsupported_control", **row})
    return {**spec, "rows": result}


def historical(previous, output):
    historical_results = {r["name"]: r for r in verify_prior(previous)["results"]}
    inputs = decode(json.loads((previous / "manifest.json").read_bytes())["instances"])
    records = []
    for instance in inputs:
        previous_rows = historical_results[instance.name]["rows"]
        private, adopted = MatchedReference(instance), MatchedReference(instance, adopted=True)
        solved_p, solved_a = (ref_row(ref, ref.solve(max_states=100_000, timeout=10)) for ref in (private, adopted))
        if solved_p["objective_fraction"] != previous_rows["exact"]["objective_fraction"]:
            raise AssertionError(f"Timing-aware private reference changed for {instance.name}")
        optional = tuple(i for i, op in enumerate(adopted.ops) if op.speculative)
        fixed = min((run_policy(adopted, protected_priority(adopted, order)) for order in fixed_orders(adopted)),
                    key=lambda row: row["objective_ms"])
        old_deferral = previous_rows["one_observation"]["objective_ms"]
        record = {"name": instance.name, "family": instance.family, "private": solved_p, "adopted": solved_a,
                  "adopted_best_fixed": fixed, "adopted_scenario_selective": run_policy(
                      adopted, list_policy(adopted, book="scenario", speculate=optional, selective=True)),
                  "deferral_ms": old_deferral, "capability_ms": solved_a["objective_ms"] - solved_p["objective_ms"],
                  "policy_ms": old_deferral - solved_a["objective_ms"]}
        if instance.name.endswith("negative-14"):
            record["negative_control"] = {
                f"{order}_{method}": online_row(adopted, replace(PILOT, mandatory=order, evaluate=method == "rollout"))
                for order in ("id", "critical") for method in ("greedy", "rollout")}
        records.append(record)
    report = {"rows": records, "means": {key: mean(row[key] for row in records)
                                        for key in ("capability_ms", "policy_ms", "deferral_ms")}}
    analytical = previous.parent / "analytical"
    if analytical.exists():
        verify_prior(analytical)
        instances = decode(json.loads((analytical / "manifest.json").read_bytes())["instances"])
        report["prior_independent"] = [_analysis(instance) for instance in instances]
    save(output, report)


def run(tier, out, selection=None):
    key, manifest, config = frozen(tier, out, selection, create=tier != "heldout")
    inv = out / "invocation.json"
    if not inv.exists():
        save(inv, {"argv": sys.argv, "started": datetime.now(UTC).isoformat(), "python": sys.version})
    rows = []
    for case in decode(manifest["instances"]) if "instances" in manifest else ():
        evaluator = planning_profile if tier == "planning" else lambda item: evaluate(item, tier, config)
        rows.append(checkpoint(out / "raw" / f"{case.name}.json", key, case, evaluator))
    for spec in manifest.get("fixtures", ()):
        case = SimpleNamespace(name=spec["name"])
        rows.append(checkpoint(out / "raw" / f"{case.name}.json", key, case,
                               lambda _: fixture_result(out, spec, manifest["repeats"], config,
                                                        manifest.get("unsupported_world_control", False))))
    save(out / "results.json", {"identity": key, "tier": tier, "results": rows})
    if tier == "pilot":
        selection = choose(rows, config)
        save(out / "selection.json", {**selection, "pilot_result_hash": digest((out / "results.json").read_bytes()),
                                       "pilot_identity": key})
    save(out / "sha256.json", {p.relative_to(out).as_posix(): digest(p.read_bytes()) for p in sorted(out.rglob("*"))
                               if p.is_file() and p.name != "sha256.json"})
    print(f"{tier}: {len(rows)} workloads in {out}", flush=True)


def verify(out):
    info = json.loads((out / "identity.json").read_bytes())
    identity = info.pop("identity")
    if identity != digest(json_bytes(info)):
        raise ValueError("Identity record hash mismatch")
    for field in ("manifest", "settings"):
        if digest((out / f"{field}.json").read_bytes()) != info[field]:
            raise ValueError(f"Frozen {field} mismatch")
    content = json.loads((out / "results.json").read_bytes())
    declared = json.loads((out / "manifest.json").read_bytes())
    names = [row["name"] for row in declared.get("instances", {}).get("instances", [])]
    names += [row["name"] for row in declared.get("fixtures", [])]
    if content["identity"] != identity or names != [row["name"] for row in content["results"]]:
        raise ValueError("Incomplete or incompatible checkpoint coverage")
    for row in content["results"]:
        raw = json.loads((out / "raw" / f"{row['name']}.json").read_bytes())
        if raw["identity"] != identity or raw["result"] != row or raw["sha256"] != digest(json_bytes(row)):
            raise ValueError(f"Invalid checkpoint {row['name']}")
        metrics = row["rows"]
        if isinstance(metrics, dict):
            _verify_order(metrics, row["name"])
    for name, sha in json.loads((out / "sha256.json").read_bytes()).items():
        if digest((out / name).read_bytes()) != sha:
            raise ValueError(f"Artifact hash mismatch for {name}")
    return content


def _verify_order(rows, name):
    def score(key):
        value = rows.get(key, {}).get("objective_fraction")
        return Fraction(value) if value is not None else None

    for a, b in (("clairvoyant", "private"), ("private", "adopted"), ("adopted", "root_only"),
                 *[("adopted", policy) for policy in ("rollout", "protected_base", "best_fixed", "early_start",
                                                      "scenario_selective", "historical_deferral")]):
        p, q = score(a), score(b)
        if p is not None and q is not None and p > q:
            raise ValueError(f"Reference-order violation {a} > {b} on {name}")
    for a, b in (("rollout", "protected_base"), ("bounded_objective_rollout", "unbounded_objective_rollout")):
        left = rows.get(a, {})
        right = rows.get(b, {})
        p, q = score(a), score(b)
        if p is None or q is None or left["deadlines"] or right["deadlines"]:
            continue
        if (a == "rollout" and p > q) or (a != "rollout" and p != q):
            raise ValueError(f"Rollout property failed for {a}, {b} on {name}")


def read_selection(path):
    if path is None:
        return None
    record = json.loads(path.read_bytes())
    pilot = verify(path.parent)
    if (pilot["tier"] != "pilot" or pilot["identity"] != record["pilot_identity"]
            or digest((path.parent / "results.json").read_bytes()) != record["pilot_result_hash"]):
        raise ValueError("Selection must come from the verified pilot")
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for verb in ("freeze", "run"):
        cmd = commands.add_parser(verb)
        cmd.add_argument("--tier", choices=TIERS, required=True)
        cmd.add_argument("--out", type=Path, required=True)
        cmd.add_argument("--selection", type=Path)
    for verb in ("verify", "report", "monte-carlo"):
        commands.add_parser(verb).add_argument("path", type=Path)
    compare = commands.add_parser("historical")
    compare.add_argument("previous", type=Path)
    compare.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.action == "freeze":
        key, _, _ = frozen(args.tier, args.out, read_selection(args.selection), create=True)
        print(key)
    elif args.action == "run":
        run(args.tier, args.out, read_selection(args.selection))
    elif args.action == "verify":
        content = verify(args.path)
        print(f"Verified {len(content['results'])} {content['tier']} workloads")
    elif args.action == "monte-carlo":
        monte_carlo(args.path)
    elif args.action == "historical":
        historical(args.previous, args.out)
    else:
        from .final_reporting import build

        build(args.path)
    return 0
