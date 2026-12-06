"""T1–T8 recognition and certificates using the original adopted event contract."""

import csv
import json
from fractions import Fraction as Q
from math import inf
from pathlib import Path
from time import perf_counter

from .matched_reference import MatchedReference
from .normalform_bottleneck import certify_expected, expected
from .normalform_model import (
    BackboneModel,
    Operation,
    World,
    normalize,
    realize_events,
    replay,
)
from .reference import FAIL

ROOT = Path("outputs/parsec_vl")
ARCHIVE = ROOT / "icaps2027-closeout/run-20261202"
PUB = ROOT / "icaps2027-publication/final"


def load_archive():
    from .instances import decode

    sources = {
        "heldout": PUB / "heldout/manifest.json",
        "larger": PUB / "larger/manifest.json",
        "fresh": ARCHIVE / "structural_generalization/manifest.json",
    }
    with (ARCHIVE / "tables/instance_certificates.csv").open() as f:
        known = {r["name"]: r for r in csv.DictReader(f)}
    original = {}
    for label in ("heldout", "larger"):
        path = ARCHIVE / f"references_{label}/results.json"
        raw = json.loads(path.read_text())["results"]
        original[label] = raw
    archived = json.loads((PUB / "heldout/results.json").read_text())["results"]
    original["archived_primary"] = {
        row["name"]: row["rows"]["adopted"]["objective_fraction"]
        for row in archived
        if row["rows"]["adopted"]["status"] == "EXACT"
    }
    indexed = {}
    for population, path in sources.items():
        data = json.loads(path.read_text())["instances"]
        for model in decode(
            {"schema": 1, "instances": data} if isinstance(data, list) else data
        ):
            indexed[model.name] = (model, population, known.get(model.name), path)
    return indexed, original


def recognize(instance):
    ops = instance.operations
    worlds = instance.scenarios
    sets = tuple(frozenset(instance.required(w)) for w in worlds)
    common = frozenset.intersection(*sets)
    sources = {j for op in ops for j, _ in op.when}
    sources.update(
        i for i in range(len(ops)) if len({w.outcomes[i] for w in worlds}) > 1
    )
    backbone = set(sources)
    for i in reversed(range(len(ops))):
        if i in backbone:
            backbone.update(ops[i].dependencies)
    checks = {f"T{k}": True for k in range(1, 9)}
    reasons, permitted = [], []
    if not backbone <= common or any(ops[i].when for i in backbone):
        checks["T1"] = False
        reasons.append("UNSUPPORTED_INFORMATION_SOURCE")
    if any(w.durations != worlds[0].durations for w in worlds):
        checks["T2"] = False
        reasons.append("UNSUPPORTED_ORIGINAL_DURATION_SEMANTICS")
    for w, (world, forced) in enumerate(zip(worlds, sets)):
        for i in forced:
            if world.outcomes[i] == FAIL:
                if ops[i].must_succeed:
                    checks["T3"] = False
                    reasons.append("REQUIRED_SUCCESS_FAILURE")
                else:
                    permitted.append((w, i))
            if any(
                world.outcomes[j] == FAIL and ops[j].must_succeed
                for j in ops[i].dependencies
            ):
                checks["T3"] = False
                reasons.append("INVALID_REQUIRED_ARTIFACT")
    if checks["T3"] and permitted:
        reasons.append("PERMITTED_OBSERVATION_OUTCOME")
    if instance.workers < len(ops) or any(
        sum(o.pool == j for o in ops) > c for j, c in enumerate(instance.capacities)
    ):
        reasons.append("ORIGINAL_CAPACITY_RETAINED_ONLY_IN_REPLAY")
    checks["T5"] = checks["T1"] and checks["T2"] and checks["T3"]
    checks["T7"] = checks["T5"]
    dim = len(instance.actor_budgets)
    model = BackboneModel(
        instance.name,
        tuple(
            Operation(
                o.name,
                (o.cost, *(o.cost if o.actor == a else 0 for a in range(dim))),
                o.dependencies,
                o.when,
                o.speculative,
                o.must_succeed,
                o.pool,
            )
            for o in ops
        ),
        tuple(
            World(w.weight, r, w.durations, w.outcomes, (0,) * len(ops))
            for w, r in zip(worlds, sets)
        ),
        frozenset(backbone),
        (instance.budget, *instance.actor_budgets),
        instance.cost_weight,
        "adopted",
        workers=instance.workers,
        capacities=instance.capacities,
    )
    errors = model.errors()
    if errors:
        checks["T7"] = False
        reasons.extend(errors)
    checks["T4"] = all(not any(world.releases) for world in model.worlds)
    checks["T5"] = all(checks[f"T{k}"] for k in range(1, 5)) and not errors
    checks["T6"] = (
        model.penalty == instance.cost_weight
        and all(
            w.mass == original.weight
            and w.durations == original.durations
            and w.required == frozenset(instance.required(original))
            for w, original in zip(model.worlds, worlds)
        )
        and all(op.costs[0] == source.cost for op, source in zip(model.operations, ops))
    )
    checks["T7"] = checks["T5"]
    checks["T8"] = (
        model.workers == instance.workers
        and model.capacities == instance.capacities
        and model.adoption == "adopted"
    )
    if errors:
        checks["T5"] = False
    return model, checks, tuple(dict.fromkeys(reasons)), permitted


