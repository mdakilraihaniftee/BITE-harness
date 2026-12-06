"""Reconcile original policies, exact references and adversarial certificates."""

from collections import Counter
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as Q
from math import inf
from pathlib import Path

from openvlharness.parsec_vl.research.capacity_bounds import (
    energy_query,
    read_problem,
    signature,
    verify_interval,
)
from openvlharness.parsec_vl.research.capacity_cases import (
    compulsory,
    observation_delay,
    shared_witness,
)
from openvlharness.parsec_vl.research.capacity_certificate import (
    issue,
    verify_interval_certificate,
)
from openvlharness.parsec_vl.research.capacity_psplib import cases as external_cases
from openvlharness.parsec_vl.research.capacity_study import source
from openvlharness.parsec_vl.research.causal_capacity import (
    dispatch_policy,
    verify_policy,
)
from openvlharness.parsec_vl.research.normalform_historical import (
    load_archive,
    recognize,
    replay_original,
)
from openvlharness.parsec_vl.research.normalform_study import wire_json
from openvlharness.parsec_vl.research.progressive_study import (
    fingerprint,
    numeric,
    read,
    sha,
    write,
)
from openvlharness.parsec_vl.research.tree_deadline import prepare_tree


def table(raw):
    return tuple(tuple(inf if x is None else numeric(x) for x in row) for row in raw)


def rows(out, stage):
    return read(out / stage / "results.json")["rows"]


def corruption_checks():
    p = shared_witness()
    g = p.model
    query = {"objective": "robust"}
    starts = dispatch_policy(p)["starts"]
    record = issue(p, query, starts)
    assert (
        verify_interval_certificate(p, query, record)["disposition"]
        == "ORIGINAL_OPTIMALITY_VERIFIED"
    )

    def altered(key, value):
        return record | {key: value}

    checks = {
        "wrong_original_model": lambda: verify_interval_certificate(
            replace(p, model=replace(g, identity="distinct")), query, record
        ),
        "wrong_normalized_witness": lambda: verify_interval_certificate(
            p, query, altered("physical", record["physical"] | {"completion": (3, 3)})
        ),
        "objective": lambda: verify_interval_certificate(
            p, {"objective": "expected"}, record
        ),
        "affine_coefficients": lambda: verify_interval_certificate(
            p, {"objective": "robust", "offset": (1, 1), "slope": (2, 2)}, record
        ),
        "probability": lambda: verify_interval_certificate(
            replace(
                p, model=replace(g, worlds=(g.worlds[0], replace(g.worlds[1], mass=3)))
            ),
            query,
            record,
        ),
        "capacity": lambda: verify_interval_certificate(
            replace(p, capacities=(3,)), query, record
        ),
        "global_cap": lambda: verify_interval_certificate(
            replace(p, model=replace(g, budget=(4,))), query, record
        ),
        "actor_cap": lambda: verify_interval_certificate(
            replace(
                p,
                model=replace(
                    g,
                    operations=tuple(replace(o, costs=(1, 1)) for o in g.operations),
                    budget=(3, 5),
                ),
            ),
            query,
            record,
        ),
        "missing_world": lambda: verify_policy(p, starts[:1]),
        "missing_mandatory_identity": lambda: verify_policy(
            p, ((0, inf, inf), starts[1])
        ),
        "duplicate_physical_identity": lambda: verify_policy(
            replace(
                p,
                model=replace(
                    g, operations=(g.operations[0], g.operations[1], g.operations[1])
                ),
            ),
            starts,
        ),
        "lower_bound_direction": lambda: verify_interval_certificate(
            p, query, altered("lower", 5)
        ),
        "incumbent_as_bound": lambda: verify_interval_certificate(
            p, query, altered("cp_seconds", 0.01)
        ),
        "wrong_objective_value": lambda: verify_interval_certificate(
            p, query, altered("upper", 5)
        ),
        "unsupported_marked_exact": lambda: verify_interval_certificate(
            replace(p, model=replace(g, declared_start_independence=False)),
            query,
            record,
        ),
        "wrong_gap": lambda: verify_interval_certificate(
            p, query, altered("gap_absolute", Q(1, 3))
        ),
        "wrong_scope": lambda: verify_interval_certificate(
            p, query, altered("scope", "ANALYTIC_ONLY")
        ),
        "hidden_world_action": lambda: verify_policy(
            observation_delay(), ((0, 1, 1, inf), (0, 1, inf, 1))
        ),
        "resource_interval": lambda: verify_policy(p, ((0, 0, 0), (0, 0, 0))),
        "paid_set": lambda: verify_interval_certificate(
            p, query, altered("physical", record["physical"] | {"spend": ((1,), (1,))})
        ),
    }
    D = (Q(7, 2),) * 2
    cut = energy_query(p, prepare_tree(g, relax_capacity=True), D, exhaustive=True)
    for name, key, value in (
        ("wrong_overlap", "overlaps", ((0, 0),)),
        ("interval_capacity", "available_energy", 999),
        ("wrong_interval", "interval", (2, 1)),
    ):

        def corrupt(field=key, substitute=value):
            modified = cut | {field: substitute}
            # Bind the altered payload to the actual model and external target.
            modified["binding"] = signature(p, modified["query"])
            return verify_interval(p, D, modified)

        checks[name] = corrupt

    local = replace(compulsory(), dispatch="LOCAL_COMPLETION_EVENT")
    checks["illegal_dispatch"] = lambda: verify_policy(
        local, ((0, 3, inf), (0, inf, 3)), mode="robust"
    )
    checks["wrong_observation_date"] = lambda: verify_policy(
        local, ((0, 1, inf), (0, inf, 1)), mode="robust"
    )
    dep = replace(
        g,
        operations=(
            g.operations[0],
            replace(g.operations[1], parents=(0,)),
            g.operations[2],
        ),
    )
    checks["physical_dependency"] = lambda: verify_policy(
        replace(p, model=dep), ((0, 1, inf), (0, inf, 2))
    )
    prot = compulsory()
    gg = prot.model
    # The paid parent is physically complete at one, but is still unadopted
    # in both worlds until the mandatory two-tick observation finishes.
    parent = replace(gg.operations[1], guard=((0, "A"),))
    child = replace(gg.operations[2], parents=(1,))
    worlds = (
        replace(gg.worlds[0], required=frozenset({0, 1, 2}), durations=(2, 1, 2)),
        replace(gg.worlds[1], required=frozenset({0}), durations=(2, 1, 2)),
    )
    adopted = replace(
        prot,
        model=replace(
            gg,
            operations=(gg.operations[0], parent, child),
            worlds=worlds,
            adoption="adopted",
        ),
    )
    checks["artifact_adoption"] = lambda: verify_policy(adopted, ((0, 0, 1), (0, 0, 1)))

    results = {}
    for name, check in checks.items():
        try:
            check()
        except (
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            AssertionError,
        ) as rejected:
            results[name] = str(rejected)
        else:
            raise AssertionError(f"Corruption accepted: {name}")
    return results


