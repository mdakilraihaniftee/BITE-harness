"""Independent tabulation of verified publication-study checkpoints."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean, median

from .experiments import digest, save
from .final_reporting import effect
from .publication_study import TIERS, verified


def compare(cases, a, b, metric="objective_ms"):
    pairs = []
    for case in cases:
        rows = case["rows"]
        first, second = rows.get(a, {}).get(metric), rows.get(b, {}).get(metric)
        if first is not None and second is not None:
            pairs.append(second - first)
    return {"policy": a, "baseline": b, "metric": metric, **effect(pairs)}


def trials_diff(cases, first, second, metric):
    differences = []
    for case in cases:
        trials = case["rows"]["roots"]
        pairs = [(a[metric], b[metric]) for a, b in zip(trials[first], trials[second])
                 if not a["status"].startswith("deadline") and not b["status"].startswith("deadline")]
        if pairs:
            differences.append((mean(a for a, _ in pairs), mean(b for _, b in pairs)))
    return differences


def sign_probability(values, repeats=6000):
    rng = Random(402157)
    observed = sum(values)
    return (1 + sum(sum(d if rng.randrange(2) else -d for d in values) >= observed for _ in range(repeats))) / (1 + repeats)


def cover(cases, key):
    rows = [c["rows"][key] for c in cases if key in c["rows"]]
    success = [r for r in rows if r.get("objective_ms") is not None]
    counts = Counter(r.get("status", "unknown") for r in rows)
    return {"policy": key, "cases": len(rows), "robust_or_solved": len(success),
            "mean_completion": avg(r.get("completion") for r in rows),
            "objective_ms": avg(r["objective_ms"] for r in success),
            "evidence_ms": avg(r.get("elapsed_ms") for r in success),
            "calls": avg(r.get("cost") for r in success),
            "waste": avg(r.get("waste") for r in success),
            "drain_ms": avg(r.get("drain_ms") for r in success),
            "root_ms": avg(r.get("root_ms") for r in rows),
            "serialized_total_ms": avg(r.get("total_serial_ms") for r in rows),
            "fallbacks": sum(r.get("status_counts", {}).get("deadline", 0) for r in rows),
            "retained": sum(r.get("status_counts", {}).get("deadline_retained", 0) for r in rows),
            "gated": sum(r.get("status_counts", {}).get("gated", 0) for r in rows),
            "certified": sum(r.get("status_counts", {}).get("certified", 0) +
                             r.get("status_counts", {}).get("single_action", 0) for r in rows),
            "limits": counts["LIMIT"]}


def avg(values):
    data = [x for x in values if x is not None]
    return mean(data) if data else None


def root_tables(cases, historical=False):
    getter = (lambda case: case["ablation"]) if historical else (lambda case: case["rows"]["roots"])
    result = []
    for key in getter(cases[0]):
        groups = [getter(row)[key] for row in cases]
        rows = [r for group in groups for r in group]
        result.append({"arm": key, "runs": len(rows), "deadline": sum(r["status"].startswith("deadline") for r in rows),
                       "mean_ms": mean(mean(x["wall_ms"] for x in group) for group in groups),
                       "mean_bound_ms": 1000 * mean(x["bound_seconds"] for x in rows),
                       "mean_worlds": mean(x["worlds_evaluated"] for x in rows),
                       "worlds": sum(r["worlds_evaluated"] for r in rows),
                       "candidate_pruned": sum(r["candidate_eliminated"] for r in rows),
                       "partial_pruned": sum(r["partial_eliminated"] for r in rows),
                       "transitions": sum(r["transitions"] for r in rows),
                       "cache_hits": sum(r["cache_hits"] for r in rows)})
    return result


def runtime(cases):
    rows = [r for case in cases for r in case["rows"]]
    treatments = sorted({r["policy"] for r in rows})
    summary = []
    matched = []
    for name in treatments:
        members = [r for r in rows if r["policy"] == name]
        complete = [r for r in members if r["status"] == "completed"]
        charge = lambda row: row["budget"]["global"]["tool_calls"]["used"]
        summary.append({"policy": name, "runs": len(members), "completed": len(complete),
                        "ready_ms": avg(1000 * r["answer_seconds"] for r in complete),
                        "host_ms": avg(1000 * r["drain_seconds"] for r in complete),
                        "drain_after_ready_ms": avg(1000 * (r["drain_seconds"] - r["answer_seconds"]) for r in complete),
                        "calls": avg(charge(r) for r in members),
                        "objective_ms": avg(1000 * r["answer_seconds"] + 15 * charge(r) for r in complete),
                        "planning_ms": avg(1000 * r["planning_seconds"] for r in members)})
        if name == "selected":
            continue
        by_speed = {"all": [], "short": [], "medium": [], "long": []}
        for case in cases:
            per_rep = {(r["policy"], r["repeat"]): r for r in case["rows"]}
            arithmetic = []
            for rep in range(3):
                a, b = per_rep["selected", rep], per_rep[name, rep]
                if a["status"] == b["status"] == "completed":
                    elapsed = 1000 * (b["answer_seconds"] - a["answer_seconds"])
                    modeled = b["model"]["time_ms"] - a["model"]["time_ms"] if "model" in b and "model" in a else None
                    arithmetic.append((elapsed, elapsed + 15 * (charge(b) - charge(a)), modeled))
            if arithmetic:
                info = {"ready_ms": mean(v[0] for v in arithmetic), "objective_ms": mean(v[1] for v in arithmetic),
                        "pair_bias_ms": avg(v[0] - v[2] if v[2] is not None else None for v in arithmetic),
                        "absolute_pair_error_ms": avg(abs(v[0] - v[2]) if v[2] is not None else None for v in arithmetic),
                        "rank_agreement": avg((abs(v[0]) <= 2 and abs(v[2]) <= 2) or v[0] * v[2] > 0
                                              if v[2] is not None else None for v in arithmetic)}
                by_speed["all"].append(info)
                by_speed[case["speed"]].append(info)
        for speed, group in by_speed.items():
            matched.extend({"baseline": name, "speed": speed, "metric": key,
                            **effect([row[key] for row in group if row[key] is not None])}
                           for key in ("ready_ms", "objective_ms", "pair_bias_ms", "absolute_pair_error_ms", "rank_agreement"))
    replays = [r for r in rows if "model" in r]
    checks = {"runs": len(replays), "charge_matches": sum(charge(r) == r["model"]["charges"] for r in replays),
              "completion_matches": sum((r["status"] == "completed") == r["model"]["complete"] for r in replays),
              "decision_matches": sum(tuple(next(e for e in r["events"] if e["event"] == "rollout_decision")["batch"])
                                      == tuple(r["model"]["batches"][0]) for r in replays if r["model"]["batches"]),
              "mean_absolute_error_ms": avg(abs(1000*r["answer_seconds"]-r["model"]["time_ms"]) for r in replays),
              "bias_ms": avg(1000*r["answer_seconds"]-r["model"]["time_ms"] for r in replays)}
    return summary, matched, checks


def _table(path, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)


def report(out: Path):
    data = {tier: verified(out, tier) for tier in TIERS}
    held = data["heldout"]
    metrics = {}
    for name, first, second, metric in (
        ("mandatory_paths", "bound_critical_union", "bound_critical_paid", "worlds_evaluated"),
        ("equivalent_generic_wall", "bound_resource_union", "bound_resource_generic", "wall_ms"),
    ):
        pairs = trials_diff(held, first, second, metric)
        values = [b-a for a, b in pairs]
        base = sum(b for _, b in pairs)
        metrics[name] = {"method": first, "baseline": second, "relative_reduction": sum(values) / base if base else 0,
                         "p_raw": sign_probability(values), **effect(values)}
    ordered = sorted(metrics, key=lambda key: metrics[key]["p_raw"])
    maximum = 0
    for index, key in enumerate(ordered):
        maximum = max(maximum, (len(ordered)-index)*metrics[key]["p_raw"])
        metrics[key]["p_holm"] = min(1, maximum)
    kinds = ("base", "wait", "lookahead", "hard", "ready", "expected", "summed", "robust", "fixed",
             "conventional", "generic", "complete", "short", "anytime", "selected",
             "root_only", "adopted", "private", "clairvoyant")
    master = [cover(held, key) for key in kinds]
    pairs = [compare(held, "selected", arm, met) for arm in ("base", "generic", "conventional", "complete", "anytime", "short")
             for met in ("objective_ms", "total_serial_ms")]
    pairs += [compare(held, a, b) for a, b in (("adopted", "root_only"), ("private", "adopted"), ("clairvoyant", "private"))]
    fixed = [{"class": group, **compare([c for c in held if c["rows"]["fixed"]["class"] == group], "selected", "fixed")}
             for group in ("EXHAUSTIVE_FIXED_REFERENCE", "FIXED_LIST_PORTFOLIO")]
    history = {r["name"]: r["rows"] for r in data["historical"]}
    scaling = [{"cohort": group, **cover(cases, name)} for group, cases in (
        ("previous_mixed", history["previous_mixed"]), ("latest_mixed", history["latest_mixed"]), ("larger", data["larger"])
    ) for name in ("base", "fixed", "generic", "short", "anytime", "selected")]
    timed = [{"case": row["name"], "family": row["family"], "exact_ms": row["rows"]["timing_exact"]["objective_ms"],
              "mean_duration_exact_ms": row["rows"]["world_invariant_control"]["objective_ms"],
              "explicit_outcome_policy_ms": row["rows"]["explicit_outcome_policy"]["objective_ms"]}
             for row in data["timing"]]
    sensitivity = [{"penalty": int(p), **cover([{"rows": c["rows"][p]} for c in data["sensitivity"]], arm)}
                   for p in ("0", "50", "125", "250", "500", "1000")
                   for arm in ("selected", "base", "generic", "fixed", "adopted", "private", "root_only")]
    robust = [compare(data["robustness"], arm, "correct") for arm in data["robustness"][0]["rows"] if arm != "correct"]
    generation = [{"case": c["name"], "ready": c["factors"]["root_ready"], "mode": c["name"].split("-")[3],
                   "generator": arm, "median_ms": median(r["wall_ms"]), **{k: v for k, v in r.items() if k != "wall_ms"}}
                  for c in data["generation"] for arm, r in c["rows"].items()]
    production, production_pairs, fidelity = runtime(data["production"])
    supplement_file = out / "production-structure-supplement.json"
    supplemental = json.loads(supplement_file.read_bytes())["results"] if supplement_file.exists() else []
    extended = [row["rows"]["extended_exact"]["adopted"] for row in held if "extended_exact" in row["rows"]]
    admission = [{"arm": arm, **{k: sum(row["rows"][arm].get(k, 0) for row in held)
                                  for k in ("offered", "allowed", "unsafe_allowed", "safe_rejected")}}
                 for arm in ("hard", "ready", "expected", "summed", "robust")]
    mc = [r for c in data["monte_carlo"] for r in c["rows"]]
    plan_cost = [{"processes": p, "warm": warm, "runs": len(group), "median_ms": median(r["wall_ms"] for r in group),
                  "median_startup_ms": median(r["startup_ms"] for r in group),
                  "deadlines": sum(r["decision"]["status"].startswith("deadline") for r in group),
                  "regret_ms": avg(r["regret_ms"] for r in group)}
                 for p, warm in sorted({(r["processes"], r["warm"]) for r in mc})
                 for group in [[r for r in mc if (r["processes"], r["warm"]) == (p, warm)]]]
    summary = {"counts": {tier: len(cases) for tier, cases in data.items()}, "primary": metrics, "master": master,
               "pairs": pairs, "fixed": fixed, "historical_roots": root_tables(history["roots"], historical=True),
               "roots": root_tables(held), "scaled": scaling, "timing": timed, "sensitivity": sensitivity,
               "robustness": robust, "generation": generation, "production": production,
               "production_pairs": production_pairs, "fidelity": fidelity, "admission": admission,
               "planning": plan_cost, "analytical_regression": len(history["analytical_regression"]),
               "extended_reference": {"attempts": len(extended), "exact": sum(r["status"] == "EXACT" for r in extended)},
               "production_supplement": runtime(supplemental)[0] if supplemental else []}
    pub = out / "publication"
    pub.mkdir(exist_ok=True)
    save(pub / "summary.json", summary)
    for title, rows in summary.items():
        if isinstance(rows, list) and rows:
            _table(pub / (title + ".csv"), rows)
    _table(pub / "primary.csv", [{"contrast": k, **v} for k, v in metrics.items()])
    sources = {"primary": "heldout", "master": "heldout", "pairs": "heldout", "fixed": "heldout",
               "historical_roots": "historical", "roots": "heldout", "scaled": "larger",
               "timing": "timing", "sensitivity": "sensitivity", "robustness": "robustness",
               "generation": "generation", "production": "production", "production_pairs": "production",
               "fidelity": "production", "admission": "heldout", "planning": "monte_carlo",
               "extended_reference": "heldout"}
    prereg = digest((out / "preregistration.json").read_bytes())
    def claim(field, tier):
        meta = json.loads((out / tier / "identity.json").read_bytes())
        artifact = out / tier / "results.json"
        category = ("FIXTURE" if tier == "production" else "HISTORICAL" if tier == "historical"
                    else "SYNTHETIC-SAMPLED" if tier == "monte_carlo" else "SYNTHETIC-EXACT")
        status = "ESTABLISHED" if field in {"admission", "roots", "generation", "extended_reference"} else "SUPPORTED WITH LIMITATIONS"
        return {"claim_id": field, "claim_text": field.replace("_", " "), "status": status,
                "evidence_category": category, "experiment_id": tier, "source_identity": meta["identity"],
                "manifest_identity": meta["manifest_sha256"], "population": summary["counts"][tier],
                "baseline": "policy-specific comparator named in summary table", "objective": meta["objective"],
                "aggregation": "per-workload observations, paired by workload where applicable",
                "effect_size": {field: summary[field]},
                "uncertainty": {"method": "4000 paired bootstrap draws when reported; otherwise descriptive count"},
                "raw_evidence": [{"path": f"../{tier}/results.json", "sha256": digest(artifact.read_bytes())}],
                "figure_or_table": ["summary.json"], "assumptions": ["see preregistration and tier manifest"],
                "limitations": ["scope and incomplete references are recorded in the report"],
                "verification": {"command": f"parsec.py research publication verify RUN --tier {tier}",
                                 "preregistration_sha256": prereg}}

    claims = [claim(field, tier) for field, tier in sources.items()]
    if (out / "real-tools/preflight.json").is_file():
        record = claim("fidelity", "production")
        preflight = out / "real-tools/preflight.json"
        record.update(claim_id="real-preflight", claim_text="Six approved-shape manifests validate offline",
                      status="PENDING", evidence_category="REAL-TOOL", experiment_id="real-tools",
                      manifest_identity=json.loads(preflight.read_bytes())["manifest_sha256"], population=6,
                      baseline="validation only", objective="cap of 72 dispatches", aggregation="manifest count",
                      effect_size={"external_calls": 0}, uncertainty={"method": None, "reason": "validation, no executions"},
                      raw_evidence=[{"path": "../real-tools/preflight.json", "sha256": digest(preflight.read_bytes())}],
                      limitations=["External authorization required for service execution"])
        claims.append(record)
    save(pub / "claims.json", claims)
    _figures(pub, summary)
    print(f"Verified tables, figures and claims at {pub}")


def _figures(out, summary):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    folder = out / "figures"
    folder.mkdir(exist_ok=True)

    def picture(name, title, labels, values, xlabel):
        fig, ax = plt.subplots(figsize=(7.5, max(3, len(labels)*0.35+1)), layout="constrained")
        ax.barh(labels, values, color="#17677a")
        ax.set_xlabel(xlabel)
        ax.set_title(title, loc="left", weight="bold")
        ax.spines[["top", "right"]].set_visible(False)
        for ext in ("pdf", "png"):
            fig.savefig(folder / (name + "." + ext), dpi=180)
        plt.close(fig)

    def table(name, title, rows, labels, value, xlabel):
        picture(name, title, [str(r[labels]).replace("_", " ") for r in rows],
                [r.get(value) or 0 for r in rows], xlabel)

    table("01-affordability", "Unsafe admissions under shared budget pressure", summary["admission"],
          "arm", "unsafe_allowed", "Admitted proposals that violate support-wise affordability")
    table("02-rollout", "Policy cost on the frozen split", [r for r in summary["master"] if r["policy"] in (
        "base", "conventional", "generic", "selected")], "policy", "objective_ms", "Mean objective (ms)")
    table("03-bound-ablation", "Continuation work by compatible-world bound", [r for r in summary["roots"]
          if r["arm"].startswith("bound_")], "arm", "mean_worlds", "Mean simulated world paths per root")
    sample = [r for r in summary["generation"] if r["mode"] == "0" and r["ready"] == 31][:4]
    table("04-candidate-generation", "Search work at a tight width-31 root", sample, "generator", "examined", "Subset or partial proposals examined")
    table("05-planning", "Root planning cost by optimization", [r for r in summary["roots"] if r["arm"] in (
        "conventional_unbounded", "bound_resource_generic", "bound_resource_union", "post_decision"
    )], "arm", "mean_ms", "Mean root wall time (ms)")
    table("06-anytime", "Completed incumbents after deadline", [r for r in summary["master"] if r["policy"]
          in ("base", "complete", "short", "anytime", "selected")], "policy", "retained", "Retained improvements")
    table("07-larger", "Protected policies on new larger workloads", [r for r in summary["scaled"] if
          r["cohort"] == "larger"], "policy", "objective_ms", "Mean operational objective (ms)")
    table("08-sensitivity", "Charged work by objective weight", [r for r in summary["sensitivity"]
          if r["policy"] == "selected"], "penalty", "calls", "Mean charged units")
    table("09-robustness", "Advertised-model error and objective", summary["robustness"], "policy", "mean", "Paired savings versus correct model (ms)")
    table("10-production", "Evidence timing through the actual scheduler", summary["production"], "policy", "ready_ms", "Mean evidence-ready time (ms)")
    timing = [{"family": f, "difference": avg(r["explicit_outcome_policy_ms"] - r["exact_ms"] for r in summary["timing"]
               if r["family"] == f)} for f in sorted({r["family"] for r in summary["timing"]})]
    table("11-information", "Timing-aware exact and explicit-outcome control", timing, "family", "difference", "Mean objective difference (ms)")
    picture("12-confirmatory", "Primary relative reductions",
            ["Mandatory-charge path work", "Union versus equivalent generic wall time"],
            [100*v["relative_reduction"] for v in summary["primary"].values()], "Paired relative reduction (%)")
    fig, ax = plt.subplots(figsize=(7.1, 4.6), layout="constrained")
    for label in ("selected", "base", "generic", "fixed"):
        points = [r for r in summary["sensitivity"] if r["policy"] == label]
        ax.plot([p["calls"] for p in points], [p["evidence_ms"] for p in points], "o-", label=label)
    ax.set(xlabel="Mean charged units", ylabel="Mean evidence-ready time (ms)", title="Reoptimized latency and charges")
    ax.legend(frameon=False)
    for ext in ("pdf", "png"):
        fig.savefig(folder / ("08b-latency-cost." + ext), dpi=180)
    plt.close(fig)
