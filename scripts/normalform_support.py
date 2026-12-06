"""Trace-grounded controls and independent boundary constructions."""

import json
from dataclasses import replace
from fractions import Fraction as Q
from pathlib import Path

from openvlharness.parsec_vl.research.normalform_bottleneck import (
    critical_budgets,
    expected,
    sweep,
)
from openvlharness.parsec_vl.research.normalform_cases import contention, survival
from openvlharness.parsec_vl.research.normalform_model import (
    BackboneModel,
    normalize,
    record,
    replay,
)
from openvlharness.parsec_vl.research.normalform_model import Operation as O
from openvlharness.parsec_vl.research.normalform_model import World as W
from openvlharness.parsec_vl.research.normalform_reference import (
    flexible_grid,
    physical_sat,
)
from openvlharness.parsec_vl.research.normalform_study import (
    make_fixed,
    read,
    sha,
    wire_json,
    write,
)
from openvlharness.parsec_vl.research.progressive_benchmarks import four_world

FIXTURE = Path("outputs/parsec_vl/verification/20261204T040456Z_1mg70f1c/fixture/runs")
TRACE_IDS = (
    "advisor_parallel_0",
    "advisor_sequential_0",
    "advisor_adopted_0",
    "advisor_sequential_1",
    "advisor_four_workers_0",
)


def result(n):
    a, b = expected(n), sweep(n, objective="robust")
    return {
        "expected": a.get("objective"),
        "robust": b.get("objective"),
        "metrics": a.get("metrics"),
        "expected_status": a["status"],
        "robust_status": b["status"],
    }


def benchmark_cases():
    g = survival()
    strict = replace(
        g,
        identity="strict-critical-caps",
        worlds=(
            replace(g.worlds[0], durations=(1, 2, 1), releases=(0, 0, 5)),
            replace(
                g.worlds[1],
                durations=(1, 2, 1),
                releases=(0, 0, 5),
                outcomes=("other", "ok", "ok"),
            ),
        ),
    )
    hidden = BackboneModel(
        "hidden-availability",
        (O("tail", (1,)),),
        (
            W(1, frozenset({0}), (1,), ("ok",), (0,)),
            W(1, frozenset({0}), (1,), ("ok",), (3,)),
        ),
        frozenset(),
        (1,),
    )
    dominated = replace(
        hidden,
        identity="hidden-but-dominated",
        backbone=frozenset({1}),
        operations=(*hidden.operations, O("long-common", (1,))),
        worlds=tuple(
            W(w.mass, frozenset({0, 1}), (1, 10), ("ok", "ok"), (*w.releases, 0))
            for w in hidden.worlds
        ),
        budget=(2,),
    )
    public = replace(hidden, identity="observable-availability", public_releases=True)
    return (
        strict,
        hidden,
        dominated,
        public,
        replace(g, identity="charge-gap", penalty=Q(3), budget=(3,)),
    )


def c_c():
    """Exact integer event enumeration in a deliberately unsupported control."""
    # Four equally likely states. P (1 tick) gates X to group 0 once known.
    # X (1 tick, release 1) returns full identity. Q (3 ticks) returns full
    # identity. The cap allows only one of four terminal jobs (3 ticks).
    modes = {}
    for first in range(4):
        best = None
        for start_q in range(4):
            for start_x in range(1, 5):
                available = tuple(
                    start_x + 1 if start_x < first + 1 or w < 2 else 100
                    for w in range(4)
                )
                ends = tuple(3 + min(a, start_q + 3) for a in available)
                score = (Q(sum(ends), 4), max(ends), first, start_q, start_x)
                if best is None or score < best:
                    best = score
        modes[first] = best
    return {
        "id": "guard-disabled-informative-work",
        "timed_exact_earliest": modes[0],
        "timed_exact_flexible": min(modes.values()),
        "grid": modes,
        "lower_bound": "Earliest P disallows X in group 1, forcing Q to time 3. Group 0 cannot learn full identity before time 2.",
    }