def original_reference(instance):
    return MatchedReference(
        instance, adopted=True, invariant=True, supported_guards=True
    )


def replay_original(instance, model, table):
    """Both table replay and authoritative original event transition replay."""
    timed = replay(model, table, contract="LOCAL_COMPLETION_EVENT")
    ref = original_reference(instance)
    states = []

    def policy(state):
        batches = [
            tuple(i for i, t in enumerate(table[w]) if t == state.time)
            for w in state.support
        ]
        if any(batch != batches[0] for batch in batches):
            raise ValueError("ORIGINAL_EVENT_NONANTICIPATIVITY")
        batch = batches[0]
        if not ref.viable_budget(state, batch):
            raise ValueError("ORIGINAL_ADMISSION")
        states.append((state.time, state.support, batch))
        return batch

    r = ref.solve(policy=policy, max_states=150000, timeout=4)
    value = r.metrics.objective(instance) if r.metrics is not None else None
    if value is None:
        raise ValueError("ORIGINAL_INCOMPLETE_POLICY")
    observed = [set() for _ in instance.scenarios]
    for _, worlds, batch in states:
        for w in worlds:
            observed[w].update(batch)
    if tuple(tuple(sorted(x)) for x in observed) != timed["paid"]:
        raise ValueError("ORIGINAL_TERMINATION_CHANGES_PAYMENT")
    return {
        "objective": value,
        "starts": table,
        "states": states,
        "event_reference_status": r.status,
        "evidence_objective": timed["objective"],
        "spent": timed["spend"],
    }


