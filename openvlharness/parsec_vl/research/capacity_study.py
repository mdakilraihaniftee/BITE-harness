"""Resumable empirical runs for capacity-aware certified scheduling."""

import argparse
import platform
from dataclasses import replace
from fractions import Fraction as Q
from importlib.metadata import version
from math import inf
from pathlib import Path
from time import perf_counter

from .capacity_bounds import (
    energy_query,
    original_resources,
    read_problem,
    verify_interval,
)
from .capacity_cases import compulsory, observation_delay, populations, shared_witness
from .capacity_certificate import issue, relaxation, verify_interval_certificate
from .capacity_psplib import cases as external_cases
from .capacity_psplib import evaluate as external_job
from .capacity_psplib import inputs as external_inputs
from .capacity_reference import fixed_physical, real_solver, symbolic_physical, token
from .causal_capacity import (
    dispatch_policy,
    planned_list,
    realize_historical,
    verify_policy,
)
from .normalform_bottleneck import certify_expected, expected
from .normalform_historical import (
    ARCHIVE,
    load_archive,
    original_reference,
    recognize,
    replay_original,
)
from .normalform_model import decode, normalize
from .normalform_study import wire_json
from .optional_information import (
    minimal_conflicts,
    obligation_unions,
    schedule_gadget,
    subset_cover,
)
from .progressive_study import checkpoint, fingerprint, numeric, read, sha, write
from .tree_deadline import deadline, prepare_tree
from .tree_study import PHASE2, source_identity

HERE = Path(__file__).resolve().parent
DOC = Path("docs/icaps2027/capacity_phase1")
PRIOR = Path("outputs/parsec_vl/icaps2027-tree-final/phase3-20261204-r4")
STAGES = (
    "analytical",
    "development",
    "tiny",
    "heldout",
    "historical",
    "optional-information",
    "symbolic",
    "scaling",
    "workflows",
    "external",
)
POLICIES = ("protected", "mandatory", "critical", "latest", "informed")


def ntable(values):
    return tuple(tuple(inf if x is None else Q(x) for x in row) for row in values)


