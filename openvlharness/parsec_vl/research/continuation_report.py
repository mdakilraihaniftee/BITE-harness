"""Generate verified tables, figures and quantitative claim records."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import mean, median

from .continuation import POLICY, verify
from .experiments import save

TRACKED = ("serial", "early_start", "legacy_inspired", "ready_only", "joint_priority", "scenario_selective", "summed_obligations",
           "static_prior", "posterior_greedy", POLICY, "no_protection", "best_fixed_list", "root_only", "exact")


def paired(rows, method, baseline, metric="objective_ms"):
    differences = []
    relative = []
    for case in rows:
        left, right = (case["rows"][key] for key in (method, baseline))
        if left.get("objective_ms") is None or right.get("objective_ms") is None:
            continue
        differences.append(right[metric] - left[metric])
        relative.append((right[metric] - left[metric]) / right[metric] if right[metric] else 0)
    rng = Random(77177)
    result = {"n": len(differences), "wins": sum(d > 1e-7 for d in differences),
              "ties": sum(abs(d) <= 1e-7 for d in differences), "losses": sum(d < -1e-7 for d in differences)}
    if differences:
        bootstrap = sorted(mean(rng.choices(differences, k=len(differences))) for _ in range(4000))
        result.update(mean_ms=mean(differences), median_ms=median(differences),
                      interval95_ms=[bootstrap[99], bootstrap[3899]],
                      mean_relative=mean(relative), at_least_5_percent=sum(d >= 0.05 for d in relative))
    return result


def master(rows):
    output = []
    for name in TRACKED:
        all_rows = [case["rows"][name] for case in rows]
        valid = [row for row in all_rows if row.get("objective_ms") is not None]
        exact = [case["rows"]["exact"]["objective_ms"] for case in rows
                 if case["rows"][name].get("objective_ms") is not None and case["rows"]["exact"].get("objective_ms") is not None]
        comparable = [case["rows"][name]["objective_ms"] for case in rows
                      if case["rows"][name].get("objective_ms") is not None and case["rows"]["exact"].get("objective_ms") is not None]
        output.append({
            "policy": name, "cases": len(rows), "robust_n": len(valid),
            "mean_completion": mean(row.get("completion", 0) for row in all_rows),
            "mean_objective_robust_ms": mean(row["objective_ms"] for row in valid) if valid else None,
            "mean_answer_robust_ms": mean(row["elapsed_ms"] for row in valid) if valid else None,
            "mean_exact_gap": mean((a - b) / b for a, b in zip(comparable, exact)) if exact else None,
            "mean_calls_robust": mean(row["cost"] for row in valid) if valid else None,
            "median_root_blocking_ms": median(row["root_blocking_ms"] for row in all_rows)
            if "root_blocking_ms" in all_rows[0] and name != "best_fixed_list" else None,
            "median_exact_or_evaluation_ms": median(row["offline_seconds"] * 1000 for row in all_rows),
        })
    return output


def runtime(rows):
    report = []
    for cases in ("A", "B"):
        grouped = defaultdict(list)
        for case in rows:
            if case["category"] == cases:
                for row in case["rows"]:
                    grouped[row["policy"]].append(row)
        for policy, samples in sorted(grouped.items()):
            complete = [row for row in samples if row["status"] == "completed"]
            report.append({
                "category": cases, "policy": policy, "runs": len(samples), "completed": len(complete),
                "mean_physical_span_ms": mean(row["span_seconds"] * 1000 for row in samples) if cases == "A" else None,
                "mean_evidence_ms": mean(row["answer_seconds"] * 1000 for row in complete) if cases == "B" and complete else None,
                "mean_return_ms": mean(row["drain_seconds"] * 1000 for row in complete) if cases == "B" and complete else None,
                "mean_charged_calls": mean(row["budget"]["global"]["tool_calls"]["used"] for row in samples),
                "mean_fixture_service_invocations": mean(len(row["calls"]) for row in samples),
                "mean_planning_ms": mean(row["planning_seconds"] * 1000 for row in samples) if cases == "B" else None,
            })
    replay = [row for case in rows for row in case["rows"] if row.get("model") is not None]
    errors = [1000 * row["answer_seconds"] - row["model"]["answer_ms"] for row in replay]
    agreement = {"runs": len(replay), "completion_matches": sum(
        (row["status"] == "completed") == row["model"]["complete"] for row in replay),
        "charge_matches": sum(len(row["calls"]) == row["model"]["charged_units"] for row in replay),
        "mean_absolute_answer_error_ms": mean(map(abs, errors)),
        "median_signed_answer_error_ms": median(errors)}
    comparisons = {}
    for category, primary, reference, time_key in (
        ("A", "lookahead", "actual_e5", "span_seconds"),
        ("B", "lookahead", "posterior", "answer_seconds"),
        ("B", "lookahead", "wait", "answer_seconds"),
        ("B", "lookahead", "legacy", "answer_seconds"),
    ):
        pairs = []
        calls = []
        for case in rows:
            if case["category"] != category:
                continue
            arms = {(row["policy"], row["repeat"]): row for row in case["rows"]}
            deltas = []
            for policy, repeat in arms:
                if policy != primary:
                    continue
                a, b = arms[primary, repeat], arms[reference, repeat]
                if a["status"] == b["status"] == "completed":
                    deltas.append(1000 * (b[time_key] - a[time_key]))
                    calls.append(len(b["calls"]) - len(a["calls"]))
            if deltas:
                pairs.append(mean(deltas))
        comparisons[f"{category}:{reference}"] = {"distinct_matched": len(pairs), "run_pairs": len(calls),
                                                    "mean_ms_saved": mean(pairs) if pairs else None,
                                                    "mean_calls_saved": mean(calls) if calls else None}
    return report, agreement, comparisons


def write_csv(path: Path, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(key for row in rows for key in row)))
        writer.writeheader()
        writer.writerows(rows)


def build(root):
    data = {tier: verify(root / tier)["results"]
            for tier in ("analytical", "smoke", "pilot", "heldout", "frontier", "stress", "fixtures")}
    heldout = data["heldout"]
    master_rows = master(heldout)
    fixtures, agreement, fixture_comparison = runtime(data["fixtures"])
    family_rows = [{"family": family, **paired([row for row in heldout if row["family"] == family],
                                               POLICY, "best_fixed_list")}
                   for family in sorted({row["family"] for row in heldout})]
    comparisons = {}
    for method, baseline in (
        (POLICY, "early_start"), (POLICY, "posterior_greedy"), (POLICY, "static_prior"),
        (POLICY, "best_fixed_list"), (POLICY, "joint_priority"), (POLICY, "legacy_inspired"),
        ("exact", "root_only"), ("exact", "best_fixed_list"),
        ("reverse_prior", POLICY), ("flat_prior", POLICY), ("short_estimates", POLICY), ("long_estimates", POLICY),
    ):
        comparisons[f"{method}:{baseline}"] = paired(heldout, method, baseline)
    frontier = []
    for slack in range(4):
        cases = [case for case in data["frontier"] if case["name"].endswith(f"slack-{slack}")]
        for method in (POLICY, "legacy_inspired", "ready_only", "scenario_selective", "summed_obligations", "exact"):
            frontier.append({"slack": slack, "policy": method, "cases": len(cases), "robust": sum(
                case["rows"][method].get("completion") == 1 for case in cases),
                "mean_wasted_units": mean(case["rows"][method]["waste"] for case in cases)})
    starvation = {label: sum(case["rows"][label].get("budget_dead_end", 0) > 0 for case in heldout)
                  for label in ("legacy_inspired", "no_protection", POLICY)}
    exact_cases = [case for case in heldout if case["rows"]["exact"]["status"] == "EXACT"]
    fixed_gap = sum(max(0.0, case["rows"]["best_fixed_list"]["objective_ms"] - case["rows"]["exact"]["objective_ms"])
                    for case in exact_cases)
    closure_cases = [case for case in exact_cases
                     if case["rows"]["best_fixed_list"]["objective_ms"] > case["rows"]["exact"]["objective_ms"] + 1e-7]
    captured = sum(case["rows"]["best_fixed_list"]["objective_ms"] - case["rows"][POLICY]["objective_ms"]
                   for case in closure_cases)
    results = {"cases": {tier: len(rows) for tier, rows in data.items()}, "master": master_rows, "pairs": comparisons,
               "exact_status": dict(Counter(case["rows"]["exact"]["status"] for case in heldout)),
               "exact_state_median": median(case["rows"]["exact"]["states"] for case in heldout),
               "exact_state_max": max(case["rows"]["exact"]["states"] for case in heldout),
               "family": family_rows, "fixtures": fixtures, "fixture_comparison": fixture_comparison,
               "runtime_model_agreement": agreement, "frontier": frontier, "starvation_cases": starvation,
               "fixed_gap_closure": captured / fixed_gap if fixed_gap else None,
               "stress_pairs": {method: paired(data["stress"], POLICY, method)
                                for method in ("early_start", "joint_priority", "posterior_greedy")},
               "stress_robust": {method: sum(case["rows"][method].get("completion") == 1 for case in data["stress"])
                                 for method in (POLICY, "early_start", "joint_priority", "legacy_inspired")}}
    publication = root / "publication"
    publication.mkdir(parents=True, exist_ok=True)
    save(publication / "summary.json", results)
    save(publication / "claim-manifest.json", _claims(root, results))
    for name, rows in (("master", master_rows), ("fixture-summary", fixtures), ("family", family_rows),
                       ("frontier", frontier), ("paired", [{"pair": key, **row} for key, row in comparisons.items()])):
        write_csv(publication / f"{name}.csv", rows)
    _figures(publication, data, results)
    print(f"Built verified tables and figures in {publication}")


def _claims(root, results):
    claims = []
    entries = (
        ("all-policy summaries", "heldout", "master"),
        ("matched objective comparisons and intervals", "heldout", "pairs"),
        ("reference coverage and work", "heldout", "exact_status"),
        ("budget-starvation counts", "heldout", "starvation_cases"),
        ("fixed reference gap recovery on positive-opportunity cases", "heldout", "fixed_gap_closure"),
        ("budget frontier", "frontier", "frontier"),
        ("local visual performance", "fixtures", "fixture_comparison"),
        ("model versus local scheduler", "fixtures", "runtime_model_agreement"),
        ("larger modeled cases", "stress", "stress_pairs"),
    )
    for claim, tier, field in entries:
        identity = json.loads((root / tier / "freeze.json").read_text())["identity"]
        claims.append({"claim": claim, "summary_field": field, "evaluation": tier, "identity": identity,
                       "source": f"../{tier}/results.json", "raw": f"../{tier}/raw/",
                       "derivation": "scripts/parsec.py research continuation report"})
    return claims


def _figures(out, data, results):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = ["#155e75", "#0f766e", "#d97706", "#7868a6"]
    fig_dir = out / "figures"
    fig_dir.mkdir(exist_ok=True)

    def figure(name, title, draw):
        fig, ax = plt.subplots(figsize=(7.4, 4.2), layout="constrained")
        draw(ax)
        ax.set_title(title, loc="left", fontsize=12, weight="bold")
        ax.spines[["top", "right"]].set_visible(False)
        for ext in ("png", "pdf"):
            fig.savefig(fig_dir / f"{name}.{ext}", dpi=180)
        plt.close(fig)

    def problem(ax):
        for index, (name, start, finish, label) in enumerate(
            (("Early probe", 0, 1, "OCR"), ("Late probe", 0, 2.6, "Grounding"),
             ("Fallback pool", 1, 3.2, "Selected crop prefix"))
        ):
            ax.barh(index, finish - start, left=start, color=colors[index], height=0.55)
            ax.text((start + finish) / 2, index, label, color="white", ha="center", va="center")
        ax.axvline(1, color="#444444", linestyle="--")
        ax.axvline(2.6, color="#444444", linestyle=":")
        ax.set_yticks(range(3), ("Early probe", "Late probe", "Fallback pool"))
        ax.invert_yaxis()
        ax.set_xlabel("Model time (s)")
    figure("01-problem", "Two probes and one contended fallback pool", problem)

    def adaptivity(ax):
        gaps = [100 * (r["rows"]["root_only"]["objective_ms"] - r["rows"]["exact"]["objective_ms"])
                / r["rows"]["root_only"]["objective_ms"] for r in data["heldout"]]
        ax.hist(gaps, bins=14, color=colors[0])
        ax.axvline(5, color=colors[2], linestyle="--")
        ax.set(xlabel="Exact objective improvement over root-only policy (%)", ylabel="Held-out cases")
    figure("02-adaptivity", "Value of adaptive decisions in the exact model", adaptivity)

    def frontier(ax):
        for j, method in enumerate(("one_observation", "legacy_inspired", "summed_obligations", "exact")):
            rows = [row for row in results["frontier"] if row["policy"] == method]
            ax.plot([row["slack"] for row in rows], [row["robust"] / row["cases"] for row in rows],
                    label=method.replace("_", " "), color=colors[j], marker=("o", "s", "D", "x")[j])
        ax.set(xlabel="Global call-unit slack", ylabel="Robust case fraction", ylim=(0, 1.05))
        ax.legend(frameon=False, fontsize=8)
    figure("03-frontier", "Completion across the budget frontier", frontier)

    def timeline(ax):
        trace = data["smoke"][0]["rows"]["online_trace"]
        ax.scatter([row["time_ms"] for row in trace], [0] * len(trace), color=colors[0])
        for n, row in enumerate(trace):
            label = ", ".join(row.get("dispatch", [])) or ("Answer" if row.get("answer") else "Continue")
            ax.annotate(label, (row["time_ms"], 0), xytext=(0, 20 if n % 2 == 0 else -24),
                        textcoords="offset points", ha="center", fontsize=8)
        ax.set(yticks=[], ylim=(-1, 1), xlabel="Event time (ms)")
    figure("04-timeline", "Progressive execution in the diagnostic world", timeline)

    def pairplot(keys, ax):
        pairs = [results["pairs"][key] for key in keys]
        mids = [row["mean_ms"] for row in pairs]
        ax.errorbar(mids, range(len(keys)), xerr=[
            [mid - row["interval95_ms"][0] for mid, row in zip(mids, pairs)],
            [row["interval95_ms"][1] - mid for mid, row in zip(mids, pairs)]],
            fmt="o", color=colors[0], capsize=4)
        ax.axvline(0, color="#777777", linewidth=1)
        ax.set_yticks(range(len(keys)), [key.split(":")[1 if key.startswith(POLICY) else 0].replace("_", " ")
                                        for key in keys])
        ax.set_xlabel("Paired mean objective difference (ms)")
    figure("05-baselines", "Objective saved by one-observation ranking",
           lambda ax: pairplot([f"{POLICY}:{b}" for b in ("early_start", "joint_priority", "best_fixed_list")], ax))

    def production(ax):
        rows = [row for row in results["fixtures"] if row["category"] == "B"]
        ax.barh([row["policy"] for row in rows], [row["completed"] for row in rows], color=colors[0])
        ax.set(xlabel="Completed runs out of 36", xlim=(0, 38))
    figure("06-production", "Two-actor production execution with local transports", production)

    def overhead(ax):
        samples = [r["rows"][POLICY]["root_blocking_ms"] for r in data["heldout"]]
        exact = [r["rows"]["exact"]["offline_seconds"] * 1000 for r in data["heldout"]]
        ax.boxplot([samples, exact], tick_labels=["Online root decision", "Offline exact solve"])
        ax.set(yscale="log", ylabel="Wall time (ms, log scale)")
    figure("07-planning", "Deliberation cost on the exact benchmark", overhead)

    figure("08-ablation", "Objective saved by ranking with one observed event",
           lambda ax: pairplot([f"{POLICY}:{b}" for b in ("static_prior", "posterior_greedy")], ax))
    figure("09-robustness", "Objective under prior and duration misspecification",
           lambda ax: pairplot([f"{a}:{POLICY}" for a in ("reverse_prior", "flat_prior", "short_estimates",
                                                          "long_estimates")], ax))

    def practical(ax):
        rows = [row for row in results["fixtures"] if row["category"] == "A"]
        ax.bar([row["policy"].replace("_", " ") for row in rows],
               [row["mean_physical_span_ms"] for row in rows], color=colors[:2])
        ax.set_ylabel("Mean physical activity span (ms)")
    figure("10-visual-fixture", "Actual E5 and host-declared execution on the sign fixture", practical)