def historical_case(instance, population, previous, manifest_hash):
    begin = perf_counter()
    g, checks, reasons, negative = recognize(instance)
    row = {
        "id": instance.name,
        "population": population,
        "worlds": len(instance.scenarios),
        "checks": checks,
        "reasons": reasons,
        "permitted_negative": negative,
        "backbone": tuple(sorted(g.backbone)),
        "manifest_sha256": manifest_hash,
        "family": instance.family,
    }
    if not all(checks.values()):
        return row | {"status": "UNSUPPORTED", "lower_bound_valid": False}
    normalized = normalize(g, relax_capacity=True)
    optimum = expected(normalized)
    if optimum["status"] != "OPTIMAL":
        return row | {"status": optimum["status"], "lower_bound_valid": False}
    try:
        proof = certify_expected(normalized, optimum)
    except ValueError as e:
        return row | {
            "status": "UNSUPPORTED_UNVERIFIED_BOUND",
            "reason": str(e),
            "lower_bound_valid": False,
        }
    lower = optimum["objective"]
    old_value = None
    if previous is not None and (
        previous["na_exact_solver"] == "True"
        or previous["lower_NA_fraction"] == previous["upper_NA_fraction"]
    ):
        old_value = Q(previous["upper_NA_fraction"])
        if lower > old_value:
            raise ValueError(
                f"Normalized lower bound above verified original optimum for {g.identity}"
            )
    strict = lower > optimum["lower"]
    result = row | {
        "status": "VALID_ORIGINAL_LOWER_BOUND",
        "lower_bound_valid": True,
        "normalized_lower": lower,
        "archived_optimum": old_value,
        "baseline_bound": optimum["lower"],
        "strict_budget_loss": strict,
        "original_starts": optimum["starts"],
        "normalized_proof": proof,
        "paid": optimum["metrics"]["paid"],
        "permit_original_early": True,
    }
    try:
        quick = realize_events(normalized, optimum["residual"]["starts"])
        result["earliest_event_starts"] = quick
        observed = replay_original(instance, g, quick)
    except (ValueError, AssertionError) as e:
        result["original_replay_error"] = str(e)
    else:
        status = (
            "CERTIFIED_ORIGINAL_OPTIMUM"
            if observed["objective"] == lower
            else "ORIGINAL_FEASIBLE_POLICY_RECOVERED"
        )
        result |= {
            "status": status,
            "replay": observed,
            "confirmed_archived_optimum": old_value == lower
            and status == "CERTIFIED_ORIGINAL_OPTIMUM",
        }
    return result | {"elapsed_s": perf_counter() - begin}


class PaidSetReference(MatchedReference):
    def __init__(self, instance, paid):
        super().__init__(instance, adopted=True, invariant=True, supported_guards=True)
        self.paid = tuple(frozenset(row) for row in paid)

    def ready(self, state):
        return tuple(
            i
            for i in super().ready(state)
            if all(i in self.paid[w] for w in state.support)
        )

    def complete(self, state):
        return super().complete(state) and all(
            self.paid[w] <= set(self.dispatched(state)) for w in state.support
        )


def repair(instance, model, bound, *, paid=None, seconds=3, states=30000):
    """The actual original transition dynamics, unrestricted or fixed paid-set."""
    ref = (
        original_reference(instance)
        if paid is None
        else PaidSetReference(instance, paid)
    )
    solved = ref.solve(max_states=states, timeout=seconds, retain_policy=True)
    meta = {
        "states": solved.states,
        "seconds": solved.wall_seconds,
        "original_reference_status": solved.status,
    }
    if solved.status == "LIMIT":
        return meta | {"status": "LIMIT_REACHED"}
    optimum = solved.metrics.objective(instance) if solved.metrics is not None else None
    if optimum is None or optimum > bound:
        return meta | {
            "status": "NO_REPAIR_FOR_FIXED_PAID_SET"
            if paid is not None
            else "NO_ORIGINAL_MATCH",
            "optimum": optimum,
        }
    if optimum < bound:
        raise ValueError(
            "Original reference found a schedule below a claimed sound bound"
        )
    table = [[inf] * len(instance.operations) for _ in instance.scenarios]
    pending = [ref.initial()]
    while pending:
        state = pending.pop()
        if ref.complete(state):
            continue
        batch = solved.policy[state]
        for w in state.support:
            for j in batch:
                table[w][j] = state.time
        pending.extend(s for _, s in ref.advance(state, batch))
    verified = replay_original(instance, model, tuple(map(tuple, table)))
    if verified["objective"] != bound:
        raise ValueError("Repaired event replay fails bound match")
    return meta | {
        "status": "FOUND_CERTIFIED_ORIGINAL_OPTIMUM",
        "objective": optimum,
        "replay": verified,
    }