def job(task):
    raw, stage, p = task
    problem = read_problem(raw)
    g = problem.model
    start = perf_counter()
    tree = prepare_tree(g, relax_capacity=True)
    mode = (
        "robust"
        if stage in ("tiny", "scaling") or g.identity.startswith("compulsory")
        else "expected"
    )
    query = {"objective": mode}
    floors = relaxation(
        problem, query, cp_seconds=p["cp_seconds"] if stage != "scaling" else 0
    )
    if floors["status"] != "LOWER_BOUND_VERIFIED":
        return [
            {
                "id": g.identity,
                "status": floors["status"],
                "result": floors,
                "scope": problem.dispatch,
            }
        ]
    horizon = max(tree.floors)
    target = deadline(tree, (horizon,) * len(g.worlds))
    guidance = target.get("original_starts")
    policies = {}
    for order in POLICIES:
        proposal = dispatch_policy(problem, order=order, guidance=guidance)
        if proposal["status"] == "CANDIDATE":
            physical = verify_policy(problem, proposal["starts"], mode=mode)
            policies[order] = proposal | {
                "physical": physical,
                "value": physical["value"],
            }
        else:
            policies[order] = proposal
    best = min(
        (x for x in policies.values() if "value" in x),
        key=lambda x: x["value"],
        default=None,
    )
    low = floors["value"]
    upper = best["value"] if best is not None else None
    if upper is not None and low > upper:
        raise ValueError(
            f"Original replay below relaxation for {g.identity}: {low} > {upper}"
        )
    comparisons = {}
    exact = None
    if stage in ("tiny", "heldout"):
        exact = fixed_physical(
            problem,
            mode=mode,
            seconds=p["tiny_cp_seconds"] if stage == "tiny" else p["cp_seconds"],
        )
        if exact["status"] == "EXACT_OPTIMAL":
            assert low <= exact["value"] and (
                upper is None or exact["value"] <= upper
            ), (g.identity, floors, exact)
        if stage == "tiny" or g.identity.startswith("compulsory"):
            loose = replace(problem, model=replace(g, budget=None))
            comparisons["finite_progressive_no_budget"] = fixed_physical(
                loose, mode=mode, seconds=p["cp_seconds"]
            )
        if stage == "heldout" and not problem.dedicated() and len(g.worlds) <= 4:
            D = (max(floors["floors"]),) * len(g.worlds)
            comparisons["flexible_common_floor_at_pi"] = symbolic_physical(
                problem, D, flexible=True, timeout_ms=400
            )
    if stage == "heldout" and best is not None and len(g.worlds) <= 4:
        values = {}
        for label, weights in (
            ("uniform", (1,) * len(g.worlds)),
            ("mild", tuple(range(1, len(g.worlds) + 1))),
            ("reversed", tuple(range(len(g.worlds), 0, -1))),
        ):
            changed = replace(
                g, worlds=tuple(replace(w, mass=a) for w, a in zip(g.worlds, weights))
            )
            adjusted = replace(problem, model=changed)
            new_lower = relaxation(adjusted, {"objective": "expected"})["value"]
            new_upper = min(
                verify_policy(adjusted, item["starts"])["value"]
                for item in policies.values()
                if "value" in item
            )
            assert new_lower <= new_upper
            values[label] = {"weights": weights, "lower": new_lower, "upper": new_upper}
        comparisons["probability"] = values
    energy = []
    certificate = None
    desired = floors["information_energy"].get("scalar")
    if desired is not None:
        D = (max(horizon, desired - Q(1, 2)),) * len(g.worlds)
        for level in ("mandatory", "acquisition", "temporal"):
            out = energy_query(problem, tree, D, level=level)
            if out["status"] == "COMPULSORY_INTERVAL_INFEASIBLE":
                verify_interval(problem, D, out, level=level)
            energy.append({"level": level, "query": D, "result": out})
            if (
                level == "temporal"
                and out["status"] == "COMPULSORY_INTERVAL_INFEASIBLE"
            ):
                certificate = out
    proof_attempt = None
    if (
        problem.dedicated()
        and problem.dispatch == "TIMED"
        and guidance is not None
        and stage == "tiny"
    ):
        proof_attempt = planned_list(problem, guidance)
    status = (
        "EXACT_INTERVAL"
        if upper == low
        else "CERTIFIED_NONZERO_GAP"
        if upper is not None
        else "VALID_LOWER_BOUND_ONLY"
    )
    return [
        {
            "id": g.identity,
            "status": status,
            "mode": mode,
            "scope": problem.dispatch,
            "worlds": len(g.worlds),
            "budget": g.budget,
            "capacities": problem.capacities,
            "operations": len(g.operations),
            "pools": len(problem.capacities),
            "dedicated": problem.dedicated(),
            "lower": low,
            "upper": upper,
            "old_gap": None if upper is None else upper - floors["normal"],
            "new_gap": None if upper is None else upper - low,
            "bounds": floors,
            "policies": policies,
            "independent": exact,
            "ablation": comparisons,
            "energy": energy,
            "interval_certificate": certificate,
            "restricted_list": proof_attempt,
            "seconds": perf_counter() - start,
        }
    ]


def analytical_job(item):
    p = read_problem(item["problem"])
    g = p.model
    size = len(g.worlds)
    t = prepare_tree(g, relax_capacity=True)
    D = (numeric(item["infeasible"]),) * size
    claim = energy_query(p, t, D, exhaustive=True)
    if claim["status"] == "COMPULSORY_INTERVAL_INFEASIBLE":
        verify_interval(p, D, claim)
    cp = fixed_physical(p, mode="robust", seconds=2)
    flexible = not p.dedicated()
    if flexible:
        plan = dispatch_policy(p)
        assert verify_policy(p, plan["starts"], mode="robust")["value"] == Q(
            item["value"]
        )
    else:
        assert cp["status"] == "EXACT_OPTIMAL" and cp["value"] == Q(item["value"])
    exact = symbolic_physical(p, D, flexible=flexible)
    assert exact == "UNSAT"
    sat = symbolic_physical(p, (Q(item["value"]),) * size, flexible=flexible)
    assert sat == "SAT"
    return [
        {
            "id": g.identity,
            "family": item["family"],
            "infeasible": D,
            "optimum": Q(item["value"]),
            "symbolic_below": exact,
            "symbolic_at_target": sat,
            "reference": cp,
            "certificate": claim,
        }
    ]


