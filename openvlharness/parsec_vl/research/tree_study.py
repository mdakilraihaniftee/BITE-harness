"""Frozen, resumable Phase 3 scheduling experiments."""

import argparse
import os
import platform
import tracemalloc
from collections import defaultdict
from dataclasses import replace
from fractions import Fraction as Q
from importlib.metadata import version
from math import inf
from pathlib import Path
from random import Random
from time import perf_counter

from .information_tree import nonanticipative
from .normalform_bottleneck import (
    certify_expected,
    expected,
    scan,
    sweep,
    threshold_groups,
    verify_sweep,
)
from .normalform_cases import survival
from .normalform_historical import load_archive, recognize, replay_original
from .normalform_model import decode, normalize, oracle, replay
from .normalform_reference import flexible_grid, physical_sat
from .normalform_study import make_fixed, tuple_compare, wire_json
from .progressive_closure import network, packages
from .progressive_model import decode as phase1_decode
from .progressive_oracle import prepare
from .progressive_reference import exhaustive
from .progressive_study import checkpoint, fingerprint, read, sha, write
from .tree_benchmarks import make_manifest
from .tree_certificate import certify, issue, pack, unpack, verify
from .tree_closure import solve as closure
from .tree_deadline import deadline, prepare_normalized, prepare_tree
from .tree_thresholds import grouped_thresholds, solve

DOC = Path("docs/icaps2027/progressive_phase3")
HERE = Path(__file__).resolve().parent
PHASE1 = Path("outputs/parsec_vl/icaps2027-progressive/phase1-20261203-r3")
PHASE2 = Path("outputs/parsec_vl/icaps2027-normalform/phase2-20261204-r7")
STAGES = (
    "development",
    "certificate_repair",
    "legacy_regression",
    "frontiers",
    "scalar_diagnostics",
    "fresh_benchmarks",
    "physical_reference",
    "certificate_falsification",
    "closure_compression",
    "scaling",
    "memory",
    "historical_certification",
    "historical_reconciliation",
    "workflows",
)


def material(g):
    return normalize(g), prepare_tree(g)


def coefficients(m, varied):
    return tuple(Q(3 * w) for w in range(m)), tuple(
        Q(1 + w % 3, 2) if varied else Q(1) for w in range(m)
    )


def equivalent(left, right):
    metrics = (
        "completion",
        "paid",
        "spend",
        "observable_terminal_completion",
        "expected_charge",
        "objective",
    )
    keys = (
        "status",
        "floor",
        "floors",
        "initial_paid",
        "permanent_extra",
        "objective",
        "scalar",
        "frontier",
    )
    for key in keys:
        if left.get(key) != right.get(key):
            raise ValueError(f"Tree and pairwise differ at {key}")
    if "selected" in left:
        a, b = left["selected"], right["selected"]
        if a["original_starts"] != b["original_starts"] or any(
            a["actual"][k] != b["actual"][k] for k in metrics
        ):
            raise ValueError("Greatest physical reconstruction disagrees")


def legacy(item):
    g = decode(item["instance"])
    n, t = material(g)
    s = prepare(n.residual)
    if (s.floors, n.release_observable) != (t.floors, t.normalized.release_observable):
        raise ValueError("Legacy physical floor mismatch")
    for varied in (False, True):
        a, b = coefficients(len(g.worlds), varied)
        if inf not in t.floors:
            assert threshold_groups(s, a, b) == grouped_thresholds(t, a, b)
    queries = []
    if inf not in t.floors:
        for shift in (-1, 0, 1, 3):
            D = tuple(x + shift for x in t.floors)
            pair = oracle(n, D)
            got = deadline(t, D)
            assert (pair["status"], pair.get("starts")) == (
                got["status"],
                got.get("starts"),
            )
            queries.append(got["status"])
    return [
        {
            "id": g.identity,
            "floors": t.floors,
            "release_public": n.release_observable,
            "threshold_comparisons": 2 if len(queries) else 0,
            "queries": queries,
            "node_count": len(t.normalized.tree.split),
        }
    ]


