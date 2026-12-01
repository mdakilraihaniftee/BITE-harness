#!/usr/bin/env python3
"""Create the human-readable companion to the publication CSV files."""

import argparse
import json
from pathlib import Path
from statistics import mean


def read(path):
    return json.loads(path.read_bytes())


def tables(out):
    pub = out / "publication"
    summary = read(pub / "summary.json")
    support = read(out / "real-tools/support-controls.json")
    ordinary = read(out / "ordinary-scheduling.json")
    selection = read(out / "development-selection.json")
    supplement = read(out / "production-structure-supplement.json")
    transcript = next((out / name for name in ("all-tests.log", "full-tests.log") if (out / name).exists()), None)
    status = transcript.read_text().splitlines()[-1] if transcript is not None else None

    def scalar(value):
        if value is None:
            return "—"
        if isinstance(value, float):
            return f"{value:.3f}"
        return str(value).replace("|", "/")

    docs = ["# Publication tables", "", "Means use the declared evidence-time and charge objective. Counts of exact "
            "references are solved subsets. Comparisons outside the primary family are descriptive.", ""]

    def table(title, rows, columns):
        docs.extend([f"## {title}", "", "| " + " | ".join(columns) + " |",
                     "| " + " | ".join("---" for _ in columns) + " |",
                     *["| " + " | ".join(scalar(row.get(key)) for key in columns) + " |" for row in rows], ""])

    table("1. Benchmark and factors", [{"tier": k, "n": v} for k, v in summary["counts"].items()], ("tier", "n"))
    table("2. Independent exact validation", ({"cohort": "prior", "n": summary["analytical_regression"]},
                                            {"cohort": "new", "n": summary["counts"]["analytical"]}), ("cohort", "n"))
    table("3. Exact-reference coverage", [r for r in summary["master"] if r["policy"] in
          ("adopted", "private", "root_only", "clairvoyant")], ("policy", "cases", "robust_or_solved", "limits"))
    table("4. Conformance", [{"property": "dependent eligibility", "matched": "adopted"},
                            {"property": "information", "matched": "world-invariant durations"},
                            {"property": "physical runtime", "matched": "asynchronous, nominal prediction only"}],
          ("property", "matched"))
    table("5. Admission", summary["admission"], ("arm", "offered", "allowed", "unsafe_allowed", "safe_rejected"))
    table("6. Ordinary parallelism and speculation", [{"comparison": k, "saving_ms": ordinary[k]}
        for k in ("ordinary_parallelism_ms", "speculation_ms")], ("comparison", "saving_ms"))
    table("7. Bound ablation", summary["roots"], ("arm", "runs", "worlds", "candidate_pruned", "partial_pruned",
                                                "transitions", "mean_ms"))
    tight = [r for r in summary["generation"] if r["mode"] == "0" and r["ready"] == 31]
    table("8. Tight width-31 generation", tight, ("case", "generator", "examined", "feasible", "median_ms"))
    table("9. Rollout comparators", [r for r in summary["pairs"] if r["metric"] == "objective_ms" and r["policy"] == "selected"],
          ("baseline", "n", "mean", "median", "ci95_low", "ci95_high", "wins", "ties", "losses"))
    table("10. Selective and anytime", [r for r in summary["master"] if r["policy"] in
          ("base", "complete", "anytime", "selected", "short")],
          ("policy", "objective_ms", "serialized_total_ms", "fallbacks", "retained", "gated", "certified"))
    table("11. Monte Carlo and planning", summary["planning"], ("processes", "warm", "runs", "median_ms", "deadlines", "regret_ms"))
    table("12. Larger workloads", summary["scaled"], ("cohort", "policy", "robust_or_solved", "objective_ms",
                                                     "serialized_total_ms", "fallbacks", "retained"))
    table("13. Reoptimized objectives", summary["sensitivity"], ("penalty", "policy", "robust_or_solved", "evidence_ms", "calls"))
    table("14. Fixed-truth robustness", summary["robustness"], ("policy", "n", "mean", "median", "ci95_low", "ci95_high"))
    families = sorted({r["family"] for r in summary["timing"]})
    table("15. Timing information", [{"family": f, "n": len(rows),
                     "exact_ms": mean(r["exact_ms"] for r in rows),
                     "explicit_ms": mean(r["explicit_outcome_policy_ms"] for r in rows)}
                     for f in families for rows in [[r for r in summary["timing"] if r["family"] == f]]],
          ("family", "n", "exact_ms", "explicit_ms"))
    table("16. Production", summary["production"], ("policy", "runs", "completed", "ready_ms", "host_ms", "calls", "planning_ms"))
    table("17. Runtime fidelity", [{"metric": k, "value": v} for k, v in summary["fidelity"].items()], ("metric", "value"))
    table("18. External real tools", [{"status": "preflight only", "cap": 72, "executed": 0,
                                     "cap_test": support["limit_enforcement"]}], ("status", "cap", "executed", "cap_test"))
    table("19. Closest literature", [{"method": "Yu, Wang and Chen", "adaptation": "post-decision reuse"},
          {"method": "INTENT", "adaptation": "probability-weighted projected cost"},
          {"method": "generic bounded rollout", "adaptation": "equivalent unavoidable charges"}], ("method", "adaptation"))
    table("20. Development selection", [{"policy": k, "mean_serial_ms": v, "retained": k == selection["variant"]}
                for k, v in selection["means"].items()], ("policy", "mean_serial_ms", "retained"))
    table("21. Verification", [{"check": "full regression", "result": status},
                               {"check": "distinct production DAGs", "result": supplement["distinct_labeled_graphs"]}],
          ("check", "result"))
    table("22. Remaining optional work", [{"item": "external router", "status": "authorization required"},
          {"item": "private host execution", "status": "deferred"},
          {"item": "general cancellation characterization", "status": "outside fixed obligations"}], ("item", "status"))
    (pub / "TABLES.md").write_text("\n".join(docs))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    tables(cli.parse_args().root)
