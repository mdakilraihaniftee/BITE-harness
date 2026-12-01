"""Frozen progressive-observation research, fixture execution and evidence verification."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

from .continuation_cases import (
    SEEDS, RootOnly, adaptive, baselines, fixed_orders, frontier_cases, generated,
    mixed_stress, progressive, protected_priority,
)
from .continuation_fixture import extended, fixture_specs, single_fallback
from .experiments import ROOT, checkpoint, digest, json_bytes, metrics_row, run_policy, save
from .independent import exhaustive
from .instances import decode, encode
from .reference import Reference

TIERS = ("smoke", "analytical", "pilot", "heldout", "frontier", "stress", "fixtures")
POLICY = "one_observation"
MAX_STATES = 100_000
TIMEOUT = 12


def source_files():
    paths = list((ROOT / "openvlharness").rglob("*.py"))
    paths += list((ROOT / "openvlharness").rglob("*.txt"))
    paths += [ROOT / item for item in ("scripts/parsec.py", "pyproject.toml", "tests/parsec_vl/test_contingent.py")]
    return {str(path.relative_to(ROOT)): digest(path.read_bytes()) for path in sorted(paths)
            if not path.is_symlink()}


def manifest(tier):
    if tier == "smoke":
        cases = (progressive(), progressive("budget-starvation", spare=0),
                 next(generated("analytical")))
        return {"instances": encode(cases),
                "fixtures": [case for case in fixture_specs() if case["name"] == "v2-fixture-tight-2"]}
    if tier == "fixtures":
        return {"fixtures": list(fixture_specs()), "repetitions": 3}
    if tier == "frontier":
        cases = frontier_cases()
    else:
        cases = generated(tier)
    if tier == "stress":
        cases = (mixed_stress(case, i) for i, case in enumerate(cases))
    return {"instances": encode(cases)}


def settings(tier):
    return {"schema": 1, "tier": tier, "seed": SEEDS.get(tier, 0),
            "selected_method": POLICY, "objective": "elapsed_ms + 250ms per call; completion must be one",
            "analytical_weight": "2 small integer time units per call",
            "runtime_objective": "seconds to required evidence + 0.015 seconds per charged unit",
            "baseline_definitions": "continuation_cases.baselines and complete ordered subsets per case",
            "max_exact_states": MAX_STATES, "exact_timeout_s": TIMEOUT,
            "paired_inference": "instance level bootstrap, 4000 draws, seed 77177, 95% percentile interval",
            "failure_handling": "completion compared on all cases; objectives compared on mutually robust cases",
            "final_policy_selection": "compare one-event deferral against posterior greedy on the pilot",
            "stopping_rule": "evaluate every declared case once; preserve limits, failed attempts and raw rows",
            "robustness": ["reversed advertised probabilities", "half duration estimates",
                           "double duration estimates", "correlated worlds given equal prior"]}


def lock(tier, out, *, create=True):
    schema = manifest(tier)
    effective = settings(tier)
    identity = {"source_files": source_files(), "manifest": digest(json_bytes(schema)),
                "effective_settings": digest(json_bytes(effective))}
    key = digest(json_bytes(identity))
    frozen = {"identity": key, **identity}
    if (out / "freeze.json").exists():
        if (json.loads((out / "freeze.json").read_bytes()) != frozen
                or digest((out / "manifest.json").read_bytes()) != identity["manifest"]
                or digest((out / "settings.json").read_bytes()) != identity["effective_settings"]):
            raise ValueError(f"Frozen identity mismatch in {out}; choose a fresh directory")
    elif create:
        save(out / "manifest.json", schema)
        save(out / "settings.json", effective)
        save(out / "freeze.json", frozen)
    else:
        raise ValueError("Evaluation must be frozen before execution")
    return key, schema


def evaluate(instance, tier):
    ref = Reference(instance)
    result = {name: run_policy(ref, policy) for name, policy in baselines(ref).items()}
    if tier in {"heldout", "pilot", "smoke", "analytical", "frontier"}:
        limits = {"max_states": MAX_STATES, "timeout": TIMEOUT}
        optimum = ref.solve(**limits, retain_policy=instance.name == "progressive")
        result["exact"] = metrics_row(optimum, instance)
        result["root_only"] = metrics_row(RootOnly(instance).solve(**limits), instance)
        if tier != "frontier":
            metrics = ref.clairvoyant(**limits)
            result["clairvoyant_ms"] = float(metrics.objective(instance)) if metrics else None
            orders = [(ordering, run_policy(ref, protected_priority(ref, ordering)))
                      for ordering in fixed_orders(ref)]
            choices = [(order, row) for order, row in orders if row["objective_ms"] is not None]
            if choices:
                ordering, row = min(choices, key=lambda item: item[1]["objective_ms"])
                result["best_fixed_list"] = {**row, "ordering": ordering, "enumerated": len(orders)}
        if tier == "analytical" or (tier == "smoke" and max(instance.scenarios[0].durations) < 200):
            independent = exhaustive(instance)
            result["independent_objective"] = str(independent)
            if optimum.metrics is None or independent != optimum.metrics.objective(instance):
                raise AssertionError(f"Independent reference disagreement on {instance.name}")
        if instance.name == "progressive":
            result["trace"] = _decision_trace(ref, optimum.policy.__getitem__)
            result["online_trace"] = _decision_trace(ref, adaptive(ref))
    if tier in {"heldout", "stress", "pilot"}:
        priors = tuple(world.weight for world in instance.scenarios)
        perturbations = {
            "reverse_prior": adaptive(ref, prior_weights=priors[::-1]),
            "flat_prior": adaptive(ref, prior_weights=(1,) * len(priors)),
            "short_estimates": adaptive(ref, duration_multiplier=0.5),
            "long_estimates": adaptive(ref, duration_multiplier=2),
        }
        result.update({name: run_policy(ref, policy) for name, policy in perturbations.items()})
    return {"name": instance.name, "family": instance.family, "operations": len(instance.operations),
            "worlds": len(instance.scenarios), "budgets": ref.budgets, "rows": result}


def _decision_trace(ref, policy, world=2):
    state = ref.initial()
    rows = []
    while not ref.complete(state):
        batch = policy(state)
        rows.append({"time_ms": state.time, "support": state.support,
                     "observed": {op.name: state.observed[i] for i, op in enumerate(ref.ops)
                                  if state.observed[i] is not None},
                     "dispatch": [ref.ops[i].name for i in batch]})
        state = next(item for _, item in ref.advance(state, batch) if world in item.support)
    rows.append({"time_ms": state.time, "answer": True})
    return rows


def _fixture_reference(row, policy, world):
    from .reference import Instance

    ref = Reference(decode({"schema": 1, "instances": [row]})[0])
    assert isinstance(ref.instance, Instance)
    actual = {"wait": "early_start", "legacy": "legacy_inspired", "static": "static_prior",
              "posterior": "posterior_greedy", "lookahead": POLICY}[policy]
    # The fixture penalty is 15 ms per call, including in its counterfactual replay.
    from dataclasses import replace

    ref = Reference(replace(ref.instance, cost_weight=15))
    chosen = baselines(ref)[actual]
    state = ref.initial()
    dispatch = []
    while not ref.complete(state):
        batch = chosen(state)
        if not batch and not state.running:
            break
        dispatch.extend(ref.ops[i].name for i in batch)
        state = next(item for _, item in ref.advance(state, batch) if world in item.support)
    return {"complete": ref.complete(state), "answer_ms": state.time,
            "charged_units": ref.vector(ref.dispatched(state))[0], "dispatch": dispatch}


def evaluate_fixture(out, spec, repetitions):
    rows = []
    policies = (("actual_e5", "lookahead") if spec["category"] == "A"
                else ("legacy", "wait", "static", "posterior", "lookahead"))
    runner = single_fallback if spec["category"] == "A" else extended
    for attempt in range(repetitions):
        for policy in (*policies[attempt % len(policies):], *policies[:attempt % len(policies)]):
            result = runner(out / "fixture-images" / spec["name"] / f"{attempt}-{policy}", spec, policy)
            if result.get("reference_instance") is not None:
                result["model"] = _fixture_reference(result["reference_instance"], policy, spec["world"])
            rows.append({"policy": policy, "repeat": attempt, **result})
    return {**spec, "rows": rows}


def run(tier, out):
    identity, schema = lock(tier, out, create=tier != "heldout")
    save(out / "invocation.json", {"argv": sys.argv, "identity": identity, "started": datetime.now(UTC).isoformat(),
                                   "python": sys.version, "seed": settings(tier)["seed"]})
    results = []
    cases = decode(schema["instances"]) if "instances" in schema else []
    for case in cases:
        results.append(checkpoint(out / "raw" / f"{case.name}.json", identity, case, lambda item: evaluate(item, tier)))
    for spec in schema.get("fixtures", []):
        case = SimpleNamespace(name=spec["name"])
        results.append(checkpoint(out / "raw" / f"{case.name}.json", identity, case,
                                  lambda _: evaluate_fixture(out, spec, schema.get("repetitions", 1))))
    save(out / "results.json", {"tier": tier, "identity": identity, "results": results})
    save(out / "output-hashes.json", {path.relative_to(out).as_posix(): digest(path.read_bytes())
                                      for path in sorted(out.rglob("*")) if path.is_file()
                                      and path.name != "output-hashes.json"})
    print(f"{tier}: verified computation for {len(results)} cases at {out}", flush=True)


def verify(out):
    frozen = json.loads((out / "freeze.json").read_bytes())
    identity = frozen.pop("identity")
    if (identity != digest(json_bytes(frozen))
            or digest((out / "manifest.json").read_bytes()) != frozen["manifest"]
            or digest((out / "settings.json").read_bytes()) != frozen["effective_settings"]):
        raise ValueError("Frozen manifest, settings or source identity digest mismatch")
    content = json.loads((out / "results.json").read_bytes())
    schema = json.loads((out / "manifest.json").read_bytes())
    declared = [case.name for case in decode(schema["instances"])] if "instances" in schema else []
    declared.extend(item["name"] for item in schema.get("fixtures", []))
    names = [result["name"] for result in content["results"]]
    if names != declared or content["identity"] != identity:
        raise ValueError("Manifest coverage or result identity mismatch")
    for result in content["results"]:
        record = json.loads((out / "raw" / f"{result['name']}.json").read_bytes())
        if (record["identity"] != identity or record["instance"] != result["name"]
                or record["result"] != result or record["sha256"] != digest(json_bytes(result))):
            raise ValueError(f"Invalid checkpoint for {result['name']}")
        if isinstance(result["rows"], dict):
            rows = result["rows"]
            if rows.get("exact", {}).get("status") == "EXACT":
                exact = Fraction(rows["exact"]["objective_fraction"])
                for key, row in rows.items():
                    if isinstance(row, dict) and row.get("objective_fraction") is not None:
                        if Fraction(row["objective_fraction"]) < exact:
                            raise ValueError(f"Action {key} outruns exact reference on {result['name']}")
                if rows.get("clairvoyant_ms") is not None and rows["clairvoyant_ms"] > float(exact) + 1e-8:
                    raise ValueError(f"Invalid clairvoyant bound on {result['name']}")
    hashes = json.loads((out / "output-hashes.json").read_bytes())
    if any(digest((out / name).read_bytes()) != expected for name, expected in hashes.items()):
        raise ValueError("One or more experiment artifacts failed checksum verification")
    return content


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("freeze", "run"):
        command = commands.add_parser(name)
        command.add_argument("--tier", choices=TIERS, required=True)
        command.add_argument("--out", type=Path, required=True)
    check = commands.add_parser("verify")
    check.add_argument("out", type=Path)
    report = commands.add_parser("report")
    report.add_argument("root", type=Path)
    args = parser.parse_args(argv)
    if args.action == "freeze":
        identity, _ = lock(args.tier, args.out)
        print(f"Frozen {args.tier} as {identity}")
    elif args.action == "run":
        run(args.tier, args.out)
    elif args.action == "verify":
        content = verify(args.out)
        print(f"Verified {len(content['results'])} {content['tier']} checkpoints and artifact hashes")
    else:
        from .continuation_report import build

        build(args.root)
    return 0