def archived_frontier(task):
    specimen, settings, archives = task
    g = decode(specimen)
    outcomes = []
    for setting in settings:
        graph = replace(g, budget=tuple(map(Q, setting["budget"])))
        t = prepare_tree(graph)
        for mode in ("affine_charge", "lex", "robust"):
            archived = archives[(setting["alpha"], mode)]
            source = setting["arms"][mode]["result"]
            a, b = tuple(map(Q, source["offset"])), tuple(map(Q, source["slope"]))
            out = solve(t, offset=a, slope=b, objective=mode, proof=True)
            checked = verify(
                graph, issue(t, result=out, objective=mode, offset=a, slope=b)
            )
            actual = wire_json(out["frontier"])
            # The archive preserves exact rationals as strings. Intermediate ints and
            # equal Fractions can have distinct encodings, so compare exact values.
            for x, y in zip(actual, archived["breakpoints"], strict=True):
                assert (
                    Q(x["scalar"]),
                    Q(x["charge"]),
                    tuple(map(Q, x["minimum_total_budget"])),
                ) == (
                    Q(y["scalar"]),
                    Q(y["charge"]),
                    tuple(map(Q, y["minimum_total_budget"])),
                )
                assert {
                    k: x[k] for k in ("affordable", "removed", "violated_cap_cells")
                } == {k: y[k] for k in ("affordable", "removed", "violated_cap_cells")}
            target = archived["objective"]
            target = (
                tuple(map(Q, target))
                if isinstance(target, list)
                else None
                if target is None
                else Q(target)
            )
            assert (out["status"], out.get("objective")) == (archived["status"], target)
            outcomes.append(
                {
                    "id": g.identity,
                    "alpha": setting["alpha"],
                    "mode": mode,
                    "status": out["status"],
                    "objective": out.get("objective"),
                    "groups": out["breakpoints"],
                    "removals": out["removed_acquisitions"],
                    "frontier": out["frontier"],
                    "verification": checked,
                }
            )
    return outcomes


def original_scalars(task):
    instance, settings = task
    old = phase1_decode(instance)
    results = []
    for record in settings:
        g = make_fixed(
            replace(old, semantics=record["variant"], penalty=record["lambda"])
        )
        t = prepare_tree(g)
        pair = normalize(g)
        values = {}
        for label, parameterized in (
            ("weighted_common", False),
            ("weighted_affine", True),
        ):
            a, b = coefficients(len(g.worlds), parameterized)
            if not parameterized:
                a = (0,) * len(b)
            candidate = solve(t, objective="affine_charge", offset=a, slope=b)
            (_, truth), tuples = tuple_compare(pair, g.penalty, a, b)
            assert candidate.get("objective") == truth
            values[label] = {
                "objective": truth,
                "status": candidate["status"],
                "tuples": tuples,
                "distinct_dates": candidate["breakpoints"],
                "removed_identities": candidate["removed_acquisitions"],
                "feasible_candidates": sum(
                    x["affordable"] for x in candidate["frontier"]
                ),
            }
        results.append(
            {
                "id": g.identity,
                "variant": record["variant"],
                "weight": record["lambda"],
                "comparisons": values,
            }
        )
    return results


