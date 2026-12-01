#!/usr/bin/env python3
"""Track A §70-73: identical-policy test-retest on the production fixtures, then recalibrated fidelity.

    python scripts/icaps_runtime_repeatability.py run RUN [--blocks 5]
    python scripts/icaps_runtime_repeatability.py analyze RUN

Design (frozen in the analysis protocol): 18 configurations x 5 blocks. Each block
runs the policies selected, protected and lookahead twice in a rotated mirrored
order (e.g. A B C C B A), so every block yields one same-policy pair per policy.
Tie tolerances are computed from same-policy pairs only, before any
cross-policy comparison. Local synthetic visual-tool transports through the
production scheduler and ledger; no external services.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openvlharness.parsec_vl.conditional_rollout import Planning, select
from openvlharness.parsec_vl.research.continuation_fixture import extended
from openvlharness.parsec_vl.research.experiments import (
    digest,
    json_bytes,
    save,
)
from openvlharness.parsec_vl.research.final_study import reference_fixture
from openvlharness.parsec_vl.research.publication_runtime import (
    specifications,
)

ARCHIVE = ROOT / "outputs/parsec_vl/icaps2027-publication/final"
POLICIES = ("selected", "protected", "lookahead")


def knobs(config, arm):
    k = replace(config, seconds=0.025)
    return replace(k, evaluate=False) if arm == "protected" else k


def model_time(row, spec, planning):
    cap = spec["capacity"]
    ref = reference_fixture(row, spec["name"])
    ref = ref.view(replace(ref.instance, workers=2 + cap, capacities=(1, 1, cap)))
    state, batches = ref.initial(), []
    while not ref.complete(state):
        batch = select(ref, state, planning).batch
        if not batch and not state.running:
            break
        batches.append(batch)
        state = next(s for _, s in ref.advance(state, batch) if spec["world"] in s.support)
    return {"time_ms": state.time, "charges": ref.vector(ref.dispatched(state))[0], "batches": batches}


def run(out: Path, blocks: int, limit=None):
    prereg = json.loads((ARCHIVE / "preregistration.json").read_bytes())
    config = Planning(**prereg["selection"])
    images = out / "runtime" / "images"
    meta = {"started": datetime.now(UTC).isoformat(), "load_average_start": os.getloadavg(),
            "cpu_affinity": len(os.sched_getaffinity(0)), "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
            "blocks": blocks, "policies": POLICIES, "selection": prereg["selection"]}
    raw = out / "runtime" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    save(out / "runtime" / "identity.json", meta)
    for s_index, spec in enumerate(specifications()):
        if limit is not None and s_index >= limit:
            break
        path = raw / f"{spec['name']}.json"
        if path.exists():
            continue
        rows = []
        # One discarded warm-up execution per configuration (recorded, never analysed).
        warm = extended(images / spec["name"] / "warmup", spec, "lookahead", planning=knobs(config, "lookahead"))
        warmup = {"status": warm["status"], "answer_ms": 1000 * warm["answer_seconds"]}
        for block in range(blocks):
            rot = (block + s_index) % 3
            order = POLICIES[rot:] + POLICIES[:rot]
            sequence = order + tuple(reversed(order))
            for position, arm in enumerate(sequence):
                planning = knobs(config, arm)
                policy = "rollout" if arm == "selected" else arm
                row = extended(images / spec["name"] / f"{block}-{position}-{arm}", spec, policy, planning=planning)
                charges = row["budget"]["global"]["tool_calls"]["used"]
                record = {"policy": arm, "block": block, "position": position, "status": row["status"],
                          "answer_ms": 1000 * row["answer_seconds"], "drain_ms": 1000 * row["drain_seconds"],
                          "planning_ms": 1000 * row["planning_seconds"], "charges": charges,
                          "load": os.getloadavg()[0]}
                if arm in ("selected", "protected") and row["status"] == "completed":
                    record["model"] = model_time(row, spec, planning)
                rows.append(record)
        result = {"spec": spec, "rows": rows, "warmup": warmup}
        save(path, {"result": result, "sha256": digest(json_bytes(result))})
        print(f"done {spec['name']}", flush=True)
    meta["finished"] = datetime.now(UTC).isoformat()
    meta["load_average_end"] = os.getloadavg()
    save(out / "runtime" / "identity.json", meta)


def pct(values, p):
    v = sorted(values)
    return v[min(len(v) - 1, max(0, int(round(p * (len(v) - 1)))))] if v else None


def agreement(pairs, tau):
    """pairs: (runtime_diff, model_diff[, per-pair tau]). Tie when |diff| <= tau on that side.

    Agreement: both ties, or both resolvable with the same sign. Also reports the
    fraction of pairs resolvable on both sides and directional agreement there.
    """
    if not pairs:
        return None
    rows = [(p[0], p[1], p[2] if len(p) > 2 else tau) for p in pairs]
    agree = [(abs(r) <= t and abs(m) <= t) or (abs(r) > t and abs(m) > t and r * m > 0) for r, m, t in rows]
    resolvable = [(r, m) for r, m, t in rows if abs(r) > t and abs(m) > t]
    return {"n": len(pairs), "agreement": mean(agree), "resolvable_fraction": len(resolvable) / len(pairs),
            "directional_on_resolvable": mean(r * m > 0 for r, m in resolvable) if resolvable else None}


def analyze(out: Path):
    raw = sorted((out / "runtime" / "raw").glob("*.json"))
    cases = []
    for path in raw:
        saved = json.loads(path.read_bytes())
        if saved["sha256"] != digest(json_bytes(saved["result"])):
            raise ValueError(f"Hash mismatch {path}")
        cases.append(saved["result"])
    same, by_config, cross, drift = [], {}, [], []
    for case in cases:
        name = case["spec"]["name"]
        rows = [r for r in case["rows"] if r["status"] == "completed"]
        diffs = []
        for block in {r["block"] for r in rows}:
            for arm in POLICIES:
                runs = sorted((r for r in rows if r["block"] == block and r["policy"] == arm), key=lambda r: r["position"])
                if len(runs) == 2:
                    d = runs[1]["answer_ms"] - runs[0]["answer_ms"]  # later minus earlier
                    diffs.append(d)
                    same.append({"config": name, "policy": arm, "block": block, "signed_later_minus_earlier": d})
            sel = [r for r in rows if r["block"] == block and r["policy"] == "selected" and "model" in r]
            pro = [r for r in rows if r["block"] == block and r["policy"] == "protected" and "model" in r]
            for a, b in zip(sel, pro):
                cross.append({"config": name, "speed": case["spec"]["speed"], "runtime": b["answer_ms"] - a["answer_ms"],
                              "model": b["model"]["time_ms"] - a["model"]["time_ms"],
                              "charge_match": a["charges"] == a["model"]["charges"] and b["charges"] == b["model"]["charges"]})
        by_config[name] = {"n": len(diffs), "tau_c": pct([abs(d) for d in diffs], 0.90),
                           "median_abs": median(abs(d) for d in diffs) if diffs else None}
        first = [r["answer_ms"] for r in case["rows"] if r["status"] == "completed" and r["block"] == 0]
        last = [r["answer_ms"] for r in case["rows"] if r["status"] == "completed" and r["block"] == max(x["block"] for x in case["rows"])]
        if first and last:
            drift.append(mean(last) - mean(first))
    absolute = [abs(s["signed_later_minus_earlier"]) for s in same]
    tau = pct(absolute, 0.95)
    noise = {"pairs": len(same), "tau_global_p95": tau, "median_abs": median(absolute), "p75": pct(absolute, .75),
             "p90": pct(absolute, .9), "max": max(absolute),
             "signed_mean_later_minus_earlier": mean(s["signed_later_minus_earlier"] for s in same),
             "per_policy_median_abs": {p: median(abs(s["signed_later_minus_earlier"]) for s in same if s["policy"] == p)
                                       for p in POLICIES},
             "warmup_drift_last_minus_first_block_mean": mean(drift) if drift else None,
             "by_config": by_config}
    # Archived fidelity recomputed at three tolerances (selected vs model-replayed arms).
    archived = json.loads((ARCHIVE / "production/results.json").read_bytes())["results"]
    old_pairs = []
    for case in archived:
        per = {(r["policy"], r["repeat"]): r for r in case["rows"]}
        for other in ("protected", "structured", "conventional"):
            for rep in range(3):
                a, b = per.get(("selected", rep)), per.get((other, rep))
                if a and b and a["status"] == b["status"] == "completed" and "model" in a and "model" in b:
                    old_pairs.append((case["name"], 1000 * (b["answer_seconds"] - a["answer_seconds"]),
                                      b["model"]["time_ms"] - a["model"]["time_ms"], other))
    by_baseline = {}
    for other in ("protected", "structured", "conventional"):
        rows = [(n, r, m) for n, r, m, o in old_pairs if o == other]
        by_baseline[other] = {
            "n": len(rows), "model_ties": sum(abs(m) <= 1e-9 for _, _, m in rows),
            "2ms": agreement([(r, m) for _, r, m in rows], 2.0)["agreement"],
            "tau_global": agreement([(r, m) for _, r, m in rows], tau)["agreement"],
            "tau_config": agreement([(r, m, by_config.get(n, {}).get("tau_c") or tau) for n, r, m in rows], tau)["agreement"],
            "mean_runtime_other_minus_selected": mean(r for _, r, _ in rows)}
    fidelity = {"archived": {
        "2ms": agreement([(r, m) for _, r, m, _ in old_pairs], 2.0),
        "tau_global": agreement([(r, m) for _, r, m, _ in old_pairs], tau),
        "tau_config": agreement([(r, m, by_config.get(n, {}).get("tau_c") or tau) for n, r, m, _ in old_pairs], tau),
        "model_predicts_tie": sum(abs(m) <= 1e-9 for _, _, m, _ in old_pairs), "n": len(old_pairs)},
        "archived_by_baseline": by_baseline,
        "new_selected_vs_protected": {
            "2ms": agreement([(c["runtime"], c["model"]) for c in cross], 2.0),
            "tau_global": agreement([(c["runtime"], c["model"]) for c in cross], tau),
            "charge_agreement": sum(c["charge_match"] for c in cross), "n": len(cross),
            "mean_runtime_diff": mean(c["runtime"] for c in cross) if cross else None,
            "mean_model_diff": mean(c["model"] for c in cross) if cross else None}}
    summary = {"noise": noise, "fidelity": fidelity, "same_policy_pairs": same}
    save(out / "runtime" / "analysis.json", summary)
    print(json.dumps({k: v for k, v in summary.items() if k != "same_policy_pairs"}, indent=1, default=str)[:6000])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("run", "analyze"))
    p.add_argument("out", type=Path)
    p.add_argument("--blocks", type=int, default=5)
    p.add_argument("--limit", type=int, help="smoke only: first N configurations")
    a = p.parse_args()
    run(a.out, a.blocks, a.limit) if a.action == "run" else analyze(a.out)


if __name__ == "__main__":
    main()
