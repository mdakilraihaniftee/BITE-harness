"""Prospective obligation-bound study, with verified per-case checkpoints."""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from collections import Counter
from dataclasses import asdict, replace
from datetime import UTC, datetime
from math import comb
from pathlib import Path
from random import Random
from statistics import mean
from time import perf_counter
from types import SimpleNamespace

from ..conditional_rollout import BatchSpace, Planning, select
from ..montecarlo import PlanEvaluator
from .continuation import source_files
from .continuation_cases import adaptive, protected_priority
from .experiments import checkpoint, digest, json_bytes, run_policy, save
from .final_study import _analysis, _design, order_list, ref_row
from .independent import exhaustive
from .instances import decode, encode
from .matched_reference import MatchedReference, invariant_times
from .publication_cases import COUNTS, SEEDS, misestimate, population

ROOT = Path(__file__).resolve().parents[3]
DEFAULT = Planning(seconds=0.045, bound="resource_union", post_decision=True, anytime=True, gate=True)
EXACT = {"max_states": 50_000, "timeout": 0.35}
BOUNDS = ("none", "paid", "union", "critical_paid", "critical_union", "resource_paid", "resource_union", "resource_generic")
GENERATORS = ("conventional", "resource", "generic", "structured")
TIERS = ("smoke", "historical", "analytical", "development", "heldout", "larger", "generation",
         "timing", "robustness", "sensitivity", "production", "monte_carlo")


def source():
    paths = [ROOT / "scripts/icaps_real_visual.py", ROOT / "tests/parsec_vl/test_publication_rollout.py"]
    model_source = {name: sha for name, sha in source_files().items() if not name.endswith("/publication_report.py")}
    return {**model_source, **{str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in paths}}


