#!/usr/bin/env python3
"""Verify fail-closed support controls and analyze bounded real-router records."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.multi_agent.budget import BudgetManager
from openvlharness.parsec_vl.contingent import ConditionalAction, ConditionalWorld
from openvlharness.parsec_vl.harness import execute_contingent_plan
from openvlharness.parsec_vl.plans import PlanAction
from openvlharness.parsec_vl.research.continuation_fixture import POOLS, _actors, extended
from openvlharness.parsec_vl.research.experiments import save
from openvlharness.parsec_vl.resources import BudgetAdapter
from openvlharness.parsec_vl.scheduler import Scheduler


def controls(out):
    spec = {"name": "diagnostic-omitted", "kind": "matched", "world": 2, "scale": 0.35, "capacity": 1, "width": 1}
    omitted = extended(out / "support-images/omitted", spec, "rollout")
    required = extended(out / "support-images/declared", {**spec, "width": 2}, "rollout")
    assert omitted["status"] == required["status"] == "completed"
    assert not any("mandatory_0" in row for row in omitted["evidence"].values())
    assert any("mandatory_0" in row for row in required["evidence"].values())
    actors, _, calls = _actors(out / "support-images/duplicate", False, True, (0, 0, 0))
    action = lambda ref: ConditionalAction("left_actor", PlanAction("same", "OCR_Tool", {"image_id": ref}), 0.02)
    ledger = BudgetManager({"tool_calls": 2}, {})
    with Scheduler(policy="e2", workers=1, capacities=dict.fromkeys(POOLS.values(), 1),
                   budget=BudgetAdapter(ledger)) as scheduler:
        try:
            execute_contingent_plan(scheduler, actors, (action("input_image_1"), action("input_image_2")),
                                    (ConditionalWorld(1, {}),), policy="rollout", overrides=POOLS)
        except ValueError as error:
            duplicate = str(error)
        else:
            raise AssertionError("A declared identity was reused with different input arguments")
    assert not calls and ledger.snapshot()["global"]["tool_calls"]["used"] == 0
    prior = ROOT / "outputs/parsec_vl/icaps2027-continuation/fixtures/fixture-images"
    cmd = [sys.executable, str(ROOT / "scripts/icaps_real_visual.py"), "run",
           str(ROOT / "docs/icaps2027/REAL_VISUAL_CONTINUATION.json"), "--image-root", str(prior),
           "--router-url", "http://127.0.0.1:1", "--policies", "legacy", "protected", "rollout",
           "--max-calls", "71", "--out", str(out / "must-not-exist.json")]
    blocked = subprocess.run(cmd, capture_output=True, text=True)
    assert blocked.returncode == 2 and "Declared maximum 72 exceeds --max-calls" in blocked.stderr
    assert not (out / "must-not-exist.json").exists()
    return {"omitted_mandatory": "The host completes the declaration and has no way to infer the omitted obligation",
            "wrong_reuse": duplicate, "duplicate_charges": 0, "limit_enforcement": blocked.stderr.splitlines()[-1],
            "declared_evidence": required["evidence"], "omitted_evidence": omitted["evidence"]}


def analyze(artifact):
    content = json.loads(artifact.read_bytes())
    if content["mode"] == "validate":
        if content["executed_calls"] != 0 or content.get("results"):
            raise ValueError("Invalid preflight record")
        return {"mode": "preflight", "external_executed": False, "charged": 0, "plans": len(content["plans"])}
    raw = content["results"]
    result = []
    for row in raw:
        used = row["ledger"]["global"]["tool_calls"]["used"]
        result.append({"policy": row["policy"], "plan": row["plan"], "calls": used,
                       "status": row["result"]["status"], "evidence_ms": row["result"]["answer_seconds"] * 1000})
    charged = sum(r["calls"] for r in result)
    if charged > content["declared_max_calls"] or charged != content["executed_calls"]:
        raise ValueError("Actual run does not reconcile with the call limit")
    return {"mode": "actual", "external_executed": True, "complete": sum(r["status"] == "completed" for r in result),
            "charged": charged, "mean_evidence_ms": mean(r["evidence_ms"] for r in result) if result else None,
            "rows": result}


def structures(out):
    from openvlharness.parsec_vl.conditional_rollout import Planning
    from openvlharness.parsec_vl.research.experiments import digest
    from openvlharness.parsec_vl.research.publication_runtime import run_case

    plan = out / "production-structure-supplement-manifest.json"
    settings = json.loads((out / "preregistration.json").read_bytes())["selection"]
    descriptors = [{"name": f"controlled-distinct-{kind}-{width}", "kind": kind, "world": 2, "capacity": 1 + i % 2,
                    "speed": ("short", "medium", "long")[i], "scale": (0.35, 0.85, 1.75)[i], "width": width}
                   for i, kind in enumerate(("matched", "reuse", "no_speculation")) for width in (4, 5)]
    if plan.exists():
        plan.rename(out / "production-structure-supplement-initial-manifest.json")
    save(plan, {"reason": "Several frozen configurations share topology. Add six different DAGs within the eight-action contract",
                "selection": settings, "repeats": 3, "cases": descriptors})
    rows = [run_case(spec, out / "supplement-images", Planning(**settings), 3) for spec in descriptors]
    existing = json.loads((out / "production/results.json").read_bytes())["results"]
    signatures = {tuple((a["actor"], a["action"]["action_id"], a["action"]["tool"],
                         tuple(a["action"]["depends_on"]), tuple(tuple(x) for x in a["guards"]), a["speculate"])
                        for a in c["rows"][0]["contract"]["actions"]) for c in [*existing, *rows]}
    assert len(signatures) >= 18, len(signatures)
    save(out / "production-structure-supplement.json", {"distinct_labeled_graphs": len(signatures),
         "manifest_sha256": digest(plan.read_bytes()), "results": rows})


def verification(out):
    from openvlharness.parsec_vl.research.experiments import digest

    rows = json.loads((out / "publication/claims.json").read_bytes())
    keys = {"claim_id", "claim_text", "status", "evidence_category", "experiment_id", "source_identity",
            "manifest_identity", "population", "baseline", "objective", "aggregation", "effect_size",
            "uncertainty", "raw_evidence", "figure_or_table", "assumptions", "limitations", "verification"}
    statuses = {"ESTABLISHED", "SUPPORTED WITH LIMITATIONS", "EXPLORATORY", "NEGATIVE RESULT", "UNSUPPORTED", "PENDING"}
    categories = {"ANALYTICAL", "SYNTHETIC-EXACT", "SYNTHETIC-SAMPLED", "FIXTURE", "REAL-TOOL", "REAL-AGENT", "HISTORICAL"}
    assert len({row["claim_id"] for row in rows}) == len(rows)
    for row in rows:
        assert set(row) == keys and row["status"] in statuses and row["evidence_category"] in categories
        assert row["raw_evidence"] and row["figure_or_table"]
        for artifact in row["raw_evidence"]:
            path = out / "publication" / artifact["path"]
            assert digest(path.read_bytes()) == artifact["sha256"]
        for name in row["figure_or_table"]:
            assert (out / "publication" / name).is_file()
    print(f"Verified {len(rows)} quantitative claims and their evidence hashes")


def ordinary_scheduling(out):
    from openvlharness.parsec_vl.research.experiments import run_policy
    from openvlharness.parsec_vl.research.instances import decode
    from openvlharness.parsec_vl.research.matched_reference import MatchedReference
    from openvlharness.parsec_vl.research.policies import list_policy
    from openvlharness.parsec_vl.research.publication_study import verified

    records = verified(out, "heldout")
    spec = json.loads((out / "heldout/manifest.json").read_bytes())
    rows = []
    for case, result in zip(decode(spec["instances"]), records):
        assert case.name == result["name"]
        ref = MatchedReference(case, adopted=True, invariant=True, supported_guards=True)
        serial = run_policy(ref, list_policy(ref, sequential=True, critical=True))
        wait, base, select = (result["rows"][key] for key in ("wait", "base", "selected"))
        rows.append({"name": case.name, "family": case.family, "serial": serial,
                     "parallel_protected": wait, "protected_speculation": base, "rollout": select,
                     "ordinary_parallelism_ms": serial["objective_ms"] - wait["objective_ms"],
                     "speculation_ms": wait["objective_ms"] - base["objective_ms"]})
    save(out / "ordinary-scheduling.json", {"rows": rows,
         "ordinary_parallelism_ms": mean(row["ordinary_parallelism_ms"] for row in rows),
         "speculation_ms": mean(row["speculation_ms"] for row in rows)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--artifact", type=Path)
    parser.add_argument("--structures", action="store_true")
    parser.add_argument("--verify-claims", action="store_true")
    parser.add_argument("--ordinary-scheduling", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.structures:
        structures(args.out)
    elif args.ordinary_scheduling:
        ordinary_scheduling(args.out)
    elif args.verify_claims:
        verification(args.out)
    elif args.artifact is not None:
        save(args.out / "analysis.json", analyze(args.artifact))
    else:
        save(args.out / "support-controls.json", controls(args.out))
