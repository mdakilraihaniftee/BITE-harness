#!/usr/bin/env python3
"""Development-selected online portfolio and serialized model accounting."""

from dataclasses import asdict, replace
from fractions import Fraction
from itertools import product
from random import Random
from statistics import mean
from time import perf_counter_ns

from icaps_closeout import DOC, POPULATIONS, PUBLICATION, ROOT, cases, collect, portfolio_policies, read
from openvlharness.parsec_vl.research.experiments import digest, json_bytes, save
from openvlharness.parsec_vl.research.final_cases import build
from openvlharness.parsec_vl.research.headroom import adopted_ref
from openvlharness.parsec_vl.research.reference import State


def features(ref):
    return {"operations": len(ref.ops), "ready_width": len(ref.ready(ref.initial()))}


def measure(instance, seed):
    ref = adopted_ref(instance)
    names = list(portfolio_policies(ref))
    Random(seed + int(instance.name[-3:])).shuffle(names)
    out = {}
    for name in names:
        began = perf_counter_ns()
        policy = portfolio_policies(ref)[name]
        initialization = (perf_counter_ns() - began) / 1e6
        decisions = {}

        def decide(state):
            start = perf_counter_ns()
            batch = policy(state)
            decisions[state] = (batch, (perf_counter_ns() - start) / 1e6)
            return batch

        sol = ref.solve(policy=decide, max_states=200000, timeout=30)
        value = sol.metrics.objective(instance) if sol.metrics is not None else None
        delay = None
        if value is not None:
            accumulated = 0
            for w, world in enumerate(instance.scenarios):
                state, time = ref.initial(), 0
                while state in decisions:
                    batch, elapsed = decisions[state]
                    time += elapsed
                    state = next(s for _, s in ref.advance(state, batch) if w in s.support)
                accumulated += time * world.weight
            delay = initialization + accumulated / ref.weight(ref.initial().support)
        out[name] = {"operational": str(value) if value is not None else None, "decision_ms": delay,
                     "initialization_ms": initialization, "completion": str(sol.metrics.completion) if sol.metrics else None,
                     "states": sol.states, "status": sol.status}
    return out


def portfolio_case(args):
    instance, spec, selector = args
    out = measure(instance, spec["measure_order_seed"])
    ref = adopted_ref(instance)
    planned = features(ref)
    delays = {}
    chosen = None
    if selector is not None:
        chosen, delays["selected_rule_ms"] = time_selection(ref, selector)
    else:
        # Use the same accounting for every simple rule family on development.
        for feature in spec["feature_thresholds"]:
            _, delays[feature] = time_selection(ref, {"feature": feature, "threshold": 0,
                                                       "low": "base", "high": "base"})
    return {"name": instance.name, "features": planned, "policies": out, "selection_overhead": delays, "chosen": chosen}


def time_selection(ref, selector):
    began = perf_counter_ns()
    for _ in range(60):
        selected = choose(ref, selector)
    return selected, (perf_counter_ns() - began) / 60e6


def choose(ref, selector):
    feature = selector["feature"]
    if feature is None:
        return selector["low"]
    value = len(ref.ops) if feature == "operations" else len(ref.ready(ref.initial()))
    return selector["low"] if value <= selector["threshold"] else selector["high"]


def choose_from_features(vals, selector):
    feature = selector["feature"]
    return selector["low"] if feature is None or vals[feature] <= selector["threshold"] else selector["high"]


def candidate_rules(spec):
    names = spec["candidates"]
    for name in names:
        yield {"feature": None, "threshold": None, "low": name, "high": name}
    for feature, thresholds in spec["feature_thresholds"].items():
        for threshold, (low, high) in product(thresholds, product(names, repeat=2)):
            if low != high:
                yield {"feature": feature, "threshold": threshold, "low": low, "high": high}


def serialized(row):
    if row["operational"] is None:
        return float("inf")
    return float(Fraction(row["operational"])) + row["decision_ms"]


def score(rows, rule):
    return mean(serialized(row["policies"][choose_from_features(row["features"], rule)])
                + row["selection_overhead"].get(rule["feature"], 0) for row in rows)


def development_large(spec, n):
    return [replace(build(spec["larger_seed"], i * 2 + i // 4, "stress"), name=f"closeout-development-larger-{i:03d}")
            for i in range(n)]


def run_development(run, protocol):
    spec = protocol["portfolio"]
    instances = [*cases("development"), *development_large(spec, protocol["populations"]["larger_development"])]
    sources = [DOC / "analysis_protocol.json", ROOT / "scripts/icaps_closeout_portfolio.py",
               ROOT / "scripts/icaps_closeout.py", PUBLICATION / "development/manifest.json"]
    rows = collect(run, "portfolio_development", [(i, spec, None) for i in instances], portfolio_case, sources, 1)
    ranked = [{"rule": rule, "serialized_mean": score(rows, rule)} for rule in candidate_rules(spec)]
    winner = min(ranked, key=lambda x: x["serialized_mean"])
    path = run / "portfolio_selector.json"
    frozen = {"rule": winner["rule"], "development_results": digest((run / "portfolio_development/results.json").read_bytes()),
              "policies": spec["candidates"], "candidates": ranked, "n": len(rows),
              "config": asdict(__import__("icaps_closeout").CONFIG)}
    if path.exists() and read(path) != frozen:
        raise ValueError("Frozen portfolio selector mismatch")
    save(path, frozen)


def summarize(rows):
    policies = list(rows[0]["policies"])
    op = lambda rec: float(Fraction(rec["operational"]))
    chosen = [row["policies"][row["chosen"]] for row in rows]
    totals = {name: {"operational_mean": mean(op(row["policies"][name]) for row in rows),
                     "serialized_mean": mean(serialized(row["policies"][name]) for row in rows)} for name in policies}
    selected_op = mean(map(op, chosen))
    selected_serial = mean(serialized(rec) + row["selection_overhead"]["selected_rule_ms"] for rec, row in zip(chosen, rows))
    best = min(policies, key=lambda name: totals[name]["serialized_mean"])
    lower = mean(min(map(serialized, row["policies"].values())) for row in rows)
    return {"n": len(rows), "portfolio_operational": selected_op, "portfolio_serialized": selected_serial,
            "operational_hindsight": mean(min(map(op, row["policies"].values())) for row in rows),
            "serialized_hindsight": lower, "best_constant": best,
            "improvement_over_best_constant": totals[best]["serialized_mean"] - selected_serial,
            "portfolio_gap_to_hindsight": selected_serial - lower, "constants": totals,
            "selection": {p: sum(row["chosen"] == p for row in rows) for p in policies}}


def run_evaluation(run, protocol):
    path = run / "portfolio_selector.json"
    selector = read(path)
    if selector["development_results"] != digest((run / "portfolio_development/results.json").read_bytes()):
        raise ValueError("Development evidence changed after the selector freeze")
    for pop in POPULATIONS:
        sources = [DOC / "analysis_protocol.json", ROOT / "scripts/icaps_closeout_portfolio.py",
                   ROOT / "scripts/icaps_closeout.py", PUBLICATION / pop / "manifest.json"]
        spec = protocol["portfolio"]
        rows = collect(run, f"portfolio_{pop}", [(i, spec, selector["rule"]) for i in cases(pop)],
                       portfolio_case, sources, 1)
        if any(row["chosen"] != choose_from_features(row["features"], selector["rule"]) for row in rows):
            raise ValueError("Selector disagrees with the frozen observable features")
        save(run / f"portfolio_{pop}/summary.json", summarize(rows))
