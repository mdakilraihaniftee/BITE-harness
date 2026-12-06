"""Historical evidence schema and reconciliation (Additional Phase 2, P0).

Additional Phase 1 stored one status label per archived original instance.  That
label conflated four different scientific facts:

* an exact optimal value known from retained provenance,
* a verified original lower endpoint,
* a replayed original feasible policy (upper endpoint), and
* a matching physical certificate (a replayed policy attaining the lower endpoint).

This module keeps them separate.  It never fabricates a policy: an attaining
policy is either replayed from an archive or re-derived by running the
authoritative exact original event reference to completion with policy
retention, and in both cases it must pass the authoritative original replay.
"""

import json
from dataclasses import asdict
from fractions import Fraction as Q
from math import inf
from pathlib import Path
from time import perf_counter

from .gated_tail_budget_certificate import fingerprint
from .normalform_historical import (
    ARCHIVE,
    load_archive,
    original_reference,
    recognize,
    replay_original,
)

PHASE1 = Path("outputs/parsec_vl/icaps2027-capacity/additional-phase1-20261205-r4")
HISTORICAL_OBJECTIVE = "AUTHORITATIVE_ADOPTED_EVENT_EXPECTED_RETURN_PLUS_CHARGE"
SCHEMA = "historical-evidence-v2"


def frac(x):
    return None if x is None else Q(x)


def table_fingerprint(table):
    return fingerprint(
        {"starts": [[None if t == inf else str(Q(t)) for t in row] for row in table]}
    )


def ntable(values):
    return tuple(tuple(inf if x is None else Q(x) for x in row) for row in values)


def query_identity(inst):
    return fingerprint(
        {
            "objective": HISTORICAL_OBJECTIVE,
            "cost_weight": str(inst.cost_weight),
            "budget": [str(inst.budget), *map(str, inst.actor_budgets)],
            "workers": inst.workers,
            "capacities": list(inst.capacities),
        }
    )


def provenance(name, refs, structural):
    """Every retained statement of an exact optimal value, with its source."""
    found = []
    for label in ("heldout", "larger"):
        for r in refs[label]:
            if r["name"] != name:
                continue
            if r["NA_exact_reference"]:
                found.append(("CLOSEOUT_NA_EXACT_REFERENCE", Q(r["U_NA"])))
            if r["certificate"] == "EXACT_BOUND_MATCH":
                found.append(("CLOSEOUT_EXACT_BOUND_MATCH", Q(r["L_NA"])))
                if Q(r["L_NA"]) != Q(r["U_NA"]):
                    found.append(("CLOSEOUT_BOUND_MATCH_INCONSISTENT", None))
    if name in refs["archived_primary"]:
        found.append(("PUBLICATION_ADOPTED_EXACT", Q(refs["archived_primary"][name])))
    if name in structural:
        found.append(("STRUCTURAL_GENERALIZATION_MATCHING_INTERVAL", structural[name]))
    return found


def exact_original(inst, g, *, states, seconds):
    """Run the authoritative event reference to completion and retain its policy."""
    began = perf_counter()
    ref = original_reference(inst)
    solved = ref.solve(max_states=states, timeout=seconds, retain_policy=True)
    meta = {"status": solved.status, "states": solved.states, "seconds": perf_counter() - began}
    if solved.status != "EXACT" or solved.metrics is None:
        return meta
    value = solved.metrics.objective(inst)
    table = [[inf] * len(inst.operations) for _ in inst.scenarios]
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
    table = tuple(map(tuple, table))
    replayed = replay_original(inst, g, table)
    if replayed["objective"] != value:
        raise ValueError("Exact original reference policy fails authoritative replay")
    return meta | {"value": value, "starts": table, "replay_objective": replayed["objective"]}


