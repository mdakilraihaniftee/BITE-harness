"""Tables, figures, claim provenance, and bounded deterministic fixture runs."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean, median

from .experiments import digest, json_bytes, save
from .policies import PROFILES, production_components
from .reference import FAIL, Reference

MAIN = ("sequential", "fifo", "critical_path", "fixed_width_1", "hard_cap", "ready_protection",
        "summed_reservation", "lead_only_projection", "e5_heuristic", "e5_baseline", "e5_optimized",
        "e5_further", "contingent_fixed", "contingent_static_prior", "contingent_selective", "best_fixed",
        "exact", "clairvoyant")


def load_verified(path):
    recorded = json.loads((path / "results.json").read_bytes())
    identity = json.loads((path / "identity.json").read_bytes())
    if recorded["identity"] != identity:
        raise ValueError("Result and provenance identity differ")
    for file, key in (("manifest.json", "manifest"), ("source.json", "source"),
                      ("environment.json", "environment"), ("effective_config.json", "config")):
        if digest(json_bytes(json.loads((path / file).read_bytes()))) != identity[key]:
            raise ValueError(f"Provenance checksum mismatch: {file}")
    manifest = json.loads((path / "manifest.json").read_bytes())
    if len(recorded["results"]) != len(manifest["instances"]):
        raise ValueError("Incomplete results")
    for index, (result, instance) in enumerate(zip(recorded["results"], manifest["instances"])):
        raw = json.loads((path / "raw" / f"{index:03d}.json").read_bytes())
        if (raw["identity"] != identity or raw["result"] != result or result["name"] != instance["name"]
                or digest(json_bytes(result)) != raw["sha256"]):
            raise ValueError(f"Raw result checksum mismatch at record {index}")
    return recorded


def bootstrap(values, seed=71123):
    if not values:
        return None
    rng = Random(seed)
    draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(4000))
    return (draws[99], draws[3899])


def averages(rows, names=MAIN):
    summary = []
    for name in names:
        policies = [row["policies"][name] for row in rows if name in row["policies"]]
        policies = [p for p in policies if "completion" in p]
        if not policies:
            continue
        complete = [p for p in policies if p.get("objective_ms") is not None]
        values = {
            "policy": name, "attempted": len(policies), "robust": len(complete),
            "completion": mean(p["completion"] for p in policies),
            "budget_dead_end": mean(p.get("budget_dead_end", 0) for p in policies),
        }
        for label in ("objective_ms", "gap_fraction", "elapsed_ms", "cost", "drain_ms", "waste",
                      "root_blocking_ms", "root_inclusive_ms"):
            samples = [p[label] for p in complete if p.get(label) is not None]
            values[label] = mean(samples) if samples else None
        summary.append(values)
    return summary


def paired(rows, baseline, selected):
    triples = [(r["policies"][baseline], r["policies"][selected], r["policies"]["exact"])
               for r in rows if {baseline, selected} <= r["policies"].keys()]
    pairs = [(a, b, oracle) for a, b, oracle in triples
             if a.get("objective_ms") is not None and b.get("objective_ms") is not None]
    changes = [a["objective_ms"] - b["objective_ms"] for a, b, _ in pairs]
    closures = [(a["objective_ms"] - b["objective_ms"]) / (a["objective_ms"] - o["objective_ms"])
                for a, b, o in pairs if a["objective_ms"] - o["objective_ms"] >= 1]
    root = [a["root_inclusive_ms"] - b["root_inclusive_ms"] for a, b, _ in pairs
            if a.get("root_inclusive_ms") is not None and b.get("root_inclusive_ms") is not None]
    gains = [x for x in changes if x > 1e-7]
    return {"baseline": baseline, "policy": selected, "instances": len(triples), "matched_robust": len(pairs),
            "robust_baseline": sum(a.get("completion") == 1 for a, _, _ in triples),
            "robust_selected": sum(b.get("completion") == 1 for _, b, _ in triples),
            "mean_saving_ms": mean(changes) if changes else None,
            "paired_bootstrap_percentile_ms": bootstrap(changes),
            "root_inclusive_saving_ms": mean(root) if root else None,
            "positive_gap_pairs": len(closures), "mean_gap_closure": mean(closures) if closures else None,
            "median_gap_closure": median(closures) if closures else None,
            "wins": len(gains), "ties": sum(abs(x) <= 1e-7 for x in changes),
            "losses": sum(x < -1e-7 for x in changes), "largest_saving_ms": max(gains) if gains else None}


def historical():
    from .experiments import ROOT

    path = ROOT / "outputs/parsec_vl/phase2_continuation_delivery_20261127/final-controlled/crossover-complete/results.json"
    real = ROOT / ("outputs/parsec_vl/phase2_continuation_start_rZEgMymg/"
                   "real-evaluation-design/execution/analysis.json")
    arms = []
    if path.is_file():
        result = json.loads(path.read_bytes())["continuation"]
        for variant in ("OFF", "E4", "E5 original", "E5 optimized", "E5 further"):
            trials = [r for r in result["trials"] if r["variant"] == variant and r["workers"] == 1
                      and r["workload"] == "fallback" and r["regime"].startswith("crossover-")]
            groups = {x: mean(r["answer_ready"] for r in trials if r["settings"]["model_delay"] == x)
                      for x in sorted({r["settings"]["model_delay"] for r in trials})}
            x_mean, y_mean = mean(groups), mean(groups.values())
            slope = sum((x - x_mean) * (y - y_mean) for x, y in groups.items()) / sum((x - x_mean) ** 2 for x in groups)
            arms.append({"variant": variant, "records": len(trials), "means": groups,
                         "intercept_seconds": y_mean - slope * x_mean, "slope": slope})
    return {"crossover_source": str(path.relative_to(ROOT)), "crossover_sha256": digest(path.read_bytes()) if path.is_file() else None,
            "historical_agent_source": str(real.relative_to(ROOT)),
            "historical_agent_sha256": digest(real.read_bytes()) if real.is_file() else None,
            "historical_agent_summary": json.loads(real.read_bytes()) if real.is_file() else None, "arms": arms}


def build(path: Path, out: Path):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    out.mkdir(parents=True, exist_ok=True)
    data = load_verified(path)
    rows = data["results"]
    families = sorted({r["family"] for r in rows})
    selected = next((r["selected_refinement"] for r in rows if "selected_refinement" in r), "contingent_selective")
    aggregate = averages(rows)
    family = {name: averages([r for r in rows if r["family"] == name]) for name in families}
    comparisons = {name: paired(rows, name, selected)
                   for name in ("lead_only_projection", "e5_further", "best_fixed", "critical_path", "fixed_width_1")}
    mapped = [r["policies"]["e5_further"] for r in rows if "e5_further" in r["policies"]]
    components = {key: mean(v[key] for v in mapped) for key in
                  ("class_gap_ms", "selection_regret_ms", "net_deliberation_ms")} if mapped else {}
    frontier = {f"workers_{workers}": averages([r for r in rows if r["workers"] == workers],
                                               ("lead_only_projection", selected, "fifo"))
                for workers in sorted({r["workers"] for r in rows})}
    sensitivity = averages(rows, ("e5_further", "e5_reverse_prior", "e5_short_lead_prior", "e5_mc_64", "e5_mc_512",
                                  "contingent_reversed_prior", "contingent_no_new_branch_after_root"))
    budget = {f"slack_{level}": averages([r for r in rows if r.get("budget_slack") == level],
                                        ("lead_only_projection", "summed_reservation", selected, "fifo"))
              for level in sorted({r["budget_slack"] for r in rows if "budget_slack" in r})}
    summary = {"source_identity": data["identity"], "instances": len(rows), "exact": sum(
        r["policies"]["exact"]["status"] == "EXACT" for r in rows),
        "coverage": dict(Counter(r["policies"]["exact"]["status"] for r in rows)),
        "selected": selected, "master": aggregate, "by_family": family, "paired": comparisons,
        "mapped_instances": len(mapped), "e5_decomposition_ms": components,
        "frontier": frontier, "budget_frontier": budget, "sensitivity": sensitivity}
    save(out / "summary.json", summary)
    save(out / "historical_provenance.json", historical())
    save(out / "claim_audit.json", {
        "evidence": "SYNTHETIC finite event-driven joint scenario model",
        "results_sha256": digest((path / "results.json").read_bytes()),
        "raw_identity": data["identity"],
        "claims": {
            "paired": {"file": "summary.json", "key": "paired",
                       "procedure": "Evaluate each fixed policy on the same exact scenario distribution. Bootstrap instance-level differences; condition objective comparisons on jointly robust pairs."},
            "budget": {"file": "master.csv", "procedure": "Robust instances and mean pathwise probability of budget dead end."},
            "decomposition": {"file": "summary.json", "key": "e5_decomposition_ms",
                              "procedure": "Use actual fixed-lead controller selector and two execution candidates. Time the selector before dispatch."},
            "validation": {"file": "validation.csv", "procedure": "Repeated comparisons against an independent schedule enumerator."},
        },
    })

    def write_table(name, records):
        if not records:
            return
        with (out / f"{name}.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)

    write_table("master", aggregate)
    write_table("families", [{"family": name, **item} for name, items in family.items() for item in items])
    write_table("validation", json.loads((path / "validation.json").read_bytes()))
    write_table("budget_frontier", [{"slack": label, **p} for label, group in budget.items() for p in group])
    write_table("sensitivity", sensitivity)
    write_table("deliberation", [{"instance": row["name"], **trial} for row in rows
                                 for trial in row.get("deliberation_sensitivity", [])])
    write_table("scalability", [{"instance": r["name"], "operations": r["size"],
                                **{key: r["policies"]["exact"][key] for key in ("status", "states", "cache_hits", "offline_seconds")}}
                               for r in rows])
    columns = ("policy", "robust", "attempted", "objective_ms", "gap_fraction", "completion", "cost", "root_blocking_ms")
    legend = ("Policy", "Robust", "Cases", "$J$ (ms)", "Gap", "Completion", "Charges", "Planning (ms)")
    def fmt(value):
        if isinstance(value, str):
            return value.replace("_", "\\_")
        return "—" if value is None else f"{value:.4g}"
    end = " " + chr(92) * 2
    lines = ["\\begin{tabular}{lrrrrrrr}", "\\toprule", " & ".join(legend) + end, "\\midrule"]
    lines.extend(" & ".join(fmt(r[key]) for key in columns) + end for r in aggregate)
    lines.extend(["\\bottomrule", "\\end{tabular}"])
    (out / "master.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    def figure(name, draw):
        fig, ax = plt.subplots(figsize=(7.5, 4.0), layout="constrained")
        draw(ax)
        for suffix in ("pdf", "png"):
            fig.savefig(out / f"{name}.{suffix}", dpi=180)
        plt.close(fig)

    def scalability(ax):
        xs = [r["size"] for r in rows]
        ys = [r["policies"]["exact"]["states"] for r in rows]
        ax.scatter(xs, ys, color="#286090", alpha=0.56)
        ax.set(xlabel="Operations", ylabel="Expanded states", yscale="log", title="Exact event-driven search")
    figure("reference_scalability", scalability)

    def gaps(ax):
        names = ("fifo", "fixed_width_1", "lead_only_projection", "e5_further", "best_fixed", selected)
        samples = [(n, [100 * r["policies"][n]["gap_fraction"] for r in rows
                        if r["policies"].get(n, {}).get("gap_fraction") is not None]) for n in names]
        samples = [(n, v) for n, v in samples if v]
        ax.boxplot([v for _, v in samples], tick_labels=[f"{n.replace('_', ' ')}\nn={len(v)}" for n, v in samples])
        ax.tick_params(axis="x", labelsize=8)
        ax.set(ylabel="Gap to exact reference (%)", title="Objective gaps among robust executions")
    figure("optimality_gaps", gaps)

    def completion(ax):
        names = ("fixed_width_1", "lead_only_projection", "summed_reservation", selected)
        width = 0.18
        for i, name in enumerate(names):
            rates = [next(p["robust"] / p["attempted"] for p in family[entry] if p["policy"] == name)
                     for entry in families]
            ax.bar([j + (i - 1.5) * width for j in range(len(rates))], rates, width, label=name.replace("_", " "))
        ax.set_xticks(range(len(families)), [f.replace("_", " ") for f in families], rotation=35, ha="right")
        ax.set(ylabel="Fraction of robust policies", ylim=(0, 1.08), title="Budget protection by workload family")
        ax.legend(fontsize=8, ncol=2)
    figure("robust_completion", completion)

    if mapped:
        def decision_components(ax):
            ax.bar(("Candidate class", "Selection", "Root deliberation"), list(components.values()),
                   color=("#286090", "#ba6324", "#3b7d51"))
            ax.set(ylabel="Mean component (ms)", title="Actual E5 selector on matched fixed-lead fallback graphs")
        figure("e5_gap_decomposition", decision_components)

    def tradeoff(ax):
        for index, name in enumerate(("hard_cap", "summed_reservation", selected, "exact")):
            pay = [r["policies"][name] for r in rows if "completion" in r["policies"][name]]
            ax.scatter([p["cost"] for p in pay], [p["elapsed_ms"] for p in pay],
                       alpha=0.46, marker=("x", "o", "^", ".")[index], label=name.replace("_", " "))
        ax.set(xlabel="Expected charged calls", ylabel="Expected elapsed time to answer or dead end (ms)",
               title="Cost and time trade-off including unsuccessful policies")
        ax.legend()
    figure("cost_latency", tradeoff)
    print(out / "summary.json")
    return 0


def fixtures(out: Path):
    from ..fixture import run_plan_fixture
    from ..profiling import intervals, run_performance
    from .experiments import SIZES
    from .instances import generated

    out.mkdir(parents=True, exist_ok=False)
    rows = []
    for trial in range(3):
        for name in (("e4", "baseline", "further") if trial % 2 == 0 else ("further", "baseline", "e4")):
            for plan in ("fallback", "parallel"):
                run_id = f"{trial:02d}-{name}-{plan}"
                _, _, result, trace = run_plan_fixture(
                    out / "runs", run_id=run_id, policy="e4" if name == "e4" else "e5", workers=1,
                    plan=plan, tool_delay=0.012, model_delay=0.005, planning_processes=0, rollouts=180,
                    planning_config=PROFILES.get(name, {}),
                )
                perf = run_performance(trace)
                spans = intervals(trace)["physical_tool_intervals"]
                overlap = sum(max(a, c) < min(b, d) for i, (a, b) in enumerate(spans) for c, d in spans[i+1:])
                rows.append({"run_id": run_id, "trial": trial, "arm": name, "plan": plan,
                             "answer": result["prediction"], "status": result["extra_records"]["status"],
                             "answer_ready_seconds": perf["answer_ready_seconds"],
                             "resource_drained_seconds": perf["resource_drained_seconds"],
                             "physical_tool_calls": len(spans), "overlap_pairs": overlap,
                             "plan_count": sum(e["event_type"] == "PLAN_CANDIDATES_GENERATED" for e in trace)})
    source = next(i for i in generated(*SIZES["pilot"], "fixture") if i.family == "fallback")
    ref = Reference(source)
    events = []
    from ..controller import PlanExecutor
    from ..resources import BudgetAdapter
    from ..scheduler import Scheduler
    for index, world in enumerate(source.scenarios):
        plan, config, ledger, capacities, runtime, evaluator = production_components(ref, "further", rollouts=128)
        runtime.outcomes = {f"a{i}": (w / 1000, world.outcomes[i] != FAIL) for i, w in enumerate(world.durations)}
        with Scheduler(policy="e2", workers=source.workers, capacities=capacities, budget=BudgetAdapter(ledger)) as sched:
            executor = PlanExecutor(sched, runtime, config, agent_id="actor", budget=ledger, evaluator=evaluator)
            report = executor.execute(plan)
            drain = executor.settle()
        record = {key: value for key, value in report.items() if key not in ("observations",)}
        events.append({"world": index, "weight": world.weight, "report": record, "drain": drain,
                       "ledger": ledger.snapshot()})
    save(out / "results.json", {"evidence": "FIXTURE controlled local tool transport",
                               "harness": rows, "controller_replay": events})
    clean = all(r["status"] == "COMPLETED" and r["answer"] == "EXIT 42" for r in rows)
    print(f"{out}: {len(rows)} fixture runs; all expected responses={clean}")
    return 0 if clean else 1
