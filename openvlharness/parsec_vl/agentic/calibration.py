"""Deadline and budget calibration on development plans (no model or tool calls).

Reports, for the *development* split (units after the largest confirmatory block, never
overlapping the evaluation samples), what every declared deadline and budget level
resolves to under the frozen E0 estimates:

* deadline levels: the reference times (T_opt = exact robust optimum, T_wait = worst-world
  non-speculative time), the resolved deadline per level, whether a level is degenerate
  (T_opt == T_wait, i.e. no speculation can help; all levels collapse) and whether TIGHT
  is below T_wait (speculation is required to meet it);
* budget levels: the effective integer cap per level and the levels that coincide.

The levels themselves are declared in ``budgets.yaml`` and are not changed here: the report
is the evidence that they are distinct, meaningful conditions on the development plans.
Nothing in the confirmatory samples is consulted.

    python -m openvlharness.parsec_vl.agentic.calibration --estimates-profile <E0 profile> \
        --calibration-id calib-20261206-r1 [--investigations 24]
"""

from __future__ import annotations

import argparse
import statistics
import sys
from pathlib import Path
from types import SimpleNamespace

from .checkpoints import atomic_write_json, atomic_write_text
from .run_identity import REPO, fingerprint, utc_now

OUT = REPO / "outputs/parsec_vl/icaps2027-agentic-experiments/calibration"


def calibrate(ctx, n: int) -> dict:
    from .investigations import deadline_for, reference_times
    from .suite import budget_distinctness, selection_population

    est, src = ctx.estimates()
    invs = selection_population(ctx, n)
    levels = ctx.config["deadlines"]["levels"]
    rows = []
    for inv in invs:
        res = ctx.config["resources"]
        caps = {k: v for k, v in res["default"].items() if k != "note"}
        refs = reference_times(inv, capacities=caps, workers=res["workers"], per_worker=res["per_worker_cap"],
                               seconds=ctx.config["reference"]["exact_seconds"])
        t_opt, t_wait = float(refs["T_opt"]), float(refs["T_wait"])
        dl = {lv: deadline_for(lv, refs, levels) for lv in levels}
        rows.append({"investigation_id": inv.investigation_id, "family": inv.family,
                     "structure": inv.extra.get("structure") if isinstance(inv.extra, dict) else None,
                     "T_opt": round(t_opt, 4), "T_wait": round(t_wait, 4),
                     "speculation_gap_s": round(t_wait - t_opt, 4), "degenerate": t_wait - t_opt < 1e-6,
                     "deadlines": dl, "tight_below_wait": dl.get("TIGHT") is not None and dl["TIGHT"] < t_wait,
                     "distinct_deadlines": len({round(v, 6) for v in dl.values()})})
    gaps = [r["speculation_gap_s"] for r in rows]
    budgets = budget_distinctness(ctx, invs)
    refined = None
    if (ctx.config.get("workloads") or {}).get("generator") == "refined_v2":
        from .workloads import STRATA, describe, quota_report

        res = ctx.config["resources"]
        caps = {k: v for k, v in res["default"].items() if k != "note"}
        desc = [describe(inv, capacities=caps, workers=res["workers"], per_worker=res["per_worker_cap"],
                         deadline_levels=levels, seconds=ctx.config["reference"]["exact_seconds"]) for inv in invs]
        refined = {"rows": [{"investigation_id": d["investigation_id"], "structure": d["structure"],
                             "strata": d["strata"]["members"], "basis": d["strata"].get("basis"),
                             "budget_anchors": d["budget"], "deadline_class": {lv: v["classification"] for lv, v in d["deadline"]["levels"].items()},
                             "timing_insensitive": d["deadline"].get("timing_insensitive")} for d in desc],
                   "strata_counts": {s: sum(1 for d in desc if s in d["strata"]["members"]) for s in STRATA},
                   "quota_report": quota_report(desc, ((ctx.config.get("workloads") or {}).get("quotas") or {})
                                                .get("physical") or {}),
                   "budget_sensitive": sum(1 for d in desc if "S-BUD" in d["strata"]["members"]),
                   "timing_insensitive": sum(1 for d in desc if d["deadline"].get("timing_insensitive")),
                   "deadline_classes": {lv: {c: sum(1 for d in desc if d["deadline"]["levels"][lv]["classification"] == c)
                                             for c in sorted({d["deadline"]["levels"][lv]["classification"] for d in desc})}
                                        for lv in levels}}
    return {"generated": utc_now(), "split": ctx.split, "investigations": len(rows),
            "estimates_source": src, "estimates_meta": ctx.estimates_meta, "estimates": est,
            "deadline_levels": levels, "budget_levels": ctx.config["budgets"]["levels"],
            "deadline_summary": {
                "degenerate_investigations": sum(r["degenerate"] for r in rows),
                "tight_below_wait": sum(r["tight_below_wait"] for r in rows),
                "all_levels_distinct": sum(r["distinct_deadlines"] == len(levels) for r in rows),
                "speculation_gap_s": {"median": round(statistics.median(gaps), 4) if gaps else None,
                                      "min": min(gaps, default=None), "max": max(gaps, default=None)}},
            "budget_summary": {k: v for k, v in budgets.items() if k != "rows"},
            "deadline_rows": rows, "budget_rows": budgets["rows"], "refined_structure": refined,
            "rule": "development split only; levels are reported, never tuned on evaluation outcomes",
            "config_fingerprint": ctx.config.get("_fingerprint")}