def fresh(task):
    item, p = task
    g = decode(item["instance"])
    n, t = material(g)
    s = prepare(n.residual)
    tree = t.normalized.tree
    assert t.floors == s.floors
    a, b = coefficients(len(g.worlds), True)
    results = {}
    for mode, offset, slope in (
        ("robust", None, None),
        ("lex", None, None),
        ("affine_charge", a, b),
    ):
        out = solve(t, objective=mode, offset=offset, slope=slope, proof=True)
        equivalent(
            sweep(n, objective=mode, offset=offset, slope=slope, prepared=s), out
        )
        checked = verify(
            g, issue(t, result=out, objective=mode, offset=offset, slope=slope)
        )
        ref = None
        if mode != "lex":
            ref = physical_sat(
                n, objective=mode, offset=offset, slope=slope, seconds=p["cp_seconds"]
            )
            if ref["status"] == "OPTIMAL":
                assert (
                    out["status"] == "OPTIMAL" and ref["objective"] == out["objective"]
                )
            if ref["status"] == "INFEASIBLE":
                assert out["status"].startswith("INFEASIBLE")
        results[mode] = {
            "certificate": checked,
            "reference": ref,
            "status": out["status"],
            "objective": out.get("objective"),
            "frontier": out.get("frontier", []),
            "groups": out.get("breakpoints"),
            "removals": out.get("removed_acquisitions"),
            "selected": out.get("selected"),
        }
    return [
        {
            "id": g.identity,
            "family": item["family"],
            "worlds": len(g.worlds),
            "depth": max(tree.depth),
            "nodes": len(tree.split),
            "terminal_width": max(map(len, tree.members)),
            "max_degree": max(map(len, tree.children)),
            "incidences": sum(len(w.required) for w in n.residual.worlds),
            "observations": sum(map(len, n.observations)),
            "public": n.release_observable,
            "floors": t.floors,
            "results": results,
        }
    ]


def physical_reference(task):
    item, p = task
    g = decode(item["instance"])
    n, t = material(g)
    independent = flexible_grid(g, seconds=p["flex_seconds"], states=p["flex_states"])
    if independent["status"] != "EXACT_ON_GRID":
        return [{"id": g.identity, "grid": independent}]
    D = tuple(x + 2 for x in independent["metrics"]["completion"])
    truth = exhaustive(n.residual, D, maximum=p["exhaustive_states"])
    pair = oracle(n, D)
    other = oracle(n, D, method="propagation")
    newest = deadline(t, D, proof=True)
    assert pair["starts"] == other["starts"] == newest["starts"]
    if truth["status"] == "EXACT":
        assert truth["greatest"] == newest["starts"]
    return [
        {
            "id": g.identity,
            "grid": independent,
            "enumeration": truth,
            "deadlines": D,
            "greatest": newest["starts"],
            "paid": newest["paid"],
        }
    ]


def falsification(task):
    k, item = task
    g = decode(item["instance"])
    n, t = material(g)
    tree = t.normalized.tree
    s = prepare(n.residual)
    rng = Random(7001 + k)
    size = len(g.worlds)
    width = len(g.operations)
    splits = sorted({d for row in s.separation for d in row if d != inf})
    mode = k % 6
    table = [[inf] * width for _ in range(size)]
    if mode == 1:
        table = [[q + k % 2 for q in range(width)] for _ in range(size)]
    elif mode in (2, 3) and splits:
        when = splits[k % len(splits)]
        world = k % size
        node = tree.active(world, when)
        active = tree.members[node] or tree.order[slice(*tree.interval[node])]
        for v in active:
            table[v][k % width] = when + (0 if mode == 2 else -Q(1, 100))
    elif mode in (4, 5):
        for v in range(size):
            table[v][k % width] = rng.choice([inf, 0, 1, 3, Q(1, 2)])
    actual = nonanticipative(tree, table)
    pair = all(
        a == b or min(a, b) >= s.separation[w][v]
        for w in range(size)
        for v in range(w)
        for a, b in zip(table[w], table[v])
    )
    assert pair == actual
    return [
        {
            "trial": k,
            "id": g.identity,
            "mode": mode,
            "tree": actual,
            "pairwise": pair,
            "table": table,
        }
    ]


