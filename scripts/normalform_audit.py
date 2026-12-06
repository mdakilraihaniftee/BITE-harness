"""Independently reconcile retained results and exercise proof-object corruption."""

from collections import Counter
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as Q
from math import inf
from statistics import median

from openvlharness.parsec_vl.research.normalform_bottleneck import (
    certify_expected,
    expected,
    sweep,
    verify_sweep,
)
from openvlharness.parsec_vl.research.normalform_cases import survival
from openvlharness.parsec_vl.research.normalform_historical import (
    ARCHIVE,
    historical_case,
    load_archive,
    recognize,
    replay_original,
)
from openvlharness.parsec_vl.research.normalform_model import (
    normalize,
    oracle,
    realize_events,
)
from openvlharness.parsec_vl.research.normalform_study import (
    decode,
    fingerprint,
    read,
    sha,
    source_hashes,
    wire_json,
    write,
)


def unpack(table):
    return tuple(tuple(inf if x is None else Q(x) for x in row) for row in table)


def independent_backbone(g):
    m = len(g.worlds)
    starts = []
    ends = []
    trace = []
    for world in g.worlds:
        S, C = [inf] * len(g.operations), [inf] * len(g.operations)
        for i in sorted(g.backbone):
            S[i] = (
                max(world.releases[i], *(C[p] for p in g.operations[i].parents))
                if g.operations[i].parents
                else world.releases[i]
            )
            C[i] = S[i] + world.durations[i]
        starts.append(S)
        ends.append(C)
        pulse = [(C[i], "completion", i, world.outcomes[i]) for i in g.backbone]
        if g.public_releases:
            pulse.extend(
                (r, "release", i, "available")
                for i, r in enumerate(world.releases)
                if r is not None
            )
        trace.append(sorted(pulse))
    times = sorted({p[0] for path in trace for p in path})
    history = {
        t: tuple(tuple(p for p in path if p[0] <= t) for path in trace) for t in times
    }
    delta = [
        [
            next((t for t in times if history[t][w] != history[t][v]), inf)
            for v in range(m)
        ]
        for w in range(m)
    ]
    index = sorted(set(range(len(g.operations))) - g.backbone)
    releases, guards = [], []
    for w, world in enumerate(g.worlds):

        def proof(i, w=w, world=world):
            return (
                max((ends[w][j] for j, _ in g.operations[i].guard), default=0)
                if all(world.outcomes[j] == label for j, label in g.operations[i].guard)
                else inf
            )

        guards.append([proof(i) for i in index])
        local = []
        for i in index:
            r = inf if world.releases[i] is None else world.releases[i]
            for j in g.operations[i].parents:
                if j in g.backbone:
                    r = max(r, ends[w][j])
                if g.adoption == "adopted":
                    r = max(r, proof(j))
            local.append(r if g.operations[i].speculative else max(r, proof(i)))
        releases.append(local)
    unions = [
        sorted(
            set().union(
                *(
                    g.worlds[v].required - g.backbone
                    for v in range(m)
                    if delta[w][v] == inf
                )
            )
        )
        for w in range(m)
    ]
    charge = [
        sum(g.operations[i].costs[j] for i in g.backbone)
        for j in range(len(g.operations[0].costs))
    ]
    return {
        "membership": sorted(g.backbone),
        "duration": [list(w.durations) for w in g.worlds],
        "outcome": [list(w.outcomes) for w in g.worlds],
        "start": starts,
        "completion": trace,
        "survival": [sum(delta[v][w] != inf for v in range(m)) for w in range(m)],
        "separation": delta,
        "public": [[p for p in path if p[1] == "release"] for path in trace],
        "predicate": [op.guard for op in g.operations],
        "guard": guards,
        "adoption": g.adoption,
        "release": releases,
        "backbone_spend": charge,
        "permanent": unions,
        "cap": g.budget,
    }


def proof_object(g, inst, source):
    _model, conditions, _, _ = recognize(inst)
    n = normalize(g)
    bottleneck = sweep(n)
    historical = historical_case(inst, "audit", None, source)
    return independent_backbone(g) | {
        "floor": bottleneck["floor"],
        "threshold": bottleneck["frontier"][-1]["removed"],
        "affine": bottleneck["slope"],
        "expected_charge": bottleneck["selected"]["actual"]["expected_charge"],
        "frontier_spend": bottleneck["frontier"][0]["minimum_total_budget"],
        "selected": bottleneck["objective"],
        "capacity": (inst.workers, inst.capacities),
        "event_batch": historical["replay"]["states"][0][2],
        "translation": conditions,
        "lower": historical["normalized_lower"],
        "original_optimum": historical["replay"]["objective"],
        "fingerprint": source,
        "frontier": bottleneck,
    }


