"""Track D runner: analytical validation, repeated admission, scaling, opportunity.

    parsec.py research recovery run RUN --tier development [--workers N]
    parsec.py research recovery verify RUN --tier development
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from random import Random
from time import perf_counter
from types import SimpleNamespace

from .experiments import checkpoint, digest, json_bytes, save
from .recovery import Exact, Model, enumerate_viable, per_world_affordable, verify
from .recovery_admission import (
    CertificateAdmission,
    HybridAdmission,
    conservative,
    fixed_route,
    hard,
)
from .recovery_cases import build, describe, population

ROOT = Path(__file__).resolve().parents[3]
SOURCES = ("openvlharness/parsec_vl/research/recovery.py", "openvlharness/parsec_vl/research/recovery_admission.py",
           "openvlharness/parsec_vl/research/recovery_cases.py", "openvlharness/parsec_vl/research/recovery_study.py")
COUNTS = {"development": 60, "heldout": 120, "stress": 48}
STEPS = 12
LIMITS = {"max_states": 200_000, "timeout": 5.0}


def source_identity():
    return {p: digest((ROOT / p).read_bytes()) for p in SOURCES}


def _proposals(model, paid, support, rng):
    legal = [i for i in range(model.n) if model.legal(i, paid, support)]
    if not legal:
        return []
    out = [(i,) for i in legal]
    out += [tuple(sorted(rng.sample(legal, 2))) for _ in range(min(3, len(legal) * (len(legal) - 1) // 2))] if len(legal) > 1 else []
    rng.shuffle(out)
    return list(dict.fromkeys(out))[:4]


def sequence(instance, seed, *, steps=STEPS):
    """Identical proposal sequence driven by exact labels; every method answers every query."""
    rng = Random(seed)
    m = Model(instance)
    actual = rng.randrange(len(instance.worlds))
    exact = Exact(instance, **LIMITS)
    incremental = Exact(instance, persistent=True, **LIMITS)
    reuse = CertificateAdmission(instance, repair=False, **LIMITS)
    repair = CertificateAdmission(instance, repair=True, **LIMITS)
    hybrid = HybridAdmission(instance, **LIMITS)
    paid, support = frozenset(), m.root_support()
    root_status = exact.solve(paid, support)[0]
    if root_status != "FEASIBLE":
        return {"root": root_status, "queries": []}
    reuse.initialise(paid, support)
    repair.initialise(paid, support)
    hybrid.initialise(paid, support)
    queries = []
    maintenance = {"reuse": 0.0, "repair": 0.0, "hybrid": 0.0, "reuse_resync": 0, "repair_resync": 0, "hybrid_resync": 0}
    for step in range(steps):
        if all(m.satisfied(w, paid) for w in support):
            break
        for batch in _proposals(m, paid, support, rng):
            row = {"step": step, "batch": list(batch), "paid": len(paid), "support": len(support),
                   "paid_ids": sorted(paid), "support_ids": list(support)}
            began = perf_counter()
            truth, truth_certs = exact.admissible(paid, support, batch)
            row["fresh_ms"] = 1000 * (perf_counter() - began)
            row["exact"] = truth
            began = perf_counter()
            row["incremental"] = incremental.admissible(paid, support, batch)[0]
            row["incremental_ms"] = 1000 * (perf_counter() - began)
            for name, method in (("reuse", reuse), ("repair", repair), ("hybrid", hybrid)):
                began = perf_counter()
                label, certs = method.admit(paid, support, batch)
                row[f"{name}_ms"] = 1000 * (perf_counter() - began)
                row[name] = label
                row[f"{name}_certs"] = certs
            for name, fn in (("hard", hard), ("fixed_route", fixed_route), ("conservative", conservative)):
                began = perf_counter()
                row[name] = fn(m, paid, support, batch)
                row[f"{name}_ms"] = 1000 * (perf_counter() - began)
            began = perf_counter()
            new = paid | set(batch)
            row["per_world"] = (all(m.legal(i, paid, support) for i in batch) and m.affordable(new) and
                                per_world_affordable(instance, new, support, **LIMITS)[0] == "FEASIBLE")
            row["per_world_ms"] = 1000 * (perf_counter() - began)
            queries.append(row)
            if truth == "CERTIFIED_ADMISSIBLE":
                chosen, certs_by_part = batch, row
                break
        else:
            # No proposal admitted: follow the exact recovery action.
            status, cert = exact.solve(paid, support)
            chosen, certs_by_part = (cert["action"],), None
        outcome = tuple(instance.worlds[actual].outcomes[i] for i in chosen)
        new = paid | set(chosen)
        nxt = m.split(support, chosen)[outcome]
        for name, method in (("reuse", reuse), ("repair", repair), ("hybrid", hybrid)):
            began = perf_counter()
            certs = certs_by_part.get(f"{name}_certs") if certs_by_part else None
            if certs is not None:
                method.cert = certs[outcome]
            else:
                from .recovery_admission import restrict

                candidate = restrict(m, method.cert, new, nxt) if method.cert else None
                if candidate is None or not verify(instance, new, nxt, candidate)[0]:
                    method.initialise(new, nxt)
                    maintenance[f"{name}_resync"] += 1
                else:
                    method.cert = candidate
            maintenance[name] += 1000 * (perf_counter() - began)
        paid, support = new, nxt
    for q in queries:
        q.pop("reuse_certs", None)
        q.pop("repair_certs", None)
        q.pop("hybrid_certs", None)
    return {"root": root_status, "actual_world": actual, "queries": queries, "maintenance_ms": maintenance,
            "counters": {"reuse": vars(reuse.c), "repair": vars(repair.c), "hybrid_fallbacks": hybrid.fallbacks},
            "incremental_memo": len(incremental.memo)}


def analytical_row(instance):
    m = Model(instance)
    status, cert = Exact(instance, **LIMITS).solve()
    pw, labels = per_world_affordable(instance, **LIMITS)
    return {"name": instance.name, "exact": status, "per_world": pw, "enumerated": enumerate_viable(instance),
            "certificate_verified": verify(instance, frozenset(), m.root_support(), cert)[0] if cert else None,
            "describe": describe(instance)}


def opportunity(instance):
    """Exact robust optimum vs fixed routes, protected greedy and generic rollout (single worker)."""
    from .recovery import Operational
    from .recovery_admission import fixed_route_sets

    m = Model(instance)
    op = Operational(instance, max_states=200_000, timeout=60)
    began = perf_counter()
    optimum, status = op.optimum()
    out = {"optimum": optimum, "status": status, "optimum_seconds": perf_counter() - began}
    if optimum is None:
        return out
    sets = fixed_route_sets(m, m.root_support())
    out["fixed_route"] = Operational(instance, allowed=set().union(*sets.values()), max_states=200_000,
                                     timeout=60).optimum()[0]
    combined = op.greedy(lambda o: o.duration + 250 * o.cost)
    policies = {"cheapest": op.greedy(lambda o: o.cost), "fastest": op.greedy(lambda o: o.duration),
                "combined": combined}
    policies["rollout1"] = op.rollout(combined)
    policies["rollout2"] = op.rollout(policies["rollout1"])
    for name, policy in policies.items():
        began = perf_counter()
        out[name] = op.evaluate(policy)
        out[f"{name}_seconds"] = perf_counter() - began
    return out


def d1_row(instance):
    from .recovery import d1_certificate

    m = Model(instance)
    reveal = [i for i, o in enumerate(instance.ops) if o.name.startswith("q")]
    status, cert = d1_certificate(instance, frozenset(), m.root_support(), reveal, **LIMITS)
    return {"status": status, "verified": verify(instance, frozenset(), m.root_support(), cert)[0] if cert else None}


def root_profile(instance):
    out = {}
    for name, persistent in (("fresh", False),):
        solver = Exact(instance, persistent=persistent, **LIMITS)
        began = perf_counter()
        status, cert = solver.solve()
        out = {"status": status, "seconds": perf_counter() - began, "states": solver.stats.states,
               "certificate_nodes": _nodes(cert)}
    return out


def _nodes(cert):
    return 0 if cert is None else 1 + sum(_nodes(c) for c in cert.get("children", {}).values())


def job(args):
    instance, tier = args
    began = perf_counter()
    if tier == "analytical":
        out = analytical_row(instance)
    else:
        out = {"name": instance.name, "describe": describe(instance), "root": root_profile(instance)}
        if out["root"]["status"] != "LIMIT":
            out["d1"] = d1_row(instance)
            if tier != "stress":
                out["opportunity"] = opportunity(instance)
            out["sequences"] = [sequence(instance, seed) for seed in range(3 if tier != "stress" else 1)]
    out["seconds"] = perf_counter() - began
    return out


def instances(tier):
    if tier == "analytical":
        from .recovery_witnesses import witnesses

        return witnesses()
    if tier == "stress":
        sizes = ((7, 3, 2), (9, 4, 2), (11, 5, 2), (12, 6, 2))
        return [build(f, 33331, i, pool_size=sizes[i // 12][0], worlds=sizes[i // 12][1],
                      requirements=sizes[i // 12][2]) for i, f in enumerate(_stress_families())]
    return population(tier, COUNTS[tier])


def _stress_families():
    from .recovery_cases import FAMILIES

    return [FAMILIES[i % len(FAMILIES)] for i in range(COUNTS["stress"])]


def run(out: Path, tier: str, workers: int):
    cases = instances(tier)
    ident = digest(json_bytes({"tier": tier, "names": [c.name for c in cases], "sources": source_identity(),
                               "limits": LIMITS, "steps": STEPS}))
    path = out / tier
    meta = path / "identity.json"
    if meta.exists() and json.loads(meta.read_bytes())["identity"] != ident:
        raise ValueError(f"Resume mismatch in {path}")
    if not meta.exists():
        save(meta, {"identity": ident, "tier": tier, "sources": source_identity(), "limits": LIMITS,
                    "argv": sys.argv, "started": datetime.now(UTC).isoformat()})
    todo = [c for c in cases if not (path / "raw" / f"{c.name}.json").exists()]
    with ProcessPoolExecutor(workers) as pool:
        futures = {pool.submit(job, (c, tier)): c for c in todo}
        for future in as_completed(futures):
            c = futures[future]
            result = future.result()
            checkpoint(path / "raw" / f"{c.name}.json", ident, SimpleNamespace(name=c.name), lambda _, r=result: r)
    rows = [json.loads((path / "raw" / f"{c.name}.json").read_bytes())["result"] for c in cases]
    save(path / "results.json", {"identity": ident, "tier": tier, "results": rows, "finished": datetime.now(UTC).isoformat()})
    print(f"{tier}: {len(rows)} verified workloads", flush=True)


def verify_tier(out: Path, tier: str):
    path = out / tier
    data = json.loads((path / "results.json").read_bytes())
    for row in data["results"]:
        raw = json.loads((path / "raw" / f"{row['name']}.json").read_bytes())
        if raw["identity"] != data["identity"] or raw["sha256"] != digest(json_bytes(row)):
            raise ValueError(f"Checkpoint mismatch for {row['name']}")
    return data["results"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("run", "verify"):
        p = sub.add_parser(name)
        p.add_argument("out", type=Path)
        p.add_argument("--tier", choices=("analytical", "development", "heldout", "stress"), required=True)
        if name == "run":
            p.add_argument("--workers", type=int, default=8)
    args = parser.parse_args(argv)
    if args.action == "run":
        run(args.out, args.tier, args.workers)
    else:
        print(f"Verified {len(verify_tier(args.out, args.tier))} {args.tier} checkpoints")
    return 0
