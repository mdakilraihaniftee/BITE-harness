#!/usr/bin/env python3
"""Track D analysis from raw checkpoints: labels, safety/permissiveness, computation, opportunity.

    python scripts/icaps_recovery_analysis.py RUN [tier ...]
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

METHODS = ("incremental", "reuse", "repair", "hybrid", "hard", "fixed_route", "conservative", "per_world")
TIMED = ("fresh", "incremental", "reuse", "repair", "hybrid", "hard", "fixed_route", "conservative", "per_world")
POLICIES = ("fixed_route", "cheapest", "fastest", "combined", "rollout1", "rollout2")


def q(values, p):
    v = sorted(values)
    return v[min(len(v) - 1, int(p * (len(v) - 1)))] if v else None


def admitted(value):
    return value is True or value == "CERTIFIED_ADMISSIBLE"


def tier_summary(rows):
    out = {"instances": len(rows), "root": Counter(r["root"]["status"] for r in rows)}
    conf = {m: Counter() for m in METHODS}
    per_instance_false_safe = Counter()
    times = defaultdict(list)
    seq_totals = defaultdict(list)
    maintenance = defaultdict(list)
    queries = 0
    for r in rows:
        for s in r.get("sequences", []):
            totals = Counter()
            for qy in s["queries"]:
                queries += 1
                truth = qy["exact"]
                for m in METHODS:
                    if m not in qy:
                        continue
                    got = admitted(qy[m])
                    cell = ("TA" if got else "FR") if truth == "CERTIFIED_ADMISSIBLE" else ("FA" if got else "TR")
                    conf[m][cell] += 1
                    if cell == "FA":
                        per_instance_false_safe[(m, r["name"])] += 1
                    if m in ("reuse", "repair", "incremental", "hybrid"):
                        conf[m][f"label:{qy[m]}"] += 1
                for m in TIMED:
                    if f"{m}_ms" not in qy:
                        continue
                    times[m].append(qy[f"{m}_ms"])
                    totals[m] += qy[f"{m}_ms"]
            for m, v in totals.items():
                seq_totals[m].append(v)
            for k, v in s.get("maintenance_ms", {}).items():
                maintenance[k].append(v)
    out["queries"] = queries
    out["confusion"] = {m: dict(c) for m, c in conf.items() if c}
    out["instances_with_false_safe"] = {m: sum(1 for (mm, _), v in per_instance_false_safe.items() if mm == m and v)
                                        for m in METHODS if conf[m]}
    out["query_ms"] = {m: {"mean": mean(v), "median": median(v), "p95": q(v, .95), "max": max(v)}
                       for m, v in times.items() if v}
    out["sequence_total_ms"] = {m: {"mean": mean(v), "median": median(v), "max": max(v)} for m, v in seq_totals.items()}
    out["maintenance"] = {k: {"mean": mean(v), "sum": sum(v)} for k, v in maintenance.items()}
    d1 = Counter((r.get("d1") or {}).get("status") for r in rows)
    out["d1"] = dict(d1)
    out["d1_unsound"] = sum(1 for r in rows if (r.get("d1") or {}).get("status") == "CERTIFIED"
                            and (r["root"]["status"] != "FEASIBLE" or not r["d1"]["verified"]))
    opp = [r["opportunity"] for r in rows if r.get("opportunity", {}).get("optimum")]
    if opp:
        out["opportunity"] = {"n": len(opp)}
        for p in POLICIES:
            vals = [(o[p] - o["optimum"]) / o["optimum"] for o in opp if o.get(p) is not None]
            out["opportunity"][p] = {"evaluated": len(vals), "robust_failures": sum(o.get(p) is None for o in opp),
                                     "mean_relative_regret": mean(vals) if vals else None,
                                     "median_relative_regret": median(vals) if vals else None,
                                     "optimal": sum(v <= 1e-9 for v in vals), "regret_ge_5pct": sum(v >= 0.05 for v in vals),
                                     "max": max(vals) if vals else None}
        fam = defaultdict(list)
        for r in rows:
            if r.get("opportunity", {}).get("optimum"):
                fam[r["describe"]["family"]].append(r["opportunity"])
        out["opportunity_by_family"] = {f: {p: mean([(o[p] - o["optimum"]) / o["optimum"] for o in v if o.get(p) is not None] or [0])
                                            for p in POLICIES} | {"n": len(v), "fixed_route_failures": sum(o.get("fixed_route") is None for o in v)}
                                        for f, v in fam.items()}
    sizes = defaultdict(list)
    for r in rows:
        sizes[r["describe"]["operations"]].append(r["root"]["seconds"] * 1000)
    out["root_ms_by_operations"] = {k: {"n": len(v), "mean": mean(v), "max": max(v)} for k, v in sorted(sizes.items())}
    return out


def analytical(rows):
    from openvlharness.parsec_vl.research.recovery_witnesses import catalogue

    expected = {inst.name: (ex, pw) for inst, ex, pw, _ in catalogue()}
    agree = sum(r["exact"] == expected[r["name"]][0] and r["per_world"] == expected[r["name"]][1]
                and r["enumerated"] == (r["exact"] == "FEASIBLE") for r in rows)
    gap = [r["name"] for r in rows if r["exact"] == "INFEASIBLE" and r["per_world"] == "FEASIBLE"]
    return {"witnesses": len(rows), "agree_with_hand_labels_and_enumerator": agree,
            "per_world_feasible_but_nonviable": gap,
            "certificates_verified": sum(bool(r["certificate_verified"]) for r in rows if r["exact"] == "FEASIBLE")}


def main(run, tiers):
    run = Path(run)
    summary = {}
    for tier in tiers:
        path = run / tier / "results.json"
        if not path.exists():
            continue
        rows = json.loads(path.read_bytes())["results"]
        summary[tier] = analytical(rows) if tier == "analytical" else tier_summary(rows)
    out = run / "analysis"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=1, default=str) + "\n")
    print(json.dumps(summary, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    sys.exit(main(sys.argv[1], sys.argv[2:] or ["analytical", "development", "stress", "heldout"]))
