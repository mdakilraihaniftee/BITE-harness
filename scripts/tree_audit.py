"""Audit frozen Phase 3 results separately from the report generator."""

from collections import Counter
from fractions import Fraction as Q
from statistics import median

from openvlharness.parsec_vl.research.normalform_cases import survival
from openvlharness.parsec_vl.research.progressive_study import read, sha, write
from openvlharness.parsec_vl.research.tree_certificate import (
    certify,
    pack,
    unpack,
    verify,
)
from openvlharness.parsec_vl.research.tree_study import source_identity


def rows(root, stage):
    return read(root / stage / "results.json")["rows"]


def verify_frozen(out, prior):
    state = read(out / "preregistration.json")
    assert state["manifest"] == sha(out / "benchmark_manifest.json")
    assert state["prior_phase2"] == sha(prior / "delivery/SHA256SUMS")
    assert read(out / "source_identity.json")["source"] == source_identity()
    manifest = read(out / "benchmark_manifest.json")
    old = {(r["id"], r["alpha"], r["arm"]): r for r in rows(prior, "frontier")}
    tested = rows(out, "frontiers")
    assert len(tested) == len(old) == 1188
    for r in tested:
        previous = old.pop((r["id"], r["alpha"], r["mode"]))
        assert r["status"] == previous["status"]
        assert r["objective"] == previous["objective"]
        assert r["groups"] + 1 == len(previous["breakpoints"]) == len(r["frontier"])
        for actual, expected in zip(r["frontier"], previous["breakpoints"]):
            assert (Q(actual["scalar"]), Q(actual["charge"])) == (
                Q(expected["scalar"]),
                Q(expected["charge"]),
            )
            assert tuple(map(Q, actual["minimum_total_budget"])) == tuple(
                map(Q, expected["minimum_total_budget"])
            )
            assert actual["removed"] == expected["removed"]
    assert not old
    fresh = rows(out, "fresh_benchmarks")
    assert len({r["id"] for r in fresh}) == len(manifest["fresh"])
    categories = Counter(r["family"] for r in fresh)
    ref = Counter()
    for r in fresh:
        for arm in r["results"].values():
            if arm["reference"] is None:
                continue
            ref[arm["reference"]["status"]] += 1
            if arm["reference"]["status"] == "OPTIMAL":
                assert Q(arm["reference"]["objective"]) == Q(arm["objective"])
    original = rows(out, "historical_certification")
    archived = {r["id"]: r for r in rows(prior, "historical")}
    controls = {r["id"]: r for r in rows(prior, "capacity_repair")}
    for row in original:
        identity = row["id"]
        assert Q(row["lower"]) == Q(archived[identity]["normalized_lower"])
        if row["disposition"] == "DIRECT_CERTIFICATE":
            assert archived[identity]["status"] == "CERTIFIED_ORIGINAL_OPTIMUM"
            assert Q(row["replay"]["objective"]) == Q(row["lower"])
        if row["disposition"] == "REPAIRED_CERTIFICATE":
            assert controls[identity]["group"] == "positive"
            assert Q(row["replay"]["objective"]) == Q(row["lower"])
    trials = rows(out, "certificate_falsification")
    assert all(r["pairwise"] == r["tree"] for r in trials)
    corrupted = rows(out, "certificate_repair")
    assert all(x["disposition"] == "REJECTED" for x in corrupted)
    demo = unpack(pack(certify(survival())))
    demo["result"]["frontier"] = ()
    try:
        verify(survival(), demo)
    except ValueError:
        pass
    else:
        raise ValueError("Audit accepted a deliberately missing frontier")
    tiny = rows(out, "physical_reference")
    lexical = rows(out, "scalar_diagnostics")
    pairs = rows(out, "scaling")
    comparison = []
    for trial in pairs:
        for arm in ("common", "affine"):
            if arm not in trial:
                continue
            row = trial[arm]
            if "pairwise_frontier_s" in row:
                pair = (
                    trial["pairwise_normalization_s"]
                    + trial["pairwise_preparation_s"]
                    + row["pairwise_frontier_s"]
                )
                tree = (
                    trial["tree_normalization_s"]
                    + trial["tree_floors_s"]
                    + row["tree_sweep_s"]
                )
                comparison.append(
                    {
                        "worlds": trial["worlds"],
                        "family": trial["family"],
                        "arm": arm,
                        "ratio": pair / tree,
                    }
                )
    memory = rows(out, "memory")
    closure = rows(out, "closure_compression")
    audited = {
        "phase2_frontiers": len(tested),
        "prior_models": len(rows(out, "legacy_regression")),
        "prior_deadline_queries": sum(
            len(x["queries"]) for x in rows(out, "legacy_regression")
        ),
        "prior_threshold_agreements": sum(
            x["threshold_comparisons"] for x in rows(out, "legacy_regression")
        ),
        "scalar_reconstructions": sum(len(x["comparisons"]) for x in lexical),
        "scalar_max_distinct_dates": max(
            x["distinct_dates"] for row in lexical for x in row["comparisons"].values()
        ),
        "scalar_max_removable_cells": max(
            x["removed_identities"]
            for row in lexical
            for x in row["comparisons"].values()
        ),
        "fresh_bases": len(fresh),
        "families": dict(categories),
        "independent_cp_status": dict(ref),
        "historical": dict(Counter(r["disposition"] for r in original)),
        "historical_by_population": {
            label: dict(
                Counter(r["disposition"] for r in original if r["population"] == label)
            )
            for label in sorted({r["population"] for r in original})
        },
        "historical_permitted_negative": sum(r["permitted_negative"] for r in original),
        "historical_negative_controls": sum(
            r.get("repair_control") == "negative" for r in original
        ),
        "falsification_legal": sum(r["tree"] for r in trials),
        "falsification_illegal": sum(not r["tree"] for r in trials),
        "certificate_mutations_rejected": len(corrupted),
        "physical_policy_grids": dict(Counter(r["grid"]["status"] for r in tiny)),
        "exact_enumerated_tables": sum(
            r.get("enumeration", {}).get("legal_tables", 0)
            for r in tiny
            if r.get("enumeration", {}).get("status") == "EXACT"
        ),
        "scaling_layouts": len({r["id"] for r in pairs}),
        "scaling_repetitions": len(pairs),
        "largest_supported_worlds": max(r["worlds"] for r in pairs),
        "paired_speed_trial_count": len(comparison),
        "paired_speed_median": median(x["ratio"] for x in comparison),
        "paired_tree_slower": sum(x["ratio"] < 1 for x in comparison),
        "ratios": comparison,
        "memory_paired": len(memory),
        "memory_median_pairwise_over_tree": median(
            x["methods"]["pairwise"]["peak_python_bytes"]
            / x["methods"]["tree"]["peak_python_bytes"]
            for x in memory
        ),
        "closure_bases": len(closure),
        "closure_arc_reduced": sum(
            r["tree"]["arcs"] < r["legacy_arcs"] for r in closure
        ),
        "closure_paid_match": sum(r["paid_match"] for r in closure),
        "original_new_optima": 0,
        "actual_mismatches": 0,
        "explicit_evidence_gap": "Prior independent diagnostics and reviewer memorandum were unavailable",
    }
    write(out / "independent_audit.json", audited)
    print("Independent numerical audit passed", flush=True)
    return audited
