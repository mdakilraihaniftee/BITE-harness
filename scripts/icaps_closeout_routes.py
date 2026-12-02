#!/usr/bin/env python3
"""Sequential route-aware evaluation under the exact recovery filter."""

from functools import cache
from itertools import product
from statistics import mean, median
from time import perf_counter

from icaps_closeout import ROOT, collect
from openvlharness.parsec_vl.research.experiments import save
from openvlharness.parsec_vl.research.recovery import Exact, Model, Operational, verify
from openvlharness.parsec_vl.research.recovery_study import LIMITS, instances, opportunity


class RoutePolicy:
    """Rank affordable complete fulfillment routes with dependency closure.

    For each observable decision, evaluate every filtered next action under
    the supported worlds and their declared weights. Score routes per world
    only as a forecast after the same common first action.
    """

    def __init__(self, operational):
        self.op = operational
        self.m = operational.m

    @cache
    def dependency_sets(self, need, have, world):
        if not need:
            return (have,)
        i = min(need)
        remaining = need - {i}
        if i in have:
            return self.dependency_sets(remaining, have, world)
        if not self.m.good(i, world):
            return ()
        sets = []
        for alt in self.m.inst.ops[i].requires_any:
            sets.extend(self.dependency_sets(remaining | set(alt), have | {i}, world))
        return tuple(set(sets))

    @cache
    def reachable(self, paid, remaining, world):
        done = set(paid)
        while pending := remaining - done:
            ready = {i for i in pending if self.m.legal(i, done, (world,))}
            if not ready:
                return False
            done.update(ready)
        return True

    @cache
    def route_values(self, paid, world, mode):
        reqs = self.m.inst.worlds[world].requirements
        have = frozenset(i for i in paid if self.m.good(i, world))
        best = float("inf")
        for selected in product(*reqs):
            need = frozenset(i for route in selected for i in route)
            for expanded in self.dependency_sets(need, have, world):
                if not self.m.affordable(paid | expanded) or not self.reachable(paid, expanded, world):
                    continue
                added = expanded - paid
                score = sum(self.local_cost(i, mode) for i in added)
                best = min(best, score)
        return best

    def local_cost(self, i, mode):
        op = self.m.inst.ops[i]
        return {"cheapest": op.cost, "fastest": op.duration, "combined": self.op.step(i)}[mode]

    def choose(self, mode, paid, support):
        options = self.op.candidates(paid, support)
        if not options:
            return None

        def projected(i):
            forecast = sum(self.m.inst.worlds[w].weight * self.route_values(paid | {i}, w, mode) for w in support)
            return self.local_cost(i, mode) + forecast / self.op.weight(support), self.op.step(i), i

        return min(options, key=projected)


def route_case(args):
    (instance,) = args
    start = perf_counter()
    solver = Exact(instance, **LIMITS)
    status, cert = solver.solve()
    viability_seconds = perf_counter() - start
    if status != "FEASIBLE":
        return {"name": instance.name, "status": status, "viability_seconds": viability_seconds}
    began = perf_counter()
    check = verify(instance, (), Model(instance).root_support(), cert)[0]
    verify_seconds = perf_counter() - began
    if not check:
        raise ValueError("Invalid recovery certificate")
    original = opportunity(instance)
    out = {}
    for mode in ("cheapest", "fastest", "combined"):
        began = perf_counter()
        op = Operational(instance, **LIMITS)
        route = RoutePolicy(op)
        first = route.choose(mode, frozenset(), op.m.root_support())
        value = op.evaluate(lambda paid, support: route.choose(mode, paid, support))
        out[mode] = {"objective": value, "seconds": perf_counter() - began, "root_action": first,
                     "regret": (value - original["optimum"]) / original["optimum"]
                     if value is not None and original["optimum"] else None}
    return {"name": instance.name, "status": status, "viability_seconds": viability_seconds,
            "verify_seconds": verify_seconds, "historical_policy_replay": original, "routes": out,
            "factors": {"operations": len(instance.ops), "support": len(instance.worlds),
                        "routes": sum(len(r) for w in instance.worlds for r in w.requirements)}}


def run_routes(run, workers):
    rows = collect(run, "supplementary_route_study", [(i,) for i in instances("heldout")], route_case,
                   [ROOT / "scripts/icaps_closeout_routes.py"], workers)
    feasible = [r for r in rows if r.get("historical_policy_replay", {}).get("optimum") is not None]
    summary = {"n": len(rows), "exact_comparisons": len(feasible)}
    for mode in ("cheapest", "fastest", "combined"):
        entries = [r["routes"][mode] for r in feasible]
        regrets = [r["regret"] for r in entries if r["regret"] is not None]
        summary[mode] = {"robust": len(regrets), "mean_regret": mean(regrets), "median_regret": median(regrets),
                         "mean_seconds": mean(r["seconds"] for r in entries),
                         "greedy_mean_regret": mean((r["historical_policy_replay"][mode]
                                                     - r["historical_policy_replay"]["optimum"])
                                                    / r["historical_policy_replay"]["optimum"] for r in feasible)}
    summary["computation_medians_seconds"] = {
        "full_viability": median(r["viability_seconds"] for r in feasible),
        "operation_optimum": median(r["historical_policy_replay"]["optimum_seconds"] for r in feasible),
        "certificate_replay": median(r["verify_seconds"] for r in feasible)}
    save(run / "supplementary_route_study/summary.json", summary)