def boundary():
    rows = []
    for g in benchmark_cases():
        pi = normalize(g, information="perfect")
        n = normalize(g)
        data = {
            "id": g.identity,
            "instance": record(g),
            "progressive": result(n),
            "perfect": result(pi),
            "budget": critical_budgets(g),
            "independent": physical_sat(n, objective="expected"),
        }
        if g.identity == "charge-gap":
            data["weighted"] = sweep(n, objective="affine_charge")["objective"]
            data["weighted_perfect"] = sweep(pi, objective="affine_charge")["objective"]
        rows.append(data)
    assert rows[0]["budget"]["critical"] == {
        "expected": (3,),
        "robust": (2,),
        "affine": (2,),
    }
    assert rows[1]["progressive"]["expected"] == 4 and rows[1]["perfect"][
        "expected"
    ] == Q(5, 2)
    assert rows[2]["progressive"]["expected"] == rows[2]["perfect"]["expected"] == 10
    assert not rows[2]["budget"]["release_observable"]
    assert rows[3]["budget"]["release_observable"]
    assert rows[4]["weighted"] > rows[4]["weighted_perfect"]
    for i in range(3):
        g = contention(i)
        relaxed = normalize(g, relax_capacity=True)
        rows.append(
            {
                "id": g.identity,
                "flexible": flexible_grid(g),
                "early": flexible_grid(g, fixed_backbone=relaxed.backbone_starts),
                "relaxed": result(relaxed),
            }
        )
    table = []
    for b in range(3, 7):
        g = make_fixed(replace(four_world(), budget=(b,)))
        table.append(
            {
                "budget": b,
                **{
                    mode: result(normalize(g, information=mode))
                    for mode in ("final", "progressive", "perfect")
                },
            }
        )
    assert [row["progressive"]["expected"] for row in table] == [200, 150, 125, 100]
    rows.append({"id": "four-world-Phase1", "values": table})
    rows.append(c_c())
    rows.extend(
        (
            {
                "id": "optional-sensing",
                "proof": "Two equally likely goals, each duration 10 and charge 1. At cap 3, dispatch both at time 0, giving objective 12 with lambda 1. A one-tick optional revealing probe with charge 2 gives charge at least 3 and objective at least 13 even if overlapped. At cap 2, the same probe is inadmissible with any required terminal job.",
                "without_probe": 12,
                "best_with_probe_lower": 13,
            },
            {
                "id": "start-dependent-information",
                "proof": "Two equally likely branch jobs of duration 3. Mandatory probe duration 1 and cap only allows one branch. A probe started before 1 always says common; one started at 1 reveals identity. Earliest execution has no finite policy; waiting gives each completion 5.",
                "earliest": "INFEASIBLE",
                "delayed": 5,
            },
        )
    )
    return rows