def reconcile(task):
    """One historical instance: replay, provenance, exact re-derivation, schema."""
    row, inst, known_sources, prior_replays, limits = task
    g, conditions, reasons, _ = recognize(inst)
    record = {
        "schema": SCHEMA,
        "id": row["id"],
        "population": row["population"],
        "phase1_status_label": row["status"],
        "original_model_fingerprint": fingerprint(asdict(g)),
        "original_source_sha256": row.get("source_sha256"),
        "original_query_fingerprint": query_identity(inst),
        "objective": HISTORICAL_OBJECTIVE,
    }
    lower, upper = frac(row["lower"]), frac(row["upper"])
    # Lower endpoint provenance: the max of the capacity relaxation and the
    # retained archived lower endpoint.  Both components are recorded.
    cap, retained = frac(row.get("capacity_lower")), frac(row.get("retained_lower"))
    record |= {
        "verified_lower_bound": lower,
        "lower_bound_components": {"capacity_relaxation": cap, "retained_archive": retained},
        "lower_bound_provenance": "CAPACITY_RELAXATION"
        if cap is not None and cap == lower
        else "RETAINED_ARCHIVE_LOWER"
        if retained is not None and retained == lower
        else "UNEXPLAINED",
    }
    # Upper endpoint: authoritative replay of every retained policy table.
    candidates = []
    for label, table in prior_replays:
        try:
            r = replay_original(inst, g, ntable(table))
        except (ValueError, AssertionError) as error:
            candidates.append({"source": label, "replay": "FAILED", "reason": str(error)})
            continue
        candidates.append(
            {
                "source": label,
                "replay": "ORIGINAL_POLICY_FEASIBILITY_VERIFIED",
                "objective": r["objective"],
                "policy_fingerprint": table_fingerprint(ntable(table)),
                "starts": ntable(table),
            }
        )
    ok = [c for c in candidates if c["replay"] != "FAILED"]
    stored = min(ok, key=lambda c: c["objective"], default=None)
    if stored is not None and stored["objective"] != upper:
        record["stored_upper_replay_discrepancy"] = (str(stored["objective"]), str(upper))
    values = {v for _, v in known_sources if v is not None}
    known = None if not values else min(values)
    record |= {
        "known_optimal_value": known,
        "known_optimum_provenance": [s for s, _ in known_sources],
        "known_optimum_inconsistent": len(values) > 1,
    }
    exact = exact_original(inst, g, states=limits["states"], seconds=limits["seconds"])
    record["exact_original_reference"] = {k: v for k, v in exact.items() if k != "starts"}
    if "value" in exact:
        v = exact["value"]
        if (lower is not None and lower > v) or (upper is not None and v > upper):
            raise ValueError(f"Exact original optimum outside stored interval {row['id']}")
        if known is not None and known != v:
            record["known_value_contradicted_by_exact_reference"] = True
        ok.append(
            {
                "source": "EXACT_REFERENCE_REDERIVATION",
                "replay": "ORIGINAL_POLICY_FEASIBILITY_VERIFIED",
                "objective": v,
                "policy_fingerprint": table_fingerprint(exact["starts"]),
                "starts": exact["starts"],
            }
        )
    best = min(ok, key=lambda c: (c["objective"], c["source"] != "PHASE1_PORTFOLIO"), default=None)
    U = None if best is None else best["objective"]
    L = lower
    if "value" in exact:
        L = max(L, exact["value"]) if L is not None else exact["value"]
    if known is not None and (L > known or (U is not None and U < known)):
        raise ValueError(f"Known optimum contradicted {row['id']}")
    verification = (
        "REVERIFIED_BY_EXACT_ORIGINAL_REFERENCE"
        if known is not None and exact.get("value") == known
        else "MATCHING_REPLAYED_INTERVAL"
        if known is not None and U == known and lower == known
        else "ARCHIVE_PROVENANCE_ONLY"
        if known is not None
        else None
    )
    phase1_matching = upper is not None and upper == lower
    record |= {
        "known_optimum_verification_status": verification,
        "phase1_stored_lower": lower,
        "phase1_stored_upper": upper,
        "phase1_stored_interval_width": None if upper is None else upper - lower,
        "phase1_stored_interval_exact": phase1_matching,
        "verified_policy_upper_bound": U,
        "policy_source": None if best is None else best["source"],
        "policy_fingerprint": None if best is None else best["policy_fingerprint"],
        "physical_replay_status": None if best is None else best["replay"],
        "verified_lower_after_reconciliation": L,
        "lower_after_reconciliation_provenance": "EXACT_ORIGINAL_REFERENCE"
        if "value" in exact and exact["value"] == L and (lower is None or lower < L)
        else record["lower_bound_provenance"],
        "stored_interval_width": None if U is None else U - L,
        "stored_interval_exact": U is not None and U == L,
        "current_policy_attains_known_optimum": known is not None and U == known,
        "previously_known_optimum": known is not None,
        "matching_original_policy_certificate": U is not None and U == L,
        "recovered_optimum_attaining_policy": not phase1_matching
        and U is not None
        and U == L
        and best["source"] == "EXACT_REFERENCE_REDERIVATION",
        "replays": [{k: v for k, v in c.items() if k != "starts"} for c in candidates],
        "attaining_policy_starts": best["starts"] if best is not None and U == L else None,
    }
    record["newly_established_optimum"] = record["stored_interval_exact"] and known is None
    record["new_certificate_of_known_optimum"] = (
        record["stored_interval_exact"] and known is not None and not row.get("prior_matching_policy")
    )
    return [record]