def certificate_repair(_):
    from copy import deepcopy

    g = survival()
    n = normalize(g)
    correct = sweep(n)
    starts = ((0, 10, inf), (0, inf, 10))
    older = correct | {
        "objective": 20,
        "scalar": 20,
        "selected": correct["selected"]
        | {"original_starts": starts, "actual": replay(g, starts)},
    }
    assert (
        verify_sweep(n, older, comprehensive=False)
        == "FEASIBILITY_AND_OBJECTIVE_VERIFIED"
    )
    loose = normalize(replace(g, budget=None))
    good = expected(loose)
    case = good | {"objective": 99, "lower": 99, "starts": ((0, 0, 0), (0, 0, 0))}
    for name, checker, args in (
        ("weak_sweep", verify_sweep, (n, older)),
        ("expected_outer", certify_expected, (loose, case)),
    ):
        try:
            checker(*args)
        except ValueError as error:
            yield_row = {
                "control": name,
                "disposition": "REJECTED",
                "reason": str(error),
            }
        else:
            raise ValueError("Accepted a false optimum")
        yield yield_row

    # Each mutation changes mathematical content even with the original digest present.
    q = unpack(pack(certify(g)))

    def set_at(path, value):
        def mutation(c):
            target = c
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value

        return mutation

    mutations = {
        "original_identity": set_at(("binding", "original_sha256"), "bad"),
        "normalized_identity": set_at(("binding", "normalized_sha256"), "bad"),
        "offset": set_at(("objective_contract", "offset"), (1, 0)),
        "slope": set_at(("objective_contract", "slope"), (0, 1)),
        "charge_weight": lambda c: c.update(result=c["result"] | {"objective": Q(999)}),
        "backbone_start": set_at(("backbone_starts",), ()),
        "backbone_finish": set_at(("backbone_finishes",), ()),
        "missing_observation": set_at(("observations",), ()),
        "survival": set_at(("tree",), q["tree"][:1] + ((2, inf, inf),) + q["tree"][2:]),
        "terminal_mapping": set_at(
            ("tree",), q["tree"][:4] + ((0, 0),) + q["tree"][5:]
        ),
        "tail": set_at(("tails",), ((None, None), (None, None))),
        "release_recurrence": set_at(("release_recurrences",), ()),
        "accumulator": set_at(("result", "selected", "forcing"), ()),
        "inherited": set_at(("result", "selected", "inherited"), ()),
        "missing_removal": set_at(("result", "frontier"), q["result"]["frontier"][:-1]),
        "duplicate_removal": set_at(
            ("result", "frontier"),
            (*q["result"]["frontier"], q["result"]["frontier"][-1]),
        ),
        "permanent": set_at(("result", "permanent_extra"), ((0,), ())),
        "paid": set_at(("result", "initial_paid"), ()),
        "charge_update": set_at(("result", "frontier", 0, "charge"), Q(99)),
        "frontier_coordinate": set_at(
            ("result", "frontier", 0, "minimum_total_budget"), (999,)
        ),
        "incorrect_value": set_at(("result", "objective"), 20),
        "invalid_original_start": set_at(
            ("result", "selected", "original_starts"), ((0, 0, 0), (0, 0, 0))
        ),
        "invalid_lower_claim": set_at(("result", "scalar"), 20),
        "capacity": set_at(("binding", "capacity"), "RELAXED"),
        "scope": set_at(("version",), "old"),
        "counterfeit_consistent_tree": lambda c: c.update(
            tree=q["tree"][:1] + ((2, inf, inf),) + q["tree"][2:],
            result=c["result"] | {"floors": (12, 12)},
        ),
        "probability": lambda c: None,
        "budget": lambda c: None,
    }
    for key, mutate in mutations.items():
        forged = deepcopy(q)
        target = g
        if key == "probability":
            target = replace(g, worlds=(replace(g.worlds[0], mass=2), g.worlds[1]))
        elif key == "budget":
            target = replace(g, budget=(3,))
        mutate(forged)
        try:
            verify(target, forged)
        except ValueError as error:
            yield {"control": key, "disposition": "REJECTED", "reason": str(error)}
        else:
            raise ValueError(f"Verifier accepted {key}")


def repairs(task):
    return list(certificate_repair(task))


def closure_case(item):
    g = replace(decode(item["instance"]), budget=None)
    n, t = material(g)
    result = closure(t)
    old = expected(n)
    base = network(packages(prepare(n.residual)))
    assert result["lower"] == old["objective"]
    return [
        {
            "id": g.identity,
            "family": item["family"],
            "tree": result,
            "legacy_nodes": base[2],
            "legacy_arcs": len(base[3]),
            "paid_match": result["actual"]["paid"] == old["metrics"]["paid"],
        }
    ]