def trace_rows():
    rows = []
    for idx, name in enumerate(TRACE_IDS):
        path = FIXTURE / name / "events.jsonl"
        with path.open() as file:
            raw = [json.loads(line) for line in file]
        used = [
            e
            for e in raw
            if e["event_type"] == "SCHEDULER_TASK_FINISHED"
            and e["payload"].get("status") == "COMPLETED"
        ]
        used = used[:4]
        if len(used) < 4:
            raise ValueError(
                f"Fixture has insufficient completed real scheduler transitions: {name}"
            )
        identity = {e["payload"]["task_id"]: i for i, e in enumerate(used)}
        encoded = []
        for i, e in enumerate(used):
            p = e["payload"]
            start = p.get("backend_start_time") or p["start_time"]
            end = p.get("backend_finish_time") or p["finish_time"]
            encoded.append(
                {
                    "event": e["sequence"],
                    "tool": e["tool_name"],
                    "observed_identity": e["event_id"],
                    "observed_outcome": p["status"],
                    "observed_pool": p["resource_pool"],
                    "duration_ms": max(1, round(1000 * (end - start))),
                    "observed_predecessors": [
                        identity[x]
                        for x in p["dependency_ids"]
                        if x in identity and identity[x] < i
                    ],
                }
            )
        # These controls preserve trace durations, order, and recorded internal
        # dependencies. Branch alternatives and unit costs are declared inputs.
        ops = tuple(
            O(f"{r['tool']}-{i}", (1,), tuple(r["observed_predecessors"]))
            for i, r in enumerate(encoded)
        )
        d = tuple(r["duration_ms"] for r in encoded)
        backbone = {0}
        worlds = [
            ({0, 1, 2}, d, ("left", "ok", "ok", "ok")),
            ({0, 1, 3}, d, ("right", "ok", "ok", "ok")),
        ]
        adoption = "private"
        worker_cap = None
        if idx == 0:
            structure = "Outcome-adaptive OCR and alternate visual evidence"
            worlds = [
                ({0, 2}, d, ("left", "ok", "ok", "ok")),
                ({0, 3}, d, ("right", "ok", "ok", "ok")),
            ]
        elif idx == 1:
            structure = "Three declared branches sharing a dependent evidence prefix"
            backbone.add(1)
            ops = (
                ops[0],
                replace(ops[1], parents=tuple(sorted({0, *ops[1].parents}))),
                *ops[2:],
            )
            worlds = [
                ({0, 1, 2}, d, ("available", "second-left", "ok", "ok")),
                ({0, 1, 3}, d, ("available", "second-right", "ok", "ok")),
                ({0, 1}, d, ("available", "enough", "ok", "ok")),
            ]
        elif idx == 2:
            structure = (
                "Adopted grounding artifact consumed by a declared downstream operation"
            )
            adoption = "adopted"
            ops = (
                ops[0],
                replace(ops[1], guard=((0, "left"),)),
                ops[2],
                replace(ops[3], parents=tuple(sorted({1, *ops[3].parents}))),
            )
            worlds = [
                ({0, 1, 3}, d, ("left", "ok", "ok", "ok")),
                ({0, 2}, d, ("right", "ok", "ok", "ok")),
            ]
        elif idx == 3:
            structure = (
                "Survival cue with a counterfactual one-millisecond probe perturbation"
            )
            worlds = [
                ({0, 1, 2}, d, ("same", "ok", "ok", "ok")),
                ({0, 1, 3}, (d[0] + 1, *d[1:]), ("same", "ok", "ok", "ok")),
            ]
        else:
            structure = (
                "One-worker capacity control with four observed operation intervals"
            )
            worker_cap = 1
        for req, _, _ in worlds:
            for i in reversed(range(4)):
                if i in req:
                    req.update(ops[i].parents)
        g = BackboneModel(
            f"fixture-{idx + 1}",
            ops,
            tuple(
                W(1, frozenset(req), durations, outcomes, (0,) * 4)
                for req, durations, outcomes in worlds
            ),
            frozenset(backbone),
            (max(len(req) for req, _, _ in worlds),),
            adoption=adoption,
            workers=worker_cap,
        )
        n = normalize(g, relax_capacity=worker_cap is not None)
        policy = expected(n)
        try:
            physical = replay(g, policy["starts"])
        except ValueError as error:
            physical = {"status": "OUTSIDE_ORIGINAL_CAPACITY", "reason": str(error)}
        controls = []
        for cap in (g.budget, None):
            alternative = normalize(
                replace(g, budget=cap), relax_capacity=worker_cap is not None
            )
            controls.append({"budget": cap, "value": result(alternative)})
        rows.append(
            {
                "id": g.identity,
                "local_fixture": name,
                "structure": structure,
                "events_sha256": sha(path),
                "trace_operations": encoded,
                "instance": record(g),
                "normalized": result(n),
                "information_calendar": n.residual.calendar(),
                "deadline_floors": sweep(n, frontier=False)["floors"],
                "least_paid": policy.get("metrics", {}).get("paid"),
                "critical_budgets": critical_budgets(replace(g, workers=None)),
                "budget_interventions": controls,
                "physical_replay": physical,
                "independent": physical_sat(n, objective="expected"),
                "scope": "Controlled offline fixture methods. Recorded tool types, intervals, statuses and local edges are observed. Worlds, added edges, costs and worker intervention are declared.",
            }
        )
    return rows