def verify_proof(g, inst, source, claim):
    rebuilt = proof_object(g, inst, source)
    for name in rebuilt:
        if name == "frontier":
            continue
        if claim.get(name) != rebuilt[name]:
            raise ValueError(name)
    verify_sweep(normalize(g), claim["frontier"])
    translated, checks, _, _ = recognize(inst)
    normalized = normalize(translated, relax_capacity=True)
    e = expected(normalized)
    certify_expected(normalized, e)
    recovered = realize_events(normalized, e["residual"]["starts"])
    real = replay_original(inst, translated, recovered)
    if real["objective"] != e["objective"] or not all(checks.values()):
        raise ValueError("Invalid original certificate")


def corruptions(archived):
    inst, _, _, path = archived["pub-heldout-000"]
    g = replace(survival(), public_releases=True)
    source = sha(path)
    raw = proof_object(g, inst, source)
    verify_proof(g, inst, source, raw)
    failures = []
    for key in raw:
        if key == "frontier":
            continue
        candidate = deepcopy(raw)
        value = candidate[key]
        if isinstance(value, dict):
            key1 = next(iter(value))
            value[key1] = not value[key1]
        elif isinstance(value, list):
            value[0] = ["forged"]
        elif isinstance(value, tuple):
            candidate[key] = value + ("forged",)
        elif isinstance(value, (int, Q)):
            candidate[key] = value + 1
        else:
            candidate[key] = "forged"
        try:
            verify_proof(g, inst, source, candidate)
        except ValueError as err:
            if str(err) != key:
                raise
            failures.append(key)
        else:
            raise ValueError(f"False claim accepted: {key}")
    candidate = deepcopy(raw)
    candidate["frontier"]["frontier"][0]["charge"] += 1
    try:
        verify_proof(g, inst, source, candidate)
    except ValueError:
        failures.append("forged_embedded_frontier")
    assert len(failures) == 28
    return failures