def optional_job(raw):
    cols = raw["columns"]
    n, k = raw["worlds"], raw["cap_probes"]
    best = subset_cover(cols, n)
    arms = {}
    for unit, label in ((True, "unit"), (False, "weighted")):
        result = schedule_gadget(cols, n, k, all_unit=unit)
        feasible = best is not None and len(best) <= k
        assert feasible == (result["status"] == "FEASIBLE")
        if feasible:
            assert len(result["chosen"]) == len(best)
        arms[label] = result
    declarations = "\n".join(f"(declare-const x{i} Bool)" for i in range(len(cols)))
    constraints = "\n".join(
        "(assert (or false "
        + " ".join(f"x{i}" for i, col in enumerate(cols) if col[a] != col[b])
        + "))"
        for a in range(n)
        for b in range(a)
    )
    cost = " ".join(f"(ite x{i} 1 0)" for i in range(len(cols)))
    check = real_solver(
        f"(set-logic QF_LIA)\n{declarations}\n{constraints}\n"
        f"(assert (<= (+ 0 {cost}) {k}))\n(check-sat)"
    )
    assert (check == "SAT") == (best is not None and len(best) <= k)
    return [
        raw
        | {
            "minimum": None if best is None else len(best),
            "test_cover": best,
            "scheduling": arms,
            "S7": check,
        }
    ]


def symbolic_job(raw):
    p = read_problem(raw)
    if not p.dedicated() or p.dispatch != "TIMED":
        return [{"id": p.model.identity, "status": "UNSUPPORTED"}]
    g = p.model
    t = prepare_tree(g, relax_capacity=True)
    m = len(g.worlds)
    good = (max(t.floors) + 2,) * m
    bad = (min(t.floors) - Q(1, 2),) * m
    p = replace(p, model=replace(g, budget=None))
    t = prepare_tree(p.model, relax_capacity=True)
    a = deadline(t, good)
    exact_table = tuple(
        f"(not y_{w}_{i})" if s == inf else f"(and y_{w}_{i} (= s_{w}_{i} {token(s)}))"
        for w, row in enumerate(a["original_starts"])
        for i, s in enumerate(row)
    )
    check = {
        "S1": symbolic_physical(p, good, extra=exact_table, capacities=False),
        "S2": symbolic_physical(p, bad, capacities=False),
    }
    assert check == {"S1": "SAT", "S2": "UNSAT"}
    targets = tuple(
        (w, i, s)
        for w, row in enumerate(a["original_starts"])
        for i, s in enumerate(row)
        if s != inf and i not in g.backbone
    )
    if targets:
        omit = "(or " + " ".join(f"(not y_{w}_{i})" for w, i, _ in targets) + ")"
        late = (
            "(or "
            + " ".join(
                f"(and y_{w}_{i} (> s_{w}_{i} {token(s)}))" for w, i, s in targets
            )
            + ")"
        )
        check["S3"] = symbolic_physical(p, good, extra=(late,), capacities=False)
        check["S4"] = symbolic_physical(p, good, extra=(omit,), capacities=False)
        assert check["S3"] == check["S4"] == "UNSAT"
    B = a["minimum_total_budget"]
    coords = (B[0] - Q(1, 2), *B[1:])
    if coords[0] >= 0:
        q = replace(p, model=replace(p.model, budget=coords))
        check["S5"] = symbolic_physical(q, good, capacities=False)
        assert check["S5"] == "UNSAT"
    test = (max(t.floors) + Q(1, 2),) * m
    cut = energy_query(p, t, test)
    if cut["status"] == "COMPULSORY_INTERVAL_INFEASIBLE":
        check["S6"] = symbolic_physical(p, test)
        assert check["S6"] == "UNSAT"
    return [
        {
            "id": g.identity,
            "status": "COMPLETE",
            "formalism": "EXACT_REAL_QF_LRA",
            "checks": check,
            "cut": cut["status"],
        }
    ]