def render(doc: dict) -> str:
    d, b = doc["deadline_summary"], doc["budget_summary"]
    n = doc["investigations"]
    L = ["# Deadline and budget calibration (development plans)", "",
         f"Generated {doc['generated']}; split `{doc['split']}`; {n} investigations; "
         f"estimates: {doc['estimates_meta'].get('source')} (fingerprint {str(doc['estimates_meta'].get('fingerprint'))[:12]}).",
         "", "## Deadlines", "",
         f"- Degenerate investigations (T_opt = T_wait; every level collapses, speculation cannot help): "
         f"{d['degenerate_investigations']}/{n}.",
         f"- TIGHT below T_wait (speculation required to meet it): {d['tight_below_wait']}/{n}.",
         f"- All {len(doc['deadline_levels'])} levels distinct: {d['all_levels_distinct']}/{n}.",
         f"- Speculation gap T_wait - T_opt (s): {d['speculation_gap_s']}.", "",
         "| Investigation | Family | T_opt | T_wait | " + " | ".join(doc["deadline_levels"]) + " |",
         "|---" * (4 + len(doc["deadline_levels"])) + "|"]
    for r in doc["deadline_rows"]:
        L.append(f"| {r['investigation_id']} | {r['family']} | {r['T_opt']} | {r['T_wait']} | "
                 + " | ".join(str(r["deadlines"][lv]) for lv in doc["deadline_levels"]) + " |")
    L += ["", "## Budgets", "",
          f"- Distinct budget conditions per investigation (histogram): {b['distinct_conditions_histogram']}.",
          f"- Investigations with coinciding levels: {b['investigations_with_duplicates']}/{b['investigations']}.",
          f"- Rule: {b['rule']}.", "",
          "| Investigation | Mandatory (worst) | Total | " + " | ".join(doc["budget_levels"]) + " | Duplicates |",
          "|---" * (4 + len(doc["budget_levels"])) + "|"]
    for r in doc["budget_rows"]:
        L.append(f"| {r['investigation_id']} | {r['mandatory_worst']} | {r['total_charge']} | "
                 + " | ".join(str(r["caps"][lv]) for lv in doc["budget_levels"]) + f" | {r['duplicates'] or '—'} |")
    rf = doc.get("refined_structure")
    if rf:
        L += ["", "## Refined workload structure (refined_v2)", "",
              f"- Strata counts: {rf['strata_counts']}; quota shortfalls: {rf['quota_report']['shortfalls'] or 'none'}.",
              f"- Budget-sensitive (S-BUD): {rf['budget_sensitive']}/{n}; timing-insensitive: {rf['timing_insensitive']}/{n}.",
              f"- Deadline classes: {rf['deadline_classes']}.", "",
              "| Investigation | Structure | Strata | Budget anchors | Deadline classes per level |", "|---|---|---|---|---|"]
        for r in rf["rows"]:
            ba = r["budget_anchors"]
            L.append(f"| {r['investigation_id']} | {r['structure']} | {','.join(r['strata']) or '—'} | "
                     f"tight {ba.get('tight')} / mod {ba.get('moderate')} / loose {ba.get('loose')} | {', '.join(f'{k}:{v[:9]}' for k, v in r['deadline_class'].items())} |")
    L += ["", "Degenerate investigations remain in every population (negative controls); their deadline-level "
          "comparisons are reported as non-informative rather than removed.", ""]
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--estimates-profile", required=True, help="frozen E0 duration_estimates.json")
    ap.add_argument("--calibration-id", required=True, help="new output directory name (never overwritten)")
    ap.add_argument("--investigations", type=int, default=24)
    ap.add_argument("--mode", default="minor")
    args = ap.parse_args(argv)
    out = OUT / args.calibration_id
    if (out / "calibration.json").exists():
        raise SystemExit(f"{out} already holds a calibration; choose a new --calibration-id")
    from .reference import ensure_ortools
    from .suite import new_context

    ensure_ortools()
    ns = SimpleNamespace(mode=args.mode, run_id=f"_calibration-{args.calibration_id}", output_dir=str(out / "_ctx"),
                         split="development", estimates_profile=args.estimates_profile, deployment=None, gpus=None,
                         replicas=None)
    ctx = new_context(ns, suite="main_paper")
    doc = calibrate(ctx, args.investigations)
    doc["fingerprint"] = fingerprint({k: v for k, v in doc.items() if k != "generated"})
    out.mkdir(parents=True, exist_ok=True)
    atomic_write_json(out / "calibration.json", doc)
    atomic_write_text(out / "CALIBRATION.md", render(doc))
    print(f"wrote {out / 'CALIBRATION.md'}")
    print(f"deadlines: {doc['deadline_summary']}")
    print(f"budgets: {doc['budget_summary']['distinct_conditions_histogram']} "
          f"({doc['budget_summary']['investigations_with_duplicates']} with coinciding levels)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
