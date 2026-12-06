"""Reproducible Phase 2 execution with per-base checkpoints."""

import argparse
import os
import platform
import subprocess
from collections import defaultdict
from dataclasses import replace
from fractions import Fraction as Q
from importlib.metadata import version
from itertools import combinations, product
from math import inf
from pathlib import Path
from time import perf_counter

from .normalform_bottleneck import critical_budgets, expected, scan, sweep, verify_sweep
from .normalform_cases import caps, manifest
from .normalform_historical import historical_case, load_archive, recognize, repair
from .normalform_model import (
    BackboneModel,
    Operation,
    World,
    decode,
    dominate,
    normalize,
    oracle,
    realize_events,
    replay,
)
from .normalform_reference import flexible_grid, physical_sat
from .progressive_closure import candidate_deadlines
from .progressive_closure import solve as phase1_solve
from .progressive_model import decode as phase1_decode
from .progressive_model import fits
from .progressive_oracle import prepare, propagate
from .progressive_reference import event_search, exhaustive
from .progressive_study import (
    checkpoint,
    fingerprint,
    json_ready,
    numeric,
    read,
    sha,
    write,
)

HERE = Path(__file__).resolve().parent
DOC = Path("docs/icaps2027/progressive_phase2")
PRIOR = Path("outputs/parsec_vl/icaps2027-progressive/phase1-20261203-r3")
LEGACY = Path("outputs/parsec_vl/icaps2027-closure/attempt2-20261202-r4")


