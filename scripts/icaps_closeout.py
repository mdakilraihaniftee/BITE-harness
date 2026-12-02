#!/usr/bin/env python3
"""Run independent offline closeout components over identity-checked checkpoints."""

from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.conditional_rollout import Planning, select
from openvlharness.parsec_vl.research import headroom as H
from openvlharness.parsec_vl.research.closeout import perfect_information, price_bounds, replay
from openvlharness.parsec_vl.research.continuation_cases import adaptive, protected_priority
from openvlharness.parsec_vl.research.experiments import checkpoint, digest, json_bytes, save
from openvlharness.parsec_vl.research.final_study import order_list
from openvlharness.parsec_vl.research.instances import decode

import icaps_headroom_analysis as headroom

DATA = ROOT / "outputs/parsec_vl"
PUBLICATION = DATA / "icaps2027-publication/final"
TRACK_A = DATA / "icaps2027-headroom/run-20261130"
TRACK_D = DATA / "icaps2027-recovery/run-20261130"
DOC = ROOT / "docs/icaps2027/closeout"
POPULATIONS = ("heldout", "larger")
CONFIG = Planning(seconds=.008, bound="resource_union", post_decision=True, anytime=True, gate=True)


def read(path):
    return json.loads(path.read_bytes())


def cases(pop):
    return decode(read(PUBLICATION / pop / "manifest.json")["instances"])


def records(path):
    return {row["name"]: row for row in read(path / "results.json")["results"]}


def inputs(pop):
    paths = [PUBLICATION / pop / name for name in ("manifest.json", "results.json")]
    paths.extend(TRACK_A / f"{tier}_{pop}" / "results.json" for tier in ("bounds", "offline", "admission"))
    return paths


def identity(paths):
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}


def portfolio_policies(ref, *, config=CONFIG):
    safe = replace(config, evaluate=False)
    generic = replace(config, generator="generic", bound="resource_generic", anytime=False, gate=False)
    canonical = tuple(i for i, op in enumerate(ref.ops) if op.speculative)
    return {"base": lambda s: select(ref, s, safe).batch, "lookahead": adaptive(ref),
            "fixed_canonical": protected_priority(ref, canonical),
            "generic": lambda s: select(ref, s, generic).batch, "selected": lambda s: select(ref, s, config).batch}


def certificate_status(lower, upper):
    gap = upper - lower
    if gap < 0:
        raise ValueError("Certificate lower value exceeds a feasible objective")
    if gap == 0:
        return "EXACT_BOUND_MATCH"
    if gap <= 100 and gap <= upper / 50:
        return "NEAR_OPTIMAL_CERTIFICATE"
    return "VALID_NONZERO_GAP"


def larger_replay(instance, archive, offline):
    ref = H.adopted_ref(instance)
    protocol = read(ROOT / "docs/icaps2027/headroom_recovery/headroom_analysis_protocol.json")
    config = replace(Planning(**protocol["selected_policy"]), seconds=.008)
    safe = replace(config, evaluate=False)
    policies = portfolio_policies(ref, config=config)
    policies.update({
        "wait": lambda s: select(ref, s, replace(safe, base="wait")).batch,
        "conventional": lambda s: select(ref, s, replace(config, generator="conventional", bound="none",
                                                        post_decision=False, anytime=False, gate=False)).batch,
        "complete": lambda s: select(ref, s, replace(config, anytime=False, gate=False)).batch,
        "anytime": lambda s: select(ref, s, replace(config, anytime=True, gate=False)).batch,
    })
    policies["short"] = policies["complete"]
    best_archived, label = headroom.upper_bound(archive, offline)
    results = {}

    def add(label, policy):
        value, events = replay(instance, policy)
        if value is not None:
            results[label] = (value, events)
        return value

    for name, policy in policies.items():
        add(name, policy)
    for index, order in enumerate(order_list(ref)[0]):
        add(f"fixed_order_{index}", protected_priority(ref, order))
    if min(value for value, _ in results.values()) > best_archived:
        one = H.OneStep(ref, replace(H.GENEROUS, seconds=2))
        add("one_step_generous_replay", one)
        if label == "two_step" and min(value for value, _ in results.values()) > best_archived:
            add("two_step_replay", H.TwoStep(ref, one, {"max_states": 50000, "timeout": 8}, seconds=1))
    best = min(results, key=lambda p: results[p][0])
    base, base_events = results["base"]
    return {"winner": best, "upper": str(results[best][0]), "worlds": results[best][1],
            "base": str(base), "base_worlds": base_events,
            "historical_winner": label, "historical_upper": str(best_archived),
            "policy_values": {p: str(v) for p, (v, _) in results.items()}}