def audit(out, external=None):
    frozen = read(out / "preregistration.json")
    assert frozen["source_identity"]["source"] == source()
    assert frozen["manifest"] == sha(out / "manifest.json")
    assert frozen["protocol"] == sha(out / "protocol.json")
    manifest = read(out / "manifest.json")
    breakdown = Counter()
    matrix = {
        "development": "development",
        "tiny": "tiny",
        "heldout": "fresh",
        "scaling": "scaling",
    }
    for stage, group in matrix.items():
        expected = {
            row["model"]["identity"]: read_problem(row) for row in manifest[group]
        }
        result = rows(out, stage)
        assert len(result) == len(expected) and {r["id"] for r in result} == set(
            expected
        )
        for row in result:
            p = expected[row["id"]]
            for order, arm in row.get("policies", {}).items():
                if "value" not in arm:
                    breakdown[f"{stage}_unresolved_policy"] += 1
                    continue
                actual = verify_policy(p, table(arm["starts"]), mode=row["mode"])
                assert wire_json(actual) == arm["physical"], (row["id"], order)
                breakdown[f"{stage}_verified_policy"] += 1
            if "lower" in row and row["upper"] is not None:
                assert Q(row["lower"]) <= Q(row["upper"])
                assert Q(row["new_gap"]) == Q(row["upper"]) - Q(row["lower"])
                breakdown[f"{stage}_verified_gap"] += 1
            exact = row.get("independent")
            if exact is not None:
                breakdown[f"{stage}_reference_{exact['status']}"] += 1
                if exact["status"] in ("EXACT_OPTIMAL", "FEASIBLE_INCUMBENT"):
                    actual = verify_policy(p, table(exact["starts"]), mode=row["mode"])
                    assert actual["value"] == Q(exact["value"])
                    assert Q(row["lower"]) <= actual["value"]
                    if exact["status"] == "EXACT_OPTIMAL" and row["upper"] is not None:
                        assert actual["value"] <= Q(row["upper"])
            for arm in row.get("energy", ()):
                x = arm["result"]
                if x["status"] != "COMPULSORY_INTERVAL_INFEASIBLE":
                    continue
                D = tuple(map(numeric, arm["query"]))
                x = deepcopy(x)
                x["query"]["deadlines"] = D
                x["interval"] = tuple(map(numeric, x["interval"]))
                x["jobs"] = tuple(
                    (i, numeric(e), numeric(q), numeric(p_), tuple(d))
                    for i, e, q, p_, d in x["jobs"]
                )
                x["overlaps"] = tuple((i, numeric(q)) for i, q in x["overlaps"])
                x["required_energy"] = numeric(x["required_energy"])
                x["available_energy"] = numeric(x["available_energy"])
                verify_interval(p, D, x, level=arm["level"])
                breakdown[f"{stage}_verified_energy"] += 1

    archive, _ = load_archive()
    historical = rows(out, "historical")
    assert len(historical) == len({r["id"] for r in historical}) == 348
    for row in historical:
        inst, _, _, original = archive[row["id"]]
        assert row["source_sha256"] == sha(original)
        model, conditions, _, _ = recognize(inst)
        assert conditions == row["conditions"]
        if row["status"] == "UNSUPPORTED":
            continue
        if row["known"] is not None:
            assert Q(row["lower"]) <= Q(row["known"])
            if row["upper"] is not None:
                assert Q(row["known"]) <= Q(row["upper"])
            breakdown["historical_archived_known_value"] += 1
        if row["portfolio"] is not None:
            actual = replay_original(inst, model, table(row["portfolio"]["starts"]))
            assert wire_json(actual) == row["portfolio"]
            assert actual["objective"] == Q(row["upper"])
            assert Q(row["lower"]) <= Q(row["upper"])
            breakdown["historical_original_policy"] += 1
        ref = row.get("independent")
        if ref is not None:
            breakdown[f"historical_reference_{ref['status']}"] += 1
    if (out / "external/results.json").exists():
        data = rows(out, "external")
        assert len(data) == 48
        if external is not None:
            expected = {r[0].name: r[3:] for r in external_cases(external)}
        else:
            expected = None
        for row in data:
            ref = row["reference"]
            opt = row["published_optimum"]
            if expected is not None:
                assert (row["source_sha256"], opt) == expected[row["id"]]
            assert Q(ref["lower"]) <= opt <= Q(ref.get("upper", opt))
            breakdown[f"external_reference_{ref['status']}"] += 1
    tests = corruption_checks()
    levels = Counter(key for r in rows(out, "symbolic") for key in r.get("checks", {}))
    options = rows(out, "optional-information")
    for r in options:
        assert (r["S7"] == "SAT") == (
            r["minimum"] is not None and r["minimum"] <= r["cap_probes"]
        )
    levels["S7"] = len(options)
    for folder in (
        "analytical",
        *matrix,
        "historical",
        "symbolic",
        "optional-information",
        "workflows",
        "external",
    ):
        record = out / folder / "results.json"
        if record.exists():
            expected_stage = fingerprint(
                frozen
                | {
                    "stage": folder,
                    "external_run": frozen["external"]
                    if folder == "external"
                    else None,
                }
            )
            if folder != "external" or frozen["external"] is not None:
                assert read(record)["identity"] == expected_stage
    report = {
        "status": "PASSED",
        "checks": dict(breakdown),
        "symbolic": levels,
        "rejected_corruptions": tests,
        "unexplained_discrepancies": 0,
        "external_official_input_rechecked": external is not None,
    }
    write(out / "audits/independent.json", report)
    print(
        "Audit passed",
        len(tests),
        "corruptions rejected,",
        sum(breakdown.values()),
        "records checked",
        flush=True,
    )
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--psplib", type=Path)
    args = parser.parse_args()
    audit(args.out, args.psplib)