def historical_job(task):
    inst, pop, source, old, repair, known, retained, p = task
    g, conditions, reasons, _ = recognize(inst)
    base = {
        "id": inst.name,
        "population": pop,
        "source_sha256": source,
        "original_capacities": inst.capacities,
        "workers": inst.workers,
        "budget": (inst.budget, *inst.actor_budgets),
        "original_weight": inst.cost_weight,
        "objective": "AUTHORITATIVE_ADOPTED_EVENT_EXPECTED_RETURN_PLUS_CHARGE",
        "conditions": conditions,
        "previous_status": old["status"],
        "previous_normal": Q(old["normalized_lower"]),
        "known": known,
    }
    if not all(conditions.values()):
        return [base | {"status": "UNSUPPORTED", "reasons": reasons}]
    began = perf_counter()
    problem = original_resources(g)
    n = normalize(g, relax_capacity=True)
    normalized = expected(n)
    verified = certify_expected(n, normalized)
    assert verified["original_objective"] == base["previous_normal"]
    lb = relaxation(problem, {"objective": "expected"}, cp_seconds=p["cp_seconds"])
    capacity_lower = max(verified["original_objective"], lb["value"])
    retained_lower = Q(retained["L_NA"]) if retained is not None else None
    L = (
        max(capacity_lower, retained_lower)
        if retained_lower is not None
        else capacity_lower
    )
    if known is not None and L > known:
        raise ValueError(
            f"Historical bound exceeds known value {inst.name}: {L} > {known}"
        )
    upper = {}
    for order in POLICIES:
        upper[order] = realize_historical(
            inst, g, guidance=normalized["starts"], order=order
        )
    archived = old.get("replay")
    if repair is not None and repair["group"] == "positive":
        archived = repair["arms"]["restricted"]["replay"]
    if archived is not None:
        replayed = replay_original(inst, g, ntable(archived["starts"]))
        assert replayed["objective"] == verified["original_objective"]
        upper["previous"] = replayed
    possible = [v["replay"] for v in upper.values() if "replay" in v]
    portfolio = min(possible, key=lambda x: x["objective"], default=None)
    retained_replay = None
    if retained is not None and retained["replay"] is not None:
        records = retained["replay"]["worlds"]
        if records and all(
            records[str(w)]["events"] is not None for w in range(len(g.worlds))
        ):
            table = []
            for w in range(len(g.worlds)):
                row = [inf] * len(g.operations)
                for event in records[str(w)]["events"]:
                    for i in event["batch"]:
                        row[i] = Q(event["time"])
                table.append(tuple(row))
            retained_replay = replay_original(inst, g, tuple(table))
            if retained_replay["objective"] != Q(retained["U_NA"]):
                raise ValueError(
                    f"Archived objective or policy differs for {inst.name}"
                )
            possible.append(retained_replay)
            upper["closeout"] = retained_replay
    if archived is not None:
        possible.append(upper["previous"])
    best = min(possible, key=lambda x: x["objective"], default=None)
    U = best["objective"] if best else None
    if U is not None and L > U:
        raise ValueError(f"Historical incumbent below valid bound {inst.name}: {L}>{U}")
    independent = None
    if pop == "larger" or sum(inst.name.encode()) % 11 == 0:
        result = original_reference(inst).solve(
            max_states=40000, timeout=p["historical_exact_seconds"]
        )
        v = result.metrics.objective(inst) if result.status == "EXACT" else None
        independent = {"status": result.status, "value": v, "states": result.states}
        if v is not None and (
            L > v or U is not None and v > U or known is not None and known != v
        ):
            raise ValueError(f"Historical exact comparison disagrees for {inst.name}")
    previous_cert = archived is not None
    retained_exact = retained_lower is not None and (
        (retained_replay is not None and retained_lower == retained_replay["objective"])
        or retained["NA_exact_reference"]
    )
    status = (
        "PREVIOUSLY_CERTIFIED_OPTIMUM"
        if previous_cert
        else "PREVIOUSLY_CERTIFIED_CLOSEOUT_OPTIMUM"
        if retained_exact
        else "NEW_CERTIFICATE_OF_PREVIOUSLY_KNOWN_OPTIMUM"
        if U == L and known is not None
        else "NEWLY_RESOLVED_ORIGINAL_OPTIMUM"
        if U == L
        else "CERTIFIED_NONZERO_GAP"
        if U is not None
        else "VALID_LOWER_BOUND_ONLY"
    )
    return [
        base
        | {
            "status": status,
            "lower": L,
            "upper": U,
            "bounds": lb,
            "capacity_lower": capacity_lower,
            "retained_lower": retained_lower,
            "retained_upper": None
            if retained_replay is None
            else retained_replay["objective"],
            "standalone_capacity_match": portfolio is not None
            and portfolio["objective"] == capacity_lower,
            "new_policy_upper": None if portfolio is None else portfolio["objective"],
            "policies": upper,
            "portfolio": best,
            "independent": independent,
            "protected_upper": upper["protected"].get("replay", {}).get("objective"),
            "previous_upper": None
            if archived is None
            else upper["previous"]["objective"],
            "old_gap": None if U is None else U - base["previous_normal"],
            "capacity_gap": None if U is None else U - capacity_lower,
            "new_gap": None if U is None else U - L,
            "relative_gap": None if U is None or L <= 0 else (U - L) / L,
            "seconds": perf_counter() - began,
        }
    ]