def measure(fn, *args, **kwargs):
    start = perf_counter()
    value = fn(*args, **kwargs)
    return value, perf_counter() - start


def scaling(task):
    item, p = task
    g = decode(item["instance"])
    m, n = len(g.worlds), item["jobs"]
    output = []
    for rep in range(p["scaling_repetitions"]):
        trial = {
            "id": g.identity,
            "family": item["family"],
            "worlds": m,
            "jobs": n,
            "iteration": rep,
        }
        first = rep % 2 == 0
        dense = m * m * n <= p["pairwise_cells"]
        if dense and not first:
            pair, trial["pairwise_normalization_s"] = measure(normalize, g)
        compact, trial["tree_normalization_s"] = measure(normalize, g, compact=True)
        t, trial["tree_floors_s"] = measure(prepare_normalized, compact)
        if dense and first:
            pair, trial["pairwise_normalization_s"] = measure(normalize, g)
        if dense:
            prepared, trial["pairwise_preparation_s"] = measure(prepare, pair.residual)
        for arm in ("common", "affine") if item["affine"] else ("common",):
            a, b = coefficients(m, arm == "affine")
            args = {"objective": "affine_charge", "offset": a, "slope": b}
            if dense and not first:
                old, pair_time = measure(sweep, pair, prepared=prepared, **args)
            r, total = measure(solve, t, proof=True, **args)
            c, seal = measure(issue, t, result=r, **args)
            v, check = measure(verify, g, c)
            record = {
                "status": r["status"],
                "objective": r.get("objective"),
                "tree_sweep_s": total,
                "proof_construction_s": seal,
                "verification_s": check,
                "verification": v,
                "timings": r.get("timings"),
                "output_groups": r.get("breakpoints"),
                "removal_cells": r.get("removed_acquisitions"),
                "tree_verified_total_s": trial["tree_normalization_s"]
                + trial["tree_floors_s"]
                + total
                + seal
                + check,
            }
            fixed, fixed_s = measure(solve, t, frontier=False, **args)
            assert fixed.get("objective") == r.get("objective")
            record["tree_fixed_cap_s"] = fixed_s
            if dense:
                if first:
                    old, pair_time = measure(sweep, pair, prepared=prepared, **args)
                equivalent(old, r)
                record["pairwise_frontier_s"] = pair_time
                started = perf_counter()
                sparse = threshold_groups(prepared, a, b)
                record["sparse_requiring_threshold_s"] = perf_counter() - started
                assert sparse == grouped_thresholds(t, a, b)
            else:
                record["pairwise_status"] = "PROSPECTIVE_DENSE_SCOPE_LIMIT"
            if m <= 16 and rep == 0:
                scan_result, seconds = measure(scan, pair, a, b)
                assert scan_result.get("objective") == r.get("objective")
                record["propagated_scalar_s"] = seconds
            if rep == 0 and m * m * n <= p["cp_cells"]:
                ref, elapsed = measure(
                    physical_sat, pair, seconds=p["cp_seconds"], **args
                )
                if ref["status"] == "OPTIMAL":
                    assert r.get("objective") == ref["objective"]
                record["physical_reference"] = {
                    "status": ref["status"],
                    "seconds": elapsed,
                }
            trial[arm] = record
        trial.update(
            {
                "nodes": len(compact.tree.split),
                "jump_entries": sum(map(len, compact.tree.jumps)),
                "terminal_members": sum(map(len, compact.tree.members)),
                "maximum_depth": max(compact.tree.depth),
                "residual_incidences": sum(
                    len(w.required) for w in compact.residual.worlds
                ),
            }
        )
        output.append(trial)
    return output


def memory(task):
    item, _ = task
    g = decode(item["instance"])
    output = {}
    for route in ("tree", "pairwise"):
        tracemalloc.start()
        try:
            normalized = normalize(g, compact=route == "tree")
            if route == "tree":
                result = solve(prepare_normalized(normalized))
            else:
                result = sweep(normalized)
            _, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        output[route] = {
            "peak_python_bytes": peak,
            "objective": result.get("objective"),
            "status": result["status"],
        }
    assert output["tree"]["objective"] == output["pairwise"]["objective"]
    return [
        {
            "id": g.identity,
            "worlds": len(g.worlds),
            "family": item["family"],
            "methods": output,
        }
    ]