def wire_json(obj):
    if isinstance(obj, (set, frozenset)):
        return sorted(obj)
    if isinstance(obj, dict):
        return {k: wire_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [wire_json(x) for x in obj]
    return json_ready(obj)


def source_hashes():
    important = (
        list(HERE.glob("normalform_*.py"))
        + list(HERE.glob("progressive_*.py"))
        + [
            HERE / x
            for x in (
                "reference.py",
                "matched_reference.py",
                "gated_tail_closure.py",
                "gated_tail_integer_reference.py",
            )
        ]
    )
    return {p.name: sha(p) for p in sorted(important)}


def summary(row):
    if "selected" in row:
        return {k: v for k, v in row.items() if k not in ("selected", "frontier")} | {
            "minimum_budget": row["selected"]["minimum_total_budget"],
            "starts": row["selected"]["original_starts"],
            "metrics": row["selected"]["actual"],
            "initial": row["frontier"][0] if row["frontier"] else None,
        }
    return row


def ref_outcome(structural, reference):
    if reference["status"] == "OPTIMAL":
        if (
            structural["status"] != "OPTIMAL"
            or structural["objective"] != reference["objective"]
        ):
            raise ValueError(
                {"structural": structural, "independent_CP_SAT": reference}
            )
    elif reference["status"] == "INFEASIBLE" and structural["status"] == "OPTIMAL":
        raise ValueError("Independent physical arm rejects a recovered feasible policy")


def fresh_job(task):
    item, p, run = task
    facts = item["factors"]
    if item["instance"] is None:
        return [
            {
                "id": facts["id"],
                "status": "UNSUPPORTED",
                "reason": facts["id"],
                "factors": facts,
            }
        ]
    g = decode(item["instance"])
    if facts.get("family") == "capacity":
        flex = flexible_grid(g, seconds=p["flex_seconds"], states=p["flex_states"])
        relaxed = normalize(g, relax_capacity=True)
        forced = flexible_grid(
            g,
            seconds=p["flex_seconds"],
            states=p["flex_states"],
            fixed_backbone=relaxed.backbone_starts,
        )
        return [
            {
                "id": g.identity,
                "factors": facts,
                "status": "CAPACITY_CONTROL",
                "flexible": flex,
                "earliest": forced,
                "normalized_relaxation": expected(relaxed)["objective"],
            }
        ]
    result = []
    for level in (
        (Q(), Q(1, 4), Q(1))
        if run == "fresh_benchmarks"
        else (numeric(facts["alpha"]),)
    ):
        model = replace(g, budget=caps(g, level))
        n = normalize(model)
        s = prepare(n.residual)
        a = tuple(Q((w % 3) - 1, 2) for w in range(len(s.floors)))
        b = tuple(Q(2 + w % 3, 2) for w in range(len(s.floors)))
        arms = {}
        for mode, offset, slope in (
            ("robust", None, None),
            ("affine_charge", a, b),
            ("lex", None, None),
        ):
            # Affine weighted charge and common worst-case are distinctly optimized.
            row = sweep(n, offset=offset, slope=slope, objective=mode, prepared=s)
            checked = verify_sweep(n, row, comprehensive="threshold")
            cp = (
                physical_sat(
                    n,
                    offset=offset,
                    slope=slope,
                    objective=mode,
                    seconds=p["generic_seconds"],
                )
                if mode != "lex"
                else None
            )
            if cp is not None:
                ref_outcome(row, cp)
            arms[mode] = {
                "result": summary(row),
                "physical_cp_sat": cp,
                "certificate": checked,
            }
        exp = expected(n)
        exp_cp = physical_sat(n, objective="expected", seconds=p["generic_seconds"])
        ref_outcome(exp, exp_cp)
        pkg = expected(n, method="package_sat", seconds=p["generic_seconds"])
        if (
            pkg["status"] == exp["status"] == "OPTIMAL"
            and pkg["objective"] != exp["objective"]
        ):
            raise ValueError("Package CP-SAT contradicts expected solver")
        lo = normalize(replace(model, budget=None))
        loose = sweep(lo, offset=a, slope=b, objective="affine_charge", frontier=False)
        capped = arms["affine_charge"]["result"]
        worst = arms["robust"]["result"]
        initial = worst.get("initial") or next(iter(worst.get("frontier", ())), None)
        loose_robust = sweep(lo, frontier=False)
        pure_affine = sweep(n, offset=a, slope=b, frontier=False)
        result.append(
            {
                "id": g.identity,
                "status": exp["status"],
                "factors": facts,
                "alpha": level,
                "penalty": model.penalty,
                "budget": model.budget,
                "arms": arms,
                "expected": {k: v for k, v in exp.items() if k != "residual"},
                "expected_cp_sat": exp_cp,
                "package_sat_status": pkg["status"],
                "strict_affine_loss": capped["status"] == "OPTIMAL"
                and capped["objective"] > loose["objective"],
                "strict_robust_loss": worst["status"] == "OPTIMAL"
                and worst["objective"] > loose_robust["objective"],
                "binding_at_floor": initial is not None and not initial["affordable"],
                "binding_coordinates": tuple(
                    i
                    for i, (x, y) in enumerate(
                        zip(initial["minimum_total_budget"], model.budget)
                    )
                    if x > y
                )
                if initial
                else (),
                "charge_sensitive": capped["status"] == "OPTIMAL"
                and pure_affine["status"] == "OPTIMAL"
                and capped["scalar"] > pure_affine["scalar"]
                and capped["metrics"]["expected_charge"]
                < pure_affine["selected"]["actual"]["expected_charge"],
                "separation_dates": n.residual.calendar(),
                "permanent_pairs": sum(
                    s.separation[w][v] == inf
                    for w in range(len(g.worlds))
                    for v in range(w)
                ),
            }
        )
    return result


def normalization_job(task):
    item, p = task
    g = decode(item["instance"])
    n = normalize(g)
    optimum = expected(n)
    ref = flexible_grid(g, seconds=p["flex_seconds"], states=p["flex_states"])
    grid_fixed = flexible_grid(
        g,
        seconds=p["flex_seconds"],
        states=p["flex_states"],
        fixed_backbone=n.backbone_starts,
    )
    delayed = flexible_grid(
        g, seconds=p["flex_seconds"], states=p["flex_states"], observation_delay=1
    )
    if ref["status"] == "EXACT_ON_GRID" and (
        optimum["status"] != "OPTIMAL" or ref["objective"] != optimum["objective"]
    ):
        raise ValueError({"id": g.identity, "flex": ref, "normalized": optimum})
    dominated = None
    if delayed["status"] == "EXACT_ON_GRID":
        dominated = dominate(n, delayed["starts"])
    if (
        grid_fixed["status"] == "EXACT_ON_GRID"
        and grid_fixed["objective"] != optimum["objective"]
    ):
        raise ValueError("Fixed-grid and exact normalized objective differ")
    return [
        {
            "id": g.identity,
            "factors": item["factors"],
            "normalized": {k: v for k, v in optimum.items() if k != "residual"},
            "independent_flexible": ref,
            "strategy_fixed": grid_fixed,
            "strategy_delayed": delayed,
            "dominated": None if dominated is None else dominated["actual"],
            "earliest_backbone": n.backbone_starts,
            "history": n.observations,
            "calendar": n.residual.calendar(),
        }
    ]


def deadline_job(task):
    item, p = task
    g = replace(decode(item["instance"]), budget=None, penalty=0)
    n = normalize(g)
    reference = flexible_grid(
        g,
        seconds=p["flex_seconds"],
        states=p["flex_states"] * 3,
        fixed_backbone=n.backbone_starts,
    )
    if reference["status"] != "EXACT_ON_GRID":
        return [
            {"id": g.identity, "status": reference["status"], "reference": reference}
        ]
    data = []
    original = reference["metrics"]["completion"]
    for label, D in (
        ("witness", original),
        ("tighten", (original[0] - 1, *original[1:])),
    ):
        row = oracle(n, D)
        prop = oracle(n, D, method="propagation")
        if row["status"] != prop["status"] or row["bounds"] != prop["bounds"]:
            raise ValueError("Direct and propagated greatest table differ")
        if any(t < f for t, f in zip(D, n.residual.backbone_floors)):
            complete = {"status": "EXACT", "greatest": None, "legal_tables": 0}
        else:
            complete = exhaustive(n.residual, D, maximum=750000)
        if complete["status"] == "EXACT" and complete["greatest"] != row.get("starts"):
            raise ValueError("Physical grid contradicts greatest table")
        data.append(
            {
                "id": g.identity,
                "query": label,
                "status": row["status"],
                "deadlines": D,
                "oracle": row,
                "propagated_bounds": prop["bounds"],
                "exhaustive": complete,
                "original_feasible_schedule": reference["starts"],
            }
        )
    return data


def hardness_job(task):
    item, p = task
    g = decode(item["instance"])
    d = item["factors"]
    edges = {frozenset(e) for e in d["edges"]}
    contains = any(
        all(frozenset(e) in edges for e in combinations(vertices, 2))
        for vertices in combinations(range(d["vertices"]), d["k"])
    )
    ref = physical_sat(
        normalize(g),
        objective="chance",
        chance_deadline=d["deadline"],
        seconds=p["generic_seconds"],
    )
    target = numeric(d["q"])
    if ref["status"] == "OPTIMAL" and (ref["objective"] >= target) != contains:
        raise ValueError("Independent clique and physical chance schedule differ")
    return [
        {
            "id": g.identity,
            "graph": d,
            "clique_exists": contains,
            "cp_sat": ref,
            "target": target,
        }
    ]


def witness_job(task):
    item, p = task
    g = decode(item["instance"])
    if g.errors():
        return [{"id": g.identity, "status": "UNSUPPORTED", "reasons": g.errors()}]
    if not g.ample():
        return fresh_job((item | {"factors": {"family": "capacity"}}, p, "witnesses"))
    n = normalize(g)
    result = expected(n)
    row = sweep(n)
    d = {
        "id": g.identity,
        "status": result["status"],
        "result": {k: v for k, v in result.items() if k != "residual"},
        "bottleneck": row,
        "critical": critical_budgets(g),
        "verification": verify_sweep(n, row),
        "history": n.observations,
        "earliest_backbone": n.backbone_starts,
        "calendar": n.residual.calendar(),
    }
    if g.identity == "survival":
        local = flexible_grid(
            g, contract="LOCAL_COMPLETION_EVENT", seconds=2, states=30000
        )
        local_robust = flexible_grid(
            g,
            contract="LOCAL_COMPLETION_EVENT",
            objective="robust",
            seconds=2,
            states=30000,
        )
        info = realize_events(n, row["selected"]["starts"])
        expected_info = replay(g, info, contract="INFORMATION_EVENT")
        independent_info = flexible_grid(
            g, contract="INFORMATION_EVENT", seconds=2, states=30000
        )
        if (
            result["objective"],
            local["objective"],
            row["objective"],
            local_robust["objective"],
            expected_info["objective"],
            independent_info["objective"],
        ) != (11, Q(23, 2), 11, 12, 11, 11):
            raise ValueError("Survival opportunity values differ")
        d["contracts"] = {
            "information_event": expected_info,
            "independent_information_event": independent_info,
            "strict_local": local,
            "strict_local_robust": local_robust,
        }
    return [d]


def make_fixed(model):
    """Embed Phase 1 physically prescribed probes without changing their starts."""
    H = frozenset(i for i, o in enumerate(model.operations) if o.fixed is not None)
    labels = {e.probe: e.blocks for e in model.observations}
    ops = tuple(Operation(o.identity, o.costs, o.parents) for o in model.operations)
    worlds = tuple(
        World(
            w.mass,
            w.required,
            tuple(o.duration for o in model.operations),
            tuple(str(labels[i][v]) if i in labels else "ok" for i in range(len(ops))),
            tuple(
                (r if r != inf else None)
                for r in (model.release(v, i) for i in range(len(ops)))
            ),
        )
        for v, w in enumerate(model.worlds)
    )
    return BackboneModel(
        model.identity, ops, worlds, H, model.budget, model.penalty, model.semantics
    )


def tuple_compare(n, s, a, b):
    prep = prepare(n.residual)
    choices = candidate_deadlines(prep)
    best = (None, None)
    count = 0
    for D in product(*choices):
        count += 1
        table = propagate(n.residual, D)
        paid = [tuple(i for i, t in enumerate(row) if t != inf) for row in table]
        spend = [
            tuple(c + h for c, h in zip(n.residual.charge(indices), n.backbone_charge))
            for indices in paid
        ]
        if any(not fits(c, n.original.budget) for c in spend):
            continue
        ends = tuple(
            max(
                prep.floors[w] if not world.required else n.residual.evidence_floor(w),
                max(
                    (
                        table[w][i] + n.residual.operations[i].duration
                        for i in world.required
                    ),
                    default=0,
                ),
            )
            for w, world in enumerate(n.residual.worlds)
        )
        expected_charge = sum(p * c[0] for p, c in zip(n.original.mass(), spend))
        vals = (
            max(ends),
            max((t - x) / Q(y) for t, x, y in zip(ends, a, b)) + s * expected_charge,
        )
        best = tuple(v if old is None else min(old, v) for v, old in zip(vals, best))
    return best, count


def regression_job(task):
    item, measures, _p = task
    raw = phase1_decode(item["instance"])
    out = []
    for old in measures:
        case = replace(raw, semantics=old["variant"], penalty=old["lambda"])
        structural = phase1_solve(case)
        if (
            structural["status"] != "OPTIMAL"
            or structural["upper"] != Q(old["structural"]["upper"])
            or structural["metrics"]["paid"]
            != tuple(tuple(r) for r in old["structural"]["metrics"]["paid"])
        ):
            raise ValueError(
                "Prior exact progressive value or paid identity regression"
            )
        n = normalize(make_fixed(case))
        a = tuple(Q(j % 2) for j in range(len(case.worlds)))
        b = tuple(Q(1 + j % 3) for j in range(len(case.worlds)))
        first = sweep(n, objective="robust")
        second = sweep(n, offset=a, slope=b, objective="affine_charge")
        want, count = tuple_compare(n, case.penalty, a, b)
        if want != (first["objective"], second["objective"]):
            raise ValueError(
                "Reconstructed exploratory objective regression differs from independent tuples"
            )
        out.append(
            {
                "id": case.identity,
                "variant": case.semantics,
                "lambda": case.penalty,
                "objective": structural["upper"],
                "old": old["structural"]["upper"],
                "paid": structural["metrics"]["paid"],
                "floors": prepare(case).floors,
                "robust": summary(first),
                "affine": summary(second),
                "tuple_count": count,
            }
        )
    return out


def info_job(task):
    item, _p = task
    g = decode(item["instance"])
    views = {}
    for mode in ("progressive", "final", "perfect"):
        try:
            n = normalize(g, information=mode)
        except ValueError as error:
            views[mode] = {
                "status": "TRANSFORMED_INFORMATION_MODEL_ONLY",
                "reason": str(error),
            }
            continue
        e, r = expected(n), sweep(n, frontier=False)
        views[mode] = {
            "expected": e.get("objective"),
            "robust": r.get("objective"),
            "floors": prepare(n.residual).floors,
            "charge": e.get("metrics", {}).get("expected_charge"),
        }
    if all(arm.get("expected") is not None for arm in views.values()) and not (
        views["perfect"]["expected"]
        <= views["progressive"]["expected"]
        <= views["final"]["expected"]
    ):
        raise ValueError("Information refinement reverses objective monotonicity")
    return [{"id": g.identity, "information": views, "critical": critical_budgets(g)}]


def scaling_job(task):
    item, p = task
    g = decode(item["instance"])
    n = normalize(g)
    results = []
    m = len(g.worlds)
    for repeat in range(p["scaling_repetitions"]):
        rows = {}
        methods = ("fixed", "frontier", "scan", "physical")
        order = methods[repeat:] + methods[:repeat]
        for arm in order:
            start = perf_counter()
            if arm == "scan":
                answer = (
                    scan(n)
                    if m <= 32
                    else {
                        "status": "UNSUPPORTED",
                        "reason": "PROSPECTIVE_REPEATED_ORACLE_WORLD_CAP",
                    }
                )
            elif arm == "physical":
                answer = physical_sat(n, seconds=p["generic_seconds"], max_cells=50000)
                if "metrics" in answer:
                    answer = {
                        k: v
                        for k, v in answer.items()
                        if k not in ("starts", "metrics")
                    }
            else:
                answer = sweep(n, objective="affine_charge", frontier=arm == "frontier")
                if arm == "frontier":
                    verified = perf_counter()
                    result = verify_sweep(n, answer, comprehensive="threshold")
                    verification = perf_counter() - verified
                else:
                    result = None
                    verification = 0
                answer = summary(answer) | {
                    "verification_s": verification,
                    "certificate": result,
                }
            rows[arm] = answer | {"wall_s": perf_counter() - start}
        exact = {r["objective"] for r in rows.values() if r["status"] == "OPTIMAL"}
        if len(exact) > 1:
            raise ValueError("Scaling comparator objective mismatch")
        results.append(
            {
                "id": g.identity,
                "factors": item["factors"],
                "repetition": repeat,
                "arms": rows,
            }
        )
    return results


def historical_job(task):
    model, pop, previous, source = task
    return [historical_case(model, pop, previous, source)]


def repair_job(task):
    inst, row, p, group = task
    model, _, _, _ = recognize(inst)
    results = {}
    for type_, sets in (("restricted", row["paid"]), ("full", None)):
        results[type_] = repair(
            inst,
            model,
            Q(row["normalized_lower"]),
            paid=sets,
            seconds=p["repair_seconds"],
            states=p["repair_states"],
        )
        if (
            group == "negative"
            and results[type_]["status"] == "FOUND_CERTIFIED_ORIGINAL_OPTIMUM"
        ):
            raise ValueError(
                "A strict archived lower-gap control returned a contradictory optimum"
            )
    return [
        {
            "id": inst.name,
            "group": group,
            "bound": row["normalized_lower"],
            "arms": results,
        }
    ]


def dynamic_job(task):
    item, old, p = task
    g = replace(phase1_decode(item["instance"]), information=old["information"])
    result = event_search(
        g, seconds=p["extension_seconds"], states=p["extension_states"]
    )
    if result["status"] == "EXACT" and result["objective"] != Q(
        old["structural"]["upper"]
    ):
        raise ValueError("Extended dynamic reference differs")
    return [
        {
            "id": g.identity,
            "information": old["information"],
            "reference": result,
            "expected": old["structural"]["upper"],
        }
    ]


def prior_compare_data(prior):
    data = read(prior / "generation_manifest.json")
    principal = defaultdict(list)
    for phase in ("frozen_validation", "binding_stress"):
        for item in read(prior / phase / "results.json")["rows"]:
            principal[item["identity"]].append(item)
    return data, principal


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    phases = (
        "freeze",
        "witnesses",
        "development",
        "normalization",
        "deadline-audit",
        "bottleneck",
        "hardness",
        "historical",
        "repair",
        "information",
        "scaling",
        "dynamic-reference",
        "phase1-regression",
    )
    ap.add_argument("stage", choices=phases)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--protocol", type=Path, default=DOC / "protocol.json")
    ap.add_argument("--prior", type=Path, default=PRIOR)
    args = ap.parse_args(argv)
    p = read(args.protocol)
    installed = version("ortools")
    if installed != p["integer_version"]:
        raise ValueError("Pinned comparator version mismatch")
    out = args.out
    identity = {
        "files": source_hashes(),
        "protocol": fingerprint(p),
        "python": platform.python_version(),
        "ortools": installed,
    }
    m = out / "generation_manifest.json"
    if args.stage == "freeze":
        if m.exists():
            if read(out / "source_identity.json") != identity:
                raise ValueError("Resume source identity differs")
            print("Frozen identity retained", flush=True)
            return
        cases = wire_json(manifest(p))
        for group in cases.values():
            for item in group:
                item["sha256"] = fingerprint(
                    item["instance"]
                    if item["instance"] is not None
                    else item["factors"]
                )
        for name, data in (
            ("generation_manifest", cases),
            ("source_identity", identity),
            ("protocol", p),
            (
                "environment",
                {
                    "python": platform.python_version(),
                    "cpu_count": len(os.sched_getaffinity(0)),
                    "ortools": installed,
                    "processes": p["workers"],
                    "solver_threads": 1,
                    "platform": platform.platform(),
                },
            ),
            (
                "preregistration",
                {
                    "manifest": fingerprint(cases),
                    "source": identity,
                    "phase": "2026-12-04 Phase 2",
                    "git_head": subprocess.run(
                        ("git", "rev-parse", "HEAD"),
                        capture_output=True,
                        text=True,
                        check=False,
                    ).stdout.strip(),
                },
            ),
        ):
            target = out / (name + ".json")
            write(target, data)
            (out / (name + ".sha256")).write_text(f"{sha(target)}  {target.name}\n")
        print("Frozen", [(key, len(value)) for key, value in cases.items()], flush=True)
        return
    if (
        read(out / "source_identity.json") != identity
        or sha(m) != (out / "generation_manifest.sha256").read_text().split()[0]
    ):
        raise ValueError("Phase 2 inputs differ from frozen identity")
    cases = read(m)
    name = args.stage
    tag = fingerprint({"source": identity, "manifest": sha(m)})
    if name in ("historical", "repair"):
        path, original = load_archive()
        if name == "historical":
            task = [
                (inst, pop, ref, sha(file)) for inst, pop, ref, file in path.values()
            ]
            worker = historical_job
        else:
            h = read(out / "historical/results.json")["rows"]
            original_exact = original["archived_primary"]
            positive = [
                x
                for x in h
                if x["id"] in original_exact
                and x["status"] == "VALID_ORIGINAL_LOWER_BOUND"
                and Q(x["normalized_lower"]) == Q(original_exact[x["id"]])
            ]
            negative = [
                x
                for x in h
                if x["id"] in original_exact
                and Q(x["normalized_lower"]) < Q(original_exact[x["id"]])
            ]
            task = [
                (path[x["id"]][0], x, p, label)
                for label, rows in (("positive", positive), ("negative", negative))
                for x in rows
            ]
            write(
                out / "capacity_repair/cohort.json",
                {
                    "positive": [x["id"] for x in positive],
                    "negative": [x["id"] for x in negative],
                    "exact_source": "icaps2027-publication/final/heldout/results.json → rows.adopted.status=EXACT",
                    "archived_exact_population": len(original_exact),
                },
            )
            worker = repair_job
            name = "capacity_repair"
    elif name in ("phase1-regression", "dynamic-reference"):
        prior, data = prior_compare_data(args.prior)
        keys = prior["main"]
        all_models = {
            item["instance"]["identity"]: item for item in (*keys, *prior["stress"])
        }
        tag = fingerprint(
            {"run": tag, "prior_manifest": sha(args.prior / "generation_manifest.json")}
        )
        if name == "phase1-regression":
            task = [(v, data[k], p) for k, v in all_models.items()]
            worker = regression_job
            name = "phase1_regression"
        else:
            group = defaultdict(list)
            for row in read(args.prior / "dynamic_reference/results.json")["rows"]:
                if row["dynamic"]["status"] == "LIMIT_REACHED":
                    group[row["factors"]["family"]].append(row)
            selected = [
                r
                for label in sorted(group)
                for r in sorted(
                    group[label], key=lambda r: (r["factors"]["worlds"], r["id"])
                )[:4]
            ]
            task = [(all_models[old["id"]], old, p) for old in selected]
            worker = dynamic_job
            name = "dynamic_reference"
    elif name == "information":
        task = [
            (item, p)
            for item in cases["fresh_benchmarks"]
            if item["factors"]["family"] in ("backbone", "timing")
            and int(item["instance"]["identity"].split("-")[-1]) % 2 == 0
        ]
        worker = info_job
    elif name in ("development", "bottleneck"):
        name = "development" if name == "development" else "fresh_benchmarks"
        task = [(item, p, name) for item in cases[name]]
        worker = fresh_job
    else:
        name = name.replace("-", "_")
        worker = {
            "normalization": normalization_job,
            "deadline_audit": deadline_job,
            "hardness": hardness_job,
            "witnesses": witness_job,
            "scaling": scaling_job,
        }[name]
        task = [(item, p) for item in cases[name]]
    result = checkpoint(out, name, task, worker, p, tag)
    print(name, len(result["rows"]), f"{result['wall_seconds']:.3f}s", flush=True)


if __name__ == "__main__":
    main()