def environment():
    return {"python": sys.version, "os": platform.platform(), "architecture": platform.machine(),
            "cpu_affinity": sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
            "thread_settings": {k: os.environ.get(k) for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")},
            "process_start": "spawn"}


def manifest(tier):
    if tier == "production":
        from .publication_runtime import specifications

        return {"cases": list(specifications()), "repetitions": 3}
    if tier == "monte_carlo":
        return {"cases": [{"name": f"mc-{i}", "index": i} for i in range(6)]}
    if tier == "historical":
        return {"cases": [{"name": name} for name in ("roots", "previous_mixed", "latest_mixed", "analytical_regression")]}
    if tier == "smoke":
        return {"instances": encode([next(population("analytical")), next(population("timing"))])}
    return {"instances": encode(population(tier))}


def freeze(out, selection):
    identity = {"schema": 1, "written_at": datetime.now(UTC).isoformat(), "source": source(),
                "environment_identity": digest(json_bytes(environment())), "counts": {**COUNTS, "production": 18},
                "seeds": SEEDS, "selection": asdict(selection), "limits": EXACT,
                "manifests": {tier: digest(json_bytes(manifest(tier))) for tier in TIERS},
                "objectives": {"modeled": "evidence ms + 250 ms per charged unit", "fixture": "evidence ms + 15 ms per call"},
                "primary": ["continuation paths: critical_union versus critical_paid on 240 roots",
                            "decision time: resource_union versus resource_generic on same roots",
                            "completed batch and score equality; deadline escapes treated separately"],
                "meaningful": {"paths_reduction": 0.15, "wall_time_reduction": 0.10},
                "statistics": {"paired_unit": "distinct workload", "bootstrap_draws": 4000, "bootstrap_seed": 11537,
                               "holm_family": "two primary directional paired computation comparisons"},
                "settings": {"root_timing_repetitions": 3, "fixture_repetitions": 3,
                             "sensitivity_weights": [0, 50, 125, 250, 500, 1000],
                             "factors": "four families by three nominal slack levels, crossed support and capacity",
                             "sensitivity_exact": "first 24 manifest instances, fixed before evaluation",
                             "timeouts": "preserve LIMIT and fallback; no timing exclusions",
                             "stop": "evaluate all frozen groups once; no held-out parameter changes"}}
    path = out / "preregistration.json"
    if path.exists():
        saved = json.loads(path.read_bytes())
        identity["written_at"] = saved["written_at"]
        if saved != json.loads(json_bytes(identity)):
            raise ValueError("Frozen preregistration identity mismatch")
        return saved
    save(path, identity)
    (out / "preregistration.sha256").write_text(f"{digest(path.read_bytes())}  preregistration.json\n")
    return identity


def online(ref, config, *, nominal=None, trace=False):
    model = nominal or ref
    calls = {}

    def decide(state):
        view = state
        if nominal is not None:
            durations = nominal.instance.scenarios[0].durations
            view = replace(state, start=tuple(max(start, state.time - durations[i] + 1) if i in state.running
                                              else start for i, start in enumerate(state.start)))
        began = perf_counter()
        decision = select(model, view, config)
        calls[state] = decision, (perf_counter() - began) * 1000
        return decision.batch

    result = ref_row(ref, ref.solve(policy=decide, max_states=50_000, timeout=20))
    values = [pair[0] for pair in calls.values()]
    measures = ("candidates", "worlds_evaluated", "transitions", "cache_hits", "candidate_eliminated",
                "partial_eliminated", "bounds_computed", "bound_seconds")
    result.update({key: sum(getattr(decision, key) for decision in values) for key in measures})
    result["status_counts"] = dict(Counter(item.status for item in values))
    result["decision_ms"] = sum(ms for _, ms in calls.values())
    result["root_ms"] = calls.get(ref.initial(), (None, 0))[1]
    if result.get("objective_ms") is not None:
        path_cost = []
        for w, scenario in enumerate(ref.instance.scenarios):
            state, delay = ref.initial(), 0
            while state in calls:
                decision, ms = calls[state]
                delay += ms
                if not decision.batch and not state.running:
                    break
                state = next(item for _, item in ref.advance(state, decision.batch) if w in item.support)
            path_cost.append(delay * scenario.weight)
        result["total_serial_ms"] = result["objective_ms"] + sum(path_cost) / ref.weight(ref.initial().support)
    if trace:
        result["trace"] = [{"state": asdict(state), "decision": asdict(item), "wall_ms": ms}
                           for state, (item, ms) in calls.items()]
    return result


def projected_admission(ref, mode, telemetry=None):
    """INTENT-style expected future charge under a fixed continuation forecast."""
    def decide(state):
        candidate = []
        paid = set(ref.dispatched(state))
        ready = ref.ready(state)
        mandatory = [i for i in ready if ref.activation(i, state) is True]
        for i in (*mandatory, *(i for i in ready if i not in mandatory)):
            batch = (*candidate, i)
            if not ref.fits(state, batch):
                continue
            allowed = True
            if ref.activation(i, state) is None:
                new_paid = paid.union(batch)
                if mode == "expected":
                    worlds = [ref.vector(tuple(new_paid.union(ref.required[w]))) for w in state.support]
                    weights = [ref.instance.scenarios[w].weight for w in state.support]
                    allowed = all(sum(weight * row[j] for weight, row in zip(weights, worlds)) <= cap * sum(weights)
                                  for j, cap in enumerate(ref.budgets))
                elif mode == "ready":
                    allowed = all(use <= cap for use, cap in zip(ref.vector(tuple(new_paid.union(mandatory))), ref.budgets))
                elif mode in ("summed", "robust"):
                    allowed = ref.viable_budget(state, batch, summed=mode == "summed")
                if telemetry is not None:
                    safe = ref.viable_budget(state, batch)
                    telemetry["offered"] += 1
                    telemetry["allowed"] += int(allowed)
                    telemetry["unsafe_allowed"] += int(allowed and not safe)
                    telemetry["safe_rejected"] += int(not allowed and safe)
            if allowed:
                candidate.append(i)
        return tuple(sorted(candidate))
    return decide


def root_comparison(ref, rounds, seed, *, full):
    specs = {f"bound_{key}": Planning(seconds=2, bound=key, post_decision=True) for key in BOUNDS}
    specs.update({"conventional_unbounded": Planning(seconds=2, generator="conventional"),
                  "conventional_bounded": Planning(seconds=2, generator="conventional", bounds=True),
                  "structured_unbounded": Planning(seconds=2),
                  "structured_bounded": Planning(seconds=2, bounds=True)})
    if full:
        specs.update({"candidate_only": replace(specs["bound_critical_union"], pruning="candidate"),
                      "partial_only": replace(specs["bound_critical_union"], pruning="partial"),
                      "bound_order": replace(specs["bound_critical_union"], order="bound"),
                      "mass_order": replace(specs["bound_critical_union"], world_order="mass"),
                      "no_cache": replace(specs["bound_critical_union"], cache=False, post_decision=False),
                      "post_decision": replace(specs["bound_none"], post_decision=True),
                      "one_step": replace(specs["bound_none"], post_decision=False)})
    rng = Random(seed)
    result = {key: [] for key in specs}
    for _ in range(rounds):
        items = list(specs.items())
        rng.shuffle(items)
        for label, config in items:
            began = perf_counter()
            choice = select(ref, ref.initial(), config)
            result[label].append({**asdict(choice), "wall_ms": (perf_counter() - began) * 1000})
    finished = [r for rows in result.values() for r in rows if r["status"] not in {"deadline", "deadline_retained"}]
    if len({(r["batch"], r["predicted_selected"]) for r in finished}) > 1:
        raise AssertionError(f"Completed decisions differ on {ref.instance.name}")
    return result


def generation(instance):
    import tracemalloc

    ref = MatchedReference(instance, invariant=True, supported_guards=True, adopted=True)
    reference = None
    data = {}
    for label in GENERATORS:
        samples = []
        for _ in range(3):
            began = perf_counter()
            space = BatchSpace(ref, ref.initial(), simplify=label != "generic")
            batches = set(space.batches(label))
            samples.append((perf_counter() - began) * 1000)
        if reference is not None and reference != batches:
            raise AssertionError(f"Candidate set differs in {label} on {instance.name}")
        reference = batches
        tracemalloc.start()
        stream = BatchSpace(ref, ref.initial(), simplify=label != "generic")
        count = sum(1 for _ in stream.batches(label))
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        data[label] = {**asdict(space.stats), "wall_ms": samples, "streaming_peak_bytes": peak,
                       "feasible": count, "constraints": len(space.initial_slack),
                       "theoretical_subsets": sum(comb(len(space.ready), k)
                                                  for k in range(1, min(space.free_workers, len(space.ready)) + 1))}
    return {"name": instance.name, "factors": _design(instance), "rows": data}


def exact(instance, *, extended=False):
    limits = {"max_states": 125_000, "timeout": 1.25} if extended else EXACT
    private = MatchedReference(instance, invariant=True, supported_guards=True)
    adopted = MatchedReference(instance, invariant=True, supported_guards=True, adopted=True)
    root = MatchedReference(instance, invariant=True, supported_guards=True, adopted=True, root_only=True)
    results = {name: ref_row(ref, ref.solve(**limits))
               for name, ref in (("private", private), ("adopted", adopted), ("root_only", root))}
    clair = MatchedReference(instance, invariant=True).clairvoyant(**limits)
    results["clairvoyant"] = {"status": "EXACT" if clair else "LIMIT",
                              "objective_ms": float(clair.objective(instance)) if clair else None}
    scores = [results[key].get("objective_ms") for key in ("clairvoyant", "private", "adopted", "root_only")]
    available = [x for x in scores if x is not None]
    if available != sorted(available):
        raise AssertionError(f"Exact reference ordering invalid for {instance.name}")
    return results


def fixed(ref):
    orders, exhaustive_list = order_list(ref)
    rows = [run_policy(ref, protected_priority(ref, order)) for order in orders]
    winner = min(rows, key=lambda r: r["objective_ms"] if r["objective_ms"] is not None else float("inf"))
    return {**winner, "orders": len(orders), "class": "EXHAUSTIVE_FIXED_REFERENCE" if exhaustive_list else "FIXED_LIST_PORTFOLIO"}


def controls(ref, config, *, short=False):
    safe = replace(config, evaluate=False)
    limit = 0.008 if short else 0.018
    common = replace(config, seconds=limit if short else config.seconds)
    return {
        "base": online(ref, safe),
        "wait": online(ref, replace(safe, base="wait")),
        "lookahead": run_policy(ref, adaptive(ref)),
        "conventional": online(ref, replace(common, generator="conventional", bound="none", post_decision=False,
                                              anytime=False, gate=False)),
        "generic": online(ref, replace(common, generator="generic", bound="resource_generic", anytime=False, gate=False)),
        "complete": online(ref, replace(common, anytime=False, gate=False)),
        "short": online(ref, replace(common, seconds=limit, anytime=False, gate=False)),
        "anytime": online(ref, replace(common, seconds=limit, anytime=True, gate=False)),
        "selected": online(ref, common),
        "fixed": fixed(ref),
    }


def timing(instance):
    ref = MatchedReference(instance, adopted=True)
    optimum = ref.solve(max_states=20_000, timeout=3)
    independent = exhaustive(instance, adopted=True)
    if optimum.metrics is None or optimum.metrics.objective(instance) != independent:
        raise AssertionError("Independent timing references disagree")
    control = invariant_times(instance)
    prior = MatchedReference(control, invariant=True, adopted=True)
    matched = prior.solve(max_states=20_000, timeout=3)

    def explicit_only(state):
        support = tuple(i for i, world in enumerate(instance.scenarios) if all(
            value is None or world.outcomes[j] == value for j, value in enumerate(state.observed)))
        view = replace(state, time=0, start=tuple(0 if start is not None else None for start in state.start),
                       support=support)
        return select(prior, view, replace(DEFAULT, evaluate=False)).batch

    return {"name": instance.name, "family": instance.family, "rows": {
        "timing_exact": ref_row(ref, optimum), "world_invariant_control": ref_row(prior, matched),
        "explicit_outcome_policy": ref_row(ref, ref.solve(policy=explicit_only)),
    }}


def case_result(instance, tier, config):
    if tier == "generation":
        return generation(instance)
    if tier == "analytical":
        return _analysis(instance)
    if tier == "timing" or instance.family.endswith("signal"):
        return timing(instance)
    ref = MatchedReference(instance, invariant=True, supported_guards=True, adopted=True)
    if tier == "robustness":
        rows = {"correct": online(ref, config)}
        for tag in ("mild", "moderate", "flat", "reverse", "independent", "half", "double", "short", "long", "joint"):
            rows[tag] = online(ref, config, nominal=ref.view(misestimate(instance, tag)))
    elif tier == "sensitivity":
        rows = {}
        for penalty in (0, 50, 125, 250, 500, 1000):
            case = replace(instance, cost_weight=penalty)
            variant = ref.view(case)
            rows[str(penalty)] = {**{p: online(variant, opt) for p, opt in (
                ("selected", config), ("base", replace(config, evaluate=False)),
                ("generic", replace(config, generator="generic", bound="resource_generic", anytime=False, gate=False))
            )}, "fixed": fixed(variant)}
            if int(instance.name[-3:]) < 24:
                rows[str(penalty)].update(exact(case))
    else:
        rows = controls(ref, config, short=tier == "larger")
        for tag in ("hard", "ready", "expected", "summed", "robust"):
            telemetry = Counter()
            rows[tag] = {**run_policy(ref, projected_admission(ref, tag, telemetry)), **telemetry}
        if tier in ("heldout", "development", "smoke"):
            rows.update(exact(instance))
            if tier == "heldout" and int(instance.name[-3:]) % 20 in (2, 3, 9, 16):
                rows["extended_exact"] = exact(instance, extended=True)
            rows["roots"] = root_comparison(ref, 3 if tier == "heldout" else 1,
                                           SEEDS.get(tier, 0) + int(instance.name[-3:]), full=True)
    return {"name": instance.name, "stratum": instance.family, "factors": _design(instance), "rows": rows}


def monte_case(index):
    from .final_cases import width_case

    case = width_case((5, 8, 12, 7, 11, 16)[index], index in (0, 4),
                      (2, 4, 8, 2, 8, 12)[index], 1 + index % 3)
    case = replace(case, workers=2 + index % 3)
    ref = MatchedReference(case, invariant=True, supported_guards=True, adopted=True)
    state = ref.initial()
    rows = []
    truth = select(ref, state, replace(DEFAULT, seconds=4, gate=False))
    for j, draws in enumerate((16, 64, 256, 1024)):
        for seed in (447, 811):
            workers = (1, 2, 4, 8)[(index + j) % 4]
            deadline = (0.010, 0.025, 0.100, 0.120, 2.0)[(index + j) % 5]
            for processes, warm, seconds in ((0, False, 2.0), (workers, False, deadline),
                                              (workers, True, 2.0 if j % 2 == 0 else deadline)):
                config = Planning(samples=draws, seed=seed, seconds=seconds)
                with PlanEvaluator(processes=processes) as pool:
                    startup = pool.start(warm=True) if warm else 0
                    started = perf_counter()
                    decision = select(ref, state, config, evaluator=pool if processes else None)
                    blocking = 1000 * (perf_counter() - started)
                    drain = pool.drain_residual()
                from ..conditional_rollout import continuation_job, world_weights

                weights = world_weights(ref, state, replace(config, samples=0))
                objective = continuation_job((ref, state, decision.batch, config, weights, perf_counter() + 4))
                actual = objective / sum(weight for _, weight in weights) if objective is not None else None
                rows.append({"samples": draws, "seed": seed, "processes": processes, "warm": warm,
                             "deadline_ms": seconds * 1000, "startup_ms": startup * 1000,
                             "wall_ms": blocking, "pool_drain": drain, "decision": asdict(decision),
                             "exact_continuation_ms": actual,
                             "regret_ms": (actual - truth.predicted_selected if actual is not None
                                           and truth.predicted_selected is not None else None),
                             "selection_disagrees": decision.batch != truth.batch})
    return {"name": f"mc-{index}", "factors": _design(case), "rows": rows}


def historical(group, config):
    from .continuation import verify as verify_continuation
    from .final_study import verify as verify_final

    parent = ROOT / "outputs/parsec_vl"
    latest = parent / "icaps2027-last-stand"
    earlier = parent / "icaps2027-continuation"
    if group == "roots":
        verify_final(latest / "heldout")
        instances = decode(json.loads((latest / "heldout/manifest.json").read_bytes())["instances"])
        rows = [{"name": case.name, "ablation": root_comparison(MatchedReference(case, invariant=True, adopted=True,
                 supported_guards=True), 3, i + 519, full=False)} for i, case in enumerate(instances)]
    elif group == "analytical_regression":
        rows = []
        for root, check in ((earlier, verify_continuation), (latest, verify_final)):
            check(root / "analytical")
            instances = decode(json.loads((root / "analytical/manifest.json").read_bytes())["instances"])
            rows.extend(_analysis(case) for case in instances)
    else:
        root, check = (earlier, verify_continuation) if group == "previous_mixed" else (latest, verify_final)
        check(root / "stress")
        instances = decode(json.loads((root / "stress/manifest.json").read_bytes())["instances"])
        rows = [{
            "name": case.name, "family": case.family,
            "information": "world-invariant" if case == invariant_times(case) else "timing-aware historical",
            "rows": controls(MatchedReference(case, adopted=True, supported_guards=True), config, short=True),
        } for case in instances]
    return {"name": group, "rows": rows}


def run(tier, out, *, single=None, start=None, stop=None):
    prereg = out / "preregistration.json"
    if tier in {"smoke", "development"} and not prereg.exists():
        declaration = {"source": source(), "selection": asdict(DEFAULT), "environment_identity": digest(json_bytes(environment()))}
    else:
        if not prereg.exists():
            raise ValueError("Freeze the preregistration before evaluating confirmatory tiers")
        declaration = json.loads(prereg.read_bytes())
        if declaration["source"] != source():
            raise ValueError("Running source differs from frozen source")
    config = Planning(**declaration["selection"])
    benchmark = manifest(tier)
    if "manifests" in declaration and digest(json_bytes(benchmark)) != declaration["manifests"][tier]:
        raise ValueError(f"Manifest drift in {tier}")
    identity = digest(json_bytes({"run": declaration, "tier": tier, "manifest": benchmark}))
    path = out / tier
    metadata = {"identity": identity, "manifest_sha256": digest(json_bytes(benchmark)),
                "preregistration_sha256": digest(prereg.read_bytes()) if prereg.exists() else None,
                "environment": environment(), "policy": asdict(config), "objective": "manifest cost weight, evidence ms",
                "argv": sys.argv, "started": datetime.now(UTC).isoformat()}
    if (path / "identity.json").exists():
        known = json.loads((path / "identity.json").read_bytes())
        if known["identity"] != identity:
            raise ValueError(f"Resume mismatch in {path}")
    else:
        save(path / "manifest.json", benchmark)
        save(path / "identity.json", metadata)
    if "instances" in benchmark:
        instances = decode(benchmark["instances"])
        cases = [(case.name, lambda c=case: case_result(c, tier, config)) for case in instances]
    else:
        from .publication_runtime import run_case

        cases = []
        for spec in benchmark["cases"]:
            if tier == "historical":
                fn = lambda s=spec: historical(s["name"], config)
            elif tier == "monte_carlo":
                fn = lambda s=spec: monte_case(s["index"])
            else:
                fn = lambda s=spec: run_case(s, path / "images", config, benchmark["repetitions"])
            cases.append((spec["name"], fn))
    if single is not None and single not in dict(cases):
        raise ValueError(f"No workload named {single} in {tier}")
    chosen = (cases[start:stop] if single is None else [(name, fn) for name, fn in cases if name == single])
    for case, fn in chosen:
        checkpoint(path / "raw" / f"{case}.json", identity, SimpleNamespace(name=case), lambda _: fn())
    if not all((path / "raw" / f"{case}.json").exists() for case, _ in cases):
        return
    rows = []
    for case, fn in cases:
        rows.append(checkpoint(path / "raw" / f"{case}.json", identity, SimpleNamespace(name=case), lambda _: fn()))
    save(path / "results.json", {"identity": identity, "tier": tier, "results": rows,
                                "finished": datetime.now(UTC).isoformat()})
    print(f"{tier}: {len(rows)} verified workloads", flush=True)


def verified(out, tier):
    path = out / tier
    data = json.loads((path / "results.json").read_bytes())
    meta = json.loads((path / "identity.json").read_bytes())
    items = json.loads((path / "manifest.json").read_bytes())
    if data["identity"] != meta["identity"] or digest(json_bytes(items)) != meta["manifest_sha256"]:
        raise ValueError(f"Identity mismatch in {tier}")
    cases = items["instances"]["instances"] if "instances" in items else items["cases"]
    if [case["name"] for case in cases] != [item["name"] for item in data["results"]]:
        raise ValueError(f"Coverage mismatch in {tier}")
    for record in data["results"]:
        raw = json.loads((path / "raw" / f"{record['name']}.json").read_bytes())
        if raw["identity"] != data["identity"] or raw["result"] != record or raw["sha256"] != digest(json_bytes(record)):
            raise ValueError(f"Checkpoint hash mismatch for {record['name']}")
    return data["results"]


def select_development(path):
    cases = verified(path, "development")
    # The gate and anytime mode retain valid batch admission independently
    # of operational results. Select based on measured total serial charge.
    arms = {"selected": DEFAULT, "complete": replace(DEFAULT, anytime=False, gate=False),
            "anytime": replace(DEFAULT, anytime=True, gate=False, seconds=0.018)}
    means = {label: mean(c["rows"][label]["total_serial_ms"] for c in cases) for label in arms}
    label = min(means, key=means.get)
    record = {"variant": label, "means": means, "policy": asdict(arms[label]),
              "development_result_sha256": digest((path / "development/results.json").read_bytes())}
    save(path / "development-selection.json", record)
    return arms[label]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for command in ("run", "verify"):
        spec = commands.add_parser(command)
        spec.add_argument("out", type=Path)
        spec.add_argument("--tier", choices=TIERS, required=True)
        if command == "run":
            spec.add_argument("--case")
            spec.add_argument("--start", type=int)
            spec.add_argument("--stop", type=int)
    freeze_command = commands.add_parser("freeze")
    freeze_command.add_argument("out", type=Path)
    freeze_command.add_argument("--development", type=Path, required=True)
    commands.add_parser("report").add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.action == "freeze":
        record = freeze(args.out, select_development(args.development))
        print(f"Frozen {len(record['manifests'])} manifest hashes at {record['written_at']}")
    elif args.action == "run":
        run(args.tier, args.out, single=args.case, start=args.start, stop=args.stop)
    elif args.action == "verify":
        print(f"Verified {len(verified(args.out, args.tier))} {args.tier} checkpoints")
    else:
        from .publication_report import report

        report(args.out)
    return 0