def produce(out):
    path = out / "workflows/trace_inputs.json"
    traces = read(path)["rows"] if path.exists() else wire_json(trace_rows())
    write(path, {"rows": traces})
    write(out / "workflows/results.json", {"rows": traces})
    write(out / "timing/results.json", {"rows": wire_json(boundary())})
    source = (
        read(out / "fresh_benchmarks/results.json")["rows"]
        if (out / "fresh_benchmarks/results.json").exists()
        else []
    )
    write(
        out / "unsupported/results.json",
        {"rows": [r for r in source if r["status"] == "UNSUPPORTED"]},
    )
    print(f"workflows {len(traces)} retained traces", flush=True)


def verify_frontiers(out):
    from openvlharness.parsec_vl.research.normalform_bottleneck import verify_sweep
    from openvlharness.parsec_vl.research.normalform_model import decode

    manifest = read(out / "generation_manifest.json")
    by_id = {
        item["instance"]["identity"]: item["instance"]
        for item in manifest["fresh_benchmarks"]
        if item["instance"]
    }
    prior = read(out / "fresh_benchmarks/results.json")["rows"]
    rows = []
    for row in prior:
        if "arms" not in row:
            continue
        budget = tuple(map(Q, row["budget"]))
        g = replace(decode(by_id[row["id"]]), budget=budget)
        n = normalize(g)
        for index, (mode, result) in enumerate(row["arms"].items()):
            item = result["result"]
            affine = mode == "affine_charge"
            a = tuple(map(Q, item["offset"])) if affine else None
            b = tuple(map(Q, item["slope"])) if affine else None
            r = sweep(n, offset=a, slope=b, objective=mode)
            certificate = verify_sweep(n, r, comprehensive=True)
            if r["status"] == "OPTIMAL":
                original = item["objective"]
                expected_value = (
                    tuple(map(Q, original))
                    if isinstance(original, list)
                    else Q(original)
                )
                assert r["objective"] == expected_value
            rows.append(
                {
                    "id": row["id"],
                    "alpha": row["alpha"],
                    "arm": mode,
                    "certificate": certificate,
                    "status": r["status"],
                    "objective": r.get("objective"),
                    "breakpoints": r["frontier"],
                }
            )
    write(out / "frontier/results.json", {"rows": wire_json(rows)})
    print(f"frontier {len(rows)} validated by per-breakpoint propagation", flush=True)


def historical_timing(out):
    from openvlharness.parsec_vl.research.normalform_historical import (
        load_archive,
        recognize,
    )
    from openvlharness.parsec_vl.research.normalform_reference import physical_sat

    archive, _ = load_archive()
    selected = [
        inst
        for inst, pop, _, _ in archive.values()
        if pop == "heldout" and len(inst.scenarios) > 1
    ][:12]
    rows = []
    for inst in selected:
        g, checks, _, _ = recognize(inst)
        assert all(checks.values())
        base = normalize(g, relax_capacity=True)
        first = min(g.backbone)
        timing = replace(
            g,
            worlds=tuple(
                replace(
                    w,
                    durations=tuple(
                        d + v if i == first else d for i, d in enumerate(w.durations)
                    ),
                )
                for v, w in enumerate(g.worlds)
            ),
        )
        perturbed = normalize(timing, relax_capacity=True)
        rows.append(
            {
                "id": g.identity,
                "cohort": "Prespecified first 12 conditional primary instances in manifest order",
                "intervention": "Add world ordinal to first observation duration. Keep outcomes, demands and costs.",
                "baseline": result(base),
                "timing_perturbed": result(perturbed),
                "baseline_calendar": base.residual.calendar(),
                "timing_calendar": perturbed.residual.calendar(),
                "baseline_physical_cp_sat": physical_sat(base, objective="expected"),
                "timing_physical_cp_sat": physical_sat(perturbed, objective="expected"),
                "contract": "TIMED_CAPACITY_RELAXATION; altered durations define a new model",
            }
        )
    write(out / "information/historical_timing.json", {"rows": wire_json(rows)})
    print(f"historical timing {len(rows)} paired interventions", flush=True)