def workflow_job(row):
    g = decode(row["instance"])
    p = original_resources(g, "TIMED")
    c = dispatch_policy(p, order="critical")
    result = verify_policy(p, c["starts"]) if "starts" in c else c
    return [
        {
            "id": g.identity,
            "trace_operations": row["trace_operations"],
            "source": row["events_sha256"],
            "provenance": "RETAINED_TRACE_WITH_DECLARED_ALTERNATIVES",
            "result": result,
        }
    ]


def source():
    paths = [
        *HERE.glob("capacity_*.py"),
        HERE / "causal_capacity.py",
        HERE / "optional_information.py",
        HERE / "tree_deadline.py",
        HERE / "tree_thresholds.py",
        HERE / "normalform_model.py",
        HERE / "normalform_historical.py",
        HERE / "reference.py",
        HERE / "matched_reference.py",
    ]
    paths.extend(
        HERE / name
        for name in (
            "gated_tail_budget_certificate.py",
            "instances.py",
            "gated_tail_budget.py",
        )
        if (HERE / name).exists()
    )
    return source_identity() | {x.name: sha(x) for x in paths}


def payload(stage, manifest, p):
    if stage == "analytical":
        return manifest["analytical"], analytical_job
    if stage == "optional-information":
        return manifest["optional"], optional_job
    if stage == "symbolic":
        return manifest["tiny"][:36], symbolic_job
    if stage == "historical":
        archive, refs = load_archive()
        retained = {
            r["name"]: r for label in ("heldout", "larger") for r in refs[label]
        }
        known = {
            r["name"]: Q(r["U_NA"])
            for r in retained.values()
            if r["NA_exact_reference"] or r["certificate"] == "EXACT_BOUND_MATCH"
        }
        known.update(
            {
                r["name"]: Q(r["NA_interval"][0])
                for r in read(ARCHIVE / "structural_generalization/results.json")[
                    "results"
                ]
                if r["NA_interval"][0] == r["NA_interval"][1]
            }
        )
        repair = {
            r["id"]: r for r in read(PHASE2 / "capacity_repair/results.json")["rows"]
        }
        return [
            (
                archive[r["id"]][0],
                r["population"],
                sha(archive[r["id"]][3]),
                r,
                repair.get(r["id"]),
                known.get(r["id"]),
                retained.get(r["id"]),
                p,
            )
            for r in read(PHASE2 / "historical/results.json")["rows"]
        ], historical_job
    if stage == "workflows":
        return read(PHASE2 / "workflows/results.json")["rows"], workflow_job
    key = "fresh" if stage == "heldout" else stage
    return [(x, stage, p) for x in manifest[key]], job