def historical(task):
    original, population, prior, repair = task
    g, checks, _, negative = recognize(original)
    assert all(checks.values()) and checks == prior["checks"]
    n = normalize(g, relax_capacity=True)
    r = expected(n)
    proved = certify_expected(n, r)
    target = Q(prior["normalized_lower"])
    assert proved["original_objective"] == target
    row = {
        "id": original.name,
        "population": population,
        "lower": target,
        "permitted_negative": bool(negative),
        "checks": checks,
        "disposition": "VALID_ORIGINAL_LOWER_BOUND",
        "proof": proved["disposition"],
    }
    evidence = prior.get("replay")
    if repair is not None and repair["group"] == "positive":
        assert evidence is None
        evidence = repair["arms"]["restricted"]["replay"]
    if evidence is not None:
        table = tuple(
            tuple(inf if x is None else Q(x) for x in values)
            for values in evidence["starts"]
        )
        actual = replay_original(original, g, table)
        assert actual["objective"] == target
        row |= {
            "disposition": "DIRECT_CERTIFICATE"
            if repair is None
            else "REPAIRED_CERTIFICATE",
            "replay": actual,
        }
    if repair is not None:
        row["repair_control"] = repair["group"]
    return [row]


def workflow(row):
    g = decode(row["instance"])
    proof = certify(g, relax_capacity=not g.ample())
    result = verify(g, proof)
    assert result["objective"] == Q(row["normalized"]["robust"])
    return [row | {"tree_certificate": result}]


def source_identity():
    files = sorted(
        {
            *HERE.glob("tree_*.py"),
            HERE / "information_tree.py",
            *HERE.glob("normalform_*.py"),
            *HERE.glob("progressive_*.py"),
            HERE / "gated_tail_closure.py",
            HERE / "reference.py",
            HERE / "matched_reference.py",
        }
    )
    return {p.name: sha(p) for p in files}


def inputs(stage, manifest, p, prior, phase1):
    frozen = read(prior / "generation_manifest.json")
    if stage in (
        "fresh_benchmarks",
        "development",
        "physical_reference",
        "closure_compression",
        "scaling",
        "memory",
    ):
        group, worker = {
            "fresh_benchmarks": ("fresh", fresh),
            "development": ("development", fresh),
            "physical_reference": ("tiny", physical_reference),
            "closure_compression": ("fresh", closure_case),
            "scaling": ("scaling", scaling),
            "memory": ("scaling", memory),
        }[stage]
        items = manifest[group]
        if stage == "closure_compression":
            return items[::4], worker
        if stage == "memory":
            items = [x for x in items if x["worlds"] in (64, 256)]
        return [(x, p) for x in items], worker
    if stage == "legacy_regression":
        return [
            x
            for key in ("fresh_benchmarks", "normalization", "scaling")
            for x in frozen[key]
            if x["instance"] is not None
            and x["factors"].get("family") not in ("capacity", "unsupported")
        ], legacy
    if stage == "frontiers":
        prior_results = defaultdict(list)
        for r in read(prior / "fresh_benchmarks/results.json")["rows"]:
            if "arms" in r:
                prior_results[r["id"]].append(r)
        archives = defaultdict(dict)
        for r in read(prior / "frontier/results.json")["rows"]:
            archives[r["id"]][r["alpha"], r["arm"]] = r
        return [
            (x["instance"], prior_results[y], archives[y])
            for x in frozen["fresh_benchmarks"]
            if x["instance"] is not None
            and (y := x["instance"]["identity"]) in archives
        ], archived_frontier
    if stage == "scalar_diagnostics":
        settings = defaultdict(list)
        for row in read(prior / "phase1_regression/results.json")["rows"]:
            settings[row["id"]].append(row)
        return [
            (x["instance"], settings[x["instance"]["identity"]])
            for key in ("main", "stress")
            for x in read(phase1 / "generation_manifest.json")[key]
        ], original_scalars
    if stage == "certificate_falsification":
        return [
            (i, manifest["fresh"][i % len(manifest["fresh"])])
            for i in range(p["falsification_trials"])
        ], falsification
    if stage == "certificate_repair":
        return [None], repairs
    if stage == "historical_certification":
        archived, _ = load_archive()
        repairs_by_id = {
            r["id"]: r for r in read(prior / "capacity_repair/results.json")["rows"]
        }
        return [
            (archived[r["id"]][0], r["population"], r, repairs_by_id.get(r["id"]))
            for r in read(prior / "historical/results.json")["rows"]
        ], historical
    if stage == "workflows":
        return read(prior / "workflows/results.json")["rows"], workflow
    raise ValueError(stage)


