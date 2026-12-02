#!/usr/bin/env python3
"""Track D conformance, information closure, and route-aware comparison."""

from collections import Counter
from dataclasses import asdict
from itertools import product
from time import perf_counter

from icaps_closeout import ROOT, TRACK_D, collect, records
from openvlharness.parsec_vl.research.experiments import save
from openvlharness.parsec_vl.research.recovery import Exact, Model, Operational, verify
from openvlharness.parsec_vl.research.recovery_study import LIMITS, instances

FOUND = "INFORMATION_CLOSED_WITNESS_FOUND"
NONE = "PROVEN_NO_WITNESS_IN_DEFINED_CLASS"


def closure(instance, paid, support, probes):
    """Exhaust the defined prefix class that executes all designated probes.

    Because prerequisites are positive and cost depends on identities, any
    common ready probe can be placed first. Completing the whole declared set
    is required; no claim is made about an arbitrary adaptive probe prefix.
    Afterward one shared strong continuation is required in each revealed
    observation class, including classes containing multiple worlds.
    """
    m = Model(instance)
    if m.state_error(paid, support):
        return {"status": "NOT_APPLICABLE", "reason": "invalid completed state"}
    have, order = set(paid), []
    pending = set(probes) - have
    if not m.affordable(have | pending):
        return {"status": NONE, "reason": "declared prefix exceeds a budget coordinate"}
    while pending:
        possible = [i for i in pending if any(
            all(d in have and all(m.good(d, w) for w in support) for d in alt)
            for alt in instance.ops[i].requires_any)]
        if not possible:
            return {"status": NONE, "reason": "declared probe order has no common eligible continuation"}
        i = min(possible)
        order.append(i)
        have.add(i)
        pending.remove(i)
    witnesses = {}
    statuses = {}
    solver = Exact(instance, persistent=True, **LIMITS)
    for part in m.split(support, tuple(order)).values():
        statuses[part], witnesses[part] = solver.solve(have, part)
    if any(status == "INFEASIBLE" for status in statuses.values()):
        return {"status": NONE, "reason": "some observable prefix outcome lacks robust recovery", "prefix": order}
    if any(status != "FEASIBLE" for status in statuses.values()):
        return {"status": "UNKNOWN", "reason": "branch viability unresolved", "prefix": order}

    def tree(offset, group):
        if offset == len(order):
            return witnesses[group]
        i = order[offset]
        return {"action": i, "support": list(group),
                "children": {k[0]: tree(offset + 1, branch) for k, branch in m.split(group, (i,)).items()}}

    cert = tree(0, tuple(support))
    ok, why, _, _ = verify(instance, paid, support, cert)
    if not ok:
        raise ValueError(why)
    return {"status": FOUND, "reason": "verified common prefix and every branch continuation",
            "prefix": order, "certificate": cert}


def closure_case(args):
    inst, row = args
    m = Model(inst)
    probes = [i for i, op in enumerate(inst.ops) if op.name.startswith("q")]
    cache = {}

    def check(paid, support):
        key = tuple(sorted(paid)), tuple(support)
        if key not in cache:
            cache[key] = closure(inst, *key, probes)
        return cache[key]

    queries = []
    for seq_no, seq in enumerate(row["sequences"]):
        for q in seq["queries"]:
            paid, support, batch = frozenset(q["paid_ids"]), tuple(q["support_ids"]), tuple(q["batch"])
            current = check(paid, support)
            new = paid | set(batch)
            successors = []
            if m.affordable(new) and all(m.legal(i, paid, support) for i in batch):
                successors = [{"support": part, **check(new, part)} for part in m.split(support, batch).values()]
            queries.append({"sequence": seq_no, "step": q["step"], "paid": sorted(paid), "support": support, "batch": batch,
                            "before_status": current["status"], "after": successors, "exact": q["exact"],
                            "per_world": q["per_world"]})
    return {"name": inst.name, "instance": asdict(inst), "root": check((), m.root_support()), "queries": queries}


def compare(run):
    result = {}
    label_keys = ("exact", "incremental", "reuse", "repair", "hybrid", "hard", "fixed_route", "conservative", "per_world")
    for tier in ("analytical", "heldout"):
        old, new = (records(base / tier) for base in (TRACK_D, run / "recovery"))
        if old.keys() != new.keys():
            raise ValueError("Historic and regenerated Track D identities differ")
        changed, queries = [], 0
        for name, record in new.items():
            prior = old[name]
            if tier == "analytical":
                keys = ("exact", "per_world", "enumerated", "certificate_verified")
                if any(record[k] != prior[k] for k in keys):
                    changed.append({"name": name, "field": "analytical_result"})
                continue
            for key in ("optimum", "fixed_route", "cheapest", "fastest", "combined", "rollout1", "rollout2"):
                if record["opportunity"].get(key) != prior["opportunity"].get(key):
                    changed.append({"name": name, "field": key})
            for seq, previous in zip(record["sequences"], prior["sequences"], strict=True):
                for query, original in zip(seq["queries"], previous["queries"], strict=True):
                    queries += 1
                    keys = ("step", "batch", "paid", "support", *label_keys)
                    if any(query[k] != original[k] for k in keys):
                        changed.append({"name": name, "field": "query", "batch": query["batch"]})
        result[tier] = {"instances": len(new), "queries": queries, "changes": changed}
    return result


def run_closure(run, workers):
    rec = run / "recovery/heldout"
    data = records(rec)
    rows = collect(run, "information_closure", [(i, data[i.name]) for i in instances("heldout")], closure_case,
                   [ROOT / "scripts/icaps_closeout_recovery.py", rec.resolve() / "results.json"], workers)
    cases = [{"name": r["name"], "instance": r["instance"], "query": q}
             for r in rows for q in r["queries"] if q["per_world"] and q["exact"] == "PROVEN_INADMISSIBLE"]
    result = {"roots": dict(Counter(r["root"]["status"] for r in rows)),
              "post_proposal_branches": dict(Counter(a["status"] for r in rows for q in r["queries"] for a in q["after"])),
              "queries": sum(len(r["queries"]) for r in rows), "false_safe": cases, "conformance": compare(run)}
    save(run / "information_closure/summary.json", result)