def tasks(limits):
    """Collect the 348 archived instances with their retained replays and provenance."""
    from .progressive_study import read

    archive, refs = load_archive()
    structural = {
        r["name"]: Q(r["NA_interval"][0])
        for r in read(ARCHIVE / "structural_generalization/results.json")["results"]
        if r["NA_interval"][0] == r["NA_interval"][1]
    }
    retained = {r["name"]: r for label in ("heldout", "larger") for r in refs[label]}
    rows = read(PHASE1 / "historical/results.json")["rows"]
    out = []
    for row in rows:
        inst = archive[row["id"]][0]
        replays = []
        for label, item in row["policies"].items():
            if "replay" in item:
                replays.append((f"PHASE1_{label.upper()}", item["replay"]["starts"]))
            elif label == "previous" and "starts" in item:
                replays.append(("PHASE2_NORMALFORM_PREVIOUS", item["starts"]))
        if row.get("portfolio") is not None:
            replays.append(("PHASE1_PORTFOLIO", row["portfolio"]["starts"]))
        ref = retained.get(row["id"])
        if ref is not None and ref.get("replay") is not None:
            records = ref["replay"]["worlds"]
            if records and all(records[str(w)]["events"] is not None for w in range(len(inst.scenarios))):
                table = []
                for w in range(len(inst.scenarios)):
                    rr = [None] * len(inst.operations)
                    for event in records[str(w)]["events"]:
                        for i in event["batch"]:
                            rr[i] = event["time"]
                    table.append(rr)
                replays.append(("CLOSEOUT_RETAINED_POLICY", table))
        # A matching physical certificate already existed before Additional
        # Phase 1 only for Phase 2 normal-form certificates or a replayed
        # closeout policy whose objective equals the stored lower endpoint.
        prior_match = row["status"] == "PREVIOUSLY_CERTIFIED_OPTIMUM" or (
            row["status"] == "PREVIOUSLY_CERTIFIED_CLOSEOUT_OPTIMUM"
            and row.get("retained_upper") is not None
            and Q(row["retained_upper"]) == Q(row["lower"])
        )
        known_sources = provenance(row["id"], refs, structural)
        out.append((row | {"prior_matching_policy": prior_match}, inst, known_sources, replays, limits))
    return out


def summarize(records):
    def count(key):
        return sum(1 for r in records if r[key])

    p1_equal = sum(1 for r in records if r["phase1_stored_interval_exact"])
    known = [r for r in records if r["previously_known_optimum"]]
    return {
        "records": len(records),
        "known_exact_values": len(known),
        "known_values_reverified_by_exact_reference": sum(
            1 for r in known if r["known_optimum_verification_status"] == "REVERIFIED_BY_EXACT_ORIGINAL_REFERENCE"
        ),
        "known_values_archive_provenance_only": sum(
            1 for r in known if r["known_optimum_verification_status"] == "ARCHIVE_PROVENANCE_ONLY"
        ),
        "phase1_matching_stored_endpoints": p1_equal,
        "phase1_known_optimum_with_unequal_endpoints": sum(
            1 for r in known if not r["phase1_stored_interval_exact"]
        ),
        "phase1_positive_width_unknown": sum(
            1 for r in records if not r["previously_known_optimum"] and not r["phase1_stored_interval_exact"]
        ),
        "matching_after_reconciliation": count("stored_interval_exact"),
        "positive_width_after_reconciliation": sum(
            1 for r in records if r["verified_policy_upper_bound"] is not None and not r["stored_interval_exact"]
        ),
        "recovered_optimum_attaining_policies": count("recovered_optimum_attaining_policy"),
        "known_value_without_replayable_attaining_policy": sum(
            1 for r in known if not r["current_policy_attains_known_optimum"]
        ),
        "newly_established_optima": count("newly_established_optimum"),
        "exact_reference_solved": sum(1 for r in records if "value" in r["exact_original_reference"]),
        "exact_reference_limits": sum(1 for r in records if r["exact_original_reference"]["status"] != "EXACT"),
        "lower_improved_by_exact_reference": sum(
            1 for r in records if r["lower_after_reconciliation_provenance"] == "EXACT_ORIGINAL_REFERENCE"
        ),
        "known_inconsistent_provenance": count("known_optimum_inconsistent"),
        "stored_upper_replay_discrepancies": sum(1 for r in records if "stored_upper_replay_discrepancy" in r),
    }


