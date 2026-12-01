"""Generate statistical tables and figures directly from verified checkpoints."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from random import Random
from statistics import mean, median

from .experiments import digest, save
from .final_study import TIERS, verify

POLICIES = ("serial", "early_start", "legacy_cap", "ready_only", "summed_obligations", "fixed_priority",
            "historical_deferral", "scenario_selective", "protected_base", "best_fixed", "root_only",
            "conventional_rollout", "sampled_rollout", "unbounded_objective_rollout", "bounded_objective_rollout",
            "selective_effort", "rollout", "adopted", "private", "clairvoyant")


def average(values):
    vals = [value for value in values if value is not None]
    return mean(vals) if vals else None


def effect(differences):
    if not differences:
        return {"n": 0}
    rng = Random(11537)
    draws = sorted(mean(rng.choices(differences, k=len(differences))) for _ in range(4000))
    return {"n": len(differences), "mean": mean(differences), "median": median(differences),
            "ci95_low": draws[99], "ci95_high": draws[3899], "wins": sum(d > 1e-7 for d in differences),
            "ties": sum(abs(d) <= 1e-7 for d in differences), "losses": sum(d < -1e-7 for d in differences)}


def pair(data, method, baseline, field="objective_ms"):
    comparisons = []
    for row in data:
        left, right = (row["rows"].get(key, {}) for key in (method, baseline))
        a, b = left.get(field), right.get(field)
        if a is not None and b is not None:
            comparisons.append(b - a)
    return {"method": method, "baseline": baseline, "metric": field, **effect(comparisons)}


def master(data):
    output = []
    for name in POLICIES:
        rows = [row["rows"][name] for row in data if name in row["rows"]]
        if not rows:
            continue
        gaps = []
        for row in data:
            reference = row["rows"].get("adopted", {}).get("objective_ms")
            actual = row["rows"].get(name, {}).get("objective_ms")
            if actual is not None and reference:
                gaps.append((actual - reference) / reference)
        robust = [row for row in rows if row.get("objective_ms") is not None]
        output.append({
            "policy": name, "cases": len(rows), "robust": len(robust),
            "mean_completion": average(r.get("completion") for r in rows),
            "mean_objective_ms": average(r.get("objective_ms") for r in robust),
            "mean_evidence_ms": average(r.get("elapsed_ms") for r in robust),
            "mean_charged_units": average(r.get("cost") for r in robust),
            "mean_wasted_units": average(r.get("waste") for r in robust),
            "mean_drain_ms": average(r.get("drain_ms") for r in robust),
            "mean_adopted_gap": average(gaps) if name not in {"private", "clairvoyant"} else None,
            "mean_root_decision_ms": average(r.get("root_ms", r.get("root_blocking_ms")) for r in rows),
            "mean_root_inclusive_ms": average(r.get("root_inclusive_ms") for r in robust),
            "mean_serial_deliberation_ms": average(r.get("serial_deliberation_ms") for r in robust),
            "deadlines": sum(r.get("deadlines", 0) for r in rows),
            "limits": sum(r.get("status") == "LIMIT" for r in rows),
        })
    return output


def fixtures(data):
    grouped = defaultdict(list)
    series = defaultdict(list)
    paired = defaultdict(list)
    predictive = []
    decisions_agree = []
    for case in data:
        per_plan = {(row["policy"], row["repeat"]): row for row in case["rows"]}
        for row in case["rows"]:
            grouped[row["policy"]].append(row)
            model = row.get("model_comparison")
            if model:
                predictive.append((row, model))
                first = next((event["batch"] for event in row["events"] if event["event"] == "rollout_decision"), None)
                decisions_agree.append(first == model["dispatch"][0])
        for policy in ("legacy", "protected", "lookahead"):
            out = []
            for _, repeat in sorted(key for key in per_plan if key[0] == "rollout"):
                a, b = per_plan["rollout", repeat], per_plan[policy, repeat]
                if a["status"] != "completed" or b["status"] != "completed":
                    continue
                sa, sb = (r["budget"]["global"]["tool_calls"]["used"] for r in (a, b))
                delta = (b["answer_seconds"] - a["answer_seconds"]) * 1000
                row = {"evidence": delta, "drain": (b["drain_seconds"] - a["drain_seconds"]) * 1000,
                       "charges": sb - sa, "objective": delta + 15 * (sb - sa)}
                if policy == "protected":
                    forecast = b["model_comparison"]["evidence_ms"] - a["model_comparison"]["evidence_ms"]
                    row.update(model=forecast, paired_error=delta - forecast,
                               matched_rank=(abs(delta) <= 1 and abs(forecast) <= 1)
                               or (delta > 1 and forecast > 1) or (delta < -1 and forecast < -1))
                out.append(row)
            if out:
                per_case = {k: mean(row[k] for row in out) for k in out[0]}
                series[policy].append(per_case)
                paired[policy].append({"fixture": case["name"], "pairs": len(out), **per_case,
                                       "range_ms": max(row["evidence"] for row in out)
                                       - min(row["evidence"] for row in out)})
    errors = [1000 * row["answer_seconds"] - model["evidence_ms"] for row, model in predictive]
    result = []
    for policy, rows in grouped.items():
        successful = [row for row in rows if row["status"] == "completed"]
        result.append({"policy": policy, "runs": len(rows), "completed": len(successful),
                       "mean_answer_ms": average(1000 * row["answer_seconds"] for row in successful),
                       "mean_return_ms": average(1000 * row["drain_seconds"] for row in successful),
                       "mean_planning_ms": average(1000 * row["planning_seconds"] for row in rows),
                       "mean_charges": average(row["budget"]["global"]["tool_calls"]["used"] for row in rows)})
    differences = {policy: {key: effect([row[key] for row in series[policy]]) for key in series[policy][0]}
                   for policy in series}
    return {"policies": result, "pairs": differences, "per_fixture": dict(paired), "model_runs": len(predictive),
            "model_charge_matches": sum(row["budget"]["global"]["tool_calls"]["used"] == model["charges"]
                                        for row, model in predictive),
            "model_completion_matches": sum((row["status"] == "completed") == model["completed"]
                                            for row, model in predictive),
            "model_first_batch_matches": sum(decisions_agree), "model_mae_ms": average(map(abs, errors)),
            "model_bias_ms": average(errors)}


def _csv(path, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)


def build(root):
    data = {tier: verify(root / tier)["results"] for tier in TIERS}
    output = root / "publication"
    output.mkdir(exist_ok=True)
    heldout = data["heldout"]
    summary = {"sizes": {tier: len(items) for tier, items in data.items()},
               "master": master(heldout), "stress": master(data["stress"]), "runtime": fixtures(data["fixtures"])}
    pairs = [pair(heldout, "rollout", key) for key in (
        "protected_base", "best_fixed", "historical_deferral", "scenario_selective", "conventional_rollout", "early_start")]
    pairs += [pair(heldout, "rollout", "protected_base", f) for f in (
        "elapsed_ms", "cost", "root_inclusive_ms", "serial_deliberation_ms")]
    pairs.extend(pair(heldout, a, b) for a, b in (
        ("adopted", "root_only"), ("adopted", "best_fixed"), ("private", "adopted"),
        ("clairvoyant", "private"), ("bounded_objective_rollout", "unbounded_objective_rollout")))
    summary["pairs"] = pairs
    summary["stress_pairs"] = [pair(data["stress"], "rollout", arm) for arm in ("protected_base", "early_start", "fixed_priority")]
    summary["by_family"] = [{"family": family,
                             **pair([row for row in heldout if row["stratum"] == family], "rollout", "protected_base")}
                            for family in sorted({row["stratum"] for row in heldout})]
    work = Counter()
    for case in heldout:
        a, b = (case["rows"][key] for key in ("unbounded_objective_rollout", "bounded_objective_rollout"))
        if a["deadlines"] or b["deadlines"]:
            continue
        work.update({"paired": 1, "unbounded_worlds": a["worlds_evaluated"], "bounded_worlds": b["worlds_evaluated"]})
    work["unbounded_eval_ms"] = average(c["rows"]["unbounded_objective_rollout"]["evaluation_ms"] for c in heldout)
    work["bounded_eval_ms"] = average(c["rows"]["bounded_objective_rollout"]["evaluation_ms"] for c in heldout)
    summary["rollout_work"] = dict(work)
    profiles = [
        {"ready": row["root_ready"], "tightness": row["global_tightness"], "worlds": row["worlds"],
         "actors": row["actors"], "type": "tight" if "-True-" in row["name"] else "loose",
         "conventional": row["rows"]["conventional_True"]["median_ms"],
         "structured": row["rows"]["structured_True"]["median_ms"],
         "conventional_examined": row["rows"]["conventional_True"]["examined"],
         "structured_examined": row["rows"]["structured_True"]["examined"],
         "feasible": row["rows"]["structured_True"]["yielded"],
         "hard_cap_feasible": row["rows"]["structured_False"]["yielded"]}
        for row in data["planning"]]
    summary["profiles"] = profiles
    summary["frontier"] = [
        {"slack": slack, "policy": policy, "cases": len(selected),
         "completed": sum(case["rows"][policy].get("completion") == 1 for case in selected)}
        for slack, selected in ((slack, [r for r in heldout if r["factors"]["budgets"][0]
                                         - r["factors"]["max_obligations"][0] == slack])
                                for slack in sorted({r["factors"]["budgets"][0] - r["factors"]["max_obligations"][0]
                                                     for r in heldout}))
        for policy in ("legacy_cap", "ready_only", "summed_obligations", "rollout")]
    summary["robustness"] = [pair(data["robustness"], k, "rollout") for k in ("short", "long", "flat_prior", "reverse_prior")]
    summary["sensitivity"] = [
        {"penalty": weight, "rollout": average(case["rows"][k]["objective_ms"] for case in data["robustness"]),
         **pair(data["robustness"], k, b), "charge": average(case["rows"][k]["cost"] for case in data["robustness"])}
        for weight in (0, 125, 250, 500, 1000)
        for k, b in [(f"penalty_{weight}", f"base_penalty_{weight}") if weight != 250 else ("rollout", "protected_base")]]
    historical = root / "historical-conformance.json"
    summary["historical"] = json.loads(historical.read_bytes())["means"] if historical.exists() else None
    mc = root / "monte-carlo.json"
    if mc.exists():
        rows = json.loads(mc.read_bytes())["rows"]
        summary["monte_carlo"] = [{"processes": p, "warm": w, "trials": len(group),
                                   "median_decision_ms": median(r["wall_ms"] for r in group),
                                   "median_prewarm_ms": median(r["prewarm_ms"] for r in group)}
                                  for p, w in ((0, False), (2, False), (2, True))
                                  for group in [[r for r in rows if (r["processes"], r["warm"]) == (p, w)]]]
    preflight = root / "real-visual-preflight.json"
    if preflight.exists():
        raw = json.loads(preflight.read_bytes())
        summary["real_tool"] = {"validated": len(raw["plans"]), "executed": len(raw.get("results", [])),
                                "dispatch_limit": raw["declared_max_calls"]}
    else:
        summary["real_tool"] = {"validated": 0, "executed": 0}
    e5 = root / "category-a.json"
    if e5.exists():
        summary["category_a"] = json.loads(e5.read_bytes())["summary"]
    save(output / "summary.json", summary)
    for key, rows in (("master", summary["master"]), ("paired", pairs), ("candidate_profiles", profiles),
                      ("stress", summary["stress"]), ("runtime", summary["runtime"]["policies"]),
                      ("runtime_paired", [dict(policy=k, **row) for k, group in summary["runtime"]["per_fixture"].items()
                                          for row in group]), ("frontier", summary["frontier"]),
                      ("robustness", summary["robustness"]), ("sensitivity", summary["sensitivity"])):
        _csv(output / f"{key}.csv", rows)
    claim_tiers = {"master": "heldout", "pairs": "heldout", "rollout_work": "heldout", "stress": "stress",
                  "runtime": "fixtures", "profiles": "planning", "frontier": "heldout",
                  "robustness": "robustness", "sensitivity": "robustness"}
    claims = [{"claim": field, "tier": tier, "source": f"../{tier}/results.json",
               "sha256": digest((root / tier / "results.json").read_bytes()),
               "derivation": "parsec.py research final report"} for field, tier in claim_tiers.items()]
    for path, claim in ((historical, "historical"), (mc, "monte_carlo"), (preflight, "real_tool"), (e5, "category_a")):
        if path.exists():
            claims.append({"claim": claim, "source": f"../{path.name}", "sha256": digest(path.read_bytes())})
    save(output / "claim-manifest.json", claims)
    _figures(output, data, summary)
    print(f"Generated verified tables and figures in {output}")


def _figures(output, data, summary):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure_dir = output / "figures"
    figure_dir.mkdir(exist_ok=True)
    colors = ("#206478", "#168679", "#ad6321", "#765899")

    def draw(key, title, painter):
        fig, ax = plt.subplots(figsize=(7.2, 4.3), layout="constrained")
        painter(ax)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_title(title, loc="left", weight="bold", fontsize=12)
        for extension in ("png", "pdf"):
            fig.savefig(figure_dir / f"{key}.{extension}", dpi=180)
        plt.close(fig)

    def bars(ax, labels, values, xlabel):
        ax.barh(labels, values, color=[colors[i % len(colors)] for i in range(len(values))])
        ax.set_xlabel(xlabel)

    def intervals(ax, pairs):
        positions = range(len(pairs))
        means = [x["mean"] for x in pairs]
        errors = [[x["mean"] - x["ci95_low"] for x in pairs], [x["ci95_high"] - x["mean"] for x in pairs]]
        ax.errorbar(means, positions, xerr=errors, fmt="o", capsize=4, color=colors[0])
        ax.set_yticks(positions, [x["baseline"].replace("_", " ") for x in pairs])
        ax.axvline(0, color="#666666", lw=1)
        ax.set_xlabel("Paired reduction in objective (ms)")

    smoke = data["smoke"][0]["rows"]
    draw("01-starvation", "Completion under irreversible dispatch",
         lambda ax: bars(ax, ["Hard cap", "Scenario-wise admission"],
                         [smoke["legacy_cap"]["completion"], smoke["rollout"]["completion"]], "Completion probability"))
    draw("02-slack", "Global affordability and overlap in the held-out design",
         lambda ax: (ax.scatter([r["factors"]["global_tightness"] for r in data["heldout"] if r["factors"]["worlds"] > 1],
                               [r["factors"]["mean_required_jaccard"] for r in data["heldout"] if r["factors"]["worlds"] > 1],
                               color=colors[0], alpha=0.55),
                     ax.set(xlabel="Maximum mandatory cost / global budget", ylabel="Mandatory-set Jaccard overlap")))
    hierarchy = [r for r in summary["master"] if r["policy"] in {"clairvoyant", "private", "adopted", "root_only"}]
    draw("03-hierarchy", "Matched reference coverage", lambda ax: bars(
        ax, [r["policy"].replace("_", " ") for r in hierarchy], [r["robust"] for r in hierarchy],
        "Cases with a completed reference search"))
    draw("04-value", "Value of adaptivity and capability",
         lambda ax: intervals(ax, [p for p in summary["pairs"] if p["metric"] == "objective_ms" and
                                    (p["method"], p["baseline"]) in (("adopted", "root_only"), ("private", "adopted"),
                                                                     ("clairvoyant", "private"))]))

    def frontier(ax):
        for i, policy in enumerate(("legacy_cap", "ready_only", "summed_obligations", "rollout")):
            points = [r for r in summary["frontier"] if r["policy"] == policy]
            ax.plot([p["slack"] for p in points], [p["completed"] / p["cases"] for p in points],
                    "o-", color=colors[i], label=policy.replace("_", " "))
        ax.set(xlabel="Global call-unit slack", ylabel="Robust case fraction")
        ax.legend(frameon=False, fontsize=8)
    draw("05-affordability-frontier", "Completion under global budget pressure", frontier)
    draw("06-rollout-comparison", "Held-out objective savings from shielded rollout",
         lambda ax: intervals(ax, [p for p in summary["pairs"] if p["metric"] == "objective_ms" and
                                    p["method"] == "rollout" and p["baseline"] != "early_start"]))

    def profiles(ax):
        for i, mode in enumerate(("tight", "loose")):
            rows = [r for r in summary["profiles"] if r["type"] == mode]
            ax.scatter([r["ready"] for r in rows], [r["conventional"] / r["structured"] for r in rows],
                       color=colors[i], label=mode)
        ax.set(xlabel="Ready operations", ylabel="Conventional / structured generation time", yscale="log")
        ax.axhline(1, color="#666666", lw=1)
        ax.legend(frameon=False)
    draw("07-candidate-pruning", "Time saved by feasible batch construction", profiles)

    def planning(ax):
        rows = [r for r in summary["master"] if r["policy"] in ("protected_base", "conventional_rollout",
                                                                 "selective_effort", "rollout")]
        for i, row in enumerate(rows):
            ax.scatter(row["mean_root_decision_ms"], row["mean_objective_ms"], color=colors[i],
                       label=row["policy"].replace("_", " "))
        ax.set(xlabel="Mean root decision wall time (ms)", ylabel="Mean operational objective (ms)", xscale="log")
        ax.legend(frameon=False, fontsize=8)
    draw("08-planning-quality", "Planning cost and achieved objective", planning)
    draw("09-deliberation", "Held-out improvement after including planning",
         lambda ax: bars(ax, ["Operational", "Root included", "All decisions serialized"],
                         [next(p["mean"] for p in summary["pairs"] if p["method"] == "rollout" and
                               p["baseline"] == "protected_base" and p["metric"] == metric)
                          for metric in ("objective_ms", "root_inclusive_ms", "serial_deliberation_ms")], "Paired reduction (ms)"))
    draw("10-mixed-workloads", "Rollout on larger mixed workloads",
         lambda ax: intervals(ax, summary["stress_pairs"]))
    draw("11-objective-sensitivity", "Charged work under different call penalties",
         lambda ax: (ax.plot([r["penalty"] for r in summary["sensitivity"]],
                             [r["charge"] for r in summary["sensitivity"]], "o-", color=colors[0]),
                     ax.set(xlabel="Penalty (ms per unit)", ylabel="Mean charged units")))
    draw("12-model-robustness", "Effect of model misspecification",
         lambda ax: bars(ax, [r["method"].replace("_", " ") for r in summary["robustness"]],
                         [-r["mean"] for r in summary["robustness"]], "Mean objective increase (ms)"))
    runtime = summary["runtime"]["policies"]
    draw("13-production", "Production scheduler with local visual fixtures",
         lambda ax: bars(ax, [p["policy"] for p in runtime], [p["completed"] for p in runtime], "Completed runs"))
    draw("14-real-tool-status", "Real-tool evaluation status",
         lambda ax: bars(ax, ["Validated plans", "Executed plans"],
                         [summary["real_tool"][k] for k in ("validated", "executed")], "Plan count"))