def reference_case(args):
    instance, pop, archive, bound, offline, protocol = args
    low, source, fallback, exact = headroom.lower_bound(bound, archive if pop == "heldout" else None)
    up, upper_name = headroom.upper_bound(archive, offline, exact)
    historical_up, _ = headroom.upper_bound(archive, offline)
    budget = protocol["solver_limits"]
    pi_low, pi_up, pi_worlds = perfect_information(instance, bound["worlds"],
        max_states=budget["pi_world_states"], timeout=budget["pi_world_seconds"])
    policy = larger_replay(instance, archive, offline) if pop == "larger" else None
    if policy:
        up = Fraction(policy["upper"])
        upper_name = policy["winner"]
    na_low = max(low, pi_low)
    if pi_up is None or pi_up > up:
        pi_up = up
    information = price_bounds(na_low, up, pi_low, pi_up)
    base = Fraction(archive["rows"]["base"]["objective_fraction"])
    info = ("PROVEN_ZERO" if information[1] == 0 else "POSITIVE_LOWER" if information[0] > 0
            else "NEAR_ZERO_UPPER" if information[1] <= protocol["near_zero_information_ms"] else "UNRESOLVED")
    return {"name": instance.name, "policy_class": "ADOPTED_DEPENDENCY",
            "objective_identity": f"expected_evidence_ready_ms+{instance.cost_weight}*global_charge",
            "factors": archive["factors"], "template": graph_template(instance), "historical_L": str(low),
            "historical_U": str(up if policy else headroom.upper_bound(archive, offline, exact)[0]),
            "uncorrected_U": str(historical_up), "historical_L_source": source, "historical_L_fallback": fallback,
            "L_NA": str(na_low), "U_NA": str(up), "U_NA_source": upper_name,
            "NA_exact_reference": exact is not None, "PI_worlds": pi_worlds, "L_PI": str(pi_low), "U_PI": str(pi_up),
            "price_interval": list(map(str, information)), "price_status": info,
            "abs_gap": str(up - na_low), "relative_gap": str((up - na_low) / up) if up else "0",
            "exact_tolerance_ms": 0, "certificate": certificate_status(na_low, up),
            "historical_base_certificate": certificate_status(low, base),
            "base_certificate": certificate_status(na_low, base) if not policy or base == Fraction(policy["base"]) else None,
            "historical_base": str(base), "replay": policy}


def graph_template(instance):
    # Separate discrete topology/guard relationships from duration, weights and budget.
    layout = [(op.dependencies, op.when, op.pool, op.actor, op.speculative, op.must_succeed)
              for op in instance.operations]
    return f"{instance.family}-{digest(json_bytes(layout))[:14]}"


def collect(run, name, work, worker, sources, workers):
    destination = run / name
    manifest = {"component": name, "sources": identity(sources),
                "instances": {a[0].name: digest(json_bytes(asdict(a[0]))) for a in work}}
    key = digest(json_bytes(manifest))
    file = destination / "identity.json"
    if file.exists():
        if read(file)["identity"] != key:
            raise ValueError(f"Inputs changed for {destination}. Use a separate run directory.")
    else:
        save(file, {"identity": key, **manifest})
    raw = destination / "raw"

    def execute(args):
        return checkpoint(raw / f"{args[0].name}.json", key, args[0], lambda _: worker(args))

    if workers == 1:
        rows = [execute(a) for a in work]
    else:
        with ProcessPoolExecutor(workers) as pool:
            # The checkpoint envelope and write remain in the parent.
            futures = {a[0].name: pool.submit(worker, a) for a in work if not (raw / f"{a[0].name}.json").exists()}
            rows = [checkpoint(raw / f"{a[0].name}.json", key, a[0],
                               lambda _, n=a[0].name: futures[n].result()) for a in work]
    save(destination / "results.json", {"identity": key, "environment_load": os.getloadavg(), "results": rows})
    print(f"{name}: {len(rows)}", flush=True)
    return rows


def run_reference(run, protocol, workers):
    sources = [DOC / "analysis_protocol.json", ROOT / "scripts/icaps_headroom_analysis.py",
               ROOT / "openvlharness/parsec_vl/research/closeout.py"]
    for pop in POPULATIONS:
        archive = records(PUBLICATION / pop)
        bounds, offline = (records(TRACK_A / f"{tier}_{pop}") for tier in ("bounds", "offline"))
        work = [(i, pop, archive[i.name], bounds[i.name], offline[i.name]["rows"], protocol) for i in cases(pop)]
        collect(run, f"references_{pop}", work, reference_case, [*sources, *inputs(pop)], workers)


def run_aggregation(run):
    destination = run / "historical_reanalysis"
    destination.mkdir(parents=True, exist_ok=True)
    for tier in ("bounds_heldout", "bounds_larger", "offline_heldout", "offline_larger", "model_error",
                 "admission_development", "admission_heldout", "admission_larger"):
        link = destination / tier
        if not link.exists():
            link.symlink_to(TRACK_A / tier, target_is_directory=True)
    headroom.main(destination)
    for pop in POPULATIONS:
        rows = records(PUBLICATION / pop)
        bounds = records(TRACK_A / f"bounds_{pop}")
        offline = records(TRACK_A / f"offline_{pop}")
        comparisons = []
        for name, case in rows.items():
            old, _ = headroom.upper_bound(case, offline[name]["rows"])
            exact = headroom.lower_bound(bounds[name], case if pop == "heldout" else None)[3]
            new, _ = headroom.upper_bound(case, offline[name]["rows"], exact)
            comparisons.append((name, old, new))
        save(destination / f"correction_{pop}.json", {
            "old_mean": float(mean(old for _, old, _ in comparisons)),
            "new_mean": float(mean(new for _, _, new in comparisons)),
            "changed": [{"name": name, "old": str(old), "new": str(new)}
                        for name, old, new in comparisons if old != new],
        })


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("component", choices=("aggregation", "references"))
    parser.add_argument("run", type=Path)
    parser.add_argument("--workers", default=8, type=int)
    args = parser.parse_args(argv)
    protocol = read(DOC / "analysis_protocol.json")
    if args.component == "aggregation":
        run_aggregation(args.run)
    elif args.component == "references":
        run_reference(args.run, protocol, args.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