def audit(out):
    manifest = read(out / "generation_manifest.json")
    for group in manifest.values():
        for item in group:
            assert item["sha256"] == fingerprint(
                item["instance"] if item["instance"] is not None else item["factors"]
            )
    assert read(out / "source_identity.json")["files"] == source_hashes()
    rows = {p.parent.name: read(p)["rows"] for p in sorted(out.glob("*/results.json"))}
    required = {
        "development",
        "witnesses",
        "normalization",
        "deadline_audit",
        "hardness",
        "fresh_benchmarks",
        "phase1_regression",
        "historical",
        "capacity_repair",
        "information",
        "dynamic_reference",
        "scaling",
        "workflows",
        "timing",
        "unsupported",
    }
    if required - set(rows):
        raise ValueError(f"Missing retained stages: {sorted(required - set(rows))}")
    base = {
        item["instance"]["identity"]: item["instance"]
        for key in ("normalization", "deadline_audit", "fresh_benchmarks", "witnesses")
        for item in manifest[key]
        if item["instance"] is not None
    }
    for r in rows["normalization"]:
        recovered = r["dominated"]
        if recovered is not None:
            prior = r["strategy_delayed"]["metrics"]
            assert all(
                Q(a) <= Q(b)
                for a, b in zip(recovered["completion"], prior["completion"])
            )
            assert all(
                set(a) <= set(b) for a, b in zip(recovered["paid"], prior["paid"])
            )
        if r["independent_flexible"]["status"] == "EXACT_ON_GRID":
            assert Q(r["independent_flexible"]["objective"]) == Q(
                r["normalized"]["objective"]
            )
    for row in rows["deadline_audit"]:
        if "oracle" not in row:
            continue
        assert row["oracle"]["bounds"] == row["propagated_bounds"]
        assert row["oracle"].get("starts") == row["exhaustive"]["greatest"]
        if row["status"] == "FEASIBLE":
            n = normalize(replace(decode(base[row["id"]]), budget=None, penalty=0))
            got = oracle(n, tuple(map(Q, row["deadlines"])), method="propagation")
            assert got["original_starts"] == unpack(row["oracle"]["original_starts"])
    fresh = rows["fresh_benchmarks"]
    for row in fresh:
        if "arms" not in row:
            continue
        for key, arm in row["arms"].items():
            checked = arm["physical_cp_sat"]
            if checked and checked["status"] == "OPTIMAL":
                assert Q(checked["objective"]) == Q(arm["result"]["objective"])
            if checked and checked["status"] == "INFEASIBLE":
                assert arm["result"]["status"] != "OPTIMAL"
        if row["expected_cp_sat"]["status"] == "OPTIMAL":
            assert Q(row["expected_cp_sat"]["objective"]) == Q(
                row["expected"]["objective"]
            )
    historical = rows["historical"]
    archived, original = load_archive()
    previously_closed = {
        r["name"]: r["NA_interval"][0]
        for r in read(ARCHIVE / "structural_generalization/results.json")["results"]
        if r["NA_interval"][0] == r["NA_interval"][1]
    }
    direct = []
    for row in historical:
        inst, _, _, file = archived[row["id"]]
        assert row["manifest_sha256"] == sha(file)
        g, checks, _, _ = recognize(inst)
        assert checks == row["checks"]
        model = normalize(g, relax_capacity=True)
        optimum = expected(model)
        assert optimum["objective"] == Q(row["normalized_lower"])
        certify_expected(model, optimum)
        if row["status"] == "CERTIFIED_ORIGINAL_OPTIMUM":
            r = replay_original(inst, g, unpack(row["replay"]["starts"]))
            assert r["objective"] == Q(row["normalized_lower"])
            direct.append(row["id"])
    controls = rows["capacity_repair"]
    repaired = set()
    for row in controls:
        inst, _, _, _ = archived[row["id"]]
        g, _, _, _ = recognize(inst)
        for result in row["arms"].values():
            if result["status"] == "FOUND_CERTIFIED_ORIGINAL_OPTIMUM":
                assert row["group"] == "positive"
                real = replay_original(inst, g, unpack(result["replay"]["starts"]))
                assert real["objective"] == Q(row["bound"])
                repaired.add(row["id"])
    extended = {
        r["name"]: r["U_NA"] for r in original["heldout"] if r["NA_exact_reference"]
    }
    comparison = {k: Counter() for k in ("archived_133", "extended_220")}
    for row in historical:
        lower = Q(row["normalized_lower"])
        for key, v in (
            ("archived_133", original["archived_primary"].get(row["id"])),
            ("extended_220", extended.get(row["id"])),
        ):
            if v is not None:
                v = Q(v)
                comparison[key][
                    "equal" if lower == v else "strict_lower" if lower < v else "above"
                ] += 1
    hardness = rows["hardness"]
    assert all(
        r["cp_sat"]["status"] == "OPTIMAL"
        and (Q(r["cp_sat"]["objective"]) >= Q(r["target"])) == r["clique_exists"]
        for r in hardness
    )
    attempts = rows["scaling"]
    facts = {
        "populations": {n: len(x) for n, x in rows.items()},
        "historical": {
            "known_exact_comparisons": comparison,
            "permitted_negative": sum(
                bool(r["permitted_negative"]) for r in historical
            ),
            "valid_lower_bounds": sum(r["lower_bound_valid"] for r in historical),
            "statuses": Counter(r["status"] for r in historical),
            "direct_by_cohort": Counter(
                r["population"] for r in historical if r["id"] in direct
            ),
            "repair_unique_successes": len(repaired),
            "direct_or_repaired_conditional_primary": sum(
                row["id"] in set(direct) | repaired
                and row["population"] == "heldout"
                and row["worlds"] > 1
                for row in historical
            ),
            "strict_budget_loss_by_cohort": Counter(
                r["population"] for r in historical if r["strict_budget_loss"]
            ),
            "direct_or_repaired": len(set(direct) | repaired),
            "previously_unknown": sum(
                k not in previously_closed
                and not next(r for r in historical if r["id"] == k).get(
                    "archived_optimum"
                )
                for k in set(direct) | repaired
            ),
            "median_computation_seconds": median(r["elapsed_s"] for r in historical),
        },
        "fresh": {
            "bases": len({r["id"] for r in fresh}),
            "families": Counter(x["factors"]["family"] for x in fresh),
            "arms": {
                k: sum(bool(r.get(k)) for r in fresh)
                for k in (
                    "strict_robust_loss",
                    "strict_affine_loss",
                    "binding_at_floor",
                    "charge_sensitive",
                )
            },
            "coordinates": Counter(
                len(r.get("binding_coordinates", ())) for r in fresh
            ),
            "nonzero_robust_breakpoint": sum(
                r.get("arms", {})
                .get("robust", {})
                .get("result", {})
                .get("breakpoints", 0)
                > 0
                for r in fresh
            ),
        },
        "normalization_flexible": Counter(
            r["independent_flexible"]["status"] for r in rows["normalization"]
        ),
        "normalization_delayed_dominance": sum(
            r["dominated"] is not None for r in rows["normalization"]
        ),
        "timing_only_distinctions": sum(
            r["factors"]["mode"] == "timing" and bool(r["calendar"])
            for r in rows["normalization"]
        ),
        "deadline": Counter(r["status"] for r in rows["deadline_audit"]),
        "repair": {
            arm: Counter(r["arms"][arm]["status"] for r in controls)
            for arm in ("full", "restricted")
        },
        "dynamic": Counter(r["reference"]["status"] for r in rows["dynamic_reference"]),
        "scaling": {
            arm: Counter(r["arms"][arm]["status"] for r in attempts)
            for arm in attempts[0]["arms"]
        },
        "corruptions_rejected": corruptions(archived),
        "unavailable_inputs": [
            "Named exploratory diagnostic archive",
            "Standalone reviewer memorandum",
        ],
    }
    write(out / "independent_audit.json", wire_json(facts))
    print("Independent audit passed", flush=True)
    return facts