def stage_run(stage, out, protocol, prior=PHASE2, phase1=PHASE1):
    p = read(protocol)
    identity = {
        "source": source_identity(),
        "protocol": fingerprint(p),
        "python": platform.python_version(),
        "ortools": version("ortools"),
    }
    if identity["ortools"] != p["integer_version"]:
        raise ValueError("The pinned independent solver is required")
    if stage == "freeze":
        if (out / "source_identity.json").exists() and read(
            out / "source_identity.json"
        ) != identity:
            raise ValueError("Source identity mismatch - use a new evidence run")
        manifest = wire_json(make_manifest(p))
        write(out / "benchmark_manifest.json", manifest)
        write(out / "source_identity.json", identity)
        write(out / "protocol.json", p)
        write(
            out / "preregistration.json",
            {
                "protocol_sha256": sha(out / "protocol.json"),
                "prior_phase2": sha(prior / "delivery/SHA256SUMS"),
                "source": identity,
                "manifest": sha(out / "benchmark_manifest.json"),
                "hypotheses": [
                    "exact tree equivalence",
                    "tree memory advantage on dense support",
                    "no universal wall time advantage",
                    "local certificate completeness",
                ],
            },
        )
        write(
            out / "environment.json",
            {
                "python": identity["python"],
                "ortools": identity["ortools"],
                "platform": platform.platform(),
                "cpus": len(os.sched_getaffinity(0)),
                "workers": p["workers"],
                "solver_threads": 1,
            },
        )
        for name in ("benchmark_manifest.json", "preregistration.json"):
            (out / (name + ".sha256")).write_text(f"{sha(out / name)}  {name}\n")
        print("Frozen", [(k, len(x)) for k, x in manifest.items()], flush=True)
        return
    if (
        read(out / "source_identity.json") != identity
        or sha(out / "benchmark_manifest.json")
        != read(out / "preregistration.json")["manifest"]
    ):
        raise ValueError("Frozen phase identity mismatch")
    run_id = fingerprint(
        identity
        | {
            "stage": stage,
            "manifest": sha(out / "benchmark_manifest.json"),
            "prior": sha(prior / "delivery/SHA256SUMS"),
        }
    )
    if stage == "historical_reconciliation":
        rows = read(out / "historical_certification/results.json")["rows"]
        content = {
            "source": "Phase 2 r7 retained graphs and certified IDs",
            "status": "RECONSTRUCTED",
            "limitations": [
                "Phase 1 and Phase 2 independent diagnostic archives and reviewer memo unavailable",
                "Cannot identify earlier successful 71 or positive 13 exactly from supplied files",
            ],
            "planner_reported_counts": {
                "prior_normals": 300,
                "direct_of_71": 63,
                "repaired_of_71": 8,
                "positive_controls": 13,
                "negative_controls": 49,
            },
            "rows": rows,
        }
        write(out / stage / "results.json", content)
        return
    work, fn = inputs(stage, read(out / "benchmark_manifest.json"), p, prior, phase1)
    results = checkpoint(out, stage, work, fn, p, run_id)
    print(stage, len(results["rows"]), f"{results['wall_seconds']:.3f}s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", *STAGES))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, default=DOC / "protocol.json")
    a = parser.parse_args()
    stage_run(a.stage, a.out, a.protocol)


if __name__ == "__main__":
    main()
