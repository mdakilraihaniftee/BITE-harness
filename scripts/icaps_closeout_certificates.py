#!/usr/bin/env python3
"""Reconstruct historical larger bound matches that need stronger policy replay."""

from dataclasses import replace
from fractions import Fraction
from time import perf_counter

from icaps_closeout import DOC, ROOT, cases, collect, records
from openvlharness.parsec_vl.conditional_rollout import select
from openvlharness.parsec_vl.research import headroom as H
from openvlharness.parsec_vl.research.closeout import replay
from openvlharness.parsec_vl.research.experiments import save
from openvlharness.parsec_vl.research.reference import State


def compatible_world_policy(instance, world_records):
    decisions = {}
    for outcome in world_records.values():
        starts = [None] * len(instance.operations)
        if outcome["events"] is None:
            return None
        for event in outcome["events"]:
            key = event["time"], tuple(starts), tuple(event["observed"])
            batch = tuple(event["batch"])
            if key in decisions and decisions[key] != batch:
                return None
            decisions[key] = batch
            for i in batch:
                starts[i] = event["time"]
    policy = lambda s: decisions[s.time, s.start, s.observed]
    try:
        return replay(instance, policy)
    except (KeyError, ValueError):
        return None


def rerun(args):
    instance, previous = args
    target = Fraction(previous["historical_L"])
    value, trace = Fraction(previous["U_NA"]), previous["replay"]["worlds"]
    winner = previous["U_NA_source"]
    attempts = []
    merged = compatible_world_policy(instance, previous["PI_worlds"])
    if merged and merged[0] is not None:
        attempts.append({"name": "compatible_world_paths", "value": str(merged[0])})
        if merged[0] < value:
            value, trace = merged
            winner = "compatible_world_paths"
    ref = H.adopted_ref(instance)
    one = H.OneStep(ref, replace(H.GENEROUS, seconds=10))
    for name, policy in (("one_step_10s", one),
                         ("two_step_10s", H.TwoStep(ref, one, {"max_states": 200000, "timeout": 20}, seconds=10))):
        if value == target:
            break
        began = perf_counter()
        score, events = replay(instance, policy)
        attempts.append({"name": name, "value": None if score is None else str(score),
                         "seconds": perf_counter() - began})
        if score is not None and score < value:
            winner, value, trace = name, score, events
    if value < target:
        raise ValueError("Replayed policy violates certified lower bound")
    return {"name": instance.name, "target": str(target), "winner": winner, "upper": str(value),
            "worlds": trace, "attempts": attempts}


def run_certificate_supplement(run, workers):
    reference = run / "references_larger"
    rows = records(reference)
    subset = [(case, rows[case.name]) for case in cases("larger")
              if Fraction(rows[case.name]["replay"]["historical_upper"]) == Fraction(rows[case.name]["historical_L"])
              and rows[case.name]["certificate"] != "EXACT_BOUND_MATCH"]
    collect(run, "certificate_supplement", subset, rerun,
            [DOC / "analysis_protocol.json", ROOT / "scripts/icaps_closeout_certificates.py",
             (reference / "results.json").resolve()], workers)


def run_near_certificate_supplement(run, workers):
    reference = run / "references_larger"
    rows = records(reference)

    def needs_reconstruction(r):
        lo = Fraction(r["historical_L"])
        historical = Fraction(r["replay"]["historical_upper"])
        hi = Fraction(r["U_NA"])
        return 0 < historical - lo <= min(100, historical / 50) and hi - lo > min(100, hi / 50)

    subset = [(case, rows[case.name]) for case in cases("larger") if needs_reconstruction(rows[case.name])]
    collect(run, "near_certificate_supplement", subset, rerun,
            [DOC / "analysis_protocol.json", ROOT / "scripts/icaps_closeout_certificates.py",
             (reference / "results.json").resolve()], workers)