def run(stage, out, protocol, external=None):
    p = read(protocol)
    identity = {
        "source": source(),
        "protocol": fingerprint(p),
        "python": platform.python_version(),
        "ortools": version("ortools"),
    }
    if stage == "freeze":
        if (out / "source_identity.json").exists():
            if read(out / "source_identity.json") != identity:
                raise ValueError("Incompatible frozen source")
            return
        write(out / "manifest.json", wire_json(populations(p)))
        write(out / "source_identity.json", identity)
        write(out / "protocol.json", p)
        write(
            out / "environment.json",
            {
                "platform": platform.platform(),
                "python": identity["python"],
                "ortools": identity["ortools"],
                "z3": "system libz3 C API",
                "processes": p["workers"],
                "threads_per_solver": 1,
            },
        )
        write(
            out / "preregistration.json",
            {
                "manifest": sha(out / "manifest.json"),
                "source_identity": identity,
                "protocol": sha(out / "protocol.json"),
                "prior": sha(PRIOR / "delivery/SHA256SUMS"),
                "external": None if external is None else external_inputs(external),
                "holds": {
                    "fresh": "confirmatory",
                    "archived": "retrospective",
                    "development": "development",
                },
            },
        )
        (out / "preregistration.sha256").write_text(
            f"{sha(out / 'preregistration.json')}  preregistration.json\n"
        )
        print(
            "Frozen",
            [(k, len(v)) for k, v in read(out / "manifest.json").items()],
            flush=True,
        )
        return
    frozen = read(out / "preregistration.json")
    if (
        identity != frozen["source_identity"]
        or sha(out / "manifest.json") != frozen["manifest"]
    ):
        raise ValueError("Frozen source or instance manifest changed")
    if stage == "external":
        if external is None:
            raise ValueError("Provide --psplib with the official J30 files")
        official = external_inputs(external)
        if frozen["external"] is not None and official != frozen["external"]:
            raise ValueError("Changed official inputs")
        preflight = {
            "official": official,
            "selection": "one per group: 1 + (7p + 4) mod 10",
        }
        if (out / "external-preregistration.json").exists():
            assert read(out / "external-preregistration.json") == preflight
        else:
            write(out / "external-preregistration.json", preflight)
        tasks, fn = list(external_cases(external)), external_job
    else:
        tasks, fn = payload(stage, read(out / "manifest.json"), p)
    report = checkpoint(
        out,
        stage,
        tasks,
        fn,
        p,
        fingerprint(
            frozen
            | {
                "stage": stage,
                "external_run": external_inputs(external)
                if stage == "external"
                else None,
            }
        ),
    )
    print(stage, len(report["rows"]), f"{report['wall_seconds']:.3f}s", flush=True)


def smoke(out):
    p = compulsory()
    t = prepare_tree(p.model, relax_capacity=True)
    interval = energy_query(p, t, (3, 3))
    assert (
        verify_interval(p, (3, 3), interval)
        == "COMPULSORY_INTERVAL_INFEASIBILITY_VERIFIED"
    )
    c = dispatch_policy(p)
    q = {"objective": "robust"}
    cert = issue(p, q, c["starts"])
    assert cert["lower"] == cert["upper"] == 4
    verdict = verify_interval_certificate(p, q, cert)
    sample = observation_delay()
    try:
        verify_policy(sample, ((0, 1, 1, inf), (0, 1, inf, 1)))
    except ValueError as error:
        assert str(error) == "ORIGINAL_NONANTICIPATIVITY"
    else:
        raise AssertionError("Anticipative delayed probe accepted")
    causal = dispatch_policy(sample, order="protected")
    delays = verify_policy(sample, causal["starts"], mode="robust")
    conflicts = minimal_conflicts(({0}, {1}, {2}), ((1,), (1,), (1,)), (2,))
    assert conflicts == ((0, 1, 2),)
    union = obligation_unions(
        ((0, 0, 1),), (0,), ({0}, {1}, {2}), ((1,), (1,), (1,)), (2,), ((0,),)
    )
    assert union["feasible"]
    shared = shared_witness()
    target = (Q(7, 2),) * 2
    shared_cut = energy_query(
        shared, prepare_tree(shared.model, relax_capacity=True), target, exhaustive=True
    )
    verify_interval(shared, target, shared_cut)
    shared_policy = dispatch_policy(shared)
    shared_cert = issue(shared, q, shared_policy["starts"])
    assert shared_cert["lower"] == shared_cert["upper"] == 4
    assert symbolic_physical(shared, target, flexible=True) == "UNSAT"
    assert symbolic_physical(shared, (4, 4), flexible=True) == "SAT"
    out.mkdir(parents=True, exist_ok=True)
    write(
        out / "smoke/results.json",
        wire_json(
            {
                "rows": [
                    {
                        "id": "compulsory",
                        "deadline_3": interval,
                        "interval_certificate": cert,
                        "verified": verdict,
                        "exact": fixed_physical(p, mode="robust"),
                    },
                    {"id": "delay", "actual": delays, "causal": causal},
                    {"id": "higher-order", "conflicts": conflicts, "partition": union},
                    {
                        "id": "shared-witness",
                        "cut": shared_cut,
                        "certificate": shared_cert,
                    },
                ]
            }
        ),
    )
    print("Analytical smoke and advisor demonstration passed", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "smoke", *STAGES))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, default=DOC / "protocol.json")
    parser.add_argument("--psplib", type=Path)
    a = parser.parse_args()
    if a.stage == "smoke":
        smoke(a.out)
    else:
        run(a.stage, a.out, a.protocol, a.psplib)


if __name__ == "__main__":
    main()