def decode_record(record):
    """JSON wire form -> exact values (numerals stored as strings, 'inf')."""
    def num(x):
        if x is None or x == "inf":
            return None if x is None else inf
        return Q(x) if isinstance(x, str) else x

    r = dict(record)
    for k in ("verified_lower_after_reconciliation", "verified_policy_upper_bound", "known_optimal_value"):
        r[k] = num(r.get(k))
    ex = dict(r.get("exact_original_reference") or {})
    if "value" in ex:
        ex["value"] = num(ex["value"])
    r["exact_original_reference"] = ex
    return r


def verify_record(record, inst):
    """Independent semantic check of one stored reconciled record (Audit B).

    Accepts the in-memory form or the JSON wire form (decoded first)."""
    record = decode_record(record)
    g, _, _, _ = recognize(inst)
    if record["original_model_fingerprint"] != fingerprint(asdict(g)):
        raise ValueError("ORIGINAL_MODEL_IDENTITY")
    if record["original_query_fingerprint"] != query_identity(inst):
        raise ValueError("ORIGINAL_QUERY_IDENTITY")
    L, U = record["verified_lower_after_reconciliation"], record["verified_policy_upper_bound"]
    O = record["known_optimal_value"]
    if U is not None and L > U:
        raise ValueError("LOWER_EXCEEDS_UPPER")
    # Phase 3 repair C-8: the lower endpoint must equal its independently
    # recorded sources, and a valid lower bound can never exceed a valid known
    # optimum (forged pub-heldout-010 record: L raised to U = 47856/11 > 4065).
    ref = record.get("exact_original_reference") or {}
    sources = [frac(v) for v in record["lower_bound_components"].values() if v is not None]
    if ref.get("status") == "EXACT" and ref.get("value") is not None:
        sources.append(ref["value"])
        if L > ref["value"] or (U is not None and ref["value"] > U):
            raise ValueError("INTERVAL_EXCLUDES_EXACT_ORIGINAL_REFERENCE")
        if O is not None and ref["value"] != O:
            raise ValueError("KNOWN_OPTIMUM_CONTRADICTS_EXACT_REFERENCE")
    if not sources or L != max(sources):
        raise ValueError("LOWER_ENDPOINT_NOT_DERIVED_FROM_RECORDED_SOURCES")
    if O is not None:
        if L > O:
            raise ValueError("LOWER_EXCEEDS_KNOWN_OPTIMUM")
        if U is not None and U < O:
            raise ValueError("UPPER_BELOW_KNOWN_OPTIMUM")
    exact_status = record["stored_interval_exact"]
    if exact_status != (U is not None and U == L):
        raise ValueError("EXACT_STATUS_DOES_NOT_MATCH_ENDPOINT_ARITHMETIC")
    if exact_status and O is not None and L != O:
        raise ValueError("EXACT_INTERVAL_DISAGREES_WITH_KNOWN_OPTIMUM")
    if record["attaining_policy_starts"] is not None and U is not None:
        if replay_original(inst, g, ntable(record["attaining_policy_starts"]))["objective"] != U:
            raise ValueError("STORED_POLICY_DOES_NOT_ATTAIN_UPPER")
    if record["new_certificate_of_known_optimum"] and not (
        record["previously_known_optimum"] and record["matching_original_policy_certificate"]
    ):
        raise ValueError("NEW_CERTIFICATE_LABEL_WITHOUT_KNOWN_MATCHING_OPTIMUM")
    if record["newly_established_optimum"] and not exact_status:
        raise ValueError("NEW_OPTIMUM_WITHOUT_EXACT_INTERVAL")
    if record["matching_original_policy_certificate"]:
        starts = record["attaining_policy_starts"]
        if starts is None:
            raise ValueError("MATCHING_CERTIFICATE_WITHOUT_POLICY")
        if replay_original(inst, g, ntable(starts))["objective"] != L:
            raise ValueError("MATCHING_POLICY_DOES_NOT_ATTAIN_LOWER")
    if record["current_policy_attains_known_optimum"] != (
        record["known_optimal_value"] is not None and U == record["known_optimal_value"]
    ):
        raise ValueError("KNOWN_OPTIMUM_ATTAINMENT_LABEL")
    if record["newly_established_optimum"] and record["previously_known_optimum"]:
        raise ValueError("KNOWN_OPTIMUM_LABELLED_NEW")
    if record["known_optimum_verification_status"] == "REVERIFIED_BY_EXACT_ORIGINAL_REFERENCE" and (
        record["exact_original_reference"].get("value") != record["known_optimal_value"]
    ):
        raise ValueError("FALSE_EXACT_REVERIFICATION")
    return "HISTORICAL_RECORD_VERIFIED"


def write_json(path, data):
    from .normalform_study import wire_json

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(wire_json(data), indent=1, sort_keys=True))
