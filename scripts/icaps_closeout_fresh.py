#!/usr/bin/env python3
"""Prospectively generated factor controls for structural generalization."""

from dataclasses import asdict, replace
from fractions import Fraction
from itertools import product
from random import Random
from statistics import mean
from time import perf_counter

from icaps_closeout import DOC, ROOT, CONFIG, collect, graph_template, portfolio_policies, read
from icaps_closeout_portfolio import features, choose_from_features, measure, serialized, time_selection
from openvlharness.parsec_vl.conditional_rollout import select
from openvlharness.parsec_vl.research.admission import classify, greedy
from openvlharness.parsec_vl.research.closeout import perfect_information, price_bounds, replay
from openvlharness.parsec_vl.research.experiments import digest, json_bytes, save
from openvlharness.parsec_vl.research.final_study import _design
from openvlharness.parsec_vl.research.headroom import GENEROUS, OneStep, adopted_ref, exact_row
from openvlharness.parsec_vl.research.reference import Instance, Operation, Scenario


def generate(spec):
    settings = product(spec["sizes"], spec["widths"], spec["overlap"], spec["speculation"], range(spec["replicates"]))
    for index, (size, width, overlap, speculation, repeat) in enumerate(settings):
        rng = Random(spec["seed"] + index * 1031)
        branch = 1 if overlap == "high" else max(2, (size - 2) // 2)
        shared = size - 2 * branch
        ops = [Operation("probe")]
        progressive = size == max(spec["sizes"]) and repeat == 1
        for i in range(1, shared):
            if width == "wide":
                deps = () if i < shared - 1 or repeat == 0 or i < 3 else (i - 2, i - 1)
            else:
                deps = () if i == 1 else ((i - 2,) if i == 2 and repeat else (i - 1,))
            name = "second_probe" if progressive and i == 1 else f"common{i}"
            ops.append(Operation(name, pool=i % 3, dependencies=deps))
        for label in ("A", "B"):
            start = len(ops)
            for j in range(branch):
                guard = ((0, label), (1, label)) if progressive and j == branch - 1 else ((0, label),)
                if width == "wide":
                    deps = (start, start + 1) if repeat and j > 1 else ()
                else:
                    # Shared trunk makes speculative opportunities available
                    # after prerequisite evidence, even with a narrow ready set.
                    deps = (start + j - 1,) if j else (shared - 1,)
                    if deps == (0,):
                        deps = ()
                    if j == 1 and repeat:
                        deps = (shared - 1,)
                if width == "narrow" and j == 0 and not repeat and shared > 2:
                    deps = (1,)
                ops.append(Operation(f"{label}{j}", pool=(j + (label == "B")) % 3, dependencies=deps,
                                     when=guard, speculative=speculation))
        d = (rng.randrange(500, 1300), *(rng.randrange(90, 1700) for _ in ops[1:]))
        world = tuple(Scenario(rng.randrange(1, 7), d, (label, label if progressive else "ok",
                                                       *("ok" for _ in ops[2:]))) for label in ("A", "B"))
        budget = shared + branch + (1 if repeat == 0 else 2)
        tag = f"{width}-{overlap}-{'spec' if speculation else 'control'}"
        instance = Instance(f"closeout-fresh-{index:03d}", tag, tuple(ops), world, (1, 2, 1),
                            2 if width == "narrow" else 4, budget, (budget,))
        yield instance, {"target_size": size, "target_width": width, "target_overlap": overlap,
                         "target_speculation": speculation, "replicate": repeat}


def study_case(args):
    instance, factors, portfolio, spec = args
    ref = adopted_ref(instance)
    feature = features(ref)
    chosen, overhead = time_selection(ref, portfolio)
    measured = measure(instance, 28601)
    bounded = {}
    for ms in spec["deadlines_ms"]:
        choice = replace(CONFIG, seconds=ms / 1000)
        began = perf_counter()
        result = ref.solve(policy=lambda state: select(ref, state, choice).batch, timeout=15)
        value = result.metrics.objective(instance) if result.metrics else None
        bounded[str(ms)] = {"value": str(value) if value is not None else None, "seconds": perf_counter() - began}
    one = OneStep(ref, replace(GENEROUS, seconds=1))
    value, _ = replay(instance, one)
    exact = exact_row(ref, {"max_states": 150000, "timeout": 3})
    pi_low, pi_up, p = perfect_information(instance, {}, max_states=50000, timeout=1)
    feasible = [Fraction(row["operational"]) for row in measured.values() if row["operational"] is not None]
    if value is not None:
        feasible.append(value)
    na_up = min(feasible)
    na_low = pi_low
    if exact["status"] == "EXACT":
        na_low = na_up = Fraction(exact["objective"])
    price = price_bounds(na_low, na_up, pi_low, min(na_up, pi_up) if pi_up is not None else na_up)
    states = {}
    base = portfolio_policies(ref)["base"]

    def collect_state(s):
        states[s] = base(s)
        return states[s]

    ref.solve(policy=collect_state)
    observed_specs = sum(any(ref.activation(i, s) is None for i in ref.ready(s)) for s in states)
    decisions = {}
    counts = {}
    for name, policy in {"hard": greedy(ref, "hard"), "summed": greedy(ref, "summed"),
                         "robust": greedy(ref, "robust")}.items():
        result = ref.solve(policy=policy)
        decisions[name] = str(result.metrics.completion) if result.metrics else None
        counts[name] = sum(not classify(ref, s, policy(s), gammas=())[0]["robust"] for s in states)
    structural = _design(instance)
    duration = instance.scenarios[0].durations
    finish = {}
    for i, op in enumerate(instance.operations):
        finish[i] = duration[i] + max((finish[d] for d in op.dependencies), default=0)
    return {"name": instance.name, "template": graph_template(instance), "factors": {**structural, **factors},
            "achieved": {"max_base_ready_width": max(map(lambda s: len(ref.ready(s)), states)),
                         "states_with_speculation_available": observed_specs, "critical_path_ms": max(finish.values()),
                         "mean_total_work_ms": mean(sum(duration[i] for i in ref.required[w]) for w in ref.initial().support)},
            "portfolio": {"policy": chosen, "feature_cost_ms": overhead,
                          "serialized": serialized(measured[chosen]) + overhead},
            "policy_rows": measured, "bounded": bounded, "generous": str(value), "one_step_deadlines": one.deadlines,
            "NA_interval": list(map(str, (na_low, na_up))), "PI_interval": list(map(str, (pi_low, pi_up))),
            "price_interval": list(map(str, price)), "exact_status": exact["status"], "PI_worlds": p,
            "admission_complete": decisions, "inadmissible_dispatches_on_common_states": counts}


def run_fresh(run, protocol, workers):
    spec = protocol["fresh_structural"]
    selector = read(run / "portfolio_selector.json")
    source = ROOT / "scripts/icaps_closeout_fresh.py"
    frozen = {"design": spec, "selector": digest((run / "portfolio_selector.json").read_bytes()),
              "generator": digest(source.read_bytes()), "objective": protocol["objective"],
              "limits": protocol["solver_limits"], "analysis": "conditional cell means and paired structural diagnostics"}
    f = run / "structural_generalization/protocol.json"
    if f.exists() and read(f) != frozen:
        raise ValueError("Fresh structural protocol changed")
    save(f, frozen)
    instances = list(generate(spec))
    save(run / "structural_generalization/manifest.json", {"instances": [asdict(i) for i, _ in instances]})
    rows = collect(run, "structural_generalization",
                   [(i, factors, selector["rule"], spec) for i, factors in instances], study_case,
                   [source, DOC / "analysis_protocol.json", f.resolve()], workers)
    summary = {"n": len(rows), "distinct_templates": len({r["template"] for r in rows}),
               "exact_adopted": sum(r["exact_status"] == "EXACT" for r in rows),
               "exact_pi": sum(r["PI_interval"][0] == r["PI_interval"][1] for r in rows),
               "zero_price_certificate": sum(r["price_interval"][1] == "0" for r in rows),
               "mean_portfolio_minus_best_constant": {
                   p: mean(r["portfolio"]["serialized"] - serialized(r["policy_rows"][p]) for r in rows)
                   for p in selector["policies"]}, "cell_averages": []}
    for size, width, ov, spec_value in product(spec["sizes"], spec["widths"], spec["overlap"], spec["speculation"]):
        selected = [r for r in rows if [r["factors"][k] for k in ("target_size", "target_width", "target_overlap", "target_speculation")]
                    == [size, width, ov, spec_value]]
        summary["cell_averages"].append({"size": size, "width": width, "overlap": ov, "speculation": spec_value,
            "n": len(selected), "max_ready_width_mean": mean(r["achieved"]["max_base_ready_width"] for r in selected),
            "overlap_mean": mean(r["factors"]["mean_required_jaccard"] for r in selected),
            "base_achievable_headroom": mean(float(Fraction(r["policy_rows"]["base"]["operational"])
                                                  - Fraction(r["NA_interval"][1])) for r in selected)})
    save(run / "structural_generalization/summary.json", summary)
